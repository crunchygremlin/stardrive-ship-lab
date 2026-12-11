#!/usr/bin/env python3
"""Breed designs from *reasons*, and remember the reasons that worked.

The earlier loop (`evolve.py`) mutated one axis around the elite and ranked fights by an
exchange rate. It had no idea why a fight was won, so it could not aim, and adjacency between
whole designs told it nothing about the next move. This tool throws adjacency out. It reads a
round of flights, names the reason each loss happened, and turns that reason into the change:
a ship that never closed gets engines, a ship outgunned at equal range gets guns, a ship that
died to a longer gun tries to take that gun.

Three things are recorded and reused:

  ledger.json   every generation: designs, win rate, cost, the reason each loss is attributed
                to, the children and what operator produced them.
  lessons.json  reason -> operator -> tries and measured gain. The next generation prefers an
                operator that has already fixed that reason, and only tries an untested one
                when the proven one has stopped paying.
  profiles      per design: research cost from the root (`erapool.design_research`), tech
                overlap with the rest of the field (Jaccard of prerequisite closures, the
                "how much of my tech do my opponents also need" number), and damage per
                1,000 research. A cheap ship that shares the field's tech is efficient even
                when it is not the biggest.

A reason is only claimed when the numbers support it, and a reason that repeats across fights
is a *finding*: it gets written down so it does not have to be rediscovered.

    python3 breed.py --specs piles-handpicked.json --gen 1      # diagnose + breed b1
    python3 breed.py --specs piles-handpicked.json --gen 2      # score b1, breed from it
"""
import argparse
import collections
import glob
import json
import os
import subprocess
import sys
import time

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
TOOLS = os.path.join(DATA, 'tools')
DESIGNS = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes')
EVOLVE = os.path.join(DATA, 'evolution')
sys.path.insert(0, TOOLS)
import erapool                                                     # noqa: E402
import gate                                                        # noqa: E402
import pile                                                        # noqa: E402
import roleof                                                      # noqa: E402
import signature                                                   # noqa: E402
import evolve as ev                                                # noqa: E402  (catalog parser)

REASONS = ('never-closed', 'outranged', 'outgunned', 'outtanked', 'stalemate')
# What each reason is telling me to do. The first entry is the textbook answer; `lessons` can
# outvote it once a generation has measured a better one for this field.
REASON_OPERATORS = {
    'never-closed': ['reach', 'steal_range'],
    'outranged': ['steal_range', 'steal_range'],
    'outgunned': ['more_guns', 'crossover'],
    'outtanked': ['more_plate', 'crossover'],
    'stalemate': ['crossover', 'more_guns'],
}
# One operator per generation gets tried that the reason does not ask for, so a field that keeps
# saying "outgunned" still gets to test whether cheaper tech or reach was the real answer.
EXPLORE = ('cheaper', 'more_plate', 'reach', 'steal_range')


def ledger_path(which):
    os.makedirs(EVOLVE, exist_ok=True)
    return os.path.join(EVOLVE, which)


def read_ledger(which, default):
    path = ledger_path(which)
    if os.path.exists(path):
        return json.load(open(path))
    return default


def write_ledger(which, payload):
    path = ledger_path(which)
    json.dump(payload, open(path, 'w'), indent=1)
    return path


def load_specs(path):
    data = json.load(open(path))
    entries = data.get('piles') if isinstance(data, dict) else data
    return {e['name']: e for e in entries}


def newest_round():
    """The newest arena index that has flights in it."""
    for path in sorted(glob.glob(os.path.join(DATA, 'arena-*.json')), key=os.path.getmtime,
                       reverse=True):
        try:
            if json.load(open(path)).get('pairs'):
                return path
        except (ValueError, OSError):
            continue
    return None


def load_round(path):
    d = json.load(open(path))
    return [p for p in d.get('pairs', []) if p.get('winner')]


def tech_sets(techs, gates, hulls):
    """Tech closures per design, so overlap between two ships is a real number."""
    parents = erapool.tech_parents(techs)
    cache = {}

    def closure(name):
        if name not in cache:
            cache[name] = frozenset(erapool.tech_closure(name, techs, parents))
        return cache[name]

    def of(hull, counts):
        need = set((hulls.get(hull) or {}).get('techs') or [])
        for u in counts:
            need |= set(gates.get(u) or [])
        out = set()
        for t in need:
            out |= closure(t)
        return out
    return of


