#!/usr/bin/env python3
"""A 5x5 grid of designs flown as one round, built outward from a centre.

    python3 grid.py build  --era-json combat-data/era-human.json \
                          --centre tools/era1/centre.json --tag e1
    python3 grid.py report --tag e1

Layout: the centre is cell (2,2). The eight cells at Chebyshev distance 1 are one
single-axis change to the centre each, so the inner ring is a visible neighbourhood
of the centre. The sixteen cells at distance 2 are blends of the already-built cells
that touch them - three of them along an edge, one at a corner - because diagonal
adjacency counts. Nothing in the outer ring is a fresh sample: it is the nearest
neighbours recombined, plus one small change so it is not a duplicate.

Every module is checked against the era's research cost before anything is written. A
design carrying a module this people cannot research at that era is not a legal entry,
whatever the arena would let it fly.
"""
import argparse
import glob
import json
import os
import subprocess
import sys
from collections import Counter

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
TOOLS = os.path.join(DATA, 'tools')
DESIGNS = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes')
LIMIT = 1830.0                      # era 1: the 0-1830 band, research points

CENTRE_CELL = (2, 2)
GUN = ARMOUR = PLATE = None          # resolved from the centre at build time

# Ring 1, clockwise from north. Each name is an axis in AXES below.
RING1 = {(1, 2): 'guns', (1, 3): 'kinetic', (2, 3): 'plate', (3, 3): 'tank',
         (3, 2): 'reactor', (3, 1): 'locker', (2, 1): 'shield', (1, 1): 'sensor'}


def read_era(path):
    """Research cost per module, plus geometry and weapon numbers from the catalogue."""
    d = json.load(open(path))
    cost = {u: v['cost'] for u, v in d['module_layer']['modules'].items()
            if v.get('cost') is not None}
    cat = {}
    for line in open(os.path.join(DATA, 'catalog.txt')):
        if not line.startswith('MODULE|'):
            continue
        p = line.rstrip('\n').split('|')
        if len(p) < 31:
            continue
        sx, sy = (int(v) for v in p[4].split(','))
        cat[p[1]] = dict(type=p[2], restrict=p[3], w=sx, h=sy, cost=float(p[5]),
                         mass=float(p[6]), hp=float(p[7]), dps=float(p[24]),
                         rng=float(p[25]), tags=p[29],
                         turret=p[30].strip().lower() == 'true')
    return cost, cat


def gate(counts, cost):
    """Refuse to build a design with a module the era cannot research."""
    off = [u for u in counts if cost.get(u) is None or cost[u] > LIMIT]
    if off:
        raise SystemExit(f'off-era modules: {off} (limit {LIMIT:.0f})')
    return counts


def swap(counts, old, new, nmax=None):
    n = counts.pop(old, 0)
    if not n or (nmax is not None and n > nmax):
        if n:
            counts[old] = n
        return None
    counts[new] = counts.get(new, 0) + n
    return counts


def move(counts, src, take, uid, give):
    if counts.get(src, 0) - take < 0:
        return None
    counts[src] -= take
    if counts[src] == 0:
        del counts[src]
    counts[uid] = counts.get(uid, 0) + give
    return counts


def _gun(counts, cat):
    """The gun this design actually carries, not the centre's gun: after two rings of
    blending the launcher may be a turret the centre never had."""
    guns = [u for u in counts if cat.get(u, {}).get('dps')]
    return max(guns, key=lambda u: counts[u] * cat[u]['dps']) if guns else None


def _arm(counts, cat):
    arms = [u for u in counts if cat.get(u, {}).get('type') == 'Armor']
    return max(arms, key=lambda u: counts[u] * cat[u]['hp']) if arms else None


def nudges(counts, cat):
    """Last resort for a cell whose blend collapsed onto a parent: trade one gun for
    something the parents did not have, so the cell is still its own design."""
    g, a = _gun(counts, cat), _arm(counts, cat)
    out = []
    if g and a:
        for k in (1, 2, 3):
            if counts.get(g, 0) - k >= 1:
                out.append((f'blend-tank{k}', move(dict(counts), g, k, a, k)))
        out.append(('blend-locker', move(dict(counts), a, 1, 'OrdnanceLockerSmall', 3)))
        out.append(('blend-shield', move(dict(counts), a, 1, 'Fighter Shield', 2)))
        out.append(('blend-sensor', move(dict(counts), a, 1, 'SubspaceSensors', 1)))
    return [(n, t) for n, t in out if t]


