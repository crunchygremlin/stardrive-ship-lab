#!/usr/bin/env python3
"""Crawl every researchable race up its own hull ladder, against the Remnant bench.

A line answers "what is the next ship"; a crawl answers "does the race keep
improving".  For each race this walks the brief's hull bands from rung 0 to the
top hull, plus one end-of-tree fit at the race's highest affordable module, builds
one design per band with the best fit that rung can field, and flies it against
the same three static Remnant ships in both seats.

The score is the damage exchange, not the win column: the bench is deliberately
uneven, so `W-D-L` is a coin flip and `dealt` / `taken` is what moves.  `taken` is
also read against the hull's own health, because a bigger hull is expected to
absorb more raw damage; what must fall is the share of the hull lost in the fixed
window.  A step passes when dealt does not fall and taken/health does not rise
against the previous rung of the same race.

    python3 tools/tech-crawl.py --plan
    python3 tools/tech-crawl.py --build --races Klingon,Cardassia
    python3 tools/tech-crawl.py --build --all
    python3 tools/tech-crawl.py --spec
    STARDRIVE_COMBAT_LITE=1 bash tools/arena-parallel.sh specs/crawl-all.txt 100 60 4
    python3 tools/tech-crawl.py --score

Designs live in `content/stsa/<race>/<techcluster>/designs/ships/` (the
ship-lab content tree; moved there 2026-12-20) and are copied into every
install's `Mods/Star Trek/ShipDesigns/Crawl/`, which is where the arena loads
them from.
"""
import argparse
import glob
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))          # crawl/
SCRIPTS = os.path.join(os.path.dirname(HERE), "scripts", "stsa")
ROOT = os.path.dirname(HERE)                               # ship-lab repo root
REPO = HERE                                                # crawl/ holds specs/; designs are in ROOT/content/stsa/
SHIP_REPO = os.environ.get('STSA_SHIP_REPO') or os.path.expanduser('~/Code/STSA-Ship')
INSTALLS = sorted(glob.glob(os.path.join(SHIP_REPO, "stardrives", "stardrive[0-9]*")))
BENCH = ("Support Drone", "Medium Ancient Bomber", "Ancient Frigate")
COMBAT = ("corvette", "frigate", "gunboat", "destroyer", "cruiser",
          "battleship", "capital", "carrier")
SECONDS = 60


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rf = _load(os.path.join(SCRIPTS, "race-fill.py"), "race_fill")
S = rf.S
aar = _load(os.path.join(SCRIPTS, "aar.py"), "aar")


BRIEF = {}


def brief(race):
    """The full brief: every hull rung, not race-brief's first six."""
    if race not in BRIEF:
        BRIEF[race] = rf.brief(race, ("--all-rungs",))
    return BRIEF[race]


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


# STSA tech cluster per race (shiplab rule n_mxvicjtp_ee2a0f): designs live at
# ROOT/content/stsa/<race>/<cluster>/designs/ships/<name>.design
# Recorded in shiplab Mosan node n_mxvgpgkj_603569 (mosan: p_mxvgpnkp_370a74).
CLUSTER = {"Cordrazine": "c1", "Draylok": "c1", "Human": "c1", "Kulrathi": "c1",
           "Opteris": "c1", "Pollops": "c1", "Ralyeh": "c1", "Vulfen": "c1",
           "Corsairs": "c2", "Draugar": "c2", "Cardassia": "c3",
           "Dominion": "c4", "FreeBorg": "c5", "Klingon": "c6",
           "Orion Syndicate": "c7", "Remnant": "c8", "Romulan": "c9",
           "StarFleet": "c10", "vulcan": "c11", "Species8472": "c11"}


def design_dir(race):
    return os.path.join(ROOT, "content", "stsa", slug(race), CLUSTER[race],
                        "designs", "ships")


def races():
    """Every race that owns a combat hull. Draugar has none; Remnant is the bench."""
    out = []
    for race in sorted(rf.FOLDER):
        if race in ("Draugar", "Remnant"):
            continue
        data = brief(race)
        if any(b.get("hulls") for b in data.get("hulls") or []):
            out.append(race)
    return out


def bands(data):
    """One step per hull that is the biggest thing the race can field so far.

    A hull band can unlock a smaller ship than the race already has (a 130-cell
    corvette at 600 after a 170-cell frigate at 380), and a crawl that steps down
    cannot ask whether the line improves.  So a step exists only where the largest
    affordable combat hull grows; a smaller or equal hull is a branch, not a rung.
    """
    hulls = []
    for band in data.get("hulls") or []:
        for h in band.get("hulls") or []:
            if (h.get("role") or "").lower() in COMBAT:
                hulls.append((float(band["reach"]), int(h["cells"]), h))
    hulls.sort(key=lambda t: (t[0], -t[1]))
    out, best = [], 0
    for reach, cells, h in hulls:
        if cells <= best:
            continue
        best = cells
        out.append((reach, h["hull"], h["role"], cells))
    return out


