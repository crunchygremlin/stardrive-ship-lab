#!/usr/bin/env python3
"""Adjacency as success, not distance.

The duel graph has no edges until something flies: a design pair is adjacent only because a
flight put them together. That is a statement about the schedule, not about the ships. The
structure worth learning is a different one - which *module combinations* keep turning up in
designs that win. Two modules that win together are adjacent even if they never shared a map.

So this tool reads a set of flight outcomes and projects every winner onto its pile (module
signatures, role stripped), then measures co-occurrence: how often module A and module B appear
in the same winning design, against how often they would if module choice were independent.

    python3 success.py --edges /tmp/nn/set.edges.csv --pool pool-full.json

`lift = P(a and b) / (P(a) P(b))`, so lift > 1 means the pair wins together more than chance and
lift < 1 means the modules are alternatives to each other (a kinetic battery or a beam battery,
not both). Support is the number of winning designs holding both, which is the number that says
whether to believe the lift.

Nothing here decides what a design is: the pile stays the identity (`signature.py`), role is a
derived label (`roleof.py`), and adjacency is a measurement over winners. That is the whole point
of dropping the geometric graph.
"""
import argparse
import collections
import csv
import glob
import json
import math
import os
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
sys.path.insert(0, os.path.join(DATA, 'tools'))
import erapool                                                     # noqa: E402
import signature                                                   # noqa: E402
import roleof                                                      # noqa: E402

DESIGNS = os.path.join(ROOT, 'game/Content/ShipDesigns')


def pool_designs(path):
    """name -> .design path, so an edges csv of names resolves to piles."""
    if not path or not os.path.exists(path):
        return {}
    out = {}
    for node in json.load(open(path))['nodes']:
        out[node['name']] = node['design']
    return out


def design_index(extra=()):
    out = dict(extra)
    for dirpath, _, files in os.walk(DESIGNS):
        for fn in files:
            if fn.endswith('.design'):
                out.setdefault(fn[:-len('.design')], os.path.join(dirpath, fn))
    return out


def read_edges(path):
    """Yield (a, b, win_a) from nnshape's export, or from a newer arena index."""
    if path.endswith('.csv'):
        with open(path) as f:
            for row in csv.DictReader(f):
                try:
                    win = float(row.get('win_a', 'nan'))
                except ValueError:
                    win = float('nan')
                yield row['a'], row['b'], (None if math.isnan(win) else win)
        return
    for f in sorted(glob.glob(path)):
        for pair in json.load(open(f)).get('pairs', []):
            w = pair.get('winner') or pair.get('Winner') or ''
            # The arena index names the pair attackerDesign/defenderDesign; a single duel file
            # names them AttackerDesign/DefenderDesign; old exports used ShipA/ShipB.
            a = pair.get('attackerDesign') or pair.get('AttackerDesign') or pair.get('ShipA')
            b = pair.get('defenderDesign') or pair.get('DefenderDesign') or pair.get('ShipB')
            if not a or not b:
                continue
            yield a, b, (1.0 if w.startswith('A:') else 0.0 if w.startswith('B:') else None)


def records(edges, index, cat, hulls):
    """Per design: flights, wins, rate, pile, game role."""
    tally = collections.defaultdict(lambda: [0, 0])
    piles = {}
    for a, b, win in edges:
        if win is None:
            continue
        for name, won in ((a, win), (b, None if win is None else 1.0 - win)):
            t = tally[name]
            t[0] += 1
            if won:
                t[1] += 1
    out = {}
    for name, (flights, wins) in tally.items():
        path = index.get(name)
        if not path or not os.path.exists(path):
            continue
        d = signature.parse(path)
        pile = signature.pile(d)
        hull = roleof.hull_record(d['hull'], hulls)
        role, why = ('?', 'no hull')
        if hull:
            role, why = roleof.design_role(pile, cat, roleof.hull_cells(hull, cat, pile),
                                           hull_role=hull['role'], declared=d['role'],
                                           name=d['name'])
        out[name] = dict(name=name, flights=flights, wins=wins,
                         rate=wins / flights if flights else 0.0, pile=pile, role=role, why=why,
                         hull=d['hull'], stance=d.get('stance') or 'ShortRange')
    return out


def lift_table(winners, key):
    """Co-occurrence of `key(module)` values across winning piles, with lift and support."""
    n = len(winners)
    have = collections.Counter()
    both = collections.Counter()
    for pile in winners:
        keys = sorted({key(u) for u in pile})
        for k in keys:
            have[k] += 1
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                both[(a, b)] += 1
    rows = []
    for (a, b), support in both.items():
        if have[a] < 2 or have[b] < 2:
            continue
        lift = (support / n) / ((have[a] / n) * (have[b] / n))
        rows.append(dict(a=a, b=b, support=support, lift=round(lift, 3),
                         in_a=have[a], in_b=have[b]))
    rows.sort(key=lambda r: (-r['lift'], -r['support']))
    return rows


