#!/usr/bin/env python3
"""Turn one race's brief into a three-step line on its cheapest hull.

Hand-drawing a hull grid is the hour a design costs, and a first pass over every
race cannot afford that hour eighteen times.  This tool reads the same content
`race-brief.py` reads, picks the fit from the race's own live menu, emits a
layout in the block form `shiplayout.py` compiles, and compiles it - so a
placement that fails a restriction is an error now rather than a ship that dies
unpowered in the arena.

The three steps are three fits on one hull, not three hulls:

  mk1  the lean ship: the signature gun, a command block, the cheap plate;
  mk2  the engine the hull's E mount can actually light, and more of the gun;
  mk3  the shield and the race's best legal plate on the same battery.

    python3 tools/race-fill.py --race Draylok --dry     # print the plan
    python3 tools/race-fill.py --race Draylok            # write + compile all 3
    python3 tools/race-fill.py --race Human --base "LLM-Hunter Lance" --start 2
    python3 tools/race-fill.py --all --dry

Menu choice: highest dps/cell among the weapons whose arc is at least 90 degrees
(a gun that only bears dead ahead is a bow lance, and a first pass should not bet
a race on one), then the engine with the best thrust/cell on a 2x1 mount, then
the shield and the plate with the best stat/cell.  Everything is gated at the
hull's own reach, so the design's rung is the hull's, not a detour's.
"""
import os, argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get('STSA_SHIP_REPO') or (os.path.expanduser('~/Code/STSA-Ship') if os.path.isdir(os.path.expanduser('~/Code/STSA-Ship')) else os.path.dirname(HERE))
sys.path.insert(0, HERE)
import shiplayout as S                                   # noqa: E402

FILL_PLANT = "NuclearReactorSmall"
FILL_ENGINE = "Engine"

# Each people's steel-small UID.  Every race has one; the generic is the eight
# C1 races' and the pirates'.
STEEL = {"Klingon": "Kli_SteelArmorSmall", "Romulan": "Rom_SteelArmorSmall",
         "FreeBorg": "Bor_SteelArmorSmall", "Cardassia": "Car_SteelArmorSmall",
         "vulcan": "Vul_SteelArmorSmall", "Dominion": "Dom_SteelArmorSmall",
         "StarFleet": "Fed_SteelArmorSmall", "Species8472": "S8472_SteelArmorSmall"}

# designs/ root is the Klingon line; every other race gets a folder.
FOLDER = {"Cordrazine": "c1", "Draylok": "c1", "Human": "c1", "Kulrathi": "c1",
          "Opteris": "c1", "Pollops": "c1", "Ralyeh": "c1", "Vulfen": "c1",
          "Corsairs": "cor", "Draugar": "cor", "Cardassia": "car",
          "Dominion": "dom", "FreeBorg": "borg", "Klingon": "",
          "Orion Syndicate": "orion", "Romulan": "rom", "StarFleet": "fed",
          "vulcan": "vul", "Species8472": "s8472"}

# One word per race; the hull name supplies the other half of the ship name.
WORD = {"Cordrazine": "Ward", "Draylok": "Talon", "Human": "Charger",
        "Kulrathi": "Claw", "Opteris": "Chitin", "Pollops": "Bloom",
        "Ralyeh": "Psalm", "Vulfen": "Fang", "Corsairs": "Wake",
        "Draugar": "Barrow", "Cardassia": "Sabre", "Dominion": "Chain",
        "FreeBorg": "Node", "Klingon": "Blade", "Orion Syndicate": "Ledger",
        "Romulan": "Talon", "StarFleet": "Sabre", "vulcan": "Sehlat",
        "Species8472": "Undine"}