AXES = {
    # the design's launcher, replaced by the era's strongest 2x2 energy turret
    'guns':      lambda c, cat: swap(c, _gun(c, cat), 'PhasorTurret2x2'),
    # the free kinetic turret: less reach, no ordnance to carry
    'kinetic':   lambda c, cat: swap(c, _gun(c, cat), 'ArmoredTurret'),
    # the other plate of that size - lighter if not tougher
    'plate':     lambda c, cat: swap(c, _arm(c, cat), PLATE),
    # one launcher traded for two more plate blocks
    'armour':    lambda c, cat: move(c, _gun(c, cat), 1, _arm(c, cat), 2),
    # the tank end: three launchers become plate
    'tank':      lambda c, cat: move(c, _gun(c, cat), 3, _arm(c, cat), 3),
    # spare power at the cost of a plate
    'reactor':   lambda c, cat: move(c, _arm(c, cat), 1, 'NuclearReactorMed', 1),
    # more magazines per launcher lost
    'locker':    lambda c, cat: move(c, _gun(c, cat), 1, 'OrdnanceLockerSmall', 6),
    # one more frigate drive for one fewer plate
    'engine':    lambda c, cat: move(c, _arm(c, cat), 1, 'FrigateEngine', 1),
    # the free fighter shield, four of them, for one launcher
    'shield':    lambda c, cat: move(c, _gun(c, cat), 1, 'Fighter Shield', 4),
    # a sensor in place of a plate: whoever sees first shoots first
    'sensor':    lambda c, cat: move(c, _arm(c, cat), 1, 'SubspaceSensors', 1),
}


def cells():
    return [(r, c) for r in range(5) for c in range(5)]


def dist(cell):
    return max(abs(cell[0] - CENTRE_CELL[0]), abs(cell[1] - CENTRE_CELL[1]))


def neighbours(cell):
    r, c = cell
    out = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == dc == 0:
                continue
            n = (r + dr, c + dc)
            if 0 <= n[0] < 5 and 0 <= n[1] < 5:
                out.append(n)
    return out


def role(uid, cat):
    """Which gene a module is: one gun, one plate, one plant, and so on. A blend must
    keep a gun and a plate, so it picks genes by role rather than by module uid - a uid
    vote drops anything only one parent carries, and that is how a cell loses its guns."""
    c = cat.get(uid, {})
    t = c.get('type')
    if c.get('dps') or t in ('Turret', 'Weapon', 'MissileLauncher', 'MainGun'):
        return 'gun'
    return {'Armor': 'armour', 'PowerPlant': 'plant', 'Engine': 'engine',
            'Command': 'command', 'Storage': 'store', 'PowerConduit': 'conduit',
            'Sensors': 'sensor', 'Special': 'special'}.get(t, 'other')


def blend(parent_counts, cat):
    """One gene per role, each taken whole from the nearest neighbour that leans hardest
    on that role: the gun comes from one parent, the plating from another. The design
    belongs to neither, which is the point of the outer ring."""
    out = {}
    roles = {}
    for counts in parent_counts:
        for uid, n in counts.items():
            roles.setdefault(role(uid, cat), []).append((uid, n, counts))
    for gene, entries in roles.items():
        pick = max(entries, key=lambda e: (sum(n for u, n in e[2].items()
                                             if role(u, cat) == gene), -len(e[0])))
        uid, n = pick[0], pick[1]
        for u, k in pick[2].items():
            if role(u, cat) != gene:
                continue
            out[u] = out.get(u, 0) + k
    return {u: n for u, n in out.items() if n > 0}


def signature(counts):
    return tuple(sorted(counts.items()))


def spec_for(name, counts, template, strict=True):
    spec = dict(template)
    spec['name'] = name
    spec['modules'] = [[u, n] for u, n in counts.items()]
    spec['strict'] = strict
    return spec


