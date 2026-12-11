#!/usr/bin/env python3
"""After-action report for flown STSA designs, in the line's ladder format.

A flight log answers "who won"; it does not answer "was this a fair fight".
This reads the arena's duel JSONs and prints the flown designs as the research
groups the line is reported in (`tools/line-groups.py`):

    ┌────────────────┬─────┬────────────────────────────────┬──────────┬──────────┬──────────┬────────────┬──────┬────────┐
    │ group          │ ships │ designs                        │ new mod  │ new hull │ new all  │ record     │ PD   │ hangar │
    ├────────────────┼─────┼────────────────────────────────┼──────────┼──────────┼──────────┼────────────┼──────┼────────┤
    │ G13 BLOODWING  │ 1   │ LLM Fek'Lhr Bloodwing mk1 [CC] │ 6,480    │ 4,000    │ 10,480   │ 6W 2D 6L   │ 42   │ -/-/0  │
    └────────────────┴─────┴────────────────────────────────┴──────────┴──────────┴──────────┴────────────┴──────┴────────┘

- **group** is the design's own module-only research closure, labelled G0..G16
  exactly as the line is labelled, so a report reads against the line.
- **new mod / new hull / new all** are that group's marginals on the line: the
  nodes in no earlier group, each priced once. They are the line's numbers, not
  the flown subset's, so a four-ship report still quotes what the ladder pays at
  that step.
- **record** is scored on the last sample's `HealthPercent`, +-5% = draw, because
  the duel's `Winner`/`EndReason` contradict the samples.

The report is for the **empire under test** (`--race`), and every flight is
scored from that empire's seat. Both empires are technically under test, but the
one already flown keeps its own report, so a Klingon-vs-StarFleet duel adds one
flight to the StarFleet report and one to the Klingon one, never both to either.
When a flight is between two ships of the empire under test - the line sparring
with itself - it is recorded for **both** seats, so each design's own record is
complete, and the header says how many flights did that.

A ship's empire is read from its **hull** (`Terran/Fed_Akira` is StarFleet,
`Klingon/Kling_D12Brel` Klingon), by the mod's hull-name prefixes - not from the
duel's `Empire` field, which is only the A/B slot marker, so every log calls side
A "The United Federation" and side B "Cardassia" whatever is flying. Design-name
prefixes never choose a side; they only keep the empire's stock ships out of its
record.
- **PD** is the sum of `MissileKills` on our side - projectiles and fighters
  intercepted.
- **hangar** is kills/captures/launches. The harness logs launches and fighter
  damage, but no kill or capture count, so k and c print `-` rather than a
  made-up zero.

Under the table each design keeps its matchup detail: the opponent, the role the
duel derived for it, the opponent's rung, `excl` (node costs for techs this
design needs that the opponent does not), flights, W-D-L, PD kills and mean final
health for both sides.

Every design an agent builds is named `LLM ...`. Logs written before that rule
say `KL ...`; both prefixes count as ours, and the report prints the LLM name.
The empire's stock ships (`Klingon_Prototype`, `Defiant mk1b`) are the empire's
too but not its line, so `--ours` keeps them out of the record; they still show
as opponents.

    python3 tools/aar.py                                  # every Klingon duel found
    python3 tools/aar.py --race StarFleet --tag lan-      # the Fed line's report
    python3 tools/aar.py --tag fek-,c9-,qeh-,neg-         # one batch
    python3 tools/aar.py --tag c9- --json
"""

import os, argparse
import datetime as dt
import glob
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get('STSA_SHIP_REPO') or (os.path.expanduser('~/Code/STSA-Ship') if os.path.isdir(os.path.expanduser('~/Code/STSA-Ship')) else os.path.dirname(HERE))
DRAW = 0.05
# Where each empire's line designs live under designs/ (line-groups takes --glob).
RACE_DIRS = {"Klingon": "", "StarFleet": "fed", "Cardassia": "car",
             "Human": "c1", "Cordrazine": "c1", "vulcan": "vul", "Romulan": "rom",
             "Corsairs": "cor", "Draylok": "c1", "Kulrathi": "c1",
             "Opteris": "c1", "Pollops": "c1", "Ralyeh": "c1", "Vulfen": "c1",
             "Dominion": "dom", "FreeBorg": "borg", "Orion Syndicate": "orion"}

