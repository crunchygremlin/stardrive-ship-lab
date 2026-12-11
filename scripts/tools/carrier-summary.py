#!/usr/bin/env python3
"""Build a one-file HTML summary of a carrier arena corpus.

  python3 /home/danny/Code/stardrive-ship-lab/scripts/tools/carrier-summary.py [root] [out.html]

root is the fly-chunks.sh ROOT (contains inst*/combat-data/duel-*.json), default
/mnt/fire/sdrun-carrier2. Every flight is read from its duck JSON; the wing is the
design the hangars actually launched, falling back to the tag's last field.
"""
import collections
import glob
import html
import json
import os
import statistics
import sys

root = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("STARDRIVE_RUN_ROOT", "/mnt/fire/sdrun-carrier2")
out = sys.argv[2] if len(sys.argv) > 2 else "combat-data/carrier-summary.html"

files = sorted(glob.glob(os.path.join(root, "inst*", "combat-data", "duel-*.json")))
if not files:
    sys.exit(f"no duel json under {root}")

flights = []
designs = {}
for path in files:
    with open(path) as fh:
        d = json.load(fh)
    a, b = d["ShipA"], d["ShipB"]
    carriers = d.get("Carriers") or []
    wing = ""
    launched = []
    for c in carriers:
        for h in c.get("Hangars") or []:
            for l in h.get("Launched") or []:
                launched.append(l)
                wing = wing or l["Design"]
    if not wing:
        tail = d["Tag"].split("-")[-1]
        wing = {"rocket": "Rocket Scout", "vulcan": "Vulcan Scout"}.get(tail, tail)
    dealt = sum(w["Absorbed"] for w in d["Weapons"] if w["Attacker"].startswith("A:"))
    taken = sum(w["Absorbed"] for w in d["Weapons"] if w["Attacker"].startswith("B:"))
    wing_dealt = sum(l["DamageDealt"] for l in launched)
    wing_taken = sum(l["DamageTaken"] for l in launched)
    launches = sum(l["Launches"] for l in launched)
    first = min((l["FirstLaunchAt"] for l in launched if l.get("FirstLaunchAt", 0) > 0), default=0)
    winner = d["Winner"]
    if winner.startswith("A:"):
        result = "win"
    elif winner.startswith("B:"):
        result = "loss"
    else:
        result = "draw"

    flights.append({
        "carrier": d["AttackerDesign"], "wing": wing, "opponent": d["DefenderDesign"],
        "tag": d["Tag"], "result": result, "duration": d["Duration"],
        "dealt": dealt, "taken": taken, "wingDealt": wing_dealt, "wingTaken": wing_taken,
        "launches": launches, "firstLaunch": first, "end": d["EndReason"],
    })
    designs.setdefault(d["AttackerDesign"], a)

# ---------------------------------------------------------------- aggregates

def rate(rows):
    n = len(rows)
    return {
        "n": n,
        "win": sum(r["result"] == "win" for r in rows),
        "loss": sum(r["result"] == "loss" for r in rows),
        "draw": sum(r["result"] == "draw" for r in rows),
        "dealt": sum(r["dealt"] for r in rows),
        "taken": sum(r["taken"] for r in rows),
        "wingDealt": sum(r["wingDealt"] for r in rows),
        "launches": sum(r["launches"] for r in rows),
        "first": [r["firstLaunch"] for r in rows if r["firstLaunch"] > 0],
    }

by_carrier = collections.defaultdict(lambda: collections.defaultdict(list))
for r in flights:
    by_carrier[r["carrier"]][r["wing"]].append(r)

opponents = sorted({r["opponent"] for r in flights})
carriers = sorted(by_carrier)
wings = sorted({r["wing"] for r in flights})


def pct(x, n):
    return f"{100.0 * x / n:.0f}%" if n else "–"


def num(x):
    return f"{x:,.0f}"


def esc(x):
    return html.escape(str(x))