def profile(entry, cat, cost, hulls, techs, gates, of_tech):
    """Static facts about a design that a reason can be measured against."""
    counts = dict(entry['pile'])
    hull = roleof.hull_record(entry['hull'], hulls) or {}
    weapons = [(u, n) for u, n in counts.items() if cat.get(u, {}).get('dps')]
    rng = max((cat[u]['rng'] for u, _ in weapons), default=0)
    dps = sum(cat[u]['dps'] * n for u, n in weapons)
    hp = sum(cat[u]['hp'] * n for u, n in counts.items() if u in cat)
    mass = sum(cat[u]['mass'] * n for u, n in counts.items() if u in cat)
    research = erapool.design_research(techs, gates, hulls, hull.get('name'), counts)
    # Tech reuse: what the modules would cost if each were bought on its own, over what the pile
    # actually costs as a union. Ten modules on one chain score near ten; ten on ten chains score
    # near one. That is the "how much tech is shared between modules" number.
    per_module = sum((cost.get(u) or 0.0) for u in counts)
    reuse = per_module / research if research else 0.0
    return dict(name=entry['name'], hull=hull.get('name'), stance=entry.get('stance'),
                counts=counts, weapons=weapons, range=rng, dps=dps, hp=hp, mass=mass,
                research=research, reuse=reuse, tech=of_tech(hull.get('name'), counts),
                module_cost={u: (cost.get(u) or 0.0) for u in counts})


def diagnose(pair, prof):
    """Why the loser lost, from the flight's own numbers. None for a draw."""
    a, b = pair['attackerDesign'], pair['defenderDesign']
    w = pair.get('winner') or ''
    if not (w.startswith('A:') or w.startswith('B:')):
        return None
    win, lose = (a, b) if w.startswith('A:') else (b, a)
    pw, pl = prof.get(win), prof.get(lose)
    if not pw or not pl:
        return None
    dealt = pair.get('dealt', 0) if win == a else pair.get('taken', 0)
    absorbed = pair.get('taken', 0) if win == a else pair.get('dealt', 0)
    if pl['dps'] > 0 and absorbed < 0.05 * max(dealt + absorbed, 1):
        # It barely scratched the winner: the guns never came into play.
        return 'never-closed'
    if pw['range'] > pl['range'] * 1.10 and absorbed < dealt:
        return 'outranged'
    if pw['dps'] > pl['dps'] * 1.15:
        return 'outgunned'
    if pw['hp'] > pl['hp'] * 1.25 and absorbed < dealt * 1.2:
        return 'outtanked'
    return 'stalemate'


def add(counts, uid, delta):
    n = counts.get(uid, 0) + delta
    if n < 0:
        return False
    if n == 0:
        counts.pop(uid, None)
    else:
        counts[uid] = n
    return True


def armour_uid(counts, cat):
    return next((u for u in counts if cat.get(u, {}).get('type') == 'Armor'), None)


def weapon_uids(counts, cat):
    return [(u, n) for u, n in counts.items() if cat.get(u, {}).get('dps')]


