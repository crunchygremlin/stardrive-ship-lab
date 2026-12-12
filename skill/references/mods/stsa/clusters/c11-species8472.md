# STSA / C11 Species8472 - cluster

mod: Star Trek: Shattered Alliance
kind: cluster
id: C11
scope: Species8472

Data only; the method is `../../../../SKILL.md`. Rungs and rung buys: `../ladder.md`.
Race file: `Races/Species8472.xml` (`Name Species 8472`, `ShipType Species8472`), new in
v1.60.0017. This file reserves the 0017 C11 slot the index marked "(new in 0017; no file
yet)"; `c11-vulcan.md` beside it is the stale 0014 file (0017 C13) and is not this cluster.
Local installs updated to **v1.60.0018** (upstream `TeamStarDrive/StarTrekShatteredAlliance`
master, 2026-12-12, rsync preserving the local LLM/KL designs); the 8 auxiliary defaults
below repointed upstream, so the 0017 local patch (now superseded, see `## Gaps`) is gone.

## Numbers

| | |
|---|---:|
| designs | 77 in 0017 (89 upstream in 0018 incl. the 8 auxiliaries + freighters below) |
| broken | 0 of 77 (scan, 0017; all buildable for Species8472) |
| on another race's hull | 0 of its own 77; its 9 borrowed defaults are (below) |
| hulls | 17, every one unlocked by a tech with `ShipType Species8472` |
| modules | 102 (0017 scan, `00-index.md` races table); every Species8472-owned module is unlocked for Species8472 |
| roles present (own designs) | 9 of 19 |
| race | Species8472 (`ShipType Species8472`) |

Own designs by role: cruiser 38, frigate 17, corvette 8, battleship 4, station 3, scout 2,
fighter 2, capital 2, platform 1.

Absent roles (no Species8472-owned design): bomber, carrier, colony, construction,
freighter, prototype, ssp, supply, support, troop, troopShip.

Race dial (build cost / module hp): **unverified** - `race-brief.py` would not run against
this install on 2026-12-11 (see `## Printed by`); do not quote a dial until it prints.
Traits in the race file (comment total 15): Savage 2, Reflexes 2, Eagle Eyed 2, Skilled
Engineers 2, Smart 3, Naval Tradition 2, Militaristic 2, Efficient Metabolism 2, Oceanic
Homeworld 1, Prototype Flagship 2, Repulsive -2, Less Fertile -3. Personalities: Aggressive
x3, Ruthless x4, Xenophobic x4, Cunning x2. Homeworld `Undine Prime ` / `The Apex`; rebels
`Fluidic Dissidents`.

## Catalogue

Torpedoes are the signature: Photon Torpedo Mk1 10,500 dmg, 7 delay, 5,000 range, rising to
the prototype at 45,000 / 6 / 17,000. Beams run Disruptor Mk1 16 dmg, 5 delay, 7,000 range
to the advanced prototype at 146 / 4.2 / 11,157. Cannons: Mk1 70 / 2 / 5,000, Mk3 140 / 2 /
7,000 with SalvoCount 5; `S8472_DisruptorCannonMk3` is 4x4, FoF 360, PowerDraw 0.0.

The own weapon modules mostly carry `PowerDraw 4.2` regardless of size, and the module
stats and icons initially derived from the Cardassian set. Plate is `S8472_` steel at
3,000 hp (new in 0017, `ladder.md` Plate) - the strongest small plate in the mod beside
`Vul_` 3,000 and `Fed_` 3,045, against Klingon `Kli_` at 950.

Hull ladder (cells): Wisp Scout 12, Dart Fighter 14, Stinger Patrol 22, Lancer Raider 34,
Tendril Frigate 123, Harvester Cruiser 156, Scourge HeavyCruiser 168 (Role frigate),
Ravager 260, Fluidic Habitat 284, Spore Nest 299, Brood Platform 308, Hive Carrier 497
(Role cruiser), Sunderer Battlecruiser 540 (Role battleship), Devourer 776, Annihilator
1,102, Ascendant Titan 1,827, Nexus 1,884.

Every hull is tech-unlocked for Species8472 (`UnlockedHull` / `<ShipType>Species8472</ShipType>`):
Scout and Fighter from StarDrive Enhancement; Frigate, Cruiser, Cruiser2, Patrol-path
hulls, Battleship and Battlecruiser from the Mass Reduction techs; Carrier, HeavyCruiser,
Dreadnought, stations and platform from the parallel vulcan/Draugar/Remnant-listed rows,
each carrying a Species8472 entry of its own. No Species8472 hull is unreachable.

## Theme

A late-game torpedo race wearing a generic early game. The bottom of the ladder (12-168
cells) is frigate-and-cruiser mass with disruptor beams and cannons; the identity money is
at the top, where the photon line (45,000-dmg prototype at 17,000 range) and the 1,827 /
1,884-cell capitals outgun anything their rungs should meet. Reads as **strong late, thin
early, unverified in between**: no flight has measured it (logic only, this file).

