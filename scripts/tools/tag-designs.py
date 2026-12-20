#!/usr/bin/env python3
"""Tag every ship design with KDE/Dolphin file tags (user.xdg.tags xattr).

Tags are local filesystem metadata (ext4/btrfs user xattrs), not git content.
Dolphin shows them when Baloo file indexing is on, and lets you sort/filter by
them in the file manager.

Tag set per design (prefixed, '/' makes Dolphin show a tag hierarchy):
  content/vanilla | content/stsa
  race/<race>
  cluster/<cluster>   (tech cluster folder: beam, ordnance, ..., c1..c11)
  role/<role>         (generic unclustered folder, and always the design Role)
  hull/<Race>/<Type>
  stance/<DefaultCombatState>
  fleet/<FleetPosition>   (when the design sets it)

Any tag the user added that does not start with one of the managed prefixes is
kept. Re-run after moving/editing designs.

Usage:
  python3 scripts/tools/tag-designs.py            # apply tags
  python3 scripts/tools/tag-designs.py --dry-run  # show what would change
  python3 scripts/tools/tag-designs.py --check    # report only, write nothing
"""
import argparse
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONTENT = ROOT / "content"

# Vanilla tech-cluster folder names (a design folder that is not one of these
# or an STSA cN cluster is a generic role folder).
TECH_CLUSTERS = {
    "beam", "bomber", "carrier", "defence", "drain", "engines", "freighter",
    "kinetic", "ordnance", "pd", "power", "relic", "shell", "support",
}
STSA_CLUSTER_RE = re.compile(r"^c(?:[1-9]|1[01])$")
OWNED_PREFIXES = ("content/", "race/", "cluster/", "role/", "hull/", "stance/", "fleet/")


ROLE_FOLDERS = {"fighter", "corvette", "frigate", "cruiser", "battleship", "capital", "freighter"}


def is_role_folder(content, race, folder):
    """STSA folders are clusters (cN); human vanilla folders are tech clusters;
    every other vanilla folder is a generic role folder if its name is a hull role."""
    if content == "stsa":
        return False
    if race == "human":
        return False
    return folder in ROLE_FOLDERS


def read_header(path):
    kv = {}
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        if "=" in line and not line.startswith((" ", "\t", "#")) and not line[0].isdigit():
            k, v = line.split("=", 1)
            if k not in kv:
                kv[k] = v.strip()
    return kv


def tags_for(path):
    rel = path.relative_to(CONTENT).parts  # (content, race, folder, 'designs', 'ships', file)
    content, race, folder = rel[0], rel[1], rel[2]
    kv = read_header(path)
    role = kv.get("Role", "").lower()
    tags = [f"content/{content}", f"race/{race}"]
    if is_role_folder(content, race, folder):
        tags.append(f"role/{folder}")
    else:
        tags.append(f"cluster/{folder}")
    if role:
        tags.append(f"role/{role}")
    hull = kv.get("Hull", "")
    if hull:
        tags.append("hull/" + hull.replace(" ", "_"))
    stance = kv.get("DefaultCombatState", "")
    if stance:
        tags.append(f"stance/{stance}")
    fleet = kv.get("FleetPosition", "")
    if fleet:
        tags.append(f"fleet/{fleet}")
    # stable, case-insensitive order with duplicates removed
    seen, out = set(), []
    for t in sorted(set(tags), key=str.lower):
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def get_tags(path):
    if not hasattr(os, "getxattr"):
        return []
    try:
        raw = os.getxattr(path, "user.xdg.tags")
    except OSError:
        return []
    return [t for t in raw.decode("utf-8", errors="replace").split(",") if t]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="print changes, do not write")
    ap.add_argument("--check", action="store_true", help="report only, do not write")
    ap.add_argument("--verbose", "-v", action="store_true")
    args = ap.parse_args()

    files = sorted(CONTENT.rglob("*.design"))
    if not files:
        print("no designs under", CONTENT)
        return 1
    changed = same = 0
    tag_count = 0
    sample = []
    for path in files:
        try:
            want = tags_for(path)
            old = get_tags(path)
            user = [t for t in old if not t.startswith(OWNED_PREFIXES)]
            merged = sorted(set(user + want), key=str.lower)
            tag_count += len(want)
            if merged == old:
                same += 1
                if args.verbose and len(sample) < 3:
                    sample.append((path.relative_to(ROOT).as_posix(), merged))
                continue
            changed += 1
            if len(sample) < 3:
                sample.append((path.relative_to(ROOT).as_posix(), merged))
            if args.dry_run or args.check:
                continue
            value = ",".join(merged).encode("utf-8")
            try:
                os.setxattr(path, "user.xdg.tags", value)
            except OSError as exc:
                print(f"cannot set xattr on {path}: {exc}", file=sys.stderr)
                return 2
        except Exception as exc:  # noqa: BLE001 - report the file and keep going
            print(f"error on {path}: {exc}", file=sys.stderr)
            return 2

    action = "would change" if (args.dry_run or args.check) else "changed"
    print(f"designs={len(files)} {action}={changed} up_to_date={same} tags_per_design_avg={tag_count / len(files):.1f}")
    for name, tags in sample:
        print(f"  {name}: {','.join(tags)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