def max_reach(data):
    vals = []
    for key in ("families", "plates", "shields", "plants", "engines", "pd", "hulls"):
        for row in data.get(key) or []:
            vals.append(float(row.get("reach") or 0))
            for sub in ("families", "hulls"):
                for x in row.get(sub) or []:
                    vals.append(float(x.get("reach") or 0))
    return max(vals) if vals else 0.0


def rungs(data):
    out = bands(data)
    top = max_reach(data)
    if out and top > out[-1][0] + 1:
        _, hull, role, cells = out[-1]
        out.append((top, hull, role, cells))
    return out


def best_engine(data, reach, board, cells):
    rows = [r for r in data.get("engines") or []
            if (r.get("reach") or 0) <= reach and (r.get("cells") or 99) <= max(2, cells)
            and r.get("uid") in board.mods and board.cands(r["uid"], "bow")]
    if not rows and reach > 0:
        rows = [r for r in data.get("engines") or []
                if (r.get("cells") or 99) <= 6 and r.get("uid") in board.mods
                and board.cands(r["uid"], "bow")]
    return max(rows, key=lambda r: r.get("thrust_cell") or 0)["uid"] if rows else None


def best_shield(data, reach, board, cells):
    rows = [r for r in data.get("shields") or []
            if (r.get("reach") or 0) <= reach and (r.get("cells") or 99) <= 6
            and r.get("uid") in board.mods and board.cands(r["uid"], "bow")]
    return max(rows, key=lambda r: r.get("power_cell") or 0)["uid"] if rows else None


def best_pd(data, reach, board):
    rows = [r for r in data.get("pd") or []
            if (r.get("reach") or 0) <= reach and (r.get("cells") or 99) <= 4
            and r.get("uid") in board.mods and board.cands(r["uid"], "bow")]
    return max(rows, key=lambda r: r.get("dps") or 0)["uid"] if rows else None


def best_plant(data, reach, board):
    """The race's own biggest core this rung can buy.

    The filler plant (a 1x1 `NuclearReactorSmall`) lights guns but cannot feed
    them: FreeBorg's 4,096-cell Cube reported 33 % coverage and a Critical
    `PowerBudget` with 84 of them aboard.  A block core is the module the
    power law asks for (store before flow, and enough flow for the guns), so
    it is placed as its own module, not as filler.
    """
    rows = [r for r in data.get("plants") or []
            if (r.get("reach") or 0) <= reach and r.get("uid") in board.mods
            and board.cands(r["uid"], "bow")]
    return max(rows, key=lambda r: r.get("flow_cell") or 0) if rows else None


def best_plate(data, reach, lean):
    rows = [p for p in data.get("plates") or []
            if p["cells"] == 1 and (p.get("reach") or 0) <= reach]
    rows = [p for p in rows if S.rest_ok(p.get("restrictions") or "O", "O")]
    return max(rows, key=lambda p: p.get("hp_cell") or 0)["uid"] if rows else lean


def guns_at(data, reach):
    """Every affordable weapon, including the big mounts `rf.live_guns` drops."""
    out, seen = [], set()
    for band in data.get("families") or []:
        if (band.get("reach") or 0) > reach:
            continue
        for w in band.get("families") or []:
            if w["uid"] in seen or (w.get("cells") or 99) > 16:
                continue
            seen.add(w["uid"])
            out.append(w)
    out.sort(key=lambda w: (w.get("dps_cell") or 0, w.get("range") or 0), reverse=True)
    return out


