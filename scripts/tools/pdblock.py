#!/usr/bin/env python3
"""Turn N square blocks of one module's cells into a 2x2 turret, keeping the grid.

  python3 pdblock.py in.design out.design OrdnanceLockerSmall 2 FlakTurret

A 2x2 turret replaces four 1x1 cells of the source module, so the block is picked from
cells that already form a solid square of that module. Rows are rewritten, never re-flowed:
the chosen cells lose their rows and one sized row is appended for the turret, which is the
same representation mkdesign.py writes for a 2x2 module.
"""
import os
import os, sys
import pathlib

CAT = os.environ.get('STARDRIVE_CAT', '/mnt/fire/StarDrive/combat-data/catalog.txt')
src, dst, old_uid, n_s, new_uid = sys.argv[1:6]
n = int(n_s)


def size_of(uid):
    for line in open(CAT, errors='replace'):
        p = line.rstrip('\n').split('|')
        if p[0] == 'MODULE' and p[1] == uid:
            w, h = p[4].split(',')
            return int(w), int(h)
    sys.exit(f'no such module {uid}')


nw, nh = size_of(new_uid)
if nw != nh:
    sys.exit(f'{new_uid} is {nw}x{nh}; this tool only swaps square blocks')

text = pathlib.Path(src).read_text().splitlines()
uids, head, body = [], [], []
for line in text:
    if line.startswith('ModuleUIDs='):
        uids = line.split('=', 1)[1].split(';')
        head.append(line)
    elif '=' in line or not line.strip() or line.startswith('#'):
        head.append(line)
    else:
        body.append(line)

if old_uid not in uids:
    sys.exit(f'{old_uid} not in {src}')
if new_uid not in uids:
    uids.append(new_uid)
oi, ni = uids.index(old_uid), uids.index(new_uid)

# cells -> row index, so a candidate block is solid only when all four cells share one row
cell_row = {}
for idx, line in enumerate(body):
    p = line.split(';')
    x, y = map(int, p[0].split(','))
    i = int(p[1])
    w, h = (map(int, p[2].split(',')) if len(p) > 2 else (1, 1))
    for yy in range(h):
        for xx in range(w):
            cell_row[(x + xx, y + yy)] = (idx, i)

picks = []
for (x, y), (idx, i) in sorted(cell_row.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    if i != oi:
        continue
    block = [(x + dx, y + dy) for dx in range(nw) for dy in range(nh)]
    if all(cell_row.get(c, (None, None))[1] == oi for c in block):
        if any(abs(px - x) < nw and abs(py - y) < nh for px, py in picks):
            continue
        picks.append((x, y))
    if len(picks) == n:
        break
if len(picks) < n:
    sys.exit(f'{src}: only {len(picks)} solid {nw}x{nh} blocks of {old_uid}')

drop = set()
for x, y in picks:
    for dx in range(nw):
        for dy in range(nh):
            drop.add(cell_row[(x + dx, y + dy)][0])

out = [line for idx, line in enumerate(body) if idx not in drop]
for x, y in picks:
    out.append(f'{x},{y};{ni};{nw},{nh}')

head = [f"ModuleUIDs={';'.join(uids)}" if l.startswith('ModuleUIDs=') else l for l in head]
head = [f'Modules={len(out)}' if l.startswith('Modules=') else l for l in head]
head = [l.replace(l.split('=', 1)[1], pathlib.Path(dst).stem)
        if l.startswith('Name=') else l for l in head]
pathlib.Path(dst).write_text('\n'.join(head + out) + '\n')
print(f'{dst}: {len(picks)} x {old_uid} block -> {new_uid} ({nw}x{nh}) at {picks}')
