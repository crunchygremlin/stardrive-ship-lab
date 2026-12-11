#!/usr/bin/env python3
"""The role the game would assign to a pile of modules.

`ShipDesign.Role` is not the hull's role. `ShipDesign_Stats.InitializeCommonStats` resets it to
`HullRole`, then overwrites it with `new RoleData(this, modules).DesignRole` - a function of the
*module pile*: surface-area shares of colony, troop, bomb, hangar and support modules, then a
clamp back onto the hull role. So a Gunboat hull full of hangars is a carrier, a Battleship hull
full of bombs is a bomber, and the `Role=` line in a `.design` file is only what the shipyard
last wrote there.

That is the assignment the dataset should key on: role is derived from what the ship is made of,
not from which hull it was started on, so role and hull are not synonyms - they just usually agree
because most piles are guns and plates.

This is a port of `RoleData.GetDesignRole()` (Ship_Game/Ships/RoleData.cs), kept in sync by
reading `enum RoleName` out of the source rather than hardcoding its order. Divergences are named
where the catalogue cannot supply a field the C# reads (`CargoCapacity`, `TroopCapacity`, the
installed weapon's damage types); those are mapped from module uid/type instead.

    python3 roleof.py check            # the port against the Role= of every stock design
    python3 roleof.py pool             # role per design in pool-full.json
    python3 roleof.py show "FULL Battleship kinetic plate ShortRange"
"""
import argparse
import collections
import json
import os
import re
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
sys.path.insert(0, os.path.join(DATA, 'tools'))
import erapool                                                     # noqa: E402
import signature                                                   # noqa: E402

DESIGNS = os.path.join(ROOT, 'game/Content/ShipDesigns')
WEAPON_TYPES = {'Turret', 'MainGun', 'MissileLauncher', 'Bomb', 'Drone'}
PURE_SPECIAL = ('TractorBeam', 'EmpDischarger', 'RepairDrone', 'OrdnanceSupplyBay', 'SalvageUnit')
SHIP_CATEGORIES = ('Military', 'Civilian', 'Recon', 'Unclassified')


def role_order():
    """`enum RoleName` in source order: the C# compares roles with `>=`, so the order is logic."""
    for dirpath, _, files in os.walk(os.path.join(ROOT, 'Ship_Game')):
        for fn in files:
            if not fn.endswith('.cs'):
                continue
            text = open(os.path.join(dirpath, fn), encoding='utf-8-sig', errors='replace').read()
            m = re.search(r'enum\s+RoleName\s*\{(.+?)\}', text, re.S)
            if not m:
                continue
            body = re.sub(r'//.*', '', m.group(1))
            names = [t.strip().split('=')[0].strip() for t in body.split(',')]
            names = [n for n in names if re.fullmatch(r'[a-zA-Z_][A-Za-z0-9_]*', n or '')]
            if names:
                return names
    raise SystemExit('roleof: could not find `enum RoleName` in Ship_Game/*.cs')


ROLES = role_order()
RANK = {r: i for i, r in enumerate(ROLES)}


def ge(a, b):
    """`a >= b` in the RoleName order the game uses."""
    return RANK.get(a, 0) >= RANK.get(b, -1)


def share(pile, cat, pred, hull_area):
    area = sum(cat[u]['area'] * n for u, n in pile.items() if u in cat and pred(u, cat[u]))
    return area / float(hull_area) if hull_area else 0.0


def has(pile, pred, cat):
    return any(u in cat and pred(u, cat[u]) for u in pile)


def is_weapon(uid, m):
    return m['type'] in WEAPON_TYPES and (m.get('dps') or 0) > 0