Hull `Role` lies in two places, and both matter to the AI picker before any redesign:
`S8472_HeavyCruiser` (168 cells) is filed `Role frigate`, and `S8472_Carrier` (497 cells)
is filed `Role cruiser` - so the "carrier" fields as a cruiser and there is no
carrier-role design at all. Capital coverage is two designs on the two big hulls
(Annihilator, Ascendant Titan); the battleship rung is four designs.

The race README (v48, in the mod) claims armour regeneration 0.2%/sec, shields recharging
15% faster and weapons drawing 15% less power, and says in its own text **NOT TESTED**.
Treat all three as unproven until a flight prints them; the static files support none of
them directly.

## Gaps

### The load blocker: 9 of 13 defaults are hull-gated out for Species8472

Nothing is missing by filename. All 13 defaults named in `Species8472.xml` exist in the
mod's `ShipDesigns`, every hull exists, every design carries `ModName=Star Trek`, and the
0017 scan reports `missing_race_defaults: []`. The blocker is one level down: **the hull
each borrowed default sits on is unlocked only for other peoples**, so Species8472 cannot
build the ship the default names. `UseVanillaShips: false` makes this fatal rather than
cosmetic - there is no vanilla copy to fall back on.

Verified 2026-12-11 against `Technology/**/StarDrive Enhancement.xml` and the station /
Mass Reduction rows (`UnlockedHull` `<ShipType>` lists), for ShipsType `Species8472`
against every other race's same check (no other race fails more than 1 of its 13):

| default field | design | hull | gated to |
|---|---|---|---|
| `DefaultSmallTransport` | Small Transport | `Misc/HaulerSmall` | Cardassia, FreeBorg, Klingon, Terran, fed, Romulan, vulcan, dominion |
| `DefaultTroopShip` | Human Troop | `Misc/HaulerSmall` | (same 8) |
| `DefaultColonyShip` | Colony Ship | `Misc/HaulerSmall` | (same 8) |
| `DefaultConstructor` | Terran Constructor | `Misc/HaulerSmall` | (same 8) |
| `DefaultAssaultShuttle` | Terran Assault Shuttle | `Terran/Shuttle` | Terran-side peoples (no Species8472) |
| `DefaultSupplyShuttle` | Terran-Supply | `Misc/HaulerSmall` | (same 8) |
| `DefaultMiningShip` | basic mining ship mk1 | `Misc/HaulerSmall` | (same 8) |
| `DefaultMiningStation` | Basic Mining Station | `Terran/Terran_Station_Small` | Terran only |
| `DefaultSalvageShip` | Terran salvage ship | `Terran/Gunboat` | Terran only - and it also mounts `Shield_1KW`, unlocked for no Species8472 path |

Only 4 of 13 defaults are buildable as Species8472: the 3 own ships (`S8472 Tendril mk1`,
`S8472 Scout mk1`, `S8472 Harvester mk1`) and `Basic Research Station` on
`Platforms/Platform Base`.

