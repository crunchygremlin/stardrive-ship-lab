#!/usr/bin/env python3
"""How many signature groups can a module set define, and how much does grouping lose?

    python3 groups.py            # groups per era, patterns realized by the pools

A signature is a multiset (hull + how many of each module). A *group* is one property a
module either has or does not: is armour, is a shield, throws kinetics, is a hangar. Every
design therefore belongs to several groups at once, which is not sloppiness - it is a
multi-label feature vector - but a set of groups is a projection of the pile, so this tool
measures what the projection costs: how many distinct piles land on the same group pattern.
"""
import collections
import json
import os
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
sys.path.insert(0, os.path.join(DATA, 'tools'))
import erapool                                                     # noqa: E402
import signature                                                   # noqa: E402


def groups_of(uid, cat):
    """Every group this module belongs to. Type is the coarse axis, tags the fine one."""
    m = cat[uid]
    g = {f'type:{m["type"]}'}
    g |= {f'tag:{t}' for t in m['tags']}
    if uid.startswith('WarpEngine_'):
        g.add('tag:warp drive')
    if m['thrust'] > 0:
        g.add('tag:thrust')
    return g


def main():
    cat = erapool.read_catalog()
    _, cost, secret, gates, hulls = erapool.read_era(erapool.ERA)

    allg = collections.Counter()
    for uid in cat:
        allg.update(groups_of(uid, cat))
    print(f'{len(cat)} modules -> {len(allg)} distinct groups')
    print(f'{"group":<30}{"modules":>8}')
    for g, n in sorted(allg.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f'  {g:<28}{n:>8}')

    print(f'\n{"era":<4}{"modules":>8}{"groups":>8}{"real":>8}{"group sets":>14}')
    per_era = {}
    for tag, limit in erapool.BANDS:
        mods = [u for u in cat if erapool.legal(u, cost, secret, limit)]
        per = collections.Counter()
        for u in mods:
            per.update(groups_of(u, cat))
        per_era[tag] = per
        real = sum(1 for n in per.values() if n >= 3)
        print(f'{tag:<4}{len(mods):>8}{len(per):>8}{real:>8}{2 ** len(per):>14,}')

    print('\nwhat the pools actually realize:')
    print(f'{"era":<4}{"designs":>8}{"signatures":>11}{"patterns":>9}{"max merged":>11}')
    for tag, _ in erapool.BANDS:
        nodes = json.load(open(os.path.join(DATA, f'pool-{tag}.json')))['nodes']
        patterns = collections.defaultdict(set)
        for n in nodes:
            d = signature.parse(n['design'])
            pat = frozenset(g for u in d['uids'] for g in groups_of(u, cat))
            patterns[pat].add(signature.signature(d))
        merged = [len(s) for s in patterns.values()]
        print(f'{tag:<4}{len(nodes):>8}{sum(merged):>11}{len(patterns):>9}{max(merged):>11}')

    # One worked example: the coarsest pattern in era 1 and what it hides.
    nodes = json.load(open(os.path.join(DATA, 'pool-e1.json')))['nodes']
    patterns = collections.defaultdict(list)
    for n in nodes:
        d = signature.parse(n['design'])
        patterns[frozenset(g for u in d['uids'] for g in groups_of(u, cat))].append(d)
    pat, designs = max(patterns.items(), key=lambda kv: len(kv[1]))
    print(f'\ncoarsest e1 pattern: {len(designs)} designs, {len({signature.signature(d) for d in designs})} piles')
    print('  groups: ' + ', '.join(sorted(pat)))
    for d in designs[:6]:
        print(f'  {d["name"]:<34}{signature.short(signature.signature(d))}  '
              f'{len(d["slots"]):>3} parts')
    return 0


if __name__ == '__main__':
    sys.exit(main())
