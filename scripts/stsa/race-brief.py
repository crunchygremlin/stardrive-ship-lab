#!/usr/bin/env python3
"""One race's build brief: everything a line needs, read from the mod itself.

`tech-line.py --race X` answers the rung ladder and `--fruit` answers "what gun
could I carry"; neither answers "how do I build this race" in one place, so every
new race started by re-deriving its theme, its free kit, its plate and its engine
choice by hand.  This prints all of it, gated the way the game gates it:

  - the race's own dials: traits, ShipCostMod / ModHpModifier, crew levels;
  - the modules already unlocked at rung 0 (that is what a free hull can carry);
  - the hull ladder, cheapest hull per reach, with cells and role;
  - live weapons grouped by the tech that unlocks them (the purchase), best
    damage per cell first, with arc, range and PD flag;
  - armour, shields, plants and engines, best per cell, with the reach that
    buys them - the four menus a layout is actually chosen from;
  - the traps this race has: no free plate, a fill default that is dead for it,
    a gun with no firing arc.

Everything is recomputed from content, so a mod update is answered by re-running
it and diffing, not by remembering.

    python3 tools/race-brief.py --race Romulan
    python3 tools/race-brief.py --race Cardassia --json /tmp/card.json
    python3 tools/race-brief.py --race vulcan --top 3 --band-cap 5

The view is `tech-line.py`'s: pristine Content plus the install's Mods, so a
patched install Content cannot be counted twice.
"""
import os, argparse
import collections
import importlib.util
import json
import os
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get('STSA_SHIP_REPO') or (os.path.expanduser('~/Code/STSA-Ship') if os.path.isdir(os.path.expanduser('~/Code/STSA-Ship')) else os.path.dirname(HERE))

COMBAT_ROLES = ('corvette', 'frigate', 'cruiser', 'battleship', 'capital')
DIAL_TAGS = ('ShipCostMod', 'ModHpModifier', 'ProductionPace', 'BaseShipLevel',
             'BonusFighterLevels', 'TargetingModifier', 'TargetAccuracy',
             'TargetTracking', 'Militaristic', 'Eagle Eyed')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    saved, sys.argv = sys.argv, [name]
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.argv = saved
    return mod


def text(node, tag, default=''):
    e = node.find(tag) if node is not None else None
    return default if e is None or e.text is None else e.text.strip()


def race_dials(mod_dir, race_name, L):
    """Traits as the player sees them, and the dial each one actually moves."""
    path = os.path.join(mod_dir, 'Races', race_name + '.xml')
    traits = []
    if os.path.exists(path):
        root = ET.parse(path).getroot()
        first = root.find('Traits/TraitSets/TraitSet/TraitOptions')
        traits = [(e.text or '').strip() for e in (first if first is not None else [])
                  if (e.text or '').strip()]
    options = {}
    tr_path = os.path.join(mod_dir, 'RacialTraits', 'RacialTraits.xml')
    if os.path.exists(tr_path):
        for opt in ET.parse(tr_path).getroot().iter('RacialTraitOption'):
            name = text(opt, 'TraitName')
            if name:
                options[name] = opt
    dials = collections.defaultdict(float)
    notes = []
    for t in traits:
        opt = options.get(t)
        if opt is None:
            continue
        for tag in DIAL_TAGS:
            v = text(opt, tag)
            if v:
                try:
                    dials[tag] += float(v)
                except ValueError:
                    notes.append('%s: %s' % (t, v))
    return dict(traits=traits, dials=dict(dials), notes=notes,
                ship_type=L.ship_type)


def module_arcs(L):
    """FieldOfFire per module UID (degrees). Absent means 0: a gun that cannot bear.

    Keyed by the UID inside the file *and* by the lowercased file stem, because
    `Content.files` hands back lowercased stems: keying by stem alone made every
    UID with a capital (`particalPhasor_beam_mk1`) miss and fall back to 360, so
    a 15-degree bow lance read as a full-arc mount.
    """
    out = {}
    for stem, f in L.content.files('ShipModules', 'module').items():
        try:
            root = ET.parse(f).getroot()
        except ET.ParseError:
            continue
        v = text(root, 'FieldOfFire')
        try:
            deg = int(float(v)) if v else 0
        except ValueError:
            deg = 0
        out[stem] = deg
        uid = text(root, 'UID')
        if uid:
            out[uid] = deg
    return out


