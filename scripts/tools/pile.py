#!/usr/bin/env python3
"""Give the script a pile, and it sorts it and builds the ship.

The design is written down as parts, not as geometry: a pile is `module x count`, plus a hull and a
stance. `mkdesign.py` decides where each part goes; this tool decides the order parts are tried in
and, when a gun will not fit, retries the pile a few ways before giving up.

    python3 tools/pile.py piles-e1.json             # build every pile in the file
    python3 tools/pile.py piles-e1.json --dry-run   # sort and price them, write nothing

A pile file is a list, or an object with `piles`:

    {"piles": [{"name": "E1 Gunboat kinetic brawler", "hull": "Gunboat",
                "stance": "ShortRange", "seed": 3,
                "pile": [["ArmoredTurret", 4], ["Fusion Reactor", 1], ["Engine", 1],
                         ["Cockpit", 1], ["SteelArmorSmall", 20]]}]}

Why a ladder: mkdesign places plants and engines, routes the power network, and only then places the
guns, so a 3x3 turret on a small hull competes with the conduit run for the last edge cells. A pile
that names the parts is still the user's decision; which attempt fits is the script's problem.
"""
import argparse
import json
import os
import subprocess
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
TOOLS = os.path.join(DATA, 'tools')
sys.path.insert(0, TOOLS)
import erapool                                                      # noqa: E402
import roleof                                                       # noqa: E402
import signature                                                    # noqa: E402

# What goes in first. Reactors and bridges are small and constrain the power network, so they land
# before the parts that compete for the same cells; armour fills whatever is left.
CLASS = {'PowerPlant': 0, 'Command': 1, 'Engine': 2, 'Weapon': 3, 'Shield': 4, 'Armor': 5}
CRITICAL = ('Weapon', 'PowerPlant', 'Engine', 'Command')


def klass(uid, cat):
    m = cat.get(uid) or {}
    if m.get('dps'):
        return CLASS['Weapon']
    return CLASS.get(m.get('type'), 3 if m.get('shield') else 6)


def sorted_pile(pile, cat):
    """Pile order the packer gets: class, then largest, then name for a stable tie-break."""
    expanded = []
    for uid, count in pile:
        if uid == 'PowerConduit':
            continue                    # the packer builds the network itself
        expanded.append((klass(uid, cat), -(cat[uid]['area'] if uid in cat else 1), uid, int(count)))
    expanded.sort()
    return [[uid, count] for _, _, uid, count in expanded]


def variants(entry, cat):
    """The pile as authored, then the retries that free cells for the conduit run.

    Trimming a reactor is first because it is the cheapest thing to lose: one fewer plant is a
    little less power, while one fewer gun is a ship that cannot fight. Armour goes last because
    it is the part that is only there to fill space.
    """
    yield entry, 'as authored'
    pile = [[u, n] for u, n in entry['pile']]
    for cut in (1, 2):
        v = [[u, n - 1] if cat[u]['type'] == 'PowerPlant' and n > 1 else [u, n] for u, n in pile]
        if v != pile:
            yield dict(entry, pile=v), f'one fewer plant (x{cut})'
    if any(cat[u]['type'] == 'Armor' for u, _ in pile):
        yield dict(entry, pile=[[u, n] for u, n in pile if cat[u]['type'] != 'Armor']), 'no armour'


