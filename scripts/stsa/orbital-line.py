#!/usr/bin/env python3
"""Walk a race's orbital line: one platform/station design per ship rung.

Ships climb hulls; orbitals climb the *ship tree's* hulls and batteries.  Every
people gets the same four-hull skeleton (a free `Platform Base`, a turret at
600, an outpost at 1,600, a star base at 3,600), and the battery at each step is
the one the ship line has already researched - after
`specs/mod-patches/0002-orbital-tech-inherit.py` the orbital torpedo is on
`PhotonTorpedo_Mk1` (560), the launcher mk1 on `PhotonTorpedo_Mk2` (1,620), the
launcher mk2 on `HeavyPhotonTorpedo_Mk1` (4,480), and so on.  A station
therefore needs no orbital research branch: it arrives with the ship torpedoes.

The rungs are the union of the hull reaches and those battery tiers, and each
design spends the nodes of its own rung, no detour - the same rule the ship
lines use.  The primary is full circle first (a station cannot turn, so a 180°
beam is a blind side), then damage; the gun itself is the cluster's own family
(`Fed_orbital_defence_torpedo`, `Kli_...`, `Rom_...`, `Vul_...`, `Car_...`).

    python3 tools/orbital-line.py --race Klingon --dry
    python3 tools/orbital-line.py --all
    python3 tools/orbital-line.py --race StarFleet --top

`--dry` prints the ladder and writes nothing.  Every compiled design lands in
`designs/orbital/` with its layout in `specs/layouts/`.
"""
import os, argparse
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get('STSA_SHIP_REPO') or (os.path.expanduser('~/Code/STSA-Ship') if os.path.isdir(os.path.expanduser('~/Code/STSA-Ship')) else os.path.dirname(HERE))
sys.path.insert(0, HERE)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = _load("shiplayout_orb", os.path.join(HERE, "shiplayout.py"))
TL = _load("tech_line_orb", os.path.join(HERE, "tech-line.py"))
RF = _load("race_fill_orb", os.path.join(HERE, "race-fill.py"))

FILL_PLANT = "NuclearReactorSmall"
PLATE_SIZES = (("Large", 3), ("Med", 2), ("Small", 1))

# The same folders the ship lines use, plus one for the orbital set.
FOLDER = dict(RF.FOLDER)
CLUSTER = {"Cordrazine": "C1", "Draylok": "C1", "Human": "C1", "Kulrathi": "C1",
           "Opteris": "C1", "Pollops": "C1", "Ralyeh": "C1", "Vulfen": "C1",
           "Corsairs": "C2", "Draugar": "C2", "Cardassia": "C3",
           "Dominion": "C4", "FreeBorg": "C5", "Klingon": "C6",
           "Orion Syndicate": "C7", "Remnant": "C8", "Romulan": "C9",
           "StarFleet": "C10", "vulcan": "C11"}

STEEL = dict(RF.STEEL)
STEEL.setdefault("Cordrazine", "SteelArmorSmall")
for _r in ("Draylok", "Human", "Kulrathi", "Opteris", "Pollops", "Ralyeh",
           "Vulfen", "Corsairs", "Orion Syndicate", "Draugar", "Remnant"):
    STEEL.setdefault(_r, "SteelArmorSmall")

WORD = {"Cordrazine": "Bastion", "Draylok": "Bastion", "Human": "Bastion",
        "Kulrathi": "Bastion", "Opteris": "Bastion", "Pollops": "Bastion",
        "Ralyeh": "Bastion", "Vulfen": "Bastion", "Corsairs": "Rookery",
        "Draugar": "Rookery", "Cardassia": "Bastion", "Dominion": "Bastion",
        "FreeBorg": "Bastion", "Klingon": "Bastion", "Orion Syndicate": "Rookery",
        "Remnant": "Bastion", "Romulan": "Bastion", "StarFleet": "Bastion",
        "vulcan": "Bastion"}


