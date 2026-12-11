#!/usr/bin/env python3
"""Arena spec where the AI-generated ships attack and the FULL design grid defends.

The net is learning to design ships, so what it has to beat is what the game's own AI actually
fields against a fleet. Attackers are therefore the AI* prototype designs - the ships the empire
builds for itself - and defenders are the FULL nodes from pool-full.json (hull x family x defence
x stance).

One race at a time (owner, 2026-11-27: "attacker equals the ai generated ships", "1 race for the
attacker instead of all"), because the AI designs span Terran (244) and Cordrazine (41) and a first
run wants a single empire's ships on the attacking side.

    python3 tools/arena-spec.py --race Terran --reps 1 --out arena-ai-first-run.txt
"""
import argparse
import glob
import json
import os
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
PROTO = os.path.join(ROOT, 'game', 'Content', 'ShipDesigns', 'Prototypes')
sys.path.insert(0, os.path.join(DATA, 'tools'))
import erapool                                                     # noqa: E402
import signature                                                   # noqa: E402
import roleof                                                      # noqa: E402


def field(path, key):
    with open(path, errors='ignore') as fh:
        for line in fh:
            if line.startswith(key + '='):
                return line.split('=', 1)[1].strip()
    return ''


def find_hull(hulls, hull):
    """The hull entry, tolerating the spaced duplicate file names the stock AI designs use.

    `Terran/Heavy Gunboat` and `Terran/HeavyGunboat` are two files for one class and only the
    unspaced one carries a `HullsUnlocked` entry, so an exact-name lookup rejects 45 researchable
    gunboats over a space. Compare with spaces removed."""
    h = hulls.get(hull)
    if h and h.get('gated'):
        return h
    key = hull.replace(' ', '')
    for name, c in hulls.items():
        if name.replace(' ', '') == key and c.get('gated'):
            return c
    return h            # the ungated entry, so the caller can say why it was refused


def unlockable(hull, uids, cost, secret, gates, hulls):
    """Why this AI ship is not an opponent the empire could field, or None if it is one.

    Owner, 2026-11-27: "everything must be unlockable for these runs." The same test the pool uses
    applies to the attacker side; a stock AI design is not evidence that an empire can research it.
    A spaced duplicate hull (`Terran/Heavy Gunboat`) resolves to its unsplit twin, because the class
    is researchable and only the file name is stale - dropping 45 gunboats over a space would be
    wrong in the other direction.

    A *secret* technology does not disqualify an opponent: it is still researched (that is how an
    empire gets Ancient armour) and it still has a price from the root, which is exactly what an
    opponent has to be matched on. Secrecy is the pool's rule for the ships we propose, not the
    opponent's, or the attacker set falls from 244 to 62 on ancient armour alone.
    """
    h = find_hull(hulls, hull)
    if h is None:
        return f'hull {hull} is not in the tree'
    if not h.get('gated'):
        return f'hull {hull} is granted by no technology'
    for u in uids:
        if not gates.get(u):
            return f'{u} is unlocked by no technology'
    return None


def attackers(race):
    """The AI's own designs for one race, by the Name the harness loads them with.

    108 of the 244 stock Terran designs are filtered out: 63 fly `Terran/Light Carrier`, a hull no
    technology grants (they are carriers, which a gun duel does not want anyway), and 45 fly the
    spaced `Terran/Heavy Gunboat` file, which resolves to the researchable `Terran/HeavyGunboat`.
    """
    d, cost, secret, gates, hulls = erapool.read_era(erapool.ERA)
    out, dropped = [], []
    for f in sorted(glob.glob(os.path.join(PROTO, 'AI*.design'))):
        if field(f, 'Style') != race:
            continue
        name = field(f, 'Name') or os.path.basename(f)[:-len('.design')]
        uids = [u.strip() for u in field(f, 'ModuleUIDs').split(';') if u.strip()]
        why = unlockable(field(f, 'Hull'), uids, cost, secret, gates, hulls)
        if why:
            dropped.append((name, why))
        else:
            out.append(name)
    print(f'attackers: {len(out)} of {len(out) + len(dropped)} {race} AI designs are unlockable'
          f' ({len(dropped)} dropped)')
    for n, why in dropped[:4]:
        print(f'   - {n}: {why}')
    seen = {}
    for n in out:
        seen[n] = seen.get(n, 0) + 1
    dupes = [n for n, c in seen.items() if c > 1]
    if dupes:
        sys.exit(f'duplicate AI design names for {race}: {dupes[:5]}')
    return out