def write_design(spec, path, out_dir):
    json.dump(spec, open(path, 'w'), indent=2)
    design = os.path.join(DESIGNS, spec['name'] + '.design')
    for stale in (design, design + '.meta'):
        if os.path.exists(stale):
            os.unlink(stale)
    r = subprocess.run([sys.executable, os.path.join(TOOLS, 'mkdesign.py'), path],
                       capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(design):
        return None, (r.stderr or r.stdout).strip().split('\n')[-1][:160]
    uids = [l.split('=', 1)[1].split(';') for l in open(design, encoding='utf-8-sig')
            if l.startswith('ModuleUIDs=')][0]
    mods = int([l for l in open(design, encoding='utf-8-sig')
                if l.startswith('Modules=')][0].split('=')[1])
    if not any('Missile' in u or 'Turret' in u or 'Shield' in u for u in uids):
        return None, 'no weapon packed'
    return dict(design=design, modules=mods, uids=uids,
                summary=(r.stdout or '').strip().split('\n')[-1][:120]), None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['build', 'report'])
    ap.add_argument('--era-json', default=os.path.join(DATA, 'era-human.json'))
    ap.add_argument('--centre', default=os.path.join(TOOLS, 'era1/centre.json'))
    ap.add_argument('--tag', default='e1')
    ap.add_argument('--flights', type=int, default=1, help='repeats per design')
    args = ap.parse_args()
    if args.cmd == 'report':
        return report(args.tag)

    cost, cat = read_era(args.era_json)
    template = json.load(open(args.centre))
    global GUN, ARMOUR, PLATE
    centre_counts = {u: n for u, n in template['modules']}
    GUN = max((u for u in centre_counts if cat.get(u, {}).get('dps')), key=lambda u: cat[u]['dps'])
    ARMOUR = next(u for u in centre_counts if cat.get(u, {}).get('type') == 'Armor')
    same = [u for u in cat if cat[u]['type'] == 'Armor' and cat[u]['w'] == cat[ARMOUR]['w']
            and u != ARMOUR and cost.get(u) is not None and cost[u] <= LIMIT]
    PLATE = max(same, key=lambda u: cat[u]['hp']) if same else ARMOUR
    print(f'   gate: {ARMOUR} -> {PLATE}, gun {GUN}')
    gate(centre_counts, cost)

    out_dir = os.path.join(TOOLS, 'era1')
    os.makedirs(out_dir, exist_ok=True)
    for stale in glob.glob(os.path.join(out_dir, f'{args.tag}-r*c*.json')):
        os.unlink(stale)
    built = {}          # cell -> (name, counts)
    cells_meta = []
    used = set()

    def place(cell, counts, axis, parents):
        gate(counts, cost)
        if signature(counts) in used:
            return False
        name = f"E1 r{cell[0]}c{cell[1]}"
        path = os.path.join(out_dir, f'{args.tag}-r{cell[0]}c{cell[1]}.json')
        spec = spec_for(name, counts, template)
        info, err = write_design(spec, path, out_dir)
        if info is None and spec['strict']:
            spec['strict'] = False
            info, err = write_design(spec, path, out_dir)
        if info is None:
            print(f'   {name:<10} [{axis}] did not pack: {err}')
            return False
        used.add(signature(counts))
        built[cell] = (name, counts)
        dps = sum(cat.get(u, {}).get('dps', 0.0) * n for u, n in counts.items())
        hp = sum(cat.get(u, {}).get('hp', 0.0) * n for u, n in counts.items())
        mass = sum(cat.get(u, {}).get('mass', 0.0) * n for u, n in counts.items())
        cells_meta.append(dict(name=name, row=cell[0], col=cell[1], ring=dist(cell),
                               axis=axis, parents=[p[0] for p in parents],
                               modules=counts, dps=round(dps, 1), hp=round(hp),
                               mass=round(mass), design=info['design']))
        return True

    print(f'== centre {CENTRE_CELL} ({len(centre_counts)} module kinds, limit {LIMIT:.0f} points)')
    place(CENTRE_CELL, dict(centre_counts), 'centre', [])

    print('== ring 1: one axis each')
    for cell, axis in RING1.items():
        counts = AXES[axis](dict(centre_counts), cat)
        if counts is None:
            print(f'   {cell} [{axis}] no legal change')
            continue
        place(cell, counts, axis, [(f'centre', centre_counts)])
        print(f'   r{cell[0]}c{cell[1]:<4} [{axis}]')

    print('== ring 2: nearest-neighbour blends')
    outer = sorted([c for c in cells() if dist(c) == 2], key=lambda c: (c[0] + c[1], c[0]))
    for cell in outer:
        near = [c for c in neighbours(cell) if c in built]
        if not near:
            continue
        counts = blend([built[c][1] for c in near], cat)
        label = '+'.join(built[c][0].split(' ')[-1] for c in near)
        ok = place(cell, counts, 'blend', [(built[c][0], built[c][1]) for c in near])
        if not ok:
            # a plain majority can collapse onto a parent; fold in one more axis
            parents = [(built[c][0], built[c][1]) for c in near]
            for axis, fn in AXES.items():
                trial = fn(dict(counts), cat)
                if trial and place(cell, trial, 'blend+' + axis, parents):
                    ok = True
                    break
            if not ok:
                for label, trial in nudges(counts, cat):
                    if place(cell, trial, label, parents):
                        ok = True
                        break
        print(f'   r{cell[0]}c{cell[1]:<4} from {label:<28} {"ok" if ok else "FAILED"}')

    cells_meta.sort(key=lambda m: (m['ring'], m['row'], m['col']))
    side = os.path.join(DATA, f'grid-{args.tag}.json')
    json.dump(dict(tag=args.tag, era_limit=LIMIT, centre=list(CENTRE_CELL),
                   template=template.get('hull'), cells=cells_meta),
              open(side, 'w'), indent=2)
    print(f'\n== {len(cells_meta)}/25 cells built -> {side}')

    flyable = [m for m in cells_meta if m['ring'] <= 2]
    chunk = 9
    specs = []
    for i in range(0, len(flyable), chunk):
        part = flyable[i:i + chunk]
        tag = f'{args.tag}{chr(97 + i // chunk)}'
        path = os.path.join(DATA, f'arena-{tag}.txt')
        with open(path, 'w') as f:
            for m in part:
                for k in range(args.flights):
                    f.write(f"{m['name']}|{template['opponent']}|{tag}-{k + 1}\n")
        specs.append(path)
        print(f'   {path}: {len(part)} designs x {args.flights}')
    return 0 if len(cells_meta) == 25 else 1


