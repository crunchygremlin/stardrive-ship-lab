#!/usr/bin/env python3
"""Build a fleet billet .design out of an existing full-coverage prototype.

A .design stores placements, not stats: one line per module, `x,y;uidIndex;sizeX,sizeY`.
So a billet is built the way the design screen builds one - carve the cells a module needs
out of the base, place the module there, and refill what is left. Nothing is hand-placed:
every cell comes from the base file's own occupancy or from the hull's own grid, and the
script prints the occupancy check so a bad fit is visible before the flight.

  python3 build_human_billet.py            # writes both billets, prints their checks
"""
import os
import re
import sys

CONTENT = os.environ.get('STARDRIVE_CONTENT', "/mnt/fire/StarDrive/game/Content")
MODS = os.path.join(CONTENT, "ShipModules")
DESIGNS = os.path.join(CONTENT, "ShipDesigns", "Prototypes")
HULLS = os.path.join(CONTENT, "Hulls")

_size_cache = {}
_cost_cache = {}
_cap_cache = {}
ARMOUR = "Crystal Armor Small"


def module_capacity_of(uid):
    """Ordnance capacity of one module, as `ShipStats` sums it (`OrdinanceCapacity`)."""
    module_uid_index_of(None)
    return _cap_cache.get(uid, 0.0)


def module_cost_of(uid):
    """Production cost of one module, as `ShipDesign_Stats.BaseCost` sums it (`m.Cost`)."""
    module_uid_index_of(None)
    return _cost_cache.get(uid, 0.0)


def module_uid_index_of(path):
    """UID -> (sizeX, sizeY) for every module XML on disk."""
    if _size_cache:
        return _size_cache
    for root, _, files in os.walk(MODS):
        for name in files:
            if not name.endswith(".xml"):
                continue
            stem = name[:-4]
            text = open(os.path.join(root, name), encoding="utf-8-sig").read()
            m = re.search(r"<UID>([^<]+)</UID>", text)
            uid = m.group(1).strip() if m else stem
            xs = re.search(r"<XSize>(\d+)</XSize>", text)
            ys = re.search(r"<YSize>(\d+)</YSize>", text)
            size = (int(xs.group(1)) if xs else 1, int(ys.group(1)) if ys else 1)
            cs = re.search(r"<Cost>([-0-9.]+)</Cost>", text)
            price = float(cs.group(1)) if cs else 0.0
            oc = re.search(r"<OrdinanceCapacity>([-0-9.]+)</OrdinanceCapacity>", text)
            ordnance_cap = float(oc.group(1)) if oc else 0.0
            _cap_cache[uid] = ordnance_cap
            _cap_cache[stem] = ordnance_cap
            _size_cache[uid] = size
            _size_cache.setdefault(stem, size)
            _cost_cache[uid] = _cost_cache.get(stem, price)
            _cost_cache[stem] = price
    return _size_cache


def hull_grid(hull_rel):
    """The hull's own cells: list of rows, each a list of slot chars ('___' -> None)."""
    path = os.path.join(HULLS, hull_rel + ".hull")
    rows, in_slots = [], False
    for line in open(path, encoding="utf-8-sig"):
        line = line.rstrip("\n")
        if line.strip() == "Slots":
            in_slots = True
            continue
        if not in_slots or not line.strip() or "|" not in line:
            continue
        cells = []
        for raw in line.split("|"):
            t = raw.strip()
            cells.append(None if t == "" or t == "___" else t)
        rows.append(cells)
    return rows


class Design:
    def __init__(self, path):
        self.path = path
        lines = open(path, encoding="utf-8-sig").read().split("\n")
        self.head, self.placed, self.uids = [], [], []
        seen_modules = False
        for ln in lines:
            if ln.startswith("ModuleUIDs="):
                self.uids = ln[len("ModuleUIDs="):].split(";")
                self.head.append(None)          # placeholder, rewritten on save
            elif ln.startswith("Modules="):
                self.head.append(None)
                seen_modules = True
            elif seen_modules and ln.strip():
                self.placed.append(ln)
            else:
                self.head.append(ln)

    # -- placements ---------------------------------------------------------
    def rect(self, line):
        a = line.split(";")
        x, y = (int(v) for v in a[0].split(","))
        uid = self.uids[int(a[1])]
        if len(a) > 2 and "," in a[2]:
            w, h = (int(v) for v in a[2].split(","))
        else:
            w, h = module_uid_index_of(None)[uid]
        return uid, x, y, w, h

    def occupancy(self):
        occ = {}
        for line in self.placed:
            uid, x, y, w, h = self.rect(line)
            for cx in range(x, x + w):
                for cy in range(y, y + h):
                    occ[(cx, cy)] = line
        return occ

    def cost(self):
        """Production cost: the sum of the placed modules' `Cost`, exactly as the game prices it.

        `GetCost` is `BaseCost * ProductionPace` and `BaseCost` is a plain sum over the design's
        slots (`ShipDesign_Stats.cs:81-112, 211-224`), so nothing else - cells, hp, mass - enters.
        """
        return sum(module_cost_of(self.rect(line)[0]) for line in self.placed)

    def capacity(self):
        """Ordnance capacity: the sum of the placed modules' `OrdinanceCapacity`."""
        return sum(module_capacity_of(self.rect(line)[0]) for line in self.placed)

    def set(self, key, value):
        """Rewrite a header field - the design's own stance lives here, not in a module."""
        for i, ln in enumerate(self.head):
            if ln and ln.startswith(key + "="):
                self.head[i] = f"{key}={value}"
                return True
        self.head.append(f"{key}={value}")
        return False

    def uid(self, uid):
        if uid not in self.uids:
            self.uids.append(uid)
        return self.uids.index(uid)

    def carve(self, x, y, w, h):
        """Drop every placement that touches the rectangle, and report what went."""
        gone = set()
        kept = []
        for line in self.placed:
            _, lx, ly, lw, lh = self.rect(line)
            if lx < x + w and x < lx + lw and ly < y + h and y < ly + lh:
                gone.add(self.rect(line)[0])
            else:
                kept.append(line)
        self.placed = kept
        return sorted(gone)

    def place(self, uid, x, y):
        w, h = module_uid_index_of(None)[uid]
        self.placed.append(f"{x},{y};{self.uid(uid)};{w},{h}")
        return w, h

    def free_rect(self, grid, w, h, allowed=("O", "IO")):
        occ = self.occupancy()
        rows, cols = len(grid), len(grid[0])
        for y in range(rows - h + 1):
            for x in range(cols - w + 1):
                if any((cx, cy) in occ for cx in range(x, x + w) for cy in range(y, y + h)):
                    continue
                if all(grid[cy][cx] in allowed for cx in range(x, x + w) for cy in range(y, y + h)):
                    return x, y
        return None

    def room_for(self, grid, w, h, near):
        """A w x h rectangle of outer hull cells somewhere else on the ship.

        The base is fully armoured, so a weapon of any size has to take its cells from
        armour rather than from empty space: pick the spot, carve it, place the module.
        """
        rows, cols = len(grid), len(grid[0])
        occ_map = {}
        for line in self.placed:
            uid, px, py, pw, ph = self.rect(line)
            for cx in range(px, px + pw):
                for cy in range(py, py + ph):
                    occ_map[(cx, cy)] = uid
        best = None
        for y in range(rows - h + 1):
            for x in range(cols - w + 1):
                cells = [grid[cy][cx] for cx in range(x, x + w) for cy in range(y, y + h)]
                if not all(c in ("O", "IO") for c in cells):
                    continue
                # armour is what a weapon takes its cells from; never take another module's
                if any(occ.get((cx, cy)) not in (None, ARMOUR)
                       for cx in range(x, x + w) for cy in range(y, y + h) for occ in [occ_map]):
                    continue
                d = abs(x - near[0]) + abs(y - near[1])
                if best is None or d < best[0]:
                    best = (d, x, y)
        return None if best is None else (best[1], best[2])

    def strip_armour(self, grid, budget, uid=ARMOUR):
        """Keep `budget` armour cells and drop the rest.

        The screen test counts every armour cell on the hull (`ArmorMax + ShieldMax >= mean`),
        so armour is a *budget*, not a coating: a hull carrying more armour cells than the fleet
        mean is the screen whatever the designer meant. Cells on the hull's outer rim are kept
        first, because that is where armour is hit.
        """
        cells = [line for line in self.placed if self.rect(line)[0] == uid]
        if budget is None or len(cells) <= budget:
            return len(cells), 0

        def exposure(line):
            _, x, y, w, h = self.rect(line)
            score = 0
            for cx in range(x, x + w):
                for cy in range(y, y + h):
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if ny < 0 or ny >= len(grid) or nx < 0 or nx >= len(grid[0]) or grid[ny][nx] is None:
                            score += 1
            return score

        ranked = sorted(cells, key=lambda line: (-exposure(line), self.rect(line)[2], self.rect(line)[1]))
        keep = set(ranked[:budget])
        self.placed = [line for line in self.placed if self.rect(line)[0] != uid or line in keep]
        return budget, len(cells) - budget

    def fill(self, grid, uid, cell_types):
        """Put a 1x1 module on every free cell of the named slot types."""
        occ = self.occupancy()
        n = 0
        for y, row in enumerate(grid):
            for x, c in enumerate(row):
                if c is None or c not in cell_types or (x, y) in occ:
                    continue
                self.place(uid, x, y)
                occ[(x, y)] = 1
                n += 1
        return n

    # -- checks / output ----------------------------------------------------
    def invalid(self, grid):
        occ, bad = {}, []
        for line in self.placed:
            uid, x, y, w, h = self.rect(line)
            for cx in range(x, x + w):
                for cy in range(y, y + h):
                    if cy >= len(grid) or cx >= len(grid[0]) or grid[cy][cx] is None:
                        bad.append(("off-hull", uid, cx, cy))
                    elif (cx, cy) in occ:
                        bad.append(("overlap", uid, cx, cy))
                    else:
                        occ[(cx, cy)] = uid
        return bad, occ

    def save(self, path, name):
        out = []
        for ln in self.head:
            if ln is None:
                continue
            if ln.startswith("Name="):
                ln = "Name=" + name
            out.append(ln)
        while out and not out[-1].strip():
            out.pop()
        out.append("ModuleUIDs=" + ";".join(self.uids))
        out.append("Modules=" + str(len(self.placed)))
        out.extend(self.placed)
        open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")


