#!/usr/bin/env python3
"""Fold the orbital research branch into the ship tree.

The station batteries are their own research chain - `orbital_defence` 190,
`orbital_defence_mk2` 290, `orbital_torpedos` 900, `orbital_torpedos_mk1` 1 500,
mk2 2 500, mk3 5 000, plus the beam, cannon, shield and plate nodes - so a
player who has walked the ship tree still has to buy a second branch before a
station can shoot.  That is the double purchase this patch removes: every
module on an orbital node is moved onto the ship weapon / defence tech of the
same tier, and the now-empty orbital node costs 0.

The tiers are matched, not flattened, so the station keeps its teeth and
arrives at roughly the same point on the tree:

    orbital_defence            190  -> beam_wepons             190
    orbital_defence_mk2        290  -> PhotonTorpedo_Mk1       560
    orbital_beam_wepons        350  -> beam_wepons_mk2         400
    orbital_cannons            350  -> Cannons                 150
    orbital_torpedos           900  -> PhotonTorpedo_Mk2     1 060
    orbital_beam_wepons_mk1    900  -> beam_wepons_mk3         850
    orbital_cannons_mk1        900  -> Cannons_mk2           2 060
    orbital_torpedos_mk1     1 500  -> HeavyPhotonTorpedo_Mk1 2 860
    orbital_beam_wepons_mk2  2 500  -> prototype_beams        3 100
    orbital_cannons_mk2      2 000  -> Cannons_mk3           3 860
    orbital_torpedos_mk2     2 500  -> HeavyPhotonTorpedo_Mk2 5 860
    orbital_beam_wepons_mk3  4 000  -> advanced_prototype_beams 6 000
    orbital_cannons_mk3      3 500  -> Auto_Cannon            5 500
    orbital_torpedos_mk3     5 000  -> ConventionalTorpedo     6 200
    orbital_shielding          750  -> Energy_Shielding         350
    space_station_sheailds   1 950  -> Heavy_Shields          1 500
    hevey_orbital_sheailds   1 950  -> Armored_Shield         3 100
    starbase_sheailds        2 350  -> Armored_Shield         3 100
    platform_armour            500  -> Durability               400
    advanced_platform_armour 3 100  -> CompositeArmor         2 600
    prototype_platform_sheaids 3 350 -> Armored_Shield         3 100
    prototype_platform_armour 5 100 -> Crystal_Armor          4 400
    platform_biomechinal_armour 10 570 -> biomechinal_armour 10 570

Station *hulls* are not touched: `SmallStations` and `Battle_Stations` are hull
nodes on the ship-construction branch (`Spaceport -> Shipyards -> SmallStations
-> Battle_Stations`), exactly like a ship hull, and the designs still buy one.

The applier walks the mod's `Technology` tree by UID, moves the
`<UnlockedMod>` entries, zeroes the source `<Cost>`, and reports what it did.
It is idempotent: a second run finds the source empty and the target already
holding the module.  `--dry` prints the plan and writes nothing.

    python3 specs/mod-patches/0002-orbital-tech-inherit.py --dry
    python3 specs/mod-patches/0002-orbital-tech-inherit.py

Measured effect after applying (`tools/tech-line.py --race Klingon --fruit
3600 --role station`): every `*_orbital_*` and `*_station_*` battery loses its
own `orbital_*` tech and prices at the ship tech that now unlocks it; the
`orbital_defence`/`orbital_torpedos` nodes read cost 0 and unlock nothing.
"""
import argparse
import glob
import os
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
REL = os.path.join('Mods', 'Star Trek', 'Technology')

