#!/usr/bin/env python3
"""Give the pirate races a combat hull: `Corsair/HeavyFrigate` at FrigateConstruction.

Corsairs and Orion Syndicate are both `<ShipType>Corsair</ShipType>` and the only
combat hull entry in the tree names `<ShipType>Corsairs</ShipType>`, which no empire
is. The hull file exists (`Hulls/Corsair/HeavyFrigate.hull`, Role frigate) and is
simply never unlocked, so both races have no reachable chassis at any rung.

This applier is used instead of a unified diff because the mod's technology folder
is `Technology/Ship construction/` - a path with a space in it, which `patch(1)`
splits and cannot find. It is idempotent: run it after any reinstall of the
throwaway installs, and it reports which ones already have the entry.

    python3 specs/mod-patches/0001-corsair-heavyfrigate-hull.py [--install DIR]

Measured effect (`tools/tech-line.py --races`, 2026-12-03), before -> after:

    Corsairs          0 combat hulls   -> frigate 480
    Orion Syndicate   0 combat hulls   -> frigate 480
    Draugar           0 combat hulls   -> unchanged (fighter hulls + a titan only)

480 rather than 380 is the +100 every non-Militaristic race pays to start.

The diff it performs, against `Mods/Star Trek/Technology/Ship construction/FrigateConstruction.xml`:

    @@ -55,6 +55,10 @@
       <HullsUnlocked>
         <UnlockedHull>
    +      <Name>Corsair/HeavyFrigate</Name>
    +      <ShipType>Corsair</ShipType>
    +    </UnlockedHull>
    +    <UnlockedHull>
           <Name>Remnant/AncientFrigate</Name>
           <ShipType>Remnant</ShipType>
         </UnlockedHull>
"""
import argparse
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
REL = os.path.join('Mods', 'Star Trek', 'Technology', 'Ship construction',
                   'FrigateConstruction.xml')
ENTRY = ('    <UnlockedHull>\n'
         '      <Name>Corsair/HeavyFrigate</Name>\n'
         '      <ShipType>Corsair</ShipType>\n'
         '    </UnlockedHull>\n')
MARK = '<Name>Corsair/HeavyFrigate</Name>'


def apply_one(path):
    s = open(path, encoding='utf-8-sig').read()
    if MARK in s:
        return 'have'
    if '  <HullsUnlocked>\n' not in s:
        return 'NO <HullsUnlocked> BLOCK'
    s = s.replace('  <HullsUnlocked>\n', '  <HullsUnlocked>\n' + ENTRY, 1)
    open(path, 'w', encoding='utf-8').write(s)
    return 'patched'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--install', action='append', default=None,
                    help='install game/ dir (default: every stardrives/stardrive*/game)')
    a = ap.parse_args()
    games = a.install or sorted(glob.glob(
        os.path.join(REPO, 'stardrives', 'stardrive*', 'game')))
    paths = [os.path.join(g, REL) for g in games]
    bad = 0
    for p in paths:
        if not os.path.exists(p):
            print('missing  %s' % p)
            bad += 1
            continue
        r = apply_one(p)
        print('%-9s %s' % (r, p))
        bad += r.startswith('NO ')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
