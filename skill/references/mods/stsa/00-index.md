# Star Trek: Shattered Alliance - index

mod: Star Trek: Shattered Alliance
kind: index
id: -
scope: whole mod

The method lives in `../../../SKILL.md` (published as
`https://crunchygremlin.github.io/stardrive-ship-lab/skill.html`). This file is data and routing only.
It is the mod's single entry point; read it, then the one cluster file the brief names, plus
`ladder.md` when a price or a rung matters, and `tech-strategies.md` when the plan is the question.

**Loads when:** `<game>/Mods/Star Trek/Globals.yaml` exists and its `Globals: Mod: Name:` reads
`"Star Trek"` (`UseVanillaShips: false`, `UseVanillaTechs: false`). A checkout whose `Mods/` holds only
`ExampleMod` is vanilla, and this directory does not apply to it. The check is core §10b.

## Scope

**Rebuild only races that can research ships.** The set is the races with a hull reach in the tree
in v1.60.0017 (16 races); the 0014 crawl's 17-race / 99-design set is pre-0017 and must be re-flown
before quoting (513 modules changed Cost/HP, see below). Four race files
are out, and none of them gets a line:

| race | why it is out |
|---|---|
| Remnant | the bench, not a line: it has hulls (480 and up) and its own techs, but all stock designs are broken and it flies against every rung instead of holding one (C9) |
| Draugar | designs but no hull any reach unlocks, so it cannot build one |
| Unknown | no designs, modules or hulls at all |

Do not author a design for a race this scope excludes just to fill a table or a gap count.

## Divergences

Five, all content.

| # | what STSA changes | flags and numbers | where |
|---|---|---|---|
| 1 | ships and techs are the mod's own | `UseVanillaShips: false`, `UseVanillaTechs: false`: 16 races, 290 hulls, 1,979 mod + 1,916 vanilla-loadable designs (v1.60.0017). Every hull gate and every `reach` is STSA's | `notes.md`, `ladder.md` |
| 2 | modules, weapons, buildings and races are inherited | `UseVanillaModules/Weapons/Buildings: true`, but `UseVanillaRaces: false` (0017 flipped this): a plain vanilla UID is valid and its cells, dps, mass and cost are the skill's, but its unlocking tech is STSA's, so its `reach` is not | `notes.md`, `ladder.md` |
| 3 | each people gets a prefixed variant beside the plain UID | `Kli_`, `Fed_`, `Car_`, `Vul_`, `Bor_`, `dom_`, `Rom_`, `S8472_`: `SteelArmorSmall` 2,000 hp against `Vul_` 3,000 and `Fed_` 3,045; Klingon steel is 950 (Kli_Pla 1,045). A design names the prefixed one | `ladder.md` |
| 4 | a tech row unlocks one module per people | `PhotonTorpedo_Mk1` hands each race a different module, so "a tech" is not one module and a rung is not one bill | `ladder.md`, each cluster |
| 5 | the AI picker is off | `DisableShipPicker: true`: the AI fields its cheapest buildable ship, not its best, and that is what a design is measured against | `notes.md` |

## Flags

`game/Mods/Star Trek/Globals.yaml`, or
`~/Code/STSA-Ship/stardrives/stardrive1/game/Mods/Star Trek/Globals.yaml`:

```
grep -E 'UseVanilla|DisableShipPicker|ResearchCost|LineFocusing|EnableHullPlates' \
  "$HOME/Code/STSA-Ship/stardrives/stardrive1/game/Mods/Star Trek/Globals.yaml"
```

| flag | value | consequence |
|---|---|---|
| `UseVanillaShips` | false | every vanilla hull UID is invalid; only the 290 STSA hulls exist (0017) |
| `UseVanillaTechs` | false | the tech tree is STSA's; every vanilla `reach` is wrong |
| `UseVanillaModules` | true | plain vanilla module UIDs are valid; cells, dps, mass and cost are the skill's |
| `UseVanillaWeapons` | true | same, for weapon-type data |
| `UseVanillaBuildings` | true | planet and station buildings are vanilla's |
| `UseVanillaRaces` | false | race files, defaults and traits are the mod's (0017 changed from true) |
| `EnableHullPlates` | true | hull plates enabled (0017) |
| `MaxOpponents` | 10 | (0017; was 12) |
| `DisableShipPicker` | true | the AI fields its cheapest buildable ship, not its best |
| `ChangeResearchCostBasedOnSize` | true | a bigger hull costs more research, so a rung's price depends on the hull |
| `EnableShipTechLineFocusing` | false | no line focusing; the cheapest design's bill drives research |

Loading and spawn rules: `notes.md`.

## Where the data lives

The working copy is `~/Code/STSA-Ship` (deprecated repo since 2026-12-10; knowledge and tools migrated here - see `records/` below and `scripts/stsa/`). `/mnt/fire/StarDrive` is the pristine vanilla checkout and is
never modified. Modded installs live in `stardrives/stardriveN/` (gitignored); the committed product is
`designs/`.