def load(name):
    return Design(os.path.join(DESIGNS, name + ".design"))


def report(d, grid, label):
    bad, occ = d.invalid(grid)
    used = sorted({c for c in occ})
    print(f"{label}: {d.path.split('/')[-1]}")
    print(f"  modules {len(d.placed)}, occupied cells {len(occ)} of "
          f"{sum(1 for r in grid for c in r if c)} fillable, cells {len(used)} distinct")
    print(f"  overlaps/off-hull: {len(bad)}")
    for b in bad[:6]:
        print("   ", b)


# Armour budgets, in armour cells (each `Crystal Armor Small` is 7,600 hp, and the screen
# test is `ArmorMax + ShieldMax >= fleet mean`).  The screen is the only hull allowed above
# the mean, so every other billet carries a budget small enough that the mean stays above it:
# with 3 screens at the hull's full 37 cells and these budgets the mean lands near 130,000
# against the screen's 287,000 and the centre's ~96,000.
BUDGET = {"B1": 40, "B2": 45, "B3": None, "B4": 30}
# The flank stance is a design field because `Fleet.SetAIDefaultTactics` stamps only the screen and
# the centre (`Fleet.cs:591-613`). `GuardMode` was the measured flank win (F17), but it is also why
# the flanks were seen flying to a point and stopping: a GuardMode hull does not enter combat until a
# hostile is inside `Ship.GuardModeRange` = 5,000 m (`Ship.cs:1030`, `ShipAI.Combat.cs:869`), so it
# waits in its slot while the fight happens around it. `Artillery` is the same `max range x 0.9`
# standoff with combat entry at sensor range (`ShipAI.Combat.cs:871-876`), so the hull joins the fight
# and moves to hold its range (2026-12-05).
FLANK_STANCE = "Artillery"

# B4p's gun, chosen by arithmetic rather than feel: the fleet's range mean with the plasma screen
# aboard is 7,350 m (12,500 + 30,000 + 3 x 1,000 + 4 x 7,000)/10, and the centre test is range
# `>=` mean - so a flanker must be under it to stay on Left/Right, and above the screen's 1,000 m to
# stand behind it. A 7,000 m `PhotonTurret3x3` (1,200 damage / 3 s = 400 dps) fits the old 3x3
# recess exactly, leaving the hull, armour and PD untouched.
B4_GUN = "PhotonTurret3x3"
B3_PD = 0          # kinetic turrets traded for a 2x2 flak mount, because the anvil is the one
                   # hull the enemy's 12 guided-missile frigates reach

# The screen's gun, and the reason it is not the 8,000 m HVTurret (2026-12-05).
#
# The stance was never the problem: `Artillery` is what a screen is stamped with, and the flights
# read `combat=Artillery` on every B3 sample. The standoff is. `Artillery` holds at
# `WeaponsMaxRange * 0.9` (`Ship.cs:1166`), so an 8,000 m turret stands the screen at 7,200 m and
# it backs out of the kill zone the enemy walks into - the flight sat at ~9.7 km from the planet
# for 900 s while the fleet fought ship to ship around it. A screen only screens when its own
# longest gun is short: `PlasmaThrower` is 1,000 m at 1,320 dps (66 x 2 every 0.05 s), three times
# the HVTurret's 443 dps in an eighth of the reach, so the same `Artillery` stance now holds it at
# 900 m, in front of the centre's 13,500 m line instead of behind it.
B3_GUN = "PlasmaThrower"   # six of them, one per old BigCannon recess, on `FB B3p Plasma Screen`


FRONT_DEPTH = 7     # cells of armour behind the bow, the screen's frontal plate
# Every gun the billets mount has to be here, or `plate_front` carves it and plates over it: the
# screen's plasma battery sits in the bow band and lost 4 of 6 modules to the plate on the first run
# (2026-12-05).
FRONT_KEEP = ("HVTurret", "PlasmaThrower", "MassDriver", "Cockpit", "WarpEngine", "AntiMatter", "Main Engineering")


PLANT = ("Reactor", "Engineering")          # PowerPlant modules; `Main Engineering` feeds B4
CONDUIT_RADIUS = 3                         # PowerConduit.xml
PLANT_RADIUS = 1                           # AntiMatterReactor.xml: one cell, one module footprint


def power_map(d, grid):
    """Which hull cells the plant network lights, and whether the command module is one of them.

    A copy of `Ship_PowerCalc.Recalculate`: each active plant lights its own footprint plus
    `PowerRadius` cells around it, only a plant seeds a conduit, a lit conduit lights
    `PowerRadius` cells and chains to its orthogonal neighbours, and every other module is
    `Powered` only if its top-left cell is lit. Power is reachability, not a budget - the flow
    numbers in a flight log say nothing about whether a given module is dark.
    """
    cells = {}
    for ln in d.placed:
        uid, x, y, w, h = d.rect(ln)
        for cx in range(x, x + w):
            for cy in range(y, y + h):
                cells[(cx, cy)] = uid
    rows, cols = len(grid), len(grid[0])

    def light(lit, x, y, w, h, radius):
        for cx in range(x, x + w):
            for cy in range(y, y + h):
                lit.add((cx, cy))
        for cy in range(y - radius, y + h + radius):
            for cx in range(x - radius, x + w + radius):
                if 0 <= cy < rows and 0 <= cx < cols and grid[cy][cx] is not None:
                    lit.add((cx, cy))

    lit, seeds = set(), []
    for ln in d.placed:
        uid, x, y, w, h = d.rect(ln)
        if any(k in uid for k in PLANT):
            light(lit, x, y, w, h, PLANT_RADIUS)
            for cx in range(x - 1, x + w + 1):
                for cy in range(y - 1, y + h + 1):
                    if cells.get((cx, cy)) == "PowerConduit":
                        seeds.append((cx, cy))

    # flood the conduit network from the planted conduits, orthogonal only
    open_ = list(dict.fromkeys(seeds))
    seen = set(open_)
    while open_:
        cx, cy = open_.pop()
        light(lit, cx, cy, 1, 1, CONDUIT_RADIUS)
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if (nx, ny) not in seen and cells.get((nx, ny)) == "PowerConduit":
                seen.add((nx, ny))
                open_.append((nx, ny))
    return lit, cells, seen


def move_command_to_plant(d, grid):
    """Put the cockpit on a cell the plant network lights for certain.

    A plant lights its own footprint plus `PowerRadius` cells around it (`AntiMatterReactor` is
    radius 1), so a command module orthogonally next to a plant is powered by construction -
    no conduit run and no network model needed. It is the cheapest fix for a dark bridge: one
    1x1 module moves, nothing else on the hull is touched.
    """
    cells = {}
    for ln in d.placed:
        uid, x, y, w, h = d.rect(ln)
        for cx in range(x, x + w):
            for cy in range(y, y + h):
                cells[(cx, cy)] = uid

    plants = []
    for ln in d.placed:
        uid, x, y, w, h = d.rect(ln)
        if any(k in uid for k in PLANT):
            plants.append((x, y, w, h))
    if not plants:
        return None, None

    ck = next(((x, y) for ln in d.placed for uid, x, y, w, h in [d.rect(ln)] if uid == "Cockpit"), None)
    if ck is None:
        return None, None

    spots = []
    for (px, py, pw, ph) in plants:
        for cx in range(px - 1, px + pw + 1):
            for cy in range(py - 1, py + ph + 1):
                if px <= cx < px + pw and py <= cy < py + ph:
                    continue
                if not (0 <= cy < len(grid) and 0 <= cx < len(grid[0])) or grid[cy][cx] is None:
                    continue
                spots.append((abs(cx - ck[0]) + abs(cy - ck[1]), cx, cy))
    if not spots:
        return None, None

    # the nearest spot that is empty; if every spot is taken, the nearest one holding something
    # that is not a plant is carved - a bridge has to be somewhere
    empty = [s for s in sorted(spots) if (s[1], s[2]) not in cells]
    if empty:
        _, nx, ny = empty[0]
        cost = {}
    else:
        _, nx, ny = sorted(spots, key=lambda s: s[1] if cells.get((s[1], s[2])) == ARMOUR else 10**6 + s[0])[0]
        line = d.occupancy().get((nx, ny))
        uid, mx, my, mw, mh = d.rect(line)
        if any(k in uid for k in PLANT) or uid == "Cockpit":
            return None, None
        d.carve(mx, my, mw, mh)
        cost = {uid: 1}

    d.carve(ck[0], ck[1], 1, 1)
    d.place("Cockpit", nx, ny)
    return (nx, ny), cost


def command_power(d, grid):
    """Report the dark modules, and route a conduit to the cockpit if it is one of them."""
    lit, cells, conduit_lit = power_map(d, grid)
    ck = next(((x, y) for ln in d.placed for uid, x, y, w, h in [d.rect(ln)] if uid == "Cockpit"), None)
    if ck is None:
        return None, [], 0, {}
    if ck in lit:
        return True, [], 0, {}
    # the nearest lit conduit is a target already on the network; a plant cell would be too,
    # but every path there crosses the reactor block
    targets = sorted(conduit_lit, key=lambda c: abs(c[0] - ck[0]) + abs(c[1] - ck[1]))
    if not targets:
        return False, [], 0, {}
    tx, ty = targets[0]

    def free(p):
        uid = cells.get(p)
        return uid is None or (uid == "PowerConduit") or not any(k in uid for k in PLANT) and uid != "Cockpit"

    # BFS over hull cells that are free or carvable, so the run does not have to be a straight line
    src, dst, prev, queue = ck, (tx, ty), {ck: None}, [ck]
    while queue:
        cur = queue.pop(0)
        if cur == dst:
            break
        for nxt in ((cur[0] + 1, cur[1]), (cur[0] - 1, cur[1]), (cur[0], cur[1] + 1), (cur[0], cur[1] - 1)):
            if nxt in prev or not (0 <= nxt[1] < len(grid) and 0 <= nxt[0] < len(grid[0])):
                continue
            if grid[nxt[1]][nxt[0]] is None:
                continue
            if nxt != dst and not free(nxt):
                continue
            prev[nxt] = cur
            queue.append(nxt)
    if dst not in prev:
        return False, [], 0, {}

    path, cur = [], dst
    while cur != src:
        path.append(cur)
        cur = prev[cur]
    placed, cost = 0, {}
    for px, py in path:
        line = d.occupancy().get((px, py))
        if line is not None:
            uid, mx, my, mw, mh = d.rect(line)
            if uid == "PowerConduit":
                continue
            d.carve(mx, my, mw, mh)
            cost[uid] = cost.get(uid, 0) + 1
        d.place("PowerConduit", px, py)
        placed += 1
    lit2, _, _ = power_map(d, grid)
    return ck in lit2, path, placed, cost