Consequence, counted over every mod design whose hull and modules Species8472 can unlock:
**zero buildable designs in the roles bomber, carrier, colony, construction, freighter,
prototype, supply, troop and troopShip** - i.e. no colony ship, no constructor, no
freighter, no troop transport, no supply or mining ship a Species8472 empire can actually
build, however it is assigned. (Support has exactly one buildable design and it is not
Species8472's: the Remnant `Support Drone`.) That, not a missing file, is what stops the
race loading correctly as a playable empire: it starts, and cannot colonise, construct,
trade, invade or salvage.

The fix is a redesign decision, not a file hunt - three shapes, pick before authoring:

1. **Gate the borrowed hulls in**: add a `Species8472` `<ShipType>` entry to the
   `Misc/HaulerSmall`, `Terran/Shuttle`, `Terran/Terran_Station_Small` and
   `Terran/Gunboat` unlock rows. One line per hull; the 9 defaults then build as-is.
2. **Author Species8472 auxiliaries**: own freighter / colony / construction / troop /
   supply designs - but there is no auxiliary hull in the 17, so this also needs a hull
   (or builds on an unlocked Species8472 hull) plus its unlock row.
3. **Repoint the defaults** at designs already buildable for Species8472 (only valid
   where a buildable design in that role exists - today, none of the 9).

**FIX APPLIED 2026-12-11 (0017, now superseded):** added a `Species8472` `<ShipType>`/`<Type>` unlock row in four
tech files (5 inserts): `StarshipConstruction.xml` (`Misc/HaulerSmall`, `Terran/Shuttle`),
`SmallStations.xml` (`Terran/Terran_Station_Small`), `FrigateConstruction.xml`
(`Terran/Gunboat`), `Energy_Shielding.xml` (`Shield_1KW`). Applied to all four local
installs (`stardrive1..4`, originals kept as `*.bak-8472fix`); re-verified statically:
all 13 defaults then passed hull + module gates for Species8472. Distribution pack:
`~/Code/STSA-Species8472-LoadFix-v1.60.0017.zip` - game-root structure
(`game/Mods/Star Trek/...`), unzip into the StarDrive root and overwrite.

**UPSTREAM FIX (v1.60.0018, adopted 2026-12-12):** upstream fixed the same blocker by
repointing 8 defaults at new own designs and keeping only the two tech gates we also
made. Ours kept the borrowed designs and gated their hulls in; theirs authored
Species8472 auxiliaries (`ModName=Star Trek`, `Style=Species8472`) and repointed the
race file:

| default field | 0017 design (ours kept) | 0018 design (upstream) | hull |
|---|---|---|---|
| `DefaultSmallTransport` | Small Transport | `S8472 Small Transport mk1` (freighter) | `Misc/HaulerSmall` |
| `DefaultTroopShip` | Human Troop | `S8472 Troop Ship` (troop) | `Misc/HaulerSmall` |
| `DefaultColonyShip` | Colony Ship | `S8472 Colony Ship` (colony) | `Misc/HaulerSmall` |
| `DefaultConstructor` | Terran Constructor | `S8472 Constructor` (construction) | `Misc/HaulerSmall` |
| `DefaultSupplyShuttle` | Terran-Supply | `S8472 Supply Shuttle` (supply) | `Misc/HaulerSmall` |
| `DefaultAssaultShuttle` | Terran Assault Shuttle | (unchanged) | `Terran/Shuttle` |
| `DefaultMiningShip` | basic mining ship mk1 | `S8472 Mining Ship` (supply) | `Species8472/S8472_Frigate` |
| `DefaultMiningStation` | Basic Mining Station | `S8472 Basic Mining Station` (station, hangar `S8472 Mining Ship`) | `Species8472/S8472_SmallBase` |
| `DefaultSalvageShip` | Terran salvage ship | `S8472 Salvage Ship` (support, hangar `S8472 Constructor`, shield `S8472_Shield_1KW`) | `Species8472/S8472_Frigate` |

They also added freighters (`S8472 Medium Freighter mk1/mk2`, `S8472 Large Freighter
mk1` + `Firefly`, on `Misc/CargoMedium`/`Misc/CargoLong`) - not defaults. Tech gates:
identical to ours for `Misc/HaulerSmall` + `Terran/Shuttle` (StarshipConstruction) and
the `S8472_Shield_1KW` unlock; **no** `Terran/Terran_Station_Small` or `Terran/Gunboat`
Species8472 row (the mining station and salvage designs moved to own hulls, so they no
longer need them), and **no** `Shield_1KW`-for-Species8472 row either (the new salvage
ship mounts `S8472_Shield_1KW`). Generic modules (`Cockpit`, `Engine`,
`WarpEngine_1x1`, `ColonyModule`, `ConstructionArray`, `SalvageUnit`, `ExoticStorage`
...) carry a no-`<Type>` unlock, so they pass for every race; both fixes therefore
only ever hinged on the hull gates (and, in ours, `Shield_1KW`).

Local installs `stardrive1..4` were updated to 0018 on 2026-12-12 (upstream master
cloned to `/tmp/tsa-full`, rsync `--delete` with LLM-*/KL *design* excludes so the 261
local-only designs survive; `*.bak-8472fix` files removed by the sync). Re-verified
statically: all 13 defaults pass hull + module gates for Species8472 in all four
installs. The 0017 zip remains valid for 0017 installs only; it is unnecessary (and
partly redundant) on 0018. Bomber and
carrier remain design gaps (not load blockers); hull `Role` lies (HeavyCruiser=frigate,
Carrier=cruiser) are unchanged pending the redesign pass.

Bomber and carrier are separate gaps: no Species8472 design fills either role on any
hull, gated or not.

## Printed by

Static reads only (no flights, logic only per brief), 2026-12-11, STSA v1.60.0017,
`~/Code/STSA-Ship/stardrives/stardrive1/game/Mods/Star Trek`; upstream comparison and
0018 verification 2026-12-12 against `TeamStarDrive/StarTrekShatteredAlliance` master
(`fca11c69`, cloned to `/tmp/tsa-full`):

- race defaults, traits: `Races/Species8472.xml`
- hull gates: `Technology/**/*.xml` `UnlockedHull` / `<ShipType>` rows (StarDrive
  Enhancement, Mass Reduction, station rows)
- module gates: `Technology/**/*.xml` `UnlockedMod` / `<ModuleUID>` rows (tag is
  `ModuleUID`, not `Name`); all 77 own designs pass hull + module gates for Species8472
- scan cross-check: `~/Code/STSA-Ship/docs/stsa-data.json` (`missing_race_defaults: []`,
  0 broken Species8472 designs, all 77 buildable), identical in `stardrive1..4`
- `scripts/stsa/race-brief.py --race Species8472` did **not** run: it loads
  `era-explorer/era-scan.py` relative to the project parent and the
  `/tmp/stsa-view` install symlink pointed at a tree with no `Mods/Star Trek/`. The race
  dial above stays unverified until that tool runs.
