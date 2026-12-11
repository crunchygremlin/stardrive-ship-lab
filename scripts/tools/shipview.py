#!/usr/bin/env python3
"""Draw a set of .design files as one self-contained HTML page.

    python3 tools/shipview.py --out shipview.html
    python3 tools/shipview.py --designs "E1 HvyGB artillery" "E1 Gunboat brawl"

The page is for looking, not for deciding: it lays the hull grid out cell by cell, colours each
placed module by class, and then puts the numbers that explain a zero-damage run next to the
ship that produced them. The three numbers that matter are per-shot power (`powerfire`), gun
range (`range`) and how close the fight actually got (`Distance` in the duel samples). A gun
fires only when `powerfire` fits the ship's power store and the range covers the approach; the
run that motivated this page had three designs with no damage and no two of them for the same
reason, so the page reports the two checks separately rather than guessing.
"""
import argparse
import glob
import html
import json
import os
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DATA = os.path.join(ROOT, 'combat-data')
TOOLS = os.path.join(DATA, 'tools')
PROTO = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes')
sys.path.insert(0, TOOLS)
import erapool                                                     # noqa: E402
import mkdesign                                                    # noqa: E402
import signature                                                   # noqa: E402

DEFAULT = ['E1 Gunboat kiter', 'E1 HvyGB artillery', 'E1 HvyGB plasma brawl',
           'E1 Gunboat brawl']
CLASS_COLOUR = {
    'PowerPlant': '#b8870b', 'PowerConduit': '#4a4f57', 'Engine': '#2f6fb3',
    'Turret': '#b3402f', 'Weapon': '#b3402f', 'Armor': '#7b8794', 'Command': '#2f8f5b',
    'Shield': '#1f8fa8', 'Storage': '#7a4fa3',
}
SHORT = {'PowerConduit': 'cn', 'SteelArmorSmall': 'ar', 'FusionReactor': 'R', 'Cockpit': 'C',
         'WarpEngine_1x1': 'W', 'Engine': 'E', 'Shield_1KW': 'S'}


def flights(tag):
    """Every duel in the newest run: per design, the fights it flew and how they ended."""
    runs = sorted(glob.glob(os.path.join(DATA, f'duel-{tag}-*.json')))
    out = {}
    for path in runs:
        d = json.load(open(path))
        sides = {'A': (d.get('ShipA') or {}).get('Design'),
                 'B': (d.get('ShipB') or {}).get('Design')}
        if not all(sides.values()):
            continue
        winner = d.get('Winner') or ''
        shots = {}
        for w in d.get('Weapons') or []:
            who = (w.get('Attacker') or '')[:1]
            shots[who] = shots.get(who, 0) + (w.get('Shots') or 0)
        samples = d.get('Samples') or []
        for side, name in sides.items():
            other = sides['B' if side == 'A' else 'A']
            first = (samples[0] or {}).get(side) or {}
            out.setdefault(name, []).append(dict(
                vs=other, path=os.path.basename(path), end=d.get('EndReason') or '?',
                won=(winner[:1] == side), timeout=not winner.startswith(('A:', 'B:')),
                shots=shots.get(side, 0),
                power=first.get('Power'), ordn=first.get('Ordnance'),
                desired=first.get('DesiredRange'), stance=first.get('CombatState'),
                closest=min((s.get('Distance') or 1e9) for s in samples) if samples else None,
                seconds=(samples[-1].get('Time') if samples else None)))
    return out


def part_rows(design, modules):
    """The pile, priced the way the game prices it: per shot as well as per second."""
    rows = []
    for uid, count in sorted(signature.pile(design).items()):
        m = modules.get(uid) or {}
        rows.append(dict(uid=uid, count=count, cls=m.get('type', '?'), dps=m.get('dps') or 0.0,
                         rng=m.get('range') or 0.0, pf=m.get('powerfire') or 0.0,
                         ord=m.get('ordfire') or 0.0, flow=m.get('flow') or 0.0,
                         store=m.get('store') or 0.0, power=m.get('power') or 0.0,
                         w=m.get('w') or 1, h=m.get('h') or 1,
                         weapon=m.get('weapon') or uid))
    return rows


