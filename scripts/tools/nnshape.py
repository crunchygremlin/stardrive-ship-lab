#!/usr/bin/env python3
"""Shape duel data for a graph neural net: designs are nodes, fights are edges.

A design's features are computed from its .design file and the module catalogue, so
every design - flown or not - gets the same vector without running a simulation.
A fight becomes one directed edge a->b carrying the outcome, so one arena index is
one batch of edges over a shared set of nodes.

    python3 nnshape.py nodes                     # node table for every prototype
    python3 nnshape.py plan                      # the design matrix to fly, and its cost
    python3 nnshape.py export arena-g4-*.json --out /tmp/nn/g4

Export writes <prefix>.nodes.csv, <prefix>.edges.csv, <prefix>.meta.json and
<prefix>.npz (x, edge_index, edge_attr, y) when numpy is available.
"""
import argparse
import glob
import json
import math
import os
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
CATALOG = os.path.join(DATA, 'catalog.txt')
DESIGNS = os.path.join(ROOT, 'game/Content/ShipDesigns')

# Damage families, fixed order. A weapon belongs to the first that matches, so a
# beam is 'beam' and a guided missile is 'guided', never both 'energy' and 'beam'.
FAMILIES = ['kinetic', 'energy', 'beam', 'plasma', 'explosive', 'guided', 'pd', 'other']
RESISTS = ['kinetic', 'energy', 'plasma', 'beam', 'explosive']

FEATURES = [
    'cost_log', 'mass_log', 'hp_log', 'shield_log', 'armor_hp_log',
    'cells_over_50', 'modules_over_20',
    'hp_per_1000cost', 'shield_to_hp', 'armor_hp_frac',
    'dps_over_1000', 'dps_per_cost', 'range_max_over_10k', 'range_mean_over_10k',
] + ['share_' + f for f in FAMILIES] + [
    'ord_per_sec_over_10', 'power_per_sec_over_100', 'thrust_per_mass',
] + ['resist_' + r for r in RESISTS] + [
    'shield_recharge_over_100', 'deflect_max',
    'frac_armor_cells', 'frac_shield_cells', 'frac_weapon_cells', 'frac_engine_cells',
]

EDGE_FEATURES = [
    'd_cost_log', 'd_mass_log', 'd_ehp_log', 'd_dps_log', 'd_range_over_10k',
    'eff_a', 'eff_b', 'eff_share_a', 'log_eff_ratio', 'd_pd_share', 'd_ehp_per_cost_log',
]

TARGETS = ['win_a', 'timeout', 'hp_frac_a', 'hp_frac_b',
           'log_dealt_per_cost_a', 'log_taken_per_cost_a', 'log_hits']


def read_catalog():
    modules = {}
    with open(CATALOG) as f:
        for line in f:
            if not line.startswith('MODULE|'):
                continue
            p = line.rstrip('\n').split('|')
            if len(p) < 31:
                continue
            sx, sy = p[4].split(',')
            modules[p[1]] = {
                'type': p[2], 'w': int(sx), 'h': int(sy),
                'cost': float(p[5]), 'mass': float(p[6]), 'hp': float(p[7]),
                'power': float(p[8]), 'thrust': float(p[9]), 'store': float(p[11]),
                'shield': float(p[12]), 'recharge': float(p[13]), 'deflect': float(p[14]),
                'ap': float(p[15]),
                'resist': {r: float(p[16 + i]) for i, r in enumerate(RESISTS)},
                'weapon': p[23], 'dps': float(p[24]), 'range': float(p[25]),
                'powerfire': float(p[27]), 'ordfire': float(p[28]),
                'tags': [t for t in p[29].split('+') if t],
            }
    return modules


def find_designs():
    out = {}
    for dirpath, _, files in os.walk(DESIGNS):
        for f in files:
            if f.endswith('.design'):
                out[f[:-7]] = os.path.join(dirpath, f)
    return out


def parse_design(path):
    """Module UID per placement line. Field 3 is a rotation for 1x1 parts and a size
    for multi-cell parts, so the footprint always comes from the catalogue instead."""
    uid, started, out = [], False, []
    with open(path, encoding='utf-8-sig') as f:
        for raw in f:
            line = raw.strip()
            if line.startswith('ModuleUIDs='):
                uid = [u for u in line.split('=', 1)[1].split(';') if u]
            elif line.startswith('Modules='):
                started = True
            elif started and ';' in line and not line.startswith('#'):
                f2 = line.split(';')
                try:
                    i = int(f2[1])
                except (IndexError, ValueError):
                    continue
                if 0 <= i < len(uid):
                    out.append(uid[i])
    return out


