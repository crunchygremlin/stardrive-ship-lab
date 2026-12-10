#!/usr/bin/env python3
"""Score the fleet lab: one row per flight, and what each knob did.

Usage: python3 score.py [--data DIR] [--csv OUT]

Everything here is read from the planet harness JSON per flight; nothing is inferred from source.
  refSurvived  last tick with an attacker alive (capped at the run length)
  firstLost    first tick a *sent* attacker went down (hangar ships excluded)
  peakAtk      most ships on the attacker side at once: sent + launched hangar ships
  ordFloor     lowest ordnance fraction each sent design reached while alive
  defLost      defender ships lost, and the tick of the first and last of those deaths
"""
import argparse
import csv
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

COST = {
    "LLM KIN R6 Dual": 2361, "LLM M10R Hellstorm PD4": 2083,
    "LLM Broadside LRM": 460, "LLM Intcept PD": 242, "LLM Support Frigate L1": 280,
    "LLM Support Frigate L2": 277, "LLM Support Frigate L3": 255,
    "Light Carrier mk1-a": 2927, "Heavy Carrier mk1": 8167,
    "Kwark support mk1": 2781, "Ving Defender": 48, "Spearhead mk1-a": 222,
}

FIELDS = ["rung", "seed", "seconds", "stance", "fleetStance", "designStance", "flankStance", "tactic", "wing",
          "attackFleet", "attackFleetTask", "attackStep", "attackTactic",
          "attackers", "attackerCost", "attackersEnd", "sent", "peakAtk", "launched",
          "attackerHpEnd", "refSurvived", "firstLost",
          "defendersEnd", "defendersStart", "defLost", "firstDefLost", "lastDefLost",
          "defenderHpEnd", "win", "ordFloor", "ordMean", "stanceMix", "stanceEnd",
          "flankRange", "flankEngage", "json"]


def sent_alive_timeline(d, sent):
    """{design: [(at, alive)]} for the designs the spec sent (hangar ships are not in this list)."""
    out = {s: {} for s in sent}
    for e in d.get("escorts", []):
        design = e.get("design", "")
        if design in out:
            other = out[design].get(e["at"], False) or bool(e.get("alive"))
            out[design][e["at"]] = other
    return out


def row_of(d, path):
    sent = [s for s in (d.get("escortDesigns") or "").split(",") if s]
    tim = sent_alive_timeline(d, sent)
    first_lost = 0.0
    for design, by_time in tim.items():
        for at in sorted(by_time):
            if not by_time[at]:
                first_lost = at if first_lost == 0 else min(first_lost, at)
                break

    full = {}
    for e in d.get("escorts", []):
        full[e["design"]] = max(full.get(e["design"], 0), e.get("ordnanceMax") or 0)

    floor, mean = {}, {}
    for e in d.get("escorts", []):
        omax = full.get(e["design"]) or 0
        if not e.get("alive") or omax <= 0:
            continue
        frac = (e.get("ordnance") or 0) / omax
        floor[e["design"]] = min(floor.get(e["design"], 1.0), frac)
        mean.setdefault(e["design"], []).append(frac)

    peak = max((s.get("attackerShips", 0) for s in d.get("samples", [])), default=0)

    fs = d.get("fleetSamples") or []
    alive_counts = [(s["at"], sum(1 for x in s["ships"] if x["alive"])) for s in fs]
    start = alive_counts[0][1] if alive_counts else d["fleetShipsStart"]
    deaths = [at for i, (at, n) in enumerate(alive_counts) if i and n < alive_counts[i - 1][1]]

    alive_at = [s["at"] for s in d.get("samples", []) if s.get("attackerShips", 0) > 0]
    cost = sum(COST[s] for s in sent) if sent and all(s in COST for s in sent) else ""
    return {
        "rung": os.path.basename(os.path.dirname(os.path.dirname(path))),
        "seed": d["seed"], "seconds": d["seconds"],
        "stance": d.get("stance") or "", "fleetStance": d.get("fleetStance") or "",
        "designStance": d.get("designStance") or "",
        "flankStance": d.get("flankStance") or "",
        "stanceMix": stance_mix(fs), "stanceEnd": stance_end(fs),
        "flankRange": flank_median(fs, "range"), "flankEngage": flank_median(fs, "targetDist"),
        "tactic": d.get("tactic") or "", "wing": d.get("wing") or "",
        "attackFleet": d.get("attackFleet") or "",
        "attackFleetTask": d.get("attackFleetTask") or "none",
        "attackStep": d.get("attackStep") or 0,
        "attackTactic": int(d.get("attackTactic") or 0),
        "attackers": ";".join(sent), "attackerCost": cost,
        "attackersEnd": d["escortsEnd"], "sent": len(sent),
        "peakAtk": peak, "launched": max(0, peak - len(sent)),
        "attackerHpEnd": round(d["escortsHpEnd"], 3),
        "refSurvived": round(min(alive_at[-1], d["seconds"]), 1) if alive_at else 0.0,
        "firstLost": round(first_lost, 1),
        "defendersEnd": d["fleetShipsEnd"], "defendersStart": start,
        "defLost": start - d["fleetShipsEnd"],
        "firstDefLost": round(deaths[0], 1) if deaths else "",
        "lastDefLost": round(deaths[-1], 1) if deaths else "",
        "defenderHpEnd": round(d["fleetHpEnd"], 3),
        "win": int(d["escortsEnd"] > 0),
        "ordFloor": ";".join(f"{k}={v:.2f}" for k, v in sorted(floor.items())),
        "ordMean": ";".join(f"{k}={sum(v)/len(v):.2f}" for k, v in sorted(mean.items())),
        "json": os.path.relpath(path, os.path.dirname(os.path.dirname(os.path.dirname(path)))),
    }


