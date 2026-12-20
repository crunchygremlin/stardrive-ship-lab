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
| **Ship designs (final products)** | `content/<content>/<race>/<cluster|role>/designs/ships/` in ship-lab (since 2026-12-20; manifest `plan/content-reorg-manifest.tsv`) | yes — the design is the shippable product |
| **Working designs** (being flown/prototyped) | `game/Content/ShipDesigns/Prototypes/` (game tree, loaded by the engine), mirrored into ship-lab `content/` when promoted | working copy only; canonical copy is in `content/` |
| **Evolution intermediates** (knob designs, screening sweeps, lineage piles) | run output under `combat-data/` (logs) | **no** — never packed, however good one looks |

## Designs: packs vs intermediates

- **Final product ship designs** live in the ship-lab content tree:
  `content/<content>/<race>/<cluster|role>/designs/ships/`. `<content>` is the
  loaded content (`vanilla`, or the mod folder: `stsa`); `<race>` is the race
  folder; `<cluster|role>` is a tech cluster (vanilla: `beam, defence, drain,
  engines, kinetic, ordnance, pd, power, relic, shell`; human also uses the
  utility clusters `carrier, bomber, support`; STSA: `c1`..`c11`) or, for a
  vanilla race line with no tech cluster, a generic hull role folder named
  after the design's `Role=` in lower case (`fighter, corvette, frigate,
  cruiser, battleship, capital, freighter`) — the `cordrazine/freighter`
  pattern. Only selected finals enter the tree.
- **Metadata and tags.** Design header keys: `Cluster=` (tech cluster or
  role folder), `ClassChampion=` (`True`/`False`),   `ShipPackReady=`
  (`True`/`False`, ready to use in game with the other ships in its pack),
  `Evolutions=` (integer count of recorded evolution steps from the lineage
  root in testing; root `0`, one change from the parent = +1), and optional
  `FleetPosition=` (`Rear`, `Screen`, `Center`,
  `Left`, `Right`, `Flank`, `Any`) and `Intention=` (one line); the game
  parser ignores unknown header keys. Sources and counts are in
  `ships/README.md` and `ships/EVOLUTIONS.md`. Local KDE/Dolphin file tags (`user.xdg.tags` xattr) are
  applied by `python3 scripts/tools/tag-designs.py`; they are local
  filesystem metadata, not tracked in git.
- **Evolution knob designs stay out.** The b1/b2/b3/b4 lineage piles, `gen*`
  generations, era pools and screening variants (the FB run's p/q/r/w variant
  letters) are measurement intermediates. They are run output, kept like logs.
  Promoting one means copying that one file into the content tree — never
  importing the pile.
- The old flat `ships/*.design`, `ships/packs/*/`, `ships/vulfen-all-hulls/`
  and `crawl/designs/` store was moved into `content/` on 2026-12-20: 305
  designs, plus 1 superseded duplicate in `archive/superseded/`. `ships/` now
  keeps only the pack READMEs and pile specs; `crawl/` keeps the tool and
  specs. Every old path -> new path is in `plan/content-reorg-manifest.tsv`.

## Where things actually are today (2026-12-20)

- Skill / Mosan: the old skill file is archived at `stardrive-ship-lab/archive/SKILL.md.2026-12-18`.
  Skill content and references live in the Mosan graph (`stardrive-ship-lab/.mosan/mosan.db`,
  project `shiplab`). The old fire path `combat-data/skills/llm-ship-construction/` is removed.
- MCP server: `stardrive-ship-lab/mcp/` (zero-dependency stdio server, reads Mosan live).
  DB edits are visible without restart; server-code edits need a client restart. See `mcp/README.md`.
- Tools canonical: `stardrive-ship-lab/scripts/tools/` and `scripts/fleet-lab/`.
  The three tracked `.sh` wrappers in fire are symlinks to them.
- Designs: 305 under `content/` — 111 in `content/stsa/` (18 races, clusters
  c1..c11) and 194 in `content/vanilla/` (11 races; clusters and generic role
  folders; 25 Vulfen carry a recorded cluster, 169 others sorted by main tech
  from name and modules). 52 race-line designs moved from mislabeled `ordnance`
  folders to generic role folders (`content/vanilla/<race>/<role>/`); the
  `human`, `opteris` and `vulfen` `ordnance` folders keep only clustered
  designs. 1 superseded duplicate in `archive/superseded/`. Manifest:
  `plan/content-reorg-manifest.tsv`. `ships/` keeps the pack READMEs and
  `*.spec.json` pile specs; `crawl/` keeps `tech-crawl.py` and `specs/`. The
  game-working copies sit in `game/Content/ShipDesigns/Prototypes/` (mostly
  untracked, including 48 untracked `FB*` latest-run designs, of which 3 are
  tracked). `viewer.html` (built by `build-site.py`) decodes every design to a
  drawn layout with a left library tree (directories + design metadata) and a
  right ship pane with race banner, metadata and shipyard stats.
- Evolution piles (`combat-data/evolution/b1..b4/*.json`, pools, gen logs):
  run output in fire, gitignored, deliberately not in either repo. The
  evolution *code and method docs* are in ship-lab Mosan nodes under
  `references/evolution/...`.
- Flight logs, arena/duel JSON: `combat-data/` only, by design.

## For the next agent (DeepSeek and friends)

1. Write new build knowledge into the ship-lab Mosan graph (through the shiplab MCP tools or the
   tools in `mcp/`), and new tools into `scripts/` in this repo, not into fire.
2. To fly a design, copy it into `Prototypes/`; to keep it, put it in
   `content/<content>/<race>/<cluster|role>/designs/ships/` (rule
   `n_mxvicjtp_ee2a0f`); use a generic hull role folder for a race line with
   no tech cluster. Run `scripts/tools/tag-designs.py` after moving or adding
   designs, and keep `Cluster=`, `ClassChampion=`, `ShipPackReady=`,
   `Evolutions=` and `FleetPosition=` / `Intention=` current.
3. Do not create a new canonical home. If a file must exist in fire to run,
   symlink it from here or copy it as a working copy — ship-lab stays canonical.
4. `references/mods/<mod>/` is content data per mod; "content" is the better
   term than "mod" (vanilla is a mod too) — rename deferred to the framework pass.