def family(module):
    t = set(module['tags'])
    if 'pd' in t:
        return 'pd'
    if 'beam' in t:
        return 'beam'
    if t & {'missile', 'torpedo', 'guided'}:
        return 'guided'
    for f in ('plasma', 'energy', 'kinetic', 'explosive'):
        if f in t:
            return f
    return 'other'


def stats(placements, modules):
    s = dict(cost=0.0, mass=0.0, hp=0.0, shield=0.0, armor_hp=0.0, recharge=0.0,
             deflect=0.0, thrust=0.0, ord=0.0, power=0.0, cells=0, count=0,
             dps=0.0, range_w=0.0, range_max=0.0,
             dps_family={f: 0.0 for f in FAMILIES},
             resist={r: 0.0 for r in RESISTS},
             cell_type={'armor': 0, 'shield': 0, 'weapon': 0, 'engine': 0, 'other': 0})
    for uid in placements:
        m = modules.get(uid)
        if not m:
            continue
        area = max(1, m['w'] * m['h'])
        s['count'] += 1
        s['cells'] += area
        s['cost'] += m['cost']
        s['mass'] += m['mass']
        s['hp'] += m['hp']
        s['shield'] += m['shield']
        s['recharge'] += m['recharge']
        s['deflect'] = max(s['deflect'], m['deflect'])
        s['thrust'] += m['thrust']
        s['ord'] += m['ordfire']
        s['power'] += m['powerfire']
        if m['type'] == 'Armor':
            s['armor_hp'] += m['hp']
        for r in RESISTS:
            s['resist'][r] += area * m['resist'][r]
        s['dps'] += m['dps']
        if m['dps'] > 0:
            s['range_w'] += m['dps'] * m['range']
            s['range_max'] = max(s['range_max'], m['range'])
            s['dps_family'][family(m)] += m['dps']
        t = m['type']
        key = ('armor' if t == 'Armor' else 'shield' if t == 'Shield'
               else 'weapon' if t in ('Turret', 'MainGun', 'MissileLauncher', 'Bomb')
               else 'engine' if t == 'Engine' else 'other')
        s['cell_type'][key] += area
    if s['cells']:
        for r in RESISTS:
            s['resist'][r] /= s['cells']
    return s


def vector(s):
    cost = s['cost'] or 1.0
    mass = s['mass'] or 1.0
    cells = s['cells'] or 1
    dps = s['dps']
    ehp = s['hp'] + s['shield']
    v = [
        math.log1p(s['cost']), math.log1p(s['mass']), math.log1p(s['hp']),
        math.log1p(s['shield']), math.log1p(s['armor_hp']),
        s['cells'] / 50.0, s['count'] / 20.0,
        s['hp'] / (1000.0 * cost), s['shield'] / (ehp or 1.0), s['armor_hp'] / (s['hp'] or 1.0),
        dps / 1000.0, dps / cost, s['range_max'] / 10000.0,
        (s['range_w'] / dps if dps else 0.0) / 10000.0,
    ]
    for f in FAMILIES:
        v.append(s['dps_family'][f] / dps if dps else 0.0)
    v += [
        s['ord'] / 10.0, s['power'] / 100.0, s['thrust'] / mass,
    ]
    v += [s['resist'][r] for r in RESISTS]
    v += [
        s['recharge'] / 100.0, s['deflect'],
        s['cell_type']['armor'] / cells, s['cell_type']['shield'] / cells,
        s['cell_type']['weapon'] / cells, s['cell_type']['engine'] / cells,
    ]
    return [float(x) for x in v]


def effective_dps(att, dfn):
    """Attacker dps discounted by the defender's resistances, family by family."""
    dps = att['dps']
    if not dps:
        return 0.0
    tot = 0.0
    for f in FAMILIES:
        share = att['dps_family'][f] / dps
        if not share:
            continue
        if f in ('kinetic', 'energy', 'plasma', 'beam', 'explosive'):
            r = dfn['resist'][f]
        elif f == 'guided':
            r = 0.5 * (dfn['resist']['kinetic'] + dfn['resist']['explosive'])
        else:
            r = 0.0
        tot += share * (1.0 - r)
    return dps * tot