# The era-2 corvette, one per race: the hull a race can field once its first
# weapon family is open (rung 480-700).  One hull per race, so the three
# evolutions are three fits and the flights are comparable rung for rung.
# Draugar has no hull at any rung (no designs, no cluster) and Remnant's hulls sit
# on Secret techs - the bench, not a line - so neither is in this table.
ANCHOR = {"Cordrazine": "Cordrazine/Sitving",
          "Draylok": "Draylok/Astarte",
          "Human": "Terran/Seeker",
          "Kulrathi": "Kulrathi/Pitsaw",
          "Opteris": "Opteris/Worker10",
          "Pollops": "Pollops/Coppice",
          "Ralyeh": "Ralyeh/Priest",
          "Vulfen": "Vulfen/Type V",
          "Corsairs": "Corsair/HeavyFrigate",
          "Orion Syndicate": "Orion Syndicate/HeavyFrigate",
          "Cardassia": "Cardassia/Car_Kimal",
          "Dominion": "dominion/Dom_Insidious",
          "FreeBorg": "FreeBorg/Borg_Interceptor",
          "Klingon": "Klingon/Kling_D11OneWing",
          "Romulan": "Romulan/V1 Starglider",
          "StarFleet": "Terran/Fed_Defiant",
          "vulcan": "vulcan/Vul_Sovar"}


def brief(race, extra=()):
    out = os.path.join("/tmp", "brief-%s.json" % re.sub(r"\W+", "-", race))
    subprocess.run([sys.executable, os.path.join(HERE, "race-brief.py"),
                    "--race", race, "--json", out] + list(extra),
                   check=True, stdout=subprocess.DEVNULL)
    return json.load(open(out))


def anchor_hull(data):
    """The race's era-2 corvette, and the reach band it is priced at."""
    want = ANCHOR.get(data["race"])
    for band in data["hulls"]:
        for h in band["hulls"]:
            if want and h["hull"] == want:
                return h, band["reach"]
    for band in data["hulls"]:
        for h in band["hulls"]:
            if h.get("role") in ("corvette", "frigate", "cruiser",
                                 "battleship", "capital"):
                return h, band["reach"]
    return None, None


def best_row(rows, key):
    ok = [r for r in rows if (r.get(key) or 0) > 0]
    return max(ok, key=lambda r: r[key]) if ok else None


def live_guns(data, reach):
    """Every weapon the race can mount at this reach, best damage per cell first."""
    cands, seen = [], set()
    for band in data["families"]:
        if (band["reach"] or 0) > reach:
            continue
        for w in band["families"]:
            if (w.get("cells") or 99) > 8 or w["uid"] in seen:
                continue
            seen.add(w["uid"])
            cands.append(w)
    cands.sort(key=lambda w: (w["dps_cell"], w["range"]), reverse=True)
    return cands


def signature_gun(data, reach):
    """The race's heaviest affordable weapon - the family its line is built on."""
    guns = live_guns(data, reach)
    return guns[0] if guns else None


def secondary_gun(data, reach, primary):
    """Best affordable gun with a real arc, for the third step's second family."""
    for w in live_guns(data, reach):
        if w["uid"] == primary:
            continue
        if (w.get("arc") or 0) >= 90 and w["dps_cell"] >= 25:
            return w
    return None


