#!/usr/bin/env python3
"""Give a design's unpowered modules a conduit neighbour.

    python3 powerpatch.py in.design out.design "Engine" "FrigateEngine"

`mkdesign.py` routes the network before the last modules land, and a gun or engine
placed at the edge of the grid can end up outside every conduit's reach: the gate
then reports `UnpoweredModules` and that module does nothing. This swaps a
neighbouring 1x1 filler for a `PowerConduit`, which fits any slot letter, and
reports what it changed so the caller can re-gate.
"""
import sys

src, dst = sys.argv[1:3]
TARGET_DEFAULT = ['Engine', 'FrigateEngine', 'MicroTorpedo', 'LRMmk1', 'ArmoredMissile',
                  'Sensor1x2', 'Cockpit', 'Fusion Reactor', 'Shield_10KW']
targets = set(sys.argv[3:]) or set(TARGET_DEFAULT)
FILLERS = {'Ceramic Armor Small', 'Internal Bulkhead', 'Reinforced Bulkhead',
           'OrdnanceLockerSmall', 'OrdnanceLocker', 'PowerConduit'}

head, body, uids = [], [], []
for line in open(src).read().splitlines():
    if line.startswith('ModuleUIDs='):
        uids = line.split('=', 1)[1].split(';')
        head.append(line)
    elif '=' in line or not line.strip() or line.startswith('#'):
        head.append(line)
    else:
        body.append(line)


def parse(line):
    p = line.split(';')
    x, y = map(int, p[0].split(','))
    i = int(p[1])
    w, h = map(int, p[2].split(',')) if len(p) > 2 and p[2] else (1, 1)
    return x, y, i, w, h


def cells_of(x, y, w, h):
    return [(xx, yy) for yy in range(y, y + h) for xx in range(x, x + w)]


parsed = [parse(l) for l in body]
occ = {}
for idx, (x, y, i, w, h) in enumerate(parsed):
    for c in cells_of(x, y, w, h):
        occ[c] = idx

conduits = {c for idx, (x, y, i, w, h) in enumerate(parsed)
            for c in cells_of(x, y, w, h) if uids[i] == 'PowerConduit'}
added = []
for idx, (x, y, i, w, h) in enumerate(parsed):
    uid = uids[i]
    if uid == 'PowerConduit' or uid not in targets:
        continue
    ring = [(xx, yy) for yy in range(y - 1, y + h + 1) for xx in range(x - 1, x + w + 1)]
    if any(c in conduits for c in ring):
        continue
    spot = None
    for c in ring:
        owner = occ.get(c)
        if owner is None or owner == idx:
            continue
        if uids[parsed[owner][2]] in FILLERS:
            spot = (c, owner)
            break
    if spot is None:
        print(f'  ! {uid} at ({x},{y}) has no filler neighbour to convert')
        continue
    (cx, cy), owner = spot
    if 'PowerConduit' not in uids:
        uids.append('PowerConduit')
    parsed[owner] = (cx, cy, uids.index('PowerConduit'), 1, 1)
    body[owner] = f'{cx},{cy};{uids.index("PowerConduit")};1,1'
    conduits.add((cx, cy))
    added.append((uid, (x, y), (cx, cy)))

out = ['ModuleUIDs=' + ';'.join(uids) if l.startswith('ModuleUIDs=') else l for l in head]
open(dst, 'w').write('\n'.join(out + body) + '\n')
print(f'{dst}: {len(added)} conduit(s) added')
for uid, mod, cell in added:
    print(f'  {uid} at {mod} fed from {cell}')