def orbital_hulls(L):
    """The race's buildable platform/station hulls, cheapest reach first.

    `Misc/Shipyards` is excluded: it is the shared shipyard hull, a civil
    building site, not a defense rung.  Ties at one reach keep the largest hull
    (the star base over the large turret), because one design per rung is the
    rule and the big hull is the one the rung is paying for.
    """
    best = {}
    for r in L.rungs(("platform", "station")):
        head = S.hull_header(r["hull"])
        if head.get("IsShipyard", "false").lower() == "true":
            continue
        if r["hull"].split("/")[0].lower() == "misc":
            continue
        key = float(r["reach"])
        if key not in best or (r["cells"] or 0) > (best[key]["cells"] or 0):
            best[key] = r
    return [best[k] for k in sorted(best)]


# The orbital battery families.  A hull may legally mount a ship gun - the role
# flags on most ship modules still say StationModule - but a station's line is
# built from the modules the mod authors as station batteries, and those are the
# ones whose tech the orbital rungs are paying for.  Without this filter the
# deepest-reach rule picked `Aegis` and `Car_PhotonTorpedoMk1`.
ORBITAL = re.compile(r"(orbital|station).*(torpedo|launcher|phasor|phasor_beem|"
                     r"beam|cannon)|(sheaild|shield|deflector)", re.I)


def station_guns(L):
    """(reach, uid, cells, dps, arc, range) for the orbital battery menu."""
    mods = S.modules()
    out = []
    for m, reach in L.module_cost.items():
        roles = L.module_roles.get(m) or frozenset()
        if "station" not in roles:
            continue
        w = L.gun(m)
        if not w or w["dps"] <= 0:
            continue
        row = L.modules[m]
        out.append(dict(uid=m, reach=reach, cells=row["xsize"] * row["ysize"],
                        x=row["xsize"], y=row["ysize"], dps=w["dps"],
                        arc=(mods.get(m) or {}).get("arc", 0),
                        rng=w["range"], orbital=bool(ORBITAL.search(m))))
    out.sort(key=lambda r: (r["reach"], r["dps"]))
    return out


def shield_menu(L):
    """Station-legal shields, cheapest reach first (name match: the mod's own
    spelling is `sheaild`, so match every variant)."""
    out = []
    for m, reach in L.module_cost.items():
        roles = L.module_roles.get(m) or frozenset()
        if "station" not in roles:
            continue
        low = m.lower()
        if not any(k in low for k in ("sheaild", "shield", "deflector")):
            continue
        row = L.modules[m]
        if row["xsize"] * row["ysize"] > 25:
            continue
        out.append(dict(uid=m, reach=reach, cells=row["xsize"] * row["ysize"],
                        x=row["xsize"], y=row["ysize"]))
    out.sort(key=lambda r: (r["reach"], -r["cells"]))
    return out


def primary_gun(guns, rung):
    """The hardest-hitting orbital battery this rung pays for.

    Full circle first, then damage, then reach.  A station cannot turn, so a
    180-degree beam is a blind side: C1's `station_phasor_beem_mk2` reads
    77,100 dps against the torpedo's 30,667, and picking on damage alone would
    make every C1 station a glass monitor with a hemisphere it cannot cover.
    The 360-degree torpedo stays the primary; the beam is the secondary.
    """
    live = [g for g in guns if g["orbital"] and g["reach"] <= rung
            and g["dps"] >= 1000]
    if not live:
        return None
    return max(live, key=lambda g: (g["arc"] == 360, g["dps"], g["reach"]))


def free_gun(guns, rung):
    """The best free turret, damage per cell first - rung 0 has no battery."""
    live = [g for g in guns if g["reach"] <= rung]
    if not live:
        return None
    return max(live, key=lambda g: (g["dps"] / max(g["cells"], 1), g["rng"]))


def secondary_gun(guns, rung, primary):
    """Best damage per cell behind the primary - the beam or cannon filler."""
    live = [g for g in guns if g["orbital"] and g["reach"] <= rung
            and g["uid"] != primary["uid"] and g["dps"] >= 60]
    if not live:
        return None
    return max(live, key=lambda g: (g["dps"] / max(g["cells"], 1)))


