#!/usr/bin/env python3
"""Walk one evolution lineage to completion: screen the pool's designs for a hull, then let
evolve.py mutate the winner for as many generations as it keeps improving.

The screen matters because a design in the pool is not proof of a design that fights. At the
full tree the best-fitting module on a 42-cell hull is often a mount that never lands a hit
(HVVulcanCannon measured 0 damage in 4 of 4 flights), and nothing in the build checks for
that. So round zero flies every stance-carrying pool design for the hull against a few
anchors on one map, and evolve.py ranks the result: the elite is whichever shot actually
exchanged damage, not whichever one looked best on paper.

One generation is nine designs and costs about five seconds of simulation, so the number of
generations is set by whether the walk still finds anything. The stop rule is `--plateau`
generations without a `--gain` improvement, capped at `--max-gens`. Every design written
stays on disk, so a stopped lineage is still a set of distinct ships.

    python3 lineage.py seeds --hull Battleship        # what the screen would fly
    python3 lineage.py run --hull Battleship          # one lineage, stop rule applies
    python3 lineage.py run --hull all --max-gens 8    # every pool hull
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
TOOLS = os.path.join(DATA, 'tools')
DESIGNS = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes')
RUNNER = os.path.join(ROOT, 'UnitTests/bin/Debug/_runner')
POOL = os.path.join(TOOLS, 'pools/full')

# The pool hulls that can fight, smallest first. Fighter and station roles exist but cannot be
# duel nodes; the civil roles (freighter, colony, troop, scout) have no Terran hull at all.
HULLS = ['Hunter', 'Gunboat', 'Heavy Gunboat', 'Military Transport',
         'LightCruiser', 'Light Carrier', 'Battleship', 'Dreadnought']

STANCES = ('ShortRange', 'Artillery', 'AttackRuns')

# Anchors, in preference order, taken from the hull's own designs: a corvette cannot catch a
# battleship, so a cross-hull anchor screens nothing. Guided first because those mounts are the
# ones measured to land hits on every hull so far; the rest are fallbacks.
ANCHOR_PREF = [('ShortRange', 'guided', 'plate'), ('ShortRange', 'guided', 'shield'),
               ('Artillery', 'guided', 'plate'), ('ShortRange', 'beam', 'plate')]

# Fight length needed for the geometry, not the weapons: at full tech a capital closes 24,000
# units far slower than a corvette, and a 100 s cap left every battleship duel idle.
SECONDS = {'Hunter': 150, 'Gunboat': 150, 'Heavy Gunboat': 150, 'Military Transport': 200,
           'LightCruiser': 200, 'Light Carrier': 220, 'Battleship': 260, 'Dreadnought': 320}


def pool_specs():
    """Designs the pool actually built: a spec whose .design exists on disk."""
    out = []
    for path in sorted(glob.glob(os.path.join(POOL, '*.json'))):
        spec = json.load(open(path))
        if os.path.exists(os.path.join(DESIGNS, spec['name'] + '.design')):
            out.append((path, spec))
    return out


def parse_name(name):
    """`FULL Heavy Gunboat kinetic shield ShortRange` -> (hull, [family, defence, stance])."""
    body = name[len('FULL '):] if name.startswith('FULL ') else name
    for hull in sorted(HULLS, key=len, reverse=True):
        if body.startswith(hull + ' '):
            return hull, body[len(hull) + 1:].split()
    return None, body.split()


def hull_specs(hull, specs):
    """Only the stance-carrying designs: the stance-less leftovers are the stale 56."""
    out = []
    for path, spec in specs:
        h, rest = parse_name(spec['name'])
        if h == hull and len(rest) >= 3 and rest[2] in STANCES:
            out.append((path, spec))
    return out


def starter_anchor():
    """A low-tech design any pool ship can hurt, used as the last anchor: four hulls at the
    full tree could not damage their own class inside the time limit, so without this the
    ranking has nothing but void rows and the walk cannot start."""
    for name in ('Talon Slayer mk1', 'Talon Slayer mk1-e1', 'Terran-Prototype'):
        if os.path.exists(os.path.join(DESIGNS, name + '.design')):
            return name
    return None


def anchors(hull, specs, count=2):
    """Same-hull anchors, so both sides can actually reach each other."""
    picks = []
    for stance, fam, defence in ANCHOR_PREF:
        for _, spec in hull_specs(hull, specs):
            if spec['name'] in picks:
                continue
            _, rest = parse_name(spec['name'])
            if rest[:3] == [fam, defence, stance]:
                picks.append(spec['name'])
                break
        if len(picks) >= count:
            break
    return picks


def fly(spec_path, log_path, seconds):
    env = dict(os.environ,
               STARDRIVE_COMBAT_SECONDS=str(seconds),
               STARDRIVE_LOG_FILE=f'/tmp/blackbox-lineage-{os.getpid()}.log',
               NOBUILD='1')
    with open(log_path, 'w') as log:
        proc = subprocess.run(['./run.sh', 'arena', spec_path], cwd=RUNNER, env=env,
                              stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    text = open(log_path, errors='replace').read()
    return proc.returncode == 0 and 'PASS  arena' in text, text


def evolve(round_tag, specs_dir, out_dir, tag):
    proc = subprocess.run([sys.executable, os.path.join(TOOLS, 'evolve.py'),
                           '--round', round_tag, '--specs', specs_dir,
                           '--out', out_dir, '--tag', tag],
                          capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def elite_of(text):
    m = re.search(r'== elite: (.+?) \(fitness (-?[\d.]+)\)', text)
    return (m.group(1), float(m.group(2))) if m else (None, None)


def round_tag_for(hull):
    return 'l' + re.sub(r'[^a-z0-9]', '', hull.lower())[:6]


def run_lineage(hull, args):
    tag = round_tag_for(hull)
    specs = pool_specs()
    candidates = hull_specs(hull, specs)
    anchors_ = anchors(hull, specs)
    weak = starter_anchor()
    if weak and weak not in anchors_:
        anchors_ += [weak]
    seconds = args.seconds or SECONDS.get(hull, 240)
    if not candidates or len(anchors_) < 2:
        print(f'== {hull}: {len(candidates)} designs or {len(anchors_)} anchors, skipped')
        return None

    print(f'== {hull}: screening {len(candidates)} designs against {len(anchors_)} anchors '
          f'({", ".join(anchors_)})')
    spec0 = os.path.join(DATA, f'arena-{tag}0.txt')
    with open(spec0, 'w') as f:
        for _, spec in candidates:
            for anchor in anchors_:
                f.write(f'{spec["name"]}|{anchor}|{tag}0\n')

    # The arena prints one line per pair only while the map holds 64 fights or fewer, so the
    # screen has to stay under that to be readable; the ranking itself comes from the JSONs.
    readable = len(candidates) * len(anchors_) <= 64
    ok, text = fly(spec0, os.path.join(DATA, f'log-{tag}0.txt'), seconds)
    if not ok:
        # The arena asserts that some pair drew blood. That assertion is the screen's own
        # answer, so read the ranking instead of aborting: evolve reports a void round.
        print(f'   screen: no pair exchanged damage at {seconds}s, the ranking decides')

    engaged = 0
    if readable:
        for line in text.split('\n'):
            m = re.search(r'\[(\d+)\] (.+?) vs .+?: (.+?) in [\d.]+s \(.+?\), (\d+) damage ticks', line)
            if m and int(m.group(4)) > 0:
                engaged += 1
                print(f'   engaged  {m.group(2)}: {m.group(4)} ticks')
    print(f'   screen: {engaged if readable else "?"} of '
          f'{len(candidates) * len(anchors_)} pairs exchanged damage')

    prev_tag, prev_specs, void = f'{tag}0', POOL, False
    best, stale, history = None, 0, []
    for gen in range(1, args.max_gens + 1):
        new_tag, out_dir = f'{tag}g{gen}', f'lin-{tag}-g{gen}'
        rc, out = evolve(prev_tag, prev_specs, out_dir, new_tag)
        if rc != 0:
            if 'every fight in this round was void' in out:
                # A void round is a dead mutation, not a dead lineage: the designs from the
                # generations that did fly are still valid data, so keep them.
                print(f'   gen {gen}: round was void, keeping {len(history)} generations')
                void = True
                break
            print(f'   gen {gen}: evolve failed')
            print('\n'.join(out.strip().split('\n')[-8:]))
            break
        elite, fitness = elite_of(out)
        if elite is None:
            print(f'   gen {gen}: no elite in evolve output')
            print('\n'.join(out.strip().split('\n')[-8:]))
            break

        spec = os.path.join(DATA, f'arena-{new_tag}.txt')
        ok, text = fly(spec, os.path.join(DATA, f'log-{new_tag}.txt'), seconds)
        if not ok:
            print(f'   gen {gen}: arena failed; last lines:')
            print('\n'.join(text.strip().split('\n')[-6:]))
            break

        made = len(glob.glob(os.path.join(TOOLS, out_dir, '*.json')))
        history.append(dict(gen=gen, elite=elite, fitness=fitness, designs=made))
        print(f'   gen {gen:>2}: elite {elite!r} fitness {fitness:.2f}, {made} designs')

        if best is None or fitness > best * (1 + args.gain):
            best = fitness if best is None else max(best, fitness)
            stale = 0
        else:
            stale += 1
            if stale >= args.plateau:
                print(f'   plateau: no +{args.gain:.0%} in {stale} generations, stopping')
                break

        prev_tag, prev_specs = new_tag, out_dir

    designs = sum(h['designs'] for h in history)
    print(f'== {hull}: {len(history)} generations, {designs} designs, '
          f'best fitness {best if best is None else round(best, 2)}')
    return dict(hull=hull, tag=tag, candidates=len(candidates), anchors=anchors_,
                void=void, generations=history)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)

    s = sub.add_parser('seeds')
    s.add_argument('--hull', default=None)

    r = sub.add_parser('run')
    r.add_argument('--hull', default='all', help='a pool hull name, or all')
    r.add_argument('--max-gens', type=int, default=12)
    r.add_argument('--plateau', type=int, default=2)
    r.add_argument('--gain', type=float, default=0.02)
    r.add_argument('--seconds', type=int, default=0, help='0 = per-hull default')
    r.add_argument('--index', default=os.path.join(DATA, 'lineages.json'))

    args = ap.parse_args()
    specs = pool_specs()

    if args.cmd == 'seeds':
        for hull in ([args.hull] if args.hull else HULLS):
            got = hull_specs(hull, specs)
            print(f'{hull:<18} {len(got):>2} designs, anchors {anchors(hull, specs)}')
        return 0

    hulls = HULLS if args.hull == 'all' else [args.hull]
    index, failed = [], []
    if os.path.exists(args.index):
        try:
            index = json.load(open(args.index))
        except json.JSONDecodeError:
            index = []
    done = {r['hull'] for r in index}
    for hull in hulls:
        if hull in done:
            print(f'== {hull}: already in {os.path.basename(args.index)}, skipped')
            continue
        result = run_lineage(hull, args)
        if result is None:
            failed.append(hull)
            continue
        index = [r for r in index if r['hull'] != hull] + [result]
        json.dump(index, open(args.index, 'w'), indent=2)

    print(f'\n== lineages in {os.path.basename(args.index)}: {len(index)}')
    if failed:
        print(f'== skipped: {", ".join(failed)}')
    return 0 if not failed else 1


if __name__ == '__main__':
    sys.exit(main())
