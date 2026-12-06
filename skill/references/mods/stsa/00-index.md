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

**Rebuild only races that can research ships.** The set is the 17 races with a hull reach in the tree,
and it is exactly the crawl's set (`~/Code/STSA-Ship/specs/tech-crawl.md`, 99 designs). Four race files
are out, and none of them gets a line:

| race | why it is out |
|---|---|
| Remnant | the bench, not a line: it has hulls (480 and up) and its own 312 techs, but all 22 stock designs are broken and it flies against every rung instead of holding one (C8) |
| Draugar | 16 designs but no hull any reach unlocks, so it cannot build one |
| Revoran, Unknown | no designs, modules or hulls at all |

Do not author a design for a race this scope excludes just to fill a table or a gap count.

## Divergences

Five, all content.

| # | what STSA changes | flags and numbers | where |
|---|---|---|---|
| 1 | ships and techs are the mod's own | `UseVanillaShips: false`, `UseVanillaTechs: false`: 21 races, 352 hulls, 2,290 mod designs. Every hull gate and every `reach` is STSA's | `notes.md`, `ladder.md` |
| 2 | modules, weapons, buildings and races are inherited | `UseVanillaModules/Weapons/Buildings/Races: true`: a plain vanilla UID is valid and its cells, dps, mass and cost are the skill's, but its unlocking tech is STSA's, so its `reach` is not | `notes.md`, `ladder.md` |
| 3 | each people gets a prefixed variant beside the plain UID | `Kli_`, `Fed_`, `Car_`, `Vul_`, `Bor_`, `dom_`, `Rom_`: `SteelArmorSmall` 2,000 hp against `Vul_` 2,640 and `Fed_` 2,508. A design names the prefixed one | `ladder.md` |
| 4 | a tech row unlocks one module per people | `PhotonTorpedo_Mk1` hands each race a different module, so "a tech" is not one module and a rung is not one bill | `ladder.md`, each cluster |
| 5 | the AI picker is off | `DisableShipPicker: true`: the AI fields its cheapest buildable ship, not its best, and that is what a design is measured against | `notes.md` |

## Flags

`game/Mods/Star Trek/Globals.yaml`, or
`~/Code/STSA-Ship/stardrives/stardrive1/game/Mods/Star Trek/Globals.yaml`:

```
grep -E 'UseVanilla|DisableShipPicker|ResearchCost|LineFocusing' \
  "$HOME/Code/STSA-Ship/stardrives/stardrive1/game/Mods/Star Trek/Globals.yaml"
```

| flag | value | consequence |
|---|---|---|
| `UseVanillaShips` | false | every vanilla hull UID is invalid; only the 352 STSA hulls exist |
| `UseVanillaTechs` | false | the tech tree is STSA's; every vanilla `reach` is wrong |
| `UseVanillaModules` | true | plain vanilla module UIDs are valid; cells, dps, mass and cost are the skill's |
| `UseVanillaWeapons` | true | same, for weapon-type data |
| `UseVanillaBuildings` | true | planet and station buildings are vanilla's |
| `UseVanillaRaces` | true | race files, defaults and traits are vanilla's |
| `DisableShipPicker` | true | the AI fields its cheapest buildable ship, not its best |
| `ChangeResearchCostBasedOnSize` | true | a bigger hull costs more research, so a rung's price depends on the hull |
| `EnableShipTechLineFocusing` | false | no line focusing; the cheapest design's bill drives research |

Loading and spawn rules: `notes.md`.

## Where the data lives

The working copy is `~/Code/STSA-Ship`. `/mnt/fire/StarDrive` is the pristine vanilla checkout and is
never modified. Modded installs live in `stardrives/stardriveN/` (gitignored); the committed product is
`designs/`.

| path | what it is |
|---|---|
| `docs/stsa-data.json` | merged dataset: designs, races, hulls, clusters, checks |
| `docs/roster.md` | clusters x eras x roles, generated |
| `docs/status.md` | broken ships, foreign hulls, dead modules, missing defaults |
| `docs/lines.html` | per-race line results and the damage exchange |
| `specs/cluster-board.md` | what each cluster has, what is dead, what is next |
| `specs/race-lines.md` | the era-2 corvette pass: 18 races, 52 designs, 256 flights |
| `specs/tech-crawl.md` | the 17-race crawl: rules, bench, 99 designs, result table |
| `specs/crawl-ledger.md` | the crawl rung by rung, 99 rows across 17 races |
| `specs/*-line-plan.md` | per-race plans |
| `specs/bench-races.txt` | the 256-line Remnant bench spec |
| `specs/layouts/` | 95 `.layout` sources; `specs/matrix/` has 7 step specs |
| `specs/instrumentation-knobs.md` | every harness knob, its default and what it allows |
| `designs/` | the committed product, by race folder |
| `docs/designs/` | 40 published designs |

