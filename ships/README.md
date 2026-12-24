# Ships — where the designs live

Every ship design is one `.design` file in the **content tree**:

    content/<content>/<race>/<cluster|role>/designs/ships/<design>.design

- `<content>` — the loaded content: `vanilla`, or the mod folder (`stsa` for
  `ModName=Star Trek`).
- `<race>` — the race folder: `human` (Terran style), `vulfen`, `cordrazine`,
  `kulrathi`, `opteris`, `pollops`, `ralyeh`, `remnant`, `corsairs`, `draugar`,
  `draylok` for vanilla; the 18 crawl race folders (`starfleet`, `romulan`,
  `cardassia`, `klingon`, `dominion`, `freeborg`, `orion-syndicate`, `vulcan`,
  `species8472`, ...) for STSA.
- `<cluster>` — a tech cluster. Vanilla human uses the ten cluster names
  `beam, defence, drain, engines, kinetic, ordnance, pd, power, relic, shell`,
  plus the utility clusters `carrier, bomber, support`; the other vanilla races
  keep only the clusters recorded for them (for example `vulfen/beam`, ...).
  STSA uses the mod cluster ids: `c1` Cordrazine/Draylok/Human/Kulrathi/
  Opteris/Pollops/Ralyeh/Vulfen, `c2` Corsairs/Draugar, `c3` Cardassia,
  `c4` Dominion, `c5` FreeBorg, `c6` Klingon, `c7` Orion Syndicate, `c8`
  Remnant, `c9` Romulan, `c10` StarFleet, `c11` Vulcan/Species8472.
- `<role>` — a **generic role folder** for a vanilla race line that has no
  tech cluster: the folder name is the design's `Role=` in lower case
  (`fighter`, `corvette`, `frigate`, `cruiser`, `battleship`, `capital`,
  `freighter`). Pattern: `content/vanilla/cordrazine/freighter/`. A folder is
  a cluster folder, not a role folder, for every STSA `cN` folder and every
  `content/vanilla/human/*` folder; other vanilla folders whose name is a hull
  role are role folders.

Counts (moved 2026-12-20, plus the two flank-utility designs 2026-12-21):
**314 designs under `content/`** — 111 in `content/stsa/` (18 races; clusters
c1..c11) and 203 in `content/vanilla/` (11 races; clusters and generic role
folders). The two new ones, `LLM B5 Flank Support` and `LLM B6 Hangar Escort`,
sit in `content/vanilla/human/support/` with `Cluster=support`,
`FleetPosition=Flank` and `Evolutions=0` (pack: `ships/packs/flank-utility/`). The 52 race-line designs from
9 single-cluster packs and 6 unclustered vulfen-line hulls were moved out of
the mislabeled `ordnance` folders into generic role folders; the remaining
`ordnance` folders hold only clustered designs (`human/ordnance` 16,
`opteris/ordnance` 2 FB Worker hulls, `vulfen/ordnance` 1 recorded-cluster
ship). Of the vanilla designs, 25 Vulfen carry a recorded cluster (15
from the vulfen-line cluster fits, 10 from vulfen-all-hulls); the other 169
were sorted by main tech from their name and modules; the five new Opteris
beam refits sit beside their starters in `content/vanilla/opteris/<role>/`
with `Cluster=<role>` (as does `LLM Opteris Chitin Beam`). One superseded duplicate
(`LLM Vulfen Corvette Beam mk1` from vulfen-line) is in `archive/superseded/`;
the vulfen-all-hulls copy is the current one. Every old path and its new
location is in `plan/content-reorg-manifest.tsv`; the rule is
`n_mxvicjtp_ee2a0f` in the ship-lab Mosan DB.

## What stays in this folder

- `packs/<pack-name>/README.md` and `*.spec.json` — pack table and pile specs.
- `vulfen-all-hulls/README.md` — the Gate 1 table for the Vulfen all-hulls set.
- `EVOLUTIONS.md` — evolution-depth convention, lineage chains and transcript sources.
- `RACE-SCHEME.md` — per-race doctrine notes.

## Rules

- One design is one `.design` file in the content tree. Do not put evolution
  intermediates here: the b1/b2/b3/b4 knob runs, screening sweeps and
  variant-letter iterations (p/q/r/w/...) are run output, not products. They
  stay in `combat-data/` (logs) until one file is selected as final and copied
  into the content tree.