def operator(name, entry, cat, cost, prof, other=None):
    """Apply one named operator to a parent pile. Returns (new pile, note) or (None, why)."""
    counts = dict(entry['pile'])
    plate = armour_uid(counts, cat)
    guns = weapon_uids(counts, cat)

    if name == 'more_guns':
        if not guns:
            return None, 'no gun to copy'
        uid = max(guns, key=lambda g: cat[g[0]]['dps'] * cat[g[0]]['rng'])[0]
        if plate and counts[plate] >= 4:
            add(counts, plate, -4)
        elif plate:
            add(counts, plate, -counts[plate])
        else:
            return None, 'nowhere to take the space from'
        add(counts, uid, +1)
        return counts, f'+1 {uid}, -4 {plate}'

    if name == 'more_plate':
        if not guns or not plate:
            return None, 'needs a gun and a plate type'
        uid = min(guns, key=lambda g: cat[g[0]]['dps'])[0]
        add(counts, uid, -1)
        add(counts, plate, +4)
        return counts, f'-1 {uid}, +4 {plate}'

    if name == 'reach':
        # Engines are bought out of armour: the mass they add has to be paid for twice.
        if not plate or counts[plate] < 6 or 'Engine' not in counts:
            return None, 'not enough armour to trade for an engine'
        add(counts, plate, -6)
        add(counts, 'Engine', +1)
        return counts, f'-6 {plate}, +1 Engine'

    if name == 'steal_range':
        if not guns:
            return None, 'no gun'
        uid, n = max(guns, key=lambda g: cat[g[0]]['dps'] * cat[g[0]]['rng'])
        me = cat[uid]
        cands = [m for m in cat.values()
                 if m['dps'] > 0 and m['rng'] > me['rng'] * 1.05
                 and m['size'] == me['size'] and m['turret'] == me['turret']
                 and cost.get(m['uid']) is not None
                 and cost[m['uid']] <= 1830]
        if not cands:
            return None, f'no longer-ranged {me["size"]} {"turret" if me["turret"] else "mount"}'
        best = max(cands, key=lambda m: (m['rng'], m['dps']))
        add(counts, uid, -n)
        add(counts, best['uid'], +n)
        return counts, f'{uid} x{n} -> {best["uid"]} (range {me["rng"]:.0f}->{best["rng"]:.0f})'

    if name == 'cheaper':
        # Tech efficiency: swap the deepest-tech module for a cheaper one of the same job.
        deep = sorted(((cost.get(u) or 0.0) * n, u) for u, n in counts.items() if u in cat)
        for _, uid in reversed(deep):
            me = cat[uid]
            if not cost.get(uid):
                continue
            cands = [m for m in cat.values()
                     if m['type'] == me['type'] and m['size'] == me['size']
                     and m['uid'] != uid and cost.get(m['uid']) is not None
                     and (m['dps'] > 0) == (me['dps'] > 0)   # never trade a gun for a non-gun
                     and cost[m['uid']] < cost[uid] * 0.8]
            if not cands:
                continue
            best = max(cands, key=lambda m: (m['dps'] or m['hp'] or 1) / max(cost[m['uid']], 1))
            add(counts, uid, -counts[uid])
            add(counts, best['uid'], +1)
            return counts, f'{uid} -> {best["uid"]} (root {cost[uid]:.0f}->{cost[best["uid"]]:.0f})'
        return None, 'nothing cheaper of the same type and size'

    if name == 'crossover' and other:
        # Take the better design's gun *type* onto this hull and stance.
        theirs = weapon_uids(dict(other['pile']), cat)
        if not theirs or not guns:
            return None, 'crossover needs a gun on both sides'
        tuid = max(theirs, key=lambda g: cat[g[0]]['dps'] * cat[g[0]]['rng'])[0]
        if tuid in counts:
            add(counts, tuid, +1)
        else:
            uid, n = max(guns, key=lambda g: cat[g[0]]['dps'])
            add(counts, uid, -n)
            add(counts, tuid, +n)
        return counts, f'borrowed {tuid} from {other["name"]}'

    return None, 'unknown operator'


def search_seed(entry, cat, hulls, techs, gates, tries=24):
    """The packer drops guns when the conduit run wins the last cells; find a seed that doesn't."""
    best = None
    for seed in range(tries):
        e = dict(entry, seed=seed)
        d, report, err = pile.attempt(e, pile.sorted_pile(e['pile'], cat), cat, hulls, techs, gates)
        if d is None:
            continue
        lost = sum(n for u, n in report['dropped'].items() if cat.get(u, {}).get('dps'))
        score = (lost, sum(report['dropped'].values()) - 100 * int(report['armed']))
        if best is None or score < best[0]:
            best = (score, seed, report)
        if score[0] == 0 and report['armed']:
            break
    return best


def shared_tech(a, b):
    if not a['tech'] or not b['tech']:
        return 0.0
    return len(a['tech'] & b['tech']) / len(a['tech'] | b['tech'])