def ship_fit(L, uid):
    """Would the yard offer this module on any combat hull?

    `ModuleSelectScrollList` hides a module whose role flags are all false, so a
    station battery is not an option however good its numbers look.
    """
    return any(L.fits_role(uid, role) for role in COMBAT_ROLES)


def rows(L, arcs):
    """Every live module the race can buy, flattened to the numbers a line uses."""
    out = []
    for uid, reach in L.module_cost.items():
        m = L.modules.get(uid)
        if not m or not ship_fit(L, uid):
            continue
        w = L.gun(uid)
        cells = max(m['xsize'] * m['ysize'], 1)
        weapon = dict(dps=w['dps'], range=w['range'], cls=w['cls'],
                      tags=w['tags']) if w else None
        out.append(dict(
            uid=uid, reach=reach, cells=cells, type=m['type'],
            x=m['xsize'], y=m['ysize'], restrictions=m['restrictions'],
            health=m['health'], shield=m['shield_power'], flow=m['power_flow'],
            thrust=m['thrust'], draw=m['power_draw'], weapon=weapon,
            # no <FieldOfFire> means 360 here, the same convention shiplayout.py
            # and the compiler use (`arc or 360`)
            arc=arcs.get(uid) or 360, tech=L.module_tech.get(uid),
            tech_name=(L.techs.get(L.module_tech.get(uid)) or {}).get('name', '')))
    return out


def bands(rungs, cap=6):
    """The reach values a line actually stops at: rung 0 plus each new hull."""
    out = [0.0]
    for r in rungs:
        if r['reach'] > 0 and r['reach'] not in out:
            out.append(r['reach'])
    return out[:cap] if cap else out