def defenders():
    """The FULL node list; pool-full.json is the authoritative pool the builder wrote."""
    d = json.load(open(os.path.join(DATA, 'pool-full.json')))
    nodes = d.get('nodes') or []
    out = [n['name'] if isinstance(n, dict) else n for n in nodes]
    if not out:
        sys.exit('pool-full.json has no nodes; run `erapool.py build --era all` first')
    return out


def view(path, cat, hulls):
    """What the matcher compares: module signature, stance, and the role the game would assign."""
    d = signature.parse(path)
    pile = signature.pile(d)
    hull = roleof.hull_record(d['hull'], hulls)
    role = d['role']
    if hull:
        role, _ = roleof.design_role(pile, cat, roleof.hull_cells(hull, cat, pile),
                                     hull_role=hull['role'], declared=d['role'], name=d['name'])
    return dict(name=d['name'] or os.path.basename(path)[:-len('.design')],
                sig=signature.module_signature(d), stance=d.get('stance') or 'ShortRange',
                role=role, hull=d['hull'])


def sig_matches(att, dfn, reps, tag):
    """Pair each attacker down a fallback chain: same pile and stance, same pile, same role.

    Owner, 2026-11-27: "if you can not find a sig match use any other target design with the same
    role." The rungs are ordered by how much they hold constant - the stance matters as much as the
    modules (the same pile brawling and kiting are different ships), so it is tried before dropping
    to the pile alone, and both come before falling back to the role.
    """
    import collections
    exact, by_sig, by_role = collections.defaultdict(list), collections.defaultdict(list), \
        collections.defaultdict(list)
    for dv in dfn:
        exact[(dv['sig'], dv['stance'])].append(dv)
        by_sig[dv['sig']].append(dv)
        by_role[dv['role']].append(dv)

    lines, missed = [], []
    rungs = collections.Counter()
    for a in att:
        picks, rung = [], None
        for name, table, key in (('sig+stance', exact, (a['sig'], a['stance'])),
                                 ('sig', by_sig, a['sig']),
                                 ('role', by_role, a['role'])):
            cand = [d for d in table.get(key, []) if d['name'] != a['name']]
            if cand:
                picks, rung = cand, name
                break
        if not picks:
            missed.append(a['name'])
            continue
        rungs[rung] += 1
        for d in picks:
            lines += [f"{a['name']}|{d['name']}|{tag}"] * reps
    print('matched attackers by rung: ' + ', '.join(f'{k} {v}' for k, v in rungs.most_common()))
    if missed:
        print(f'  {len(missed)} attackers matched nothing (no pile, no role): {missed[:3]}')
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--race', default='Terran', help='AI designs of this race attack')
    ap.add_argument('--reps', type=int, default=1)
    ap.add_argument('--tag', default='full')
    ap.add_argument('--out', default=os.path.join(DATA, 'arena-ai-first-run.txt'))
    ap.add_argument('--match', choices=('all', 'sig'), default='all',
                    help="all = every attacker meets every defender; sig = signature match, "
                         "then same pile, then any design with the same role")
    args = ap.parse_args()

    att, dfn = attackers(args.race), defenders()
    if args.match == 'sig':
        cat = erapool.read_catalog()
        hulls = erapool.read_era(erapool.ERA)[4]
        av = [view(os.path.join(PROTO, a + '.design'), cat, hulls) for a in att]
        dn = [view(n['design'], cat, hulls) for n in json.load(
            open(os.path.join(DATA, 'pool-full.json')))['nodes']]
        lines = sig_matches(av, dn, args.reps, args.tag)
    else:
        # Defender-major so each 400-line arena chunk holds many different attackers rather than a
        # couple of them repeated against the whole grid - a map with diverse matchups does not put
        # every standby ship in one stance at the same distance.
        lines = [f'{a}|{d}|{args.tag}' for _ in range(args.reps) for d in dfn for a in att]
    with open(args.out, 'w') as fh:
        fh.write('\n'.join(lines) + '\n')

    print(f'attackers {len(att)} ({args.race} AI designs)  defenders {len(dfn)}  reps {args.reps}')
    print(f'flights {len(lines)}  distinct pairs {len(set(lines))}')
    print(f'wrote {args.out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