def write_findings(gen, tag, rows, made, findings, lessons, round_name):
    """The record a later session reads: why this field wins, what was tried, what paid."""
    path = os.path.join(EVOLVE, 'FINDINGS.md')
    fresh = not os.path.exists(path)
    with open(path, 'a') as f:
        if fresh:
            f.write('# Breeding findings\n\nReasons are named from the flight numbers. An operator '
                    'that paid for a reason is remembered and reused next generation.\n\n')
        f.write(f'## {tag} (generation {gen}) — from {round_name}\n\n')
        f.write('| design | W-L | rate | research | tech reuse | field overlap | loses because |\n')
        f.write('|---|---|---|---|---|---|---|\n')
        for r in rows:
            f.write(f"| {r['name']} | {r['wins']}-{r['flights'] - r['wins']} | {r['rate']:.0%} | "
                    f"{r['research']:,} | {r['reuse']:.2f} | {r['overlap']:.2f} | {r['reason']} |\n")
        f.write('\nreasons seen: '
                + ', '.join(f'{k} x{v}' for k, v in
                            sorted(findings.items(), key=lambda kv: -kv[1])) + '\n\n')
        if made:
            f.write('children:\n')
            for c in made:
                f.write(f"- `{c['name']}` <- {c['parent']} [{c['operator']} for {c['reason']}] "
                        f"{c['note']} - research {c['cost']:,}, {c['gate']}\n")
        if lessons:
            f.write('\nwhat has worked (reason -> operator, mean gain):\n')
            for reason, table in sorted(lessons.items()):
                for op, v in sorted(table.items(), key=lambda kv: -kv[1]['mean_gain']):
                    f.write(f"- {reason} -> {op}: {v['mean_gain']:+.0%} over {v['tries']} tries\n")
        f.write('\n')
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--specs', required=True, help='pile file the designs came from')
    ap.add_argument('--round', default=None, help='arena index to diagnose (default: newest)')
    ap.add_argument('--gen', type=int, required=True)
    ap.add_argument('--tag', default=None, help='arena tag for the children (default b<gen>)')
    ap.add_argument('--children', type=int, default=8)
    ap.add_argument('--clean', action='store_true',
                    help='delete the bred designs and the ledger before starting over')
    args = ap.parse_args()

    tag = args.tag or f'b{args.gen}'
    if args.clean:
        import shutil
        for path in (glob.glob(os.path.join(DESIGNS, 'b[0-9]*.design'))
                     + glob.glob(os.path.join(DESIGNS, 'b[0-9]*.design.meta'))):
            os.unlink(path)
        shutil.rmtree(EVOLVE, ignore_errors=True)
    specs = load_specs(args.specs)
    cat_build = erapool.read_catalog()
    # Two catalogs, because they answer different questions: erapool's carries the build facts
    # the packer sorts by (area, type), evolve's carries the measured stats a reason is argued
    # from (footprint, range, dps, hp, mass, turret). Mixing them is what raised KeyError 'size'.
    cat = ev.read_catalog()
    d, cost, secret, gates, hulls = erapool.read_era(erapool.ERA)
    techs = d['techs']
    of_tech = tech_sets(techs, gates, hulls)

    round_path = args.round or newest_round()
    pairs = load_round(round_path)
    if not pairs:
        print('breed: no flights to read')
        return 1

    def entry_for(name):
        """A pile for any design in the round: the authored file, a bred child, or the .design."""
        if name in specs:
            return specs[name]
        for path in glob.glob(os.path.join(EVOLVE, '*', name + '.json')):
            return json.load(open(path))
        design = os.path.join(DESIGNS, name + '.design')
        if os.path.exists(design):
            d = signature.parse(design)
            return dict(name=name, hull=d['hull'], stance=d.get('stance') or 'ShortRange',
                        pile=[[u, n] for u, n in signature.pile(d).items()])
        return None

    flew = sorted({p['attackerDesign'] for p in pairs} | {p['defenderDesign'] for p in pairs})
    prof = {n: profile(entry_for(n), cat, cost, hulls, techs, gates, of_tech)
            for n in flew if entry_for(n)}
    tally = collections.defaultdict(lambda: dict(f=0, w=0, dealt=0.0, taken=0.0, reasons=[]))
    for p in pairs:
        a, b = p['attackerDesign'], p['defenderDesign']
        if a not in prof or b not in prof:
            continue
        why = diagnose(p, prof)
        for mine, theirs in ((a, b), (b, a)):
            t = tally[mine]
            t['f'] += 1
            t['dealt'] += p.get('dealt', 0) if mine == a else p.get('taken', 0)
            t['taken'] += p.get('taken', 0) if mine == a else p.get('dealt', 0)
            w = (p.get('winner') or '')
            won = w.startswith('A:') if mine == a else w.startswith('B:')
            t['w'] += bool(won)
            if why and not won:
                t['reasons'].append(why)

    print(f'== diagnosing {len(pairs)} flights from {os.path.basename(round_path)}')
    print(f'{"design":<30}{"W-L":>7}{"rate":>7}{"dealt":>8}{"research":>10}{"reuse":>7}'
          f'{"overlap":>9}  common reason')
    order = sorted(tally, key=lambda n: -tally[n]['w'] / max(tally[n]['f'], 1))
    rows = []
    for name in order:
        t = tally[name]
        pr = prof[name]
        other_tech = [shared_tech(pr, prof[o]) for o in prof if o != name]
        overlap = sum(other_tech) / max(len(other_tech), 1)
        common = collections.Counter(t['reasons']).most_common(1)
        reason = common[0][0] if common else 'won or drew'
        rows.append(dict(name=name, flights=t['f'], wins=t['w'],
                         rate=round(t['w'] / max(t['f'], 1), 3),
                         dealt=round(t['dealt'] / max(t['f'], 1)),
                         taken=round(t['taken'] / max(t['f'], 1)),
                         research=round(pr['research']), reuse=round(pr['reuse'], 2),
                         overlap=round(overlap, 3),
                         reason=reason, reasons=dict(collections.Counter(t['reasons'])),
                         hull=pr['hull'], stance=pr['stance'], range=round(pr['range']),
                         dps=round(pr['dps'], 1)))
        print(f'{name:<30}{str(t["w"]) + "-" + str(t["f"] - t["w"]):>7}'
              f'{t["w"] / max(t["f"], 1):>7.0%}{t["dealt"] / max(t["f"], 1):>8.0f}'
              f'{pr["research"]:>10,.0f}{pr["reuse"]:>7.2f}{overlap:>9.2f}  {reason}')

    # Findings: a reason that repeats is worth keeping, whoever it happened to.
    findings = collections.Counter()
    for r in rows:
        for why, n in r['reasons'].items():
            findings[why] += n
    print('\nfindings this round: ' + ', '.join(f'{k} x{v}' for k, v in findings.most_common()))

    lessons = read_ledger('lessons.json', {})
    ledger = read_ledger('ledger.json', dict(generations=[]))
    if args.gen == 1:
        # A new campaign: old reasons describe old ships.
        lessons, ledger = {}, dict(generations=[])
    last = ledger['generations'][-1] if ledger['generations'] else None
    if last:
        by_name = {r['name']: r for r in rows}
        for child in last.get('children', []):
            parent = by_name.get(child['parent'])
            c = by_name.get(child['name'])
            if not parent or not c:
                continue
            gain = c['rate'] - parent['rate']
            slot = lessons.setdefault(child['reason'], {}).setdefault(
                child['operator'], dict(tries=0, gains=[], mean_gain=0.0))
            slot['tries'] += 1
            slot['gains'].append(round(gain, 3))
            slot['mean_gain'] = round(sum(slot['gains']) / len(slot['gains']), 3)
            print(f"   {child['operator']:<11} for {child['reason']:<12} "
                  f"{child['parent']} -> {child['name']}: {parent['rate']:.0%} -> {c['rate']:.0%} "
                  f"({gain:+.0%})")
        write_ledger('lessons.json', lessons)

    # Breed: parents are the winners; each child answers the reason its parent loses.
    parents = [r for r in rows if r['wins'] > 0][:4] or rows[:2]
    elite = parents[0]
    out_dir = os.path.join(EVOLVE, tag)
    os.makedirs(out_dir, exist_ok=True)
    print(f'\n== breeding {args.children} children for {tag} from '
          + ', '.join(p['name'] for p in parents))

    # Every (parent, reason, operator) the guidance suggests, in order: proven operators first,
    # then the textbook answer for the reason, then the remaining parents.
    plans, seen = [], set()
    for parent in parents:
        reasons = [parent['reason']] + [k for k, _ in collections.Counter(
            parent['reasons']).most_common() if k != parent['reason']]
        for reason in reasons or ['stalemate']:
            proven = sorted((v['mean_gain'], k) for k, v in lessons.get(reason, {}).items()
                            if v['tries'])
            for op in [k for _, k in reversed(proven)] + REASON_OPERATORS.get(reason, ['more_guns']):
                if (parent['name'], op) not in seen:
                    seen.add((parent['name'], op))
                    plans.append((parent, reason, op))
            extra = EXPLORE[(args.gen + len(plans)) % len(EXPLORE)]
            if (parent['name'], extra) not in seen:
                seen.add((parent['name'], extra))
                plans.append((parent, reason, extra))

    # Twins waste flights: the same modules on the same hull are the same experiment, whichever
    # generation produced them. Gen 2 rebuilt b1c1 exactly and the arena flew both.
    seen_sigs = set()
    for n in prof:
        path = os.path.join(DESIGNS, n + '.design')
        if os.path.exists(path):
            seen_sigs.add(signature.module_signature(signature.parse(path)))

    made = []
    i = 0
    for parent, reason, op in plans:
        if len(made) >= args.children:
            break
        entry = dict(entry_for(parent['name']))
        other = entry_for(elite['name']) if elite['name'] != parent['name'] else None
        new_pile, note = operator(op, entry, cat, cost, prof[parent['name']], other)
        if new_pile is None:
            continue
        # A child must not be named after any design that exists: gen 2 once overwrote the
        # parents it had just measured, which silently rewrote the lineage.
        name = f'{tag}c{i}'
        while name in specs or os.path.exists(os.path.join(DESIGNS, name + '.design')):
            i += 1
            name = f'{tag}c{i}'
        child = dict(entry, name=name, pile=[[u, n] for u, n in new_pile.items() if n > 0],
                     seed=None, family='bred')
        best = search_seed(child, cat_build, hulls, techs, gates)
        if best is None:
            print(f'   {name:<8} [{op}] {parent["name"]}: did not pack')
            continue
        score, seed, report = best
        if score[0]:
            print(f'   {name:<8} [{op}] {parent["name"]}: packer drops '
                  f'{score[0]} gun(s), keeping it anyway')
        child['seed'] = seed
        dd, report, err = pile.attempt(child, pile.sorted_pile(child['pile'], cat_build),
                                       cat_build, hulls, techs, gates)
        if dd is None:
            print(f'   {name:<8} [{op}] {parent["name"]}: {err}')
            continue
        # An operator that promises a gun and ships a hull with fewer of them is not that
        # operator; flying it would record the packer's failure as the reason's answer.
        parent_guns = sum(n for u, n in entry['pile'] if cat.get(u, {}).get('dps'))
        child_guns = sum(n for u, n in signature.pile(dd).items() if cat.get(u, {}).get('dps'))
        if child_guns < parent_guns:
            print(f'   {name:<8} [{op}] {parent["name"]}: packer kept {child_guns}/{parent_guns} '
                  f'guns; child discarded')
            for stale in (os.path.join(DESIGNS, name + '.design'),
                          os.path.join(DESIGNS, name + '.design.meta')):
                if os.path.exists(stale):
                    os.unlink(stale)
            continue
        sig = signature.module_signature(dd)
        if sig in seen_sigs:
            print(f'   {name:<8} [{op}] {parent["name"]}: identical to an existing ship; discarded')
            for stale in (os.path.join(DESIGNS, name + '.design'),
                          os.path.join(DESIGNS, name + '.design.meta')):
                if os.path.exists(stale):
                    os.unlink(stale)
            continue
        seen_sigs.add(sig)
        json.dump(child, open(os.path.join(out_dir, f'{name}.json'), 'w'), indent=2)
        i += 1
        made.append(dict(name=name, parent=parent['name'], operator=op, reason=reason,
                         note=note, seed=seed, cost=round(
                             erapool.design_research(techs, gates, hulls,
                                                     (roleof.hull_record(child['hull'], hulls) or {}).get('name'),
                                                     dict(child['pile']))),
                         placed=signature.module_signature(dd)))
        print(f'   {name:<8} [{op}] {parent["name"]}: {note}')

    if not made:
        print('breed: no child packed')
        return 1

    # The shipyard still gets a vote: a child that cannot reach is not a design.
    names = [c['name'] for c in made]
    code, output = gate.run_check(names)
    verdict = gate.judge(output, names)
    kept = []
    for c in made:
        why = gate.reason(verdict[c['name']])
        c['gate'] = why or 'kept'
        if why:
            print(f"   {c['name']:<8} thrown back: {why}")
            slot = lessons.setdefault(c['reason'], {}).setdefault(
                c['operator'], dict(tries=0, gains=[], mean_gain=0.0))
            print(f'      (recorded: {c["operator"]} left no reusable design for {c["reason"]})')
        else:
            kept.append(c)
    write_ledger('lessons.json', lessons)

    arena = os.path.join(DATA, f'arena-{tag}.txt')
    every = [n for n in prof if os.path.exists(os.path.join(DESIGNS, n + '.design'))]
    every += [c['name'] for c in kept]
    with open(arena, 'w') as f:
        for a in every:
            for b in every:
                if a != b:
                    f.write(f'{a}|{b}|{tag}\n')
    print(f'\n== arena spec {arena}: {len(every)} designs, {len(every) * (len(every) - 1)} duels')

    ledger['generations'].append(dict(
        gen=args.gen, tag=tag, at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        round=os.path.basename(round_path), designs=rows,
        findings=dict(findings), children=made,
        kept=[c['name'] for c in kept], arena=os.path.basename(arena)))
    print(f'   ledger: {write_ledger("ledger.json", ledger)}')
    print(f'   findings: {write_findings(args.gen, tag, rows, made, findings, lessons, os.path.basename(round_path))}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