def design_role(pile, cat, hull_area, hull_role='frigate', declared=None,
                category='Military', name=''):
    """Return (role, why). Mirrors RoleData.GetDesignRole in the order it tests things."""
    declared = declared or hull_role
    rank = RANK

    if declared in ('prototype', 'supply', 'construction', 'station', 'platform', 'scout', 'troop'):
        return declared, 'declared Role= wins outright'
    if name == 'Subspace Projector':
        return 'ssp', 'by name'
    if has(pile, lambda u, m: m['type'] == 'Colony', cat):
        return 'colony', 'carries a colony module'
    if has(pile, lambda u, m: 'SalvageUnit' in u, cat):
        return 'support', 'salvage bay'
    if (declared == 'freighter' and category == 'Civilian'
            and share(pile, cat, lambda u, m: 'CargoHold' in u or 'SalvageCargo' in u, hull_area) >= 0.5):
        return 'freighter', 'civilian, half the hull is cargo'

    if ge(hull_role, 'freighter'):
        if has(pile, lambda u, m: m['type'] == 'Construction', cat):
            return 'construction', 'construction module on a civil hull'
        bay = lambda u, m: m['type'] == 'Troop'          # noqa: E731  (IsTroopBay)
        land = lambda u, m: 'TroopAssaultBay' in u       # noqa: E731  (landing capacity)
        if (share(pile, cat, lambda u, m: bay(u, m) or land(u, m), hull_area) > 0.1
                and has(pile, bay, cat) and has(pile, land, cat)):
            return 'troopShip', 'troop bays plus landing capacity, >10% of the hull'
        if share(pile, cat, lambda u, m: m['type'] == 'Bomb', hull_area) > 0.05:
            return 'bomber', 'bombs, >5% of the hull'
        if share(pile, cat, lambda u, m: m['type'] == 'Hangar' and not _support_hangar(u), hull_area) > 0.1:
            return 'carrier', 'fighter hangars, >10% of the hull'
        if share(pile, cat, lambda u, m: m['type'] == 'Hangar' and _support_hangar(u), hull_area) > 0.1:
            return 'support', 'supply or troop hangars, >10% of the hull'
        if category == 'Civilian' and rank.get(hull_role, 0) > rank.get('freighter', 0) \
                and share(pile, cat, lambda u, m: 'CargoHold' in u, hull_area) >= 0.5:
            return 'freighter', 'civilian and half cargo'
        if hull_role == 'freighter' and share(pile, cat, lambda u, m: 'CargoHold' in u, hull_area) >= 0.01:
            return 'freighter', 'a freighter hull with cargo'

    special = lambda u, m: (_support_hangar(u) or 'Inhibit' in u or u in PURE_SPECIAL   # noqa: E731
                            or (m['type'] in WEAPON_TYPES and (m.get('dps') or 0) <= 0))
    if share(pile, cat, special, hull_area) > 0.10:
        return 'support', 'support modules, >10% of the hull'

    if category == 'Recon' and hull_role != 'drone' and not has(pile, is_weapon, cat):
        return 'scout', 'recon category, no weapon'

    # fixRole: the hull's own role, renamed into the combat ladder
    if hull_role in ('corvette', 'gunboat'):
        return 'corvette', 'hull role clamp'
    if hull_role == 'carrier':
        return 'battleship', 'carrier hull fights as a battleship'
    if hull_role in ('destroyer', 'frigate'):
        return 'frigate', 'hull role clamp'
    if hull_role == 'capital':
        return 'capital', 'hull role clamp'
    if hull_role in ('scout', 'fighter'):
        return ('fighter' if has(pile, is_weapon, cat) else 'scout'), 'small hull, armed or not'
    return hull_role, 'hull role'


def hull_cells(hull, cat, pile):
    """Surface area in cells: the hull file already counts them, the pile is the fallback."""
    if hull and hull.get('cells'):
        return hull['cells']
    return sum(cat[u]['area'] * n for u, n in pile.items() if u in cat) or 1


def _support_hangar(uid):
    return 'Supply' in uid or 'Troop' in uid


