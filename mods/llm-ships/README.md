# LLM Ships — our own test mod

A StarDrive BlackBox mod: **vanilla BlackBox content, no vanilla ships, only our
designs.**

- Content: vanilla hulls, modules, weapons, techs, buildings and races. Every
  `Globals.yaml` value is inherited from the game's vanilla `Content/Globals.yaml`;
  the mod sets only its `Mod:` block.
- Ships: `UseVanillaShips: false`, so the engine loads **no** vanilla (BlackBox)
  design and takes every ship from the mod's own `ShipDesigns` folder.
- The folder holds every design in `content/vanilla/` (200 designs on 2026-12-20),
  copied with `ModName=LLM Ships` added to the header. The source designs under
  `content/vanilla/` stay untagged (no `ModName`), so they still load in vanilla play.

## Build

`scripts/tools/make-mod.py` generates the mod folder in the game tree:

```bash
python3 ~/Code/stardrive-ship-lab/scripts/tools/make-mod.py
# -> /mnt/fire/StarDrive/game/Mods/LLM Ships/{Globals.yaml,mod_icon.png,ShipDesigns/...}
```

Run it again after a design under `content/vanilla/` changes. `--dest` writes to
another folder. This repo keeps the mod source (`Globals.yaml`, `mod_icon.png`, this
README and the generator); the game folder is the working copy the engine reads.

## Pass `ModName`

`ModName` is a spawn filter, not a label. With `UseVanillaShips: false` a design
loads only when its `ModName` equals the active mod's `Name` (`LLM Ships`). That
is why the mod copy is tagged and the `content/vanilla/` source is not.

## Fly it in the harness

The test runner reads `STARDRIVE_TEST_MOD` (a path relative to the game folder) and
loads the mod's content instead of vanilla. From `UnitTests/bin/Debug`:

```bash
STARDRIVE_TEST_MOD="Mods/LLM Ships" NOBUILD=1 bash run.sh check /tmp/spec.txt
STARDRIVE_TEST_MOD="Mods/LLM Ships" NOBUILD=1 STARDRIVE_COMBAT_SECONDS=60 bash run.sh arena /tmp/g2.txt
```

In the game, pick the mod on the mods screen (it lists the folders under `game/Mods/`).

## Limits

The mod ships no vanilla utility designs (colony, constructor, troop, supply,
mining, stations, mandatory platforms), and none of ours cover those roles yet. A
normal new game with this mod logs the missing race-default design asserts; the
harness `check` and `arena` commands do not run that assert and fly our designs
normally.