# source UID -> ship tech UID that now carries its modules
FOLD = {
    'orbital_defence':            'beam_wepons',
    'orbital_defence_mk2':        'PhotonTorpedo_Mk1',
    'orbital_beam_wepons':        'beam_wepons_mk2',
    'orbital_beam_wepons_mk1':    'beam_wepons_mk3',
    'orbital_beam_wepons_mk2':    'prototype_beams',
    'orbital_beam_wepons_mk3':    'advanced_prototype_beams',
    'orbital_cannons':            'Cannons',
    'orbital_cannons_mk1':        'Cannons_mk2',
    'orbital_cannons_mk2':        'Cannons_mk3',
    'orbital_cannons_mk3':        'Auto_Cannon',
    'orbital_torpedos':           'PhotonTorpedo_Mk2',
    'orbital_torpedos_mk1':       'HeavyPhotonTorpedo_Mk1',
    'orbital_torpedos_mk2':       'HeavyPhotonTorpedo_Mk2',
    'orbital_torpedos_mk3':       'ConventionalTorpedo',
    'orbital_shielding':          'Energy_Shielding',
    'space_station_sheailds':     'Heavy_Shields',
    'hevey_orbital_sheailds':     'Armored_Shield',
    'starbase_sheailds':          'Armored_Shield',
    'platform_armour':            'Durability',
    'advanced_platform_armour':   'CompositeArmor',
    'prototype_platform_sheaids': 'Armored_Shield',
    'prototype_platform_armour':  'Crystal_Armor',
    'platform_biomechinal_armour': 'biomechinal_armour',
}


def tech_files(root):
    """UID -> path, for every technology file under the mod's Technology tree."""
    out = {}
    for path in glob.glob(os.path.join(root, '**', '*.xml'), recursive=True):
        try:
            r = ET.parse(path).getroot()
        except (ET.ParseError, OSError):
            continue
        uid = (r.findtext('UID') or '').strip()
        if uid:
            out[uid] = path
    return out


def entries(node):
    """(ModuleUID, Type) for every `<UnlockedMod>` under a technology."""
    out = []
    block = node.find('ModulesUnlocked')
    if block is None:
        return out
    for m in block.findall('UnlockedMod'):
        out.append(((m.findtext('ModuleUID') or '').strip(),
                    (m.findtext('Type') or '').strip()))
    return out


def move(source, target, dry=False):
    """Move source's `<UnlockedMod>` entries to target; zero source's cost.

    Returns (status, moved).  The pair is idempotent because the entries leave
    the source on the first run.
    """
    have = entries(source)
    if not have:
        return 'have', 0
    if dry:
        return 'would', len(have)
    tblock = target.find('ModulesUnlocked')
    if tblock is None:
        tblock = ET.SubElement(target, 'ModulesUnlocked')
    seen = set(entries(target))
    moved = 0
    for m in list(source.find('ModulesUnlocked').findall('UnlockedMod')):
        key = ((m.findtext('ModuleUID') or '').strip(),
               (m.findtext('Type') or '').strip())
        if key[0] and key not in seen:
            tblock.append(m)
            seen.add(key)
            moved += 1
        source.find('ModulesUnlocked').remove(m)
    cost = source.find('Cost')
    if cost is None:
        cost = ET.SubElement(source, 'Cost')
    cost.text = '0'
    return 'folded', moved


def apply_install(game, dry=False):
    root = os.path.join(game, REL)
    files = tech_files(root)
    if not files:
        print('missing  %s' % root)
        return 1
    bad = 0
    for src_uid, dst_uid in FOLD.items():
        if src_uid not in files or dst_uid not in files:
            print('%-9s %-28s -> %-26s (tech file missing)'
                  % ('SKIP', src_uid, dst_uid))
            bad += 1
            continue
        src = ET.parse(files[src_uid]).getroot()
        dst_path = files[dst_uid]
        dst = ET.parse(dst_path).getroot()
        status, moved = move(src, dst, dry)
        print('%-9s %-28s -> %-26s %3d modules'
              % (status, src_uid, dst_uid, moved))
        if status == 'folded':
            ET.indent(src, space='  ')
            ET.indent(dst, space='  ')
            ET.ElementTree(src).write(files[src_uid], encoding='utf-8',
                                      xml_declaration=True)
            ET.ElementTree(dst).write(dst_path, encoding='utf-8',
                                      xml_declaration=True)
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--install', action='append', default=None,
                    help='install game/ dir (default: every stardrives/stardrive*/game)')
    ap.add_argument('--dry', action='store_true', help='print the plan, write nothing')
    a = ap.parse_args()
    games = a.install or sorted(glob.glob(
        os.path.join(REPO, 'stardrives', 'stardrive*', 'game')))
    bad = 0
    for g in games:
        print('== %s' % g)
        bad += apply_install(g, a.dry)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