# Hull folders that do not spell the race's file name: `Races/Human.xml` is
# `ShipType Terran`, so its hulls are filed under `Terran/` and a Terran hull
# with no racial prefix (`Terran/Hunter`) would otherwise belong to no race.
FOLDER_RACE = {"Terran": "Human", "Corsair": "Corsairs", "dominion": "Dominion"}

# Hull file names per empire (as in `Terran/Fed_Akira`), the mod's own prefixes.
# A hull outside this map belongs to the folder it is filed under.
HULL_PREFIX = {"Klingon": ("kling",), "Cardassia": ("car_",), "Romulan": ("rom",),
               "StarFleet": ("fed_",), "vulcan": ("vul_",), "dominion": ("dom_"),
               "FreeBorg": ("borg",), "Cordrazine": ("cord",), "Draylok": ("dray")}


# Hull-folder names that are not the race file's capitalisation (`Races/Dominion.xml`
# is `ShipType dominion`, so its hulls are filed under `dominion/`).
RACE_CANON = {"dominion": "Dominion"}


def hull_empire(hull):
    """The empire a duel hull belongs to, by its file name, else its folder."""
    folder, _, name = hull.partition("/")
    small = (name or folder).lower()
    for race, prefixes in HULL_PREFIX.items():
        if small.startswith(prefixes):
            return RACE_CANON.get(race, race)
    return FOLDER_RACE.get(folder, folder)


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    saved = sys.argv
    sys.argv = [name]
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.argv = saved
    return mod


def norm(name):
    """The LLM- name for a design, whichever tag its log was written under."""
    if name.startswith("KL "):
        return "LLM-" + name[3:]
    return "LLM-" + name[4:] if name.startswith("LLM ") else name


def seats_of(d, race):
    """Which sides of the duel are the empire under test's, by hull."""
    return [s for s in ("A", "B")
            if hull_empire(d.get("Ship" + s, {}).get("Hull", "")) == race]


def pick_side(d, race):
    """The seats this duel is scored from: the empire under test's own.

    One seat for a cross-empire flight, two when both ships belong to the empire
    under test (the line sparring with itself), so each design keeps a complete
    record; a duel with no ship of the empire is not scored here at all.
    """
    seats = seats_of(d, race)
    if len(seats) == 2:
        return [("A", "B", True), ("B", "A", True)]
    if len(seats) == 1:
        side = seats[0]
        return [(side, "B" if side == "A" else "A", False)]
    return []


def score(d, side, other):
    s = d["Samples"][-1]
    hp, hpo = s[side]["HealthPercent"], s[other]["HealthPercent"]
    if hp - hpo > DRAW:
        return "W", hp, hpo
    if hpo - hp > DRAW:
        return "L", hp, hpo
    return "D", hp, hpo


def ours(name, prefixes):
    """Is this one of the line's own designs, not the empire's stock ships?"""
    return not prefixes or any(name.startswith(p) for p in prefixes)


def damage(d, side, other):
    """Modified damage this seat dealt and took, from the per-weapon ledger.

    An unwinnable matchup still says something when the ship is landing hits, and
    final health alone cannot tell a 90 s stalemate from a ship that never fired:
    `DamageByWeaponAndDefence` carries one row per (attacker weapon, victim
    defence) pair with the `Modified` total, so the exchange rate is read off it.
    """
    dealt = taken = 0.0
    for e in d.get("DamageByWeaponAndDefence") or []:
        m = float(e.get("Modified") or 0)
        if str(e.get("Attacker") or "")[:1] == side:
            dealt += m
        if str(e.get("Victim") or "")[:1] == side:
            taken += m
    return dealt, taken


def pd_kills(d, side):
    return sum(int(r.get("MissileKills") or 0) for r in d.get("Weapons") or []
               if str(r.get("Attacker", ""))[:1] == side)


def hangar(d, side, design):
    launches = 0
    for c in d.get("Carriers") or []:
        if c.get("Side") != side or c.get("Design") != design:
            continue
        for h in c.get("Hangars") or []:
            for l in h.get("Launched") or []:
                launches += int(l.get("Launches") or 0)
    return launches