def pair_features(a, b):
    ea, eb = a['hp'] + a['shield'], b['hp'] + b['shield']
    da, db = effective_dps(a, b), effective_dps(b, a)
    ratio = math.log1p(da) - math.log1p(db)
    return [
        math.log1p(a['cost']) - math.log1p(b['cost']),
        math.log1p(a['mass']) - math.log1p(b['mass']),
        math.log1p(ea) - math.log1p(eb),
        math.log1p(a['dps']) - math.log1p(b['dps']),
        (a['range_max'] - b['range_max']) / 10000.0,
        da / 1000.0, db / 1000.0,
        da / (da + db) if (da + db) else 0.5,
        ratio,
        (a['dps_family']['pd'] - b['dps_family']['pd']) / (a['dps'] + b['dps'] + 1.0),
        math.log1p(ea / (a['cost'] or 1.0)) - math.log1p(eb / (b['cost'] or 1.0)),
    ]


def read_pair(pair_json):
    """Final health fractions and the live ship snapshots of one full-mode pair.
    A lite run writes no per-pair file, so everything comes back missing."""
    try:
        d = json.load(open(pair_json))
    except (OSError, ValueError):
        return float('nan'), float('nan'), None, None
    samples = d.get('Samples') or []
    if samples:
        last = samples[-1]
        hp = (float(last['A']['HealthPercent']), float(last['B']['HealthPercent']))
    else:
        hp = (float('nan'), float('nan'))

    def snap(s):
        if not s:
            return None
        return {'cost': s.get('Cost'), 'mass': s.get('Mass'), 'hp': s.get('HealthMax'),
                'shield': s.get('ShieldMax'), 'armor_hp': s.get('ArmorMax'),
                'thrust': s.get('Thrust')}
    return hp[0], hp[1], snap(d.get('ShipA')), snap(d.get('ShipB'))


def cmd_nodes(args):
    modules = read_catalog()
    paths = find_designs()
    if args.design:
        names = args.design
    else:
        names = sorted(os.path.basename(p)[:-7] for p in
                       glob.glob(os.path.join(DESIGNS, 'Prototypes/*.design')))
    rows = []
    for name in names:
        path = paths.get(name)
        if not path:
            print(f'missing design: {name}', file=sys.stderr)
            continue
        s = stats(parse_design(path), modules)
        rows.append((name, s))
    print(f'{len(FEATURES)} features: ' + ', '.join(FEATURES))
    print(f"{'design':<22}{'cost':>7}{'mass':>8}{'hp':>9}{'shield':>8}{'dps':>8}  "
          f"{'lead':<8}{'armour':>6}{'engines':>7}{'cells':>6}")
    for name, s in rows:
        lead = max(FAMILIES, key=lambda f: s['dps_family'][f])
        print(f"{name:<22}{s['cost']:>7.0f}{s['mass']:>8.0f}{s['hp']:>9.0f}"
              f"{s['shield']:>8.0f}{s['dps']:>8.0f}  {lead:<8}"
              f"{s['cell_type']['armor']:>6}{s['cell_type']['engine']:>7}{s['cells']:>6}")
    return 0


# The design matrix to fly. One node = hull x primary weapon x defence, so the node
# set spans the weapon families that exist rather than 25 blends of one centre.
HULLS = [
    ('Cordrazine/Litving', 'corvette', 6, 7),
    ('Vulfen/Type V', 'corvette', 12, 13),
    ('Cordrazine/Metving', 'frigate', 12, 14),
    ('Kulrathi/Talon', 'frigate', 18, 15),
    ('Cordrazine/Storving', 'cruiser', 18, 18),
    ('Cordrazine/Dodaving', 'battleship', 22, 32),
]
WEAPONS = {
    'kinetic': ['ArmoredTurret', 'HVTurret_3x3', 'MagneticTurret_2x2'],
    'beam': ['PhasorTurret2x2', 'FusionTurret2x2', 'DisruptorTurret2x2'],
    'energy': ['PhotonTurret', 'PolaronTurret3x3', 'LaserTurret'],
    'plasma': ['PlasmaThrower'],
    'missile': ['LRMmk1', 'ArmoredMissile'],
    'torpedo': ['Light Torpedo', 'MicroTorpedo'],
    'emp': ['EMPTurret2x2'],
    'pd': ['FlakTurret', 'Phalanx PD', 'Flechette AF Turret'],
}
DEFENCES = {
    'plate': ['Ceramic Armor Small'],
    'shield': ['Fighter Shield', 'Shield_1KW'],
    'mixed': ['Ceramic Armor Small', 'Fighter Shield'],
}


