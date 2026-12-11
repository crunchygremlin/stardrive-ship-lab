#!/usr/bin/env python3
"""Trim stock 0017 designs that overflow their hull by 1+ cells.

0017 shipped several Species8472 mk1s and some legacy STSA/stock designs with
Module counts larger than the hull's cell map. era-scan marks them broken; the
game can't legally build them. This trims only armour modules (never weapons,
engines, reactors, shields, hangars, command, sensors, fuel/storage), removing
the *smallest* armour modules first and taking only as many cells as needed.

Idempotent: a design at or under its hull limit is left alone. Applies to the
mod copy under Mods/Star Trek/ShipDesigns and to the merged Content copy if it
exists (arena-content.py hardlinks them in fresh installs, but be safe).

    python3 specs/mod-patches/0003-overflow-trim.py
    python3 specs/mod-patches/0003-overflow-trim.py --install stardrives/stardrive1/game
"""
import argparse, glob, os, sys, xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
MOD = os.path.join('Mods', 'Star Trek')
VAN = os.environ.get('STARDRIVE_CONTENT', '/mnt/fire/StarDrive/game/Content')

# name -> max cells to remove (None = trim exactly to hull limit)
TARGETS = {
    "S8472 Brood Platform mk1": None,
    "S8472 Harvester mk1": None,
    "S8472 Hive mk1": None,
    "S8472 Ravager mk1": None,
    "S8472 Scourge mk1": None,
    "S8472 Stinger mk1": None,
    "S8472 Tendril mk1": None,
    "Cordrazine-Sitving MK1": None,
    "Cordrazine-Sitving MK1A": None,
    "Cordrazine-Sitving MK2": None,
    "Sitving MK2": None,
    "Sitving MK2A": None,
    "Terran-Dreadnought  ARTILERY MK0": None,
    "Terran-Dreadnought  ARTILERY MK1": None,
    "Terran-Dreadnought  ARTILERY MK1A": None,
    "Terran-Dreadnought  ARTILERY MK2": None,
    "Terran-Dreadnought  ARTILERY MK2A": None,
    "Terran-Dreadnought  ARTILERY MK2B": None,
    "Terran-Dreadnought  ARTILERY MK2C": None,
    "Terran-Dreadnought  ARTILERY MK2D": None,
    "Terran-Dreadnought  ARTILERY MK2E": None,
    "Terran-Dreadnought  MK3": None,
    "Terran-Dreadnought  MK4 type 2": None,
    "Terran-Dreadnought  MK4 type 2A": None,
    "Starfleet_Prototype": None,  # also unbuildable (Raider Bay dead) - trim overflow only
}
SAFE_ARMOR_TYPES = {'Armor'}


def load_modules(mod_dir):
    # vanilla first, mod wins by stem (same as era-scan/stsa-scan)
    by_stem = {}
    for root in [os.path.join(VAN, 'ShipModules'), os.path.join(mod_dir, 'ShipModules')]:
        for f in glob.glob(os.path.join(root, '**', '*.xml'), recursive=True):
            by_stem[os.path.basename(f)[:-4].lower()] = f
    out = {}
    for f in by_stem.values():
        try:
            r = ET.parse(f).getroot()
        except Exception:
            continue
        uid = (r.findtext('UID') or '').strip()
        if not uid:
            continue
        def iv(t):
            try: return int(float((r.findtext(t) or '0').strip() or 0)) or 1
            except Exception: return 1
        out[uid.lower()] = (uid, iv('XSize') * iv('YSize'),
                            (r.findtext('ModuleType') or r.findtext('Type') or '').strip())
    return out


def load_hull_cells(mod_dir):
    # Match era-scan: count slot tokens (O/I/IO/IC/...) per row.
    cells = {}
    for f in glob.glob(os.path.join(mod_dir, 'Hulls', '**', '*.hull'), recursive=True):
        name = None
        slots = 0
        in_slots = False
        try:
            for line in open(f, encoding='utf-8-sig'):
                line = line.rstrip('\n').rstrip('\r')
                if line.startswith('HullName='):
                    name = line.split('=', 1)[1].strip()
                elif line.strip() == 'Slots':
                    in_slots = True
                    continue
                elif in_slots:
                    if not line.strip() or (line.startswith('=') and not line.startswith('|')):
                        # end of slot block (next section) but keep simple
                        pass
                    if line.startswith('#') or not line.strip():
                        continue
                    # slot row lines contain '|' tokens
                    if '|' in line:
                        for tok in line.split('|'):
                            t = tok.strip()
                            if t and t != '___':
                                slots += 1
                    elif not line.startswith(' ') and '=' in line:
                        # next header section
                        in_slots = False
        except Exception:
            continue
        if name:
            cells[name] = slots
    return cells