def first_torpedo(guns, cap):
    """Reach of the orbital defence torpedo, the first real battery.

    The Klingon tube is 18,621 dps against the Federation's 31,942, so a dps
    threshold is the wrong test; the family name is the honest one.
    """
    live = [g for g in guns if g["orbital"] and g["reach"] <= cap
            and "torpedo" in g["uid"].lower()]
    return min((g["reach"] for g in live), default=None)


def rungs_for(L, max_rung, top):
    """Hull reaches plus every battery tier the rung has to pay for.

    A station's ladder is not one hull per battery: the orbital torpedo arrives
    on the free platform before any station hull exists, and after the tech
    fold-in (specs/mod-patches/0002) each battery tier is priced by the ship
    tech that unlocks it.  Both sets are steps, so both are rungs; `plan`
    then drops a rung that buys neither a new hull nor a new battery.
    """
    hulls = orbital_hulls(L)
    if not hulls:
        return []
    guns = station_guns(L)
    reaches = {float(h["reach"]) for h in hulls if h["reach"] <= max_rung}
    reaches |= {float(g["reach"]) for g in guns
                if g["orbital"] and g["dps"] >= 1000 and g["reach"] <= max_rung}
    if top:
        heavy = next((g["reach"] for g in guns if g["reach"] > max_rung
                      and "hevey_torpedo" in g["uid"].lower()), None)
        if heavy is not None:
            reaches.add(float(heavy))
    return sorted(reaches)


# The mod's own star base carries a `SubspaceSensors`; a station with no sensor
# module reads 1,000 (ShipStats starts there), so its detection and its
# fighters' leash stop a tenth of the way out to its 15,300-range launcher.
SENSORS = ("SubspaceSensors", "Sensor1x2", "Astrometrics_3x3")


def hull_at(hulls, rung):
    """The best orbital hull this rung can build (largest cells at that reach)."""
    live = [h for h in hulls if h["reach"] <= rung]
    if not live:
        return None
    return max(live, key=lambda h: (h["cells"] or 0))


class Board(RF.Board):
    """race-fill's board, placed by spread instead of bow-first."""

    def spread_cands(self, uid):
        m = self.mods[uid]
        centres = [(x + self.mods[u]["x"] / 2.0, y + self.mods[u]["y"] / 2.0)
                   for (u, x, y) in self.place]
        out = []
        for y in range(self.H - m["y"] + 1):
            for x in range(self.W - m["x"] + 1):
                if not self.fits(uid, x, y):
                    continue
                cx, cy = x + m["x"] / 2.0, y + m["y"] / 2.0
                gap = min([((cx - px) ** 2 + (cy - py) ** 2) ** 0.5
                           for (px, py) in centres] or [0.0])
                out.append((-gap, y, x))
        out.sort()
        return [(x, y) for _, y, x in out]

    def place_spread(self, uid, n):
        placed = 0
        for _ in range(n):
            c = self.spread_cands(uid)
            if not c:
                break
            self.take(uid, *c[0])
            placed += 1
        return placed

    def tile(self, uid, limit=None):
        """Fill free cells with a multi-cell filler, greedily, as blocks."""
        m = self.mods[uid]
        placed = 0
        for y in range(self.H - m["y"] + 1):
            for x in range(self.W - m["x"] + 1):
                if limit is not None and self.covered() >= limit:
                    return placed
                if not self.fits(uid, x, y):
                    continue
                self.take(uid, x, y)
                placed += 1
        return placed


