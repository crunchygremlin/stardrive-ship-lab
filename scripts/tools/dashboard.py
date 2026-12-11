#!/usr/bin/env python3
"""Live HTML dashboard for a flying arena run.

Reads the pair indices the TestRunner writes (<root>/inst*/combat-data/arena-*.json), aggregates
them per defender design, and rewrites one self-contained HTML page. The page reloads itself every
5 s (meta refresh), so `--watch 5` plus an open tab is all the "auto update" needs - no server.

    python3 tools/dashboard.py --watch 5            # keeps rewriting dashboard.html
    python3 tools/dashboard.py                      # one shot, for a check

Every finished map is parsed once and digested into dashboard-cache.json, so a 40,000-flight run
costs a few new files per refresh instead of re-reading tens of gigabytes.
"""
import argparse
import glob
import html
import json
import os
import re
import time
from collections import Counter, defaultdict

DATA = os.environ.get('STARDRIVE_DATA', '/mnt/fire/StarDrive/combat-data')
PROTO = os.environ.get('STARDRIVE_PROTO', '/mnt/fire/StarDrive/game/Content/ShipDesigns/Prototypes')
WEAPON_TYPES = {'MainGun', 'Turret', 'MissileLauncher', 'Bomb', 'Drone'}
STANCE_WORDS = ('ShortRange', 'Artillery', 'AttackRuns')


def catalog_types():
    out = {}
    try:
        for line in open(os.path.join(DATA, 'catalog.txt'), errors='ignore'):
            if line.startswith('MODULE|'):
                p = line.split('|')
                if len(p) > 3:
                    out[p[1]] = p[2]
    except OSError:
        pass
    return out


def design_info(name, types):
    """Weapons and hull facts straight out of the .design file, so the page can name the gun."""
    path = os.path.join(PROTO, name + '.design')
    info = {'guns': Counter(), 'cells': 0, 'hull': '', 'role': ''}
    try:
        txt = open(path, errors='ignore').read()
    except OSError:
        return info
    m = re.search(r'^ModuleUIDs=(.*)$', txt, re.M)
    if m:
        uids = [u.strip() for u in m.group(1).split(';') if u.strip()]
        for u in uids:
            if types.get(u) in WEAPON_TYPES:
                info['guns'][u] += 1
    m = re.search(r'^Modules=(\d+)', txt, re.M)
    if m:
        info['cells'] = int(m.group(1))
    info['hull'] = (re.search(r'^Hull=(.*)$', txt, re.M) or [None, ''])[1].strip() if re.search(r'^Hull=(.*)$', txt, re.M) else ''
    info['role'] = (re.search(r'^Role=(.*)$', txt, re.M) or [None, ''])[1].strip() if re.search(r'^Role=(.*)$', txt, re.M) else ''
    return info


def signature(name):
    """`FULL <hull> <family> <defence> <stance>` - the choice triple the net is meant to make."""
    parts = name.split()
    if len(parts) >= 5 and parts[0] == 'FULL':
        return {'hull': parts[1], 'family': parts[2], 'defence': parts[3], 'stance': parts[4]}
    return {'hull': parts[1] if len(parts) > 1 else '?', 'family': '—', 'defence': '—', 'stance': '—'}


def digest_file(path):
    """One finished map -> the counters the page needs. Cached by (path, size)."""
    try:
        d = json.load(open(path))
    except (OSError, ValueError):
        return None
    defenders = defaultdict(lambda: [0, 0, 0, 0.0, 0.0, 0.0, 0])
    a_win = b_win = tie = 0
    for p in d.get('pairs', []):
        w = p.get('winner') or ''
        name = p.get('defenderDesign') or '?'
        r = defenders[name]
        r[6] += 1
        if w.startswith('B:'):
            r[0] += 1
            b_win += 1
        elif w.startswith('A:'):
            r[1] += 1
            a_win += 1
        else:
            r[2] += 1
            tie += 1
        r[3] += p.get('taken') or 0.0      # damage our design dealt
        r[4] += p.get('dealt') or 0.0      # damage our design took
        r[5] += p.get('costB') or 0.0
    return {'flights': len(d.get('pairs', [])), 'A': a_win, 'B': b_win, 'T': tie,
            'defenders': {k: v for k, v in defenders.items()}}


