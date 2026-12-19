# Ship-lab placement rule

**Any file associated with the ship-lab lives in the ship-lab repo**
(`~/Code/stardrive-ship-lab`). Nothing canonical lives only under
`/mnt/fire/StarDrive/combat-data/` or only in the game tree. `combat-data/`
holds flight logs and run output only. The game's `ShipDesigns` tree is a
working copy: the engine loads designs from there, so a design must be copied
there to be flown, but the game tree is never the only copy.

## The four kinds of file

| kind | home | tracked? |
|---|---|---|
| **MCP / Mosan / tools** | `mcp/`, `.mosan/`, `scripts/` in ship-lab | yes |
| **Ship packs (final products)** | `ships/<pack>/` in ship-lab | yes — a pack is the shippable product |
| **Working designs** (being flown/prototyped) | `game/Content/ShipDesigns/Prototypes/` (game tree, loaded by the engine), mirrored into ship-lab `ships/` when promoted | working copy only; canonical copy is the pack |
| **Evolution intermediates** (knob designs, screening sweeps, lineage piles) | run output under `combat-data/` (logs) | **no** — never packed, however good one looks |

## Designs: packs vs intermediates

- **Final product ship packs** live in the ship-lab repo. A pack is a named,
  finished set (e.g. a fleet set for one mod/era) that can be copied into a
  mod's `ShipDesigns` wholesale. Only selected finals enter a pack.
- **Evolution knob designs stay out.** The b1/b2/b3/b4 lineage piles, `gen*`
  generations, era pools and screening variants (the FB run's p/q/r/w variant
  letters) are measurement intermediates. They are run output, kept like logs.
  Promoting one means copying that one file into a pack — never importing the
  pile.
- The existing flat `ships/*.design` (100 tracked flat LLM designs, plus 70
  in `ships/packs/` and 99 in `crawl/designs/` — 269 on disk as of 2026-12-11)
  is the current pack store, pre-pack-taxonomy. New packs go in `ships/<pack-name>/`;
  the flat files are grandfathered and get grouped when their pack is named.

## Where things actually are today (2026-12-18)

- Skill / Mosan: the old skill file is archived at `stardrive-ship-lab/archive/SKILL.md.2026-12-18`.
  Skill content and references live in the Mosan graph (`stardrive-ship-lab/.mosan/mosan.db`,
  project `shiplab`). The old fire path `combat-data/skills/llm-ship-construction/` is removed.
- MCP server: `stardrive-ship-lab/mcp/` (zero-dependency stdio server, reads Mosan live).
  DB edits are visible without restart; server-code edits need a client restart. See `mcp/README.md`.
- Tools canonical: `stardrive-ship-lab/scripts/tools/` and `scripts/fleet-lab/`.
  The three tracked `.sh` wrappers in fire are symlinks to them.
- Designs: 100 tracked flat in ship-lab `ships/` (+ 70 in `ships/packs/`, + 99
  in `crawl/designs/` = 269 on disk 2026-12-11). The game-working copies sit in
  `game/Content/ShipDesigns/Prototypes/` (mostly untracked, including 48
  untracked `FB*` latest-run designs, of which 3 are tracked).
- Evolution piles (`combat-data/evolution/b1..b4/*.json`, pools, gen logs):
  run output in fire, gitignored, deliberately not in either repo. The
  evolution *code and method docs* are in ship-lab Mosan nodes under
  `references/evolution/...`.
- Flight logs, arena/duel JSON: `combat-data/` only, by design.

## For the next agent (DeepSeek and friends)

1. Write new build knowledge into the ship-lab Mosan graph (through the shiplab MCP tools or the
   tools in `mcp/`), and new tools into `scripts/` in this repo, not into fire.
2. To fly a design, copy it into `Prototypes/`; to keep it, promote it into a
   pack under `ships/`.
3. Do not create a new canonical home. If a file must exist in fire to run,
   symlink it from here or copy it as a working copy — ship-lab stays canonical.
4. `references/mods/<mod>/` is content data per mod; "content" is the better
   term than "mod" (vanilla is a mod too) — rename deferred to the framework pass.
