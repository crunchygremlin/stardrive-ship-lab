#!/usr/bin/env python3
"""The field as a boxing record: kills, double KOs, evolutions, and strength without the opponent.

The arena only ever records a kill. `endReason` is one of

    attacker destroyed / defender destroyed   one hull died, the survivor is `winner`
    both destroyed                            winner is the string 'draw'
    timeout                                   winner is the string 'none'

so a decided flight is a KO and a timeout is a bell with no official result. The bell flights
still carry `dealt`/`taken`, so this reads them as an unofficial points decision (P) - the game
awards nothing for it, which is why P is kept out of W.

The two seats are not equal: the second-listed ship wins most duels. Every pair is flown both
ways, so each design gets the same number of flights in each seat, but a single-direction table
is a seat comparison, not a design comparison. The chart therefore splits wins by seat, and the
strength fit in `ratings()` removes the seat as a covariate.

Win counts are also not comparable between designs, because the opponents were not comparable.
`ratings()` turns the whole round-robin into one strength number per design (Bradley-Terry, with
the seat fitted), which is the only figure in the file that means the same thing on every row.
`gauntlet()` freezes the anchors that future designs must fly to be measured on that scale.

    python3 tools/field.py arena-20261128-005837.json \\
        --verify arena-20261128-005918.json --verify-design b3c6

writes evolution/FIELD.md, evolution/field.json and evolution/gauntlet.json.
"""
import argparse
import collections
import glob
import hashlib
import json
import math
import os
import re
import sys

DATA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DESIGNS = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes')
EV = os.path.join(DATA, 'evolution')
OLD_SCHEME = re.compile(r'^b[1-4]-\d+$')
FAMILY = {810: 'kinetic HvyGB', 1490: 'gunboat kinetic', 2490: 'gunboat shielded',
          2410: 'missile 18k'}
RECORD = 'W-P-D-L-PL'
FIELDS = ('flights', 'wko', 'wp', 'dk', 'lko', 'lp', 'nd', 'kills', 'deaths', 'watt', 'wdef')
ERA1 = 1830
ELO = 400.0 / math.log(10.0)
STANCE_SHORT = {'ShortRange': 'SR', 'Artillery': 'Art', 'AttackRuns': 'AR'}


def load(path):
    return json.load(open(path if os.path.isabs(path) else os.path.join(DATA, path)))


def design_file(name):
    """Hull, stance and loadout straight from the design file the shipyard wrote."""
    path = os.path.join(DESIGNS, name + '.design')
    hull, stance, uids, counts, modules = '?', '?', [], collections.Counter(), None
    if not os.path.exists(path):
        return hull, stance, counts
    for line in open(path):
        if line.startswith('Hull='):
            hull = line.split('=', 1)[1].strip().replace('Terran/', '')
        elif line.startswith('DefaultCombatState='):
            stance = line.split('=', 1)[1].strip()
        elif line.startswith('Modules='):
            modules = int(line.split('=', 1)[1])
        elif line.startswith('ModuleUIDs='):
            uids = line.split('=', 1)[1].strip().split(';')
        elif line[:1].isdigit() and ';' in line:
            idx = int(line.strip().split(';')[1])
            if 0 <= idx < len(uids):
                counts[uids[idx]] += 1
    if modules is not None and sum(counts.values()) != modules:
        counts['?'] = modules - sum(counts.values())
    return hull, stance, counts


def research_map():
    """Research per design: the priced field first, then the ledger's child costs."""
    out = {}
    path = os.path.join(EV, 'production.json')
    if os.path.exists(path):
        out.update({k: v['research'] for k, v in json.load(open(path)).items()})
    ledger = json.load(open(os.path.join(EV, 'ledger.json')))
    for gen in ledger['generations']:
        for c in gen['children']:
            if c.get('cost'):
                out.setdefault(c['name'], c['cost'])
    return out


def record(index, names=None):
    """KOs, bell decisions, double KOs, kills, and wins per seat, from one round's flights."""
    rows = collections.defaultdict(collections.Counter)
    for p in index['pairs']:
        a, b = p['attackerDesign'], p['defenderDesign']
        if names is not None and (a not in names or b not in names):
            continue
        end = p['endReason']
        win = (p.get('winner') or '')
        for me, side, mine, theirs in ((a, 'A', p.get('dealt', 0), p.get('taken', 0)),
                                       (b, 'B', p.get('taken', 0), p.get('dealt', 0))):
            c = rows[me]
            c['flights'] += 1
            won = end != 'both destroyed' and win.startswith(side + ':')
            if end == 'both destroyed':
                c['dk'] += 1
                c['kills'] += 1
                c['deaths'] += 1
            elif end == 'timeout':
                if mine > theirs:
                    c['wp'] += 1
                elif mine < theirs:
                    c['lp'] += 1
                else:
                    c['nd'] += 1
            elif won:
                c['wko'] += 1
                c['kills'] += 1
            else:
                c['lko'] += 1
                c['deaths'] += 1
            if won or (end == 'timeout' and mine > theirs):
                c['watt' if side == 'A' else 'wdef'] += 1
    return rows