def verdict(row, power, closest, shots):
    """Why a gun did or did not fire, in the game's own terms."""
    if row['dps'] <= 0:
        return '', ''
    if row['pf'] > power:
        return 'bad', f"cannot fire: {row['pf']:.0f} power per shot, ship holds {power:.0f}"
    if closest and row['rng'] < closest:
        return 'warn', f"never in range: {row['rng']:.0f} range, closest {closest:.0f}"
    if shots == 0:
        return 'warn', 'in range and powered, but fired nothing'
    return 'ok', f"fired ({shots} shots logged)"


def grid_svg(hull_name, design, rows, modules):
    """The hull as the game lays it out: one cell per slot, modules spanning their footprint."""
    size, grid = mkdesign.read_hull(hull_name)
    placed = {}
    by_uid = {r['uid']: r for r in rows}
    for (x, y, uid) in design['slots']:
        r = by_uid.get(uid)
        if not r:
            continue
        for yy in range(y, y + r['h']):
            for xx in range(x, x + r['w']):
                placed[(xx, yy)] = (uid, r, xx - x, yy - y)
    cols, cells = len(grid[0]), []
    for y, line in enumerate(grid):
        for x, cell in enumerate(line):
            letters = ''.join(c for c in cell if c in 'IOE')
            if (x, y) in placed:
                uid, r, dx, dy = placed[(x, y)]
                colour = CLASS_COLOUR.get(r['cls'], '#555')
                label = SHORT.get(uid, (r['weapon'] if r['dps'] else uid)[:2])
                label = label if (dx, dy) == (0, 0) and r['w'] * r['h'] > 1 else ''
                if (dx, dy) != (0, 0):
                    continue
                cells.append(
                    f'<div class=cell style="grid-area:{y+1}/{x+1}/span {r["h"]}/span {r["w"]};'
                    f'background:{colour}" title="{html.escape(uid)}"><span>{label}</span></div>')
            else:
                cells.append(f'<div class="cell empty">{letters}</div>')
    width = cols * 22
    return (f'<div class=grid style="grid-template-columns:repeat({cols},20px);'
            f'grid-template-rows:repeat({len(grid)},20px);width:{width}px">'
            + ''.join(cells) + '</div>')


def range_bar(rows, closest, desired, power, start=10288.0):
    """One axis: gun ranges, the stance's desired range, the closest approach, the start gap."""
    guns = [r for r in rows if r['dps'] > 0]
    top = max([start, desired or 0] + [g['rng'] for g in guns]) * 1.06
    def pct(v):
        return max(0.0, min(100.0, 100.0 * v / top))
    marks = ['<div class="mk start" style="left:%.1f%%"><i>start 10.3k</i></div>' % pct(start)]
    if desired:
        marks.append('<div class="mk desire" style="left:%.1f%%"><i>desired %.0f</i></div>'
                     % (pct(desired), desired))
    for g in guns:
        cls = 'bad' if g['pf'] > power else ''
        marks.append('<div class="mk gun %s" style="left:%.1f%%"><i>%s %.0f</i></div>'
                     % (cls, pct(g['rng']), html.escape(g['weapon']), g['rng']))
    if closest:
        marks.append('<div class="mk close" style="left:%.1f%%"><i>closest %.0f</i></div>'
                     % (pct(closest), closest))
    return f'<div class=axis>{"".join(marks)}</div>'


