#!/usr/bin/env python3
"""A ship signature: the hull plus the exact pile of modules bolted to it.

    python3 signature.py show "E1 LightCruiser kinetic plate"
    python3 signature.py roles --era e1
    python3 signature.py group --era all

A design file is already a signature in disguise: `ModuleUIDs` is the distinct pile and the
slot lines say where each copy went. Strip the placement and what is left is hull + module
counts, which is the thing a policy would actually choose: given a hull, a role and the
modules an era has unlocked, how many of each part. Two designs with the same pile are the
same ship as far as generation is concerned, because `mkdesign.py` is deterministic - the
same spec packs the same cells in the same order - so a signature maps back to exactly one
design file, and flying that file is the label for the signature.
"""
import argparse
import collections
import glob
import hashlib
import json
import os
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
sys.path.insert(0, os.path.join(DATA, 'tools'))
import erapool                                                     # noqa: E402

ERAS = [tag for tag, _ in erapool.BANDS]


def parse(path):
    hull = role = name = stance = None
    uids, slots = [], []
    for raw in open(path, encoding='utf-8-sig'):
        line = raw.strip()
        if line.startswith('DefaultCombatState='):
            stance = line.split('=', 1)[1]
        elif line.startswith('Name='):
            name = line.split('=', 1)[1]
        elif line.startswith('Hull='):
            hull = line.split('=', 1)[1]
        elif line.startswith('Role='):
            role = line.split('=', 1)[1]
        elif line.startswith('ModuleUIDs='):
            uids = [u.strip() for u in line.split('=', 1)[1].split(';') if u.strip()]
        elif ';' in line and line[:1].isdigit():
            x, y = (int(v) for v in line.split(';')[0].split(','))
            slots.append((x, y, uids[int(line.split(';')[1])]))
    return dict(name=name, hull=hull, role=role, stance=stance or 'ShortRange',
                uids=uids, slots=slots)


def pile(design):
    """module -> how many copies, placement discarded"""
    return dict(collections.Counter(s[2] for s in design['slots']))


def module_signature(design):
    """The pile alone: no hull, no role. This is the unit success adjacency is measured over."""
    return ';'.join(f'{u}x{n}' for u, n in sorted(pile(design).items()))


def stance_signature(design):
    """The pile plus the distance it is told to fight at: `stance|module xN;...`.

    Stance is kept because it can be the reason a pile works - the same modules brawling at 600 and
    kiting at 11,000 are different ships, and the design file already carries the choice as
    `DefaultCombatState`.
    """
    return (design.get('stance') or 'ShortRange') + '|' + module_signature(design)


def role_signature(design, role=None):
    """What the net is asked for: role + stance + pile.

    Role normally includes the hull class - a `capital` design is built on a capital-size hull and
    an `escort` on a small one - so the hull is implied rather than named. Use `roleof.py` for the
    role the game itself would assign to the pile, which is not necessarily the hull's role.
    """
    return f"{role or design['role']}|{design.get('stance') or 'ShortRange'}|{module_signature(design)}"


def signature(design):
    """The whole ship in one line: hull first, then every part and its count, sorted.

    Kept as the hull-first form for the older tools; `role_signature` is the one that drops the
    hull, because role includes it.
    """
    return design['hull'] + '|' + module_signature(design)


def short(sig, n=10):
    return hashlib.sha1(sig.encode()).hexdigest()[:n]


def stats(design, cat):
    cost = dps = hp = 0.0
    for u, n in pile(design).items():
        m = cat.get(u)
        if not m:
            continue
        cost += m['cost'] * n
        dps += m['dps'] * n
        hp += m['hp'] * n
    return cost, dps, hp


def describe(design, cat):
    p = pile(design)
    groups = collections.defaultdict(list)
    for u, n in sorted(p.items()):
        groups[cat[u]['type'] if u in cat else '?'].append(f'{u} x{n}')
    cost, dps, hp = stats(design, cat)
    print(f"\n== {design['name']}  [{design['role']}]")
    print(f"   hull    {design['hull']}  {len(design['slots'])} parts, {len(p)} distinct")
    print(f"   sig     {short(signature(design))}  ({len(signature(design))} chars)")
    print(f"   cost {cost:.0f}  dps {dps:.0f}  hp {hp:.0f}")
    for t in sorted(groups):
        print(f'   {t:<12} ' + ', '.join(groups[t]))


def pool_nodes(tag):
    path = os.path.join(DATA, f'pool-{tag}.json')
    return json.load(open(path))['nodes'] if os.path.exists(path) else []


def cmd_show(args):
    cat = erapool.read_catalog()
    for name in args.names:
        path = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes', name + '.design')
        if not os.path.exists(path):
            print(f'   ! no such design: {name}')
            continue
        describe(parse(path), cat)
    return 0


def cmd_roles(args):
    """One design per role, the strongest by damage: the signature a role would field."""
    cat = erapool.read_catalog()
    eras = ERAS if args.era == 'all' else [args.era]
    for tag in eras:
        nodes = pool_nodes(tag)
        if not nodes:
            continue
        by_role = collections.defaultdict(list)
        for n in nodes:
            design = parse(n['design'])
            by_role[design['role']].append((stats(design, cat)[1], n['name'], design))
        print(f'\n=== {tag}: {len(by_role)} roles, {len(nodes)} designs')
        for role in sorted(by_role, key=lambda r: (-max(d[0] for d in by_role[r]), r)):
            _, name, design = max(by_role[role], key=lambda t: t[0])
            sig = signature(design)
            cost, dps, hp = stats(design, cat)
            print(f'   {role:<10} {short(sig)}  {name}')
            print(f'   {"":<10} {len(design["slots"]):>3} parts, cost {cost:>4.0f}, '
                  f'dps {dps:>4.0f}, hp {hp:>6.0f}')
    return 0


def cmd_group(args):
    """How many distinct piles the pools hold: the granularity a signature gives you."""
    cat = erapool.read_catalog()
    eras = ERAS if args.era == 'all' else [args.era]
    seen = collections.defaultdict(list)
    total = 0
    for tag in eras:
        nodes = pool_nodes(tag)
        if not nodes:
            continue
        groups = collections.defaultdict(list)
        for n in nodes:
            groups[signature(parse(n['design']))].append(n['name'])
        total += len(nodes)
        shared = {s: names for s, names in groups.items() if len(names) > 1}
        print(f'{tag:<4} {len(nodes):>3} designs -> {len(groups):>3} signatures'
              f'{"  " + str(len(shared)) + " shared" if shared else ""}')
        for sig, names in sorted(shared.items()):
            print(f'   {short(sig)}  ' + ' == '.join(names))
        for sig, names in groups.items():
            seen[sig].append((tag, names[0]))
    cross = {s: v for s, v in seen.items() if len({t for t, _ in v}) > 1}
    print(f'\n{total} designs, {len(seen)} signatures overall, '
          f'{len(cross)} of them appear in more than one era')
    for sig, v in sorted(cross.items())[:args.limit]:
        print(f'   {short(sig)}  ' + ', '.join(f'{t}:{n}' for t, n in v))
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('show')
    s.add_argument('names', nargs='+')
    s.set_defaults(fn=cmd_show)
    s = sub.add_parser('roles')
    s.add_argument('--era', default='all')
    s.set_defaults(fn=cmd_roles)
    s = sub.add_parser('group')
    s.add_argument('--era', default='all')
    s.add_argument('--limit', type=int, default=20)
    s.set_defaults(fn=cmd_group)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == '__main__':
    sys.exit(main())
