#!/usr/bin/env python3
"""Unlock STSA dead-end module UIDs that designs reference but no tech unlocks.

0017 has designs (Corsair/Draug/Prototypes/stock) referencing modules whose
UIDs exist as ShipModule files but are never listed in any technology
ModulesUnlocked block, so era-scan marks the design unbuildable. This adds
those UIDs to the *nearest sensible tree tech* (idempotent; never touches
secret techs, never changes cost).

Only modules with ZERO unlocks anywhere are touched. Secret-unlocked modules
(Ancient/Remnant/Crystal/Fighter Shield) are intentionally left alone because
their designs are derelict/reward content gated by secret techs.

    python3 specs/mod-patches/0004-dead-module-unlocks.py
"""
import argparse, glob, os, sys, xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
MOD = os.path.join('Mods', 'Star Trek')

# module UID -> tech UID that should unlock it (tree tech, non-secret)
TARGETS = {
    # Pirate/corsair combat gear: no unlock anywhere; FrigateEngines is the
    # small-combat-engine/bomber tier (already unlocks FrigateEngine+NuclearBombBay2x2).
    'CombatEngine_2x2': 'FigateEngines',
    # Pirate capture gear: BattleRaiders already unlocks Raider_Bay (note underscore) for
    # raiders; the pirate variants are the same gameplay role.
    'PirateAssaultBay': 'BattleRaiders',
    'Pirate Inhibitor': 'BattleRaiders',
    # Raider Bay (space) is used by Prototypes/Remnant Exterminator but never unlocked
    # (BattleRaiders unlocks Raider_Bay underscore variant only). Same raider tech.
    'Raider Bay': 'BattleRaiders',
    # Salvage cargo modules: referenced by Salvage Platform; SalvageShips unlocks SalvageUnit.
    'SalvageCargo1x1': 'SalvageShips',
    'SalvageCargo2x2': 'SalvageShips',
    # MeteorPart: decorative/meteor content, no tree tech makes sense; leave alone.
    # TEST_Module*: test junk, leave alone.
}


def indent_tree(elem, level=0):
    # minimal pretty indent for newly-added elements
    i = "\n" + "  " * level
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = i + "  "
        for e in elem:
            indent_tree(e, level + 1)
        if not e.tail or not e.tail.strip():
            e.tail = i
    if level and (not elem.tail or not elem.tail.strip()):
        elem.tail = i


def apply_install(game):
    mod_dir = os.path.join(game, MOD)
    tech_root = os.path.join(mod_dir, 'Technology')
    if not os.path.isdir(tech_root):
        print(f'missing {tech_root}'); return 1
    # index tech files by UID
    by_uid = {}
    for f in glob.glob(os.path.join(tech_root, '**', '*.xml'), recursive=True):
        try: r = ET.parse(f).getroot()
        except Exception: continue
        uid = (r.findtext('UID') or '').strip()
        if uid: by_uid[uid] = f
    bad = 0
    for mod_uid, tech_uid in TARGETS.items():
        path = by_uid.get(tech_uid)
        if not path:
            print(f'  SKIP {mod_uid} -> {tech_uid} (tech not found)'); bad += 1; continue
        try:
            tree = ET.parse(path); r = tree.getroot()
        except Exception as e:
            print(f'  ERR  {path}: {e}'); bad += 1; continue
        # don't touch secret techs
        secret = (r.findtext('Secret') or '').strip().lower() == 'true'
        if secret:
            print(f'  SKIP {mod_uid} -> {tech_uid} (secret tech)'); bad += 1; continue
        mods_block = r.find('ModulesUnlocked')
        if mods_block is None:
            mods_block = ET.SubElement(r, 'ModulesUnlocked')
        existing = {(m.findtext('ModuleUID') or '').strip() for m in mods_block.findall('UnlockedMod')}
        if mod_uid in existing:
            print(f'  have     {mod_uid} in {tech_uid}')
            continue
        node = ET.SubElement(mods_block, 'UnlockedMod')
        mu = ET.SubElement(node, 'ModuleUID'); mu.text = mod_uid
        ty = ET.SubElement(node, 'Type'); ty.text = mod_uid
        indent_tree(r)
        tree.write(path, encoding='utf-8', xml_declaration=True)
        print(f'  patched  {mod_uid} -> {tech_uid} ({os.path.basename(path)})')
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--install', action='append')
    a = ap.parse_args()
    games = a.install or sorted(glob.glob(os.path.join(REPO, 'stardrives', 'stardrive*', 'game')))
    bad = 0
    for g in games:
        print(f'== {g}')
        bad += apply_install(g)
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main())
