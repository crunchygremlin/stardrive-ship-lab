#!/usr/bin/env python3
"""When the fight actually stops.

  python3 endgame.py fb_hum_billet_end fb_hum_stock_end [--seeds 12345 777 ...]

The 180 s arms stop on a clock, not on a result, so a flight can end with both fleets still
firing. These arms are run long enough that every hull on both sides leaves `Combat`, and this
reads the samples for the second that happened on each side: our last `inCombat` hull, the
enemy's, and a census at that second (alive / dead, and where the survivors stand).

`combatEnd` is a number of seconds into the flight; `-` means the side was still in combat at
the last sample, i.e. the window was too short and the arm has not reached an ending.
"""
import argparse
import glob
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))


def load(rung, seed):
    paths = glob.glob(os.path.join(HERE, "data", rung, str(seed), "planet-*.json"))
    return json.load(open(max(paths, key=os.path.getmtime))) if paths else None


def last_combat(samples):
    """Second of the last sample with any living hull in Combat, plus that sample."""
    last = None
    for smp in samples:
        for s in smp.get("ships") or []:
            if s.get("alive") and s.get("inCombat"):
                last = smp
                break
    return (last.get("at") if last else None), last


def census(smp):
    ships = (smp or {}).get("ships") or []
    alive = [s for s in ships if s.get("alive")]
    flanks = {}
    for s in alive:
        flanks[s.get("flank") or "no flank"] = flanks.get(s.get("flank") or "no flank", 0) + 1
    return len(alive), len(ships) - len(alive), flanks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arms", nargs="+")
    ap.add_argument("--seeds", nargs="*", default=["12345", "777", "1111", "2222", "3333"])
    a = ap.parse_args()
    for arm in a.arms:
        print(f"== {arm}")
        our_end, their_end, kept, kills = [], [], [], []
        for seed in a.seeds:
            d = load(arm, seed)
            if d is None:
                print(f"  seed {seed:>6}: no flight")
                continue
            mine = d.get("attackFleetSamples") or []
            theirs = d.get("defenderSamples") or []
            our_at, our_smp = last_combat(mine)
            their_at, their_smp = last_combat(theirs)
            our_at = our_at or 0
            their_at = their_at or 0
            our_end.append(our_at)
            their_end.append(their_at)
            oa, od, of = census(our_smp or (mine[-1] if mine else None))
            ta, td, tf = census(their_smp or (theirs[-1] if theirs else None))
            k = (d.get("fleetShipsStart") or 0) - (d.get("defenderShipsEnd") or 0)
            kept.append(d.get("escortsEnd") or 0)
            kills.append(k)
            fl = " ".join(f"{x}:{n}" for x, n in sorted(tf.items()))
            print(f"  seed {seed:>6}: our last combat {our_at:>5.0f}s  enemy last {their_at:>5.0f}s  "
                  f"| at our end: us {oa} alive/{od} dead, enemy {ta} alive/{td} dead [{fl}]")
        if our_end:
            print(f"  median: our last combat {statistics.median(our_end):.0f}s  "
                  f"enemy last {statistics.median(their_end):.0f}s  "
                  f"kept {statistics.median(kept):.1f}  kills {statistics.median(kills):.0f}  "
                  f"(n={len(our_end)})")
        print()


if __name__ == "__main__":
    main()