def stance_mix(fs):
    """`flank:Stance = n` at the fleet's first sample: the stance each ship actually flies."""
    if not fs:
        return ""
    counts = {}
    for s in fs[0].get("ships", []):
        key = f"{s.get('flank', '')}:{s.get('combat', '')}"
        counts[key] = counts.get(key, 0) + 1
    return ";".join(f"{k}={v}" for k, v in sorted(counts.items()))


def stance_end(fs):
    """`Stance = n` over the ships still alive in the fleet's last sample."""
    if not fs:
        return ""
    counts = {}
    for s in fs[-1].get("ships", []):
        if s.get("alive"):
            key = s.get("combat", "")
            counts[key] = counts.get(key, 0) + 1
    return ";".join(f"{k}={v}" for k, v in sorted(counts.items()))


def median(values):
    values = sorted(values)
    n = len(values)
    if not n:
        return 0.0
    return values[n // 2] if n % 2 else (values[n // 2 - 1] + values[n // 2]) / 2


def flank_median(fs, key):
    """`flank:Stance = km` medians over the flight: the distance the flank fought at.

    `range` is DesiredCombatRange, the distance the stance itself asks for; `targetDist` is the
    real gap to the ship it was engaging. Both are medians of live left/right ships only.
    """
    got = {}
    for s in fs or []:
        for ship in s.get("ships", []):
            if not ship.get("alive") or ship.get("flank") not in ("left", "right"):
                continue
            v = ship.get(key) or 0
            if v > 0:
                got.setdefault(f"{ship.get('flank', '')}:{ship.get('combat', '')}", []).append(v)
    return ";".join(f"{k}={median(v) / 1000:.1f}" for k, v in sorted(got.items()))


def ladder_order():
    names = []
    with open(os.path.join(HERE, "ladder.tsv")) as fh:
        for line in fh:
            if line.strip() and not line.startswith("#"):
                names.append(line.split("\t")[0])
    return names


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(HERE, "data"))
    ap.add_argument("--csv", default=os.path.join(HERE, "results.csv"))
    args = ap.parse_args()

    rows = []
    # one row per rung+seed: a re-flown rung leaves the old json beside the new one
    newest = {}
    for path in glob.glob(os.path.join(args.data, "*", "*", "*.json")):
        key = (os.path.basename(os.path.dirname(os.path.dirname(path))), os.path.basename(os.path.dirname(path)))
        if key not in newest or os.path.getmtime(path) > os.path.getmtime(newest[key]):
            newest[key] = path
    for path in sorted(newest.values()):
        with open(path) as fh:
            rows.append(row_of(json.load(fh), path))
    if not rows:
        sys.exit(f"no flight json under {args.data} — run ./run.sh first")

    names = ladder_order()
    seen = {r["rung"] for r in rows}
    names = [n for n in names if n in seen] + sorted(seen - set(names))
    rows.sort(key=lambda r: (names.index(r["rung"]), r["seed"]))

    with open(args.csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)

    head = (f"{'rung':17} {'s':>3} {'knob':26} {'wing':14} {'prods':>6} {'alive':>5}"
            f" {'lives':>5} {'launched':>2} {'refS':>5} {'1st':>4} {'def':>5} {'dL':>2} {'hp':>4}")
    print(head)
    print("-" * len(head))
    for r in rows:
        knob = " ".join(x for x in (r["stance"], r["fleetStance"] and "fleet:" + r["fleetStance"],
                                    r["flankStance"] and "flank:" + r["flankStance"],
                                    r["tactic"]) if x) or "-"
        print(f"{r['rung']:17} {r['seconds']:>3.0f} {knob:26} {(r['wing'] or '-'):14}"
              f" {str(r['attackerCost'] or '-'):>6} {str(r['attackersEnd'])+'/'+str(r['sent']):>5}"
              f" {str(r['peakAtk']):>5} {r['launched']:>2} {r['refSurvived']:>5.0f}"
              f" {r['firstLost']:>4.0f} {str(r['defendersEnd'])+'/'+str(r['defendersStart']):>5}"
              f" {r['defLost']:>2} {r['defenderHpEnd']:>4.2f}  ord={r['ordFloor'] or '-'}"
              + (f"  [design={r['designStance'] or '-'} mix={r['stanceMix']} end={r['stanceEnd']}]"
                 if r["designStance"] or r["fleetStance"] else "")
              + (f"  [flank={r['flankStance'] or '-'} aims={r['flankRange'] or '-'}"
                 f" engages={r['flankEngage'] or '-'}]" if r["flankStance"] else ""))
    print(f"\nrows written to {args.csv}")


if __name__ == "__main__":
    main()