def cmd_plan(args):
    d = len(HULLS) * len(WEAPONS) * len(DEFENCES)
    matchups = d * (d - 1) // 2
    flights = matchups * args.reps
    per_sec = args.rate
    print(f'{len(HULLS)} hulls x {len(WEAPONS)} weapon families x {len(DEFENCES)} defences '
          f'= {d} designs')
    print(f'  hulls     ' + ', '.join(h[0] for h in HULLS))
    print(f'  weapons   ' + ', '.join(f'{k}({len(v)})' for k, v in WEAPONS.items()))
    print(f'  defences  ' + ', '.join(DEFENCES))
    print(f'{matchups} unordered matchups x {args.reps} reps = {flights} flights')
    print(f'  at {per_sec:.0f} flights/s (8 chunks of ~250 in parallel): '
          f'{flights / per_sec / 60:.1f} min of simulation')
    print(f'  chunks of 250: {math.ceil(flights / 250)} launches'
          f' -> {math.ceil(flights / 250) / 8:.0f} waves of 8')
    if args.json:
        with open(args.json, 'w') as f:
            json.dump({'hulls': HULLS, 'weapons': WEAPONS, 'defences': DEFENCES,
                       'designs': d, 'matchups': matchups, 'reps': args.reps,
                       'flights': flights}, f, indent=2)
        print(f'  wrote {args.json}')
    return 0