def card(name, design, rows, fights, modules, modules_all):
    fs = fights.get(name, [])
    shots = sum(f['shots'] for f in fs)
    closest = min((f['closest'] or 1e9) for f in fs) if fs else None
    power = next((f['power'] for f in fs if f.get('power') is not None), 0)
    desired = next((f['desired'] for f in fs if f.get('desired')), 0)
    won = sum(1 for f in fs if f['won'])
    lost = sum(1 for f in fs if not f['won'] and not f['timeout'])
    to = sum(1 for f in fs if f['timeout'])
    hull = design['hull']
    cost = sum((modules_all.get(u) or {}).get('cost', 0) * c for u, c in signature.pile(design).items())
    cells = sum((modules_all.get(u) or {}).get('area', 0) * c
                for u, c in signature.pile(design).items())
    flow = sum(r['flow'] * r['count'] for r in rows)
    draw = sum(r['power'] * r['count'] for r in rows)

    gun_rows = []
    for r in rows:
        if r['dps'] <= 0:
            continue
        cls, why = verdict(r, power, closest, shots)
        gun_rows.append(
            f'<tr><td>{html.escape(r["weapon"])}<span class=dim> ×{r["count"]}</span></td>'
            f'<td class=n>{r["dps"] * r["count"]:.0f}</td><td class=n>{r["rng"]:.0f}</td>'
            f'<td class=n>{r["pf"]:.0f}</td><td class=n>{r["ord"]:.2f}</td>'
            f'<td class={cls}>{html.escape(why)}</td></tr>')
    fight_rows = ''.join(
        f'<tr class={"" if f["won"] else "lost"}><td>{html.escape(f["vs"])}</td>'
        f'<td>{"win" if f["won"] else ("timeout" if f["timeout"] else "loss")}</td>'
        f'<td>{html.escape(f["end"])}</td><td class=n>{f["shots"]}</td>'
        f'<td class=n>{(f["closest"] or 0):.0f}</td><td class=n>{f["power"]}</td></tr>'
        for f in sorted(fs, key=lambda f: (f['won'], f['vs'])))
    pile = ', '.join(f'{u}×{c}' for u, c in sorted(signature.pile(design).items()))
    status = ('no damage in any flight' if shots == 0 else f'{shots} shots over {len(fs)} flights')

    return f"""
<section class=card>
 <h2>{html.escape(name)} <span class=badge>{html.escape(status)}</span></h2>
 <p class=sub>{html.escape(hull)} · role {html.escape(design['role'] or '?')} ·
   stance <b>{html.escape(design['stance'])}</b> · {won}W {lost}L {to}T ·
   {cells} cells · {cost:.0f} research · flow {flow:.0f} / draw {draw:.0f} ·
   power store <b>{power}</b></p>
 <div class=cols>
  <div class=ship>
    {grid_svg(hull, design, rows, modules)}
    <div class=legend>{''.join(f'<span><i style="background:{c}"></i>{k}</span>'
      for k, c in CLASS_COLOUR.items())}</div>
  </div>
  <div class=stats>
    <h3>the guns</h3>
    <table class=tight><tr><th>weapon</th><th>dps</th><th>range</th><th>power/shot</th>
      <th>ord/shot</th><th>did it fire</th></tr>{''.join(gun_rows)}</table>
    <h3>range against the fight</h3>
    {range_bar(rows, closest, desired, power)}
    <p class=note>Marks are the gun's own reach, the range the stance asked for, the closest the
      fight ever got, and the 10.3k start. A gun whose mark sits left of <em>closest</em> was
      never in reach; a gun whose <em>power/shot</em> exceeds the power store cannot fire at all,
      whatever the range.</p>
  </div>
 </div>
 <h3>the flights</h3>
 <table class=tight><tr><th>opponent</th><th>result</th><th>end</th><th>shots</th>
   <th>closest</th><th>power at t=0</th></tr>{fight_rows}</table>
 <p class=dim>pile: {html.escape(pile)}</p>
</section>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--designs', nargs='*', default=DEFAULT)
    ap.add_argument('--tag', default='e1-authored')
    ap.add_argument('--out', default=os.path.join(DATA, 'shipview.html'))
    args = ap.parse_args()

    modules = mkdesign.read_catalog()          # full part rows: powerfire, ordfire, range
    cat = erapool.read_catalog()               # the same parts, plus area for the cell count
    fights = flights(args.tag)
    cards = []
    for name in args.designs:
        path = os.path.join(PROTO, name + '.design')
        if not os.path.exists(path):
            print(f'skip {name}: no design file')
            continue
        design = signature.parse(path)
        rows = part_rows(design, modules)
        cards.append(card(name, design, rows, fights, modules, cat))
        zero = sum(f['shots'] for f in fights.get(name, []))
        print(f'{name}: {zero} shots, '
              f'{sum(1 for r in rows if r["dps"] and r["pf"] > 0)} gun(s) with a per-shot draw')

    page = f"""<!doctype html><html lang=en><head><meta charset=utf-8>
