#!/usr/bin/env python3
"""Measure one design's kill rate: fly it N times against the same opponent on one map.

    python3 confirm.py --design "AI G4 V0" --opponent "Talon mk1-a" --tag g4c
    python3 confirm.py --report g4c

The first form writes combat-data/arena-<tag>.txt with N identical lines and prints the
arena command. The second reads the duel-<tag>-*.json files that run leaves behind and
prints kills, deaths, voids and the kill rate. A void still counts as a failed flight, so
the rate is kills / flights, not kills / fights-that-engaged.
"""
import argparse
import glob
import json
import os
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')


def write_spec(design, opponent, tag, flights):
    path = os.path.join(DATA, f'arena-{tag}.txt')
    with open(path, 'w') as f:
        for i in range(flights):
            f.write(f'{design}|{opponent}|{tag}-{i + 1}\n')
    print(f'== {path}: {flights} flights of {design} vs {opponent}')
    print('   cd %s/UnitTests/bin/Debug/_runner && STARDRIVE_COMBAT_SECONDS=90 '
          './run.sh arena %s' % (ROOT, path))
    return 0


def report(tag):
    paths = sorted(glob.glob(os.path.join(DATA, 'duel-' + tag + '-*.json')))
    if not paths:
        print(f'no duel-{tag}-*.json in {DATA}')
        return 1
    kills = deaths = voids = 0
    for path in paths:
        r = json.load(open(path))
        dealt = sum(w['Absorbed'] for w in r['Weapons'] if w['Attacker'].startswith('A:'))
        taken = sum(w['Absorbed'] for w in r['Weapons'] if w['Attacker'].startswith('B:'))
        kill = r['Winner'].startswith('A:')
        death = r['Winner'].startswith('B:')
        far = max((s['Distance'] for s in (r.get('Samples') or [])), default=0.0)
        disengaged = r['StartRange'] > 0 and far > r['StartRange'] * 4
        void = dealt <= 0 or (taken <= 0 and not kill) or disengaged
        kills += kill
        deaths += death
        voids += void
        flag = ' VOID' if void else ''
        print(f"  {r['Tag']:<10} {r['AttackerDesign']:<12} {r['Winner']:<16} "
              f"{r['Duration']:>5.0f}s dealt {dealt:>7.0f} taken {taken:>7.0f}"
              f"  [{r['EndReason']}]{flag}")
    n = len(paths)
    rate = 100.0 * kills / n
    print(f'\n== {tag}: {kills}/{n} kills = {rate:.0f}%  '
          f'({deaths} losses, {voids} void, {n - kills - deaths - voids} timeouts)')
    print('   >50% kill rate: ' + ('PASS' if rate > 50.0 else 'not yet'))
    return 0 if rate > 50.0 else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--design')
    ap.add_argument('--opponent', default='Talon mk1-a')
    ap.add_argument('--tag')
    ap.add_argument('--flights', type=int, default=9)
    ap.add_argument('--report', metavar='TAG')
    args = ap.parse_args()
    if args.report:
        return report(args.report)
    if not (args.design and args.tag):
        print('need --design and --tag, or --report TAG')
        return 2
    return write_spec(args.design, args.opponent, args.tag, args.flights)


if __name__ == '__main__':
    sys.exit(main())