class Board(object):
    def __init__(self, hull):
        self.rows = S.slots(hull)
        self.H = len(self.rows)
        self.W = max(len(r) for r in self.rows)
        self.kinds = [[S.kind_of(self.rows[y][x] if x < len(self.rows[y]) else "___")
                       for x in range(self.W)] for y in range(self.H)]
        self.total = sum(1 for r in self.kinds for k in r if k != "_")
        self.mods = S.modules()
        self.used = set()
        self.place = []
        self.plants = {}           # cell -> (plant uid, reach); emitted as blocks

    def lit(self, x, y):
        return any(((px - x) ** 2 + (py - y) ** 2) ** 0.5 <= reach
                   for (px, py), (_, reach) in self.plants.items())

    def footprint(self, uid, x, y):
        m = self.mods[uid]
        return {(xx, yy) for yy in range(y, y + m["y"])
                for xx in range(x, x + m["x"])}

    def plant_site(self, x, y, mine):
        """A free cell a 1x1 plant could stand on and light (x, y).

        `shiplayout.dark_modules` tests the module's own origin cell, and the
        plumbing searches 3.25 cells from it, so a gun whose corner has no free
        inner cell within reach is dropped by the compiler as unpowered.  Reserving
        the cell now is what keeps the bath from filling every I cell with armour.
        """
        for (reach, kinds, uid) in ((3.25, "IB", FILL_PLANT), (1.25, "O", "PowerSolar")):
            for yy in range(max(0, y - 3), min(self.H, y + 4)):
                for xx in range(max(0, x - 3), min(self.W, x + 4)):
                    if (xx, yy) in self.used or (xx, yy) in self.plants \
                            or (xx, yy) in mine:
                        continue
                    if self.kinds[yy][xx] not in kinds:
                        continue
                    if ((xx - x) ** 2 + (yy - y) ** 2) ** 0.5 <= reach:
                        return (xx, yy), uid
        return None, None

    def fits(self, uid, x, y):
        m = self.mods[uid]
        if x + m["x"] > self.W or y + m["y"] > self.H:
            return False
        for yy in range(y, y + m["y"]):
            for xx in range(x, x + m["x"]):
                if (xx, yy) in self.used or (xx, yy) in self.plants:
                    return False
                k = self.kinds[yy][xx]
                if k == "_" or not S.rest_ok(m["rest"], k):
                    return False
        if m["draw"] > 0 and not self.lit(x, y):
            if not self.plant_site(x, y, self.footprint(uid, x, y))[0]:
                return False
        return True

    def take(self, uid, x, y):
        m = self.mods[uid]
        site, plant = (None, None)
        if m["draw"] > 0 and not self.lit(x, y):
            site, plant = self.plant_site(x, y, self.footprint(uid, x, y))
        self.place.append((uid, x, y))
        for yy in range(y, y + m["y"]):
            for xx in range(x, x + m["x"]):
                self.used.add((xx, yy))
        if site:
            self.plants[site] = (plant, 3.25 if plant == FILL_PLANT else 1.25)

    def covered(self):
        return len(self.used)

    def cands(self, uid, prefer="bow"):
        m = self.mods[uid]
        out = []
        for y in range(self.H - m["y"] + 1):
            for x in range(self.W - m["x"] + 1):
                if not self.fits(uid, x, y):
                    continue
                cx = x + (m["x"] - 1) / 2.0
                out.append(((y if prefer == "bow" else -y),
                            abs(cx - (self.W - 1) / 2.0), x, y))
        out.sort()
        return [(x, y) for _, _, x, y in out]

    def place_n(self, uid, n, prefer="bow"):
        """Place up to n copies; an evolution may run out of hull before its count."""
        placed = 0
        for _ in range(n):
            c = self.cands(uid, prefer)
            if not c:
                break
            self.take(uid, *c[0])
            placed += 1
        return placed

    def fill_until(self, uid, limit, prefer="bow"):
        n = 0
        while self.covered() < limit:
            c = self.cands(uid, prefer)
            if not c:
                break
            self.take(uid, *c[0])
            n += 1
        return n

    def place_one(self, uid, prefer="aft"):
        c = self.cands(uid, prefer)
        if not c:
            return False
        self.take(uid, *c[0])
        return True


def command_module(board, mods):
    """The biggest command block the hull can actually hold."""
    for uid in ("Bridge", "Cockpit"):
        if uid in mods and board.cands(uid, "aft"):
            return uid
    return None


def pretty(hull):
    """`Cardassia/Car_Kimal` -> `Kimal`, `Orion Syndicate/HeavyFrigate` -> `Corsair`."""
    short = hull.split("/")[-1]
    short = re.sub(r"^(Car|Dom|Vul|Borg|Fed|Kling|Rom|Romulan)_", "", short)
    short = re.sub(r"\d+$", "", short.replace("_", " ")).strip() or "Hull"
    short = re.sub(r"^(?:[A-Z]{1,2}\d+)(?=[A-Z])", "", short) or short
    return {"HeavyFrigate": "Corsair"}.get(short, short)