def fit(race, reach, hull, role, cells):
    data = brief(race)
    guns = [w for w in guns_at(data, reach)
            if (w.get("arc") or 0) >= 90]
    if not guns:
        sys.exit("%s: no live gun at reach %d" % (race, reach))
    # The brief's dps is per salvo for some families (plasma prices at 700/cell
    # and lands 140), so rank by the compiler's own module dps, weighted by the
    # range the gun can open with.
    mods = S.modules()

    def utility(w):
        m = mods.get(w["uid"]) or {}
        dps = float(m.get("dps") or 0)
        if dps <= 0:
            dps = float(w.get("dps") or 0)
        per_cell = dps / max(1, (w.get("cells") or 1))
        return per_cell * min(w.get("range") or 0, 9000) / 9000.0

    guns.sort(key=utility, reverse=True)
    board = gun = None
    placed = 0
    for cand in guns[:12]:
        trial = rf.Board(hull)
        size = max(1, trial.mods[cand["uid"]]["x"] * trial.mods[cand["uid"]]["y"])
        n = max(2, min(120, int(round(cells * 0.35 / size))))
        got = trial.place_n(cand["uid"], n, "bow")
        if got:
            board, gun, placed = trial, cand, got
            break
    if not board:
        sys.exit("%s: no live gun fits %s" % (race, hull))
    core = best_plant(data, reach, board)
    plant = core["uid"] if core else None
    if core:
        # Demand is the guns: the yard charges every mount at its average fire rate
        # on top of idle draw, and a FreeBorg capital's 100-120 guns ask for 250-300
        # flow each.  A plant count sized to the hull instead (1 per 350 cells) left
        # the Sphere at 53 % and the Pyramid at 66 % - `PowerBudget` Major on both.
        want = placed * 300.0 * 1.15
        board.place_n(plant, max(1, int(math.ceil(want / core["flow"]))), "bow")
    pd = best_pd(data, reach, board)
    if pd:
        board.place_n(pd, max(1, cells // 90), "bow")
    shield = best_shield(data, reach, board, cells)
    if shield:
        board.place_n(shield, max(1, cells // 50), "bow")
    engine = best_engine(data, reach, board, cells)
    if engine:
        board.fill_until(engine, board.total, "bow")
    command = rf.command_module(board, board.mods)
    if command:
        board.place_one(command, "aft")
        if cells >= 700:            # `BackUpCommand` Major without a second bridge
            board.place_one(command, "bow")
    lean = rf.STEEL.get(race, "SteelArmorSmall")
    plate = best_plate(data, reach, lean)
    return dict(race=race, reach=reach, hull=hull, role=role, cells=cells,
                gun=gun["uid"], gun_stats=gun, pd=pd, shield=shield,
                engine=engine, plate=plate, plant=plant, command=command,
                board=board, guns=placed)


def design_name(race, hull, reach):
    return "LLM-%s %s r%d" % (rf.WORD[race], rf.pretty(hull), int(reach))


def build_one(plan):
    name = design_name(plan["race"], plan["hull"], plan["reach"])
    out = os.path.join(design_dir(plan["race"]), name + ".design")
    before = open(out, "rb").read() if os.path.exists(out) else None
    board = plan["board"]
    text = rf.layout_text(name, plan["race"], plan["hull"], plan["role"], 1,
                          plan["gun"], None, plan["engine"], plan["shield"],
                          plan["plate"], plan["command"], board)
    # race-fill has no PD or block-core slot in its legend, so those blocks fall
    # back to the gun letter and their span contradicts the gun's.  Give each its
    # own letter, matched on the block's own coordinates so a same-size gun at
    # another cell is never relabelled.
    for letter, uid in (("d", plan.get("pd")), ("z", plan.get("plant"))):
        if not uid:
            continue
        text = text.replace("legend:\n", "legend:\n%s %s\n" % (letter, uid), 1)
        m = board.mods[uid]
        coords = {"%d-%d %d-%d" % (x, x + m["x"] - 1, y, y + m["y"] - 1)
                  for (u, x, y) in board.place if u == uid}
        out = []
        for ln in text.split("\n"):
            head, _, rest = ln.partition(" ")
            if head == "g" and rest in coords:
                ln = "%s %s" % (letter, rest)
            out.append(ln)
        text = "\n".join(out)
    text = text.replace("evolution 1 of 3", "tech-crawl rung %d" % int(plan["reach"]))
    stance = "Artillery" if (plan["gun_stats"].get("range") or 0) >= 9000 else "ShortRange"
    text = text.replace("Combat: ShortRange", "Combat: %s" % stance)
    out_dir = design_dir(plan["race"])
    os.makedirs(out_dir, exist_ok=True)
    lay = os.path.join(REPO, "specs", "layouts", "crawl-" + slug(name) + ".layout")
    os.makedirs(os.path.dirname(lay), exist_ok=True)
    with open(lay, "w", encoding="utf-8") as fh:
        fh.write(text)
    out = os.path.join(out_dir, name + ".design")
    S.build(lay, out)
    # A build overwrites a committed design in place, so say which ones moved.
    # (mosan: p_mxmm6htr_ce578e)
    if before is None:
        how = "new"
    elif before == open(out, "rb").read():
        how = "same"
    else:
        how = "CHANGED"
    return name, out, how


def install(paths):
    for inst in INSTALLS:
        dst = os.path.join(inst, "game", "Mods", "Star Trek", "ShipDesigns", "Crawl")
        os.makedirs(dst, exist_ok=True)
        for p in paths:
            shutil.copy2(p, os.path.join(dst, os.path.basename(p)))


def clean():
    # Remove only the crawl designs (named from the rungs), never the other
    # designs that share the content tree.
    for race in races():
        for reach, hull, role, cells in rungs(brief(race)):
            p = os.path.join(design_dir(race), design_name(race, hull, reach) + ".design")
            if os.path.exists(p):
                os.remove(p)
    for inst in INSTALLS:
        shutil.rmtree(os.path.join(inst, "game", "Mods", "Star Trek", "ShipDesigns", "Crawl"),
                      ignore_errors=True)
    for f in glob.glob(os.path.join(REPO, "specs", "layouts", "crawl-*.layout")):
        os.remove(f)


def spec(races_):
    specdir = os.path.join(REPO, "specs", "crawl")
    os.makedirs(specdir, exist_ok=True)
    all_lines = []
    for race in races_:
        lines = ["# %s - tech crawl, fixed Remnant bench, both seats" % race]
        for reach, hull, role, cells in rungs(brief(race)):
            name = design_name(race, hull, reach)
            if not os.path.exists(os.path.join(design_dir(race), name + ".design")):
                continue
            tag = "crawl-%s-%d" % (slug(race), int(reach))
            for opp in BENCH:
                lines.append("%s|%s|%s" % (name, opp, tag))
                lines.append("%s|%s|%s" % (opp, name, tag))
        if len(lines) > 1:
            path = os.path.join(specdir, "crawl-%s.txt" % slug(race))
            open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
            all_lines.extend(lines[1:])
            print("%-16s %d flights -> %s" % (race, len(lines) - 1, path))
    allpath = os.path.join(REPO, "specs", "crawl-all.txt")
    open(allpath, "w", encoding="utf-8").write("\n".join(all_lines) + "\n")
    print("all: %d flights -> %s" % (len(all_lines), allpath))


def score(races_, out_path=None):
    """Aggregate every crawl duel by design, then order it by race's rung.

    Full runs write one duel JSON per flight with the per-weapon ledger, the hull's
    own health and per-sample health, so `taken` is read as a share of the hull:
    absolute damage taken rises with a bigger hull and would fail every step.  LITE
    runs (no duel files) fall back to the arena pairs and the absolute number.
    """
    rows, newest = {}, {}
    for inst in INSTALLS:
        for path in glob.glob(os.path.join(inst, "combat-data", "duel-*.json")):
            try:
                d = json.load(open(path))
            except (OSError, ValueError):
                continue
            tag = str(d.get("Tag") or "")
            if not tag.startswith("crawl-"):
                continue
            key = (tag, d.get("AttackerDesign"), d.get("DefenderDesign"))
            stamp = str(d.get("GeneratedAt") or "")
            if key in newest and newest[key][0] >= stamp:
                continue
            newest[key] = (stamp, d)
    for (tag, _att, _dfn), (_stamp, d) in newest.items():
        side = None
        for letter in ("A", "B"):
            if str((d.get("Ship" + letter) or {}).get("Design") or "").startswith("LLM-"):
                side = letter
        if side is None:
            continue
        other = "B" if side == "A" else "A"
        ship = d.get("Ship" + side) or {}
        name = ship.get("Design")
        dealt, taken = aar.damage(d, side, other)
        samples = d.get("Samples") or []
        hp = ship.get("HealthPercent")
        if samples:
            hp = ((samples[-1].get(side) or {}).get("HealthPercent") or hp)
        row = rows.setdefault(name, dict(dealt=0.0, taken=0.0, hp=[], n=0, wins=0,
                                         hp_max=ship.get("HealthMax") or 0,
                                         reach=int(tag.rsplit("-", 1)[-1]),
                                         race=tag[len("crawl-"):tag.rindex("-")]))
        row["dealt"] += dealt
        row["taken"] += taken
        row["n"] += 1
        if hp is not None:
            row["hp"].append(float(hp))
    if not rows:                       # LITE fallback: arena pairs, absolute taken
        for inst in INSTALLS:
            for path in glob.glob(os.path.join(inst, "combat-data", "arena-*.json")):
                try:
                    d = json.load(open(path))
                except (OSError, ValueError):
                    continue
                stamp = str(d.get("generatedAt") or d.get("runId") or "")
                for p in d.get("pairs") or []:
                    tag = str(p.get("tag") or "")
                    if not tag.startswith("crawl-"):
                        continue
                    key = (tag, p.get("attackerDesign"), p.get("defenderDesign"))
                    if key in newest and newest[key][0] >= stamp:
                        continue
                    newest[key] = (stamp, p)
        for (tag, _att, _dfn), (_stamp, p) in newest.items():
            if "dealt" not in p:
                continue
            ours = [n for n in (p.get("attackerDesign"), p.get("defenderDesign"))
                    if str(n).startswith("LLM-")]
            if not ours:
                continue
            name = ours[0]
            dealt, taken = float(p.get("dealt") or 0), float(p.get("taken") or 0)
            if p.get("defenderDesign") == name:
                dealt, taken = taken, dealt
            row = rows.setdefault(name, dict(dealt=0.0, taken=0.0, hp=[], n=0, wins=0,
                                             hp_max=0, reach=int(tag.rsplit("-", 1)[-1]),
                                             race=tag[len("crawl-"):tag.rindex("-")]))
            row["dealt"] += dealt
            row["taken"] += taken
            row["n"] += 1
            if name in str(p.get("winner") or ""):
                row["wins"] += 1

    out = ["# STSA tech crawl - damage ledger", "",
           "Fixed 60 s window, three Remnant opponents, both seats (6 flights per design).",
           "`taken/hp` is the share of the hull lost in the window; a step passes when `dealt`",
           "does not fall and `taken/hp` does not rise against the previous rung of the race.", ""]
    for race in races_:
        rs = [(r["reach"], n, r) for n, r in rows.items() if r["race"] == slug(race)]
        if not rs:
            continue
        rs.sort()
        out += ["## %s" % race, "",
                "| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |",
                "|---:|---|---:|---:|---:|---:|---:|---:|---|"]
        prev = None
        for reach, name, r in rs:
            hp = (sum(r["hp"]) / len(r["hp"]) * 100) if r["hp"] else 0.0
            share = (r["taken"] / r["hp_max"] / max(1, r["n"])) if r["hp_max"] else 0.0
            ex = (r["dealt"] / r["taken"]) if r["taken"] else 0.0
            if prev is None:
                verdict = "base"
            else:
                bad = []
                if r["dealt"] < prev["dealt"] * 0.95:
                    bad.append("dealt down")
                if prev["share"] and share > prev["share"] * 1.05:
                    bad.append("hp share up")
                elif not prev["share"] and r["taken"] > prev["taken"]:
                    bad.append("taken up")
                verdict = "ok" if not bad else "; ".join(bad)
            out.append("| %d | %s | %d | %.0f | %.0f | %.2f | %.2f | %.0f | %s |"
                       % (reach, name, r["n"], r["dealt"], r["taken"], share, ex, hp, verdict))
            prev = dict(dealt=r["dealt"], taken=r["taken"], share=share)
        out.append("")
    path = out_path or os.path.join(REPO, "specs", "crawl-ledger.md")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("wrote %s (%d designs)" % (path, len(rows)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--spec", action="store_true")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--races", help="comma separated")
    ap.add_argument("--clean", action="store_true")
    ap.add_argument("--out", help="ledger path (default specs/crawl-ledger.md)")
    a = ap.parse_args()
    if a.clean:
        clean()
    chosen = ([r.strip() for r in a.races.split(",") if r.strip()] if a.races
              else races() if a.all else [])
    if a.plan or a.build:
        chosen = chosen or races()
        if a.clean:
            print("cleaned crawl designs")
        for race in chosen:
            data = brief(race)
            for reach, hull, role, cells in rungs(data):
                print("%-16s r%-6d %-26s %4d cells  %s"
                      % (race, int(reach), hull, cells,
                         design_name(race, hull, reach)))
        if not a.build:
            return 0
        made = []
        for race in chosen:
            data = brief(race)
            prev = None
            for reach, hull, role, cells in rungs(data):
                p = fit(race, reach, hull, role, cells)
                key = (p["hull"], p["gun"], p["shield"], p["plate"],
                       p["engine"], p["plant"])
                if key == prev:          # the end rung bought no better module
                    continue
                prev = key
                name, out, how = build_one(p)
                made.append(out)
                print("built %s  (%d x %s, %s)" % (name, p["guns"], p["gun"], how))
        install(made)
        print("installed %d designs into %d installs" % (len(made), len(INSTALLS)))
    if a.spec:
        spec(chosen or races())
    if a.score:
        score(chosen or races(), a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