class Prices:
    """One tech-line view, used for every ship in the log."""

    def __init__(self, install, mod, race):
        tl = _load("techline", "tech-line.py")
        self.view = tl.default_view(install)
        self.L = tl.Line(self.view, mod, race)
        self.race = race
        self._cache = {}

    def tech(self, name):
        if name not in self._cache:
            t = self.L.techs.get(name)
            if not t:
                self._cache[name] = (None, None)
            else:
                r = self.L.reach.get(name)
                price = 0 if t["state"] != "tree" else self.L.actual(t["cost"])
                self._cache[name] = (r, price)
        return self._cache[name]

    def ship(self, block):
        """Rung, hull rung, closure bill and tech set for one duel Ship block."""
        hull = block.get("Hull", "")
        techs = list(block.get("TechsNeeded") or [])
        rung = max((self.tech(t)[0] or 0 for t in techs), default=None)
        bill = sum(self.tech(t)[1] or 0 for t in techs)
        hull_cost = None
        for t in techs:
            row = self.L.techs.get(t)
            if not row:
                continue
            if any(name == hull for name, _ in row["hulls"]):
                r = self.L.reach.get(t)
                if r is not None and (hull_cost is None or r < hull_cost):
                    hull_cost = r
        return dict(rung=rung, hull_cost=hull_cost, bill=bill,
                    techs=set(techs), hull=hull,
                    role=block.get("Role", ""), design=block.get("Design", ""))

    def exclusive(self, mine, theirs):
        return sum(self.tech(t)[1] or 0 for t in mine - theirs)


def block_key(L, block):
    """Module and hull closure cost of a duel Ship block (no design file needed)."""
    nodes, best = set(), None
    for t in block.get("TechsNeeded") or []:
        row = L.line.techs.get(t)
        if not row:
            continue
        nodes |= L.chain(t)
        if any(n == block.get("Hull") for n, _ in row["hulls"]):
            r = L.line.reach.get(t)
            if r is not None and (best is None or r < best[0]):
                best = (r, t)
    hull_nodes = set(L.chain(best[1])) if best else set()
    return L.cost(nodes - hull_nodes), L.cost(hull_nodes)