def plan(race, max_rung=3600.0, top=False):
    L = TL.Line(TL.default_view(), "Star Trek", race, 1.0)
    hulls = orbital_hulls(L)
    guns, shields = station_guns(L), shield_menu(L)
    steps = []
    for rung in rungs_for(L, max_rung, top):
        hull = hull_at(hulls, rung)
        if not hull:
            continue
        p = primary_gun(guns, rung) or free_gun(guns, rung)
        if not p:
            continue
        # A rung whose battery cannot be placed is not a rung.  The 8x7
        # `Platform Base` has a two-cell-wide interior, so Cardassia's 3x3
        # outer-only cannon at 150 fits nowhere; without this probe the rung
        # shipped as a copy of the free-turret platform with no gun at all.
        want = max(1, min(4, (hull["cells"] or 0) // 120))
        if not Board(hull["hull"]).place_spread(p["uid"], want):
            continue
        s = secondary_gun(guns, rung, p)
        sh = [x for x in shields if x["reach"] <= rung]
        shield = max(sh, key=lambda x: (x["reach"], x["cells"])) if sh else None
        # The plate is part of the bill too: a race whose only steel is on
        # ArmorTheory (210) or whose deflector is on Heavy_Shields cannot build
        # the rung it was priced at, so the step's rung is the plate's reach.
        pl = plate_set(L, race, rung)
        if pl:
            plate_reach = max(L.module_cost.get(u, 0) for u in pl.values())
        else:
            # No plate at this rung: the build will fall back to the race's
            # steel, and the cheapest steel is the rung that fallback costs.
            base = re.sub(r"(?:Small|Med|Large)$", "",
                          STEEL.get(race, "SteelArmorSmall"))
            plate_reach = min((L.module_cost[u] for u in
                               (base + s for s in ("Small", "Med", "Large"))
                               if u in L.module_cost), default=0)
        rung = max(rung, plate_reach)
        step = dict(rung=rung, hull=hull["hull"], cells=hull["cells"],
                    role=hull["role"], primary=p, secondary=s, shield=shield)
        # a rung that buys neither a new hull nor a new battery is not a step:
        # Corsairs' 600 is the same asteroid base with the same 480 tube.
        if steps and (steps[-1]["hull"], steps[-1]["primary"]["uid"]) == \
                (step["hull"], step["primary"]["uid"]):
            continue
        steps.append(step)

    # Drop a step the next one strictly dominates: same hull, a harder battery,
    # and no meaningful gap in reach.  The fold-in puts a hull reach (1,600)
    # and its launcher's ship-tech reach (1,620) one battery apart on the same
    # hull, and only the later design is worth building.
    out = []
    for i, st in enumerate(steps):
        nxt = steps[i + 1] if i + 1 < len(steps) else None
        if (nxt and nxt["hull"] == st["hull"]
                and nxt["rung"] <= st["rung"] * 1.10
                and nxt["primary"]["dps"] > st["primary"]["dps"]):
            continue
        out.append(st)
    return dict(race=race, cluster=CLUSTER.get(race, "?"), line=L, steps=out)


def plate_set(L, race, rung):
    """The orbital plate the rung can build, one UID per size.

    `*_polirised_orbital_armor` comes online at 950 and is what the mod's own
    stations skin themselves in; below that the rung falls back to the people's
    ship steel, which is free or 210.  Every candidate is already race-gated by
    `module_cost`, so the highest reach is simply the better plate.
    """
    mods = S.modules()
    cands = [m for m, reach in L.module_cost.items()
             if reach <= rung and re.search(r"orbital_armor|orbital_armour|polirised",
                                            m, re.I)
             and (mods.get(m) or {}).get("rest") == "O"]
    out = {}
    for size in ("Large", "Med", "Small"):
        # the size word is mid-UID (`Fed_small_polirised_orbital_armor`), not a
        # suffix, so a plain endswith matches nothing
        pat = re.compile(r"(^|_)%s(_|$)" % size.lower())
        opts = [m for m in cands if pat.search(m.lower())]
        if opts:
            out[size] = max(opts, key=lambda m: (L.module_cost[m], m))
    if not out:
        # The steel family's size word is a suffix, but the race's entry is not
        # always the Small one (`STEEL['vulcan']` is `Vul_SteelArmorMed`), and a
        # 2x2 module used as the 1x1 `Fill` filler writes 1x1 block spans the
        # compiler rejects.  Strip the size word, then require a real 1x1 for
        # the filler.
        steel = STEEL.get(race, "SteelArmorSmall")
        base = re.sub(r"(?:Small|Med|Large)$", "", steel)
        for size in ("Large", "Med", "Small"):
            uid = base + size
            if uid in mods and L.module_cost.get(uid, 1e9) <= rung:
                out[size] = uid
        if "Small" not in out:
            for uid in ("SteelArmorSmall", "Kli_SteelArmorSmall"):
                if uid in mods and L.module_cost.get(uid, 1e9) <= rung:
                    out["Small"] = uid
                    break
    return out


def design_name(race, step, index):
    return "LLM-%s %s O%d" % (WORD.get(race, "Bastion"), race, index)


def build_step(p, step, index, dry=False):
    name = design_name(p["race"], step, index)
    hull = step["hull"]
    head = S.hull_header(hull)
    role = head.get("Role", step["role"]).lower() or step["role"]
    board = Board(hull)
    total = board.total
    primary = step["primary"]
    secondary = step["secondary"]

    # Guns first, sized against the mod's own stations: a Fed star base carries
    # one launcher, one beam and a handful of PD, because a battery spends
    # `PowerRequiredToFire` and the flow is the real ceiling.  Packing the hull
    # with launchers reads as 1.6M paper dps and fires far slower than that.
    want = max(1, min(4, total // 120))
    guns = board.place_spread(primary["uid"], want)
    if not guns:
        raise SystemExit("%s: no room for %s on %s - the plan probe missed it"
                         % (name, primary["uid"], hull))
    sec = 0
    if secondary:
        sec = board.place_spread(secondary["uid"], max(2, min(10, total // 100)))
    # Point defence is a rung purchase like any other: placing `FlakAA Cannon`
    # because the module table has it made the "rung 0" platform a 2,620
    # design (HeavyPD) by the bill.  Filter every filler by its tech reach.
    cost = p["line"].module_cost
    pd = 0
    for uid in ("FlakAA Cannon", "ArmoredTurret", "EnergyPDHeavy"):
        if uid in board.mods and cost.get(uid, 1e9) <= step["rung"]:
            pd = board.place_spread(uid, max(2, total // 120))
            if pd:
                break
    shields = 0
    if step["shield"]:
        shields = board.place_spread(step["shield"]["uid"],
                                     max(1, total // 300))
    sensor_uid = None
    for uid in SENSORS:
        if uid in board.mods and cost.get(uid, 1e9) <= step["rung"]:
            if board.place_one(uid, "aft"):
                sensor_uid = uid
                break
    command = None
    for uid in ("Bridge", "Cockpit"):
        if (uid in board.mods and cost.get(uid, 1e9) <= step["rung"]
                and board.cands(uid, "aft")):
            command = uid
            board.place_one(uid, "aft")
            break

    # Plate and reactors as blocks, so a star base is hundreds of modules and
    # not thousands of 1x1 cells.
    plates = plate_set(p["line"], p["race"], step["rung"])
    steel = plates.get("Small")
    if (not steel or (board.mods.get(steel) or {}).get("x") != 1
            or cost.get(steel, 1e9) > step["rung"]):
        steel = next((u for u in ("SteelArmorSmall", "Kli_SteelArmorSmall")
                      if u in board.mods and cost.get(u, 1e9) <= step["rung"]),
                     FILL_PLANT)
    for size in ("Large", "Med"):
        uid = plates.get(size)
        if uid and uid in board.mods:
            board.tile(uid)
    # A reactor is a tech purchase too (1,450): tile the cheap one until the
    # rung has bought the fusion plant, or a rung-100 asteroid base prices at
    # 1,450 and the line's "bill is the rung" claim is false.
    reactor = ("Extreme Fusion Reactor"
               if cost.get("Extreme Fusion Reactor", 1e9) <= step["rung"]
               else "NuclearReactorSmall")
    if reactor in board.mods:
        board.tile(reactor)

    lines = ["# %s - %s orbital rung %.0f, %s step %d." %
             (name, p["race"], step["rung"], p["cluster"], index),
             "#",
             "# Generated by tools/orbital-line.py.  The rung is the deepest node",
             "# in the bill: no detour past the hull that rung buys.",
             "Name: %s" % name,
             "Hull: %s" % S.hull_id(hull),
             "Role: %s" % role,
             # the race's ShipType, not the hull header's Style: the shared
             # `Platform Base` says `Platforms` and `Dom_Heavy_Platform` says
             # `Draylok`, and either one makes the design invisible to its race.
             "Style: %s" % p["line"].ship_type,
             "Combat: Artillery",
             "Fill: %s|%s|Engine" % (steel, FILL_PLANT),
             "",
             "legend:",
             "g %s" % primary["uid"]]
    letter = {primary["uid"]: "g"}
    if secondary:
        lines.append("x %s" % secondary["uid"])
        letter[secondary["uid"]] = "x"
    if step["shield"]:
        lines.append("s %s" % step["shield"]["uid"])
        letter[step["shield"]["uid"]] = "s"
    if sensor_uid:
        lines.append("n %s" % sensor_uid)
        letter[sensor_uid] = "n"
    if command:
        lines.append("c %s" % command)
        letter[command] = "c"
    # every UID that was placed needs a letter that is not already taken; the
    # filter is over the letters in use (`letter.values()`), not the UIDs in
    # `letter` - filtering keys leaves every reserved letter in the pool, so a
    # plate took `c` from the command module and the compiler resolved the
    # 1x1 cockpit block against a 2x2 plate.
    pool = [c for c in "abcdefhijklmnopqrtuvwyz"
            if c not in set(letter.values())]
    for (uid, _x, _y) in board.place:
        if uid not in letter:
            letter[uid] = pool.pop(0)
            lines.append("%s %s" % (letter[uid], uid))
    lines.append("blocks:")
    for (uid, x, y) in board.place:
        m = board.mods[uid]
        lines.append("%s %d-%d %d-%d" % (letter[uid], x, x + m["x"] - 1,
                                         y, y + m["y"] - 1))
    path = os.path.join(REPO, "specs", "layouts", name + ".layout")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    out = os.path.join(REPO, "designs", "orbital", name + ".design")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    print("%-34s rung %5.0f  %-26s %3dx %-28s +%d %s" %
          (name, step["rung"], hull.split("/")[-1], guns, primary["uid"][:28],
           sec, secondary["uid"][:24] if secondary else ""))
    if dry:
        return dict(step=step, name=name, guns=guns)
    errors = S.build(path, out)
    return dict(step=step, name=name, guns=guns, errors=errors)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--race")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--max-rung", type=float, default=3600.0)
    ap.add_argument("--top", action="store_true",
                    help="add the post-hull heavy-torpedo refit rung")
    a = ap.parse_args()
    races = sorted(CLUSTER) if a.all else [a.race]
    if not races or races == [None]:
        sys.exit("name a race or --all")
    todo = []
    for race in races:
        p = plan(race, a.max_rung, a.top)
        if not p["steps"]:
            print("%-16s no orbital hull - not designable" % race)
            continue
        if a.dry:
            print("\n== %s (%s)" % (race, p["cluster"]))
            for st in p["steps"]:
                print("   rung %5.0f  %-34s %5s cells  %-30s %8.0f dps %5d rng" %
                      (st["rung"], st["hull"], st["cells"],
                       st["primary"]["uid"], st["primary"]["dps"],
                       st["primary"]["rng"]))
        else:
            todo.append((race, p))
    if a.dry or not todo:
        return 0
    print()
    for race, p in todo:
        for i, st in enumerate(p["steps"], 1):
            build_step(p, st, i)
    return 0


if __name__ == "__main__":
    sys.exit(main())
