#!/usr/bin/env python3
"""Build a .design from a hull plus a shopping list of modules.

The catalogue (combat-data/catalog.txt, written by the runner's `dump` mode) supplies
each module's footprint, restriction and type; the hull file supplies the grid of cells
and what each cell accepts.

Packing runs in stages, because the order is what makes a ship work:

  1. power plants, placed inside
  2. a conduit network grown from the plants until every cell that can hold a weapon or
     an engine is lit (PowerGrid.Recalculate: a conduit only carries power if it touches
     the plant, or another conduit that does)
  3. engines, then weapons, command and storage
  4. armour into whatever is left, outboard and forward first

    python3 mkdesign.py spec.json
"""
import json
import os
import random
import re
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
CATALOG = os.path.join(ROOT, 'combat-data/catalog.txt')
DESIGN_DIR = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes')


def read_catalog():
    modules = {}
    radii = {}
    base = os.path.join(ROOT, 'game/Content/ShipModules')
    for dirpath, _, files in os.walk(base):
        for fn in files:
            if fn.endswith('.xml'):
                txt = open(os.path.join(dirpath, fn), encoding='utf-8-sig', errors='ignore').read()
                m = re.search(r'<PowerRadius>(\d+)</PowerRadius>', txt)
                if m:
                    radii[fn[:-4]] = int(m.group(1))
    with open(CATALOG) as f:
        for line in f:
            if not line.startswith('MODULE|'):
                continue
            p = line.rstrip('\n').split('|')
            if len(p) < 30:
                continue
            sx, sy = p[4].split(',')
            modules[p[1]] = {
                'uid': p[1], 'type': p[2], 'restrict': p[3],
                'w': int(sx), 'h': int(sy),
                'cost': float(p[5]), 'mass': float(p[6]), 'hp': float(p[7]),
                'power': float(p[8]), 'thrust': float(p[9]),
                'flow': float(p[10]), 'store': float(p[11]),
                'shield': float(p[12]), 'recharge': float(p[13]), 'deflect': float(p[14]),
                'ap': int(p[15]), 'kin': float(p[16]), 'energy': float(p[17]),
                'plasma': float(p[18]), 'beam': float(p[19]), 'explosive': float(p[20]),
                'tech': int(p[21]), 'branch': p[22],
                'weapon': p[23], 'dps': float(p[24]), 'range': float(p[25]),
                'firedelay': float(p[26]), 'powerfire': float(p[27]),
                'ordfire': float(p[28]), 'tags': p[29],
                'radius': radii.get(p[1], 1),
            }
    return modules


def read_hull(hull_name):
    path = os.path.join(ROOT, 'game/Content/Hulls', hull_name + '.hull')
    size = None
    grid = []
    in_slots = False
    with open(path, encoding='utf-8-sig') as f:
        for line in f:
            line = line.rstrip('\n')
            if not in_slots:
                if line.startswith('Size='):
                    w, h = line.split('=')[1].split(',')
                    size = (int(w), int(h))
                elif line.strip() == 'Slots':
                    in_slots = True
                continue
            if not line.strip():
                continue
            grid.append([c.strip() for c in line.split('|')])
    if size is None or not grid:
        raise SystemExit(f'hull {hull_name} has no Size/Slots')
    return size, grid


def flags(cell):
    """The restriction letters a hull cell accepts, and whether it is the grid centre."""
    centre = 'C' in cell
    letters = set(c for c in cell if c in 'IOE')
    return letters, centre


def accepts(cell, need):
    """SlotStruct.CanSlotSupportModule: a slot takes a module whose restrictions share a
    letter with it, and Restrictions.IOE (a conduit) fits anywhere."""
    letters, _ = flags(cell)
    if not letters:
        return False
    if need >= {'I', 'O', 'E'}:
        return True
    return bool(letters & need)


def fits(grid, x, y, w, h, need):
    rows, cols = len(grid), len(grid[0])
    if x + w > cols or y + h > rows:
        return False
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            if not accepts(grid[yy][xx], need):
                return False
    return True


def fits_free(occupied, grid, x, y, w, h, need):
    if not fits(grid, x, y, w, h, need):
        return False
    return all(not occupied[yy][xx] for yy in range(y, y + h) for xx in range(x, x + w))


def rect_cells(x, y, w, h):
    return [(yy, xx) for yy in range(y, y + h) for xx in range(x, x + w)]


