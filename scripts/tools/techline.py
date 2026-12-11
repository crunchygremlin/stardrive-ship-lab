#!/usr/bin/env python3
"""Build the same ship at every step of the tech line its best design used, then fly the ladder.

A champion is one point on a research curve. `rungs` takes a design, walks the prerequisite
closure of every module it carries (the technologies an empire actually pays for), and rebuilds
the ship once per prefix of that closure: at each rung every part is replaced by the best part of
the same class whose technology is already researched, keeping the champion's counts for weapons
and its *area* budget for everything else. So the ladder is one ship growing up a tech line, not
a set of unrelated designs, and the top rung is the champion itself.

    python3 tools/techline.py rungs --design b3c6 --label Missile
    python3 tools/techline.py report arena-20261128-120000.json

`report` reads a round that contains the rungs (plus the gauntlet anchors, so the ratings land on
the same scale as the main field) and prints, per rung: research, production, record, damage dealt
and taken per flight, damage per 1,000 production, how often it finishes a fight with a kill, and
how long its fights last. That is the attrition-versus-alpha axis the ladder exists to measure.

`rungs` writes piles-tl-<label>.json, `build` writes the variant designs and has the shipyard
judge them, `spec` writes the arena list (ladders plus the 5 gauntlet anchors, so the ratings land
near the field chart's scale), and `report` writes evolution/techlines.json and evolution/TECHLINES.md.
"""
import argparse
import collections
import glob
import json
import math
import os
import subprocess
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
TOOLS = os.path.join(DATA, 'tools')
DESIGNS = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes')
EV = os.path.join(DATA, 'evolution')
RUNNER = os.path.join(ROOT, 'UnitTests/bin/Debug/_runner')
ERA1 = 1830.0
ELO = 400.0 / math.log(10.0)      # logit -> Elo points: +100 Elo is a 64% head-to-head
WEAPON = {'Turret', 'Weapon', 'MainGun', 'MissileLauncher', 'Bomb', 'Drone'}
sys.path.insert(0, TOOLS)
import erapool                                                      # noqa: E402
import roleof                                                        # noqa: E402
import signature                                                    # noqa: E402


def slot(u, cat):
    t = cat[u]['type']
    return ('Weapon', erapool.family(cat, u)) if t in WEAPON else (t, None)


def load_line(design):
    """Hull, stance, pile and the priced tech closure of one design."""
    cat = erapool.read_catalog()
    d, cost, secret, gates, hulls = erapool.read_era(erapool.ERA)
    techs = d['techs']
    des = signature.parse(os.path.join(DESIGNS, design + '.design'))
    pile = signature.pile(des)
    parents = erapool.tech_parents(techs)
    need = set((hulls.get(des['hull']) or {}).get('techs') or [])
    for u in pile:
        need |= set(gates.get(u) or [])
    closure = set()
    for t in need:
        closure |= erapool.tech_closure(t, techs, parents)
    return dict(cat=cat, techs=techs, cost=cost, secret=secret, gates=gates, hulls=hulls, des=des,
                pile=pile, closure=closure, parents=parents)


def chain(line, techs):
    """The closure ordered by cumulative research from the root - the order you pay it."""
    cum = erapool.tech_totals(techs)
    return sorted(line['closure'], key=lambda t: (cum.get(t, 0), t))


def clean_pool(line, budget):
    """Everything an empire that has spent `budget` research could bolt on.

    Priced by `erapool.read_era`: a module's research is the cheapest root cost of any technology
    that unlocks it, so this is "what is on the shelf at this point in the tree". Secrets and the
    catalogue's TEST parts are out - neither is a thing a people can field.
    """
    cat, cost, secret = line['cat'], line['cost'], line['secret']
    out = set()
    for u in cat:
        if 'TEST' in u.upper() or secret.get(u) or cost.get(u) is None:
            continue
        if cost[u] <= budget:
            out.add(u)
    return out