def best_by(rows, key, limit=5, floor=0.0):
    got = [r for r in rows if key(r) and key(r) > floor]
    got.sort(key=lambda r: (-key(r), r['reach']))
    return got[:limit]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--race', default='Klingon')
    ap.add_argument('--install', default=os.path.join(REPO, 'stardrives', 'stardrive1', 'game'))
    ap.add_argument('--mod', default='Star Trek')
    ap.add_argument('--top', type=int, default=4, help='rows per menu (default 4)')
    ap.add_argument('--all-rungs', action='store_true',
                    help='every hull rung, not just the first six (for a full crawl)')
    ap.add_argument('--json')
    a = ap.parse_args()

    tl = _load('tl', os.path.join(HERE, 'tech-line.py'))
    L = tl.Line(tl.default_view(a.install), a.mod, a.race)
    dials = race_dials(L.content.mod_dir, a.race, L)
    arcs = module_arcs(L)
    everything = rows(L, arcs)
    rungs = L.rungs(COMBAT_ROLES)
    steps = bands(rungs, cap=0 if a.all_rungs else 6)

    # --- hull ladder: one row per distinct reach, the big hull first
    by_reach = collections.OrderedDict()
    for r in rungs:
        by_reach.setdefault(r['reach'], []).append(r)
    hull_rows = []
    for reach, group in by_reach.items():
        group.sort(key=lambda r: (-(r['cells'] or 0), r['hull']))
        hull_rows.append(dict(reach=reach, actual=L.actual(reach),
                              hulls=[dict(hull=g['hull'], cells=g['cells'],
                                          role=g['role'], tag=g['hull'])
                                     for g in group]))

    # --- the four menus
    plates = [r for r in everything if r['type'] == 'Armor' and r['health']]
    shields = [r for r in everything if r['type'] == 'Shield' and r['shield']]
    plants = [r for r in everything if r['type'] == 'PowerPlant' and r['flow']]
    engines = [r for r in everything if r['type'] == 'Engine' and r['thrust']]
    guns = [r for r in everything if r['weapon'] and r['weapon']['dps'] > 0]
    pd = [r for r in guns if 'PD' in (r['weapon']['tags'] or [])]

    def per_cell(k):
        return lambda r: (k(r) / r['cells']) if r['cells'] else 0

    # --- best family per band: the purchase decision, not just the module
    family_rows = []
    for reach in steps:
        live = [r for r in guns if r['reach'] <= reach]
        fams = collections.OrderedDict()
        for r in live:
            fams.setdefault(r['tech'], []).append(r)
        scored = []
        for tech, group in fams.items():
            best = max(group, key=lambda r: r['weapon']['dps'] / r['cells'])
            scored.append(best)
        scored.sort(key=lambda r: -r['weapon']['dps'] / r['cells'])
        family_rows.append(dict(reach=reach,
                                families=[dict(tech=r['tech'], tech_name=r['tech_name'],
                                               uid=r['uid'], cells=r['cells'],
                                               x=r['x'], y=r['y'],
                                               dps=r['weapon']['dps'],
                                               dps_cell=r['weapon']['dps'] / r['cells'],
                                               arc=r['arc'], range=r['weapon']['range'],
                                               tags=r['weapon']['tags'],
                                               free=(r['reach'] == 0))
                                          for r in scored[:a.top]]))

    # --- traps
    traps = []
    free_plate = [r for r in plates if r['reach'] == 0]
    cheap_plate = min(plates, key=lambda r: r['reach']) if plates else None
    if not free_plate:
        traps.append('no free plate: cheapest live armour is %s at reach %.0f, so a '
                     'rung-0 hull is under the yard 75%% floor without a PowerSolar skin'
                     % (cheap_plate['uid'], cheap_plate['reach']) if cheap_plate
                     else 'no live armour at all for this race')
    for uid in ('Kli_PlaSteelArmorSmall', 'NuclearReactorSmall', 'Engine'):
        if uid not in L.module_cost:
            traps.append('fill default %s is DEAD for this race: set `Fill:` in the layout'
                         % uid)
    no_arc = [r['uid'] for r in guns if r['uid'] not in arcs or not arcs[r['uid']]]
    if no_arc:
        traps.append('%d ship guns carry no <FieldOfFire> tag; modelled as 360 like the '
                     'compiler does, but they are only as wide as the game makes them: %s'
                     % (len(no_arc), ', '.join(sorted(no_arc)[:6])))
    free_hull = [r for r in rungs if r['reach'] == 0]
    if not free_hull:
        traps.append('no combat hull at reach 0: the first rung is %.0f'
                     % (rungs[0]['reach'] if rungs else 0))
    if dials['dials'].get('ModHpModifier', 0) < 0:
        traps.append('ModHpModifier %.2f: every module carries that much less hp, so '
                     'plate is worth less than the catalogue says'
                     % dials['dials']['ModHpModifier'])

    free_mods = [r for r in everything if r['reach'] == 0]
    out = dict(race=a.race, ship_type=L.ship_type, dials=dials,
               hulls=hull_rows, families=family_rows,
               free=dict(count=len(free_mods),
                         weapons=[r['uid'] for r in free_mods if r['weapon']]),
               plates=[dict(uid=r['uid'], hp=r['health'], cells=r['cells'],
                            hp_cell=r['health'] / r['cells'], reach=r['reach'],
                            restrictions=r['restrictions'], tech=r['tech'])
                       for r in best_by(plates, per_cell(lambda x: x['health']), 12)],
               shields=[dict(uid=r['uid'], power=r['shield'], cells=r['cells'],
                             power_cell=r['shield'] / r['cells'], reach=r['reach'],
                             restrictions=r['restrictions'], tech=r['tech'])
                        for r in best_by(shields, per_cell(lambda x: x['shield']), 12)],
               plants=[dict(uid=r['uid'], flow=r['flow'], cells=r['cells'],
                            flow_cell=r['flow'] / r['cells'], reach=r['reach'],
                            restrictions=r['restrictions'], tech=r['tech'])
                       for r in best_by(plants, per_cell(lambda x: x['flow']), 8)],
               engines=[dict(uid=r['uid'], thrust=r['thrust'], cells=r['cells'],
                             thrust_cell=r['thrust'] / r['cells'], reach=r['reach'],
                             restrictions=r['restrictions'], tech=r['tech'])
                        for r in best_by(engines, per_cell(lambda x: x['thrust']), 8)],
               pd=[dict(uid=r['uid'], dps=r['weapon']['dps'], range=r['weapon']['range'],
                        cells=r['cells'], reach=r['reach'], arc=r['arc'],
                        restrictions=r['restrictions'], tech=r['tech'])
                   for r in best_by(pd, lambda x: x['weapon']['dps'], 6)],
               traps=traps)
    if a.json:
        with open(a.json, 'w') as fh:
            json.dump(out, fh, indent=1)

    # ---------------------------------------------------------------- print
    top = rungs[-1]['reach'] if rungs else 0
    print('# %s build brief  (ShipType %s)' % (a.race, L.ship_type))
    print('%d combat hulls, top rung %s (%s research points at settings 1)\n'
          % (len(rungs), '{:,.0f}'.format(top), '{:,.0f}'.format(L.actual(top))))

    print('## race dials')
    print('  traits: %s' % (', '.join(dials['traits']) or 'none'))
    print('  %-18s %+.2f' % ('ShipCostMod', dials['dials'].get('ShipCostMod', 0.0)))
    for tag in ('ModHpModifier', 'ProductionPace', 'BaseShipLevel',
                'BonusFighterLevels', 'TargetingModifier'):
        if tag in dials['dials']:
            print('  %-18s %+.2f' % (tag, dials['dials'][tag]))
    print()

    print('## free at rung 0  (%d modules already unlocked)' % out['free']['count'])
    for label, pick in (('weapons', [r for r in everything if r['reach'] == 0 and r['weapon']]),
                        ('plate', [r for r in everything if r['reach'] == 0 and r['type'] == 'Armor']),
                        ('shield', [r for r in everything if r['reach'] == 0 and r['type'] == 'Shield']),
                        ('plant', [r for r in everything if r['reach'] == 0 and r['type'] == 'PowerPlant']),
                        ('engine', [r for r in everything if r['reach'] == 0 and r['type'] == 'Engine'])):
        if not pick:
            print('  %-8s -' % label)
            continue
        shown = ', '.join('%s %dx%d' % (r['uid'], r['x'], r['y']) for r in pick[:6])
        print('  %-8s %s' % (label, shown))
    print()

    print('## hull ladder  (cheapest hull per reach; the big hull first)')
    print('  %-7s %-8s %-26s %5s %-10s' % ('reach', 'real', 'hull', 'cells', 'role'))
    for row in hull_rows:
        first = row['hulls'][0]
        rest = ', '.join('%s (%d)' % (h['tag'].split('/')[-1], h['cells'])
                         for h in row['hulls'][1:3])
        print('  %-7.0f %-8s %-26s %5s %-10s %s'
              % (row['reach'], '{:,.0f}'.format(row['actual']),
                 first['tag'].split('/')[-1], first['cells'], first['role'],
                 ('| ' + rest) if rest else ''))
    print()

    print('## weapon families  (best module per tech, by damage per cell)')
    print('  %-6s %-22s %-28s %5s %7s %7s %5s %7s %s'
          % ('band', 'tech', 'module', 'cells', 'dps', 'dps/cell', 'arc', 'range', 'tags'))
    for row in family_rows:
        for i, f in enumerate(row['families']):
            print('  %-6s %-22s %-28s %5d %7.0f %7.0f %5d %7.0f %s'
                  % ('%.0f' % row['reach'] if i == 0 else '',
                     (f['tech_name'] or f['tech'] or '-')[:22],
                     '%s %dx%d' % (f['uid'], f['x'], f['y']), f['cells'],
                     f['dps'], f['dps_cell'], f['arc'], f['range'],
                     ','.join(f['tags'] or [])))
        print()

    def menu(title, items, value_key, unit):
        print('## %s  (best per cell)' % title)
        print('  %-32s %4s %10s %10s %6s  %s' % ('module', 'cell', unit, unit + '/cell',
                                                 'reach', 'restrictions / tech'))
        for r in items[:a.top]:
            print('  %-32s %4d %10s %10.0f %6.0f  %s'
                  % (r['uid'], r['cells'], '{:,.0f}'.format(r[value_key]),
                     r[value_key] / r['cells'], r['reach'],
                     '%s / %s' % (r['restrictions'], r['tech'])))
        print()

    menu('armour', out['plates'], 'hp', 'hp')
    menu('shields', out['shields'], 'power', 'shield')
    menu('power plants', out['plants'], 'flow', 'flow')
    menu('engines', out['engines'], 'thrust', 'thrust')
    if out['pd']:
        menu('point defence', out['pd'], 'dps', 'dps')

    print('## traps for this race')
    for t in traps:
        print('  - %s' % t)
    if not traps:
        print('  none found')
    return 0


if __name__ == '__main__':
    sys.exit(main())
