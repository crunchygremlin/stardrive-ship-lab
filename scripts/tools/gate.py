#!/usr/bin/env python3
"""The shipyard's ruling on what the pile builder wrote.

`pile.py` turns a pile into a ship; this runs the game's own design evaluator over the result
(`ShipDesignIssues`, the same calls the Issues button makes) plus the duel reach rule, and throws
back the designs that do not make it: their `.design` and `.meta` are deleted, so nothing that
cannot fight reaches the arena.

A design is rejected when any of these holds:

  * a Critical warning - a gun that cannot fire a single shot, no burst power, no speed, and so on
  * NEVER-IN-RANGE    - it cannot cross into its own gun range inside a 60 s flight
  * under 75% complete - the shipyard refuses to judge it at all, so nobody has looked at it

    python3 tools/gate.py piles-e1.json     # judge every design the pile file names

Only designs that exist are judged: a pile that was refused or shipped unarmed is already gone.
"""
import os
import subprocess
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DESIGNS = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes')
RUNNER = os.path.join(ROOT, 'UnitTests/bin/Debug/_runner')
SPEC = '/tmp/gate-spec.txt'

SEVERITY = {'Informative': 0, 'Minor': 1, 'Major': 2, 'Critical': 3}


def design_path(name):
    return os.path.join(DESIGNS, name + '.design')


def run_check(names):
    """Ask the game's evaluator about these designs, one headless run for all of them."""
    with open(SPEC, 'w') as f:
        f.write('\n'.join(names) + '\n')
    env = dict(os.environ, NOBUILD='1', STARDRIVE_LOG_FILE='/tmp/blackbox-gate.log')
    r = subprocess.run(['bash', 'run.sh', 'check', SPEC], cwd=RUNNER,
                       capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def judge(output, names):
    """One verdict per design: completion, worst severity, issues, reach."""
    verdict = {n: dict(seen=False, completion=None, issues=[], worst='None', reach=None) for n in names}
    for raw in output.replace('\r', '').splitlines():
        parts = raw.split('|')
        if len(parts) < 2:
            continue
        tag, name = parts[0], parts[1]
        v = verdict.get(name)
        if v is None:
            continue
        if tag == 'DESIGN':
            v['seen'] = True
            for field in parts[2:]:
                if field.startswith('completion='):
                    v['completion'] = int(field.split('=', 1)[1])
        elif tag == 'SKIP':
            v['skipped'] = raw.split('|', 2)[-1]
        elif tag == 'ISSUE':
            sev = parts[3] if len(parts) > 3 else 'None'
            v['issues'].append((parts[2], sev))
            if SEVERITY.get(sev, 0) > SEVERITY.get(v['worst'], 0):
                v['worst'] = sev
        elif tag == 'REACH':
            v['reach'] = parts[-1] if parts[-1] == 'NEVER-IN-RANGE' else None
    return verdict


def reason(v):
    """Why this design is thrown back, or None if it makes the cut."""
    if not v['seen']:
        return 'not built'
    if v.get('skipped'):
        return 'completion under 75% - the shipyard will not judge it'
    crit = [t for t, s in v['issues'] if s == 'Critical']
    if crit:
        return 'Critical: ' + ', '.join(sorted(set(crit)))
    if v['reach'] == 'NEVER-IN-RANGE':
        return 'cannot reach its own gun range inside a 60 s flight'
    if v['completion'] is not None and v['completion'] < 75:
        return f"completion {v['completion']}%"
    return None


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    import json
    data = json.load(open(sys.argv[1]))
    entries = data.get('piles') if isinstance(data, dict) else data
    names = [e['name'] for e in entries if os.path.exists(design_path(e['name']))]
    missing = [e['name'] for e in entries if not os.path.exists(design_path(e['name']))]
    if not names:
        print('gate: no designs on disk to judge')
        return 1

    code, output = run_check(names)
    if 'DESIGN|' not in output:
        print('gate: the evaluator produced no designs')
        print(output[-2000:])
        return 2
    verdict = judge(output, names)

    print(f"{'design':<26}{'done':>6}  {'worst':<12} ruling")
    thrown = []
    for name in names:
        v = verdict[name]
        why = reason(v)
        done = f"{v['completion']}%" if v['completion'] is not None else '?'
        if why:
            thrown.append((name, why))
            print(f'{name:<26}{done:>6}  {v["worst"]:<12} THROWN BACK - {why}')
        else:
            print(f'{name:<26}{done:>6}  {v["worst"]:<12} kept')

    for name, _ in thrown:
        for path in (design_path(name), design_path(name) + '.meta'):
            if os.path.exists(path):
                os.unlink(path)
    for name in missing:
        print(f'{name:<26}     -  {"":<12} not on disk (refused or unarmed)')

    print(f"{len(names) - len(thrown)} of {len(names)} designs kept; "
          f"{len(thrown)} thrown back and deleted")
    if 'FATAL' in output or code not in (0, 1):
        print(f'gate: evaluator exited {code}; its verdict may be incomplete')
        print(output[-2000:])
        return 2
    return 0 if not thrown else 1


if __name__ == '__main__':
    sys.exit(main())