- The game's load path is `game/Content/ShipDesigns/Prototypes/` (a working
  copy). That is where a design is flown from; it is not the canonical home.
  Copy a design from `content/` into the game tree to fly it.
- The knowledge rule: know what content you are working with; do not guess.

See `../PLACEMENT.md` for the full rule.

## Per-race lines (2026-12-10)

| pack | contents | designs now under |
|---|---|---|
| `packs/cordrazine-line/` | 6 — Ving/Litving/Metving/Storving/Dodaving/Mordaving | `content/vanilla/cordrazine/<role>/` (fighter, corvette, frigate, cruiser, battleship, capital) |
| `packs/kulrathi-line/` | 6 — Fang/Razor/Talon/Mauler/Ravager/Yamamoto | `content/vanilla/kulrathi/<role>/` |
| `packs/vulfen-line/` | 6 — Type I/III/VII/X/XIII/XIX (+ 9 cluster fits) | `content/vanilla/vulfen/<role>/` (6 hulls) and `content/vanilla/vulfen/<cluster>/` |
| `packs/draylok-line/` | 6 — Wisp/Crescent/Scythe/BirdofPrey/Warbird/Sentinel | `content/vanilla/draylok/<role>/` |
| `packs/opteris-line/` | 6 starters + 6 beam refits — Drone/Worker/Soldier/Chitin/Hiver/Queen | `content/vanilla/opteris/<role>/` |
| `packs/pollops-line/` | 6 — Thorn/Thicket/Fern/Chrysalis/CorpseFlower/Entangler | `content/vanilla/pollops/<role>/` |
| `packs/ralyeh-line/` | 6 — Inquisitor/Missionary/Zion/Acolyte/Sceptre/Godcaller | `content/vanilla/ralyeh/<role>/` |
| `packs/remnant-line/` | 6 — XenoFighter/XenoGunship/AncientFrigate/XenoCruiser/XenoHeavyCruiser/Behemoth | `content/vanilla/remnant/<role>/` |
| `packs/draugar-line/` | 2 — DraugFighter/DraugFighterAdvanced (race has no larger combat hull) | `content/vanilla/draugar/fighter/` |
| `packs/corsair-line/` | 2 — HeavyFrigate/CorsairFlagShip (race has no fighter/battleship hull) | `content/vanilla/corsairs/{frigate,cruiser}/` |
| `packs/terran-line/` | 5 — Hunter/Gunboat/HeavyGunboat/Dreadnought (ordnance), LightCarrier (carrier) | `content/vanilla/human/{ordnance,carrier}/` |
| `packs/fb-line/` | Terran finals in kinetic, beam, carrier, ordnance; Opteris Worker hulls in ordnance and beam | `content/vanilla/human/<cluster>/`, `content/vanilla/opteris/<cluster>/` |
| `vulfen-all-hulls/` | 10 — 7 combat hulls (beam), 3 freighters | `content/vanilla/vulfen/beam/` and `content/vanilla/vulfen/freighter/` |

Each pack: README table + pile `*.spec.json`. Built via
`scripts/tools/mkdesign.py` with per-hull scaled piles; Gate 1
(completion ≥75, weapons ≥1, no Critical) passes 56/56. The Terran fighter
(`LLM Wasp Duo`) and Kestrel carrier line remain the measured champions —
these race lines are validated starters, not yet ablation-tuned.

## Design metadata

Six optional header keys in a `.design` file (before `ShipCategory=` and
`ModuleUIDs=`/`Modules=`) add intent and status without touching the game
format. The game's `ShipDesign_WriterParser.cs` reads `Key=Value` header lines
and ignores keys it does not know; placement lines start only after `Modules=`.

- `FleetPosition=` — where the ship sorts in a fleet. Values follow the
  `Fleet.cs` sort order: `Rear`, `Screen`, `Center`, `Left`, `Right`; `Flank`
  (either wing) and `Any` are also accepted.
- `Intention=` — one free-text line: what the design is for.
- `Cluster=` — the tech cluster from the design directory (manifest
  `plan/content-reorg-manifest.tsv`): for example `defence`, `kinetic`,
  `ordnance`, an STSA id `c1`..`c11`, or the role folder name for an
  unclustered race line (`freighter`, `battleship`, ...).