def stance_lift(winners):
    """Is the module winning *because* of the stance? Lift of a module within one stance.

    `P(module | winner in stance s)` against the unconditional rate of winning in stance s. A module
    that only ever wins while brawling has a high lift here and a flat one pooled, which is exactly
    the "stance is the reason the signature works" case.
    """
    n = len(winners)
    have = collections.Counter()
    per = collections.Counter()
    stance_n = collections.Counter(r['stance'] for r in winners)
    for r in winners:
        for u in set(r['pile']):
            have[u] += 1
            per[(u, r['stance'])] += 1
    rows = []
    for (u, s), support in per.items():
        if have[u] < 2 or stance_n[s] < 2:
            continue
        lift = (support / n) / ((have[u] / n) * (stance_n[s] / n))
        rows.append(dict(module=u, stance=s, support=support, lift=round(lift, 3)))
    rows.sort(key=lambda r: (-r['lift'], -r['support']))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--edges', required=True, help='set.edges.csv from nnshape export, or arena json')
    ap.add_argument('--pool', default=os.path.join(DATA, 'pool-full.json'))
    ap.add_argument('--win', type=float, default=0.6, help='win rate a design needs to count')
    ap.add_argument('--min-flights', type=int, default=3)
    ap.add_argument('--min-support', type=int, default=2)
    ap.add_argument('--out', default=os.path.join(DATA, 'success.json'))
    args = ap.parse_args()

    cat = erapool.read_catalog()
    hulls = erapool.read_era(erapool.ERA)[4]
    index = design_index(pool_designs(args.pool))
    recs = records(read_edges(args.edges), index, cat, hulls)
    if not recs:
        raise SystemExit('success: no design in the edges file resolves to a .design file')

    winners = [r for r in recs.values()
               if r['flights'] >= args.min_flights and r['rate'] >= args.win]
    winners.sort(key=lambda r: (-r['rate'], -r['flights']))
    print(f'{len(recs)} designs flew, {len(winners)} win at least {args.win:.0%} '
          f'over {args.min_flights}+ flights')

    by_module = lift_table([r['pile'] for r in winners], lambda u: u)
    by_type = lift_table([r['pile'] for r in winners], lambda u: cat[u]['type'] if u in cat else '?')
    by_stance = {}
    for stance in sorted({r['stance'] for r in winners}):
        group = [r['pile'] for r in winners if r['stance'] == stance]
        if len(group) >= 2:
            by_stance[stance] = lift_table(group, lambda u: u)
    per_stance = stance_lift(winners)

    print(f'\nwinners by stance: ' + ', '.join(
        f'{s} {n}' for s, n in collections.Counter(r['stance'] for r in winners).most_common()))

    for stance, table in by_stance.items():
        print(f'\n=== {stance}: module pairs among its winners (support >= {args.min_support}) ===')
        print(f'{"module a":<30}{"module b":<30}{"support":>8}{"lift":>7}')
        shown = 0
        for r in table:
            if r['support'] < args.min_support:
                continue
            print(f'  {r["a"]:<28}{r["b"]:<28}{r["support"]:>8}{r["lift"]:>7.2f}')
            shown += 1
            if shown >= 12:
                break
        if not shown:
            print('  (no pair clears the support floor)')

    print(f'\n=== modules that win *within* a stance (lift of module x stance) ===')
    for r in per_stance[:12]:
        print(f'  {r["module"]:<30}{r["stance"]:<12}support {r["support"]:>3}  lift {r["lift"]:.2f}')

    print('\ntop module-type pairs among winners:')
    for r in by_type[:10]:
        print(f'  {r["a"]:<16}{r["b"]:<16}support {r["support"]:>4}  lift {r["lift"]:.2f}')

    roles = collections.Counter(r['role'] for r in winners)
    print('\nroles among winners (game assignment, not hull):')
    for role, n in roles.most_common():
        print(f'  {role:<12}{n:>4}')

    payload = dict(edges=args.edges, win=args.win, min_flights=args.min_flights,
                   designs=len(recs), winners=len(winners),
                   roles=dict(roles),
                   stances=dict(collections.Counter(r['stance'] for r in winners)),
                   stance_pairs={s: t[:100] for s, t in by_stance.items()},
                   module_stance=per_stance[:200],
                   winners_table=[dict(name=r['name'], flights=r['flights'], rate=round(r['rate'], 3),
                                       role=r['role'], hull=r['hull'], stance=r['stance'])
                                  for r in winners],
                   module_pairs=by_module[:200], type_pairs=by_type[:50])
    with open(args.out, 'w') as f:
        json.dump(payload, f, indent=1)
    print(f'\nwrote {args.out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