def add_plant(d, grid):
    """One more `AntiMatterReactor` in the free internal cells, to lift the power flow.

    A jump's length is `PowerDuration(Warp) * MaxFTLSpeed` and the duration is
    `store / (draw - flow)`, so on a hull whose draw is a few hundred over its flow the jump
    budget is a couple of seconds. One more reactor (1,450 flow) turns the division negative,
    which `PowerDuration` reports as `float.MaxValue` - the jump is then limited by the gate,
    not the budget.
    """
    occ = d.occupancy()
    for want in ("I", "IO"):
        for y in range(len(grid) - 2):
            for x in range(len(grid[0]) - 2):
                block = [(cx, cy) for cx in range(x, x + 3) for cy in range(y, y + 3)]
                if any(p in occ or grid[p[1]][p[0]] != want for p in block):
                    continue
                d.place("AntiMatterReactor", x, y)
                return (x, y), {}
    # no free 3x3: take the cells from whatever is cheapest to lose - armour first, then a
    # single kind of filler (a 2x2 Fighter Shield is one module for four cells) - but never
    # from a plant, the bridge or the conduit network
    best = None
    for y in range(len(grid) - 2):
        for x in range(len(grid[0]) - 2):
            block = [(cx, cy) for cx in range(x, x + 3) for cy in range(y, y + 3)]
            if any(grid[p[1]][p[0]] is None for p in block):
                continue
            lines = {occ.get(p) for p in block}
            if None in lines:
                continue
            uids = {d.rect(ln)[0] for ln in lines}
            if any(any(k in u for k in PLANT) or u in ("Cockpit", "PowerConduit") for u in uids):
                continue
            rank = (0 if uids == {ARMOUR} else 1, len(lines))
            if best is None or rank < best[0]:
                best = (rank, x, y, lines, uids)
    if best is None:
        return None, {}
    _, x, y, lines, uids = best
    for ln in lines:
        _, mx, my, mw, mh = d.rect(ln)
        d.carve(mx, my, mw, mh)
    d.place("AntiMatterReactor", x, y)
    return (x, y), {uid: 1 for uid in uids}


def conduit_to_command(d, grid, protected=("Cockpit", "AntiMatterReactor", "PowerConduit", "Main Engineering")):
    """Run a conduit from the plant network to the command module.

    Power is reachability, not a budget (`Ship_PowerCalc.Recalculate`): a plant lights its own
    radius, only a plant seeds a conduit, and a module whose cell is not lit is unpowered - so a
    cockpit four cells off the nearest conduit is dark. `HasCommand` is set from `Active` *and*
    `Powered` command modules only (`ShipStats.cs:87`) and a hull without one has engines
    `Disabled` (`ShipEngines.cs:65`), which means no warp at all.

    The `FULL` prototypes carry exactly that fault: `FB B1 Flagship` and `FB B3 Screen` read
    `cmd=False engines=Disabled` in every flight, on the prototype as shipped (2026-12-05).
    Walk a straight conduit to the cockpit; anything in the way except another command module,
    plant or conduit is carved and reported, because that is its cost.
    """
    ck = next(((x, y) for ln in d.placed for uid, x, y, w, h in [d.rect(ln)] if uid == "Cockpit"), None)
    conduits = [(x, y) for ln in d.placed for uid, x, y, w, h in [d.rect(ln)] if uid == "PowerConduit"]
    if ck is None or not conduits:
        return 0, {}
    cx, cy = ck
    tx, ty = min(conduits, key=lambda c: abs(c[0] - cx) + abs(c[1] - cy))
    path, x, y = [], cx, cy
    while x != tx:
        x += 1 if tx > x else -1
        path.append((x, y))
    while y != ty:
        y += 1 if ty > y else -1
        path.append((x, y))

    placed, cost = 0, {}
    for px, py in path:
        if (px, py) == (tx, ty):
            break
        line = d.occupancy().get((px, py))
        if line is not None:
            uid, mx, my, mw, mh = d.rect(line)
            if uid in protected:
                continue
            d.carve(mx, my, mw, mh)
            cost[uid] = cost.get(uid, 0) + 1
        d.place("PowerConduit", px, py)
        placed += 1
    return placed, cost