def power_disc(x, y, w, h, radius):
    """The cells DistributePowerFrom lights: the module's rect plus a rounded radius about it."""
    cells = set()
    x0, x1, y0, y1 = x, x + w - 1, y, y + h - 1
    for yy in range(y0 - radius, y1 + radius + 1):
        for xx in range(x0 - radius, x1 + radius + 1):
            dx = max(x0 - xx, 0, xx - x1)
            dy = max(y0 - yy, 0, yy - y1)
            if dx * dx + dy * dy <= (radius + 0.25) ** 2:
                cells.add((yy, xx))
    return cells


def placement_cost(mtype, restrict, grid, x, y, w, h):
    rows, cols = len(grid), len(grid[0])
    ynorm = (y + h / 2) / rows
    outer = inner = 0
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            letters, _ = flags(grid[yy][xx])
            if 'O' in letters:
                outer += 1
            if 'I' in letters:
                inner += 1
    area = w * h
    out_frac, in_frac = outer / area, inner / area
    cost = 0.0
    if mtype == 'Armor':
        cost += 1.6 * (1 - out_frac) + 1.2 * ynorm          # forward, outboard
    elif mtype == 'Engine':
        cost += 1.5 * (1 - out_frac) + 1.4 * (1 - ynorm)     # aft
    elif mtype == 'PowerPlant':
        cost += 1.0 * (1 - in_frac)
    elif mtype == 'PowerConduit':
        cost += 1.0 * (1 - in_frac) + 3.0 * out_frac         # keep the plating for guns
    elif mtype in ('Turret', 'Weapon', 'MainGun'):
        cost += 1.2 * (1 - out_frac) + 0.7 * abs(ynorm - 0.38)
    else:
        cost += 0.8 * (1 - in_frac)
    return cost


def add_power_network(slots, occupied, grid, modules, powered):
    """Lay conduits along the shortest free path from the plants to each powered module,
    in the order given, and report any module the hull cannot reach.

    PowerGrid.ConnectPowerConduits only follows conduits that touch the plant or another
    powered conduit, so a routed path is the smallest network that works: the BFS starts
    from every cell already joined to a plant and ends at a cell the module covers.
    """
    conduit = modules.get('PowerConduit')
    if conduit is None or not powered:
        return 0

    lit = set()
    attach = set()
    for x, y, m in slots:
        if m['type'] == 'PowerPlant':
            lit |= power_disc(x, y, m['w'], m['h'], m.get('radius', 1))
            attach |= set(rect_cells(x, y, m['w'], m['h']))

    # conduits laid by an earlier pass are already part of the network: seed the
    # search from every conduit flood-filled from the plants, not just the plants
    existing = {(y, x): (x, y) for x, y, m in slots if m['type'] == 'PowerConduit'}
    connected = set()
    frontier = list(attach)
    while frontier:
        yy, xx = frontier.pop()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            cell = (yy + dy, xx + dx)
            if cell in existing and cell not in connected:
                connected.add(cell)
                cx, cy = existing[cell]
                lit |= power_disc(cx, cy, 1, 1, 3)
                attach.add(cell)
                frontier.append(cell)

    rows, cols = len(grid), len(grid[0])
    placed = 0
    dark = []

    def passable(cell):
        yy, xx = cell
        if not (0 <= yy < rows and 0 <= xx < cols):
            return False
        return not occupied[yy][xx] and accepts(grid[yy][xx], {'I', 'O', 'E'})

    for x, y, m in powered:
        cells = rect_cells(x, y, m['w'], m['h'])
        if set(cells) & lit:
            continue
        zone = power_disc(x, y, m['w'], m['h'], 3)
        prev = {}
        queue = []
        for cell in attach:
            prev[cell] = None
            queue.append(cell)
        found = None
        head = 0
        while head < len(queue) and found is None:
            cell = queue[head]
            head += 1
            yy, xx = cell
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                nxt = (yy + dy, xx + dx)
                if nxt in prev or not passable(nxt):
                    continue
                prev[nxt] = cell
                if nxt in zone:
                    found = nxt
                    break
                queue.append(nxt)
        if found is None:
            dark.append(m['uid'])
            continue
        # walk back to the network, laying a conduit on every new cell
        path = []
        cell = found
        while cell is not None and cell not in attach:
            path.append(cell)
            cell = prev[cell]
        for yy, xx in reversed(path):
            if occupied[yy][xx]:
                continue
            occupied[yy][xx] = True
            slots.append((xx, yy, conduit))
            lit |= power_disc(xx, yy, 1, 1, 3)
            attach.add((yy, xx))
            placed += 1

    if dark:
        print(f"WARN unreachable: {', '.join(dark)}")
    return placed