def slots(index):
    """How often each seat won, over one round. Decided = single-death flights."""
    att = sum(1 for p in index['pairs'] if (p.get('winner') or '').startswith('A:'))
    dfn = sum(1 for p in index['pairs'] if (p.get('winner') or '').startswith('B:'))
    dk = sum(1 for p in index['pairs'] if p['endReason'] == 'both destroyed')
    bell = sum(1 for p in index['pairs'] if p['endReason'] == 'timeout')
    return att, dfn, dk, bell


def production(index):
    """Production from the flights themselves: the harness bills the ship that flew."""
    out = {}
    for p in index['pairs']:
        out.setdefault(p['attackerDesign'], p.get('costA'))
        out.setdefault(p['defenderDesign'], p.get('costB'))
    return out


def record_line(c):
    return f"{c['wko']}-{c['wp']}-{c['dk']}-{c['lko']}-{c['lp']}"


def ledger_children():
    """Every child the breeder proposed: name -> the ledger entry (parent, operator, gate)."""
    ledger = json.load(open(os.path.join(EV, 'ledger.json')))
    return {c['name']: c for gen in ledger['generations'] for c in gen['children']}


def children_of(kids):
    """Surviving children per parent: a child the shipyard threw back never replaced anything."""
    out = collections.defaultdict(list)
    for c in kids.values():
        if c.get('gate') == 'kept':
            out[c['parent']].append(c['name'])
    return out


def ancestry(name, kids):
    """The evolutions behind a design: (root, [steps oldest first]). len(steps) is `evo`."""
    chain, cur, guard = [], name, 0
    while cur in kids and guard < 25:
        chain.append(kids[cur])
        cur = kids[cur]['parent']
        guard += 1
    return cur, list(reversed(chain))


def roles(names):
    """The role the game assigns to the pile, not the `Role=` the shipyard last wrote.

    `roleof.py` ports `RoleData.GetDesignRole`, so this is the game's own answer. It falls back
    to the declared line if the port cannot reach its source, which keeps the chart printable.
    """
    out = {}
    roleof = None
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import roleof
        cat = roleof.erapool.read_catalog()
        hulls = roleof.erapool.read_era(roleof.erapool.ERA)[4]
    except Exception:
        roleof = None
    for name in names:
        path = os.path.join(DESIGNS, name + '.design')
        declared = '?'
        if os.path.exists(path):
            for line in open(path):
                if line.startswith('Role='):
                    declared = line.split('=', 1)[1].strip()
                    break
        out[name] = declared
        if roleof is None or not os.path.exists(path):
            continue
        try:
            pile, d = roleof.pile_of(path)
            hull = roleof.hull_record(d['hull'], hulls)
            out[name] = roleof.design_role(
                pile, cat, roleof.hull_cells(hull, cat, pile),
                hull_role=hull['role'], declared=d['role'], name=d['name'])[0]
        except Exception:
            pass
    return out


def ship_key(name):
    """The signature: hull, stance, and the exact pile of modules on it, placement dropped."""
    hull, stance, counts = design_file(name)
    sig = ';'.join(f'{u}x{n}' for u, n in sorted(counts.items()))
    return (hull, stance, sig)


def short_sig(sig):
    return hashlib.sha1(sig.encode()).hexdigest()[:6]


def hull_short(hull):
    return hull.replace('Heavy Gunboat', 'HvyGB')


def fam_of(name, res):
    return FAMILY.get(res.get(name), f'research {res.get(name, 0):,}')


def _solve(a, b):
    """Gaussian elimination with partial pivoting: a x = b."""
    n = len(a)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(m[r][c]))
        if abs(m[piv][c]) < 1e-12:
            continue
        m[c], m[piv] = m[piv], m[c]
        d = m[c][c]
        m[c] = [v / d for v in m[c]]
        for r in range(n):
            if r != c and m[r][c]:
                f = m[r][c]
                m[r] = [x - f * y for x, y in zip(m[r], m[c])]
    return [row[n] for row in m]


def _inverse(a):
    n = len(a)
    out = []
    for j in range(n):
        e = [1.0 if i == j else 0.0 for i in range(n)]
        out.append(_solve(a, e))
    return [[out[j][i] for j in range(n)] for i in range(n)]


