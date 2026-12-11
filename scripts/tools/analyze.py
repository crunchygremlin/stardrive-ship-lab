#!/usr/bin/env python3
"""Summarise duel runs: what my ship did, what hit it, and how the fight closed.

    python3 analyze.py p1          # every run tagged p1
    python3 analyze.py p1-talon-2  # one run id prefix
"""
import glob
import json
import os
import sys

DATA = os.environ.get('STARDRIVE_DATA', '/mnt/fire/StarDrive/combat-data')
def load(prefix):
    out = []
    for path in sorted(glob.glob(os.path.join(DATA, 'duel-' + prefix + '*.json'))):
        with open(path) as f:
            out.append((os.path.basename(path), json.load(f)))
    return out


def snap(s):
    return (f"cost {s['Cost']:.0f} str {s['Strength']:.0f} t{s['TechCount']} hp {s['HealthMax']:.0f} "
            f"sh {s['ShieldMax']:.0f} ar {s['ArmorMax']:.0f} spd {s['MaxSTLSpeed']:.0f} "
            f"mass {s['Mass']:.0f} turn {s['TurnRadsPerSec']:.2f}")


def report(name, r):
    a, b = r['ShipA'], r['ShipB']
    print(f"\n== {name}  [{r.get('Tag','')}]")
    print(f"   {r['Winner']} in {r['Duration']:.1f}s ({r['EndReason']}), {r['HitCount']} damage ticks, "
          f"range {r['StartRange']:.0f}")
    print(f"   A {a['Design']}: {snap(a)}")
    print(f"   B {b['Design']}: {snap(b)}")

    for label, mine in (("A dealt", 'A:'), ("B dealt", 'B:')):
        w = [x for x in r['Weapons'] if x['Attacker'].startswith(mine)]
        if not w:
            continue
        tot = sum(x['Absorbed'] for x in w)
        print(f"   {label}: {tot:.0f} absorbed")
        for x in sorted(w, key=lambda x: -x['Absorbed']):
            conn = x['ConnectedProjectiles']
            rate = f"{100.0*conn/x['Shots']:.0f}%" if x['Shots'] else "-"
            per = x['Absorbed'] / max(x['DamageTicks'], 1)
            print(f"     {x['Weapon']:<24} {x['Absorbed']:>8.0f} sh {x['ShieldAbsorbed']:>7.0f} "
                  f"ar {x['ArmorAbsorbed']:>8.0f} sys {x['SystemAbsorbed']:>8.0f} "
                  f"shots {x['Shots']:>4} conn {conn:>4} ({rate}) hits {x['DamageTicks']:>4} "
                  f"per-hit {per:>6.1f} defl {x['Deflected']}")

    # what died on my ship
    for side, label in (('A:', 'A lost'), ('B:', 'B lost')):
        mods = [m for m in r['Modules'] if m['Victim'].startswith(side) and m['Deaths'] > 0]
        if mods:
            deaths = sum(m['Deaths'] for m in mods)
            by = {}
            for m in mods:
                for k, v in m['KilledBy'].items():
                    by[k] = by.get(k, 0) + v
            print(f"   {label} {deaths} modules: " +
                  ", ".join(f"{m['Module']}x{m['Deaths']}({sum(m['KilledBy'].values())})" for m in mods[:6]) +
                  " | by " + ", ".join(f"{k}:{v}" for k, v in sorted(by.items(), key=lambda kv: -kv[1])))

    s = r['Samples']
    if s:
        marks = [0, 5, 10, 20, 30, 45, 60, 90, 120]
        prof = []
        for t in marks:
            row = [x for x in s if x['Time'] >= t]
            if row:
                prof.append(f"{t}s:{row[0]['Distance']:.0f}")
        print("   closing: " + " ".join(prof))
        first = [x for x in s if x['A']['InCombat'] or x['B']['InCombat']]
        if first:
            print(f"   in combat from {first[0]['Time']:.1f}s; "
                  f"A speed {first[0]['A']['Speed']:.0f} state {first[0]['A']['CombatState']}")


def main():
    prefix = sys.argv[1] if len(sys.argv) > 1 else ''
    runs = load(prefix)
    if not runs:
        print(f"no runs matching duel-{prefix}*")
        return 1
    for name, r in runs:
        report(name[:-5], r)
    return 0


if __name__ == '__main__':
    sys.exit(main())