def pack(spec, modules, grid):
    occupied = [[False] * len(grid[0]) for _ in range(len(grid))]
    slots = []
    strict = spec.get('strict', True)
    unplaced = []
    # A pile determines the parts, not where they sit: the packer picks the cheapest free spot,
    # so one pile is one layout. `seed` makes the choice free among the near-best spots, which
    # turns arrangement into an axis of its own; without it the packer is exactly as before.
    rng = random.Random(spec['seed']) if spec.get('seed') is not None else None
    slack = float(spec.get('slack', 0.6))

    order = []
    for uid, count in spec['modules']:
        if uid not in modules:
            raise SystemExit(f'unknown module {uid!r}')
        if uid == 'PowerConduit':
            continue  # the power network places its own
        for _ in range(int(count)):
            order.append(modules[uid])

    preplace = spec.get('preplace') or []
    for x, y, uid in preplace:
        if uid not in modules:
            raise SystemExit(f'unknown preplace module {uid!r}')
        m = modules[uid]
        need = set(m['restrict']) & set('IOE')
        if not fits_free(occupied, grid, x, y, m['w'], m['h'], need):
            raise SystemExit(f'preplace {uid} at {x},{y} does not fit')
        for k, mm in enumerate(order):
            if mm['uid'] == uid:
                order.pop(k)
                break
        else:
            raise SystemExit(f'preplace {uid} more times than the pile has')
        for yy in range(y, y + m['h']):
            for xx in range(x, x + m['w']):
                occupied[yy][xx] = True
        slots.append((x, y, m))

    def best_pos(m, occ):
        need = set(m['restrict']) & set('IOE')
        spots = []
        best = None
        for y in range(len(grid)):
            for x in range(len(grid[0])):
                if not fits_free(occ, grid, x, y, m['w'], m['h'], need):
                    continue
                c = placement_cost(m['type'], m['restrict'], grid, x, y, m['w'], m['h'])
                spots.append((c, x, y))
                if best is None or c < best:
                    best = c
        if not spots:
            return None
        if rng is None:
            for c, x, y in spots:
                if c == best:
                    return x, y
            return None
        # seeded: any spot within `slack` of the cheapest is a fair placement, so the layout
        # varies with the seed while every part still lands where its type belongs
        near = [(x, y) for c, x, y in spots if c <= best + slack]
        return rng.choice(near)

    def place(m):
        pos = best_pos(m, occupied)
        if pos is None:
            return False
        x, y = pos
        for yy in range(y, y + m['h']):
            for xx in range(x, x + m['w']):
                occupied[yy][xx] = True
        slots.append((x, y, m))
        return True

    def stage(group):
        for m in group:
            if not place(m):
                unplaced.append(m)
                if strict:
                    raise SystemExit(f"no room for {m['uid']} ({m['w']}x{m['h']}, needs {m['restrict']})")

    plants = [m for m in order if m['type'] == 'PowerPlant']
    engines = [m for m in order if m['type'] == 'Engine']
    armour = [m for m in order if m['type'] == 'Armor']
    rest = [m for m in order if m['type'] not in ('PowerPlant', 'Engine', 'Armor')]
    rest.sort(key=lambda m: (-(m['w'] * m['h']), -m['cost']))
    every = plants + engines + rest

    stage(plants)
    stage(engines)

    # engines first: a ship that cannot move is dead whatever its guns say. Then a dry run of
    # the guns, so the network is routed to where they will actually sit.
    powered = [(x, y, m) for x, y, m in slots if m['type'] == 'Engine']
    trial_occ = [row[:] for row in occupied]
    for m in rest:
        pos = best_pos(m, trial_occ)
        if pos is None:
            continue
        x, y = pos
        for yy in range(y, y + m['h']):
            for xx in range(x, x + m['w']):
                trial_occ[yy][xx] = True
        if m['power'] > 0 or (m['weapon'] and m['powerfire'] > 0):
            powered.append((x, y, m))

    conduits = add_power_network(slots, occupied, grid, modules, powered)

    stage(rest)

    # anything the packing shifted off the network gets a second, best-effort pass
    powered = [(x, y, m) for x, y, m in slots
               if m['power'] > 0 or m['thrust'] > 0 or (m['weapon'] and m['powerfire'] > 0)]
    conduits += add_power_network(slots, occupied, grid, modules, powered)

    stage(armour)

    if spec.get('mirror'):
        flipped = mirror_layout(slots, grid)
        if flipped is not None:
            slots = flipped
        else:
            # an asymmetric hull grid cannot take the mirror: say so and keep the layout, because
            # a caller enumerating arrangements wants one valid ship, not an exception
            print(f"MIRROR refused on {spec['hull']}: cells are not symmetric for these modules")

    if unplaced:
        print("SKIPPED (no free cells accepting them): " + ", ".join(m['uid'] for m in unplaced))
    return slots, conduits