```bash
python3 tools/stsa-scan.py --repo stardrives/stardrive1 --mod "Star Trek" --out docs
python3 tools/build-page.py                       # status page from stsa-data.json
python3 tools/build-lines-page.py                 # lines.html
python3 tools/tech-line.py --switches             # flags, gates, free set
python3 tools/tech-line.py --races                # every race's first rung per role
python3 tools/tech-line.py --race Klingon --fruit 900 --role frigate
python3 tools/tech-walk.py --json specs/tech-walk.json      # 149 budget steps
python3 tools/step-matrix.py --walk specs/tech-walk.json --steps 1-9
python3 tools/race-brief.py --race Cardassia --json /tmp/car.json
python3 tools/race-fill.py --all --dry            # the race-pass plan, no files
python3 tools/design-bill.py designs/*.design --race StarFleet
python3 tools/line-groups.py                      # research-cost groups
python3 tools/aar.py <run-root> --race Klingon    # after-action, per opponent
python3 tools/race-record.py                      # the race pass, rolled up
bash tools/arena-parallel.sh specs/matrix/step-001.txt 32 60 4
```

Arena spec: one line per flight, `Attacker|Defender|tag[|wing]`, comments allowed, minimum two lines
per map.

## Inventory

Scan of 2026-12-03 (`docs/status.md`, `docs/roster.md`):

| | |
|---|---:|
| races | 21 (18 with designs) |
| hulls | 352 |
| mod designs | 2,290 |
| techs | 319 scanned, **312 real** (`notes.md`) |
| clusters | 11 |
| eras | 6 |

Era edges: E1 0-9,000 · E2 9,600-10,570 · E3 13,000 · E4 16,000 · E5 20,000 · E6 21,000.

| cluster | races | designs | broken | foreign | file |
|---|---|---:|---:|---:|---|
| C1 Cordrazine | Cordrazine, Draylok, Human, Kulrathi, Opteris, Pollops, Ralyeh, Vulfen | 1,182 | 43 | 466 | `clusters/c1-cordrazine.md` |
| C2 Corsair | Corsairs, Draugar | 29 | 25 | 28 | `clusters/c2-corsair.md` |
| C3 Cardassia | Cardassia | 143 | 1 | 10 | `clusters/c3-cardassia.md` |
| C4 dominion | Dominion | 121 | 1 | 6 | `clusters/c4-dominion.md` |
| C5 FreeBorg | FreeBorg | 167 | 1 | 164 | `clusters/c5-freeborg.md` |
| C6 Klingon | Klingon | 188 | 1 | 5 | `clusters/c6-klingon.md` |
| C7 Corsair | Orion Syndicate | 24 | 9 | 14 | `clusters/c7-orion.md` |
| C8 Remnant | Remnant | 22 | 22 | 0 | `clusters/c8-remnant.md` |
| C9 Romulan | Romulan | 102 | 1 | 7 | `clusters/c9-romulan.md` |
| C10 fed | StarFleet | 199 | 17 | 43 | `clusters/c10-fed.md` |
| C11 vulcan | vulcan | 113 | 0 | 46 | `clusters/c11-vulcan.md` |

Mod-wide: 125 broken designs, 164 on another race's hull, 33 hulls with no unlocking tech, 9 dead
modules, 0 missing race defaults. Detail in `notes.md`.

Designs by role, all designs including broken (`role_totals` in `docs/stsa-data.json`): corvette 473,
frigate 377, station 291, cruiser 274, carrier 167, capital 118, fighter 115, platform 105,
battleship 95, troop 70, freighter 69, scout 28, support 24, colony 21, bomber 19, supply 19,
prototype 15, construction 9, ssp 1.

## Races

| race | `ShipType` | cluster | designs | modules |
|---|---|---|---:|---:|
| Cardassia | `Cardassia` | C3 | 143 | 135 |
| Cordrazine | `Cordrazine` | C1 | 140 | 147 |
| Corsairs | `Corsair` | C2 | 13 | 86 |
| Dominion | `dominion` | C4 | 121 | 132 |
| Draugar | `Draug` | C2 | 16 | 87 |
| Draylok | `Draylok` | C1 | 156 | 151 |
| FreeBorg | `FreeBorg` | C5 | 167 | 157 |
| Human | `Terran` | C1 | 268 | 194 |
| Klingon | `Klingon` | C6 | 188 | 158 |
| Kulrathi | `Kulrathi` | C1 | 227 | 163 |
| Opteris | `Opteris` | C1 | 100 | 153 |
| Orion Syndicate | `Corsair` | C7 | 24 | 94 |
| Pollops | `Pollops` | C1 | 81 | 125 |
| Ralyeh | `Ralyeh` | C1 | 135 | 141 |
| Remnant | `Remnant` | C8 | 22 | 102 |
| Romulan | `Romulan` | C9 | 102 | 144 |
| StarFleet | `fed` | C10 | 199 | 168 |
| Vulfen | `Vulfen` | C1 | 75 | 126 |
| vulcan | `vulcan` | C11 | 113 | 125 |
| Revoran | `Revoran` | - | 0 | 0 |
| Unknown | `Unknown` | - | 0 | 0 |

A cluster is a **module catalogue**, not a hull family: hulls are gated per people by `UnlockedHull`
`<ShipType>`. C1's eight races share `energy_torpedo_mk1` but not their chassis.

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
| `clusters/c11-vulcan.md` | cluster | C11 |
| `tech-strategies.md` | tech-strategies | the mod's research strategies ST1-ST11, from the crawl and line logs |
| `notes.md` | notes | loading, dataset caveats, dead content, what is missing |