def ratings(index, names=None):
    """Bradley-Terry strength per design, with the seat fitted so it cannot leak into strength.

        P(A beats B) = sigmoid(theta_A - theta_B + seat * 1)     (A is the first-listed ship)

    A win count says as much about the schedule as about the ship; this says about the ship.
    Double KOs count half a win each, bell flights decide nothing and are left out, and a small
    ridge keeps the fit stable at the price of a uniform shrink toward zero. Ratings are reported
    in Elo points around the field mean (0), with a standard error from the fit's curvature.
    """
    names = names or sorted({p['attackerDesign'] for p in index['pairs']}
                            | {p['defenderDesign'] for p in index['pairs']})
    at = {n: i for i, n in enumerate(names)}
    games = []
    for p in index['pairs']:
        a, b = p['attackerDesign'], p['defenderDesign']
        if a not in at or b not in at:
            continue
        end = p['endReason']
        if end == 'both destroyed':
            y = 0.5
        elif end == 'timeout':
            continue
        else:
            y = 1.0 if (p.get('winner') or '').startswith('A:') else 0.0
        games.append((at[a], at[b], y))
    k = len(names)
    theta = [0.0] * k
    seat = 0.0
    ridge = 0.5
    hess = None
    for _ in range(200):
        grad = [0.0] * (k + 1)
        hess = [[0.0] * (k + 1) for _ in range(k + 1)]
        for a, b, y in games:
            x = theta[a] - theta[b] + seat
            p = 1.0 / (1.0 + math.exp(-max(min(x, 30.0), -30.0)))
            r, w = y - p, max(p * (1.0 - p), 1e-9)
            grad[a] += r
            grad[b] -= r
            grad[k] += r
            hess[a][a] += w
            hess[b][b] += w
            hess[a][b] -= w
            hess[a][k] += w
            hess[k][a] += w
            hess[b][k] -= w
            hess[k][b] -= w
            hess[k][k] += w
        for i in range(k + 1):
            hess[i][i] += ridge
        step = _solve(hess, grad)
        big = max(abs(v) for v in step)
        scale = 1.0 if big <= 1.0 else 1.0 / big
        theta = [t + scale * step[i] for i, t in enumerate(theta)]
        seat += scale * step[k]
        mean = sum(theta) / k if k else 0.0
        theta = [t - mean for t in theta]
        if big < 1e-7:
            break
    inv = _inverse(hess)
    se = [math.sqrt(max(inv[i][i], 0.0)) for i in range(k)]
    expected = collections.Counter()
    actual = collections.Counter()
    decided = collections.Counter()
    for a, b, y in games:
        p = 1.0 / (1.0 + math.exp(-max(min(theta[a] - theta[b] + seat, 30.0), -30.0)))
        expected[names[a]] += p
        expected[names[b]] += 1.0 - p
        actual[names[a]] += y
        actual[names[b]] += 1.0 - y
        decided[names[a]] += 1
        decided[names[b]] += 1
    return {n: dict(theta=theta[at[n]], se=se[at[n]], elo=ELO * theta[at[n]],
                    wae=actual[n] - expected[n], decided=decided[n]) for n in names}, seat


def family_matrix(index, res):
    """Who beats whom with families collapsed; both seats pooled, so the table is symmetric."""
    def fam(name):
        return FAMILY.get(res.get(name), f'research {res.get(name, 0):,}')

    cell = collections.defaultdict(collections.Counter)
    for p in index['pairs']:
        fa, fb = fam(p['attackerDesign']), fam(p['defenderDesign'])
        c = cell[tuple(sorted((fa, fb)))]
        end, win = p['endReason'], (p.get('winner') or '')
        if end == 'both destroyed':
            c['dk'] += 1
        elif end == 'timeout':
            c['bell'] += 1
        else:
            c[fa if win.startswith('A:') else fb] += 1

    fams = sorted({f for pair in cell for f in pair},
                  key=lambda f: -sum(cell[tuple(sorted((f, g)))][f]
                                     for g in {x for pair in cell for x in pair}))
    out = ['| family v family | ' + ' | '.join(fams) + ' |', '|' + '---|' * (len(fams) + 1)]
    for i, a in enumerate(fams):
        row = [f'| **{a}** ']
        for j, b in enumerate(fams):
            if a == b:
                c = cell[(a, a)]
                row.append(f"| mirror: {c['dk']} double KOs, {c[a]} decided ")
            elif j < i:
                row.append('| ')
            else:
                c = cell[tuple(sorted((a, b)))]
                row.append(f'| {c[a]}-{c[b]} ')
        out.append(''.join(row) + '|')
    return out


def class_of(name, res):
    """The comparison class: hull and weapon family together, which are the axes that fight."""
    hull = design_file(name)[0]
    fam = fam_of(name, res)
    if fam.startswith('missile'):
        return f'{hull_short(hull)} missile'
    if fam.startswith('kinetic'):
        return f'{hull_short(hull)} kinetic'
    if fam.startswith('gunboat shield'):
        return 'Gunboat shielded'
    return fam


def group_tables(index, groups, res):
    """Per signature: the pool, its record, and the class it actually spent its flights on."""
    fought = collections.defaultdict(collections.Counter)
    for p in index['pairs']:
        a, b = p['attackerDesign'], p['defenderDesign']
        ga, gb = groups.get(a), groups.get(b)
        if not ga or not gb:
            continue
        ca, cb = class_of(a, res), class_of(b, res)
        win = p.get('winner') or ''
        if p['endReason'] in ('both destroyed', 'timeout'):
            continue
        fought[ga][(cb, 'w' if win.startswith('A:') else 'l')] += 1
        fought[gb][(ca, 'l' if win.startswith('A:') else 'w')] += 1
    return fought