def attempt(entry, order, cat, hulls, techs, gates):
    """Write the spec, build it, and report what actually got placed."""
    hull = roleof.hull_record(entry['hull'], hulls)
    spec = dict(hull=hull['name'], role=hull['role'], style=hull['style'],
                combatState=entry.get('stance', 'ShortRange'), name=entry['name'],
                modules=order, strict=False, era=entry.get('era', 'e1'),
                family=entry.get('family', 'authored'), defence=entry.get('defence', ''),
                stance=entry.get('stance', 'ShortRange'))
    if entry.get('seed') is not None:
        spec['seed'] = entry['seed']
    if entry.get('mirror'):
        spec['mirror'] = True
    path = os.path.join(TOOLS, 'piles', entry['name'].replace(' ', '-') + '.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(spec, open(path, 'w'), indent=2)
    design = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes', entry['name'] + '.design')
    for stale in (design, design + '.meta'):
        if os.path.exists(stale):
            os.unlink(stale)
    r = subprocess.run([sys.executable, os.path.join(TOOLS, 'mkdesign.py'), path],
                       capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(design):
        why = (r.stdout + r.stderr).strip().splitlines()
        return None, None, why[-1] if why else 'mkdesign refused'
    d = signature.parse(design)
    placed = signature.pile(d)
    wanted = dict(entry['pile'])
    dropped = {u: n - placed.get(u, 0) for u, n in wanted.items() if placed.get(u, 0) < n}
    armed = any(cat.get(u, {}).get('dps') for u in placed)
    critical = sum(n for u, n in dropped.items() if cat.get(u, {}).get('type') in CRITICAL)
    return d, dict(dropped=dropped, armed=armed, critical=critical), None


def build(entry, cat, hulls, techs, gates, dry_run=False):
    hull = roleof.hull_record(entry['hull'], hulls)
    if hull is None:
        return f"{entry['name']}: hull {entry['hull']!r} is not in the tree"
    order = sorted_pile(entry['pile'], cat)
    area = sum(cat[u]['area'] * n for u, n in order if u in cat)
    cost = erapool.design_research(techs, gates, hulls, hull['name'], dict(order))
    head = (f"{entry['name']}: {hull['visible']} {hull['cells']} cells, pile {area} cells, "
            f"{len(order)} part types, {cost:,.0f} research")
    if dry_run:
        print(head)
        for uid, n in order:
            print(f"   {uid:<32} x{n:<3} area {cat[uid]['area'] * n:>3}")
        return True

    best, used = None, None
    for variant, rung in variants(entry, cat):
        d, report, err = attempt(variant, sorted_pile(variant['pile'], cat), cat, hulls, techs, gates)
        if d is None:
            continue
        score = (report['critical'], 0 if report['armed'] else 1, sum(report['dropped'].values()))
        if best is None or score < best[0]:
            best = (score, variant, d, report, rung)
        if report['armed'] and report['critical'] == 0:
            break                       # nothing important left behind: ship it

    if best is None:
        return f'{head}\n   NOT BUILT: every attempt was refused by mkdesign'
    score, variant, d, report, rung = best
    # The loop stops as soon as one attempt is clean, so the file on disk is normally this one; when
    # the best attempt came earlier, rebuild it rather than leave a worse ship behind.
    d, report, _ = attempt(variant, sorted_pile(variant['pile'], cat), cat, hulls, techs, gates)
    placed = signature.pile(d)
    pool = roleof.hull_record(d['hull'], hulls) or {}
    role, why = roleof.design_role(placed, cat, roleof.hull_cells(pool, cat, placed),
                                   hull_role=pool.get('role', 'frigate'),
                                   declared=d.get('role'), name=d['name'])
    flow, store, draw, salvo, ord_rate = erapool.design_power(cat, placed)
    out = [head, f'   built {signature.module_signature(d)}',
           f'   role {role} ({why}); power flow/draw {flow:.0f}/{draw:.0f}'
           + ('  <-- UNDER-POWERED' if flow < draw else ''),
           f"   stance {d.get('stance')}" + (f'; attempt: {rung}' if rung != 'as authored' else '')]
    if not report['armed']:
        # Leave nothing on disk: an unarmed .design is a free win in the next run, and the pool
        # builder already refuses to keep one (it deletes the file rather than ship a hulk).
        design = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes', entry['name'] + '.design')
        for stale in (design, design + '.meta'):
            if os.path.exists(stale):
                os.unlink(stale)
        out.append('   NO WEAPON PLACED: this ship cannot fight, so its .design was removed')
    if report['dropped']:
        out.append('   dropped: ' + ', '.join(f'{u} {n}' for u, n in report['dropped'].items()))
    print('\n'.join(out))
    return report['armed']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('file', help='JSON: a list of piles, or {"piles": [...]}')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--limit', type=float, default=1830.0,
                    help='research ceiling each module must sit under (default era 1)')
    ap.add_argument('--no-gate', action='store_true',
                    help="keep every design the packer wrote, without the shipyard's ruling")
    args = ap.parse_args()

    cat = erapool.read_catalog()
    d, cost, secret, gates, hulls = erapool.read_era(erapool.ERA)
    techs = d['techs']
    data = json.load(open(args.file))
    entries = data.get('piles') if isinstance(data, dict) else data

    illegal, ok = [], 0
    for e in entries:
        bad = [u for u, _ in e['pile'] if not erapool.legal(u, cost, secret, args.limit, gates)]
        if bad:
            illegal.append(f"{e['name']}: {', '.join(bad)}")
            continue
        if build(e, cat, hulls, techs, gates, args.dry_run):
            ok += 1
        print()
    if illegal:
        print('ILLEGAL at this research ceiling:')
        for line in illegal:
            print('   ' + line)
    print(f'{ok} of {len(entries)} piles built' + (' (dry run)' if args.dry_run else ''))

    # Build, then the shipyard judges: a design that cannot fire, cannot reach, or was never
    # finished is deleted here rather than flown in the next arena run.
    gated = True
    if not args.dry_run and not args.no_gate:
        print()
        gated = subprocess.run([sys.executable, os.path.join(TOOLS, 'gate.py'), args.file]).returncode == 0
    return 0 if (ok == len(entries) and gated) else 1


if __name__ == '__main__':
    sys.exit(main())