def parse_design(path):
    lines = open(path, encoding='utf-8-sig').read().splitlines(True)
    # keep original line endings style? just use strings
    lines = [l.rstrip('\n').rstrip('\r') for l in open(path, encoding='utf-8-sig')]
    meta = {}
    uids = []
    mod_idx = None
    for i, ln in enumerate(lines):
        if ln.startswith('ModuleUIDs='):
            uids = ln.split('=', 1)[1].split(';')
        elif ln.startswith('Modules='):
            mod_idx = i
        elif '=' in ln and (not ln[:1].isdigit() or ln.count(';') == 0):
            k, _, v = ln.partition('=')
            meta[k] = v
    placements = []
    if mod_idx is not None:
        for ln in lines[mod_idx + 1:]:
            if ln and ln[0].isdigit() and ';' in ln:
                placements.append(ln)
    return lines, meta, uids, mod_idx, placements


def design_cells(uids, placements, mods):
    total = 0
    for p in placements:
        try:
            uid = uids[int(p.split(';')[1])]
        except Exception:
            continue
        total += mods.get(uid.lower(), (uid, 0, '?'))[1]
    return total


def trim(path, mods, hull_cells):
    lines, meta, uids, mod_idx, placements = parse_design(path)
    name = meta.get('Name', os.path.splitext(os.path.basename(path))[0])
    if name not in TARGETS:
        return 'skip'
    hull = meta.get('Hull', '')
    limit = hull_cells.get(hull)
    if limit is None:
        return f'NOHULL {hull}'
    total = design_cells(uids, placements, mods)
    over = total - limit
    if over <= 0:
        return f'ok {total}<={limit}'
    # collect removable armor placements (index in placements list)
    removable = []
    for i, p in enumerate(placements):
        try:
            uid = uids[int(p.split(';')[1])]
        except Exception:
            continue
        _uid, cells, mtype = mods.get(uid.lower(), (uid, 0, '?'))
        if mtype in SAFE_ARMOR_TYPES and cells > 0:
            removable.append((cells, i, uid))
    # smallest first, then later index first (tail) to be stable
    removable.sort(key=lambda t: (t[0], -t[1]))
    removed = 0
    drop = set()
    for cells, i, uid in removable:
        if removed >= over:
            break
        drop.add(i)
        removed += cells
    if removed < over:
        return f'INSUFFICIENT_ARMOR over={over} removable={removed}'
    new_pl = [p for i, p in enumerate(placements) if i not in drop]
    # rebuild
    out = []
    for i, ln in enumerate(lines):
        if i == mod_idx:
            out.append(f'Modules={len(new_pl)}')
        elif mod_idx is not None and i > mod_idx and ln and ln[0].isdigit() and ';' in ln:
            continue
        else:
            out.append(ln)
    # insert placements after Modules= line
    # find Modules= in out
    for i, ln in enumerate(out):
        if ln.startswith('Modules='):
            out[i+1:i+1] = new_pl
            break
    open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    new_total = design_cells(uids, new_pl, mods)
    return f'trimmed {name}: {total}->{new_total} (limit {limit}, removed {len(drop)} modules/{removed} cells)'


def apply_install(game):
    mod_dir = os.path.join(game, MOD)
    if not os.path.isdir(mod_dir):
        print(f'missing {mod_dir}'); return 1
    mods = load_modules(mod_dir)
    hull_cells = load_hull_cells(mod_dir)
    bad = 0
    # scan both mod and content copies
    roots = [os.path.join(mod_dir, 'ShipDesigns'), os.path.join(game, 'Content', 'ShipDesigns')]
    seen = set()
    for root in roots:
        if not os.path.isdir(root):
            continue
        for f in glob.glob(os.path.join(root, '**', '*.design'), recursive=True):
            name = os.path.splitext(os.path.basename(f))[0]
            if name not in TARGETS:
                continue
            # avoid double-trimming hardlinked same inode
            st = os.stat(f)
            key = (st.st_dev, st.st_ino)
            if key in seen:
                continue
            seen.add(key)
            r = trim(f, mods, hull_cells)
            print(f'  {r}  [{os.path.relpath(f, game)}]')
            if r.startswith('NOHULL') or r.startswith('INSUFFICIENT'):
                bad += 1
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--install', action='append')
    a = ap.parse_args()
    games = a.install or sorted(glob.glob(os.path.join(REPO, 'stardrives', 'stardrive*', 'game')))
    bad = 0
    for g in games:
        print(f'== {g}')
        bad += apply_install(g)
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main())