def design_card(name):
    s = designs.get(name)
    if not s:
        return ""
    mods = collections.Counter(m["UID"] for m in s["Modules"])
    bays = [(u, c) for u, c in mods.items() if "Bay" in u or "Hangar" in u]
    guns = s.get("Weapons") or []
    dps = sum(g.get("DamagePerSecond") or 0 for g in guns)
    rng = max((g.get("BaseRange") or 0) for g in guns) if guns else 0
    top = sorted(guns, key=lambda g: -(g.get("DamagePerSecond") or 0))[:5]
    top_html = ", ".join(f"{esc(g['UID'])} {g.get('DamagePerSecond') or 0:,.0f}/s" for g in top)
    bay_html = ", ".join(f"{esc(u)} &times;{c}" for u, c in bays) or "none"
    return f"""
    <div class="card">
      <h3>{esc(name)}</h3>
      <div class="stats">
        <div><span>Hull</span>{esc(s.get('Hull', ''))}</div>
        <div><span>Role</span>{esc(s.get('Role', ''))} / {esc(s.get('HullRole', ''))}</div>
        <div><span>Cost</span>{num(s.get('Cost', 0))}</div>
        <div><span>HP</span>{num(s.get('HealthMax', 0))}</div>
        <div><span>Armor</span>{num(s.get('ArmorMax', 0))}</div>
        <div><span>Shields</span>{num(s.get('ShieldMax', 0))}</div>
        <div><span>Mass</span>{num(s.get('Mass', 0))}</div>
        <div><span>Sensor</span>{num(s.get('SensorRange', 0))}</div>
        <div><span>STL / FTL</span>{s.get('MaxSTLSpeed', 0):.0f} / {num(s.get('MaxFTLSpeed', 0))}</div>
        <div><span>Guns</span>{len(guns)} &middot; {dps:,.0f} dps &middot; max {num(rng)}</div>
        <div class="wide"><span>Bays</span>{bay_html}</div>
        <div class="wide"><span>Top mounts</span>{top_html}</div>
      </div>
    </div>"""


def wing_block(rows):
    a = rate(rows)
    own = a["dealt"] - a["wingDealt"]
    share = (100.0 * a["wingDealt"] / a["dealt"]) if a["dealt"] else 0
    med = statistics.median(a["first"]) if a["first"] else 0
    return (f"<td>{a['n']}</td><td class='w'>{a['win']}</td><td class='l'>{a['loss']}</td>"
            f"<td>{a['draw']}</td><td>{pct(a['win'], a['n'])}</td>"
            f"<td>{num(a['dealt'] / a['n'])}</td><td>{num(a['taken'] / a['n'])}</td>"
            f"<td>{num(a['wingDealt'] / a['n'])}</td><td>{num(own / a['n'])}</td>"
            f"<td>{share:.0f}%</td><td>{a['launches']}</td><td>{med:.1f}s</td>")


summary_rows = []
for c in carriers:
    for w in sorted(by_carrier[c]):
        rows = by_carrier[c][w]
        summary_rows.append(f"<tr><td class='name'>{esc(c)}</td><td>{esc(w)}</td>{wing_block(rows)}</tr>")

matrix_head = "".join(f"<th class='rot'><span>{esc(o)}</span></th>" for o in opponents)
matrix_rows = []
for c in carriers:
    cells = []
    for o in opponents:
        rows = [r for w in by_carrier[c].values() for r in w if r["opponent"] == o]
        if not rows:
            cells.append("<td class='empty'>–</td>")
            continue
        a = rate(rows)
        cls = "good" if a["win"] > a["loss"] else "bad" if a["loss"] > a["win"] else "even"
        cells.append(f"<td class='{cls}' title='{a['win']}W {a['loss']}L {a['draw']}D'>{a['win']}–{a['loss']}</td>")
    matrix_rows.append(f"<tr><td class='name'>{esc(c)}</td>{''.join(cells)}</tr>")

wing_rows = []
for w in wings:
    rows = [r for r in flights if r["wing"] == w]
    a = rate(rows)
    own = a["dealt"] - a["wingDealt"]
    wing_rows.append(
        f"<tr><td class='name'>{esc(w)}</td><td>{a['n']}</td><td class='w'>{a['win']}</td>"
        f"<td class='l'>{a['loss']}</td><td>{a['draw']}</td>"
        f"<td>{num(a['wingDealt'])}</td><td>{num(own)}</td>"
        f"<td>{100.0 * a['wingDealt'] / a['dealt'] if a['dealt'] else 0:.0f}%</td>"
        f"<td>{num(a['wingDealt'] / a['n'])}</td><td>{a['launches']}</td></tr>")

totals = rate(flights)
generated = __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M")

doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Carrier corpus summary</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin: 0; padding: 32px 40px 80px; background: #12151a; color: #d7dce3;
         font: 14px/1.45 ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; }}
  h1 {{ margin: 0 0 4px; font-size: 26px; color: #f2f5f9; }}
  h2 {{ margin: 44px 0 12px; font-size: 18px; color: #f2f5f9;
        border-bottom: 1px solid #2a3038; padding-bottom: 6px; }}
  h3 {{ margin: 0 0 10px; font-size: 15px; color: #9fd0ff; }}
  .meta {{ color: #8d97a5; font-size: 13px; }}
  table {{ border-collapse: collapse; width: 100%; margin: 8px 0 4px; font-variant-numeric: tabular-nums; }}
  th, td {{ padding: 6px 9px; border-bottom: 1px solid #232830; text-align: right; white-space: nowrap; }}
  th {{ color: #94a0b0; font-weight: 600; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }}
  td.name, th.name {{ text-align: left; color: #eef2f7; }}
  tr:hover td {{ background: #191e25; }}
  .w {{ color: #78d98a; }} .l {{ color: #f08a8a; }}
  .good {{ background: #1c3324; color: #a5e6b4; }}
  .bad {{ background: #3a2226; color: #f2b0b0; }}
  .even {{ background: #2c2f36; color: #cfd6df; }}
  .empty {{ color: #4b5460; }}
  .rot {{ height: 118px; vertical-align: bottom; padding-bottom: 8px; }}
  .rot span {{ writing-mode: vertical-rl; transform: rotate(180deg); display: block; text-align: left; }}
  .cards {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 14px; }}
  .card {{ background: #171c23; border: 1px solid #242b34; border-radius: 8px; padding: 14px 16px; }}
  .stats {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4px 16px; font-size: 12.5px; }}
  .stats div {{ display: flex; gap: 8px; }}
  .stats span {{ color: #7f8b9b; min-width: 76px; }}
  .stats .wide {{ grid-column: 1 / -1; flex-wrap: wrap; }}
  .note {{ color: #8d97a5; font-size: 12.5px; max-width: 900px; }}
  code {{ color: #b9c6d6; }}
</style></head><body>
<h1>Carrier corpus summary</h1>
<div class="meta">{totals['n']} flights &middot; {len(carriers)} carrier designs &middot; {len(opponents)} opponents &middot;
{len(wings)} wings &middot; {totals['win']}W / {totals['loss']}L / {totals['draw']}D &middot;
generated {generated} from <code>{esc(root)}</code></div>

<p class="note">Each flight is one carrier (side A) against one opponent (side B) at a 10,000-unit
hull-edge start, 45 s limit. The wing is pinned per flight; launches are counted from the hangars.
&ldquo;Wing&rdquo; damage is what the launched ships dealt, &ldquo;own guns&rdquo; is the rest of side A.
A timeout is scored by damage dealt, so a draw means neither side out-damaged the other.</p>

<h2>Win / loss by carrier and wing</h2>
<table>
<thead><tr><th class="name">Carrier</th><th>Wing</th><th>Flights</th><th>W</th><th>L</th><th>D</th>
<th>Win%</th><th>Dealt/f</th><th>Taken/f</th><th>Wing/f</th><th>Guns/f</th><th>Wing share</th>
<th>Launches</th><th>Median 1st launch</th></tr></thead>
<tbody>{''.join(summary_rows)}</tbody></table>

<h2>Opponent matrix (wins–losses, both wings)</h2>
<table>
<thead><tr><th class="name">Carrier</th>{matrix_head}</tr></thead>
<tbody>{''.join(matrix_rows)}</tbody></table>

<h2>The wing as a knob</h2>
<table>
<thead><tr><th class="name">Wing</th><th>Flights</th><th>W</th><th>L</th><th>D</th>
<th>Wing damage</th><th>Own guns</th><th>Wing share</th><th>Wing/f</th><th>Launches</th></tr></thead>
<tbody>{''.join(wing_rows)}</tbody></table>

<h2>Carrier designs flown</h2>
<div class="cards">{''.join(design_card(c) for c in carriers)}</div>
</body></html>
"""

with open(out, "w", encoding="utf-8") as fh:
    fh.write(doc)
print(f"{out}: {totals['n']} flights, {len(carriers)} carriers, {len(opponents)} opponents")