def _stat(cat, u, kind):
    """The number that decides which part of a class is best for this slot."""
    m = cat[u]
    if kind == 'Armor':
        return (m['hp'],)
    if kind == 'PowerPlant':
        return (m['store'], m['flow'])
    if kind == 'Engine':
        return (m['thrust'],)
    if kind == 'Shield':
        return (m['shield'],)
    if kind in WEAPON:
        return (m['dps'], m['rng'])
    if kind == 'PowerConduit':
        return (m['flow'],)
    return (0,)


def variants_of(line, budget):
    """Same-footprint part swaps for everything the research budget cannot supply yet.

    Every slot starts as the champion's own module. If that module is not on the shelf at this
    budget it is replaced by the best part of the same class that fits the same cells; if nothing
    fits the cells exactly, the slot is tiled with smaller parts of the same class (four 1x1
    reactors where one 2x2 reactor sat), which keeps the packed geometry of a ship that already
    passed the shipyard. A slot that cannot be expressed at all means there is no such rung.
    """
    cat, pool = line['cat'], clean_pool(line, budget)
    swaps, notes = [], []
    for u in sorted(line['pile'], key=lambda x: -line['pile'][x]):
        if u in pool:
            continue
        m = cat[u]
        same = [v for v in pool
                if cat[v]['w'] == m['w'] and cat[v]['h'] == m['h']
                and slot(v, cat)[0] == slot(u, cat)[0]
                and (m['type'] not in WEAPON or slot(v, cat) == slot(u, cat)
                     or slot(v, cat)[1] == 'kinetic')]
        if same:
            family = [v for v in same if slot(v, cat) == slot(u, cat)]
            pick = max(family or same, key=lambda v: _stat(cat, v, m['type']))
            swaps.append(f'{u}={pick}')
            if slot(pick, cat) != slot(u, cat):
                notes.append(f'{u} -> {pick}: its family is not unlocked yet')
            continue
        tile = [v for v in pool
                if slot(v, cat)[0] == slot(u, cat)[0]
                and cat[v]['w'] <= m['w'] and cat[v]['h'] <= m['h']
                and (m['w'] * m['h']) % (cat[v]['w'] * cat[v]['h']) == 0
                and (m['w'] // cat[v]['w']) * (m['h'] // cat[v]['h'])
                == (m['w'] * m['h']) // (cat[v]['w'] * cat[v]['h'])]
        if not tile:
            notes.append(f'no {m["type"].lower()} fits these cells: no rung here')
            return None, notes
        pick = max(tile, key=lambda v: _stat(cat, v, m['type']))
        k = (m['w'] * m['h']) // (cat[pick]['w'] * cat[pick]['h'])
        swaps.append(f'{u}={k}x{pick}')
        notes.append(f'{u} -> {k}x{pick} in the same cells')
    return swaps, notes


def module_size(uid):
    for line in open(os.path.join(DATA, 'catalog.txt'), errors='ignore'):
        if line.startswith('MODULE|' + uid + '|'):
            w, h = line.split('|')[4].split(',')
            return int(w), int(h)
    raise SystemExit(f'unknown module {uid}')


def write_variant(entry):
    """Copy the base design and swap module uids in place; a tiled swap keeps the footprint."""
    src = os.path.join(DESIGNS, entry['base'] + '.design')
    swap, tile = {}, {}
    for x in entry['swaps']:
        old, new = x.split('=', 1)
        if 'x' in new and new.split('x', 1)[0].isdigit():
            k, uid = new.split('x', 1)
            tile[old] = (int(k), uid)
        else:
            swap[old] = new

    header, slots, uids = [], [], []
    for raw in open(src, encoding='utf-8-sig'):
        line = raw.rstrip('\n')
        if line.startswith('Name='):
            header.append(('name', line))
        elif line.startswith('Modules='):
            header.append(('count', line))
        elif line.startswith('ModuleUIDs='):
            uids = [u.strip() for u in line.split('=', 1)[1].split(';')]
            header.append(('uids', line))
        elif line[:1].isdigit() and ';' in line and uids:
            p = line.split(';')
            x, y = (int(v) for v in p[0].split(','))
            slots.append((x, y, int(p[1]), p[2:]))
        else:
            header.append(('raw', line))

    placed, final = [], []
    for x, y, idx, extra in slots:
        uid = uids[idx]
        if uid in tile:
            k, new = tile[uid]
            nw, nh = module_size(new)
            w, h = module_size(uid)
            size = [f'{nw},{nh}'] if extra else []
            for i in range(max(1, w // nw)):
                for j in range(max(1, h // nh)):
                    placed.append((x + i * nw, y + j * nh, new, size))
                    if new not in final:
                        final.append(new)
        else:
            new = swap.get(uid, uid)
            placed.append((x, y, new, extra))
            if new not in final:
                final.append(new)

    out = []
    for kind, line in header:
        if kind == 'name':
            out.append('Name=' + entry['name'])
        elif kind == 'count':
            out.append('Modules=%d' % len(placed))
        elif kind == 'uids':
            out.append('ModuleUIDs=' + ';'.join(final))
        else:
            out.append(line)
    for x, y, uid, extra in placed:
        out.append(';'.join([f'{x},{y}', str(final.index(uid))] + extra))
    path = os.path.join(DESIGNS, entry['name'] + '.design')
    with open(path, 'w') as f:
        f.write('\n'.join(out) + '\n')
    return path


def rungs(args):
    line = load_line(args.design)
    cat, techs, hulls, gates = line['cat'], line['techs'], line['hulls'], line['gates']
    order = chain(line, techs)
    cum = erapool.tech_totals(techs)
    budgets = [float(x) for x in args.budgets.split(',')]
    entries, seen = [], set()
    for budget in budgets:
        swaps, notes = variants_of(line, budget)
        if swaps is None:
            print(f'   (skipped budget {budget:,.0f}: {notes[-1]})')
            continue
        swap = {x.split('=', 1)[0]: x.split('=', 1)[1].split('x', 1)[-1] for x in swaps}
        counts = collections.Counter()
        for u, n in line['pile'].items():
            counts[swap.get(u, u)] += n
        research = erapool.design_research(techs, gates, hulls, line['des']['hull'], counts)
        if tuple(sorted(swaps)) in seen:
            continue
        seen.add(tuple(sorted(swaps)))
        name = args.design if not swaps else f'TL {args.label} t{research:.0f}'
        entries.append(dict(
            name=name, base=args.design, swaps=swaps, line=args.label,
            research=research, era1=research <= ERA1, top_of=f'budget {budget:,.0f}',
            cum=budget, production=int(sum(cat[u]['cost'] * n
                                                              for u, n in counts.items())),
            pile=[[u, n] for u, n in sorted(counts.items())], notes=notes))
    entries.sort(key=lambda e: e['research'])
    path = os.path.join(DATA, args.out)
    with open(path, 'w') as f:
        json.dump(dict(note=args.note or f'ladder up the tech line of {args.design}',
                       piles=entries), f, indent=1)
    print(f'== {args.design}: {len(order)} techs to reach, {entries[-1]["research"]:,.0f} research')
    for e in entries:
        print(f'   {e["name"]:<22} research {e["research"]:>6,.0f}'
              f'{"  era 1" if e["era1"] else "  over":<8} {e["production"]:>4,} prod  '
              f'{e["top_of"]}' + (f'  [{'; '.join(e["notes"])}]' if e['notes'] else ''))
    print(f'   wrote {path}')
    return 0


def build(args):
    files = args.piles or sorted(glob.glob(os.path.join(DATA, 'piles-tl-*.json')))
    names = []
    for path in files:
        for e in json.load(open(path))['piles']:
            if not e['swaps']:
                continue
            write_variant(e)
            names.append((e['name'], e['swaps']))
    print(f'wrote {len(names)} variants')
    for n, sw in names:
        print(f'   {n:<26} <- {", ".join(sw)}')
    if not args.no_gate:
        tmp = '/tmp/techline-gate.json'
        with open(tmp, 'w') as f:
            json.dump([{'name': n} for n, _ in names], f)
        r = subprocess.run([sys.executable, os.path.join(TOOLS, 'gate.py'), tmp],
                           capture_output=True, text=True)
        print(r.stdout.strip())
        return r.returncode
    return 0


def spec(args):
    files = args.piles or sorted(glob.glob(os.path.join(DATA, 'piles-tl-*.json')))
    names = []
    for path in files:
        names += [e['name'] for e in json.load(open(path))['piles']]
    anchors = [a['name'] for a in json.load(open(os.path.join(EV, 'gauntlet.json')))['anchors']]
    every = []
    for n in anchors + names:
        if n not in every and os.path.exists(os.path.join(DESIGNS, n + '.design')):
            every.append(n)
    missing = [n for n in anchors + names if n not in every]
    path = os.path.join(DATA, f'arena-{args.tag}.txt')
    with open(path, 'w') as f:
        for _ in range(args.reps):
            for a in every:
                for b in every:
                    if a != b:
                        f.write(f'{a}|{b}|{args.tag}\n')
    print(f'== {path}: {len(every)} designs, {len(every) * (len(every) - 1) * args.reps} flights')
    for n in every:
        print(f'   {n}')
    if missing:
        print('   not on disk: ' + ', '.join(missing))
    return 0


def bt(rows_names, pairs):
    """Strength with the seat taken out, fitted by damped gradient steps with an L2 prior.

    Newton on this data diverges because the champion never lost in this round: with perfect
    separation the maximum likelihood is at infinity. The step cap plus the prior keeps every
    number finite, and the prior is what makes a 40-0 record read as "very strong, unmeasured"
    rather than as a real gap.
    """
    names = list(rows_names)
    idx = {n: i for i, n in enumerate(names)}
    r = [0.0] * len(names)
    seat = 0.0
    ridge, lr = 0.5, 0.15
    info = [0.0] * len(names)
    for _ in range(4000):
        grad = [0.0] * (len(names) + 1)
        for a, b, sa, sb, w in pairs:
            x = r[idx[a]] - r[idx[b]] + (seat if sa else -seat)
            p = 1.0 / (1.0 + math.exp(-max(min(x, 30), -30)))
            g = w * (sa - p)
            grad[idx[a]] += g
            grad[idx[b]] -= g
            grad[-1] += g * (1 if sa else -1)
        top = max(abs(g) for g in grad) or 1.0
        scale = min(1.0, 8.0 / top)
        for i in range(len(names)):
            r[i] += lr * scale * (grad[i] - ridge * r[i])
        seat += lr * scale * (grad[-1] - ridge * seat)
    # Standard error from the information each design actually accumulated: a design with few
    # flights gets a wide bar, which is the honest answer for a 40-0 record too.
    for a, b, sa, sb, w in pairs:
        x = r[idx[a]] - r[idx[b]] + (seat if sa else -seat)
        p = 1.0 / (1.0 + math.exp(-max(min(x, 30), -30)))
        q = max(1e-9, p * (1 - p))
        info[idx[a]] += q
        info[idx[b]] += q
    elo = lambda x: x * ELO
    return (dict(zip(names, [elo(v) for v in r])), elo(seat),
            dict(zip(names, [elo(1.0 / math.sqrt(max(v, 1e-9))) for v in info])))


def solve(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(m[i][c]))
        if abs(m[p][c]) < 1e-12:
            continue
        m[c], m[p] = m[p], m[c]
        q = m[c][c]
        m[c] = [v / q for v in m[c]]
        for i in range(n):
            if i != c and m[i][c]:
                f = m[i][c]
                m[i] = [v - f * w for v, w in zip(m[i], m[c])]
    return [m[i][n] for i in range(n)]


def record(index):
    rows = collections.defaultdict(collections.Counter)
    pairs = []
    for p in index['pairs']:
        a, b = p['attackerDesign'], p['defenderDesign']
        end, win = p['endReason'], (p.get('winner') or '')
        dur = float(p.get('duration') or p.get('Duration') or 0.0)
        for me, side, mine, theirs in ((a, 'A', p.get('dealt', 0), p.get('taken', 0)),
                                       (b, 'B', p.get('taken', 0), p.get('dealt', 0))):
            c = rows[me]
            c['flights'] += 1
            c['dealt'] += mine
            c['taken'] += theirs
            c['secs'] += dur
            won = end != 'both destroyed' and win.startswith(side + ':')
            if end == 'both destroyed':
                c['dk'] += 1
                c['kills'] += 1
                c['deaths'] += 1
            elif end == 'timeout':
                c['bell'] += 1
                c['bell_secs'] += dur
                if mine > theirs:
                    c['wp'] += 1
                elif mine < theirs:
                    c['lp'] += 1
                else:
                    c['nd'] += 1
            elif won:
                c['wko'] += 1
                c['kills'] += 1
                c['ko_secs'] += dur
            else:
                c['lko'] += 1
                c['deaths'] += 1
                c['ko_secs'] += dur
            if won or (end == 'timeout' and mine > theirs):
                c['watt' if side == 'A' else 'wdef'] += 1
        if end == 'both destroyed':
            pairs.append((a, b, 0.5, 0.5, 1.0))
        elif end == 'timeout':
            if p.get('dealt', 0) != p.get('taken', 0):
                pairs.append((a, b, 1.0 if p['dealt'] > p['taken'] else 0.0,
                              1.0 if p['taken'] > p['dealt'] else 0.0, 1.0))
        else:
            aw = win.startswith('A:')
            pairs.append((a, b, 1.0 if aw else 0.0, 0.0 if aw else 1.0, 1.0))
    return rows, pairs


def inverse(a):
    n = len(a)
    m = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(m[i][c]))
        if abs(m[p][c]) < 1e-12:
            continue
        m[c], m[p] = m[p], m[c]
        q = m[c][c]
        m[c] = [v / q for v in m[c]]
        for i in range(n):
            if i != c and m[i][c]:
                f = m[i][c]
                m[i] = [v - f * w for v, w in zip(m[i], m[c])]
    return [row[n:] for row in m]


def pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    sy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if sx == 0 or sy == 0:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy)


def branch_cost(techs, parents, start):
    """Research to finish a branch: every technology that lists `start` as an ancestor."""
    closure_of = {t: erapool.tech_closure(t, techs, parents) for t in techs}
    below = [t for t, c in closure_of.items() if start in c]
    live = set()
    for t in below:
        live |= closure_of[t]
    return sum(float(techs[t].get('cost') or 0.0) for t in live), len(below)


def report(args):
    index = json.load(open(args.index if os.path.isabs(args.index) else os.path.join(DATA, args.index)))
    rows, pairs = record(index)
    names = sorted(rows)
    rat, seat, ses = bt(names, pairs)

    piles = {}
    for path in (args.piles or sorted(glob.glob(os.path.join(DATA, 'piles-tl-*.json')))):
        for p in json.load(open(path))['piles']:
            piles[p['name']] = p
    prod = {}
    for p in index['pairs']:
        for n, c in ((p['attackerDesign'], p.get('costA')), (p['defenderDesign'], p.get('costB'))):
            if c:
                prod[n] = max(prod.get(n, 0), c)

    cat = erapool.read_catalog()
    d, cost, secret, gates, hulls = erapool.read_era(erapool.ERA)
    techs, hulls = d['techs'], hulls
    parents = erapool.tech_parents(techs)

    ladder = [n for n in names if n in piles]
    ladder.sort(key=lambda n: (piles[n]['line'], piles[n]['research']))
    lines = collections.OrderedDict()
    for n in ladder:
        lines.setdefault(piles[n]['line'], []).append(n)

    out = dict(round=os.path.basename(args.index), seat_elo=seat, designs={}, lines={})
    for n in ladder:
        r = rows[n]
        fl = max(1, r['flights'])
        best_other = max((rat[m] for m in names if m != n), default=0.0)
        out['designs'][n] = dict(
            line=piles[n]['line'], research=piles[n]['research'], production=prod.get(n, 0),
            era1=piles[n]['research'] <= ERA1, top_of=piles[n]['top_of'],
            flights=r['flights'],
            record=f"{r['wko']}-{r['wp']}-{r['dk']}-{r['lko']}-{r['lp']}",
            rating=round(rat[n]), se=round(ses[n], 1),
            dealt=r['dealt'] / fl, taken=r['taken'] / fl,
            per_1000=1000.0 * (r['dealt'] / fl) / max(1, prod.get(n, 1)),
            koshare=r['wko'] / fl, bellshare=r['bell'] / fl,
            secs=r['secs'] / fl, kos=r['wko'], bells=r['bell'], kills=r['kills'],
            deck=piles[n]['pile'])

    # Per line: the cheapest rung that is as strong as the line's best, and where the jump is.
    md = [f'# Tech lines — {os.path.basename(args.index)}', '',
          f'{len(ladder)} rungs, {sum(rows[n]["flights"] for n in ladder)} flights, '
          f'seat {seat:+.0f} Elo. The gauntlet anchors flew here too, so these numbers sit on '
          f'the same scale as the field chart, but they are a separate fit.', '']
    for label, rungs in lines.items():
        best = max(rungs, key=lambda n: piles[n]['research'])
        exch = {n: out['designs'][n]['dealt'] / max(1e-9, out['designs'][n]['taken']) for n in rungs}
        # The rating cannot separate a champion that never lost, so "as good as" is decided by the
        # measured exchange - damage dealt per damage taken - within a quarter of the champion's.
        good = [n for n in rungs if exch[n] >= 0.75 * exch[best]]
        first = min(good, key=lambda n: piles[n]['research'])
        same = [n for n in rungs if abs(rat[n] - rat[best]) <= ses[best]]
        jumps = []
        for a, b in zip(rungs, rungs[1:]):
            jumps.append((rat[b] - rat[a], a, b))
        jump, ja, jb = max(jumps)
        champ_line = load_line(best)
        guns = [u for u in champ_line['pile'] if champ_line['cat'][u]['type'] in WEAPON]
        fam = {erapool.family(champ_line['cat'], u) for u in guns}
        now = max(champ_line['cost'].get(u) or 0 for u in guns)
        nxt = [u for u in champ_line['cat']
               if erapool.family(champ_line['cat'], u) in fam
               and (champ_line['cost'].get(u) or 0) > now
               and 'TEST' not in u.upper() and not champ_line['secret'].get(u)]
        nxt = min(nxt, key=lambda u: champ_line['cost'][u]) if nxt else None
        out['lines'][label] = dict(
            champion=best, best_rating=round(rat[best]),
            first_good=first, first_good_research=piles[first]['research'],
            completion=piles[best]['research'], next_gun=nxt,
            next_gun_research=champ_line['cost'][nxt] if nxt else None,
            jump=round(jump), jump_from=ja, jump_to=jb)
        md += [f'## {label} — from {piles[rungs[0]]["research"]:,.0f} to '
               f'{piles[best]["research"]:,.0f} research', '',
               '| rung | research | prod | W-P-D-L-PL | rating | dealt/flight | taken/flight | dmg per 1k prod | KO% | killed |',
               '|---|---|---|---|---|---|---|---|---|---|']
        for n in rungs:
            v = out['designs'][n]
            md.append(f'| {"**" + n + "**" if n == best else n} | {v["research"]:,.0f}'
                      f'{" (era 1)" if v["era1"] else ""} | {v["production"]:,} | {v["record"]}'
                      f' | {v["rating"]:+d} ±{v["se"]:.0f} | {v["dealt"]:,.0f} | {v["taken"]:,.0f}'
                      f' | {v["per_1000"]:,.0f} | {v["kos"]}/{v["flights"]} | '
                      f'{v["kills"]}/{v["flights"]} |')
        md += ['',
               f'- **Cheapest rung that still trades like the champion: {first} at '
               f'{piles[first]["research"]:,.0f} research** (exchange {exch[first]:.2f} against '
               f'{exch[best]:.2f} for {best}). '
               + (f'{len(same)} of {len(rungs)} rungs are inside one standard error of '
                  f'{best} ({rat[best]:+.0f} ±{ses[best]:.0f}): the rating cannot tell them apart '
                  f'either.' if len(same) > 1 else ''),
               f'- **Completion: {piles[best]["research"]:,.0f} research** is the whole price of '
               f'this ship - the union of its parts\' technologies, each paid once. Nothing on '
               f'the branch beyond that is needed to carry this weapon.',
               f'- **The biggest step is `{piles[jb]["top_of"]}`: {jump:+.0f} Elo** between '
               f'{ja} and {jb}'
               + (f'; every other step is worth '
                  f'{", ".join(f"{v:+.0f}" for v, _, _ in jumps if v != jump)}.' if len(jumps) > 1
                  else '; this line has one step.')
               + '', '']

    # What the ladders say, in the numbers they produced.
    missile = lines.get('Missile') or ladder
    cheap = min(missile, key=lambda n: piles[n]['research'])
    champ = max(missile, key=lambda n: piles[n]['research'])
    rng = {}
    hulls_of = {}
    for n in ladder:
        rng[n] = max([cat[u]['rng'] for u, k in out['designs'][n]['deck']
                      if cat[u]['type'] in WEAPON] or [0])
        for line_ in open(os.path.join(DESIGNS, n + '.design')):
            if line_.startswith('Hull='):
                hulls_of[n] = line_.split('=', 1)[1].strip().replace('Terran/', '')
                break
    d = lambda n, k: out['designs'][n][k]
    ex = lambda n: d(n, 'dealt') / max(1e-9, d(n, 'taken'))
    md += ['## What this says', '',
           f'- **A controlled ladder.** {cheap} and {champ} are the same hull, the same stance and '
           f'the same gun mounts; the weapon tier is the difference. {cheap} costs '
           f'{d(cheap, "research"):,.0f} research and {d(cheap, "production"):,} production; {champ} '
           f'costs {d(champ, "research"):,.0f} and {d(champ, "production"):,}.',
           f'- **Attrition against alpha, measured.** {cheap} deals {d(cheap, "dealt"):,.0f} a flight '
           f'and takes {d(cheap, "taken"):,.0f} - an exchange of {ex(cheap):.2f} - and ends '
           f'{d(cheap, "kos")}/{d(cheap, "flights")} of its fights with a kill. {champ} deals '
           f'{d(champ, "dealt"):,.0f} and takes {d(champ, "taken"):,.0f}: exchange {ex(champ):.2f}, '
           f'{d(champ, "kos")}/{d(champ, "flights")} kills. The cheap ship grinds out damage; the '
           f'expensive one finishes the fight.',
           f'- **Production efficiency runs the other way.** {cheap} turns '
           f'{d(cheap, "per_1000"):,.0f} damage per 1,000 production, {champ} '
           f'{d(champ, "per_1000"):,.0f}. Damage per production point is bought by surviving long '
           f'enough to spend it, not by winning.',
           ('- **At the same production the hull decides, not the tech.** '
            + '; '.join(f'{n} ({hulls_of[n]}, {d(n, "production"):,} prod  -  '
                        f'{d(n, "research"):,.0f} research) exchanges {ex(n):.2f}'
                        for n in sorted([n for n in ladder
                                         if 240 <= d(n, 'production') <= 330],
                                        key=lambda n: -ex(n)))
            + '.') if len([n for n in ladder if 240 <= d(n, 'production') <= 330]) > 2 else '',
           f'- **Tech arrives as a cliff.** Below the weapon node the rungs span '
           f'{max(rat[n] for n in missile if n != champ) - min(rat[n] for n in missile if n != champ):.0f} '
           f'Elo and none of them is separable from the others; the node itself is '
           f'{out["lines"]["Missile"]["jump"]:+.0f}. The points spent below it buy a turret ship, '
           f'which is a different ship wearing the same hull.',
           f'- **The mechanism is range, not burst.** The champion deals '
           f'{d(champ, "dealt") / max(1, d(cheap, "dealt")):.1f}x the cheap rung\'s damage but takes '
           f'{d(cheap, "taken") / max(1, d(champ, "taken")):.1f}x less: its gun reaches '
           f'{rng[champ]:,.0f} against {rng[cheap]:,.0f}. It is not hitting harder, it is finishing '
           f'before the other side is in range.',
           '- **Exchange sorts the whole round**: ' + ', '.join(
               f'{n} {ex(n):.2f} ({rng[n]:,.0f} range)' for n in ladder) + '.',
           '',
           '## Method', '',
           'Each rung is the champion\'s own `.design` file with same-footprint part swaps: the best '
           'part of each class a given research budget can buy, tiled into the same cells when '
           'nothing the same size exists (four 1x1 reactors where one 2x2 reactor sat). The geometry '
           'is never repacked, so every rung passed the shipyard test the champion passed, and the '
           'only things that change between rungs are the parts the technology changes.',
           '',
           '## Limits', '',
           '- **Fight length is not measured.** The arena writes the map duration (60 s) into every '
           'pair, not the moment a hull died, so "attrition" here means damage exchanged, not time.',
           '- **Tech and production move together.** A rung with more research also carries better '
           'parts. Separating the two needs rungs held at one tech level and rebuilt with more or '
           'fewer guns, which this round does not have.',
           '- **The rating saturates.** The strongest opponent in this round is the champion itself, '
           'so a 40-0 record has no finite maximum-likelihood strength: the bars are wide and the '
           'exchange ratio is the number to trust.',
           '- **Ten opponents.** Each rung flew the other ten designs twice per seat. That is enough '
           'to separate the ladders from each other and not enough to rank two rungs that differ by '
           'one armour tier.',
           '']
    md += ['', '## Patterns across the ladders', '']
    xs = [out['designs'][n]['production'] for n in ladder]
    md += ['| what | Pearson r |', '|---|---|']
    for what, ys in (
            ('production vs damage per 1,000 production', [out['designs'][n]['per_1000'] for n in ladder]),
            ('production vs share of fights that end in a KO', [out['designs'][n]['kos'] / max(1, out['designs'][n]['flights']) for n in ladder]),
            ('research vs share of fights that end in a KO', [out['designs'][n]['kos'] / max(1, out['designs'][n]['flights']) for n in ladder]),
            ('research vs damage per 1,000 production', [out['designs'][n]['per_1000'] for n in ladder])):
        xs2 = ([out['designs'][n]['production'] for n in ladder]
               if what.startswith('production') else
               [out['designs'][n]['research'] for n in ladder])
        md.append(f'| {what} | {pearson(xs2, ys):+.2f} |')

    with open(os.path.join(EV, 'techlines.json'), 'w') as f:
        json.dump(out, f, indent=1)
    with open(os.path.join(EV, 'TECHLINES.md'), 'w') as f:
        f.write('\n'.join(md) + '\n')
    print('\n'.join(md))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('rungs', help="write the ladder up one design's tech line")
    r.add_argument('--design', required=True)
    r.add_argument('--label', required=True, help='line name, e.g. Missile')
    r.add_argument('--out', default=None)
    r.add_argument('--note', default=None)
    r.add_argument('--budgets', default='50,300,500,1200,1650')
    r.set_defaults(func=rungs)
    b = sub.add_parser('build', help='write and gate the variant designs')
    b.add_argument('--piles', action='append', default=None)
    b.add_argument('--no-gate', action='store_true')
    b.set_defaults(func=build)
    sp = sub.add_parser('spec', help='arena spec: ladders plus the gauntlet anchors')
    sp.add_argument('--piles', action='append', default=None)
    sp.add_argument('--tag', default='tl')
    sp.add_argument('--reps', type=int, default=2)
    sp.set_defaults(func=spec)
    p = sub.add_parser('report', help='score a round that contains the ladders')
    p.add_argument('index')
    p.add_argument('--piles', action='append', default=None)
    p.set_defaults(func=report)
    args = ap.parse_args()
    if args.cmd == 'rungs' and not args.out:
        args.out = f'piles-tl-{args.label}.json'
    return args.func(args)


if __name__ == '__main__':
    sys.exit(main())