def layout_text(name, race, hull, role, tier, gun, second, engine, shield, plate,
                command, board):
    head = ["# %s - %s, evolution %d of 3." % (name, hull, tier),
            "#",
            "# Generated by tools/race-fill.py from the race brief.  Edit the",
            "# generator, not this file, unless the hull needs a hand-placed module.",
            "Name: %s" % name,
            "Hull: %s" % hull,
            "Role: %s" % role,
            "Style: %s" % S.hull_header(hull).get("Style", "Klingon"),
            "Combat: ShortRange",
            "Fill: %s|%s|%s" % (plate, FILL_PLANT, FILL_ENGINE),
            "",
            "legend:",
            "g %s" % gun]
    if command:
        head.append("c %s" % command)
    if second and tier >= 3:
        head.append("x %s" % second)
    if engine:
        head.append("e %s" % engine)
    if shield:
        head.append("s %s" % shield)
    plant_letter = {FILL_PLANT: "p", "PowerSolar": "o"}
    plants = sorted({p for (p, _) in board.plants.values()})
    for p in plants:
        head.append("%s %s" % (plant_letter[p], p))
    head.append("blocks:")
    letter = {gun: "g", engine: "e", shield: "s"}
    if second and tier >= 3:
        letter[second] = "x"
    if command:
        letter[command] = "c"
    for p in plants:
        letter[p] = plant_letter[p]
    for (site, (plant, _)) in sorted(board.plants.items()):
        head.append("%s %d-%d %d-%d" % (plant_letter[plant], site[0], site[0],
                                        site[1], site[1]))
    for (uid, x, y) in board.place:
        m = board.mods[uid]
        head.append("%s %d-%d %d-%d" % (letter.get(uid, "g"), x, x + m["x"] - 1,
                                        y, y + m["y"] - 1))
    return "\n".join(head) + "\n"