def load_round(tag):
    runs = []
    for path in sorted(glob.glob(os.path.join(DATA, f'duel-{tag}*-*.json'))):
        r = json.load(open(path))
        dealt = sum(w['Absorbed'] for w in r['Weapons'] if w['Attacker'].startswith('A:'))
        taken = sum(w['Absorbed'] for w in r['Weapons'] if w['Attacker'].startswith('B:'))
        kill = r['Winner'].startswith('A:')
        death = r['Winner'].startswith('B:')
        far = max((s['Distance'] for s in (r.get('Samples') or [])), default=0.0)
        void = dealt <= 0 or (taken <= 0 and not kill) or (r['StartRange'] > 0 and far > r['StartRange'] * 4)
        runs.append(dict(design=r['AttackerDesign'], dealt=dealt, taken=taken, kill=kill,
                         death=death, void=void,
                         fitness=(dealt + 1.0) / (taken + 1.0) + 3.0 * kill - 3.0 * death,
                         cost=r['ShipA']['Cost'], duration=r['Duration'], end=r['EndReason']))
    return runs


def report(tag):
    path = os.path.join(DATA, f'grid-{tag}.json')
    if not os.path.exists(path):
        # a flight tag (e1f) reports against the grid it was built from (e1)
        path = os.path.join(DATA, 'grid-' + tag.rstrip('abcdefghij') + '.json')
    side = json.load(open(path))
    runs = load_round(tag)
    if not runs:
        print(f'no duel-{tag}*.json yet')
        return 1
    by_design = {}
    for r in runs:
        by_design.setdefault(r['design'], []).append(r)
    grid = {}
    for m in side['cells']:
        rs = by_design.get(m['name']) or []
        if not rs:
            continue
        wins = sum(r['kill'] for r in rs)
        voids = sum(r['void'] for r in rs)
        fit = sum(r['fitness'] for r in rs) / len(rs)
        grid[(m['row'], m['col'])] = dict(m=m, fit=fit, wins=wins, n=len(rs), voids=voids,
                                          dealt=sum(r['dealt'] for r in rs) / len(rs),
                                          taken=sum(r['taken'] for r in rs) / len(rs),
                                          cost=rs[0]['cost'], end=rs[0]['end'])
    print(f'== grid {tag}: {len(runs)} flights, {len(grid)}/25 cells reported, '
          f'era limit {side["era_limit"]:.0f}')
    for r in range(5):
        row = []
        for c in range(5):
            g = grid.get((r, c))
            row.append('     .      ' if not g else f'{g["fit"]:>6.2f}{"W" if g["wins"] else " "}{"!" if g["voids"] else " "} ')
        print('  ' + ' | '.join(row))
    print('\n== ranked (fitness = dealt/taken + 3*kill - 3*death)')
    for g in sorted(grid.values(), key=lambda g: -g['fit']):
        m = g['m']
        print(f"  r{m['row']}c{m['col']} {m['axis']:<8} fit {g['fit']:>6.2f} "
              f"{g['wins']}/{g['n']} kills dealt {g['dealt']:>7.0f} taken {g['taken']:>7.0f} "
              f"cost {g['cost']:>5.0f} [{g['end']}]"
              + ('  VOID' if g['voids'] else '')
              + (f"  parents {'+'.join(m['parents'])}" if m['parents'] else ''))
    best = max(grid.values(), key=lambda g: g['fit'])
    print(f"\n== winner: {best['m']['name']} ({best['m']['axis']})")
    return 0


if __name__ == '__main__':
    sys.exit(main())