- `ClassChampion=` — `True` when the design is a documented champion of its
  class, else `False`. The 11 `True` designs are the nine LLM champions on
  `state.html` (`LLM Broadside LRM`, `LLM Shield 5R`, `LLM Shield 5R BR`,
  `LLM Armour R5`, `LLM LRM Orbit`, `LLM Shield 5R OL`, `LLM Intcept PD`,
  `LLM Intcept PD SR`, `LLM Intcept Shield`) plus the measured champions
  `LLM Wasp Duo` and `LLM Kestrel CV7`. `Talon Slayer mk1` is a champion but
  is not in the content tree.
- `ShipPackReady=` — `True` when the design is ready to use in game with the
  other ships in its pack. The 100 designs that came from `ships/packs/*` and
  `ships/vulfen-all-hulls` are `True`; the 211 older test designs and STSA
  crawl designs are `False`.
- `Evolutions=` — integer count of recorded evolution steps from the design's
  lineage root in testing. The root is `0`; each recorded rebuild, knob, gun,
  stance, armour or layout change from its parent adds `1` (distance from
  root, the FIELD.md `evo` convention). Stock designs used as skeletons are
  the start of a line (not a step); recorded intermediates not in `content/`
  still count. 89 of the 311 content designs are nonzero (1–15 steps) and 222
  are `0` (no recorded predecessor: fresh race-line packs, STSA crawl rungs,
  old one-off test arms). Chains and session-transcript sources are in
  `ships/EVOLUTIONS.md`.

`FleetPosition=Rear` was set for non-warship roles (`carrier`, `bomber`,
`support`, `troopShip`, `freighter`; 36 designs), plus the FB billets
`FB B1p Flagship` (Center), `FB B2p Battery` (Center), `FB B3w Screen` (Screen),
`FB B6 Escort` (Flank), `FB CV LongRange` (Center), each with an `Intention`.
All other designs leave `FleetPosition`/`Intention` unset until decided.
The rules are in the ship-lab Mosan DB (`shiplab_query contains
"ClassChampion"` and `shiplab_query contains "FleetPosition"`).

## File tags (KDE Dolphin / Baloo)

Designs carry local file tags in the `user.xdg.tags` xattr (KDE/Dolphin's format,
comma-separated; `/` gives a tag hierarchy). Tags are filesystem metadata, not
git content, so a copy made without xattrs loses them — rerun:

    python3 scripts/tools/tag-designs.py            # apply
    python3 scripts/tools/tag-designs.py --check    # report only

Tags per design: `content/vanilla|stsa`, `race/<race>`, `cluster/<cluster>` for
a cluster folder or `role/<folder>` for a generic role folder, `role/<Role>`
(the design role), `hull/<Race>/<Type>`, `stance/<DefaultCombatState>`, and
`fleet/<FleetPosition>` when present. The script keeps user tags that do not
start with a managed prefix. Dolphin shows and sorts by these tags when Baloo
indexing is enabled.

## Viewer

`viewer.html` is built by `python3 build-site.py` (and served with the rest of
the site). The left column is a **library tree** built from the content
directories and design-file header: `content > race > cluster/role folder > ship`.
Each ship entry carries a star for `ClassChampion=True`, a `pack` badge for
`ShipPackReady=True` and an `eN` badge when `Evolutions=N` (N > 0). The search box
matches name, hull, module, cluster, role, stance, fleet position, intention
and path; two toggles filter to class champions and ship-pack-ready designs.

The right pane shows the selected ship: race banner (from
`assets/races/<race>.png`, converted from the game's
`Content/Textures/Races/<Race>.dds`; races with no banner get an emblem), name,
chips, the header metadata (`Cluster`, `ClassChampion`, `ShipPackReady`,
`Evolutions`, `FleetPosition`), `Intention`, the layout as an SVG (one square
per cell, left edge = bow, module class colour, module UID on hover), the full
module list, and the shipyard totals — cells used and completion %, modules,
power store/flow/draw, weapons/dps/range, ordnance per shot, hull/shield, cost
and mass — read from `combat-data/catalog.txt` in the StarDrive checkout when
present, plus a link to the `.design` file. STSA designs whose modules are not
in the game catalog show layout and cells only. The selected design name is
kept in the URL hash.
