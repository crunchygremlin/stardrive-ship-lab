#!/usr/bin/env python3
"""Build the LLM Ships test mod from content/vanilla.

The mod is vanilla BlackBox content (hulls, techs, weapons, modules, races) with
UseVanillaShips: false: the game loads no vanilla ship design and only the designs
in the mod's ShipDesigns folder. The generator copies every design under
content/vanilla/ into the mod and adds the ModName header (the spawn filter when
UseVanillaShips is false); the source designs keep no ModName, so they still load
in vanilla play.

    python3 scripts/tools/make-mod.py
    python3 scripts/tools/make-mod.py --dest "/mnt/fire/StarDrive/game/Mods/LLM Ships"
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(REPO, "content", "vanilla")
MOD_SRC = os.path.join(REPO, "mods", "llm-ships")
DEFAULT_DEST = os.path.join(os.environ.get("STARDRIVE_ROOT", "/mnt/fire/StarDrive"),
                            "game", "Mods", "LLM Ships")
MOD_NAME = "LLM Ships"


def add_modname(text):
    """Insert ModName=<MOD_NAME> right after the Hull= header line.

    The parser checks the mod filter at the ModName= line, and that check needs
    the hull already read: ModName= before Hull= disables the design.
    """
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith("Hull="):
            eol = "\r\n" if line.endswith("\r\n") else "\n"
            lines.insert(i + 1, f"ModName={MOD_NAME}{eol}")
            return "".join(lines)
    raise ValueError("design has no Hull= line")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dest", default=DEFAULT_DEST, help="mod folder in the game tree")
    args = ap.parse_args()
    dest = args.dest
    designs = []
    for root, _, files in os.walk(SRC):
        for fn in sorted(files):
            if fn.endswith(".design"):
                designs.append(os.path.join(root, fn))
    designs.sort()
    if not designs:
        sys.exit(f"no designs under {SRC}")

    os.makedirs(dest, exist_ok=True)
    out = os.path.join(dest, "ShipDesigns")
    if os.path.isdir(out):
        shutil.rmtree(out)
    for path in designs:
        rel = os.path.relpath(path, SRC)
        parts = rel.split(os.sep)
        # <race>/<cluster|role>/designs/ships/<name>.design
        if len(parts) != 5 or parts[2:4] != ["designs", "ships"]:
            sys.exit(f"unexpected design path: {rel}")
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            text = f.read()
        with open(path, "rb") as f:
            bom = f.read(3) == b"\xef\xbb\xbf"
        tagged = add_modname(text)
        target = os.path.join(out, parts[0], parts[1], parts[4])
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
            f.write(tagged)

    shutil.copyfile(os.path.join(MOD_SRC, "Globals.yaml"), os.path.join(dest, "Globals.yaml"))
    shutil.copyfile(os.path.join(MOD_SRC, "mod_icon.png"), os.path.join(dest, "mod_icon.png"))
    print(f"built mod '{MOD_NAME}' at {dest}: {len(designs)} designs in ShipDesigns/")


if __name__ == "__main__":
    main()