<title>StarDrive era-1 ships, drawn</title>
<style>
:root {{ color-scheme: dark }}
* {{ box-sizing: border-box }}
body {{ margin:0; padding:28px 32px 64px; background:#15171b; color:#dfe3e8;
  font:14px/1.5 ui-monospace, SFMono-Regular, Menlo, monospace }}
h1 {{ font-size:19px; margin:0 0 4px; letter-spacing:.02em }}
h2 {{ font-size:15px; margin:0 0 2px }}
h3 {{ font-size:11px; text-transform:uppercase; letter-spacing:.09em; color:#8b949e;
  margin:20px 0 7px }}
p {{ margin:0 0 8px }}
.lede {{ color:#8b949e; max-width:96ch; margin-bottom:26px }}
.card {{ border:1px solid #2a2f37; border-radius:9px; padding:18px 20px 14px; margin-bottom:24px;
  background:#1a1d22 }}
.badge {{ font-size:11px; padding:2px 8px; border-radius:20px; margin-left:8px;
  background:#3a1f1c; color:#f0a99e; border:1px solid #6d332b; vertical-align:2px }}
.sub {{ color:#9aa4af; margin:2px 0 12px }}
.cols {{ display:flex; gap:26px; align-items:flex-start; flex-wrap:wrap }}
.ship {{ flex:0 0 auto }}
.stats {{ flex:1 1 420px; min-width:360px }}
.grid {{ display:grid; gap:1px; background:#0f1114; padding:6px; border-radius:6px }}
.cell {{ display:flex; align-items:center; justify-content:center; font-size:10px;
  color:#f4f6f8; border-radius:2px; overflow:hidden }}
.cell.empty {{ background:#21252b; color:#39414b; font-size:9px }}
.legend {{ display:flex; gap:10px; flex-wrap:wrap; margin-top:9px; font-size:10px;
  color:#8b949e }}
.legend span {{ display:flex; align-items:center; gap:4px }}
.legend i {{ width:9px; height:9px; border-radius:2px; display:inline-block }}
table {{ border-collapse:collapse; width:100% }}
.tight th {{ text-align:left; font-weight:400; color:#8b949e; font-size:10px;
  text-transform:uppercase; letter-spacing:.06em; padding:4px 8px 4px 0;
  border-bottom:1px solid #2a2f37 }}
.tight td {{ padding:4px 8px 4px 0; border-bottom:1px solid #22262c; vertical-align:top }}
td.n {{ text-align:right; font-variant-numeric:tabular-nums; color:#c3cad3 }}
td.ok {{ color:#79c99c }} td.bad {{ color:#ef8b7c }} td.warn {{ color:#e0b866 }}
tr.lost td {{ color:#9aa4af }}
.dim {{ color:#6f7882 }}
.axis {{ position:relative; height:66px; margin:6px 0 2px; border-bottom:1px solid #2a2f37 }}
.mk {{ position:absolute; bottom:0; width:1px; height:52px; background:#4a515b }}
.mk i {{ position:absolute; bottom:54px; left:3px; font-style:normal; font-size:10px;
  color:#9aa4af; white-space:nowrap }}
.mk.start {{ background:#5b6470 }}
.mk.desire {{ background:#8b7ce0; height:38px }}
.mk.gun {{ background:#b3402f }}
.mk.gun.bad {{ background:#ef8b7c; height:52px }}
.mk.close {{ background:#79c99c; height:22px }}
.mk.close i {{ bottom:24px; color:#79c99c }}
.note {{ font-size:11px; color:#7d858f; margin-top:10px; max-width:62ch }}
</style></head><body>
<h1>Era-1 ships, drawn from the design files</h1>
<p class=lede>Every cell below is a slot from the hull file, coloured by the class of the module
packed into it. The tables are the same duel run the ships were flown in
(<code>{html.escape(args.tag)}</code>): three of these ships did no damage in any flight, and the
numbers beside each gun say which of the two gates stopped it — power per shot, or range.</p>
{''.join(cards)}
</body></html>"""
    with open(args.out, 'w', encoding='utf-8') as f:
        f.write(page)
    print(f'wrote {args.out} ({len(page)} bytes, {len(cards)} ships)')


if __name__ == '__main__':
    main()