def load_logs(pattern, tags, since):
    keep = {}
    for path in sorted(glob.glob(pattern)):
        try:
            d = json.load(open(path, encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        tag = d.get("Tag") or ""
        if tags and not any(tag.startswith(p) for p in tags):
            continue
        if since:
            stamp = d.get("GeneratedAt") or ""
            try:
                when = dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            except ValueError:
                continue
            if when < since:
                continue
        # A tag is one flight; repeated batches reuse it. Keep the newest run.
        prev = keep.get(tag)
        if prev is None or (d.get("GeneratedAt") or "") > (prev.get("GeneratedAt") or ""):
            keep[tag] = d
    return sorted(keep.values(), key=lambda d: d.get("GeneratedAt") or "")


def fmt_reach(v):
    return "-" if v is None else f"{v:,.0f}"


def box(headers, rows, aligns):
    widths = [max([len(str(headers[i]))] + [len(str(r[i])) for r in rows])
              for i in range(len(headers))]

    def rule(left, mid, right):
        return left + mid.join("─" * (w + 2) for w in widths) + right

    def line(cells):
        out = []
        for cell, w, a in zip(cells, widths, aligns):
            cell = str(cell)
            out.append(cell.rjust(w) if a == "r" else cell.ljust(w))
        return "│ " + " │ ".join(out) + " │"

    lines = [rule("┌", "┬", "┐"), line(headers), rule("├", "┼", "┤")]
    lines += [line(r) for r in rows]
    lines.append(rule("└", "┴", "┘"))
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--glob", default=os.path.join(
        REPO, "stardrives", "stardrive*", "combat-data", "duel-*.json"))
    ap.add_argument("--tag", default="", help="comma-separated tag prefixes")
    ap.add_argument("--since", help="only duels at/after this ISO time")
    ap.add_argument("--ours", default="LLM,LLM-,KL",
                    help="design-name prefixes kept as ours inside the empire "
                         "under test - its own line, not its stock ships "
                         "(default LLM,LLM-,KL; empty keeps every hull of it)")
    ap.add_argument("--install", default=os.path.join(
        REPO, "stardrives", "stardrive1", "game"))
    ap.add_argument("--race", default="Klingon",
                    help="empire under test: its ships are ours, its tech line "
                         "prices the groups (default Klingon)")
    ap.add_argument("--mod", default="Star Trek")
    ap.add_argument("--designs", default=None,
                    help="line files to price groups against (default: this "
                         "race's designs, e.g. fed/LLM-*.design for StarFleet)")
    ap.add_argument("--json", action="store_true", help="machine-readable rows")
    a = ap.parse_args()

    if a.designs is None:
        sub = RACE_DIRS.get(a.race, "")
        a.designs = os.path.join(sub, "LLM-*.design") if sub else "LLM-*.design"

    tags = [t.strip() for t in a.tag.split(",") if t.strip()]
    since = None
    if a.since:
        since = dt.datetime.fromisoformat(a.since).replace(tzinfo=dt.timezone.utc)
    duels = load_logs(a.glob, tags, since)
    prefixes = tuple(x for x in a.ours.split(",") if x.strip())

    P = Prices(a.install, a.mod, a.race)
    lg = _load("linegroups", "line-groups.py")
    lg.LABELS = lg.LABEL_SETS.get(a.race, lg.LABELS)
    L = lg.Ladder(a.install, a.race)
    line = L.marginals(L.groups(L.rows(a.designs)))
    marg_by_key = {round(g["key"]): g for g in line}
    line_by_name = {r["name"]: r for g in line for r in g["rows"]}

    rows, skipped, spar, flights = [], 0, 0, 0
    for d in duels:
        seats = pick_side(d, a.race)
        gained = 0
        for side, other, _spar in seats:
            mine = P.ship(d["Ship" + side])
            if not ours(mine["design"], prefixes):
                continue
            gained += 1
            theirs = P.ship(d["Ship" + other])
            res, hp, hpo = score(d, side, other)
            own_mod, own_hull = block_key(L, d["Ship" + side])
            row = line_by_name.get(norm(mine["design"]))
            rows.append(dict(
                tag=d.get("Tag", ""), at=d.get("GeneratedAt", ""),
                design=mine["design"], role=mine["role"], hull=mine["hull"],
                rung=mine["rung"], hull_cost=mine["hull_cost"], bill=mine["bill"],
                opponent=theirs["design"], opp_role=theirs["role"],
                opp_hull=theirs["hull"], opp_rung=theirs["rung"],
                opp_bill=theirs["bill"],
                excl=P.exclusive(mine["techs"], theirs["techs"]),
                opp_excl=P.exclusive(theirs["techs"], mine["techs"]),
                result=res, hp=hp, opp_hp=hpo, spar=_spar,
                dealt=damage(d, side, other)[0],
                taken=damage(d, side, other)[1],
                pd=pd_kills(d, side), launches=hangar(d, side, mine["design"]),
                duration=d.get("Duration"),
                key=row["key"] if row else own_mod,
                code=(row["code"] if row else
                      lg.CODE.get(mine["hull"].split("/")[-1], "??")),
                own_mod=own_mod, own_hull=own_hull))
        if not gained:
            skipped += 1
            continue
        flights += 1
        if len(seats) > 1 and gained > 1:
            spar += 1
    if not rows:
        print(f"no duels with the {a.race} in them"
              + (f" for tag {','.join(tags)}" if tags else ""))
        return 1

    if a.json:
        print(json.dumps(rows, indent=1))
        return 0

    # One ship record per design, then the line's groups, then the matchups.
    by_design = {}
    for r in rows:
        by_design.setdefault(r["design"], []).append(r)
    ships = []
    for name, rs in by_design.items():
        s = dict(rs[0])
        s["w"] = sum(r["result"] == "W" for r in rs)
        s["l"] = sum(r["result"] == "L" for r in rs)
        s["d"] = sum(r["result"] == "D" for r in rs)
        s["pd"] = sum(r["pd"] for r in rs)
        s["launches"] = sum(r["launches"] for r in rs)
        s["flights"] = len(rs)
        ships.append(s)

    print(f"{flights} flights, {len(ships)} of ours, {a.race} under test"
          + (f" ({spar} sparring, scored for both seats)" if spar else "")
          + (f" ({skipped} duel(s) without the {a.race})" if skipped else "")
          + f", scored on the last sample (draw within +-{DRAW:.0%})\n")

    groups = {}
    for s in ships:
        groups.setdefault(round(s["key"]), []).append(s)

    table = []
    for key in sorted(groups):
        g = groups[key]
        marg = marg_by_key.get(key)
        gm = marg["mod"] if marg else sum(s["own_mod"] for s in g)
        gh = marg["hull"] if marg else sum(s["own_hull"] for s in g)
        label = lg.LABELS.get(key, f"G? {key:,}")
        designs = " | ".join(f"{norm(s['design'])} [{s['code']}]" for s in g)
        w = sum(s["w"] for s in g)
        d = sum(s["d"] for s in g)
        l = sum(s["l"] for s in g)
        dead = f"{marg['dead']:,.0f}" if marg else "-"
        table.append([label, len(g), designs, f"{gm:,.0f}", f"{gh:,.0f}",
                      f"{gm + gh:,.0f}", dead, f"{w}W {d}D {l}L",
                      sum(s["pd"] for s in g), f"-/-/{sum(s['launches'] for s in g)}"])

    print(box(["group", "ships", "designs", "new mod", "new hull", "new all",
               "dead-end", "record", "PD", "hangar"],
              table, "lrlrrrrlrl"))
    print(f"\n{len(ships)} design(s) in {len(table)} of the line's {len(line)} groups; "
          "marginals are the line's, not the flown subset's.")

    for key in sorted(groups):
        for s in sorted(groups[key], key=lambda x: (x["role"], x["hull"])):
            mods = ("-" if s["rung"] is None or s["hull_cost"] is None
                    else fmt_reach(s["rung"] - s["hull_cost"]))
            print(f"\n{norm(s['design'])} - {s['role'] or '?'}, {s['hull'] or '?'}")
            print(f"  {lg.LABELS.get(key, f'G? {key:,}')}"
                  f"  rung {fmt_reach(s['rung'])}"
                  f"  hull {fmt_reach(s['hull_cost'])}  modules +{mods}"
                  f"  bill {fmt_reach(s['bill'])}")
            print(f"  {s['w']}W {s['d']}D {s['l']}L"
                  f"  PD {s['pd']}"
                  f"  hangar -/-/{s['launches']}")
            print(f"  {'vs':34}{'role':>11}{'rung':>7}{'excl':>8}{'n':>3}"
                  f"{'W-D-L':>8}{'PD':>5}  {'hp%':>6}{'opp%':>6}"
                  f"{'dmg for/against':>19}{'x':>6}")
            by_opp = {}
            for r in rows:
                if r["design"] == s["design"]:
                    by_opp.setdefault(r["opponent"], []).append(r)
            for opp, rs in sorted(by_opp.items(),
                                  key=lambda kv: (kv[1][0]["opp_rung"] or 0, kv[0])):
                wins = sum(x["result"] == "W" for x in rs)
                loss = sum(x["result"] == "L" for x in rs)
                draw = sum(x["result"] == "D" for x in rs)
                hp = sum(x["hp"] for x in rs) / len(rs)
                ohp = sum(x["opp_hp"] for x in rs) / len(rs)
                opp = norm(opp)
                df = sum(x["dealt"] for x in rs)
                dt = sum(x["taken"] for x in rs)
                print(f"  {opp[:34]:34}{(rs[0]['opp_role'] or '?')[:11]:>11}"
                      f"{fmt_reach(rs[0]['opp_rung']):>7}"
                      f"{fmt_reach(rs[0]['excl']):>8}"
                      f"{len(rs):>3}{f'{wins}-{draw}-{loss}':>8}"
                      f"{sum(x['pd'] for x in rs):>5}  {hp*100:6.1f}{ohp*100:6.1f}"
                      f"{(f'{df:,.0f}/{dt:,.0f}'):>19}"
                      f"{(df / dt if dt else 0):6.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