def hull_record(name, hulls):
    """Resolve a hull by file id ('Terran/Battleship') or visible name ('Light Carrier')."""
    want = os.path.basename(str(name)).replace('.hull', '')
    squashed = want.replace(' ', '').lower()
    for v in hulls.values():
        for cand in (v['name'], v.get('visible', '')):
            if os.path.basename(cand).replace(' ', '').lower() == squashed:
                return v
    return None


def pile_of(path):
    d = signature.parse(path)
    return signature.pile(d), d


def cmd_check(args):
    """The port against every stock design's own `Role=` line."""
    cat = erapool.read_catalog()
    hulls = erapool.read_era(erapool.ERA)[4]
    agree = disagree = 0
    per_declared = collections.Counter()
    reasons = collections.Counter()
    mismatches = []
    paths = []
    for dirpath, _, files in os.walk(DESIGNS):
        paths += [os.path.join(dirpath, f) for f in files if f.endswith('.design')]
    for path in sorted(paths):
        try:
            pile, d = pile_of(path)
        except Exception:
            continue
        hull = hull_record(d['hull'], hulls)
        if not hull:
            continue
        area = hull_cells(hull, cat, pile)
        role, why = design_role(pile, cat, area, hull_role=hull['role'],
                                declared=d['role'], name=d['name'])
        per_declared[d['role']] += 1
        reasons[why] += 1
        if role == d['role']:
            agree += 1
        else:
            disagree += 1
            mismatches.append((d['name'], d['role'], role, why))
    total = agree + disagree
    print(f'{total} stock designs: {agree} agree with the declared Role=, {disagree} differ'
          f' ({100.0 * agree / max(1, total):.1f}% agree)')
    print('\nwhy the port decided, by rule:')
    for why, n in reasons.most_common():
        print(f'  {n:>5}  {why}')
    print('\nby declared role:')
    for role in ROLES:
        if per_declared[role]:
            print(f'  {role:<12}{per_declared[role]:>5}')
    if mismatches:
        print('\ndifferences (declared -> derived):')
        for name, was, now, why in mismatches[:args.limit]:
            print(f'  {name[:44]:<46}{was:<12}-> {now:<12}({why})')
    return 0


def cmd_pool(args):
    cat = erapool.read_catalog()
    hulls = erapool.read_era(erapool.ERA)[4]
    pool = json.load(open(os.path.join(DATA, 'pool-full.json')))
    seen = collections.Counter()
    for node in pool['nodes']:
        pile, d = pile_of(node['design'])
        hull = hull_record(node['hull'], hulls)
        role, why = design_role(pile, cat, hull_cells(hull, cat, pile), hull_role=hull['role'],
                                declared=d['role'], name=node['name'])
        seen[(hull['role'], role)] += 1
    print(f'{"pool":<6}{"hull role":<14}{"game role":<14}{"designs":>8}')
    for (h, r), n in sorted(seen.items()):
        flag = '' if h == r else '   <- differs from the hull'
        print(f'  {"":<4}{h:<14}{r:<14}{n:>8}{flag}')
    return 0


def cmd_show(args):
    cat = erapool.read_catalog()
    hulls = erapool.read_era(erapool.ERA)[4]
    path = os.path.join(DESIGNS, 'Prototypes', args.name + '.design')
    pile, d = pile_of(path)
    hull = hull_record(d['hull'], hulls)
    role, why = design_role(pile, cat, hull_cells(hull, cat, pile), hull_role=hull['role'],
                            declared=d['role'], name=d['name'])
    print(f'{d["name"]}: hull {hull["name"]} ({hull["role"]}) -> role {role} ({why})')
    for u, n in sorted(pile.items()):
        print(f'  {u:<30} x{n:<3} {cat[u]["type"]:<14} {cat[u]["area"] * n:>3} cells')
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('check')
    c.add_argument('--limit', type=int, default=40)
    c.set_defaults(fn=cmd_check)
    sub.add_parser('pool').set_defaults(fn=cmd_pool)
    s = sub.add_parser('show')
    s.add_argument('name')
    s.set_defaults(fn=cmd_show)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == '__main__':
    sys.exit(main())
