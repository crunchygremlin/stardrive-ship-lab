#!/usr/bin/env python3
"""Swap a rectangle of cells from one module to another in a .design, keeping the grid.

  python3 rebody.py in.design out.design "ArmoredTurret" "OrdnanceLockerSmall"

The old module's 2x2 blocks are tiled with 1x1 copies of the replacement, so a bulky
turret becomes four lockers in the same footprint: same cells, different mass and depth.
"""
import sys, pathlib

src, dst, old_uid, new_uid = sys.argv[1:5]
text = pathlib.Path(src).read_text().splitlines()
uids, body, head = [], [], []
for line in text:
    if line.startswith('ModuleUIDs='):
        uids = line.split('=', 1)[1].split(';'); head.append(line)
    elif '=' in line or not line.strip() or line.startswith('#'):
        head.append(line)
    else:
        body.append(line)

def parse(line):
    p = line.split(';'); x, y = map(int, p[0].split(',')); i = int(p[1])
    w, h = (map(int, p[2].split(',')) if len(p) > 2 else (1, 1))
    return x, y, i, w, h

if old_uid not in uids: sys.exit(f"{old_uid} not in {src}")
if new_uid not in uids: uids.append(new_uid)
oi, ni = uids.index(old_uid), uids.index(new_uid)
out, swapped, cells = [], 0, 0
for line in body:
    x, y, i, w, h = parse(line)
    if i != oi:
        out.append(line); continue
    swapped += 1
    for yy in range(h):
        for xx in range(w):
            out.append(f"{x+xx},{y+yy};{ni}"); cells += 1

head = [f"ModuleUIDs={';'.join(uids)}" if l.startswith('ModuleUIDs=') else l for l in head]
head = [f"Modules={sum(1 for l in out)}" if l.startswith('Modules=') else l for l in head]
head = [l.replace('Name=' + pathlib.Path(src).stem, 'Name=' + pathlib.Path(dst).stem) if l.startswith('Name=') else l for l in head]
pathlib.Path(dst).write_text('\n'.join(head + out) + '\n')
print(f"{dst}: {swapped} x {old_uid} -> {cells} x {new_uid} cells")