| path | what it is |
|---|---|
| `docs/stsa-data.json` | merged dataset: designs, races, hulls, clusters, checks |
| `docs/roster.md` | clusters x eras x roles, generated (snapshot left in the deprecated repo; inventory below carries the 0017 numbers) |
| `docs/status.md` | broken ships, foreign hulls, dead modules, missing defaults (snapshot left in the deprecated repo; inventory below carries the 0017 numbers) |
| `docs/lines.html` | per-race line results and the damage exchange |
| `records/cluster-board.md` | what each cluster has, what is dead, what is next |
| `records/race-lines.md` | the era-2 corvette pass: 18 races, 52 designs, 256 flights |
| `records/tech-crawl.md` | the 17-race crawl: rules, bench, 99 designs, result table |
| `records/crawl-ledger.md` | the crawl rung by rung, 99 rows across 17 races |
| `records/*-line-plan.md` | per-race plans |
| `~/Code/STSA-Ship/specs/bench-races.txt` | the 256-line Remnant bench spec |
| `~/Code/STSA-Ship/specs/layouts/` | 95 `.layout` sources; `~/Code/STSA-Ship/specs/matrix/` has 7 step specs (left in the deprecated repo) |
| `records/instrumentation-knobs.md` | every harness knob, its default and what it allows |
| `designs/` | the committed product, by race folder (left in the deprecated repo; not migrated) |
| `docs/designs/` | 40 published designs |

Commands run from the `stardrive-ship-lab` checkout root (the `scripts/stsa/` tools take the STSA working copy as `STSA_SHIP_REPO`, default `~/Code/STSA-Ship`):

```bash
python3 scripts/stsa/stsa-scan.py --repo stardrives/stardrive1 --mod "Star Trek" --out docs
python3 scripts/stsa/build-page.py                       # status page from stsa-data.json
python3 scripts/stsa/build-lines-page.py                 # lines.html
python3 scripts/stsa/tech-line.py --switches             # flags, gates, free set
python3 scripts/stsa/tech-line.py --races                # every race's first rung per role
python3 scripts/stsa/tech-line.py --race Klingon --fruit 900 --role frigate
python3 scripts/stsa/tech-walk.py --json ~/Code/STSA-Ship/specs/tech-walk.json      # 149 budget steps
python3 scripts/stsa/step-matrix.py --walk ~/Code/STSA-Ship/specs/tech-walk.json --steps 1-9
python3 scripts/stsa/race-brief.py --race Cardassia --json /tmp/car.json
python3 scripts/stsa/race-fill.py --all --dry            # the race-pass plan, no files
python3 scripts/stsa/design-bill.py designs/*.design --race StarFleet
python3 scripts/stsa/line-groups.py                      # research-cost groups
python3 scripts/stsa/aar.py <run-root> --race Klingon    # after-action, per opponent
python3 scripts/stsa/race-record.py                      # the race pass, rolled up
bash scripts/stsa/arena-parallel.sh ~/Code/STSA-Ship/specs/matrix/step-001.txt 32 60 4
```

Arena spec: one line per flight, `Attacker|Defender|tag[|wing]`, comments allowed, minimum two lines
per map.

## Inventory

Scan of 2026-12-08, v1.60.0017 (`docs/status.md`, `docs/roster.md`):

| | |
|---|---:|
| races | 16 |
| hulls | 290 (291 files) |
| mod designs | 1,979 (+1,916 vanilla) |
| techs | 380 scanned, **368 runtime** (292 tree + 46 secret + 14 hidden + 16 free, `tech-line.py --switches`) |
| clusters | 13 |
| eras | 8 (`era_edges` [[0,9000],[9600,10570],[12000,12350],[13000,13000],[16000],[18000],[20000],[21000]]) |

Era edges (0017, 8 eras): E1 0-9,000 · E2 9,600-10,570 · E3 12,000-12,350 · E4 13,000 · E5 16,000 · E6 18,000 · E7 20,000 · E8 21,000. (0014 had 6 eras to 21,000; era-band prose in `tech-strategies.md` predates this.)

Cluster numbering changed in 0017 (module-catalogue Jaccard re-scan); counts below are the 0017 scan.
Per-cluster files `clusters/cN-*.md` still carry 0014 numbering/content — renumber/re-scan before quoting them.

