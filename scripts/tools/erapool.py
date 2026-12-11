#!/usr/bin/env python3
"""One all-pairs design pool: every human hull, module and weapon unlocked at once, no secrets.

    python3 erapool.py list                    # what each era can legally field
    python3 erapool.py build --era e1 --reps 20
    python3 erapool.py build --era all --reps 20

A node is hull x primary weapon family x defence, so the design set spans the weapon
families the era has unlocked instead of blending one centre twenty-five ways. Every
module is checked against the research cost of the technology that unlocks it before a
design is written, and nothing behind a secret technology is used: a secret is not a
thing this people can field at this era, whatever the arena would let it fly.

There is no era gating. The pool is built at the full tree - all modules, all weapons, all
hulls a race can field - so one graph covers everything at once and nothing is split into
islands that later have to be stitched.
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
TOOLS = os.path.join(DATA, 'tools')
CATALOG = os.path.join(DATA, 'catalog.txt')
ERA = os.path.join(DATA, 'era-human.json')
POOLS = os.path.join(TOOLS, 'pools')

# No era ceilings: one band at the full tree. The research-point bands from
# docs/era-explorer/human-eras.md (1830/4400/5140/6390/10140) are history now - the net sees every
# module, weapon and hull at once, and only a secret technology is out.
BANDS = [('full', float('inf'))]

# Hull roles worth flying in a duel. Stations, freighters and fighters are legal hulls
# but they are not designs a fleet fields against another fleet.
# RoleName.cs orders these corvette -> frigate -> destroyer -> cruiser -> battleship -> capital.
# No human destroyer hull exists in this tree, but asking for the role keeps one from being
# dropped in silence if it ever appears.
ROLES = ('corvette', 'frigate', 'destroyer', 'cruiser', 'battleship', 'capital')

FAMILIES = ['kinetic', 'energy', 'beam', 'plasma', 'guided', 'explosive']

# Stale guard, from when pairs started at max(sensor range) = 24,000: a mount reaching 1,000 never
# fired there, and E1 Gunboat / E1 LightCruiser plasma designs dealt 0 in 12 of 12 flights. Since
# 2026-11-27 a pair starts 10 s of sublight travel apart (~1,000 units, harness ApproachRange), so a
# short mount now fires; plasma stays out only until the pool is deliberately widened, and this
# constant is the switch.
MIN_RANGE = 4000.0
DEFENCES = ['plate', 'shield']

# Combat stance is a property of the design: DefaultCombatState is written into the .design and
# Ship_Initialize applies it at spawn, so the net has to emit it and the pool has to contain it.
# The three stances that pick a distance against weapon range, which is where the design decision
# lives (owner, 2026-11-27: "we likely can reduce it by taking only these stances for now"): brawl,
# kite at max range, or run in and loop out. The other six fighting values of CombatState are out of
# the pool for now - BroadsideLeft/Right and OrbitLeft/Right are mirrors that add pairs without a
# new decision, and HoldPosition/OrbitalDefense are fixed targets rather than a range choice.
# Measured cost of the difference: 9 stances is 504 Terran designs / 5.07 M flights / 21.5 h /
# 1.44 TB raw; 3 stances is 168 / 561 k / 2.4 h / 159 GB.
STANCES = ('ShortRange', 'Artillery', 'AttackRuns')

# Single-seat fighters are their own pool: they are what an empire starts with and what a carrier
# launches, and they are 12-24 cell hulls, so a fighter duel is a different fight from a fleet duel.
# Their designs are written IsCarrierOnly, which the tech picker refuses and ShipAI keeps with the
# carrier, so the game AI never builds one - a spawn is the only way it appears.
FIGHTER_ROLES = ('fighter',)

# --- power and ammo: the rule, not a taste (owner, 2026-11-27) -----------------------------
# 1. A ship holds warp indefinitely unless it is carrier-only. Reactor flow has to cover every
#    module's PowerDraw, warp included - Power.Calculate bills warp as the whole ship's draw
#    times the empire's FTL modifier, so covering the draw covers warp.
# 2. A ship fires everything, all the time, for the whole fight. Flow has to cover continuous
#    fire (PowerRequiredToFire / FireDelay per gun) and the store has to hold the most expensive
#    single shot: a weapon whose shot costs more than PowerStoreMax can never be paid for,
#    however much flow the ship has, because PowerCurrent is clamped at the store.
# 3. Ammo lasts 3x the average fight: 360 s at the 120 s arena cap.
#
# Why this is written down: the pool ranked plants by footprint. BosonTransmiter is typed
# PowerPlant, is 1x1, and makes 1 power a second with no store - it is the power *transmitter*.
# It won the tie for smallest, so 96 of the 168 FULL designs carried 13 of them and one QTCannon
# that needs 2850 for a single shot. They dealt exactly 0 damage in every flight.
FIGHT_SECONDS = 120.0
AMMO_SECONDS = 3.0 * FIGHT_SECONDS
POWER_HEADROOM = 1.25
SHOT_HEADROOM = 1.10
MIN_PLANT_FLOW = 100.0     # below this a "PowerPlant" is a transmitter, a solar cell or a toy


def read_catalog():
    out = {}
    for line in open(CATALOG):
        if not line.startswith('MODULE|'):
            continue
        p = line.rstrip('\n').split('|')
        if len(p) < 31:
            continue
        sx, sy = (int(v) for v in p[4].split(','))
        out[p[1]] = dict(type=p[2], restrict=p[3], w=sx, h=sy, area=max(1, sx * sy),
                         cost=float(p[5]), mass=float(p[6]), hp=float(p[7]),
                         power=float(p[8]), thrust=float(p[9]),
                         flow=float(p[10]), store=float(p[11]),
                         shield=float(p[12]), dps=float(p[24]), rng=float(p[25]),
                         fire=float(p[26]) or 0.1,
                         powerfire=float(p[27]), ord=float(p[28]),
                         tags=[t.lower() for t in p[29].split('+') if t])
    return out


def tech_parents(techs):
    """Who has to be researched before each technology - the tree walked backwards.

    The era file records the tree as forward edges: 117 technologies carry `leads` naming their
    successors, while `needs` is a free-text note on five entries ("mining ops"), so walking
    `needs` as if it were a prerequisite list finds almost nothing. A technology's real parents are
    the technologies whose `leads` name it, plus any `needs` entry that happens to be a real tech.
    """
    parents = {name: [] for name in techs}
    for name, t in techs.items():
        for child in (t.get('leads') or []):
            if child in parents and name not in parents[child]:
                parents[child].append(name)
        for p in (t.get('needs') or []):
            if p in parents and p not in parents[name]:
                parents[name].append(p)
    return parents


def tech_closure(name, techs, parents=None):
    """Every technology that has to be researched before `name`, `name` included."""
    parents = parents if parents is not None else tech_parents(techs)
    seen, stack = set(), [name]
    while stack:
        n = stack.pop()
        if n in seen or n not in techs:
            continue
        seen.add(n)
        stack.extend(parents.get(n) or [])
    return seen


def tech_totals(techs):
    """Research points from the root, not one technology's own price (owner, 2026-11-27:
    "calculate the cost from the root not individual techs").

    Each technology is paid once and its parents must be bought first, so reaching one costs the sum
    of its whole parent closure. Pricing a module by the single technology that lists it understates
    every deep chain - `Battleships` reads 3,500 but sits behind `Cruisers` at 1,200 - and a design
    that spreads over several branches pays the union of their closures, which is the number that
    makes wide tech expensive.
    """
    parents = tech_parents(techs)
    return {name: sum(float(techs[n].get('cost') or 0.0)
                      for n in tech_closure(name, techs, parents))
            for name in techs}


def design_research(techs, gates, hulls, hull, counts):
    """Research points one design asks for, charged from the root.

    The union of the prerequisite closures of every module it carries plus its hull, each
    technology paid once. That is what makes a wide spread across branches expensive: ten modules
    on one chain cost that chain, ten modules on ten chains cost all ten. Summing per-module prices
    would charge the shared trunk ten times over and still understate the deep branches.
    """
    need = set((hulls.get(hull) or {}).get('techs') or [])
    for u in counts:
        need |= set(gates.get(u) or [])
    parents = tech_parents(techs)
    seen = set()
    for t in need:
        seen |= tech_closure(t, techs, parents)
    return sum(float(techs[t].get('cost') or 0.0) for t in seen)


def read_era(path):
    """Research cost and secrecy per module, and the tech that unlocks each hull.

    Research cost is the cumulative cost of the module's technology chain from the root, which is
    what an empire actually spends; the module's own build cost is not research. A module no
    technology lists has no research path at all - it is not free, and `check` prints those.
    """
    d = json.load(open(path))
    techs = d['techs']
    totals = tech_totals(techs)
    cost, secret, gates = {}, {}, {}
    for uid, m in d['module_layer']['modules'].items():
        gates[uid] = [t for t in (m.get('techs') or []) if t in techs]
    # Gating is read from the technology side too, because a technology can unlock a module the
    # module's own entry does not name.
    for name, t in techs.items():
        for uid in (t.get('modules') or []):
            gates.setdefault(uid, [])
            if name not in gates[uid]:
                gates[uid].append(name)
    for uid, ts in gates.items():
        secret[uid] = any(techs[t].get('secret') for t in ts)
        # Cheapest path to the module: the technology that lists it with the smallest root cost.
        cost[uid] = min((totals[t] for t in ts), default=None)
    hulls = {n: dict(h, unlock=None, techs=[]) for n, h in d['hulls'].items()}
    for name, t in techs.items():
        for h in (t.get('hulls') or []):
            n = h.get('name')
            if n in hulls:
                hulls[n]['techs'].append(name)
                cur = hulls[n]['unlock']
                hulls[n]['unlock'] = totals[name] if cur is None else min(cur, totals[name])
    for h in hulls.values():
        # A hull no technology lists is not buildable: Player.CanBuildShip needs the hull tech in
        # UnlockedHullsDict and nothing grants it. Calling that "free at the start" is how
        # Terran/Caravan and the spaced duplicate 'Heavy Gunboat' / 'Light Carrier' files got into
        # the pool - three hulls no empire can field.
        h['gated'] = h['unlock'] is not None
        if h['unlock'] is None:
            h['unlock'] = 0.0
    return d, cost, secret, gates, hulls


def family(cat, uid):
    tags = set(cat[uid]['tags'])
    if 'pd' in tags:
        return 'pd'
    if 'beam' in tags:
        return 'beam'
    if tags & {'missile', 'torpedo', 'guided'}:
        return 'guided'
    for f in ('plasma', 'energy', 'kinetic', 'explosive'):
        if f in tags:
            return f
    return 'other'


def legal(uid, cost, secret, limit, gates=None):
    # Owner, 2026-11-27: "everything must be unlockable for these runs." A module no technology
    # lists cannot be researched at any price, so no ceiling makes it legal. Reading "no tech lists
    # it" as "free from the start" is how QTCannon - the gun on 96 battleships that dealt zero - and
    # AncientReactorMed got into the pool, and the same reading once put three unbuildable hulls in.
    if secret.get(uid):
        return False
    if gates is not None and not gates.get(uid):
        return False
    return cost.get(uid) is None or cost[uid] <= limit


def era_modules(cost, secret, limit, cat, gates=None):
    out = []
    for uid in cat:
        if legal(uid, cost, secret, limit, gates):
            out.append(uid)
    return out


def era_hulls(hulls, limit, race, roles=ROLES):
    """Every hull of this race whose role can fight and whose hull tech the race can research.

    A hull no technology unlocks is out: Player.CanBuildShip needs the hull tech in
    UnlockedHullsDict, so Caravan ("Military Transport") and the spaced duplicate files are ships
    no empire fields. Freighters, stations, platforms and fighters stay out too - nothing in this
    harness scores them (a hangar fighter never launches, see PrepareHarness). When two hull files
    share a visible name the researchable copy wins: the spaced 'Heavy Gunboat' and 'Light Carrier'
    sort first alphabetically, which is why the pool had been flying the orphans."""
    seen, out = set(), []
    for name, h in sorted(hulls.items(), key=lambda kv: (not kv[1].get('gated'), kv[0])):
        if h.get('style') != race or h.get('role') not in roles:
            continue
        if not h.get('gated') or h['unlock'] > limit:
            continue
        key = h.get('visible', name)
        if key in seen:
            continue
        seen.add(key)
        out.append(h)
    return out


def pick(cat, mods, pred, key, n=4):
    """The n best modules satisfying pred, by key descending: first choice, then fallbacks
    for a hull whose slots cannot take the biggest one."""
    return sorted((u for u in mods if pred(u)), key=lambda u: -key(u))[:n]


def best_armour(cat, mods):
    return pick(cat, mods, lambda u: cat[u]['type'] == 'Armor' and cat[u]['area'] <= 4,
                lambda u: cat[u]['hp'] / cat[u]['area'], 3)


def best_shield(cat, mods):
    return pick(cat, mods, lambda u: cat[u]['type'] == 'Shield' and cat[u]['area'] <= 4,
                lambda u: cat[u]['shield'], 3)


def ordnance_capacity():
    """OrdinanceCapacity per module, in ordnance units. The catalogue stops at
    OrdinanceRequiredToFire and does not carry it, so read the module xmls once."""
    out = {}
    root = os.path.join(ROOT, 'game/Content/ShipModules')
    for dirpath, _, files in os.walk(root):
        for f in files:
            if not f.endswith('.xml'):
                continue
            uid, cap = None, 0.0
            try:
                for line in open(os.path.join(dirpath, f), encoding='utf-8-sig', errors='ignore'):
                    s = line.strip()
                    m = re.match(r'<UID>\s*([^<]+?)\s*</UID>', s)
                    if m:
                        uid = m.group(1)
                    m = re.match(r'<OrdinanceCapacity>\s*([\d.]+)\s*</OrdinanceCapacity>', s)
                    if m:
                        cap = float(m.group(1))
            except OSError:
                continue
            if uid and cap > 0:
                out[uid] = cap
    return out


def best_plant(cat, mods):
    """Generators, best power per cell first. A transmitter or a solar cell is not a generator
    and neither can pay for a shot."""
    cands = [u for u in mods if cat[u]['type'] == 'PowerPlant'
             and cat[u]['flow'] >= MIN_PLANT_FLOW and cat[u]['store'] > 0]
    return sorted(cands, key=lambda u: (-cat[u]['flow'] / cat[u]['area'], -cat[u]['flow']))


def gun_load(cat, weapon, count):
    """(power/s sustained, cost of one shot, ordnance/s) for a battery of this gun."""
    w = cat[weapon]
    delay = max(w['fire'], 0.1)
    return (count * (w['powerfire'] / delay + w['power']),
            w['powerfire'],
            count * w['ord'] / delay)


def power_plan(cat, plants, draw, salvo, other):
    """The plant that carries this battery and the ship's own draw in the fewest cells.
    `draw` is continuous fire, `salvo` the cost of the most expensive single shot, `other` the
    engines and shields. Sized on flow for the rule and on the store for one shot, because a
    shot bigger than the store can never be paid for."""
    flow_need = (draw + other) * POWER_HEADROOM
    best = None
    for u in plants:
        p = cat[u]
        if p['flow'] <= 0 or p['store'] <= 0:
            continue
        n = max(1, math.ceil(flow_need / p['flow']))
        if salvo > 0:
            n = max(n, math.ceil(salvo * SHOT_HEADROOM / p['store']))
        key = (n * p['area'], -p['flow'])
        if best is None or key < best[0]:
            best = (key, u, n)
    return (best[1], best[2]) if best else (None, 0)


def best_engine(cat, mods):
    # WarpEngine_* are typed Engine as well but carry no thrust, so a ship that only got one
    # of those has zero STL speed and never closes on an enemy. Ask for thrust, not the type.
    return pick(cat, mods, lambda u: cat[u]['type'] == 'Engine' and cat[u]['thrust'] > 0,
                lambda u: cat[u]['thrust'], 4)


def best_warp(cat, mods):
    # A warp *inhibitor* also has 'warp' in its name and is not a drive, so match the name
    # prefix 'WarpEngine_'. Largest first, smallest last: a hull that cannot take a 4x4 can
    # still usually take a 1x1, and a ship with no drive is not a legal design.
    return pick(cat, mods, lambda u: u.startswith('WarpEngine_'), lambda u: cat[u]['area'], 4)


def smallest(cat, mods, pred, n=2):
    """The n smallest modules satisfying pred. The best-of picks are 3x3/4x4 at the full tree, and a
    42-cell corvette has no free 4x4 block: without these, Hunter cannot fit a thruster at all."""
    return sorted((u for u in mods if pred(u)), key=lambda u: cat[u]['area'])[:n]


def bill(cat, cells, weapon, armour, shield, plants, engine, warp, locker, locker_cap):
    """A shopping list shaped to the hull and to the power rule: drives and plants first, then a
    battery the hull can actually power and feed for the whole fight, plating as the filler.

    The battery is walked down from the share the hull could arm, because ammo is the real cost:
    a BigCannon spends 34 ordnance a shot every 15 s, so 360 s of fire is 816 per gun - 6.3
    lockers of 130 beside a gun that is itself 24 cells. Sizing the battery first is what made
    nine-gun battleships that ran dry, and - with a transmitter for a plant - never charged.
    """
    wa = cat[weapon]['area']
    # A corvette has 22 external cells, so a 28% gun battery is more guns than it has mounts:
    # lean on small hulls or the weapons are the first thing mkdesign has to skip.
    share = 0.14 if cells < 120 else 0.28
    engines = max(1, round(cells / 90))
    shield_n = max(1, int(cells * 0.10 / cat[shield]['area'])) if shield else 0
    other = cat[engine]['power'] * engines + (cat[warp]['power'] if warp else 0)
    if shield:
        other += cat[shield]['power'] * shield_n
    for guns in range(max(1, int(cells * share / wa)), 0, -1):
        draw, salvo, ord_rate = gun_load(cat, weapon, guns)
        plant, n = power_plan(cat, plants, draw, salvo, other)
        if plant is None:
            continue
        lockers = 0
        if ord_rate > 0:
            if not locker_cap:
                continue
            lockers = math.ceil(ord_rate * AMMO_SECONDS / locker_cap)
        out = [['Cockpit', 1]] + ([[warp, 1]] if warp else []) + \
              [[plant, n], [engine, engines], [weapon, guns]]
        if lockers:
            out.append([locker, lockers])
        if shield:
            out.append([shield, shield_n])
        used = sum(cat[u]['area'] * c for u, c in out)
        if used + 12 <= cells:        # conduits and a plate belt need what is left
            out.append([armour, max(1, int((cells - used) * 0.9 / cat[armour]['area']))])
            return out
    return None


def slug(name):
    return name.replace('/', '-').replace(' ', '-')


def build_one(tag, hull, fam, defence, stance, cfg, mods, cat, carrier_only=False):
    """Write one design through mkdesign, walking the family's candidates until one packs.
    mkdesign does the geometry; this only decides what goes in the ship."""
    name = f"{tag.upper()} {hull['visible']} {fam} {defence} {stance}"
    path = os.path.join(POOLS, tag, slug(name) + '.json')
    design = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes', name + '.design')
    # Engine outside warp: a hull can always take a 1x1 thruster even when the biggest one
    # will not fit, and the design is only accepted once one of them actually packed. On a small
    # hull the order is reversed - smallest drive and smallest gun first - because at the full
    # tree every best-fit module is a 3x3/4x4 and a 42-cell corvette cannot hold one beside a
    # reactor, which is how Hunter failed every family until this was ordered per hull size.
    cells = hull['cells']
    small = cells < 120

    def fit(us):
        """Small hulls: only 1x1/1x2 modules, smallest first. A 42-cell corvette cannot hold a
        4x4 gun and a 2x2 drive at once, which is how Hunter failed every family at the full tree
        even though the same hull packed fine at era 1."""
        if small:
            us = [u for u in us if cat[u]['area'] <= 2] or us
            return list(reversed(us))
        return list(us)

    guns = fit(cfg['weapons'][fam])
    engines = fit(cfg['engine'])
    # A hangar fighter needs no FTL drive, and on a 12-cell hull the 1x1 warp costs a cell and a
    # module slot a gun or a plate wants, so a carrier-only design is built without one.
    warps = [None] if carrier_only else fit(cfg['warp'])
    # Plants are not chosen by `fit`: a 2x2 plant is area 4, which that filter would drop from a
    # corvette and leave it with nothing to power a gun. 4x4 is the ceiling on a small hull.
    plants = [u for u in cfg['plants'] if cat[u]['area'] <= (4 if small else 16)]
    armours = fit(cfg['armour'])
    shields = fit(cfg['shield']) if defence == 'shield' else [None]
    # One kit per node, the largest the hull can hold, then walk the guns. Trying every
    # reactor x armour x shield x engine x warp x gun tuple spawned thousands of mkdesign runs for a
    # single node and the pool never finished; the geometry only really varies with the gun.
    combos = [(a, s, e, w) for a in armours for s in shields
              for e in engines for w in warps]
    area = lambda c: sum(cat[u]['area'] for u in c if u and u in cat)
    combos.sort(key=area)
    kit = next((c for c in combos if area(c) + 3 <= cells), combos[0])
    armour, shield, engine, warp = kit
    for weapon in guns:
        boards = bill(cat, cells, weapon, armour, shield, plants, engine, warp,
                      cfg['locker'], cfg['locker_cap'])
        if boards is None:
            continue
        spec = dict(hull=hull['name'], role=hull['role'], style=hull['style'],
                    combatState=stance, name=name, modules=boards, strict=False,
                    era=tag, family=fam, defence=defence, stance=stance,
                    carrierOnly=carrier_only)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        json.dump(spec, open(path, 'w'), indent=2)
        for stale in (design, design + '.meta'):
            if os.path.exists(stale):
                os.unlink(stale)
        r = subprocess.run([sys.executable, os.path.join(TOOLS, 'mkdesign.py'), path],
                           capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(design):
            continue
        uids = [l.split('=', 1)[1].split(';') for l in open(design, encoding='utf-8-sig')
                if l.startswith('ModuleUIDs=')][0]
        uids = [u.strip() for u in uids]
        if not any(cat.get(u, {}).get('dps') for u in uids):
            continue
        # The written ship has to pay its own bills, not the shopping list's: mkdesign may drop
        # a module that will not pack, and a design that packed fewer plants than the plan is a
        # design that never fires. Recompute from the placement lines.
        counts = design_counts(design)
        flow, store, draw, salvo, ord_rate = design_power(cat, counts)
        if flow < draw * POWER_HEADROOM:
            continue        # cannot keep the battery firing for the fight
        if salvo > 0 and store < salvo * SHOT_HEADROOM:
            continue        # one shot costs more than the store: the gun can never fire
        if ord_rate > 0 and ord_ammo(cfg['caps'], counts) < ord_rate * AMMO_SECONDS:
            continue        # runs dry before 3x the average fight
        if not carrier_only and not any(u.startswith('WarpEngine_') for u in uids):
            continue          # packed the guns but no drive: try a smaller warp engine. A hangar
                              # fighter is allowed to be warp-less, so the check is skipped there.
        if not any(cat.get(u, {}).get('thrust') for u in uids):
            continue          # two drives and no thruster: zero speed, try the next engine
        return dict(name=name, hull=hull['name'], role=hull['role'], family=fam,
                    defence=defence, stance=stance, weapon=weapon, warp=warp, engine=engine,
                    design=design), None
    # Nothing packed, so the last attempt on disk is an unarmed ship: leave no design behind.
    for stale in (design, design + '.meta'):
        if os.path.exists(stale):
            os.unlink(stale)
    return None, f'{hull["visible"]}/{fam}/{defence}: no legal weapon would pack'


def era_config(cost, secret, limit, cat, gates=None):
    mods = era_modules(cost, secret, limit, cat, gates)

    def guns(f, area=None):
        return [u for u in mods
                if cat[u]['dps'] > 0 and 'O' in cat[u]['restrict']
                and cat[u]['type'] in ('Turret', 'MainGun', 'MissileLauncher', 'Weapon')
                and family(cat, u) == f
                and (area is None or cat[u]['area'] <= area)]

    weapons = {}
    for f in FAMILIES:
        fam_guns = guns(f)
        # A family whose every mount falls short of MIN_RANGE is dropped rather than shipped as a
        # node that never fires. That is plasma at every era - a single 1,000-range thrower that
        # measured 0 in 12 of 12 flights at the old 24,000 start. The start is now ~1,000 units, so
        # this is a pool choice kept for comparability, not a finding about the weapon any more.
        if not any(cat[u]['rng'] >= MIN_RANGE for u in fam_guns):
            continue
        # Reach first, then damage; then the 2x2 mounts, because a corvette has two outward
        # cells and a pool of nothing but 3x3 turrets cannot arm it at all. Short-range mounts
        # stay as fallbacks: a hull that can only take one of those still closes and fights.
        cands = sorted(fam_guns, key=lambda u: (cat[u]['rng'] >= MIN_RANGE, cat[u]['dps']),
                       reverse=True)
        small = [u for u in cands if cat[u]['area'] <= 2]
        weapons[f] = cands[:12] + [u for u in small if u not in cands[:12]]
    # Lists, not single picks: the best module at the full tree is a 3x3 or 4x4, and a 42-cell
    # corvette cannot hold a reactor, a drive and a warp engine of that size beside a gun. build_one
    # walks these from the fit matching the hull.
    def mix(big, small):
        return list(dict.fromkeys(big + small))

    # The biggest locker is what ammo is counted in; ranking lockers by PowerStoreMax (all zero)
    # picked one at random, which is how a ship could be planned for 130 per locker and built
    # with the 40-unit small one.
    caps = ordnance_capacity()
    lockers = [u for u in mods if 'ordnance' in u.lower() and cat[u]['type'] == 'Storage']
    locker = max(lockers, key=lambda u: caps.get(u, 0)) if lockers else 'OrdnanceLockerSmall'

    cfg = dict(weapons=weapons,
               armour=mix(best_armour(cat, mods) or ['Armor'],
                          smallest(cat, mods, lambda u: cat[u]['type'] == 'Armor')),
               shield=mix(best_shield(cat, mods) or ['Shield'],
                          smallest(cat, mods, lambda u: cat[u]['type'] == 'Shield')),
               # Plants are picked per hull in `bill`, because the cheapest plant for a battery
               # is a function of the battery, not of the hull.
               plants=best_plant(cat, mods) or [u for u in mods
                                                if cat[u]['type'] == 'PowerPlant'],
               engine=mix(best_engine(cat, mods) or ['Engine'],
                          smallest(cat, mods, lambda u: cat[u]['type'] == 'Engine'
                                  and cat[u]['thrust'] > 0)),
               warp=mix(best_warp(cat, mods) or ['WarpEngine_1x1'],
                        smallest(cat, mods, lambda u: u.startswith('WarpEngine_'))),
               locker=locker, locker_cap=caps.get(locker, 0), caps=caps,
               modules=mods)
    return cfg


def cmd_list(args):
    cat = read_catalog()
    d, cost, secret, gates, hulls = read_era(ERA)
    race = d['race']['ship_type']
    sec = sorted(u for u, v in secret.items() if v)
    print(f"race {d['race']['name']} (ship_type {race}), {len(cost)} modules, "
          f"{len(sec)} behind a secret tech: {', '.join(sec[:8])}{'...' if len(sec) > 8 else ''}")
    print(f"{'era':<5}{'limit':>7}{'modules':>9}{'weapons':>9}{'families':>10}{'hulls':>7}  hulls")
    for tag, limit in BANDS:
        cfg = era_config(cost, secret, limit, cat, gates)
        hs = era_hulls(hulls, limit, race)
        print(f'{tag:<5}{limit:>7.0f}{len(cfg["modules"]):>9}'
              f'{sum(len(v) for v in cfg["weapons"].values()):>9}'
              f'{len(cfg["weapons"]):>10}{len(hs):>7}  '
              + ', '.join(h['visible'] for h in hs))
        for f, cands in cfg['weapons'].items():
            print(f'      {f:<10} {", ".join(cands)}')
    return 0


def cmd_build(args):
    cat = read_catalog()
    d, cost, secret, gates, hulls = read_era(ERA)
    race = d['race']['ship_type']
    if args.limit is not None:
        # A cost ceiling without a band: era 1 is 1,830 points, but the same flag builds any
        # other cut (e2 4,400, e3 5,140, e4 6,390, e5 10,140) without restoring the band table.
        eras = [(args.tag or f'lim{int(args.limit)}', args.limit)]
    else:
        eras = BANDS if args.era == 'all' else [b for b in BANDS if b[0] == args.era]
    if not eras:
        raise SystemExit(f'unknown era {args.era!r}')
    total = 0
    for tag, limit in eras:
        cfg = era_config(cost, secret, limit, cat, gates)
        roles = FIGHTER_ROLES if args.fighters else ROLES
        tag = 'fighters' if args.fighters else tag
        hs = era_hulls(hulls, limit, race, roles)
        built, fails = [], []
        for hull in hs:
            for fam in cfg['weapons']:
                for defence in DEFENCES:
                    for stance in STANCES:
                        node, err = build_one('FIGHTER' if args.fighters else tag, hull, fam,
                                              defence, stance, cfg, cfg['modules'], cat,
                                              carrier_only=args.fighters)
                        (built if node else fails).append(node or err)
        side = os.path.join(DATA, f'pool-{tag}.json')
        json.dump(dict(era=tag, limit=limit, race=race, stances=list(STANCES),
                       hulls=[h['name'] for h in hs],
                       families=list(cfg['weapons']), nodes=built, failed=fails),
                  open(side, 'w'), indent=2)
        names = [n['name'] for n in built]
        spec = os.path.join(DATA, f'arena-{tag}-pool.txt')
        with open(spec, 'w') as f:
            for a in names:
                for b in names:
                    if a == b:
                        continue
                    for _ in range(args.reps):
                        f.write(f'{a}|{b}|{tag}\n')
        n = len(names)
        flights = n * (n - 1) * args.reps
        print(f'{tag} (limit {limit:.0f}): {n} nodes, {len(fails)} failed, '
              f'{flights:,} flights -> {spec}')
        for e in fails:
            print('   ! ' + e)
        total += n
    print(f'{total} nodes across {len(eras)} era(s)')
    return 0


def design_counts(path):
    """Module UIDs with how many were placed: power is paid per module, not per type."""
    uids, counts = [], {}
    for raw in open(path, encoding='utf-8-sig'):
        s = raw.strip()
        if s.startswith('ModuleUIDs='):
            uids = [u.strip() for u in s.split('=', 1)[1].split(';') if u.strip()]
        elif s and s[0].isdigit() and ';' in s:
            try:
                idx = int(s.split(';')[1])
            except (IndexError, ValueError):
                continue
            if idx < len(uids):
                counts[uids[idx]] = counts.get(uids[idx], 0) + 1
    return counts


def design_power(cat, counts):
    """(flow, store, sustained draw, cost of one shot, ordnance/s) for a built ship."""
    flow = store = draw = salvo = ord_rate = 0.0
    for uid, n in counts.items():
        m = cat.get(uid)
        if not m:
            continue
        flow += m['flow'] * n
        store += m['store'] * n
        draw += m['power'] * n
        if m['dps']:
            delay = max(m['fire'], 0.1)
            draw += m['powerfire'] * n / delay
            salvo = max(salvo, m['powerfire'])
            ord_rate += m['ord'] * n / delay
    return flow, store, draw, salvo, ord_rate


def ord_ammo(caps, counts):
    """Ordnance the ship carries, at each locker's own capacity. Lockers are storage, so every
    placed copy counts; the big and small locker hold different amounts."""
    return sum(n * caps.get(u, 0.0) for u, n in counts.items())


def parse_design(path):
    hull, uids = None, []
    for raw in open(path, encoding='utf-8-sig'):
        line = raw.strip()
        if line.startswith('Hull='):
            hull = line.split('=', 1)[1].strip()
        elif line.startswith('ModuleUIDs='):
            uids = [u.strip() for u in line.split('=', 1)[1].split(';') if u.strip()]
    return hull, uids


def cmd_check(args):
    """Re-read every built design and prove it is human, unlocked and free of secrets.
    A pool that merely packed is not a pool an era can field."""
    cat = read_catalog()
    d, cost, secret, gates, hulls = read_era(ERA)
    race = d['race']['ship_type']
    bad = 0
    print(f"{'era':<5}{'nodes':>6}{'flights':>10}{'raw GB':>8}{'disk GB':>8}"
          f"{'secret':>8}{'off-era':>8}{'no gun':>7}{'no thr':>7}"
          f"{'no pow':>7}{'no shot':>8}{'dry':>5}")
    caps = ordnance_capacity()
    for tag, limit in BANDS:
        tag = 'fighters' if args.fighters else tag
        path = os.path.join(DATA, f'pool-{tag}.json')
        if not os.path.exists(path):
            continue
        p = json.load(open(path))
        allowed = {h['name'] for h in era_hulls(
            hulls, limit, race, FIGHTER_ROLES if args.fighters else ROLES)}
        sec = off = nogun = nothrust = nopow = noshot = dry = 0
        points = []
        for n in p['nodes']:
            hull, uids = parse_design(n['design'])
            if hull not in allowed:
                print(f'  ! {n["name"]}: hull {hull} is not a legal human hull at {limit:.0f}')
                off += 1
            for u in uids:
                if secret.get(u):
                    print(f'  ! {n["name"]}: {u} sits behind a secret technology')
                    sec += 1
                elif not legal(u, cost, secret, limit, gates):
                    why = ('is unlocked by no technology' if not gates.get(u)
                           else f'needs {cost.get(u):.0f} > {limit:.0f}')
                    print(f'  ! {n["name"]}: {u} {why}')
                    off += 1
            if not any(cat.get(u, {}).get('dps') for u in uids):
                print(f'  ! {n["name"]}: no weapon packed')
                nogun += 1
            if not any(cat.get(u, {}).get('thrust') for u in uids):
                print(f'  ! {n["name"]}: no thruster packed, the ship cannot close on anything')
                nothrust += 1
            counts = design_counts(n['design'])
            flow, store, draw, salvo, ord_rate = design_power(cat, counts)
            if flow < draw * POWER_HEADROOM:
                print(f'  ! {n["name"]}: {flow:.0f} power/s against a {draw:.0f}/s draw')
                nopow += 1
            if salvo > 0 and store < salvo * SHOT_HEADROOM:
                print(f'  ! {n["name"]}: stores {store:.0f}, one shot costs {salvo:.0f}')
                noshot += 1
            if ord_rate > 0 and ord_ammo(caps, counts) < ord_rate * AMMO_SECONDS:
                print(f'  ! {n["name"]}: {ord_rate * AMMO_SECONDS:.0f} ordnance needed for 3x the fight')
                dry += 1
            points.append(design_research(d['techs'], gates, hulls, hull, counts))
        spec = os.path.join(DATA, f'arena-{tag}-pool.txt')
        flights = sum(1 for _ in open(spec)) if os.path.exists(spec) else 0
        bad += sec + off + nogun + nothrust + nopow + noshot + dry
        # Bytes per flight measured 2026-11-27 at the 10 s approach range, 120 s cap, one install:
        # 936,232 apparent (json + both csv), and 11,070 once tarred and zstd -3'd as a chunk. The old
        # 283,796 raw figure came from the 24,000 start and a shorter cap. btrfs zstd:1 gave only 4%
        # on these files, so the disk column is explicit compression, not the mount option.
        print(f'{tag:<5}{len(p["nodes"]):>6}{flights:>10,}{flights * 936232 / 1e9:>8.1f}'
              f'{flights * 11070 / 1e9:>8.1f}{sec:>8}{off:>8}{nogun:>7}{nothrust:>7}'
              f'{nopow:>7}{noshot:>8}{dry:>5}')
        if points:
            points.sort()
            print(f'      research points per design, from the root: median '
                  f'{points[len(points) // 2]:,.0f}, max {points[-1]:,.0f}')
    return 0 if not bad else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['list', 'build', 'check'])
    ap.add_argument('--era', default='all')
    ap.add_argument('--reps', type=int, default=20)
    ap.add_argument('--fighters', action='store_true',
                    help='build the single-seat fighter pool instead: IsCarrierOnly, warp optional')
    ap.add_argument('--limit', type=float, default=None,
                    help='research-point ceiling, e.g. 1830 for era 1; tags the pool with --tag')
    ap.add_argument('--tag', default=None, help='pool tag when --limit is given, e.g. e1')
    args = ap.parse_args()
    return {'list': cmd_list, 'build': cmd_build, 'check': cmd_check}[args.cmd](args)


if __name__ == '__main__':
    sys.exit(main())
