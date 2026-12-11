#!/usr/bin/env python3
"""Split the duel matrix into shards, run them concurrently, stitch the results back.

    python3 shard.py plan   --pool pool-e5.json --shards 12 --mode arena
    python3 shard.py check  --manifest shards-pool-e5.json
    python3 shard.py stitch --manifest shards-pool-e5.json

plan    enumerates every ordered pair of a pool, deals them round-robin into N shard specs and
        writes `shards-<tag>.json`. `--mode arena` writes `attacker|defender|tag`, one map per
        spec, which is the fast path: the arena spawns every pair at once and simulates them
        together. `--mode matrix` writes `attacker|defender|reps|tag`, which runs one duel at a
        time and is roughly two orders of magnitude slower per flight.
check   re-reads the specs and proves every ordered pair appears exactly once, shards balanced.
stitch  reads `log-<tag>-s*.txt` (PASS/FAIL per flight), checks every pair at the expected count,
        and writes `index-<tag>.json` with the duel glob that `nnshape.py export` takes. The logs
        are read instead of the duel JSONs because a full matrix is 460 GB of per-flight files.

Pairs are dealt round-robin, not in contiguous blocks, so every shard gets a mix of hulls: fight
length depends on the matchup, and contiguous slices would hand one shard all the timeouts.
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

DATA = os.environ.get('STARDRIVE_DATA', '/mnt/fire/StarDrive/combat-data')
LINE = re.compile(r'^(PASS|FAIL)\s+(.+?) vs (.+?) \[(.+?)\](?: #(\d+))?')


def designs_of(pool):
    d = json.load(open(pool))
    return [os.path.splitext(os.path.basename(n['design']))[0] for n in d['nodes']]


def ordered_pairs(names):
    return [(a, b) for a in names for b in names if a != b]


def cmd_plan(args):
    names = designs_of(args.pool)
    pairs = ordered_pairs(names)
    if args.limit:
        pairs = pairs[:args.limit]
    tag = args.tag or os.path.splitext(os.path.basename(args.pool))[0]
    shards = [[] for _ in range(args.shards)]
    for i, p in enumerate(pairs):
        shards[i % args.shards].append(p)
    specs = []
    for i, s in enumerate(shards):
        path = os.path.join(DATA, f'spec-{tag}-s{i}.txt')
        with open(path, 'w') as f:
            for a, b in s:
                if args.mode == 'arena':
                    f.write(f'{a}|{b}|{tag}-s{i}\n')
                else:
                    f.write(f'{a}|{b}|{args.reps}|{tag}-s{i}\n')
        specs.append(os.path.basename(path))
    manifest = dict(tag=tag, mode=args.mode, pool=os.path.abspath(args.pool), designs=names,
                    reps=args.reps if args.mode == 'matrix' else 1, shards=args.shards,
                    pairs=len(pairs), per_shard=[len(s) for s in shards], specs=specs)
    path = os.path.join(DATA, f'shards-{tag}.json')
    with open(path, 'w') as f:
        json.dump(manifest, f, indent=1)
    print(f'{len(names)} designs -> {len(pairs):,} ordered pairs in {args.shards} shards '
          f'({args.mode})')
    print(f'  per shard: {min(manifest["per_shard"])}-{max(manifest["per_shard"])} pairs')
    print(f'  flights: {len(pairs) * manifest["reps"]:,}')
    print(f'  wrote {len(specs)} specs + {os.path.basename(path)}')
    print(f'  run: bash tools/shard-run.sh {" ".join(specs[:2])}{" ..." if len(specs) > 2 else ""}')
    return 0


def pairs_in_spec(path):
    out = []
    with open(path) as f:
        for line in f:
            parts = line.rstrip('\n').split('|')
            if len(parts) < 3:
                print(f'  bad line in {os.path.basename(path)}: {line.rstrip()}')
                return None
            out.append((parts[0], parts[1]))
    return out


def cmd_check(args):
    m = json.load(open(args.manifest))
    expected = collections.Counter(ordered_pairs(m['designs']))
    seen = collections.Counter()
    per = []
    for spec in m['specs']:
        got = pairs_in_spec(os.path.join(DATA, spec))
        if got is None:
            return 1
        seen.update(got)
        per.append(len(got))
    dup = [p for p, c in seen.items() if c > 1]
    missing = [p for p in expected if p not in seen]
    extra = [p for p in seen if p not in expected]
    ok = not dup and not missing and not extra and len(seen) == m['pairs']
    print(f'{len(m["specs"])} specs, {sum(per):,} pairs listed, {len(seen):,} unique')
    print(f'  balanced: {min(per)}-{max(per)} per shard')
    print(f'  duplicated {len(dup)}, missing {len(missing)}, unexpected {len(extra)}')
    for p in (dup[:3] + missing[:3] + extra[:3]):
        print(f'    {p[0]} vs {p[1]}')
    print('  OK - every ordered pair exactly once' if ok else '  FAIL')
    return 0 if ok else 1


def cmd_stitch(args):
    m = json.load(open(args.manifest))
    tag = m['tag']
    logs = sorted(glob.glob(os.path.join(args.dir, f'log-{tag}-s*.txt')))
    want = m['pairs'] * m['reps']
    passed = collections.Counter()
    failed = collections.Counter()
    total = 0
    for path in logs:
        with open(path, errors='replace') as f:
            for line in f:
                mm = LINE.match(line.strip())
                if not mm:
                    continue
                kind, a, b = mm.group(1), mm.group(2), mm.group(3)
                (passed if kind == 'PASS' else failed)[(a, b)] += 1
                total += 1
    if not total:
        print(f'no PASS/FAIL lines in {len(logs)} log-{tag}-s*.txt files under {args.dir}')
        return 2
    expected = {p: m['reps'] for p in ordered_pairs(m['designs'])}
    short = [p for p, n in expected.items() if passed[p] < n]
    extra = [p for p in list(passed) + list(failed) if p not in expected]
    flights = sum(passed.values())
    print(f'{len(logs)} of {m["shards"]} shard logs, {total:,} flights, {flights:,} passed, '
          f'{sum(failed.values()):,} failed')
    print(f'  pairs covered {sum(1 for p in expected if passed[p]):,}/{len(expected):,}'
          f'  short {len(short)}  unexpected {len(extra)}')
    for p in short[:5]:
        print(f'    short {p[0]} vs {p[1]} ({passed[p]}/{expected[p]})')
    duels = glob.glob(os.path.join(args.dir, f'duel-{tag}-s*-*.json'))
    index = dict(tag=tag, mode=m['mode'], manifest=os.path.abspath(args.manifest),
                 shards=len(logs), flights=flights, flights_failed=sum(failed.values()),
                 flights_expected=want, complete=not short and not extra,
                 logs=[os.path.basename(p) for p in logs],
                 duel_files=len(duels), duel_glob=f'duel-{tag}-s*-*.json',
                 control_glob=f'arena-{tag}-s*.json')
    out = os.path.join(DATA, f'index-{tag}.json')
    with open(out, 'w') as f:
        json.dump(index, f, indent=1)
    print(f'  {len(duels):,} duel files, wrote {os.path.basename(out)} - export with:')
    print(f'    python3 tools/nnshape.py export {index["duel_glob"]} --out nn/{tag}')
    return 0 if index['complete'] else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest='cmd', required=True)

    p = sub.add_parser('plan', help='write N shard specs + manifest')
    p.add_argument('--pool', required=True)
    p.add_argument('--shards', type=int, default=4)
    p.add_argument('--mode', default='arena', choices=('arena', 'matrix'))
    p.add_argument('--reps', type=int, default=20, help='matrix mode only')
    p.add_argument('--tag', default='')
    p.add_argument('--limit', type=int, default=0, help='only the first N pairs (smoke tests)')
    p.set_defaults(func=cmd_plan)

    c = sub.add_parser('check', help='prove the specs cover every pair once')
    c.add_argument('--manifest', required=True)
    c.set_defaults(func=cmd_check)

    s = sub.add_parser('stitch', help='verify the run logs and write the export index')
    s.add_argument('--manifest', required=True)
    s.add_argument('--dir', default=DATA)
    s.set_defaults(func=cmd_stitch)

    args = ap.parse_args()
    return args.func(args)


if __name__ == '__main__':
    sys.exit(main())