def cmd_export(args):
    modules = read_catalog()
    paths = find_designs()
    names, index = [], {}

    def node(name):
        if name not in index:
            index[name] = len(names)
            names.append(name)
        return index[name]

    indexes = []
    for arg in args.indexes:
        hits = sorted(glob.glob(arg)) or ([arg] if os.path.exists(arg) else [])
        if not hits:
            print(f'no files match {arg}', file=sys.stderr)
        indexes += hits

    edges = []
    overrides = {}
    for path in indexes:
        try:
            run = json.load(open(path))
        except (OSError, ValueError):
            print(f'skip {path}: not json', file=sys.stderr)
            continue
        for p in run.get('pairs', []):
            a, b = p.get('attackerDesign', ''), p.get('defenderDesign', '')
            if not a or not b:
                continue
            win = p.get('winner', '')
            reason = p.get('endReason', '')
            # A cap hit can still be decisive: the harness names a winner when one side dealt 10x
            # the other's damage, so 'timeout' and 'win_a' are independent columns now.
            timeout = 1.0 if reason == 'timeout' else 0.0
            if win.startswith('A:'):
                win_a = 1.0
            elif win.startswith('B:'):
                win_a = 0.0
            else:
                win_a = float('nan')
            hp_a = hp_b = float('nan')
            json_name = p.get('json') or ''
            if json_name:
                # The runner may record outputDir as a Windows-mapped path (Z:\mnt\...);
                # the pair files themselves are next to the index.
                pair_path = os.path.join(run.get('outputDir', DATA), json_name)
                if not os.path.exists(pair_path):
                    pair_path = os.path.join(DATA, os.path.basename(
                        json_name.replace('\\', '/')))
                hp_a, hp_b, snap_a, snap_b = read_pair(pair_path)
                if args.snapshots:
                    for name, snap in ((a, snap_a), (b, snap_b)):
                        if snap:
                            overrides[name] = snap
            edges.append({
                'a': node(a), 'b': node(b),
                'fight': p.get('tag', ''),
                # 0 damage ticks means the ships never engaged: a broken flight, not a draw.
                'no_engage': 1 if not (p.get('hitCount') or 0) else 0,
                'y': [win_a, timeout, hp_a, hp_b,
                      math.log1p((p.get('dealt', 0.0) or 0.0) / (p.get('costB', 1.0) or 1.0)),
                      math.log1p((p.get('taken', 0.0) or 0.0) / (p.get('costA', 1.0) or 1.0)),
                      # Per-pair duration in the index is the arena clock, not the fight's
                      # length, so it is not a usable target; hits are.
                      math.log1p(p.get('hitCount', 0) or 0),
                      ],
            })

    stat = {}
    for name in names:
        path = paths.get(name)
        if not path:
            print(f'no .design for node {name}: zero features', file=sys.stderr)
            stat[name] = dict(cost=0.0, mass=1.0, hp=0.0, shield=0.0, armor_hp=0.0,
                              recharge=0.0, deflect=0.0, thrust=0.0, ord=0.0, power=0.0,
                              cells=1, count=0, dps=0.0, range_w=0.0, range_max=0.0,
                              dps_family={f: 0.0 for f in FAMILIES},
                              resist={r: 0.0 for r in RESISTS},
                              cell_type={'armor': 0, 'shield': 0, 'weapon': 0, 'engine': 0, 'other': 0})
        else:
            stat[name] = stats(parse_design(path), modules)

    # A full-mode pair carries the engine's own numbers for that design; they win over
    # the ones summed from the catalogue, which can lag a content change.
    for name, snap in overrides.items():
        s = stat.get(name)
        if not s:
            continue
        for key, value in snap.items():
            if value:
                s[key] = float(value)

    x = [vector(stat[n]) for n in names]
    edge_index = [[e['a'] for e in edges], [e['b'] for e in edges]]
    edge_attr = [pair_features(stat[names[e['a']]], stat[names[e['b']]]) for e in edges]
    y = [e['y'] for e in edges]

    out = args.out
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out + '.nodes.csv', 'w') as f:
        f.write('design,' + ','.join(FEATURES) + '\n')
        for name, row in zip(names, x):
            f.write(name.replace(',', ' ') + ',' + ','.join(f'{v:.6g}' for v in row) + '\n')
    with open(out + '.edges.csv', 'w') as f:
        f.write('a,b,fight,' + ','.join(EDGE_FEATURES) + ',' + ','.join(TARGETS)
                + ',no_engage\n')
        for e, ef, yy in zip(edges, edge_attr, y):
            f.write(f"{names[e['a']]},{names[e['b']]},{e['fight']},"
                    + ','.join(f'{v:.6g}' for v in ef) + ','
                    + ','.join('nan' if v != v else f'{v:.6g}' for v in yy)
                    + f",{e['no_engage']}\n")
    meta = {'nodes': len(names), 'edges': len(edges), 'features': FEATURES,
            'edge_features': EDGE_FEATURES, 'targets': TARGETS,
            'node_names': names, 'sources': indexes}
    with open(out + '.meta.json', 'w') as f:
        json.dump(meta, f, indent=2)

    try:
        import numpy as np
        np.savez_compressed(out + '.npz', x=np.asarray(x, dtype='float32'),
                            edge_index=np.asarray(edge_index, dtype='int32'),
                            edge_attr=np.asarray(edge_attr, dtype='float32'),
                            y=np.asarray(y, dtype='float32'),
                            node_names=np.asarray(names))
        npz = out + '.npz'
    except ImportError:
        npz = '(no numpy, csv only)'
    wins = sum(1 for e in edges if e['y'][0] == e['y'][0])
    timeouts = sum(1 for e in edges if e['y'][1] == 1.0)
    if edges and not any(e['y'][2] == e['y'][2] for e in edges):
        print('note: no hp_frac targets - these runs are lite (no per-pair json)', file=sys.stderr)
    print(f'{len(names)} nodes, {len(edges)} edges ({wins} decisive, {timeouts} timeouts), '
          f'x {len(names)}x{len(FEATURES)}, edge_attr {len(edges)}x{len(EDGE_FEATURES)}, '
          f'y {len(edges)}x{len(TARGETS)}')
    print(f'  wrote {out}.nodes.csv {out}.edges.csv {out}.meta.json {npz}')
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    n = sub.add_parser('nodes', help='print the node table for designs')
    n.add_argument('--design', nargs='*')
    n.set_defaults(func=cmd_nodes)
    p = sub.add_parser('plan', help='design matrix and the flights it needs')
    p.add_argument('--reps', type=int, default=20)
    p.add_argument('--rate', type=float, default=114.0)
    p.add_argument('--json')
    p.set_defaults(func=cmd_plan)
    e = sub.add_parser('export', help='arena index json -> nodes/edges/targets')
    e.add_argument('indexes', nargs='+')
    e.add_argument('--out', required=True)
    e.add_argument('--no-snapshots', dest='snapshots', action='store_false',
                   help='keep catalogue-derived size features even when a pair json exists')
    e.set_defaults(func=cmd_export)
    args = ap.parse_args()
    return args.func(args)


if __name__ == '__main__':
    sys.exit(main())