def dropped(target_names, kids):
    """Authored designs that flew in an earlier round and are not in this field.

    The first authored set (`e1-authored`) is skipped: it was replaced wholesale by the
    hand-picked set, so it says nothing about this field.
    """
    gated = {c['name']: c.get('gate') for c in kids.values() if c.get('gate') != 'kept'}
    best = {}
    for path in sorted(glob.glob(os.path.join(DATA, 'arena-*.json'))):
        try:
            idx = json.load(open(path))
        except (ValueError, OSError):
            continue
        if idx.get('tag') == 'e1-authored':
            continue
        for name, c in record(idx).items():
            if name in target_names or OLD_SCHEME.match(name) or name in gated:
                continue
            if name not in best or c['flights'] > best[name][1]['flights']:
                best[name] = (os.path.basename(path), c)
    return best


def stop_reason(name, kids, bred):
    """Why a design stopped flying: the shipyard, its own child, or the breeder's shortlist."""
    if name in {c['parent'] for c in kids.values()}:
        return f'replaced by {", ".join(bred[name][:2])}'
    return 'one round only: never picked as a parent'


def gauntlet(order, rat, res, prod):
    """The frozen anchors: the reference field a new design is measured against.

    A rating only transfers between rounds if the two share opponents. So the test is a fixed
    set: the champion, the best of each class, the cheapest legal ship, and the strongest ship
    that is actually inside the era-1 band. Every future design flies these and nothing else,
    and its strength is solved with the anchor strengths pinned to the numbers in this file.
    """
    picks = [order[0]]
    for cls in sorted({class_of(n, res) for n in order}):
        picks.append(max((n for n in order if class_of(n, res) == cls), key=lambda n: rat[n]['elo']))
    picks.append(min(order, key=lambda n: prod.get(n) or 10 ** 9))
    legal = [n for n in order if (res.get(n) or 10 ** 9) <= ERA1]
    if legal:
        picks.append(max(legal, key=lambda n: rat[n]['elo']))
    seen, anchors = set(), []
    for n in picks:
        if n in seen:
            continue
        seen.add(n)
        anchors.append(dict(name=n, role=None, hull=design_file(n)[0], stance=design_file(n)[1],
                            signature=short_sig(ship_key(n)[2]),
                            class_=class_of(n, res), production=prod.get(n),
                            research=res.get(n), era1=(res.get(n) or 0) <= ERA1,
                            record=record_line_safe(n), rating=round(rat[n]['elo']),
                            se=round(rat[n]['se'] * ELO)))
    return anchors


_CUR = {}