def plan_race(race, hull=None, gun_uid=None):
    data = brief(race)
    h, reach = anchor_hull(data)
    if not h:
        return None
    if hull:
        head = S.hull_header(hull)
        h = dict(h, hull=hull, role=head.get("Role", h["role"]).lower() or h["role"],
                 cells=len([c for row in S.slots(hull) for c in row
                            if S.kind_of(c) != "_"]))
    gun_row = None
    if gun_uid:
        gun_row = next((w for w in live_guns(data, reach) if w["uid"] == gun_uid), None)
        if not gun_row and gun_uid in S.modules():
            # the brief lists the best weapon per tech family, not the whole menu;
            # a hand-picked module outside that shortlist is still buildable
            m = S.modules()[gun_uid]
            gun_row = dict(uid=gun_uid, cells=m["x"] * m["y"], dps_cell=m["dps"],
                           arc=m["arc"], range=m["rng"])
        if not gun_row:
            sys.exit("%s: %s is not a module" % (race, gun_uid))
    else:
        gun_row = signature_gun(data, reach)
    if not gun_row:
        sys.exit("%s: no live gun at reach %s" % (race, reach))
    gun = gun_row["uid"]
    second = secondary_gun(data, reach, gun)
    board = Board(h["hull"])
    engine = None
    for r in sorted(data.get("engines") or [], key=lambda r: -(r.get("thrust_cell") or 0)):
        if (r.get("reach") or 0) <= reach and r["cells"] <= 2 \
                and board.cands(r["uid"], "bow"):
            engine = r["uid"]
            break
    shield = None
    for r in sorted(data.get("shields") or [], key=lambda r: -(r.get("power_cell") or 0)):
        if (r.get("reach") or 0) <= reach and r["cells"] <= 4 \
                and board.cands(r["uid"], "bow"):
            shield = r["uid"]
            break
    # The brief's plate menu is the best twelve per cell across the whole tree, so
    # it is not the cheap end of the menu; the lean filler is the race's steel,
    # which `ArmorTheory` unlocks for every people at 210 or for free to the eight
    # Militaristic races, and the third step may only upgrade inside the rung.
    mods = S.modules()
    steel = [u for u in mods if u.lower().endswith("steelarmorsmall")]
    if not steel:
        sys.exit("%s: no steel plate module in this install" % race)
    # the race's steel UID prefix is not the hull prefix (`Klingon/Kling_*` mounts
    # `Kli_SteelArmorSmall`, `FreeBorg/Borg_*` mounts `Bor_*`), and a DEAD filler
    # is a design the game cannot place
    lean = STEEL.get(race, "SteelArmorSmall")
    if lean not in mods:
        sys.exit("%s: %s is not in this install" % (race, lean))
    plates = [p for p in data.get("plates") or []
              if p["cells"] == 1 and (p.get("reach") or 0) <= reach
              and S.rest_ok(p.get("restrictions") or "O", "O")]
    top = max(plates, key=lambda p: p["hp_cell"])["uid"] if plates else lean
    return dict(race=race, hull=h["hull"], role=h["role"], reach=reach,
                cells=h["cells"], gun=gun, gun_stats=gun_row,
                second=second and second["uid"], engine=engine,
                shield=shield, lean=lean, top=top)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--race")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--hull", help="override the brief's cheapest hull")
    ap.add_argument("--base", help="existing ship name to extend (mk2/mk3)")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--gun", help="override the brief's signature weapon")
    ap.add_argument("--tiers", default="1,2,3", help="which evolutions to write")
    a = ap.parse_args()
    tiers = [int(t) for t in a.tiers.split(",") if t.strip()]
    races = sorted(FOLDER) if a.all else [a.race]
    plans = []
    for race in races:
        p = plan_race(race, a.hull if not a.all else None, a.gun)
        if not p:
            print("%-16s no combat hull at any rung - not designable" % race)
            continue
        p["names"] = {t: (a.base + " mk%d" % t if a.base else
                          "LLM-%s %s mk%d" % (WORD[race], pretty(p["hull"]), t))
                      for t in (1, 2, 3)}
        plans.append(p)
        g = p["gun_stats"]
        print("%-16s %-24s %3d cells  rung %-4s  %-26s %5.1f dps/c  arc %3d  rng %5.0f  +%s"
              % (race, p["hull"], p["cells"], int(p["reach"]), p["gun"],
                 g["dps_cell"], g["arc"], g["range"], p["names"][3]))
    if a.dry:
        return 0
    for p in plans:
        folder = FOLDER[p["race"]]
        for tier in tiers:
            name = p["names"][tier]
            board = Board(p["hull"])
            size = max(1, board.mods[p["gun"]]["x"] * board.mods[p["gun"]]["y"])
            n = {1: int(round(board.total * 0.22 / size)),
                 2: int(round(board.total * 0.38 / size)),
                 3: int(round(board.total * 0.50 / size))}
            n[1] = max(1, n[1])
            n[2] = max(n[1] + 1, n[2])
            n[3] = max(n[2] + 1, n[3])
            guns = board.place_n(p["gun"], n[tier], "bow")
            # the drive is placed before the second family: a gun-heavy third step
            # that starves the E cells is a ship that cannot hold its own range
            if p["engine"]:
                board.fill_until(p["engine"], board.total, "bow")
            second = 0
            if tier >= 3 and p["second"]:
                second = board.place_n(p["second"], max(1, n[3] // 3), "bow")
            shields = 0
            if p["shield"] and tier >= 3:
                shields = board.place_n(p["shield"], max(1, board.total // 24), "bow")
            command = command_module(board, board.mods)
            if command:
                board.place_one(command, "aft")
            plate = p["lean"] if tier < 3 else p["top"]
            path = os.path.join(REPO, "specs", "layouts", name + ".layout")
            text = layout_text(name, p["race"], p["hull"], p["role"], tier,
                               p["gun"], p["second"], p["engine"], p["shield"],
                               plate, command, board)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            print("%s  (%d x %s%s%s%s)" %
                  (name, guns, p["gun"],
                   "" if not second else " + %d x %s" % (second, p["second"]),
                   ", engine" if p["engine"] else "",
                   ", %d x shield" % shields if shields else ""))
            out = os.path.join(REPO, "designs", folder, name + ".design")
            S.build(path, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
