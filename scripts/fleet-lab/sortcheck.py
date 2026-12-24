#!/usr/bin/env python3
"""Sort check: fly a fleet for a few seconds and read back where the sort put each hull, and why.

No shooting has to happen for this: the sort runs once on the arrange, so a 3 s flight reads the
whole assignment while the two lines are still closing. Every row prints the four numbers the
sort actually compares - ArmorMax+ShieldMax, WeaponsMaxRange, MaxSTLSpeed, SurfaceArea - beside
the flank the ship landed in, plus the fleet means those numbers were tested against, so a hull
on the wrong flank names the test that put it there.

  python3 sortcheck.py --tag fb_hum_billet --att "FULL Dreadnought ..." --def "LLM KIN ..."
  python3 sortcheck.py --from-ladder fb_hum_billet        # take both pools from ladder.tsv

The ladder row is read, never written: this writes its own one-line spec under specs/sort_<tag>.txt
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.environ.get('STARDRIVE_BIN', "/mnt/fire/StarDrive/UnitTests/bin/Debug")
DATA = os.path.join(HERE, "data")


def ladder_row(rung):
    for line in open(os.path.join(HERE, "ladder.tsv"), encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        parts = line.rstrip("\n").split("\t")
        if parts and parts[0] == rung:
            return parts[1], parts[2]
    raise SystemExit(f"no ladder row named {rung}")


def fly(tag, attackers, defenders, seed, seconds):
    out = os.path.join(DATA, "sort", tag, str(seed))
    os.makedirs(out, exist_ok=True)
    spec = os.path.join(HERE, "specs", f"sort_{tag}-{seed}.txt")
    knobs = f"escort={attackers};defend={defenders};seed={seed};fleet=clear;seconds={seconds}"
    open(spec, "w", encoding="utf-8").write(f"|bare|{seconds}||{tag}-{seed}|{knobs}\n")
    env = dict(os.environ, STARDRIVE_LOG_FILE=os.path.join(out, "blackbox.log"),
               STARDRIVE_PLANET_DATA=out, WINEPREFIX=os.environ.get("STARDRIVE_WINEPREFIX", "/mnt/fire/.wine-stardrive"), WINEDEBUG="-all")
    cmd = ["wine", r"C:\Program Files\dotnet\dotnet.exe", "TestRunner.dll", "planet", spec]
    r = subprocess.run(cmd, cwd=BIN, env=env, capture_output=True, text=True, timeout=300)
    open(os.path.join(out, "console.log"), "w").write(r.stdout + r.stderr)
    if r.returncode != 0:
        raise SystemExit(f"flight failed rc={r.returncode}, see {out}/console.log")
    newest = max(glob.glob(os.path.join(out, "planet-*.json")), key=os.path.getmtime)
    return json.load(open(newest)), r.stdout


def report(d, out):
    for line in out.splitlines():
        if "attack fleet" in line or "flankstance" in line:
            print(line.strip())
    samples = d.get("attackFleetSamples") or []
    if not samples:
        raise SystemExit("no attack fleet samples: the fleet never formed")
    first = samples[0]
    ships = first["ships"]
    n = len(ships)
    mean_armor = sum(s["armor"] for s in ships) / n
    mean_range = sum(s["maxRange"] for s in ships) / n
    mean_speed = sum(s["maxSpeed"] for s in ships) / n
    print(f"means over {n} hulls: defence {mean_armor:,.0f}  range {mean_range:,.0f}  "
          f"speed {mean_speed:,.2f}")
    m = re.search(r"command=\[([^\]]*)\]\s+slot=\[([^\]]*)\]", out)
    if m:
        print(f"command ship: {m.group(1)}  (billet slot: {m.group(2)})")
    else:
        print("command ship: not named in the console log")
    print(f"{'design':42} {'flank':7} {'defence':>10} {'range':>8} {'speed':>7} {'area':>6}  fired")
    for s in ships:
        fired = []
        if s["armor"] >= mean_armor:
            fired.append("screen>=mean")
        if s["maxRange"] >= mean_range:
            fired.append("range>=mean")
        if not fired:
            fired.append("residual -> left/right")
        print(f"{s['design']:42} {s['flank']:7} {s['armor']:10,.0f} {s['maxRange']:8,.0f} "
              f"{s['maxSpeed']:7.2f} {s['area']:6}  {', '.join(fired)}")
    print()
    last = samples[-1]
    print("flanks at t=%.0fs: screen %d center %d left %d right %d rear %d"
          % (last["at"], last["screen"], last["center"], last["left"], last["right"], last["rear"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="fb_hum_billet")
    ap.add_argument("--att")
    ap.add_argument("--defenders", dest="dfn")
    ap.add_argument("--seed", type=int, default=12345)
    ap.add_argument("--seconds", type=float, default=3)
    ap.add_argument("--from-ladder")
    a = ap.parse_args()
    if a.from_ladder:
        att, dfn = ladder_row(a.from_ladder)
    else:
        att, dfn = a.att, a.dfn
    if not att or not dfn:
        raise SystemExit("need --att and --defenders, or --from-ladder <rung>")
    d, out = fly(a.tag, att, dfn, a.seed, a.seconds)
    report(d, out)


if __name__ == "__main__":
    main()