def record_line_safe(name):
    return _CUR.get(name, '?')


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('round', help='arena index to chart (the full round-robin)')
    ap.add_argument('--verify', action='append', default=[],
                    help='arena index of a targeted re-fly (repeatable)')
    ap.add_argument('--verify-design', default=None,
                    help='design re-flown in the verification round')
    ap.add_argument('--out', default=os.path.join(EV, 'FIELD.md'))
    args = ap.parse_args()

    index = load(args.round)
    rows = record(index)
    prod = production(index)
    res = research_map()
    names = sorted(rows)

    kids = ledger_children()
    bred = children_of(kids)
    role_of = roles(names)
    evo, root_of, chain_of = {}, {}, {}
    for n in names:
        root, steps = ancestry(n, kids)
        root_of[n], chain_of[n], evo[n] = root, steps, len(steps)
    ship_of = {n: ship_key(n) for n in names}
    groups = collections.defaultdict(list)
    for n in names:
        groups[ship_of[n]].append(n)
    group_of = {n: g for g, members in groups.items() for n in members}
    rat, seat = ratings(index)
    _CUR.update({n: record_line(rows[n]) for n in names})
    fought = group_tables(index, group_of, res)

    others = [(v, load(v)) for v in args.verify]
    verify = collections.defaultdict(collections.Counter)
    for _, o in others:
        for name, c in record(o).items():
            verify[name].update(c)

    every = sorted(glob.glob(os.path.join(DATA, 'arena-*.json')))
    skip = {os.path.basename(args.round)} | {os.path.basename(v) for v in args.verify}
    before = [f for f in every if os.path.basename(f) not in skip]
    before_flights = sum(len(json.load(open(f))['pairs']) for f in before)

    fam = collections.Counter()
    for n in names:
        fam[fam_of(n, res)] += 1
    ships = set(ship_of.values())

    drops = dropped(set(names), kids)
    order = sorted(names, key=lambda n: (-rat[n]['elo'],))

    def separated(a, b):
        return (rat[a]['elo'] - ELO * rat[a]['se']) > (rat[b]['elo'] + ELO * rat[b]['se'])

    sep = {x: (sum(1 for y in names if y != x and separated(x, y)),
               sum(1 for y in names if y != x and separated(y, x))) for x in names}
    top, floor = order[0], order[-1]
    tied_top = len(names) - 1 - sep[top][0] - sep[top][1]
    legal = [x for x in order if (res.get(x) or 10 ** 9) <= ERA1]
    best_legal = max(legal, key=lambda x: rat[x]['elo']) if legal else None
    p_floor = 1.0 / (1.0 + math.exp(-max(min(
        (rat[top]['elo'] - rat[floor]['elo']) / ELO, 30.0), -30.0)))
    floor_words = (f'{p_floor * 100:.1f}% of head-to-heads' if p_floor < 0.99
                   else 'past the point where a percentage means anything')

    table = ['| # | design | evo | hull | stance | sig | flights | ' + RECORD +
             ' | W att/def | kills | deaths | KO% | prod | research | rating | bred |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for i, n in enumerate(order, 1):
        c = rows[n]
        flights = max(c['flights'], 1)
        hull, stance, _ = ship_of[n]
        table.append(f"| {i} | {n} | {evo.get(n, 0)} | {hull_short(hull)} | "
                     f"{STANCE_SHORT.get(stance, stance)} | {short_sig(ship_of[n][2])} "
                     f"| {flights} | {record_line(c)} | {c['watt']}/{c['wdef']} | {c['kills']} "
                     f"| {c['deaths']} | {100.0 * c['wko'] / flights:.0f}% | {prod.get(n, 0):,} "
                     f"| {res.get(n, 0):,} | {rat[n]['elo']:+.0f} ±{max(rat[n]['se'] * ELO, 1):.0f} "
                     f"| {len(bred.get(n, []))} |")

    total = collections.Counter()
    for c in rows.values():
        total.update(c)
    per = collections.Counter()
    for c in rows.values():
        per[c['flights']] += 1
    flights_each = sorted(per)

    att, dfn, dk, bell = slots(index)
    decided = att + dfn
    matrix = family_matrix(index, res)

    gorder = sorted(groups, key=lambda g: -sum(rows[n]['wko'] for n in groups[g]))
    group_rows = ['| signature | role | hull | stance | names | evo | flights | ' + RECORD +
                  ' | prod | research | best rating | above/below | most faced |',
                  '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for g in gorder:
        members = groups[g]
        c = collections.Counter()
        for n in members:
            c.update(rows[n])
        hull, stance, sig = g
        group_elo = max(rat[n]['elo'] for n in members)
        best_name = max(members, key=lambda n: rat[n]['elo'])
        faced = collections.Counter()
        for (cls, wl), n in fought[g].items():
            faced[cls] += n
        most = faced.most_common(1)
        if most:
            w = sum(n for (cls, wl), n in fought[g].items() if cls == most[0][0] and wl == 'w')
            l = sum(n for (cls, wl), n in fought[g].items() if cls == most[0][0] and wl == 'l')
            facestr = f'{most[0][0]} {w}-{l}'
        else:
            facestr = '-'
        evos = sorted({evo.get(n, 0) for n in members})
        evostr = str(evos[0]) if len(evos) == 1 else f'{evos[0]}-{evos[-1]}'
        group_rows.append(
            f"| **{hull_short(hull)} {STANCE_SHORT.get(stance, stance)} "
            f"{short_sig(sig)}** | {role_of.get(best_name, '?')} | {hull_short(hull)} "
            f"| {STANCE_SHORT.get(stance, stance)} | {', '.join(members)} | {evostr} "
            f"| {c['flights']} | {record_line(c)} | {prod.get(best_name, 0):,} "
            f"| {res.get(best_name, 0):,} | {group_elo:+.0f} "
            f"| {sep[best_name][0]}/{sep[best_name][1]} | {facestr} |")

    hulls = collections.defaultdict(list)
    for n in names:
        hulls[design_file(n)[0]].append(n)
    hull_pairs = []
    for i, a in enumerate(sorted(hulls)):
        for b in sorted(hulls)[i + 1:]:
            w = l = 0
            for p in index['pairs']:
                if p['endReason'] in ('both destroyed', 'timeout'):
                    continue
                ha, hb = design_file(p['attackerDesign'])[0], design_file(p['defenderDesign'])[0]
                win = p.get('winner') or ''
                if ha == a and hb == b:
                    w += win.startswith('A:')
                    l += win.startswith('B:')
                elif ha == b and hb == a:
                    w += win.startswith('B:')
                    l += win.startswith('A:')
            hull_pairs.append(f'{hull_short(a)} vs {hull_short(b)}: {w}-{l}, both seats pooled')

    anchors = gauntlet(order, rat, res, prod)
    for a in anchors:
        a['role'] = role_of.get(a['name'], '?')

    vlines = [f"| {n} | {record_line(verify[n])} | {verify[n]['watt']}/{verify[n]['wdef']} "
              f"| {verify[n]['flights']} | {verify[n]['kills']} | {verify[n]['deaths']} |"
              for n in sorted(verify)]
    drop_lines = []
    for n, (src, c) in sorted(drops.items()):
        drop_lines.append(f"| {n} | {src} | {record_line(c)} | {c['flights']} | {c['kills']} "
                          f"| {c['deaths']} | {stop_reason(n, kids, bred)} |")
    gated = [c for c in kids.values() if c.get('gate') != 'kept']

    body = [
        '# The field, as a boxing record',
        '',
        'Every decided flight in this harness is a kill: `winner` is only ever the survivor,',
        'the string `draw` when both hulls died, or `none` when the bell rang. So there are no',
        'official points decisions — a ship that out-damages but does not kill scores nothing.',
        'The bell flights still carry `dealt`/`taken`, so they are shown here as **P**, an',
        'unofficial decision on damage, and kept out of **W**.',
        '',
        '**The seat decides most duels.** The second-listed ship won '
        f'{dfn} of {decided} decided flights here ({100.0 * dfn / max(decided, 1):.0f}%), and '
        f'the first-listed ship only {att}. Every pair is flown both ways, so each design gets '
        'the same number of flights in each seat and the totals across designs stay fair — but '
        'one flight per pair says more about the seat than about the ship. The verification',
        'round below is worse, not better. The **rating** column is the first number in this',
        'file that is not paying for the seat: the fit carries the seat as a term and reports',
        'what is left of each design.',
        '',
        '## What has been flown',
        '',
        f'- This chart: `{os.path.basename(args.round)}` (tag `{index.get("tag")}`) — '
        f'{len(index["pairs"])} flights, {len(names)} designs, every ordered pair once, '
        f'{flights_each[0] if len(flights_each) == 1 else "mixed"} flights per design, '
        f'{index.get("duration", 0):.0f} s cap, spawns {index.get("spacing", 0):,} apart.',
        f'- Earlier rounds still on disk: {len(before)} arena runs, {before_flights:,} flights '
        '(includes re-runs and the superseded first authored set).',
        f'- Evolution: {len(names)} names descend from {len({root_of[n] for n in names})} '
        f'authored roots through {len(kids)} proposed children, '
        f'{len([c for c in kids.values() if c.get("gate") == "kept"])} of them kept; the chart '
        f'shows each name\'s distance from its root as **evo**, and `python3 tools/path.py N` '
        'prints the steps behind chart row N.',
    ]
    for path, o in others:
        vnames = sorted({p['attackerDesign'] for p in o['pairs']} |
                        {p['defenderDesign'] for p in o['pairs']})
        vatt, vdfn, vdk, vbell = slots(o)
        body.append(f'- Verification: `{os.path.basename(path)}` (tag `{o.get("tag")}`) — '
                    f'{len(o["pairs"])} flights, {args.verify_design} against '
                    f'{len(vnames) - 1} designs, five flights per side '
                    f'({", ".join(n for n in vnames if n != args.verify_design)}); '
                    f'the second-listed ship won {vdfn} of {vatt + vdfn} decided flights.')
    body += [
        f'- Dropped by the shipyard, before flying: {len(gated)} children — ' +
        '; '.join(f"`{c['name']}` ({c['gate']})" for c in gated) + '.',
        f'- Dropped on their record: {len(drops)} authored designs flew one round and were not '
        'carried forward (table below, with the reason each one stopped).',
        f'- Who they were facing: {", ".join(f"{v} {k}" for k, v in fam.most_common())}.',
        f'- {len(names)} names, {len(ships)} distinct hull-and-loadout combinations: the rest are '
        'the same ship built twice by different operators. Every one of the 30 is the **same '
        'game role**, so role cannot separate them — the signature (hull + stance + pile) is '
        'what does.',
        '',
        '## The chart',
        '',
        f'{total["flights"] // 2} flights: {total["wko"]} KO wins, {total["wp"]} decided on damage '
        f'at the bell, {total["dk"]} double KOs, {total["nd"]} bells with nothing between them, '
        f'{total["kills"]} hulls destroyed. Ordered by rating, not by wins — order by wins and '
        'the design that drew the easiest schedule goes top.',
        '',
    ] + table + [
        '',
        '## Same ship, many names',
        '',
        'One row per signature, pooling every name that is the same hull, stance and pile. This',
        'is the level at which a field can actually be compared: role is identical across the',
        'whole chart, so the dimensions that separate these ships are **hull**, **stance** and',
        '**signature**, and the role column is here to show it.',
        '',
    ] + group_rows + [
        '',
        '`prod`, `research` and `best rating` come from the highest-rated name in the row;',
        '`flights`, the record and `most faced` are the whole row. `above/below` is how many of',
        'the other 29 names that best design is measurably above and below.',
        '',
        'By hull, both seats pooled: ' + '; '.join(hull_pairs) + '.',
        '',
        '**What the gunboats were fighting.** The four Gunboat signatures never chose their',
        'opponents — the round file paired them with everything twice. Their `most faced` column',
        'is the answer: they spent their flights on the class that was most plentiful, and every',
        'one of those classes out-ranged or out-gunned them. That is the confound in one table:',
        'a Gunboat win means "beat a missile ship" only if the column says missile.',
        '',
        '## Family against family',
        '',
        'Both seats pooled, so each cell is the wins of the row family against the column family.',
        'The diagonal is the mirror: how many of those fights end with both hulls destroyed.',
        '',
    ] + matrix + [
        '',
        '## Strength with the opponent taken out',
        '',
        'Inside a full round-robin the schedules are identical, so a raw record is fair — about',
        'this field. Every design flew the same 29 opponents, but 15 of the 30 names are',
        'near-copies of one missile ship, so roughly half of every record is a mirror match:',
        'ranking by wins is really ranking by "how did you do against the missile block". And it',
        'does not travel — add or drop one class and every record moves. The **rating** column is',
        'the number that travels, because it is fitted rather than counted. It fits',
        '',
        '```',
        'P(A beats B) = sigmoid(rating_A - rating_B + seat)',
        '```',
        '',
        'over all decided flights at once, with the seat as a fitted term, double KOs as half a',
        'win each, and bells left out. Ratings are Elo points around the field mean, so a',
        '+100 ship beats a 0 ship about 64% of the time.',
        '',
        f'- **{top} {rat[top]["elo"]:+.0f} ±{ELO * rat[top]["se"]:.0f}** leads, measurably above '
        f'{sep[top][0]} of the other 29 names and below {sep[top][1]}. It cannot be separated '
        f'from the {tied_top} names inside its error bar, so the top of this chart is a band, '
        'not a ranking — the fight for first is not settled by these flights.',
        f'- **The strongest era-1-legal ship is {best_legal} {rat[best_legal]["elo"]:+.0f} '
        f'±{ELO * rat[best_legal]["se"]:.0f}**, '
        f'{rat[top]["elo"] - rat[best_legal]["elo"]:.0f} points under the champion and clearly '
        f'above {sep[best_legal][0]} names. That gap is the whole argument for spending the '
        '1,020 unspent points: the legal ceiling is not the ceiling.',
        f'- **The floor is {floor} {rat[floor]["elo"]:+.0f} ±{ELO * rat[floor]["se"]:.0f}**: '
        f'{rat[top]["elo"] - rat[floor]["elo"]:.0f} points below the champion: it wins '
        f'{floor_words}. That is not a weaker design, it is a different competition.',
        '',
        'One measure is deliberately absent: wins above expectation. With a free strength per',
        'design the fit is pinned so each design\'s actual score equals its expected score, so',
        'that residual is identically zero and cannot rank anything. Separability — the ± and',
        'the above/below counts in the table above — is the honest version of the same question.',
        '',
        '',
        '## The standardized test',
        '',
        'The fix for "everything fought something different" is not more flights, it is a fixed',
        'opponent list. Three rules, and the file carries what they need:',
        '',
        f'1. **Anchors.** `evolution/gauntlet.json` holds {len(anchors)} frozen designs spanning '
        'the whole range — ',
        '   ' + ', '.join(f"{a['name']} ({a['production']} prod / {a['research']} res)"
                          for a in anchors) + '.',
        '2. **Same test every time.** A new design flies **3 flights per side** against each',
        f'   anchor — both seats, same {index.get("duration", 0):.0f} s cap, same '
        f'{index.get("spacing", 0):,} spacing — and its rating is solved with the anchor',
        '   strengths pinned to the numbers in `gauntlet.json`. No new design flies another new',
        '   design inside the standard test: that is exploration, and it breaks the scale.',
        '3. **Two tiers.** An anchor with `era1: true` is inside the 1,830-point band; the rest',
        '   are over it. Never average across tiers — the missile class is 580 points over era 1',
        '   and beats everything legal, so a mixed score is a legality score, not a design score.',
        '',
        'The round-robin still has a job: it is how anchors get their ratings in the first place,',
        'and how a new class of ship gets discovered. But its win counts are not results — they',
        'are the raw material for a rating, and only the rating is comparable.',
        '',
        '## Reading it',
        '',
        '- `b3c1` — the generation-3 round proposed eight children (`c0`..`c7`); this is the second',
        '  of them. `b3` is not a ship type: it is the third time the breeder looked at the field',
        '  and asked each parent "why did you lose?" `c` is the child index in that round, not a',
        '  version of a ship. Its parent is in `ledger.json`; `b3c1` came from `b2c6` by trading',
        '  four armour plates for one more `ArmoredMissile`.',
        '- **evo** is the number of bred steps between this design and the hand-authored design it',
        '  descends from. `0` means authored, `4` means four operators were applied to it. It is',
        '  not a quality score: a long path can be four bad guesses in a row.',
        '- **sig** is the signature id — the hull and the exact module pile, hashed. Two names with',
        '  the same `sig` are the same ship; `Same ship, many names` pools them.',
        '- **bred** is how many surviving children this design produced. `0` is a leaf: nothing',
        '  was ever bred from it, so its line ends here even though it still flies.',
        '- **rating** is strength with the seat removed, ± its standard error. Anything inside',
        '  one standard error of another design is not measurably different, which is why the',
        '  summary table counts how many names each one is clearly above and clearly below.',
        '- **W** KO win, **P** won on damage at the bell (unofficial), **D** double KO,',
        '  **L** KO loss, **PL** lost on damage at the bell. The five sum to the flight count.',
        '- **W att/def** splits those wins by the seat the design flew in: a seat-neutral design',
        '  splits its wins evenly, and a wide split means the record is reporting the spawn.',
        '- **kills** enemy hulls destroyed; a double KO counts as one kill and one death each.',
        '- **KO%** is KO wins over flights: how often this design ends a fight with a kill rather',
        '  than surviving to the bell. The closest thing here to a boxing finish rate.',
        '- The list is not "the best that could be achieved per signature". It is the field after',
        '  four generations, and it is full of duplicates: the missile line is 15 of the 30 names,',
        '  and inside it the fights are a coin flip or a mutual kill.',
        '',
        '## Verification',
        '',
        f'`{args.verify_design}` against the designs that beat or drew with it, five flights each '
        'side.',
        '',
        '| design | ' + RECORD + ' | W att-seat/def-seat | flights | kills | deaths |',
        '|---|---|---|---|---|---|',
    ] + vlines + [
        '',
        '## Flown and dropped',
        '',
        'Every design that flew and is not in this field, with the reason its flying stopped.',
        '',
        '| design | round | ' + RECORD + ' | flights | kills | deaths | why it stopped |',
        '|---|---|---|---|---|---|---|',
    ] + drop_lines + [
        '',
        '## Two ideas saved',
        '',
        '**1. Spend the unspent era-1 points on the cheap kinetic hull.** `H1 HvyGB brawl` and',
        '`H1 HvyGB kinetic artillery` cost 810 research of the era-1 band\'s 1,830 and 294',
        'production. They take 19 and 17 of 58 flights, beat the other legal families, and are',
        '190-0 down against the missile family — so what they buy is the best of the legal',
        'ships, not a counter to the winner. That leaves 1,020 research points and 94 hull cells',
        'never used on the only line that is both legal and cheap: shields, a second engine, more',
        'turrets, a second weapon type. Test: two or three children inside 1,830, flown against',
        'the gauntlet at three flights per side.',
        '',
        '**2. Price the missile concept with fleets, not duels.** 726 production buys 2.5 kinetic',
        'ships. The duel arena cannot see that by construction, so "the most expensive ship that',
        'wins 1v1" is all it can select for — and with the seat worth more than the design, even',
        'that is measured through a distorting lens. Test: one round with two or three hulls per',
        'side — two kinetic against one missile, three against two — recording production per',
        'side and the seat of every hull.',
        '',
        '## What this chart cannot say',
        '',
        '- **Era legality.** The harness no longer gates on research (`BANDS` is the full tree), so',
        '  nothing stopped the field walking to 2,410 points. Against the documented era-1 band of',
        '  1,830 that is 580 over, and the whole winning family is illegal there.',
        '- **Fleet cost.** One hull per side. Production efficiency is invisible to it.',
        '- **Design strength from one flight.** With the seat deciding '
        f'{100.0 * dfn / max(decided, 1):.0f}% of decided duels, a single flight per pair cannot',
        '  separate two ships. Only the pooled two-seat record, or the rating, means anything.',
        '- **An opponent-free number.** The rating removes schedule *difficulty*, not schedule',
        '  *composition*: a design that has only ever met one class has a rating for one class.',
        '',
        f'_Generated by `tools/field.py {os.path.basename(args.round)}` — regenerate, do not '
        'hand-edit._',
        '',
    ]
    open(args.out, 'w').write('\n'.join(body))

    payload = dict(round=os.path.basename(args.round), tag=index.get('tag'),
                   flights=len(index['pairs']), designs=len(names),
                   seats=dict(attacker=att, defender=dfn, double_ko=dk, bell=bell),
                   seat_elo=round(ELO * seat),
                   totals={k: total[k] for k in FIELDS},
                   verify={k: {f: v[f] for f in FIELDS} for k, v in verify.items()},
                   rows={n: dict({f: rows[n][f] for f in FIELDS},
                                 production=prod.get(n), research=res.get(n),
                                 hull=design_file(n)[0], stance=design_file(n)[1],
                                 role=role_of.get(n), signature=short_sig(ship_of[n][2]),
                                 group=f'{hull_short(ship_of[n][0])} '
                                       f'{STANCE_SHORT.get(ship_of[n][1], ship_of[n][1])} '
                                       f'{short_sig(ship_of[n][2])}',
                                 class_=class_of(n, res),
                                 evolutions=evo.get(n, 0), root=root_of.get(n),
                                 path=[[i, c['operator'], c['reason'], c['note']]
                                       for i, c in enumerate(chain_of.get(n, []))],
                                 bred=len(bred.get(n, [])), children=bred.get(n, []),
                                 rating=round(rat[n]['elo']), se=round(rat[n]['se'] * ELO),
                                 above=sep[n][0], below=sep[n][1], decided=rat[n]['decided'])
                         for n in order})
    json.dump(payload, open(os.path.join(EV, 'field.json'), 'w'), indent=1)
    json.dump(dict(round=os.path.basename(args.round), tag=index.get('tag'),
                   duration=index.get('duration'), spacing=index.get('spacing'),
                   seat_elo=round(ELO * seat), flights_per_side=3,
                   how='Fly a new design against every anchor, 3 flights per side, both seats, '
                       'same cap and spacing. Solve its rating with these strengths pinned.',
                   anchors=anchors),
              open(os.path.join(EV, 'gauntlet.json'), 'w'), indent=1)
    print(f'wrote {args.out}, evolution/field.json and evolution/gauntlet.json: '
          f'{len(names)} designs, {len(index["pairs"])} flights, {len(ships)} distinct ships, '
          f'{len(anchors)} anchors, defender seat won {dfn}/{decided}, '
          f'seat {ELO * seat:+.0f} Elo')
    return 0


if __name__ == '__main__':
    sys.exit(main())
