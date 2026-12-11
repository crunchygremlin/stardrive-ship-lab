#!/usr/bin/env python3
"""One generation of the design loop: read an arena round, rank the nine fights, and write
the next round's specs - the elite plus eight single-axis mutations of it.

Fitness is the exchange rate the loop actually measures: damage absorbed by the enemy per
point absorbed by us, with a large bonus for a kill and a small penalty for needing the full
time limit. Cost is reported, not folded in, so a cheaper ship that wins the exchange still
has to justify itself on the next read.

Design space for the nearest-neighbour step is a small vector per design:
    (turrets, armour count, weapon dps, armour hp, mass, cost)
Mutations are one axis at a time, sampled around the elite; the script prints the L1 distance
from the elite so the round is visibly a neighbourhood, not nine unrelated ships.

    python3 evolve.py --round g1 --specs gen1 --out gen2 --tag g2
"""
import argparse
import glob
import json
import os
import subprocess
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
TOOLS = os.path.join(DATA, 'tools')
DESIGNS = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes')


def read_catalog():
    mods = {}
    for line in open(os.path.join(DATA, 'catalog.txt')):
        if not line.startswith('MODULE|'):
            continue
        p = line.rstrip('\n').split('|')
        if len(p) < 30:
            continue
        sx, sy = p[4].split(',')
        mods[p[1]] = dict(uid=p[1], type=p[2], size=(int(sx), int(sy)),
                          cost=float(p[5]), mass=float(p[6]), hp=float(p[7]), tech=int(p[21]),
                          dps=float(p[24]), rng=float(p[25]), tags=p[29],
                          flow=float(p[10]), store=float(p[11]), powerfire=float(p[27]),
                          turret=(len(p) > 30 and p[30].strip().lower() == 'true'))
    return mods


def design_slots(name):
    """Module UID -> count, read back from the generated .design."""
    path = os.path.join(DESIGNS, name + '.design')
    uids, slots = [], []
    for raw in open(path, encoding='utf-8-sig'):
        line = raw.strip()
        if line.startswith('ModuleUIDs='):
            uids = line.split('=', 1)[1].split(';')
        elif line and line[0].isdigit() and ';' in line:
            slots.append(uids[int(line.split(';')[1])])
    counts = {}
    for uid in slots:
        counts[uid] = counts.get(uid, 0) + 1
    return counts


WEAPON_TYPES = ('Turret', 'Weapon', 'MainGun', 'MissileLauncher', 'Bomb', 'Drone')


def is_weapon(m):
    """Missiles and main guns are weapons too: the best mount on a small hull at the full tree
    is a RocketLauncher, and a mutator that only knows `Turret` finds nothing to change."""
    return m['type'] in WEAPON_TYPES or m['dps'] > 0


def vector(counts, mods):
    turrets = sum(n for u, n in counts.items() if is_weapon(mods[u]))
    armour = sum(n for u, n in counts.items() if mods[u]['type'] == 'Armor')
    dps = sum(mods[u]['dps'] * n for u, n in counts.items())
    hp = sum(mods[u]['hp'] * n for u, n in counts.items())
    mass = sum(mods[u]['mass'] * n for u, n in counts.items())
    cost = sum(mods[u]['cost'] * n for u, n in counts.items())
    return [turrets, armour, dps, hp, mass, cost]


def distance(a, b, scale):
    return sum(abs(x - y) / s for x, y, s in zip(a, b, scale))


def load_round(tag, stamp=None):
    """Per-pair json written by the arena: one file per fight, tagged <gN>-<i>.
    A tag flown more than once leaves one stamp per run; read one run, not the pile."""
    paths = sorted(glob.glob(os.path.join(DATA, 'duel-' + tag + '-*.json')))
    if paths:
        stamp = stamp or max(p[:-5].rsplit('-', 1)[-1] for p in paths)
        paths = [p for p in paths if p[:-5].endswith('-' + stamp)]
    print(f'   reading {len(paths)} fights from stamp {stamp}')
    runs = []
    for path in paths:
        r = json.load(open(path))
        dealt = sum(w['Absorbed'] for w in r['Weapons'] if w['Attacker'].startswith('A:'))
        taken = sum(w['Absorbed'] for w in r['Weapons'] if w['Attacker'].startswith('B:'))
        kills = 1 if r['Winner'].startswith('A:') else 0
        deaths = 1 if r['Winner'].startswith('B:') else 0
        samples = r.get('Samples') or []
        far = max((s['Distance'] for s in samples), default=0.0)
        disengaged = r['StartRange'] > 0 and far > r['StartRange'] * 4
        # A fight is only evidence when both sides drew blood and neither ran away.
        void = dealt <= 0 or (taken <= 0 and kills == 0) or disengaged
        fitness = (dealt + 1.0) / (taken + 1.0) + 3.0 * kills - 3.0 * deaths
        runs.append(dict(file=os.path.basename(path), design=r['AttackerDesign'],
                         opponent=r['DefenderDesign'], dealt=dealt, taken=taken,
                         fitness=fitness, duration=r['Duration'], winner=r['Winner'],
                         end=r['EndReason'], hits=r['HitCount'], pair=r.get('Pair', 0),
                         void=void, far=far,
                         cost=r['ShipA']['Cost'], strength=r['ShipA']['Strength']))
    return runs