def mirror_layout(slots, grid):
    """The same pile, laid out along the other axis of the hull.

    A mirror is an isometry: every part keeps its neighbours, so a layout that packed and powered
    still packs and powers, and the only thing that changes is which way a mount faces - a
    forward gun on a crew deck becomes a forward gun on the other flank. This is the one
    arrangement transform that cannot drop a module, which is exactly what random scatter does
    (Dreadnought 0/24 seeds complete, Battleship 4/24). Returns None if the hull's cells are not
    mirrored the way the module needs (an `O` mount moved onto an `I` cell).
    """
    cols = len(grid[0])
    out = []
    for x, y, m in slots:
        nx = cols - (x + m['w'])
        need = set(m['restrict']) & set('IOE')
        for yy in range(y, y + m['h']):
            for xx in range(nx, nx + m['w']):
                if not accepts(grid[yy][xx], need):
                    return None
        out.append((nx, y, m))
    return out


def write_design(spec, slots, size, grid, conduits):
    (w, h) = size
    centre = None
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if 'C' in cell:
                centre = (x, y)
    if centre is None:
        raise SystemExit('hull has no grid centre (C) marker')

    uids = []
    for _, _, m in slots:
        if m['uid'] not in uids:
            uids.append(m['uid'])

    os.makedirs(DESIGN_DIR, exist_ok=True)
    path = os.path.join(DESIGN_DIR, spec['name'] + '.design')
    lines = [
        'Version=1',
        'Name=' + spec['name'],
        'Hull=' + spec['hull'],
        'Role=' + spec.get('role', 'frigate'),
        'Style=' + spec.get('style', 'Terran'),
        'Size=%d,%d' % (w, h),
        'GridCenter=%d,%d' % centre,
        'DefaultAIState=DoNothing',
        'DefaultCombatState=' + spec.get('combatState', 'ShortRange'),
        'ShipCategory=Unclassified',
        'HangarDesignation=General',
        'IsShipyard=false',
        'IsOrbitalDefense=false',
        'IsCarrierOnly=' + ('true' if spec.get('carrierOnly') else 'false'),
        '# Maps module UIDs to Index, first UID has index 0',
        'ModuleUIDs=' + ';'.join(uids),
        'Modules=%d' % len(slots),
    ]
    for x, y, m in slots:
        line = '%d,%d;%d' % (x, y, uids.index(m['uid']))
        if (m['w'], m['h']) != (1, 1):
            line += ';%d,%d' % (m['w'], m['h'])
        lines.append(line)

    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')

    cost = sum(m['cost'] for _, _, m in slots)
    mass = sum(m['mass'] for _, _, m in slots)
    hp = sum(m['hp'] for _, _, m in slots)
    armour = sum(m['hp'] for _, _, m in slots if m['type'] == 'Armor')
    dps = sum(m['dps'] for _, _, m in slots)
    print(f'{path}\n  {len(slots)} modules ({conduits} conduits), cost {cost:.0f}, mass {mass:.0f}, '
          f'armour hp {armour:.0f}, total hp {hp:.0f}, weapon dps {dps:.0f}')


def main():
    with open(sys.argv[1]) as f:
        spec = json.load(f)
    modules = read_catalog()
    size, grid = read_hull(spec['hull'])
    slots, conduits = pack(spec, modules, grid)
    write_design(spec, slots, size, grid, conduits)


if __name__ == '__main__':
    main()