def warp_fit(d, grid):
    """Give a hull a warp drive whose one-jump budget clears the fleet gate's 10 km.

    The gate is `powerDuration(Warp) * MaxFTLSpeed >= 10_000` (`ShipEngines.cs:83`,
    `ShipStats.IsWarpRangeGood`), and `FTL = warpThrust / mass` (`ShipStats.cs:248`). The stock
    prototypes carry one 1x1 warp engine, 56,000 warp thrust, which at 7,400 t is 1,500 m/s: a
    9 km jump even with six seconds of power. A 2x2 warp engine is 468,000 warp thrust on a free
    2x2 of E cells; where the hull has no free block, 1x1s go on single E cells.
    """
    occ = d.occupancy()
    free = [(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c == "E" and (x, y) not in occ]
    fs = set(free)
    blocks = [(x, y) for (x, y) in free
              if all((x + dx, y + dy) in fs for dx in (0, 1) for dy in (0, 1))]
    if blocks:
        x, y = blocks[0]
        d.place("WarpEngine_2x2", x, y)
        return "WarpEngine_2x2", 1
    n = 0
    for (x, y) in free[:3]:
        d.place("WarpEngine_1x1", x, y)
        n += 1
    return "WarpEngine_1x1", n


WARP_MODULES = (("WarpEngine_4x4", 3_170_000, 4),   # Titanic: 4x4, 130 draw
                ("WarpEngine_3x3", 1_370_000, 3),   # Capital: 3x3, 75 draw
                ("WarpEngine_2x2",   468_000, 2),   # Medium: 2x2, 35 draw
                ("WarpEngine_1x1",    56_000, 1))   # Small: 1x1, 10 draw
WARP_THRUST = {uid: thrust for uid, thrust, _ in WARP_MODULES}

# warp thrust a hull needs for a live `MaxFTLSpeed` of 10,000 in-system, i.e. the fleet gate:
# 10,000 x mass / 35 / 0.5 (`ShipStats.cs:245-250`, `Ship_Movement.cs:108-130`).
PACE_NEED_B1 = 9_600_000   # 14,850 t Dreadnought, measured from fb_pacecheck
PACE_NEED_B2 = 3_500_000   # 5,960 t Battleship
PACE_NEED_B3 = 10_600_000  # 18,450 t plated Dreadnought


def warp_pace_fit(d, grid, need):
    """Warp thrust enough for the hull to be counted in its fleet's own pace.

    `CanTakeFleetMoveOrders` (`Ship.cs:306-312`) tests the **live** `MaxFTLSpeed`, and that is
    `WarpThrust / mass * 35 * P.FTLModifier` (`ShipStats.cs:245-250`, `Ship_Movement.cs:108-130`).
    In a system `P.FTLModifier` is 0.5, so a 7,400 t Dreadnought needs ~4.2M warp thrust to read
    10,000 m/s, and the stock 1x1's 56,000 leaves it at 1,500 - under the gate, therefore outside
    `UpdateSpeedLimit`'s FTL cap, therefore left behind by the 18,627 m/s LightCruisers.
    """
    have = sum(WARP_THRUST.get(d.rect(l)[0], 0) for l in d.placed if d.rect(l)[0] in WARP_THRUST)
    placed = {}
    for uid, thrust, size in WARP_MODULES:
        while have < need:
            occ = d.occupancy()
            spot = None
            for y in range(len(grid) - size + 1):
                for x in range(len(grid[0]) - size + 1):
                    # the E cells are the engine block: a slot holding a plain `Engine` is fair game
                    # (the warp engine carves it), but a slot already holding a module - including a
                    # warp engine placed a moment ago - is not, or every placement lands on the same
                    # block and the report counts thrust the hull does not carry
                    if not all(grid[y + dy][x + dx] == "E"
                               for dx in range(size) for dy in range(size)):
                        continue
                    if all((x + dx, y + dy) not in occ
                           or d.rect(occ[(x + dx, y + dy)])[0] == "Engine"
                           for dx in range(size) for dy in range(size)):
                        spot = (x, y)
                        break
                if spot:
                    break
            if spot is None:
                break
            x, y = spot
            d.carve(x, y, size, size)
            d.place(uid, x, y)
            have += thrust
            placed[uid] = placed.get(uid, 0) + 1
    return placed, have


def warp_upgrade(d, grid, uid="WarpEngine_2x2"):
    """Swap the stock 1x1 warp for a 2x2, so the hull's jump reaches the well edge at all.

    A jump's length is `PowerDuration(Warp) * MaxFTLSpeed` and FTL is `WarpThrust / mass`
    (`ShipStats.cs:248`); a jump aimed at the planet is clipped where it crosses the hostile
    well (`Ship_Warp.cs:112-122`), so the well edge - the staging ring - is where a group warp
    can end. The stock 1x1 is 56,000 warp thrust: on a 7,400 t screen the step ends ~8 km out,
    and the screens stop at 52 km while the 468,000-thrust LightCruisers are clipped at 11 km.
    The 2x2 is 8.4x the thrust for the same 35 power draw, so the screen's step clears the well
    and the whole body lands together. It takes its four E cells from the engine block's own
    `Engine` modules, which costs a little sublight thrust and nothing else.
    """
    occ = d.occupancy()
    old = [(d.rect(l)[1], d.rect(l)[2]) for l in d.placed if d.rect(l)[0] == "WarpEngine_1x1"]
    near = old[0] if old else (len(grid[0]) // 2, len(grid) // 2)
    best = None
    for y in range(len(grid) - 1):
        for x in range(len(grid[0]) - 1):
            if not all(grid[cy][cx] == "E" for cx in (x, x + 1) for cy in (y, y + 1)):
                continue
            dist = abs(x - near[0]) + abs(y - near[1])
            if best is None or dist < best[0]:
                best = (dist, x, y)
    if best is None:
        return ", warp 2x2: NO E BLOCK"
    _, x, y = best
    gone = d.carve(x, y, 2, 2)
    d.place(uid, x, y)
    return f", warp 2x2 at {x},{y} (carved {','.join(gone)}) at {near} 1x1"


def plate_front(d, grid, depth=FRONT_DEPTH, armour=ARMOUR):
    """Plate the bow `depth` cells deep, behind the hull's own outline.

    The bow is the topmost hull cell of each column (the Battleship is laid out with the prow at
    y=0 and the engine block at the stern). Every cell in that band takes a plate, except the
    things the hull needs to work - turrets, cockpit, warp engine, reactors - and existing plates.
    What the band replaces is the interior filler the stock prototype carried (lockers, conduits,
    shields), which is what a shot used to meet after the one surface plate was blown off.

    `Crystal Armor Small` is `Restrictions=O`, so the IO and I cells in the band are beyond what the
    design screen would offer; the game loads them (the LLM pool's `KIN R6 Dual` does the same) and
    the flight samples show the plates in `armor` (ArmorMax + ShieldMax).
    """
    bow = {}
    for x in range(len(grid[0])):
        ys = [y for y in range(len(grid)) if grid[y][x] is not None]
        if ys:
            bow[x] = min(ys)

    placed, gone = 0, {}
    for x, y0 in bow.items():
        for y in range(y0, min(y0 + depth, len(grid))):
            if grid[y][x] is None:
                continue
            occ = d.occupancy()
            line = occ.get((x, y))
            uid, mx, my, mw, mh = d.rect(line) if line else (None, x, y, 1, 1)
            if uid == armour:
                placed += 1
                continue
            if uid and any(k in uid for k in FRONT_KEEP):
                continue
            if uid:
                # the whole footprint goes, and every cell of it takes a plate: a 2x2 locker
                # carved for one cell left three holes through the band (2026-12-05)
                d.carve(mx, my, mw, mh)
                gone[uid] = gone.get(uid, 0) + 1
                for cx in range(mx, mx + mw):
                    for cy in range(my, my + mh):
                        if 0 <= cy < len(grid) and 0 <= cx < len(grid[0]) and grid[cy][cx] is not None:
                            d.place(armour, cx, cy)
                            placed += 1
            else:
                d.place(armour, x, y)
                placed += 1
    return placed, gone


def strip_ordnance_lockers(d, uids=("OrdnanceLocker", "OrdnanceLockerSmall", "LargeOrdStorage")):
    """Drop every magazine module, keeping the launchers' own capacity.

    A `B2q`'s 6,948 rounds are mostly prototype lockers. The resupply rule does not care how
    many rounds a hull *has*, it cares whether `OrdAddedPerSecond` can refill it inside
    `OrdnanceProductionThresholdCombat` = 75 s (`ShipResupply.cs:239-256`), so a 6,948-round
    magazine can never satisfy the test and the hull always breaks off at 10 %.
    """
    n = 0
    for line in list(d.placed):
        uid = d.rect(line)[0]
        if uid not in uids:
            continue
        _, x, y, w, h = d.rect(line)
        d.carve(x, y, w, h)
        n += 1
    return n


def add_fabricators(d, grid, n, uid="LargeFabricator"):
    """Put `n` 4x4 ordnance factories on free internal cells.

    `LargeFabricator` is 8 ordnance/s, 250 capacity, 4x4, `Restrictions=I` (`LargeFabricator.xml`),
    and `Ship.OrdAddedPerSecond` is the sum of the module's `OrdnanceAddedPerSecond`
    (`ShipStats.cs:93`), added to the hull every update (`Ship.cs:1437`). With A/s of production a
    hull passes `InsufficientOrdnanceProduction` while `(OrdnanceMax - cur) / A <= 75`, i.e. while
    `OrdnanceMax <= 75 * A` - three of them (24/s) support a 1,800-round magazine, so the battery
    stops leaving the line and fires what it manufactures.
    """
    occ = d.occupancy()
    placed = 0
    for _ in range(n):
        spot = None
        for y in range(len(grid) - 3):
            for x in range(len(grid[0]) - 3):
                block = [(cx, cy) for cx in range(x, x + 4) for cy in range(y, y + 4)]
                if all(p not in occ and grid[p[1]][p[0]] in ("I", "IO") for p in block):
                    spot = (x, y)
                    break
            if spot is not None:
                break
        if spot is None:
            return placed, False
        d.place(uid, *spot)
        for p in [(cx, cy) for cx in range(spot[0], spot[0] + 4)
                  for cy in range(spot[1], spot[1] + 4)]:
            occ[p] = 1
        placed += 1
    return placed, True


def reclass(src, dst, category):
    """Write a copy of a design with one header field changed: its `ShipCategory`.

    `ShipCategory` is a `.design` header field (`ShipDesign_WriterParser.cs:205`) and it sets the
    damage at which a hull leaves the line for repairs: `ResupplyNeededLowHealth` compares
    `InternalSlotsHealthPercent` against `DamageThreshold(category)` -> `threshold*0.5 + 0.5`
    (`ShipResupply.cs:77-95, 153-161`), i.e. Unclassified 0.85, Conservative 0.90, Neutral 0.875,
    Reckless 0.75, Kamikaze 0.50 (never). The whole hull is unchanged - same modules, same sort
    numbers - so an arm that differs only here is a controlled test of the retreat rule.
    """
    d = load(src)
    d.set("ShipCategory", category)
    d.save(os.path.join(DESIGNS, dst + ".design"), dst)
    print(f"reclass {src} -> {dst}: ShipCategory={category}, {len(d.placed)} modules, "
          f"price {d.cost():.0f}, capacity {d.capacity():.0f}")
    return d


def build_b1(name="FB B1 Flagship", pace=False):
    """B1 - the flagship gun: Dreadnought 1378, 6 x BigCannon 12,500, thin armour.

    `pace=True` is `FB B1p Flagship`: warp thrust to clear the fleet's own 10 km/s gate, so the
    hull is inside `UpdateSpeedLimit`'s cap instead of being left out of it.
    """
    d = load("FULL Dreadnought kinetic shield Artillery")
    grid = hull_grid("Terran/Dreadnought")
    kept, cut = d.strip_armour(grid, BUDGET["B1"])
    if pace:
        wp, thrust = warp_pace_fit(d, grid, PACE_NEED_B1)
        warp = f"pace {thrust/1e6:.2f}M thrust " + ", ".join(f"{n}x{k}" for k, n in wp.items())
        engines = sum(wp.values())
    else:
        warp, engines = warp_fit(d, grid)
    # 7,400 t on one 1x1 warp engine is a 5.9 km jump in flight (`MaxFTLSpeed` is halved by
    # `WarpPercent`), and the fleet gate refuses anything under 10 km: one more reactor turns the
    # duration division negative, which is the same fix B2 needed
    plant, plant_cost = add_plant(d, grid)
    move, move_cost = move_command_to_plant(d, grid)
    d.save(os.path.join(DESIGNS, name + ".design"), name)
    d = load(name)
    report(d, grid, f"B1 Dreadnought: armour {kept} kept, {cut} cut, warp {engines} x {warp}, "
                    f"reactor at {plant} (cost {plant_cost}), bridge -> {move} (cost {move_cost})")
    return d, grid


def build_b2(name="FB B2 Battery", pace=False, magazine=False, fabricators=0, mag_cap=None):
    """B2 - the centre battery: Battleship 780, 9 x LRMmk3 15,000, thin armour.

    `pace=True` is `FB B2p Battery`: warp thrust to clear the fleet's own 10 km/s gate.
    """
    d = load("FULL Battleship guided shield Artillery")
    grid = hull_grid("Terran/Battleship")
    kept, cut = d.strip_armour(grid, BUDGET["B2"])
    # the Battleship's cockpit is already on the plant network, but the 1x1 warp engine's 9 km
    # jump is under the gate, so it needs warp thrust rather than wiring
    if pace:
        wp, thrust = warp_pace_fit(d, grid, PACE_NEED_B2)
        warp = f"pace {thrust/1e6:.2f}M thrust " + ", ".join(f"{n}x{k}" for k, n in wp.items())
        engines = sum(wp.values())
    else:
        warp, engines = warp_fit(d, grid)
    plant, plant_cost = add_plant(d, grid)  # the 2x2 warp engine's draw is what shortened the jump
    mag = ""
    if fabricators:
        stripped = strip_ordnance_lockers(d)
        fab, ok = add_fabricators(d, grid, fabricators)
        plant2, _ = add_plant(d, grid)
        full, small, _ = add_magazine(d, grid, cap=mag_cap)
        rate = 8.0 * fab
        mag = (f", {stripped} lockers out, {fab} LargeFabricator (+{rate:.0f}/s) reactor {plant2}, "
               f"magazine {full} locker + {small} small = {d.capacity():.0f} rounds")
    if magazine:
        full, small, cap = add_magazine(d, grid)
        mag = f", magazine +{full} locker / {small} small = +{cap} ordnance"
    d.save(os.path.join(DESIGNS, name + ".design"), name)
    d = load(name)
    report(d, grid, f"B2 Battleship: armour {kept} kept, {cut} cut, warp {engines} x {warp}, "
                    f"reactor at {plant} (cost {plant_cost}){mag}")
    return d, grid


def build_b3(name="FB B3 Screen", gun="HVTurret_3x3", warp2=False, pace=False,
             armour_budget=None):
    """B3 - the screen anvil: Dreadnought 1378, plated skin, 7 cells at the bow.

    The Battleship (780 cells) has 248 outer cells to plate and no second layer: once one plate is
    beaten the shot is on the wiring. The Dreadnought has 1378 cells and 652 O/IO cells, and the IO
    layer is where the second plate sits - so the stock prototype's O/IO filler is carved off
    first, then the whole skin is plated (2026-12-05).

    `gun` is the whole battery, six modules in the six old BigCannon recesses. It is a parameter so
    the 8,000 m anvil (`FB B3 Screen`, every arm before 2026-12-05) and the 1,000 m brawler
    (`FB B3p Plasma Screen`) can both exist: overwriting the anvil would make every earlier billet
    flight unreproducible.
    """
    d = load("FULL Dreadnought kinetic shield Artillery")
    grid = hull_grid("Terran/Dreadnought")
    freed = 0
    for line in list(d.placed):
        uid, x, y, w, h = d.rect(line)
        if uid not in ("OrdnanceLocker", "PowerConduit", "Fighter Shield"):
            continue
        # an interior locker stays: the turrets need ordnance
        if not all(grid[cy][cx] in ("O", "IO")
                   for cx in range(x, x + w) for cy in range(y, y + h)):
            continue
        d.carve(x, y, w, h)
        freed += w * h
    # The anvil's own gun range sets its standoff (Artillery = max range x 0.9). One battery, so
    # one number: a single 8,000 m turret left aboard would stand a short-gunned hull back at
    # 7,200 m however short the rest of its guns are.
    for line in [l for l in d.placed if d.rect(l)[0] == "BigCannon"]:
        _, x, y, w, h = d.rect(line)
        d.carve(x, y, w, h)
        d.place(gun, x, y)            # a 2x2 sits in the corner of the old 3x8 recess; the rest is refilled
    for line in [l for l in d.placed if d.rect(l)[0] == "HVTurret_3x3"][:B3_PD]:
        _, x, y, w, h = d.rect(line)
        d.carve(x, y, w, h)
        d.place("FlakAA Cannon", x, y)
    # A Fighter Shield cell reads as a few hundred points of ShieldMax, tiny against one armour
    # cell - and stripping 78 of them off this hull cost five of ten hulls, every seed (2026-12-05).
    # Regenerating shield is worth far more in the fight than its ArmorMax+ShieldMax contribution,
    # so the anvil keeps its shields and the screen test is not the whole story of its health.
    engines = d.fill(grid, "Engine", {"E"})                      # thrusters to hold speed
    armour = d.fill(grid, ARMOUR, {"O", "IO"})                    # full skin
    kept, cut = d.strip_armour(grid, BUDGET["B3"] if armour_budget is None else armour_budget)
    # the bow is plated FRONT_DEPTH cells deep, in front of the lockers and conduits a shot used to
    # meet as soon as the one surface plate was gone (2026-12-05)
    front, replaced = plate_front(d, grid)
    # the anvil is a Dreadnought, so it carries the same dark cockpit as B1: without a conduit
    # to it the hull has no command, no engines and no warp, which is what `fb_warpgate` measured
    move, move_cost = move_command_to_plant(d, grid)
    warp = warp_upgrade(d, grid) if warp2 else ""
    if pace:
        wp, thrust = warp_pace_fit(d, grid, PACE_NEED_B3)
        warp = f", pace {thrust/1e6:.2f}M thrust " + ", ".join(f"{n}x{k}" for k, n in wp.items())
    d.save(os.path.join(DESIGNS, name + ".design"), name)
    d = load(name)
    cannons = sum(1 for line in d.placed if d.rect(line)[0] == gun)
    report(d, grid, f"B3-a Dreadnought: {gun} x{cannons}, engines +{engines}, "
                    f"O/IO filler freed {freed}, armour +{armour} then {kept} kept, bow +{front}, "
                    f"bridge -> {move} (cost {move_cost}){warp}")
    return d, grid


def drop_warp_thrust(d, grid, to="AntiMatterReactor", keep=0):
    """Replace every `Main Engineering` plant with a reactor: same power, no warp thrust.

    `MaxFTLSpeed` is `WarpThrust / mass * FTLModifier` (`ShipStats.cs:248`), floored at
    `Ship.LightSpeedConstant` - and that floor is 3,000 m/s, which is why every capital and the
    battleship read exactly 3,000/3,300 however much warp thrust they carry. A LightCruiser with
    three 422,400-thrust plants reads 21,496 and jumps 40 km ahead of its own screens (2026-12-05).
    A reactor is 1,450 flow against the plant's 2,100 and carries no warp thrust, so the wing drops
    to the floor with the rest of the fleet and the whole body lands inside its formation offsets.
    """
    occ = d.occupancy()
    n = 0
    for line in [l for l in d.placed if d.rect(l)[0] == "Main Engineering"][keep:]:
        _, x, y, w, h = d.rect(line)
        d.carve(x, y, w, h)
        d.place(to, x, y)
        # the reactor is 3x3 in a 4x4 plant: the freed ring takes an engine on an E cell, a plate
        # on an O/IO cell, so the hull stays filled and the conduit path is not left open
        occ = d.occupancy()
        for cx in range(x, x + w):
            for cy in range(y, y + h):
                if (cx, cy) in occ or grid[cy][cx] is None:
                    continue
                d.place("Engine" if grid[cy][cx] == "E" else ARMOUR, cx, cy)
                occ[(cx, cy)] = 1
        n += 1
    return n


def add_magazine(d, grid, roomy="OrdnanceLocker", small="OrdnanceLockerSmall", cap=None):
    """Fill the hull's free internal cells with ordnance storage.

    The battle log, not the module list, is why this exists: in `fb_optfleet` and `fb_evo1` both
    `FB B2p Battery` hulls read `ordnance 6948 -> 18` inside the first ~400 s and spend the rest of
    the 900 s flight in `state=Resupply` at 2.5 km from the planet, firing nothing. A 3,730-cost
    hull that leaves the battle line after a third of it is the fleet's damage gone, and the
    generalist never does it because ten hulls carry ten magazines.

    `LRMmk3` holds 56 rounds per launcher (`OrdinanceCapacity`, 9 launchers = 504); the rest of the
    B2's 6,948 is interior `OrdnanceLocker` filler at 130 per 2x2. This puts one more locker on
    every free 2x2 of internal cells, then a small one on every single cell left - 2x2 first because
    it is 130 per four cells against the small locker's 22 per cell.
    """
    occ = d.occupancy()
    full = 0

    def enough():
        return cap is not None and d.capacity() >= cap

    for y in range(len(grid) - 1):
        if enough():
            break
        for x in range(len(grid[0]) - 1):
            block = [(x + dx, y + dy) for dx in (0, 1) for dy in (0, 1)]
            if any(p in occ or grid[p[1]][p[0]] not in ("I", "IO") for p in block):
                continue
            d.place(roomy, x, y)
            for p in block:
                occ[p] = 1
            full += 1
            if enough():
                break
    smalls = 0
    for y, row in enumerate(grid):
        if enough():
            break
        for x, c in enumerate(row):
            if c in ("I", "IO") and (x, y) not in occ:
                d.place(small, x, y)
                occ[(x, y)] = 1
                smalls += 1
                if enough():
                    break
    return full, smalls, full * 130 + smalls * 22


def build_b4(name="FB B4 Flanker", gun="HVTurret_3x3", stance="GuardMode", armour_budget=None,
             full_fit=False, slow_warp=False, slow_warp_keep=0):
    """B4 - the flanker: LightCruiser 310, 2 x 3x3 turret + 2 x VulcanCannon 3,200.

    `gun`/`stance` make the second flanker possible: `FB B4 Flanker` keeps the shipped 8,000 m
    `HVTurret_3x3` and `GuardMode` (reproducing every arm before 2026-12-05), while `FB B4p Flanker`
    flies the 7,000 m `PhotonTurret3x3` on `Artillery`.
    """
    d = load("FULL LightCruiser energy plate AttackRuns")
    grid = hull_grid("Terran/LightCruiser")
    gone = d.carve(2, 21, 4, 4)                                  # the 4x4 polaron turret
    ships = 0
    x, y = 2, 21
    for _ in range(2):
        spot = (x, y) if ships == 0 else d.room_for(grid, 3, 3, (x, y))
        if spot is None:
            raise SystemExit("B4: no 3x3 of outer hull for the second turret")
        d.carve(*spot, 3, 3)
        d.place(gun, *spot)
        ships += 1
    pd = 0
    for _ in range(2):
        spot = d.room_for(grid, 1, 1, (11, 14))
        if spot is None:
            raise SystemExit("B4: no outer cell for a VulcanCannon")
        d.carve(*spot, 1, 1)
        d.place("VulcanCannon", *spot)
        pd += 1
    armour = d.fill(grid, "Crystal Armor Small", {"O", "IO"})
    kept, cut = d.strip_armour(grid, BUDGET["B4"] if armour_budget is None else armour_budget)
    plants = drop_warp_thrust(d, grid, keep=slow_warp_keep) if slow_warp else 0
    # The flanks are never stamped by the fleet, so their stance is this field. AttackRuns aims at
    # the average gun range and orbits out to 24 km, where a flanker gets caught alone; GuardMode
    # holds at max range x 0.9 and is the stance the 106-flight campaign measured as the one that
    # pays on the flanks (F17) - but see `FLANK_STANCE`: its 5 km combat entry is why a flanker can
    # sit still through a fight.
    # A warp drive of its own, so the flanker's arrival is a choice rather than an accident:
    # `WarpThrust / mass` sets FTL (`ShipStats.cs:248`) and a 310-cell LightCruiser out-warps a
    # 3,000 t capital by an order of magnitude. On an aggressive fleet move (`ShipGroup.MoveTo`,
    # `ShipGroup.cs:424`, reached from `Fleet.CombatMoveToAO` -> `FleetMoveToPosition`) each ship
    # warps on its own, so the light hulls land ~40 km ahead of the fleet - the flankers were the
    # front line whether or not they could survive it. Same fit as the screen: 2x2 warp, a reactor,
    # and the bridge moved beside the plant.
    fit = ""
    if full_fit:
        warp, engines = warp_fit(d, grid)
        plant, plant_cost = add_plant(d, grid)
        move, move_cost = move_command_to_plant(d, grid)
        fit = f", warp {engines} x {warp}, reactor {plant} (cost {plant_cost}), bridge -> {move}"
    d.set("DefaultCombatState", stance)
    d.save(os.path.join(DESIGNS, name + ".design"), name)
    d = load(name)
    report(d, grid, f"B4 LightCruiser: swapped {gone} -> {gun} x{ships}, "
                    f"VulcanCannon x{pd}, stance {stance}, armour +{armour} then {kept} kept ({cut} cut){fit}"
                    + (f", plants -> reactor x{plants}" if slow_warp else ""))
    return d, grid


G1_ARMOUR = 198
G1_GUNS = (("HVTurret_3x3", 2), ("BigCannon", 1), ("LRMmk3", 1), ("VulcanCannon", 1))


def trim_cost(d, grid, target, order=(None, ARMOUR)):
    """Cut the design down to a production price, worst value first.

    `order[0]` defaults to `Fighter Shield` because that is the worst health in the game per
    production point: 8 cost for 200 hp against an armour cell's 5 for 7,600. A hull squeezed to
    a price keeps its plate and drops its shields.
    """
    order = tuple("Fighter Shield" if u is None else u for u in order)
    before, cut = d.cost(), {}
    for uid in order:
        while d.cost() > target:
            cells = [line for line in d.placed if d.rect(line)[0] == uid]
            if not cells:
                break
            if uid == ARMOUR:
                if d.strip_armour(grid, len(cells) - 1)[1] == 0:
                    break
            else:
                _, x, y, w, h = d.rect(cells[-1])
                d.carve(x, y, w, h)
            cut[uid] = cut.get(uid, 0) + 1
    return before, d.cost(), cut


def sustain_fit(d, grid, fabricators, cap_rounds):
    """Trade a burst magazine for a production rate that lasts the flight.

    The flank line's battle log says the fleet's damage is a burst, not a rate: both batteries
    fire 7,624 rounds in ~240 s and then sit in `Resupply` for the remaining 660 s, the flagship
    empties 13,358 by ~500 s, and the wings are dry at t=120 s. `ResupplyNeededLowOrdnance` is
    `OrdnanceLow() && InsufficientOrdnanceProduction()` and the second test is
    `(OrdnanceMax - cur) / OrdAddedPerSecond > 75` in combat (`ShipResupply.cs:239-256`), so a
    7,624-round magazine can never pass it no matter how much of it is left - only a magazine
    no larger than 75 s of its own production can.

    So: every locker comes out, `fabricators` go in (8 rounds/s, 250 capacity each), one reactor
    pays for their 200 draw apiece, and the magazine is topped back up to the 75 s limit. The
    guns and their ranges are untouched, which is the point - `Artillery` holds at 0.9 x max
    range, so the line the sort produced is exactly the line that flies.
    """
    stripped = strip_ordnance_lockers(d)
    fab, ok = add_fabricators(d, grid, fabricators)
    if not ok:
        raise SystemExit(f"sustain: no room for {fabricators} LargeFabricator")
    plant, plant_cost = add_plant(d, grid)
    limit = int(75 * 8.0 * fab)
    full, small, _ = add_magazine(d, grid, cap=min(cap_rounds, limit))
    return {"stripped": stripped, "fab": fab, "plant": plant, "limit": limit,
            "full": full, "small": small, "cap": d.capacity(), "rate": 8.0 * fab}


def fill_free(d, grid, mapping):
    """Place a 1x1 module on every free cell of each named slot type.

    A hull dies when half its **internal slots** are destroyed (`Ship_Events.cs:39-42`,
    `ShipDestroyThreshold = 0.5`), and a cell with nothing in it is not a slot - so an empty
    internal cell is free hit points the hull never had. `Internal Bulkhead` is 0.5 cost for
    900 hp on an `I` cell (`Internal Bulkhead.xml`), the cheapest hp in the game, and a plate on
    an `O` cell is 5 for 7,600. Filling them changes no sort number: ten identical hulls stay
    identical, so they all still sort screen.
    """
    occ = d.occupancy()
    n = {}
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c is None or c not in mapping or (x, y) in occ:
                continue
            uid = mapping[c]
            d.place(uid, x, y)
            occ[(x, y)] = 1
            n[uid] = n.get(uid, 0) + 1
    return n


def build_g1(armour_budget=G1_ARMOUR, guns=G1_GUNS, name="FB G1 Generalist", pace=False,
             cost_target=None):
    """G1 - the sorting-blind generalist: one design, ten copies, the fleet's mean numbers.

    The sort compares every hull to the mean of the fleet it joins (F4, F5, F37), so a fleet of
    one design has nothing to compare: every hull equals the mean, every hull passes the screen
    test, and no left or right flank forms (F21). That is the control for the billet fleet -
    equal strength and equal defence, with no hull built to land on a named flank.

    It is built the same way the billets are: the stock `FULL` prototype stripped to an armour
    budget, its guns cut back to roughly a tenth of the billet fleet's, one warp drive that
    clears the 10 km gate and the same dark-bridge fix. A Dreadnought so the ten hulls have the
    cells to carry the billet fleet's total defence between them.
    """
    d = load("FULL Dreadnought kinetic shield Artillery")
    grid = hull_grid("Terran/Dreadnought")
    for line in [l for l in d.placed
                 if d.rect(l)[0] in ("BigCannon", "LRMmk3", "HVTurret_3x3", "VulcanCannon")]:
        _, x, y, w, h = d.rect(line)
        d.carve(x, y, w, h)
    for uid, n in guns:
        for _ in range(n):
            w, h = module_uid_index_of(None)[uid]
            spot = d.room_for(grid, w, h, (len(grid[0]) // 2, len(grid) // 2))
            if spot is None:
                raise SystemExit(f"G1: no {w}x{h} of outer hull for {uid}")
            d.carve(*spot, w, h)
            d.place(uid, *spot)
    # the stock prototype is plated to 188 cells; the billet fleet's mean defence per hull is a
    # little higher, and armour on the outer skin is the only free cell type left
    d.fill(grid, ARMOUR, {"O", "IO"})
    kept, cut = d.strip_armour(grid, armour_budget)
    warp, engines = warp_fit(d, grid)
    if pace:
        wp, thrust = warp_pace_fit(d, grid, PACE_NEED_B1)
        warp = f"pace {thrust/1e6:.2f}M thrust " + ", ".join(f"{n}x{k}" for k, n in wp.items())
        engines = sum(wp.values())
    plant, plant_cost = add_plant(d, grid)
    move, move_cost = move_command_to_plant(d, grid)
    priced = ""
    if cost_target:
        before, after, gone = trim_cost(d, grid, cost_target)
        priced = (f", price {before:.0f} -> {after:.0f} for a {cost_target:.0f} target"
                  " (cut " + ", ".join(f"{n}x {u}" for u, n in gone.items()) + ")")
    d.save(os.path.join(DESIGNS, name + ".design"), name)
    d = load(name)
    report(d, grid, f"G1 Dreadnought generalist: armour {kept} kept ({cut} cut), warp {engines} x {warp}, "
                    f"reactor at {plant} (cost {plant_cost}), bridge -> {move} (cost {move_cost}), "
                    f"price {d.cost():.0f}{priced}")
    return d, grid


if __name__ == "__main__":
    build_b1()
    build_b2()
    build_b3()
    build_b3("FB B3p Plasma Screen", B3_GUN)
    # B3q: the same 1,000 m screen with a 2x2 warp. The screens' 8 km jump stopped them at 52 km
    # while the LightCruiser wings were clipped by the well edge at 11 km, so the wings took the
    # opening volley 41 km ahead of their own screens (2026-12-05). 8.4x the warp thrust puts the
    # screen's step past the well edge too, so the body lands on the staging ring together.
    build_b3("FB B3q Plasma Screen", B3_GUN, warp2=True)
    build_b4()
    build_b4("FB B4p Flanker", B4_GUN, FLANK_STANCE)
    # B4q: the same moving flanker, but not glass. A B4p loses both its 3x3 turrets inside the first
    # minute under the defenders' LRMs; with no active weapons `DesiredCombatRange` falls to
    # `UnarmedRange` = 10,000 m (`Ship.cs:1166`) and with no target the Artillery tactic returns
    # `Error`, so the hull stops inside the enemy ring and is killed (2026-12-05). 150 armour cells
    # instead of 30 - still far under the fleet defence mean, so the sort is untouched.
    build_b4("FB B4q Flanker", B4_GUN, FLANK_STANCE, armour_budget=150, full_fit=True)
    # B4b/B4c: B4q with a broadside stance in the design field - F36's candidate. The enum has no
    # `Broadside`: it is `BroadsideLeft` or `BroadsideRight` (`CombatState.cs`), each holding max
    # weapons range while facing one side, and `Broadside` itself silently parses as enum 0
    # (`Artillery`) - the first build of this arm read back `combat=Artillery` in every sample.
    # A side is not a choice for the driver (Left vs Right is list order), so both sides are flown.
    build_b4("FB B4b Flanker", B4_GUN, "BroadsideLeft", armour_budget=150, full_fit=True)
    build_b4("FB B4c Flanker", B4_GUN, "BroadsideRight", armour_budget=150, full_fit=True)
    # B4r: the flanker that warps with the fleet, and shoots further while it does it. Every hull
    # warps for the same ~3 s, so a jump's length is `MaxFTLSpeed * 3`: the capitals are capped at
    # 3,000 m/s and the battleship at 3,300, while a LightCruiser with a 2x2 warp reads 27,306 and
    # covers 49 km to the well edge - which is the whole orphan problem (2026-12-05). The stock 1x1
    # is 56,000 warp thrust, ~3,275 m/s on this hull: the same jump as the fleet. `HVTurret_3x3`
    # (8,000 m) over `PhotonTurret3x3` (7,000 m) raises the wing's standoff to 7,200 m and still
    # sits under the fleet range mean, so the sort leaves it on Left/Right.
    build_b4("FB B4r Flanker", "HVTurret_3x3", FLANK_STANCE, armour_budget=145, full_fit=False)
    # B4s: B4r with the plants swapped for reactors. The hull's three `Main Engineering` are
    # 422,400 warp thrust each - FTL 21,496 against the fleet's 3,000 floor - so the wing jumps
    # 40 km beyond its own screens. A reactor keeps the power and drops the thrust; the wing then
    # warps at exactly the speed the capitals do and the body lands inside its formation offsets.
    build_b4("FB B4s Flanker", "HVTurret_3x3", FLANK_STANCE, armour_budget=145, full_fit=False,
             slow_warp=True)
    # B4t: one `Main Engineering` kept. Removing all three left the hull dark - the plant lights
    # its footprint plus `PowerRadius` 9, and a reactor only 1 - so the engines and the bridge lost
    # power (`cmd=False thrust=0`). One plant keeps the grid and still cuts warp thrust from
    # 1,335,800 to ~491,000: FTL 7,900 instead of 21,496, against the fleet's 3,000.
    build_b4("FB B4t Flanker", "HVTurret_3x3", FLANK_STANCE, armour_budget=145, full_fit=False,
             slow_warp=True, slow_warp_keep=1)
    # B1p/B2p/B3w: the same three billets with warp thrust that clears the code's own fleet gate.
    # `CanTakeFleetMoveOrders` tests the live `MaxFTLSpeed >= 10,000` (`Ship.cs:311`), and that is
    # `WarpThrust / mass * 35 * P.FTLModifier` (0.5 in a system): a 7,400 t hull needs ~4.2M warp
    # thrust, and at the stock 56,000 it reads 1,500 - under the gate, so out of the fleet's FTL
    # cap, so left behind by the 18,627 m/s wings (F58, the flanks arriving in front of the screen).
    # The originals stay on disk so every arm before 2026-12-06 still reproduces.
    build_b1("FB B1p Flagship", pace=True)
    build_b2("FB B2p Battery", pace=True)
    build_b3("FB B3w Screen", pace=True)
    build_g1()
    # G2: the equal-strength control for the 2026-12-06 fleet comparison (F64) - the same generalist
    # with 169 armour cells and the pace warp fit, so it clears the 10 km gate like the compliant set
    # instead of carrying the heavier 2x2 warp (198 cells, 37,962 strength per hull against this 34,508).
    build_g1(169, name="FB G2 Generalist", pace=True)
    # G3: the same generalist priced to the fleet-optimised ten it is measured against (F64).
    # That fleet is 30,397 production for ten hulls (B1p 3,972 + 2x B2p 3,730 + 3x B3w 5,324 +
    # 4x B4p 748), so a hull of the control fleet gets 3,040. G2 costs 4,161, and its armour only
    # accounts for 845 of that (5 a cell): the shields are 1,096 of it at 8 for 200 hp each, so a
    # price-matched generalist spends its budget on plate and none on shields.
    build_g1(169, name="FB G3 Generalist", pace=True, cost_target=3040)
    # --- the evolution pass (2026-12-06), from the fb_optfleet battle log ---------------------
    # The log: exactly one B3w died in 2 of 3 seeds, first hit at 18 s, dead at 134-167 s, while
    # every other hull was barely scratched (B3w first damage 18 s against 51 s for the next
    # hull). The 1,000 m PlasmaThrower put the anvil at 900 m - it walked through the enemy line
    # alone. It is also the dearest hull in the fleet (5,324) and 53 % of that is its 567 armour
    # cells, which were not what kept it alive. B3v is the same plate with the battery the role
    # wants: 8,000 m, so `Artillery` holds it at 7,200 m - 6.3 km in front of the 13,500 m
    # centre, behind the fleet's own line, and under the fleet range mean so the sort is
    # untouched.
    build_b3("FB B3v Screen", "HVTurret_3x3", pace=True)
    # B3x: the same hull with the plate cut to a 280-cell budget. The screen only has to sit
    # above the fleet defence mean (137 cells here), and the battle log says 567 cells bought it
    # nothing - the turn is 3.7 hull-equivalents of its own production spent on plate while the
    # fleet's long-range damage came from two hulls. 370 keeps it 2.7x the mean and frees 985
    # production per screen, which is most of a third B2p battery.
    build_b3("FB B3x Screen", "HVTurret_3x3", pace=True, armour_budget=280)
    # B2q: the same battery with a magazine that lasts the flight. The log for fb_optfleet and
    # fb_evo1 has both B2p hulls at 6,948 ordnance -> 18 by ~400 s, then `state=Resupply` at 2.5 km
    # for the rest of the 900 s: the fleet's two LRM platforms leave the line a third of the way
    # in, which is why the kills stop at 7-9 of 10. One more locker on every free 2x2 of internal
    # cells and a small one on the rest, rather than a new hull.
    build_b2("FB B2q Battery", pace=True, magazine=True)
    # --- evolution pass 2 (2026-12-06), from the evo3 per-hull log ----------------------------
    # The log said the fleet's kills stop because hulls leave the line, not because they die.
    # In seed 12345 five of ten are in `Resupply` from t=150 - three SCREENS still carrying
    # 6,248-8,271 rounds - and the last enemy is a `FB B2 Battery` 103 km away in `Resupply`.
    # `ShipResupply.Resupply()` fires on health before ordnance: `ResupplyNeededLowHealth` is
    # `InternalSlotsHealthPercent < DamageThreshold(category)` (ShipResupply.cs:153-161), which
    # for an Unclassified hull is 0.85 - so a screen leaves the fight at ~12 % hull damage and
    # flies to a planet, and with no supply source in the fleet it never comes back (F68/E9).
    # Two design levers follow, and both are one field each:
    #
    #   (1) `ShipCategory` - a header field, so the whole fleet can hold the line. `Reckless`
    #       moves the threshold to 0.75, `Kamikaze` to 0.50 (never leaves). Kamikaze is not a
    #       player-only flag: `PlayerKamikaze` gates only the ordnance branch, so an AI-owned hull
    #       keeps firing and only stops retreating (ShipResupply.cs:192-196, 293).
    #   (2) the battery's magazine - `InsufficientOrdnanceProduction` needs
    #       `(OrdnanceMax - cur)/OrdAddedPerSecond <= 75` in combat, so a self-manufacturing
    #       hull must keep `OrdnanceMax <= 75 * production`. Three `LargeFabricator` (24/s) with a
    #       1,700-round magazine passes at 64 s, and 24 rounds/s sustains most of the 37/s burn
    #       for the whole 900 s instead of firing 6,948 rounds and then leaving at t=150.
    build_b2("FB B2s Battery", pace=True, fabricators=3, mag_cap=1700)
    # G4: the winning hull with its empty cells closed. At 7 seeds `FB G3` is the only fleet that
    # kills 70 of 70 (F71) and it still loses 2 hulls in one seed - both to the internal-slot rule,
    # on a hull that leaves 259 `I` and 19 `O` cells empty. `Internal Bulkhead` costs 0.5 for 900 hp,
    # so closing them is ~225 production on a 3,040 hull; if it saves two hulls it pays for the
    # whole fleet twice over. The sort cannot move: ten identical hulls are still the mean.
    d = load("FB G3 Generalist")
    grid = hull_grid("Terran/Dreadnought")
    filled = fill_free(d, grid, {"O": ARMOUR, "I": "Internal Bulkhead"})
    d.save(os.path.join(DESIGNS, "FB G4 Generalist.design"), "FB G4 Generalist")
    d = load("FB G4 Generalist")
    report(d, grid, "G4 Dreadnought generalist: free cells closed "
                    + ", ".join(f"{v}x {k}" for k, v in filled.items())
                    + f", price {d.cost():.0f}, capacity {d.capacity():.0f}")
    for src, dst, cat in (("FB B1p Flagship", "FB B1pK Flagship", "Kamikaze"),
                          ("FB B2q Battery", "FB B2qK Battery", "Kamikaze"),
                          ("FB B3v Screen", "FB B3vK Screen", "Kamikaze"),
                          ("FB B4p Flanker", "FB B4pK Flanker", "Kamikaze"),
                          ("FB B2s Battery", "FB B2sK Battery", "Kamikaze"),
                          ("FB B1p Flagship", "FB B1pR Flagship", "Reckless"),
                          ("FB B2q Battery", "FB B2qR Battery", "Reckless"),
                          ("FB B3v Screen", "FB B3vR Screen", "Reckless"),
                          ("FB B4p Flanker", "FB B4pR Flanker", "Reckless")):
        reclass(src, dst, cat)
    # --- sort arm (2026-12-07): the wings are the fleet's only Left/Right hulls -----------------
    # `Fleet.SortIntoFlanks` (`Fleet.cs:397-437`) tests, in this order: role != Warship -> Rear,
    # command ship -> Centre, carrier -> Left/Right, `ScreenShip` (ArmorMax + ShieldMax >= fleet
    # mean) -> Screen, `LongRange` (WeaponsMaxRange >= fleet mean) -> Centre - and only a hull that
    # fails both falls to Left/Right, alternating. The four B4p wings are exactly that hull: 228,000
    # defence against a mean near 1.5M (three screens carry 567 armour cells each) and 7,000 m of
    # reach against a 9,450 m range mean (12,500 + 2 x 15,000 + 3 x 8,000 + 4 x 7,000 over ten), so
    # `fb_evo3-777` reads `B4p Flanker=right/Artillery`.
    # One 13,000 m `MissileLauncher1x3` (1x3, cost 14, mass 25) lifts WeaponsMaxRange over the mean
    # without touching the hull, the plate or the guns, so the same four hulls land in the centre.
    # The arm is a **sort** test, so B4u keeps B4p's stock 1x1 warp: that hull already reads ~3,275 m/s
    # against the 10,000 m/s fleet gate (the baseline it is measured against has the same defect, so
    # the arm is still one variable). B4v carries the same launcher plus the 2x2 warp, which is the
    # only module that clears the gate at this mass and reads 27,306 - the orphan trade already
    # recorded for B4r/B4s/B4t, and the reason the wing's warp has always been left stock.
    d = load("FB B4p Flanker")
    grid = hull_grid("Terran/LightCruiser")
    spot = d.room_for(grid, 1, 3, (11, 14))
    if spot is None:
        raise SystemExit("B4u: no 1x3 of outer hull for the missile launcher")
    d.carve(*spot, 1, 3)
    d.place("MissileLauncher1x3", *spot)
    d.save(os.path.join(DESIGNS, "FB B4u Flanker.design"), "FB B4u Flanker")
    d = load("FB B4u Flanker")
    report(d, grid, f"B4u centre-sorted flanker: +MissileLauncher1x3 at {spot}, "
                    f"price {d.cost():.0f}, capacity {d.capacity():.0f}")
    d = load("FB B4u Flanker")
    warp_note = warp_upgrade(d, grid)
    d.save(os.path.join(DESIGNS, "FB B4v Flanker.design"), "FB B4v Flanker")
    d = load("FB B4v Flanker")
    report(d, grid, f"B4v centre-sorted flanker, gate-cleared warp{warp_note}, price {d.cost():.0f}")
    # --- flank line (2026-12-07): a short screen, a long centre, wings that support ----------
    # The sort tests range only when a hull has already failed the defence test, and Left/Right is
    # what is left. So the wings can carry a long-range missile as long as it is under the fleet
    # mean, and the mean is set by the hulls that are supposed to be long:
    #
    #   (12,500 x 1 flagship + 15,000 x 2 battery + 10,500 x 3 screen + 12,000 x 4 wing) / 10
    #     = 12,200 m
    #
    # B4w's longest weapon is the 12,000 m `RocketLauncher`, 200 m under that mean, so the four
    # wings still sort Left/Right; B1p at 12,500 and B2q at 15,000 are over it and sort Centre.
    # The 200 m is not a margin to spend: any module above 12,000 on the wing flips all four into
    # the centre, which is exactly what B4u measured (`fb_sortA`).
    #
    # B3y is the screen with a gun the centre out-ranges by under 50 %: `DualMassDriver_2x5` is
    # 10,500 m against the battery's 15,000 (1.43x, +43 %). Artillery holds each hull at 0.9 x its
    # own longest gun (`Ship.cs:1166`), so the screen stands at 9,450 m, the wing at 10,800 m, the
    # flagship at 11,250 m and the battery at 13,500 m - one line, screen first, centre behind it,
    # and the farthest hull only 4 km back. The gun takes the 3x8 BigCannon recess: a 2x5 leaves
    # cells for plate_front to refill, and `MassDriver` is in FRONT_KEEP so the bow plate does not
    # carve it.
    build_b3("FB B3y Screen", "DualMassDriver_2x5", pace=True)
    # B4w is B4p with the wing's support battery: two more point-defence mounts (4,000 m FlakAA)
    # and four 12,000 m RocketLaunchers (1x1, cost 6) on free outer cells. It keeps B4p's two
    # 8,000 m HVTurrets, so the hull is PD + missile + artillery, and its 30 armour cells keep it
    # far under the fleet defence mean - the wings never pass the screen test.
    d = load("FB B4p Flanker")
    grid = hull_grid("Terran/LightCruiser")
    added = {}
    for uid, n, size in (("RocketLauncher", 4, (1, 1)), ("FlakAA Cannon", 2, (2, 2))):
        for _ in range(n):
            spot = d.room_for(grid, size[0], size[1], (11, 14))
            if spot is None:
                raise SystemExit(f"B4w: no {size[0]}x{size[1]} of outer hull for {uid}")
            d.carve(*spot, *size)
            d.place(uid, *spot)
            added[uid] = added.get(uid, 0) + 1
    d.save(os.path.join(DESIGNS, "FB B4w Support.design"), "FB B4w Support")
    d = load("FB B4w Support")
    report(d, grid, "B4w flank support: " + ", ".join(f"{v}x {k}" for k, v in added.items())
                    + f" on B4p's two HVTurret + two Vulcan, price {d.cost():.0f}")
    # --- the evolution the flank line's own log asks for (2026-12-07) -----------------------
    # The line already wins the exchange: 124 of our modules lost against 899 for `fb_evo3`, and
    # 0 hulls replaced in 7 seeds. What it loses is the *end* of the fight. Read per hull at 900 s:
    #
    #   FB B2q Battery  ordnance 4/7624, state Resupply      (both, every seed, from t~240)
    #   FB B1p Flagship ordnance 30-10,604/13,358, Resupply in seed 777
    #   FB B4w Support  ordnance 1-3/52 - but that is its point defence, see below
    #   FB B3y Screen   ordnance 5,000-7,900/8,356 - the only hull still firing
    #
    # That is the ordnance rule in `ShipResupply.cs:239-256`, not the geometry: a magazine bigger
    # than 75 s of the hull's own production can never pass it, so every big magazine leaves the
    # line at ~10 % and there is no supply source to come back from. `sustain_fit` fixes the
    # cause on the hulls whose burst is the fleet's damage. No gun changes, so the standoffs are
    # identical: battery 13,500, flagship 11,250, wing 10,800, screen 9,450.
    d = load("FB B2q Battery")
    grid = hull_grid("Terran/Battleship")
    s = sustain_fit(d, grid, 4, 1800)
    d.save(os.path.join(DESIGNS, "FB B2t Battery.design"), "FB B2t Battery")
    d = load("FB B2t Battery")
    report(d, grid, f"B2t sustained battery: -{s['stripped']} lockers, {s['fab']} LargeFabricator "
                    f"({s['rate']:.0f}/s, limit {s['limit']}), +reactor {s['plant']}, "
                    f"magazine {s['cap']:.0f} ({s['full']} locker/{s['small']} small), "
                    f"price {d.cost():.0f}")
    d = load("FB B1p Flagship")
    grid = hull_grid("Terran/Dreadnought")
    s = sustain_fit(d, grid, 3, 900)
    # 101 lockers came out of the flagship, and unlike the battery it IS hit (29 HVTurret module
    # deaths in seed 1111): an empty internal cell is not a slot, so stripping them would leave the
    # hull at `InternalSlotsHealthPercent` 0.85 on a third less damage and send it to `Resupply` on
    # health instead of ordnance. `Internal Bulkhead` puts 900 hp back per cell for 0.5 (4 mass),
    # which the pace fit's 10.94M thrust still carries over the 10,000 m/s gate.
    bulk = fill_free(d, grid, {"I": "Internal Bulkhead", "IO": "Internal Bulkhead"})
    d.save(os.path.join(DESIGNS, "FB B1q Flagship.design"), "FB B1q Flagship")
    d = load("FB B1q Flagship")
    report(d, grid, f"B1q sustained flagship: -{s['stripped']} lockers, {s['fab']} LargeFabricator "
                    f"({s['rate']:.0f}/s, limit {s['limit']}), +reactor {s['plant']}, "
                    f"magazine {s['cap']:.0f} ({s['full']} locker/{s['small']} small), "
                    f"structure " + ", ".join(f"{v}x {k}" for k, v in bulk.items())
                    + f", price {d.cost():.0f}")
    # B1r: B1q's health margin bought. B1q ended 0.85-1.00 hull and touched the 0.85 Unclassified
    # health-resupply threshold in seeds 1111 and 9 (Resupply in 1111). Two fixes: fill the 89 empty
    # O cells with armour (+676k hp, +445 production) and set ShipCategory to Kamikaze so the hull
    # holds the line through damage instead of breaking off at 0.85. Sort unchanged (same guns,
    # range, defence class) and the pace gate still clears (10.94M thrust, same as B1q).
    d = load("FB B1p Flagship")
    grid = hull_grid("Terran/Dreadnought")
    s = sustain_fit(d, grid, 3, 900)
    bulk = fill_free(d, grid, {"I": "Internal Bulkhead", "IO": "Internal Bulkhead"})
    armour_fill = fill_free(d, grid, {"O": ARMOUR})
    d.set("ShipCategory", "Kamikaze")
    d.save(os.path.join(DESIGNS, "FB B1r Flagship.design"), "FB B1r Flagship")
    d = load("FB B1r Flagship")
    report(d, grid, f"B1r sustained flagship (health margin): -{s['stripped']} lockers, "
                    f"{s['fab']} LargeFabricator ({s['rate']:.0f}/s, limit {s['limit']}), "
                    f"+reactor {s['plant']}, magazine {s['cap']:.0f}, "
                    f"structure " + ", ".join(f"{v}x {k}" for k, v in {**bulk, **armour_fill}.items())
                    + f", Kamikaze, price {d.cost():.0f}")
    # The wings are deliberately left alone. Their 52 rounds look like the same dry patch, but the
    # arithmetic says otherwise: B4w is B4p (2 PhotonTurret3x3 = 0 rounds, 2 VulcanCannon = 4) plus
    # 4 RocketLauncher (3 each = 12) plus 2 FlakAA Cannon (18 each = 36), so 36 of the 52 are the
    # point defence and the 28 rounds gone by t=60 are FlakAA intercepting the LRM3s that would
    # otherwise be hitting the screens. Swapping those mounts for more rockets would buy the wing
    # a little more damage and cost the fleet its only missile screen - that is the trade the
    # per-hit audit already priced (`FlakAA` is `Tag_PD`+`TruePD` and cannot shoot a ship at all,
    # so its 36 rounds can only ever be intercepts).
