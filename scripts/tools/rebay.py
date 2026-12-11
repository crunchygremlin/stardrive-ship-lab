#!/usr/bin/env python3
"""Replace a hangar bay with another bay in the same footprint, leftover cells to a filler.

  python3 rebay.py in.design out.design "Raider Bay" "FighterBay" "OrdnanceLockerSmall"

The new bay is placed at the old bay's top-left corner at its own size (from the catalogue);
whatever the old footprint leaves uncovered becomes 1x1 filler, so the cell count is unchanged.
"""
import os, sys, pathlib
CAT = os.environ.get('STARDRIVE_CAT', '/mnt/fire/StarDrive/combat-data/catalog.txt')
src, dst, old_uid, new_uid = sys.argv[1:5]
filler = sys.argv[5] if len(sys.argv) > 5 else None

def size_of(uid):
    for line in open(CAT, errors='replace'):
        p = line.rstrip('\n').split('|')
        if p[0] == 'MODULE' and p[1] == uid:
            w, h = p[4].split(','); return int(w), int(h)
    sys.exit(f'no such module {uid}')

text = pathlib.Path(src).read_text().splitlines()
uids, head, body = [], [], []
for line in text:
    if line.startswith('ModuleUIDs='):
        uids = line.split('=', 1)[1].split(';'); head.append(line)
    elif '=' in line or not line.strip() or line.startswith('#'):
        head.append(line)
    else:
        body.append(line)
if new_uid not in uids: uids.append(new_uid)
if filler and filler not in uids: uids.append(filler)
oi, ni = uids.index(old_uid), uids.index(new_uid)
fi = uids.index(filler) if filler else None
nw, nh = size_of(new_uid)
out, swapped, fills = [], 0, 0
for line in body:
    p = line.split(';'); x, y = map(int, p[0].split(',')); i = int(p[1])
    w, h = (map(int, p[2].split(',')) if len(p) > 2 else (1, 1))
    if i != oi:
        out.append(line); continue
    swapped += 1
    out.append(f"{x},{y};{ni};{nw},{nh}")
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            if xx < x + nw and yy < y + nh: continue
            if fi is None: continue
            out.append(f"{xx},{yy};{fi}"); fills += 1
head = [f"ModuleUIDs={';'.join(uids)}" if l.startswith('ModuleUIDs=') else l for l in head]
head = [f"Modules={len(out)}" if l.startswith('Modules=') else l for l in head]
head = [l.replace(l.split('=', 1)[1], pathlib.Path(dst).stem) if l.startswith('Name=') else l for l in head]
pathlib.Path(dst).write_text('\n'.join(head + out) + '\n')
print(f"{dst}: {swapped} x {old_uid} -> {new_uid} ({nw}x{nh}), {fills} filler cells")
