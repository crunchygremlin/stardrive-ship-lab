#!/usr/bin/env python3
"""Read a fleet-lab arm: hulls kept, kills, hp, and where the sort put each design.

  python3 billet_report.py fb_hum_billet fb_hum_stock [--seeds 12345 777 ...]

One row per seed from the newest planet json in data/<rung>/<seed>/, then the medians. The
first fleet sample is the sort (read back from the flanks themselves); the last is the end.
"""
import argparse
import glob
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))


def load(rung, seed):
    paths = glob.glob(os.path.join(HERE, "data", rung, str(seed), "planet-*.json"))
    if not paths:
        return None
    return json.load(open(max(paths, key=os.path.getmtime)))


_cost = {}


def replace_cost(design):
    """Production cost of one lost hull, priced the way the game prices it.

    A loss is not a hull count: the fleet's cheapest hull is 748 and its dearest 5,324, so
    counting hulls scores a screen and a flanker the same. `ShipDesign_Stats.BaseCost` is the
    plain sum of the placed modules' `Cost` (`ShipDesign_Stats.cs:81-112`), which is what
    `build_human_billet.Design.cost()` computes from the .design on disk.
    """
    if design not in _cost:
        import build_human_billet as B
        try:
            _cost[design] = B.load(design).cost()
        except FileNotFoundError:
            _cost[design] = 0.0
    return _cost[design]


def losses(d):
    """(hulls lost, production to replace them) from the per-hull `escorts` stream.

    `attackFleetSamples` empties as soon as the fleet object disbands, so it cannot carry a
    loss count; `escorts` samples every hull every second for the whole flight, `alive`
    included, and its last entry is the same set of hulls the scenario's `escortsEnd` counts.
    """
    e = d.get("escorts") or []
    if not e:
        return 0, 0.0
    n = sum(1 for s in e if s.get("at", 0) < 0.5)
    lost, cost = 0, 0.0
    for i in range(n):
        last = e[n * (len(e) // n - 1) + i]
        if not last.get("alive"):
            lost += 1
            cost += replace_cost(last.get("design", ""))
    return lost, cost


def row(d):
    first = (d.get("attackFleetSamples") or [{}])[0]
    last = (d.get("attackFleetSamples") or [{}])[-1]
    lost, replacement = losses(d)
    flanks = {}
    for s in first.get("ships", []):
        flanks.setdefault(s["design"], {"flank": s["flank"], "combat": s["combat"],
                                        "armor": s.get("armor", 0)})
    end_hp = {s["design"]: s["health"] for s in last.get("ships", []) if s.get("alive")}
    return {
        "kept": d.get("escortsEnd") or 0,
        "sent": d.get("escortsSent") or len(d.get("escortDesigns", "").split(",")),
        # fighterShipsEnd is 0 in every flight: the fleet list empties at t=2, so `fleetShipsEnd`
        # counts a disbanded list, not dead hulls. The planet sample's own living-defender count
        # is the only honest enemy-loss number.
        "kills": (d.get("fleetShipsStart") or 0) - (d.get("defenderShipsEnd") or 0),
        "enemy_kept": d.get("defenderShipsEnd") or 0,
        "hp": d.get("escortsHpEnd") or 0.0,
        "lost": lost,
        "replace": replacement,
        "flanks": flanks,
        "end_hp": end_hp,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arms", nargs="+")
    ap.add_argument("--seeds", nargs="*", default=["12345", "777", "1111", "2222", "3333", "4242", "9"])
    a = ap.parse_args()
    for arm in a.arms:
        print(f"== {arm}")
        kept, kills, hp, replace = [], [], [], []
        for seed in a.seeds:
            d = load(arm, seed)
            if d is None:
                print(f"  seed {seed:>6}: no flight")
                continue
            r = row(d)
            kept.append(r["kept"]); kills.append(r["kills"]); hp.append(r["hp"])
            replace.append(r["replace"])
            placement = " ".join(f"{k.replace('FB ', '')}={v['flank']}/{v['combat']}"
                                 for k, v in r["flanks"].items())
            print(f"  seed {seed:>6}: kept {r['kept']}/{r['sent']}  kills {r['kills']:3}  "
                  f"enemy kept {r['enemy_kept']:3}  hp {r['hp']:.1f}  "
                  f"lost {r['lost']} = {r['replace']:6.0f} to replace  {placement}")
            if seed == a.seeds[0]:
                survivors = " ".join(f"{k.replace('FB ', '')}:{v:.2f}" for k, v in r["end_hp"].items())
                print(f"            alive at end: {survivors or 'none'}")
        if kept:
            print(f"  median: kept {statistics.median(kept):.1f}  kills {statistics.median(kills):.0f}"
                  f"  hp {statistics.median(hp):.2f}  replace {statistics.median(replace):.0f}"
                  f"  (sum over seeds {sum(replace):.0f}, n={len(kept)})")
        print()


if __name__ == "__main__":
    main()
