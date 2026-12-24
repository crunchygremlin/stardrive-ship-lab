#!/usr/bin/env python3
"""Replay the game's power distribution over a .design and list modules that stay dark.

PowerGrid.Recalculate: a PowerPlant lights a 3x3 block; conduits orthogonally touching the
plant (or another powered conduit) light a radius-3 disc. A module is powered if any cell it
covers is lit, or if it draws no power.

    python3 verify.py "AI P1 Anvil"
"""
import os
import re
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
def catalog():
    mods = {}
    for line in open(os.path.join(ROOT, 'combat-data/catalog.txt')):
        if not line.startswith('MODULE|'):
            continue
        p = line.rstrip('\n').split('|')
        sx, sy = p[4].split(',')
        mods[p[1]] = dict(uid=p[1], type=p[2], w=int(sx), h=int(sy),
                          power=float(p[8]), thrust=float(p[9]), flow=float(p[10]),
                          weapon=p[23], powerfire=float(p[27]), radius=1)
    base = os.path.join(ROOT, 'game/Content/ShipModules')
    for dirpath, _, files in os.walk(base):
        for fn in files:
            if fn.endswith('.xml') and fn[:-4] in mods:
                txt = open(os.path.join(dirpath, fn), encoding='utf-8-sig', errors='ignore').read()
                m = re.search(r'<PowerRadius>(\d+)</PowerRadius>', txt)
                if m:
                    mods[fn[:-4]]['radius'] = int(m.group(1))
    return mods


def design_path(name):
    for base, _, files in os.walk(os.path.join(ROOT, 'game/Content/ShipDesigns')):
        if name + '.design' in files:
            return os.path.join(base, name + '.design')
    raise SystemExit(f'design not found: {name}')


def parse(path):
    uids, slots, size = [], [], None
    n = 0
    for raw in open(path, encoding='utf-8-sig'):
        line = raw.rstrip('\n')
        if line.startswith('ModuleUIDs='):
            uids = line.split('=', 1)[1].split(';')
        elif line.startswith('Modules='):
            n = int(line.split('=', 1)[1])
        elif line.startswith('Size='):
            size = tuple(int(v) for v in line.split('=', 1)[1].split(','))
        elif line and line[0].isdigit() and ';' in line and len(slots) < n:
            parts = line.split(';')
            x, y = (int(v) for v in parts[0].split(','))
            uid = uids[int(parts[1])]
            if len(parts) > 2 and parts[2]:
                w, h = (int(v) for v in parts[2].split(','))
            else:
                w = h = 1
            slots.append((x, y, uid, w, h))
    return size, slots


def rect_cells(x, y, w, h):
    return [(yy, xx) for yy in range(y, y + h) for xx in range(x, x + w)]


def disc(x, y, w, h, radius):
    out = set()
    x0, x1, y0, y1 = x, x + w - 1, y, y + h - 1
    for yy in range(y0 - radius, y1 + radius + 1):
        for xx in range(x0 - radius, x1 + radius + 1):
            dx = max(x0 - xx, 0, xx - x1)
            dy = max(y0 - yy, 0, yy - y1)
            if dx * dx + dy * dy <= (radius + 0.25) ** 2:
                out.add((yy, xx))
    return out


def main(name):
    mods = catalog()
    path = design_path(name)
    size, slots = parse(path)
    plants = [(x, y, w, h, mods[u]['radius']) for x, y, u, w, h in slots if mods[u]['type'] == 'PowerPlant']
    conduits = {(y, x) for x, y, u, w, h in slots if mods[u]['type'] == 'PowerConduit'}

    lit = set()
    for x, y, w, h, radius in plants:
        lit |= disc(x, y, w, h, radius)

    # conduit network: only conduits touching a plant rect, then chained orthogonally
    net = set()
    frontier = []
    for x, y, w, h, radius in plants:
        net |= set(rect_cells(x, y, w, h))
    changed = True
    while changed:
        changed = False
        for c in conduits:
            if c in net:
                continue
            yy, xx = c
            if any((yy + dy, xx + dx) in net for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                net.add(c)
                lit |= disc(xx, yy, 1, 1, 3)
                changed = True

    print(f'{os.path.basename(path)}: {len(slots)} modules on {size[0]}x{size[1]}, '
          f'{len(plants)} plants, {len(conduits)} conduits, {len(net & conduits)} connected')
    dark = []
    for x, y, uid, w, h in slots:
        m = mods[uid]
        draws = m['power'] > 0 or m['thrust'] > 0 or (m['weapon'] and m['powerfire'] > 0)
        if draws and not (set(rect_cells(x, y, w, h)) & lit):
            dark.append(f'{uid}@({x},{y})')
    if dark:
        print(f'  DARK ({len(dark)}): ' + ', '.join(dark))
    else:
        print('  all power-drawing modules are lit')
    return 0 if not dark else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
