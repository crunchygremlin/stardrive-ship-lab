#!/usr/bin/env python3
"""What the fight actually did: where each ship stood and from where each gun fired.

The arena writes, per pair, a samples CSV (1 Hz: both positions, speeds, health, combat state and
desired range) and a hits CSV (one row per hit, with the firing weapon and the module it hit). Neither
file alone answers the questions this project asks - "did the attack run ever get inside the plasma
thrower's 1,000 units", "did the short guns on an artillery ship ever fire" - because that needs the
shot's *time* joined to the shooter's *position*.

So: linearly interpolate both hulls' positions at each hit time, take the range between them, and
report it per weapon. Interval arithmetic is exact for the samples we have (1 Hz, positional), and a
hit is timestamped to the frame.

    python3 tools/rangecheck.py arena-sc1.json            # every pair
    python3 tools/rangecheck.py arena-sc1.json --pair 3   # one pair, with the shot list
"""
import argparse
import csv
import json
import os
import statistics as st

DATA = os.path.join(os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive'), 'combat-data')


def read_samples(path):
    with open(path, newline='') as f:
        return [dict(r, time=float(r['time'])) for r in csv.DictReader(f)]


def read_hits(path):
    with open(path, newline='') as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r['time'] = float(r['time'])
        r['absorbed'] = float(r['absorbed'] or 0)
    return rows


def at(samples, t, side):
    """Position of one hull at time t, linear between the two surrounding samples."""
    if t <= samples[0]['time']:
        s = samples[0]
        return float(s[f'{side}_x']), float(s[f'{side}_y'])
    for a, b in zip(samples, samples[1:]):
        if a['time'] <= t <= b['time']:
            span = b['time'] - a['time']
            k = 0.0 if span <= 0 else (t - a['time']) / span
            ax, ay = float(a[f'{side}_x']), float(a[f'{side}_y'])
            bx, by = float(b[f'{side}_x']), float(b[f'{side}_y'])
            return ax + (bx - ax) * k, ay + (by - ay) * k
    s = samples[-1]
    return float(s[f'{side}_x']), float(s[f'{side}_y'])


def dist(p, q):
    return ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5


def bands(samples, side):
    """Fraction of sampled seconds spent inside each range band of interest."""
    marks = (1000, 2000, 4000, 6300, 9100)
    inside = dict.fromkeys(marks, 0)
    for s in samples:
        d = float(s['distance'])
        for m in marks:
            if d <= m:
                inside[m] += 1
    n = max(len(samples), 1)
    return {m: inside[m] / n for m in marks}


def pair_report(index, pair):
    samples = read_samples(os.path.join(DATA, pair['samples']))
    hits = read_hits(os.path.join(DATA, pair['hits']))

    gaps = [float(s['distance']) for s in samples]
    out = dict(
        pair=pair['pair'], tag=pair['tag'],
        a=pair['attackerDesign'], b=pair['defenderDesign'],
        winner=pair['winner'], end=pair['endReason'],
        dealt=pair['dealt'], taken=pair['taken'], costA=pair['costA'], costB=pair['costB'],
        start=round(gaps[0], 0), minGap=round(min(gaps), 0), maxGap=round(max(gaps), 0),
        finalGap=round(gaps[-1], 0),
        # median of the samples where the ship was actually in combat, not the spawn value
        aRange=round(st.median(float(s['a_desiredRange']) for s in samples), 0),
        bRange=round(st.median(float(s['b_desiredRange']) for s in samples), 0),
        aState=samples[len(samples) // 2]['a_combatState'],
        bState=samples[len(samples) // 2]['b_combatState'],
        aSpeed=round(st.median(float(s['a_speed']) for s in samples), 0),
        bSpeed=round(st.median(float(s['b_speed']) for s in samples), 0),
        aInBand=bands(samples, 'a'), bInBand=bands(samples, 'b'),
    )

    # per weapon: how many shots landed, and the range they were fired from
    per = {}
    for h in hits:
        side = 'a' if h['attacker'].startswith('A:') else 'b'
        victim = 'b' if side == 'a' else 'a'
        shot_range = dist(at(samples, h['time'], side), at(samples, h['time'], victim))
        w = per.setdefault(h['attacker'] + ' | ' + h['weapon'], dict(n=0, dmg=0.0, ranges=[], first=None))
        w['n'] += 1
        w['dmg'] += h['absorbed']
        w['ranges'].append(shot_range)
        if w['first'] is None:
            w['first'] = round(shot_range, 0)
    out['weapons'] = {
        k: dict(n=v['n'], dmg=round(v['dmg'], 0),
                first=v['first'],
                min=round(min(v['ranges']), 0), median=round(st.median(v['ranges']), 0),
                max=round(max(v['ranges']), 0))
        for k, v in sorted(per.items(), key=lambda kv: -kv[1]['dmg'])
    }
    out['hits'] = len(hits)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('arena')
    ap.add_argument('--pair', type=int)
    ap.add_argument('--json')
    a = ap.parse_args()

    path = a.arena if os.path.isabs(a.arena) else os.path.join(DATA, a.arena)
    index = json.load(open(path))
    pairs = index['pairs']
    if a.pair is not None:
        pairs = [p for p in pairs if p['pair'] == a.pair]

    rows = [pair_report(index, p) for p in pairs]
    for r in rows:
        print(f"[{r['pair']}] {r['a']} vs {r['b']}  -> {r['winner']} ({r['end']})")
        print(f"    gap start {r['start']:.0f} -> min {r['minGap']:.0f} -> final {r['finalGap']:.0f}"
              f" | desired {r['aRange']:.0f} vs {r['bRange']:.0f} | {r['aState']} / {r['bState']}")
        for w, v in r['weapons'].items():
            print(f"    {w:<22} n={v['n']:<4} dmg={v['dmg']:>8.0f}  range first={v['first']:.0f}"
                  f" med={v['median']:.0f} min={v['min']:.0f} max={v['max']:.0f}")
    if a.json:
        json.dump(rows, open(a.json, 'w'), indent=1)
        print(f"\n{len(rows)} pairs -> {a.json}")
    else:
        json.dump(rows, open(os.path.join(DATA, 'rangecheck.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
