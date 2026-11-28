#!/usr/bin/env python3
"""The evolution path behind one row of the field chart.

    python3 tools/path.py 17          # by chart row number
    python3 tools/path.py b3c6        # by design name

The chart only has room for the count (`evo`); the story lives in `ledger.json`, which recorded,
for every child ever proposed, which parent it came from, which operator was applied, which
reason that operator was answering, and what it changed. This walks that chain from the
hand-authored root to the design, prints what each step scored in the round it flew in, and
lists what was later bred out of it.
"""
import argparse
import collections
import json
import os
import sys

DATA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(DATA, 'evolution')

REASON = {
    'never-closed': 'the guns never came into play',
    'outranged': 'the opponent out-ranged it',
    'outgunned': 'the opponent out-damaged it at equal range',
    'outtanked': 'the opponent out-armoured it',
    'stalemate': 'neither side could finish it',
    'won or drew': 'it was already winning',
}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('row', help='chart row number, or a design name')
    ap.add_argument('--chart', default=os.path.join(EV, 'field.json'))
    args = ap.parse_args()
    chart = json.load(open(args.chart))
    order = list(chart['rows'])
    if args.row.isdigit():
        i = int(args.row) - 1
        if not 0 <= i < len(order):
            print(f'path: the chart has {len(order)} rows (1-{len(order)})')
            return 1
        name = order[i]
    else:
        name = args.row
        if name not in chart['rows']:
            print(f'path: {name} is not in the chart. Known names: '
                  + ', '.join(order[:6]) + ', ...')
            return 1
        i = order.index(name)

    ledger = json.load(open(os.path.join(EV, 'ledger.json')))
    kids = {c['name']: c for g in ledger['generations'] for c in g['children']}
    measured = {}
    for g in ledger['generations']:
        for r in g['designs']:
            measured.setdefault(r['name'], (g['tag'], r))

    chain, cur = [], name
    while cur in kids:
        chain.append(kids[cur])
        cur = kids[cur]['parent']
    chain.reverse()

    r = chart['rows'][name]
    print(f"\n#{i + 1}  {name}")
    print(f"   {r['evolutions']} evolution(s) from the authored root {cur}")
    print(f"   role {r.get('role')}  hull {r.get('hull')}  stance {r.get('stance')}  "
          f"sig {r.get('signature')}")
    print(f"   production {r.get('production')}  research {r.get('research')}  "
          f"rating {r.get('rating'):+d} ±{r.get('se')}")
    rec = (r['wko'], r['wp'], r['dk'], r['lko'], r['lp'])
    print(f"   record {rec[0]}-{rec[1]}-{rec[2]}-{rec[3]}-{rec[4]} "
          f"(W-P-D-L-PL) over {r['flights']} flights, {r['kills']} kills, "
          f"{r['deaths']} deaths, wins {r['watt']} in the attacker seat / "
          f"{r['wdef']} in the defender seat")

    print('\n   the path:')
    step = measured.get(cur)
    if step:
        print(f"     0  {cur:<28} authored  "
              f"({step[1]['wins']}-{step[1]['flights'] - step[1]['wins']} in {step[0]}, "
              f"lost because {REASON.get(step[1]['reason'], step[1]['reason'])})")
    else:
        print(f"     0  {cur:<28} authored")
    for k, c in enumerate(chain, 1):
        tag, m = measured.get(c['name'], ('', None))
        score = (f"{m['wins']}-{m['flights'] - m['wins']} in {tag}" if m else 'never scored')
        gate = '' if c.get('gate') == 'kept' else f"  [thrown back: {c.get('gate')}]"
        print(f"   {k:>3}  {c['name']:<28} <- {c['parent']:<28} "
              f"[{c['operator']} for {c['reason']}]")
        print(f"        changed: {c['note']}")
        print(f"        because {REASON.get(c['reason'], c['reason'])}; "
              f"research {c.get('cost', '?')}; {score}{gate}")
    if not chain:
        print('     (none - this is a hand-authored design)')

    bred = collections.Counter()
    for c in kids.values():
        if c['parent'] == name:
            bred['kept' if c.get('gate') == 'kept' else 'rejected'] += 1
    out = [c['name'] for c in kids.values() if c['parent'] == name]
    if out:
        print(f"\n   what came out of it: " + ', '.join(
            f"{n} ({kids[n]['operator']}, {kids[n]['reason']})" for n in out))
        rej = [n for n in out if kids[n].get('gate') != 'kept']
        if rej:
            print('   thrown back by the shipyard: ' + ', '.join(
                f"{n} ({kids[n]['gate']})" for n in rej))
    else:
        print('\n   what came out of it: nothing - the breeder never used it as a parent')
    return 0


if __name__ == '__main__':
    sys.exit(main())