def mutate(elite, mods, axis, times=1):
    """One-axis change to the elite's shopping list, applied `times` so a second pass can
    produce a different point in the same direction when the first already exists."""
    counts = {u: n for u, n in elite}

    def apply_once():
        turret = next((u for u, n in counts.items() if is_weapon(mods[u])), None)
        armour = next((u for u, n in counts.items() if mods[u]['type'] == 'Armor'), None)
        # A generator is a capability, not a type label: `BosonTransmiter` is typed PowerPlant and
        # makes 1 power/s with no store, so a mutator that only reads the type can add a
        # transmitter to a ship that then cannot fire. Ask for flow, the same rule erapool uses.
        plant = next((u for u, n in counts.items()
                      if mods[u]['type'] == 'PowerPlant' and mods[u]['flow'] >= 100), None)
        locker = next((u for u, n in counts.items() if 'Ordnance' in u), None)
        if turret is None or armour is None:
            return False

        def add(uid, delta):
            if uid is None:
                return False
            n = counts.get(uid, 0) + delta
            if n < 0:
                return False
            counts[uid] = n
            return True

        if axis == 'guns':
            # a real turret with real range; fixed-arc mounts measured 0 damage at this turn rate
            # Same mounting as the elite: a missile rack cannot become a turret, but a better
            # rack of the same footprint can replace it.
            cands = [m for m in mods.values()
                     if m['type'] == mods[turret]['type'] and m['turret'] == mods[turret]['turret']
                     and m['size'] == mods[turret]['size'] and m['uid'] != turret
                     and m['dps'] > mods[turret]['dps'] and m['rng'] >= 4000
                     and m['powerfire'] <= 50 and 'beam' not in m['tags']]
            if not cands:
                return False
            best = max(cands, key=lambda m: m['dps'])
            counts[best['uid']] = counts.pop(turret)
        elif axis == 'armour':
            return add(turret, -1) and add(armour, +2)
        elif axis == 'reactor':
            return add(plant, +1) and add(armour, -2)
        elif axis == 'plate':
            cands = [m for m in mods.values()
                     if m['type'] == 'Armor' and m['size'] == mods[armour]['size']
                     and m['uid'] != armour and m['hp'] > mods[armour]['hp'] and m['tech'] <= 15]
            if not cands:
                return False
            best = max(cands, key=lambda m: m['hp'])
            counts[best['uid']] = counts.pop(armour)
        elif axis == 'locker':
            return add(turret, -1) and add(locker, +2)
        elif axis == 'tank':
            return add(turret, -2) and add(armour, +5)
        elif axis == 'heavy':
            return add(turret, -1) and add(armour, +4)
        elif axis == 'beam':
            cands = [m for m in mods.values()
                     if 'beam' in m['tags'] and m['turret'] == mods[turret]['turret']
                     and m['size'] == mods[turret]['size'] and m['dps'] > mods[turret]['dps']]
            if not cands:
                return False
            best = max(cands, key=lambda m: m['dps'])
            counts[best['uid']] = counts.pop(turret)
        else:
            return False
        return True

    for _ in range(times):
        if not apply_once():
            return None
    return [[u, n] for u, n in counts.items() if n > 0]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--round', required=True, help='arena tag of the round to read, e.g. g1')
    ap.add_argument('--specs', required=True, help='directory with the round specs (gen1)')
    ap.add_argument('--out', required=True, help='directory for the next round specs (gen2)')
    ap.add_argument('--tag', required=True, help='arena tag for the next round, e.g. g2')
    ap.add_argument('--keep', type=int, default=1, help='how many of the best are re-flown')
    ap.add_argument('--stamp', default=None,
                    help='UTC stamp of the arena run to read (default: the newest for --round)')
    args = ap.parse_args()

    mods = read_catalog()
    runs = load_round(args.round, args.stamp)
    if not runs:
        print(f'no duel-{args.round}-*.json in {DATA}')
        return 1

    specs = {}
    for path in glob.glob(os.path.join(TOOLS, args.specs, '*.json')):
        spec = json.load(open(path))
        specs[spec['name']] = (path, spec)

    print(f'== round {args.round}: {len(runs)} fights')
    for r in sorted(runs, key=lambda r: -r['fitness']):
        counts = design_slots(r['design'])
        v = vector(counts, mods)
        flag = ' VOID' if r['void'] else ''
        print(f"  {r['design']:<12} fit {r['fitness']:>6.2f}  dealt {r['dealt']:>7.0f} taken {r['taken']:>7.0f}  "
              f"cost {r['cost']:>5.0f} turrets {v[0]:>2} armour {v[1]:>2} dps {v[2]:>7.0f} "
              f"hp {v[3]:>7.0f}  [{r['end']}, max {r['far']:.0f}]{flag}")

    valid = [r for r in runs if not r['void']]
    if not valid:
        print('every fight in this round was void')
        return 1
    elite = max(valid, key=lambda r: r['fitness'])
    elite_spec_path, elite_spec = specs[elite['design']]
    elite_counts = design_slots(elite['design'])
    elite_vec = vector(elite_counts, mods)
    scale = [1, 1, 1000, 10000, 100, 100]
    print(f"\n== elite: {elite['design']} (fitness {elite['fitness']:.2f})")
    print(f"   design vector {elite_vec}")

    out_dir = os.path.join(TOOLS, args.out)
    os.makedirs(out_dir, exist_ok=True)
    for stale in glob.glob(os.path.join(out_dir, '*.json')):
        os.unlink(stale)
    axes = ['guns', 'armour', 'reactor', 'plate', 'locker', 'tank', 'heavy', 'beam']
    plan = [(axis, k) for k in (1, 2, 3, 4) for axis in axes]
    next_specs = []

    print(f'\n== building up to {8} mutated designs for round {args.tag}')
    made = 0
    for axis, k in plan:
        if made >= 8:
            break
        modules = mutate([(u, n) for u, n in elite_spec['modules']], mods, axis, times=k)
        if modules is None:
            print(f'   skip {axis}x{k}: no legal mutation')
            continue
        name = f'AI {args.tag.upper()} V{made + args.keep}'
        spec = dict(elite_spec)
        spec['name'] = name
        spec['modules'] = modules
        path = os.path.join(out_dir, f'{args.tag}-v{made + args.keep}.json')
        json.dump(spec, open(path, 'w'), indent=2)

        stale = os.path.join(DESIGNS, name + '.design')
        if os.path.exists(stale):
            os.unlink(stale)
        r = subprocess.run([sys.executable, os.path.join(TOOLS, 'mkdesign.py'), path],
                           capture_output=True, text=True)
        if r.returncode != 0:
            err = (r.stderr or r.stdout).strip().split('\n')[-1]
            print(f'   {name:<12} [{axis}x{k}] did not pack: {err}')
            os.unlink(path)
            continue
        made += 1
        v = vector(design_slots(name), mods)
        print(f'   {name:<12} [{axis}x{k}] distance from elite {distance(v, elite_vec, scale):.2f}')
        next_specs.append((name, path, axis))

    for k in range(args.keep):
        name = f'AI {args.tag.upper()} V{k}'
        spec = dict(elite_spec)
        spec['name'] = name
        path = os.path.join(out_dir, f'{args.tag}-v{k}.json')
        json.dump(spec, open(path, 'w'), indent=2)
        stale = os.path.join(DESIGNS, name + '.design')
        if os.path.exists(stale):
            os.unlink(stale)
        subprocess.run([sys.executable, os.path.join(TOOLS, 'mkdesign.py'), path],
                       capture_output=True, text=True)
        next_specs.insert(k, (name, path, 'elite'))

    arena = os.path.join(DATA, f'arena-{args.tag}.txt')
    built = [n for n in next_specs if os.path.exists(os.path.join(DESIGNS, n[0] + '.design'))]
    with open(arena, 'w') as f:
        for name, _, _ in built:
            f.write(f'{name}|{elite["opponent"]}|{args.tag}-{name.split()[-1].lower()}\n')
    print(f'\n== arena spec {arena} ({len(built)} fights vs {elite["opponent"]})')
    return 0


if __name__ == '__main__':
    sys.exit(main())