def load_cache(path, files):
    cache = {}
    try:
        cache = json.load(open(path))
    except (OSError, ValueError):
        cache = {}
    fresh, parsed = {}, 0
    for f in files:
        try:
            size = os.path.getsize(f)
        except OSError:
            continue
        key = os.path.basename(f)
        hit = cache.get(key)
        if hit and hit.get('size') == size:
            fresh[key] = hit
            continue
        dig = digest_file(f)
        if dig is None:
            continue
        dig['size'] = size
        dig['mtime'] = os.path.getmtime(f)
        fresh[key] = dig
        parsed += 1
    json.dump(fresh, open(path, 'w'))
    return fresh, parsed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=os.environ.get('STARDRIVE_RUN_ROOT', '/mnt/fire/sdrun-run1'))
    ap.add_argument('--out', default=os.path.join(DATA, 'dashboard.html'))
    ap.add_argument('--spec', default=os.path.join(DATA, 'arena-ai-first-run.txt'))
    ap.add_argument('--watch', type=float, default=0.0, help='seconds between rewrites (0 = once)')
    args = ap.parse_args()

    types = catalog_types()
    cache_path = os.path.join(args.root, 'dashboard-cache.json')
    try:
        total = sum(1 for line in open(args.spec) if line.strip() and not line.startswith('#'))
    except OSError:
        total = 0

    while True:
        files = sorted(glob.glob(os.path.join(args.root, 'inst*', 'combat-data', 'arena-*.json')))
        cache, parsed = load_cache(cache_path, files)
        agg = defaultdict(lambda: [0, 0, 0, 0.0, 0.0, 0.0, 0])
        flights = a_win = b_win = tie = 0
        times = []
        for dig in cache.values():
            flights += dig['flights']
            a_win += dig['A']
            b_win += dig['B']
            tie += dig['T']
            if dig.get('mtime'):
                times.append(dig['mtime'])
            for name, v in dig['defenders'].items():
                r = agg[name]
                for i in range(7):
                    r[i] += v[i]

        rows = []
        for name, (w, l, t, dealt, recv, cost, n) in agg.items():
            sig = signature(name)
            info = design_info(name, types)
            guns = ', '.join(f'{u} ×{c}' for u, c in info['guns'].most_common(3)) or '<span class=bad>no weapon module</span>'
            rows.append({'name': name, 'sig': sig, 'w': w, 'l': l, 't': t, 'n': n,
                         'rate': (w + 0.5 * t) / n if n else 0.0,
                         'dealt': dealt / n if n else 0, 'recv': recv / n if n else 0,
                         'per_cost': dealt / cost if cost else 0, 'guns': guns,
                         'cells': info['cells'], 'fired': dealt > 0})

        ranked = sorted((r for r in rows if r['n'] >= 5), key=lambda r: -r['rate'])
        best, worst = ranked[:5], ranked[-5:]
        mute = [r for r in rows if r['n'] >= 5 and r['dealt'] == 0]
        decisive = a_win + b_win
        elapsed = (time.time() - min(times)) if times else 0
        rate = flights / elapsed if elapsed > 0 else 0
        eta = (total - flights) / rate if rate > 0 and total > flights else 0

        def bar(frac, color='#4ea1ff'):
            pct = max(0.0, min(1.0, frac)) * 100
            return f'<div class=bar><i style="width:{pct:.1f}%;background:{color}"></i></div>'

        def row_html(r, rank):
            s = r['sig']
            cls = '' if r['fired'] else ' class=mute'
            return (f'<tr{cls}><td class=rk>{rank}</td><td><b>{html.escape(r["name"])}</b>'
                    f'<div class=sub>{s["hull"]} · {s["family"]} weapon · {s["defence"]} · '
                    f'{s["stance"]} stance · {r["cells"]} cells</div>'
                    f'<div class=sub>guns: {r["guns"]}</div></td>'
                    f'<td class=num>{r["w"]}–{r["l"]}–{r["t"]}'
                    f'<div class=sub>of {r["n"]}</div></td>'
                    f'<td class=num>{100 * r["rate"]:.0f}%{bar(r["rate"], "#38d07a" if r["rate"] > .5 else "#e0672f")}</td>'
                    f'<td class=num>{r["dealt"]:,.0f}<div class=sub>{r["per_cost"]:,.2f} /cost</div></td>'
                    f'<td class=num>{r["recv"]:,.0f}</td></tr>')

        table_head = ('<tr><th>#</th><th>design &amp; signature</th><th>win–loss–tie</th>'
                      '<th>win rate</th><th>damage dealt</th><th>damage taken</th></tr>')

        mute_rows = ''.join(
            f'<li><b>{html.escape(r["name"])}</b> — 0 damage in {r["n"]} flights, took '
            f'{r["recv"]:,.0f} per flight ({r["guns"]})</li>' for r in sorted(mute, key=lambda r: -r['n'])[:8]) \
            or '<li class=good>none — every design has landed damage</li>'

        page = f"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta http-equiv=refresh content=5>
