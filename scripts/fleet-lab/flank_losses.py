#!/usr/bin/env python3
"""Per-flank head count: hulls sent, hulls lost, and when the flank first bled.

  python3 flank_losses.py fb_hum_billet fb_hum_stock [--seeds 12345 777 ...]

Both sides of a flight are counted:

* `attackFleetSamples` - our fleet. A dead hull leaves `fleet.Ships`, so a flank's loss is the
  fall in its head count between the first and the last sample. That is only clean while the
  sort holds, so the script checks that no flank ever gains a hull mid-flight.
* `defenderSamples` - every spawned defender every second, dead ones included, each carrying
  the flank it was last sorted into. Losses are read off `alive` directly, so nothing has to
  be inferred from a shrinking list, and a hull that was never requisitioned into the fleet
  is reported as "no flank" rather than guessed.

Kills are NOT attributed to a firing hull: there is no shot log in these jsons, only health,
a design-level `target` and a flank. So the two halves are "hulls we lost in flank X" and
"hulls the enemy lost in flank X" - what each side paid, by where it stood.
"""
import argparse
import glob
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = ["screen", "center", "left", "right", "rear"]


def load(rung, seed):
    paths = glob.glob(os.path.join(HERE, "data", rung, str(seed), "planet-*.json"))
    return json.load(open(max(paths, key=os.path.getmtime))) if paths else None


# ---------------------------------------------------------------- our fleet
def ours_flanks(samples):
    """sent / lost / first-drop / re-sort per flank from the shrinking attack-fleet list."""
    times = [smp.get("at", i) for i, smp in enumerate(samples)]
    out, drift = {}, {}
    for flank in ORDER:
        counts = [sum(1 for s in smp.get("ships", []) if s.get("flank") == flank) for smp in samples]
        gains = [i for i in range(1, len(counts)) if counts[i] > counts[i - 1]]
        if gains:
            drift.setdefault(flank, gains)
        first = next((times[i] for i, c in enumerate(counts) if i and c < counts[i - 1]), None)
        out[flank] = {"sent": counts[0], "kept": counts[-1],
                      "lost": counts[0] - counts[-1], "first": first, "by_design": {}}
    # whose hulls they were, from the first sample
    for s in (samples[0].get("ships") or []):
        out.setdefault(s.get("flank", ""), {"sent": 0, "kept": 0, "lost": 0, "first": None,
                                            "by_design": {}})
        d = out[s.get("flank", "")]["by_design"]
        d[s.get("design")] = d.get(s.get("design"), 0) + 1
    return out, drift


# ---------------------------------------------------------------- the enemy
def theirs_flanks(samples):
    """sent / destroyed / first-death / design breakdown, straight off `alive`."""
    first = samples[0].get("ships") or []
    flanks = {}
    for i, s in enumerate(first):
        flanks.setdefault(s.get("flank") or "no flank", []).append(i)
    out = {}
    for flank, idx in flanks.items():
        lost, times, designs = 0, [], {}
        for i in idx:
            death = next((smp["at"] for smp in samples
                          if i < len(smp.get("ships") or []) and not smp["ships"][i]["alive"]), None)
            if death is not None:
                lost += 1
                times.append(death)
                d = first[i].get("design", "?")
                designs[d] = designs.get(d, 0) + 1
        out[flank] = {"sent": len(idx), "lost": lost,
                      "first": statistics.median(times) if times else None,
                      "by_design": designs}
    return out


def table(title, rows, verb, keys):
    print(f"  {title}")
    print(f"  {'flank':<10} {'sent':>5} {'lost':>5} {'kept':>5}  {verb:>9}  {'first loss':<18} hulls")
    order = [f for f in ORDER if f in rows] + [f for f in rows if f not in ORDER]
    for flank in order:
        v = rows[flank]
        if not v["sent"]:
            continue
        kept = v.get("kept", v["sent"] - v["lost"])
        rate = f"{100 * v['lost'] / v['sent']:.0f}% lost"
        f0 = v["first"]
        if isinstance(f0, list):
            f0 = statistics.median(f0) if f0 else None
        first = f"{f0:.0f}s" if f0 is not None else "-"
        hulls = ", ".join(f"{k.replace('LLM ', '')} x{n}" for k, n in sorted(v["by_design"].items()))
        print(f"  {flank:<10} {v['sent']:>5} {v['lost']:>5} {kept:>5}  {rate:>9}  {first:<18} {hulls}")
    sent = sum(v["sent"] for v in rows.values())
    lost = sum(v["lost"] for v in rows.values())
    if sent:
        print(f"  {'total':<10} {sent:>5} {lost:>5} {sent - lost:>5}  {100 * lost / sent:>8.0f}% lost")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arms", nargs="+")
    ap.add_argument("--seeds", nargs="*", default=["12345", "777", "1111", "2222", "3333", "4242", "9"])
    a = ap.parse_args()

    for arm in a.arms:
        print(f"== {arm}")
        seeds, ours, theirs, drift, missing = [], {}, {}, {}, 0
        kills = []   # enemies destroyed per flight, from the planet's own living-defender count
        for seed in a.seeds:
            d = load(arm, seed)
            if d is None:
                print(f"  seed {seed:>6}: no flight")
                continue
            seeds.append(seed)
            # `fleetShipsEnd` is 0 in every flight because the fleet list empties at t=2, so the
            # only honest enemy-loss count is the planet sample's own living-defender number
            kills.append((d.get("fleetShipsStart") or 0) - (d.get("defenderShipsEnd") or 0))
            o, dr = ours_flanks(d.get("attackFleetSamples") or [])
            for f, v in o.items():
                t = ours.setdefault(f, {"sent": 0, "kept": 0, "lost": 0, "first": [], "by_design": {}})
                t["sent"] += v["sent"]; t["kept"] += v["kept"]; t["lost"] += v["lost"]
                for k, n in v["by_design"].items():
                    t["by_design"][k] = t["by_design"].get(k, 0) + n
                if v["first"] is not None:
                    t["first"].append(v["first"])
            if dr:
                drift[seed] = dr
            ds = d.get("defenderSamples")
            if ds:
                for f, v in theirs_flanks(ds).items():
                    t = theirs.setdefault(f, {"sent": 0, "lost": 0, "first": [], "by_design": {}})
                    t["sent"] += v["sent"]; t["lost"] += v["lost"]
                    for k, n in v["by_design"].items():
                        t["by_design"][k] = t["by_design"].get(k, 0) + n
                    if v["first"] is not None:
                        t["first"].append(v["first"])
            else:
                missing += 1

        def med(v):
            return statistics.median(v["first"]) if v["first"] else None

        print(f"  {len(seeds)} seeds, 180 s")
        if kills:
            print(f"  enemies destroyed per flight: {', '.join(str(k) for k in kills)} "
                  f"(median {statistics.median(kills):.0f} of {36})\n")
        else:
            print()
        table("OURS (fleet list: a dead hull leaves it)", ours, "survival", None)
        print()
        if theirs:
            table("THEIRS (every spawned defender, read off `alive`)", theirs, "destroyed", None)
        if missing:
            print(f"\n  ! {missing} of {len(seeds)} flights have no `defenderSamples` "
                  f"(flown before the harness change) - re-fly to count the enemy side.")
        if drift:
            print(f"\n  ! the sort re-ran mid-flight in {len(drift)} of {len(seeds)} seeds "
                  f"(a flank gained hulls): {list(drift.items())[0]}")
        else:
            print("\n  our flanks held all flight: no flank gained a hull, so start-headcount minus "
                  "end-headcount is a clean loss count.")
        print()


if __name__ == "__main__":
    main()