| cluster | races | file (0014 numbering, stale) |
|---|---|---|
| C1 Cordrazine | Cordrazine, Human, Vulfen | `clusters/c1-cordrazine.md` |
| C2 Cardassia | Cardassia | `clusters/c3-cardassia.md` |
| C3 Corsair | Corsairs | `clusters/c2-corsair.md` (shared with Draugar in 0014) |
| C4 dominion | Dominion | `clusters/c4-dominion.md` |
| C5 Draugar | Draugar | `clusters/c2-corsair.md` |
| C6 FreeBorg | FreeBorg | `clusters/c5-freeborg.md` |
| C7 Klingon | Klingon | `clusters/c6-klingon.md` |
| C8 Orion | Orion Syndicate | `clusters/c7-orion.md` |
| C9 Remnant | Remnant | `clusters/c8-remnant.md` |
| C10 Romulan | Romulan | `clusters/c9-romulan.md` |
| C11 Species8472 | Species8472 | `clusters/c11-species8472.md` |
| C12 fed | StarFleet | `clusters/c10-fed.md` |
| C13 vulcan | vulcan | `clusters/c11-vulcan.md` |

Mod-wide (0017): 189 broken designs (68 over cells + 92 unbuildable for own race, 69 overlap on removed hulls), 243 on another race's hull, 33 hulls with no unlocking tech, 9 dead
modules (unchanged set), 0 missing race defaults. Detail in `notes.md`.

Designs by role, all designs including broken (`role_totals`, 0017): corvette 394, frigate 315,
station 320, cruiser 235, capital 116, carrier 107, platform 140, battleship 81, fighter 93,
troop 46, freighter 42, scout 22, support 15, colony 13, bomber 16, supply 9, prototype 10,
construction 4, ssp 1.

Roles array (0017): colony13 battleship81 capital116 freighter42 troop46 cruiser235 carrier107
corvette394 frigate315 fighter93 station320 platform140 bomber16 scout22 supply9 construction4
support15 prototype10 ssp1.

## Races

| race | `ShipType` | cluster | designs (0017) | modules (0017) |
|---|---|---|---:|---:|
| Cardassia | `Cardassia` | C2 | 164 | 144 |
| Cordrazine | `Cordrazine` | C1 | 153 | 151 |
| Corsairs | `Corsair` | C3 | 13 | 86 |
| Dominion | `dominion` | C4 | 147 | 153 |
| Draugar | `Draug` | C5 | 16 | 77 |
| FreeBorg | `FreeBorg` | C6 | 192 | 170 |
| Human | `Terran` | C1 | 374 | 210 |
| Klingon | `Klingon` | C7 | 208 | 168 |
| Orion Syndicate | `Corsair` | C8 | 42 | 106 |
| Remnant | `Remnant` | C9 | 26 | 107 |
| Romulan | `Romulan` | C10 | 124 | 157 |
| Species8472 | `Species8472` | C11 | 77 | 102 |
| StarFleet | `fed` | C12 | 223 | 185 |
| Vulfen | `Vulfen` | C1 | 89 | 133 |
| vulcan | `vulcan` | C13 | 131 | 135 |
| Unknown | `Unknown` | - | 0 | 0 |

A cluster is a **module catalogue**, not a hull family: hulls are gated per people by `UnlockedHull`
`<ShipType>`. C1 (0017) is three races (Cordrazine, Human, Vulfen) sharing a catalogue but not chassis; 0014's C1 also held Draylok/Kulrathi/Opteris/Pollops/Ralyeh (removed in 0017).

## Files

| file | kind | scope |
|---|---|---|
| `00-index.md` | index | this file: flags, divergences, paths, inventory, races |
| `ladder.md` | ladder | rungs, what a rung buys, cost/hp dials, plate, the built line |
| `clusters/c1-cordrazine.md` | cluster | C1, eight races on one catalogue |
| `clusters/c2-corsair.md` | cluster | C2, Corsairs and Draugar |
| `clusters/c3-cardassia.md` | cluster | C3 |
| `clusters/c4-dominion.md` | cluster | C4 |
| `clusters/c5-freeborg.md` | cluster | C5 |
| `clusters/c6-klingon.md` | cluster | C6 |
| `clusters/c7-orion.md` | cluster | C7 |
| `clusters/c8-remnant.md` | cluster | C8, the bench |
| `clusters/c9-romulan.md` | cluster | C9 |
| `clusters/c10-fed.md` | cluster | C10, StarFleet |
| `clusters/c11-vulcan.md` | cluster | C11 in 0014 numbering (0017 C13), stale |
| `clusters/c11-species8472.md` | cluster | C11 in 0017 numbering, Species8472 (written 2026-12-11) |
| `tech-strategies.md` | tech-strategies | the mod's research strategies ST1-ST11, from the crawl and line logs |
| `notes.md` | notes | loading, dataset caveats, dead content, what is missing |
| `records/*.md` | records | full STSA-Ship knowledge migrated 2026-12-10 (crawl, line plans, orbital lines/doctrine, planet rig, instrumentation knobs, bridge/backfill rule in `line-variance.md`, E4 fill, feature request #568); designs/layouts left in the deprecated `~/Code/STSA-Ship` |