<title>StarDrive design lab</title>
<style>
:root{{color-scheme:dark}}
body{{background:#0e1116;color:#dfe6ef;font:14px/1.45 system-ui,-apple-system,Segoe UI,sans-serif;margin:0;padding:28px;max-width:1180px}}
h1{{font-size:20px;margin:0 0 4px}} h2{{font-size:15px;margin:28px 0 10px;color:#9fb3c8;text-transform:uppercase;letter-spacing:.08em}}
.mono{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace}}
.sub{{color:#8798ab;font-size:12px;margin-top:2px}}
.bar{{background:#1b2230;border-radius:4px;height:6px;margin-top:6px;overflow:hidden}}
.bar i{{display:block;height:100%}}
table{{border-collapse:collapse;width:100%;margin-top:6px}}
th{{text-align:left;font-weight:600;color:#8798ab;font-size:12px;border-bottom:1px solid #232c3a;padding:6px 8px}}
td{{border-bottom:1px solid #1a222e;padding:8px;vertical-align:top}}
td.num{{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}}
td.rk{{color:#5f7286;width:28px}}
tr.mute td{{opacity:.62}}
.bad{{color:#ff7a5c}} .good{{color:#4fd18b}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin-top:10px}}
.card{{background:#141a23;border:1px solid #1e2735;border-radius:10px;padding:14px}}
.card b{{font-size:22px;display:block;margin-bottom:2px}}
ul{{margin:6px 0 0 18px;padding:0}} li{{margin:5px 0}}
code{{background:#1b2230;padding:1px 5px;border-radius:4px;font-size:12px}}
</style></head><body>
<h1>StarDrive design lab <span class=sub>· live, updates every 5 s</span></h1>
<div class=sub>page built {time.strftime('%H:%M:%S')} · {len(cache)} maps parsed · {parsed} new this refresh</div>

<h2>run progress</h2>
<div class=grid>
<div class=card><b>{flights:,}</b><div class=sub>flights flown of {total:,} ({100 * flights / total if total else 0:.1f}%)</div>{bar(flights / total if total else 0)}</div>
<div class=card><b>{rate:.0f}/s</b><div class=sub>flights per second (since first map)</div></div>
<div class=card><b>{eta / 60:.0f} min</b><div class=sub>estimated time left</div></div>
<div class=card><b>{len(rows)}</b><div class=sub>candidate designs seen so far</div></div>
</div>

<h2>who is winning</h2>
<div class=grid>
<div class=card><b>{(100 * b_win / decisive) if decisive else 0:.0f}%</b><div class=sub>our designs beat the AI ships ({b_win:,} of {decisive:,} decided fights)</div></div>
<div class=card><b>{(100 * a_win / decisive) if decisive else 0:.0f}%</b><div class=sub>the AI ships beat our designs ({a_win:,})</div></div>
<div class=card><b>{tie:,}</b><div class=sub>ties (even trade at the cap, or neither side fired)</div></div>
</div>

<h2>top 5 designs by win rate (at least 5 fights)</h2>
<table>{table_head}{''.join(row_html(r, i + 1) for i, r in enumerate(best))}</table>

<h2>worst 5 (same table, read the other way)</h2>
<table>{table_head}{''.join(row_html(r, f'<span class=bad>{i + 1}</span>') for i, r in enumerate(worst))}</table>

<h2>never fired — these look like a builder bug, not a matchup</h2>
<ul>{mute_rows}</ul>

<h2>what is being tested (ELI5)</h2>
<ul>
<li><b>Attacker = the AI's own ships.</b> 244 ships the game's AI builds for itself (Terran only, this
run). They are the opponent: the net has to design ships that beat what the game actually fields.</li>
<li><b>Defender = our candidate designs.</b> 168 of them: every combination of 7 hulls × 4 weapon
families × 2 defences × 3 stances. Each one is flown once against each AI ship.</li>
<li><b>One fight</b> = two ships spawned {1_300:,}-ish units apart (about 10 s of flying at full speed), 120 s
clock, standard game AI flying both. If nobody dies, the side that dealt 10× the other's damage wins.</li>
<li><b>An "edge"</b> is one attacker/defender pair. This run is {total:,} edges: 244 × 168.</li>
</ul>

<h2>terms, in plain words</h2>
<table>
<tr><th>term</th><th>means</th></tr>
<tr><td><b>signature</b></td><td>The three choices that make a design what it is: weapon
<b>family</b> (kinetic/energy/beam/guided), <b>defence</b> (plate armour vs shields) and combat
<b>stance</b>. Read straight off the name: <code>FULL Battleship kinetic plate ShortRange</code>.</td></tr>
<tr><td><b>stance</b></td><td>How the ship fights. <b>ShortRange</b> = close in and brawl.
<b>Artillery</b> = stay at the edge of your own range. <b>AttackRuns</b> = dive in, shoot, loop out.</td></tr>
<tr><td><b>family</b></td><td>What kind of gun it carries. kinetic = fast-firing cannon, energy =
energy bolts, beam = continuous beams, guided = missiles/torpedoes.</td></tr>
<tr><td><b>defence</b></td><td><b>plate</b> = slabs of armour, tough against beams and cannons but no
regeneration. <b>shield</b> = regenerating bubble, strong until it is knocked down.</td></tr>
<tr><td><b>win rate</b></td><td>Wins ÷ fights, with a tie counted as half. 50% means it is a coin flip
against the AI ships, 100% means it never lost one.</td></tr>
<tr><td><b>tie</b></td><td>The 120 s clock ran out with neither side clearly ahead (less than a 10:1
damage gap). Not a win and not a loss.</td></tr>
<tr><td><b>damage dealt / taken</b></td><td>Average damage this ship gave / received per fight. A
ship that deals damage but loses is still telling you something.</td></tr>
<tr><td><b>/cost</b></td><td>Damage dealt divided by the ship's build cost, so a cheap ship that does
real damage scores well. This is what "good value" looks like numerically.</td></tr>
<tr><td><b>AI ship</b></td><td>A design the game's own AI built (<code>AI …</code> in the design list).
Weaker but real: it is what a player actually meets.</td></tr>
<tr><td><b>FULL pool</b></td><td>Our designs, built with every module unlocked at once — the best
possible parts, not what an empire can afford early.</td></tr>
</table>
<div class=sub style="margin-top:18px">data: {args.root}/inst*/combat-data/arena-*.json · driver log:
{args.root}.fly.log · this page: {args.out}</div>
</body></html>"""
        with open(args.out, 'w') as fh:
            fh.write(page)
        print(f'{time.strftime("%H:%M:%S")} flights {flights:,}/{total:,} designs {len(rows)} '
              f'maps {len(cache)} (+{parsed}) -> {args.out}', flush=True)
        if args.watch <= 0:
            return 0
        time.sleep(args.watch)


if __name__ == '__main__':
    raise SystemExit(main())
