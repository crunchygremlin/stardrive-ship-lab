# Civilian and orbital hulls (§7d) - freighter, colony, construction, station

kind: body
topic: civilian freighter colony construction orbital
scope: general (area budgets and empire defaults; mod numbers in the mod register)
source: extracted verbatim from `../../SKILL.md` on 2026-12-10 (slim-pass); `SKILL.md` is the router and keeps a stub here. Edit this file, not a copy in SKILL.md.

Four roles share one property: a duel cannot score them. The arena reads `dealt` against `taken`, and
these hulls carry cargo, research, refining or a shipyard flag instead. Their build laws are still laws -
they are read out of `RoleData`, `ShipDesignIssues` and the colony build code, and confirmed from the
spawn snapshot rather than from a loss.

### The role is derived from module **area**, not from the header

`Role=` is a claim; `RoleData.GetDesignRole` (`RoleData.cs:30-99`) overwrites it from the modules:

| if the design has | the role becomes |
|---|---|
| a `Colony` module | `colony` |
| a salvage bay | `support` - a salvage ship is never a freighter or a warship |
| `Role=freighter` + `Civilian` + cargo cells >= **50 %** of the hull surface | `freighter` |
| a `Construction` module, on a hull at or above freighter | `construction` |
| on a **freighter hull**, cargo cells >= **1 %** | `freighter`, and `ShipCategory` is set to `Civilian` |
| on a freighter hull, no cargo module at all | reverted to `Unclassified`, with a log warning |

So a freighter is a **cell budget**: cargo cells against the hull's own surface. Guns, armour, reactors
and engines all count against that share. A freighter hull with a full gun deck can push the share down
far enough that the ship stops being a freighter - it still spawns, still flies, and never trades.
`IsFreighter` (`ShipDesign_Stats.cs:193`) is the conjunction that has to hold (`Role==freighter &&
ShipCategory==Civilian && !IsSalvageShip`), and it is what `IsCandidateForTradingBuild` reads.

Two header facts worth knowing because they are the exception: `Role=station` and `Role=platform` are
taken at face value (`RoleData.cs:37-38`), and `IsShipyard` is copied from the **hull**
(`ShipDesign.cs:105`), not from the `.design` header. A shipyard is a hull choice, not a flag you set.

### Freighters: the hold is the ship

`CargoSpaceMax` is the plain sum of every mounted module's `CargoCapacity` (`ShipStats.cs:91`), and the
loading rate is a shuttle count: `ShuttlesFor(cargo) = cargo / 20`, clamped to 1-20
(`CargoShuttles.cs:23`, `:146`). **Past 400 cargo the loading time stops improving** - the shuttles cap
before the hold does. That is asserted, not inferred (`UnitTests/Ships/CargoShuttleTests.cs:106-112`).

Cargo per cell and per credit, vanilla read 2026-12-01 (`ShipModules/**`); re-read for any other content
root before quoting:

| module | cells | capacity | cap/cell | cap/credit | cost |
|---|---:|---:|---:|---:|---:|
| `ContainerDeck` (3x4) | 12 | 35 | **2.92** | **1.46** | 24 |
| `LargeCargoHold` (3x3) | 9 | 25 | 2.78 | 0.69 | 36 |
| `ExoticStorage` (1x1) | 1 | 2 | 2.00 | 1.00 | 2 |
| `MediumCargoHold` (2x2) | 4 | 6 | 1.50 | 0.75 | 8 |
| `BasicCargoHold` (1x1) | 1 | 1 | 1.00 | 0.50 | 2 |
| `SalvageUnit` (4x4) | 16 | 65 | 4.06 | 1.30 | 50 |

`ContainerDeck` is the buy - three times the density of the 2x2 hold and twice its capacity per credit.
The salvage pods are denser still and are the wrong module: a salvage bay turns the hull into `support`,
and trade never takes a salvage ship (`ShipDesign_Stats.cs:193`).

The flag defaults to **true** (`ShipModuleFlyweight.cs:252`), so a hold is offered on a freighter unless
the module says `<FreighterModule>false</FreighterModule>`. Twenty-three vanilla modules say so - the
heavy guns (`ArmoredTurret`, `DualMassDriver_2x5`, `PhasorTurret4x4`, `DisruptorTurret4x4`,
`FusionTurret3x3`, the two `DarkMatterCannon`s, `ArmoredMissile`, `ClusterMissile`, `Hellstorm`, `LRMmk3`,
`Light Torpedo`), the research and processing units, the repair drones, the warp inhibitor and the
salvage pods. Everything else is offered. A hand-authored freighter that mounts one of those guns is a
ship a player cannot rebuild in the yard, whatever the game does with the file.

What the stock freighters look like, same read - 24 designs, all cargo, no doctrine:

| design | hull cells | cargo cells | share | capacity | cost | guns |
|---|---:|---:|---:|---:|---:|---:|
| Draylok Transporter L | 256 | 178 | 69.5 % | 444 | 587 | 0 |
| Trawler Transport L | 144 | 97 | 67.4 % | 281 | 291 | 0 |
| Large Freighter | 216 | 128 | 59.3 % | 326 | 407 | 0 |
| Ralyeh Transport L | 224 | 104 | 46.4 % | 269 | 326 | 0 |
| Medium Freighter | 126 | 45 | 35.7 % | 97 | 233 | 0 |
| Small Transport | 40 | 14 | 35.0 % | 18 | 79 | 0 |

The band is **32-70 % cargo cells**, capacity 11-444, cost 69-587, and 22 of the 24 carry no gun at all.
Two carry two. That is the whole genre: a design that needs a gun to be worth flying is not a freighter.

### Stations and orbitals: what the empire will actually buy

A station is an orbital a **planet** builds, not a shipyard product, and the numbers that decide it are
slots and upkeep, not dps:

- **27 orbitals a planet** (`ShipBuilder.OrbitalsLimit`), of which **3 can be shipyards**
  (`ShipYardsLimit`), enforced per planet at `Planet_BuildDefenses.cs:370-378`.
- **The governor builds them and picks by cost.** `BuildOrScrapStations` asks
  `Owner.BestStationWeCanBuild` / `BestPlatformWeCanBuild` (`:272-273`), which is
  `BestShipWeCanBuild(role)`. So a second, cheaper station design does not sit beside the first - it
  becomes what every colony in the empire builds. Price a station as the empire's default, not as a
  private toy.
- **The wanted count rises with colony rank** (`:532-566`): nothing at ranks 1-2; 3 platforms / 1 station
  at rank 3; 5 / 2 / 2 (platforms / stations / shipyards) at rank 5; 9 / 6 / 3 at ranks 14-15. Platforms
  and stations are **halved when the empire is not at war**, and a research colony wants no shipyard.
- **Upkeep is the cheapest in the game.** A station or platform pays x0.35 of cost-based upkeep (x0.7 of
  hull-based), then the civilian modifier and half again under Privatization
  (`ShipMaintenance.cs:56-73`). A 3.4 M-HP station costs a fraction of a capital's upkeep.

The build gate differs from a ship's in four places (`ShipDesignIssues.cs`):

| check | ships | stations | platforms |
|---|---|---|---|
| no command module | Critical | **Critical** | exempt (`:112`) |
| 1 command module and >= 500 cells | Major | **Major** (`:118`) - past 500 cells, carry two | Major |
| hangars + `HoldPosition` | - | **Critical** (`:126`) | Critical |
| short ammo time | `LowOrdnance` | `LowOrdnance` | **skipped** (`:188`) |

`IsStation` is `Role==station && !IsShipyard` (`ShipDesign_Stats.cs:184`), so declaring a hull a shipyard
changes what the design *is*, not just its label - and a weapon with `ExcludesStations` cannot target a
station at all (`Weapon.cs:784-785`), so read the enemy's fit before assuming a station's dps will be
answered.

The stock stations sort into three classes, same 2026-12-01 read:

| class | hull | cost | guns | example |
|---|---|---:|---:|---|
| small | 784 cells (28x28) | 1,640-3,548 | 20-36 | `Terran Small Station mk1-a` |
| line | 2,300-2,842 cells | 4,900-16,500 | 31-131 | `Terran-Station mk2`, 6,365 / 70 |
| economy | 1,768-2,500 cells | 4,300-11,300 | 32-82, plus 5-10 % cargo cells | `T-Research Station mk2`, 6,792 / 45 |

The economy class is flagged by its modules, not by its name: `IsResearchStation` needs
`BaseResearchPerTurn > 0` and `IsMiningStation` needs `BaseRefiningPerTurn > 0`
(`ShipDesign_Stats.cs:194-195`), and only `ResearchArray` / `ResearchLab` / `ProcessingUnit` add either.
A "research station" with no array is a gun platform with a misleading name.

### Freighters also supply stations - and that is a second target type

A freighter's trade plan has two shapes, not one. `Plan.PickupGoodsForStation` /
`DropOffGoodsForStation` (`ShipAI.cs:641`) carry a `TargetStation` ship instead of a `Planet`
(`ShipAI.Goals.cs:498-521`), and the load is sized against the **station's own cargo hold**:

- **Who asks for it.** `SupplyGoodsToStation` (`Commands/Goals/SupplyGoodsToStation.cs`) is added by
  `MiningOps.cs:233` for a mining station (food on a non-cybernetic empire, production on a cybernetic
  one) and by `ProcessResearchStation.cs:207` for a research station (production). The empire picks the
  exporter and the ship itself, through `Empire.TryDispatchGoodsSupplyToStation`.
- **How much loads.** `Planet_Trade.ExportableFood(exportPlanet, Ship targetStation, eta)`
  (`:374-386`) starts from `targetStation.CargoSpaceMax` - or `MiningStationCargoSpaceMax`, which is
  **half** of it (`Ship_Cargo.cs:36`) - and subtracts the food the station will burn on the way
  (`TotalRefining x MiningStationFoodPerOneRefining`, a quarter of a food per refining point in the
  shipped content at `game/Content/Globals.yaml:46`; the code default at `GamePlayGlobals.cs:46` is 1,
  so read the content value before quoting a burn - over the trip's ETA). Only `ExportFood` is gated; a station has no
  `ImportFood` state, so the station's economy does not refuse a delivery.
- **No inbound reservation.** Unlike the planet version, the station overload never reads a station-side
  `IncomingFood`, so several freighters can be aimed at one station and the later ones unload into a
  full hold. That is the asymmetry against the planet rule ("one inbound ship per store").
- **How much unloads.** `UnloadGoodsForStation` (`ShipAI_Trade.cs:105-137`) gives a mining station at
  most `MaxSupplyForMiningStation = MiningStationCargoSpaceMax - GetFood()` (`Ship_Cargo.cs:37`), so
  half the hold is kept as the station's own refining buffer; a non-mining station takes
  `CargoSpaceFree`. Gates: `CanSupplyStation` wants the same loyalty for exporter and station, an
  unquarantined exporter and a station that is not dismantling; `CanDeliverToStation` adds an active
  station and no `InTradeBlockade`.
- **The station teaches the empire how to build freighters.** After every unload the empire records
  `UpdateAverageFreightFTL` / `UpdateAverageFreightCargoCap` and calls
  `IncreaseFastVsBigFreighterRatio(fullBeforeUnload && CargoSpaceUsed < 1 ? UnloadedAllCargo :
  ExcessCargoLeft)`, then may refit the ship (`CheckForRefitFreighter(ship, 10)`). So a hold bigger
  than the station's `CargoSpaceMax` is logged as wasted cargo and pushes the empire's own build ratio
  toward smaller, faster hulls - the same conclusion the planet table reaches, from the other side.

Station supply has now been flown. `_runner station` (`Program.cs`) and
`UnitTests/Ships/FreighterStationSupplyTests.cs` are the scenario behind it:
`design | freighters | turns | tag | overrides` (`stationcargo=` scales the station's hold, below),
one surplus colony and a cluster of five
`Basic Mining Station`s 250,000 away on a ring, 100 turns. A station refines 4 points and the content
burns 0.25 food per point, so one station eats 1 food a turn: the cluster wants 5/turn and holds 800
in total, 160 a station (vanilla read 2026-12-02, `combat-data/station-scenarios.txt`; the run was
flown twice, seeds 12345 and 777; the two runs agree within 3 % and in the same order):

| design (hold) | 2 ships | 4 ships | 8 ships | stocked by turn (2 / 4 / 8) | food left in holds at 8 |
|---|---:|---:|---:|---|---:|
| `Owlwok Freighter S` (11) | 198 | 396 | 770 | never / never / 9 | 22 |
| `Owlwok Freighter L` (174) | 1,077 | 1,151 | 1,181 | 35 / 22 / 10 | 1,014 |
| `LLM Owl Freighter` (153) | 1,102 | 1,188 | 1,204 | 39 / 25 / 11 | 800 |
| `LLM Kuma Station Runner` (161) | 1,054 | 1,154 | 1,200 | 44 / 27 / 13 | 686 |

Four rules come out of it:

- **A cluster is cheap to run, and ship size buys cluster count.** A pair of Ls carries 10.8/turn
  against the cluster's 5, and stocks it by turn 35; eight S ships carry 7.7/turn and only just cover
  the same five stations (stocked by turn 9 here, 19 on the other seed - the small-ship row is the one
  that moves with the run). Hold per ship, not fleet tonnage, sets how many stations one fleet can
  feed.
- **Delivered plateaus at burn + buffer.** 100 turns want 500 food, but the L rows deliver 1,077-1,181
  because they also fill the cluster's 800-unit buffer. Past the fill the marginal ship adds nothing:
  eight Ls leave 1,014 food in their own holds that no station had room for.
- **Stock-up is the only hungry period.** The stations start empty, so the 100-136 food short in the
  table is the fill; after the "stocked by" turn no station runs dry again in a 100-turn run. Size the
  fleet by how fast the buffer fills, not by steady-state tonnage.
- **Station supply has no inbound reservation.** The game's plan never reads a station-side
  `IncomingFood` (above), so a run has to count the ships already bound for each station - this test
  does, summing their holds - or several ships race one station and the later ones unload for nothing.

Appending the station runner made the spec 13 lines, and the scenario seed is the line index, so the
rows above are the 13-line run - the 10-line numbers they replaced differed by under 3 % and in no
case changed the order. Regenerate the whole spec and quote one run; never splice a row into an old
count.

### A dedicated station freighter has nothing left to buy

`LLM Kuma Station Runner` (`game/Content/ShipDesigns/Prototypes/`): Kulrathi `Kuma Oki` (156 cells,
four 2x2 engine mounts - the most of any small freighter hull), 3 `ContainerDeck` + 2
`LargeCargoHold` + 1 `MediumCargoHold` = **161** cargo, the closest legal fit to the 160 a mining
station takes; two `WarpEngine_2x2` and two `FrigateEngine`, three reactors, 71 conduits as filler.
Gate 1: role freighter, completion 100, 0 issues, mass 405, `stl` 315, `ftl` 82,444, 306 credits -
against the stock L's 587.

The engine split was the second try. The route is warp-bound, so the two-warp-core fit above is the
one that stayed; the same hull with one warp core and three frigates reads `stl` 467 / `ftl` 42,884
and delivered 1,040 / 1,162 / 1,169 - worse at two ships, no better at eight. Both were flown; only
the two-core fit is in the table.

It does not beat the freighter it was meant to replace, and that is the finding:

- **The station, not the freighter, sizes the load.** The 161 hold averages 84.6 a trip against the
  Owl's 78.7, and eight ships deliver the same food (1,169-1,200 against 1,204-1,211). A hold above
  ~160 has nowhere to put the difference, so it can never show up in the delivered column.
- **What the bigger hull does spend is the trip.** `ftl` 82,444 against 57,969 buys no extra load
  (13-14 against 14), and the mass that paid for the second warp core (405 against 288) delays the
  first full buffer at every fleet size: stocked turn 44 / 27 / 13 against 39 / 25 / 11.
- **So the station freighter is the planet freighter.** The 153-hold `LLM Owl Freighter` delivers
  within 1 % of the biggest stock design at a third of its mass and stocks the cluster first at two
  and four ships. The lever left is the route and the station's own hold, not the ship - and the
  next section flies the hold.

### More station storage buys load, not supply

The obvious next lever is the station's 160: bolt on cargo and the freighter has somewhere to put
the 161 it already carries. It works, and it is still the wrong lever.

`stationcargo=` on the `station` runner multiplies the station's `CargoSpaceMax` after spawn, which
is exactly what a storage mod does to it - `MiningStationCargoSpaceMax` is half of it. Same seed
(9092), two ships, five stations burning 5/turn, spec `combat-data/station-buffer-scenarios.txt`:

| station hold | Kuma pickup / arrived | Owl pickup / arrived | stocked by (Kuma / Owl) | short (Kuma / Owl) |
|---|---|---|---|---|
| 160 (vanilla) | 83.3 / 1,050 | 78.1 / 1,093 | 44 / 38 | 125 / 106 |
| 320 (2x storage) | 146.6 / 1,760 | 133.1 / 1,863 | 44 / 39 | 126 / 109 |
| 640 (4x storage) | 161.0 / 1,932 | 153.0 / 2,142 | 42 / 38 | 120 / 108 |

- **The load grows; the hunger does not move.** Doubling the hold nearly doubles the average pickup
  (83 to 147 on the Kuma) and lifts the run from 1,050 to 1,760 delivered, yet the shortfall stays at
  ~125 and the cluster is stocked on the same turn. The 125 is the queue for a first delivery - five
  stations, two ships, one load each per ~15 turns - not the cap, so no amount of storage removes it.
- **At 4x the ship becomes the limit, and the slow ship still loses.** The Kuma loads exactly its
  161 every trip and leaves 161 in its hold, while the 153-hold Owl delivers 10 % more (2,142 against
  1,932) because it makes 14 trips to the Kuma's 13. Trips beat tons at this distance; a bigger
  station makes a bigger hull no more worth building.
- **The mod is 120 cells, and the empire pays it everywhere.** The vanilla `Basic Mining Station`
  occupies 356 of its 784 cells, so +320 cargo is ten `ContainerDeck`s (3x4, 35 cap each): +240
  credits, +180 mass - and `BestStationWeCanBuild` picks one station design for the whole empire, so
  every colony's orbital is rebuilt heavier, not just the one being supplied.
- **Same verdict at four and eight ships.** At 2x storage, 4 ships deliver 1,954 (Kuma) / 1,987
  (Owl) and 8 ships 1,996 / 1,994 - a flat ~20/turn that is the 1,600 buffer filling, after which the
  extra ships sit on 732 / 726 units no station had room for. The Owl still stocks the cluster first
  at every size (39 / 25 / 12 against 44 / 28 / 13).

### One ship per station is the whole lever

The storage run says the shortfall is a queue for a first delivery. The fleet sets that queue, and
the answer is one hull per station, not a bigger fleet. Same seed (9092), same five stations burning
5/turn, 100 turns, `combat-data/station-pairs-scenarios.txt` - an 8-line spec, so the grid differs
from the 11-line storage run and the two-ship shortfall reads 124 against its 125:

| ships | Kuma delivered / short / fed from | Owl delivered / short / fed from | food still aboard (Kuma / Owl) |
|---|---:|---:|---:|
| 2 | 1,054 / 124 / turn 42 | 1,100 / 110 / turn 39 | 45 / 0 |
| 5 | 1,183 / 62 / turn 13 | 1,188 / 52 / turn 12 | 117 / 238 |
| 10 | 1,169 / 63 / turn 13 | 1,200 / 52 / turn 11 | 1,106 / 985 |
| 20 | 1,219 / 58 / turn 12 | 1,209 / 50 / turn 10 | 2,627 / 2,567 |

- **One ship per station halves the shortfall; the second one per station buys nothing.** Two ships
  already arrive 10.5/turn against a 5/turn burn, so tonnage was never the limit. Five ships - one
  per station - take the shortfall from 124 to 62 and move the cluster from starved until turn 42 to
  fed from turn 13. Ten and twenty ships deliver the same 1,169-1,219: the fleet is a queue for the
  cluster, and past one ship per station the queue is empty.
- **The residual ~60 is flight time, not capacity.** Five stations times roughly twelve turns of the
  first round trip is the whole number, and it barely moves across the fleet (62 / 63 / 58), so no
  count of hulls removes it. Only a shorter route does.
- **Per-ship delivery collapses 527 -> 237 -> 117 -> 61** on the Kuma (550 -> 238 -> 120 -> 60 on the
  Owl), and every hull past the fifth comes home loaded - 1,106 and 2,627 food no station had room
  for. Past that point the run is no longer short of food, it is short of nothing: the extra ships
  only fill each other's holds.
- **The light hull wins the only period that matters.** The Owl stocks the cluster first at all four
  sizes (39 / 12 / 11 / 10 against 42 / 13 / 13 / 12), because the hungry phase is the first
  delivery, not the steady state.

**A friendly colony rearms, recharges and heals an orbiting ship, but never feeds it.** Once a turn
`Planet.UpdateOwnedPlanet` calls `GeodeticManager.AffectNearbyShips` (`Planet.cs:885`,
`GeodeticManager.cs:181-236`) for every ship in the system that is the owner's or an ally's and is
within 7,000 units, orbiting the planet or tethered to it. Those ships get ordnance and power scaled
by colony level (`Level x 5` with a space port, `x 2` without, `x 0.1` in space combat, at least 0.1;
power is ten times that), a platform gets its full magazine, shields are charged when the ship has not
been in combat this turn, and troops are healed - plus, for the owner only and out of space combat,
troops are loaded from the garrison. Nothing in that path touches `Cargo.Food` or `Cargo.Production`.
So an orbital on a colony's doorstep is armed and repaired for free forever, and still needs a
freighter for every unit of food it refines.

### What can be checked, and what has to be flown

- **A station** flies in the arena like any other design (§7c), so it gets Gate 1 and a corpus.
- **Gate 1 still applies to all of them.** `check` reports the derived role and any Critical issue, which
  is how a freighter that no longer derives as a freighter, or a 600-cell station with one cockpit, is
  caught before it reaches a save.

### Freighter throughput: the `cargo` verb

`_runner` has a `cargo` verb (`Program.cs:44-47`), and `UnitTests/Ships/FreighterCargoTests.cs` is the
scenario behind it: `design | systems | colonies | freighters | turns | tag | overrides`. It builds two
or three solar systems 250,000 units apart, one colony or two in each, makes the first a surplus farm
world and the rest importers that work no farms, then runs the empire's own hand-out rule every turn -
an idle freighter goes to the importer with the least food on the way - and counts every pickup and
unload rather than the colonies' stores.

Freighters, three systems x two colonies (five importers), 100 turns of 5 s, a 150-food store
each, the farm making 40 a turn, colonies of 1 B (vanilla read 2026-12-02,
`combat-data/cargo-scenarios.txt`). The last row is the LLM build,
`Prototypes/LLM Owl Freighter.design` - the same hull with a 153-food `ContainerDeck` hold sized to
the store, 288 mass against the stock L's 328 and `stl` 247 against 217:

| design (hold) | ships | food delivered | fed from turn | stores at cap |
|---|---:|---:|---:|---:|
| `Owlwok Freighter S` (11) | 4 / 8 / 12 | 374 / 748 / 1085 | never / 35 / 9 | 0 / 0 / 2 |
| `Owlwok Freighter M` (39) | 4 / 8 / 12 | 909 / 1153 / 1158 | 90 / 12 / 11 | 1 / 2 / 3 |
| `Owlwok Freighter L` (174) | 2 / 4 / 8 | 855 / 1125 / 1161 | never / 24 / 11 | 1 / 2 / 5 |
| `LLM Owl Freighter` (153) | 2 / 4 / 8 | 849 / 1130 / 1160 | never / 24 / 13 | 2 / 2 / 3 |

Four rules come out of it, and only the first is about the hold:

- **The trip, not the hold, is the unit of throughput.** A three-system round trip is roughly 11-20
  turns for these hulls, so a design delivers its hold about once a cycle whatever the hold is.
- **Delivered food saturates at what the stores and the colonists take** - five 150-food stores plus
  1 B of people each is about 1,250 units in 100 turns. Past that a twelfth M-ship adds 5 units in 100
  turns (1,158 against 1,153); extra ships buy *how soon the stores fill*, not volume.
- **A store takes only what it has room for.** A 174-hold L loading for a 150-food store leaves with 41
  on average (4 ships) and cycles the rest - hold past the importer's store is wasted cargo.
- **One freighter per store at a time.** An inbound ship reserves its whole hold as `IncomingFood`
  (`Planet_Trade.cs:75-101`), closing that store until it lands, so ships beyond the number of open
  importers idle. That is why 4 L-ships reach 96 % of an 8-ship fleet's food.

Read a freighter as `hold x importers / cycle`: size the hold to the store, and the fleet to the number
of importing colonies, not to the tonnage you want to move.

**The hold is a floor, not a rate.** The LLM build cuts the hold from 174 to 153 and the hull from 328
to 288 mass (`ContainerDeck` at 0.51 mass per unit of cargo against `MediumCargoHold` at 1.0, plus no
`BasicCargoHold`), so it is 12 % lighter and its `stl` is 14 % higher. It delivers 849 / 1,130 / 1,160
against the stock ship's 855 / 1,125 / 1,161, and its average pickup is 41.4 against 41.0: **the
lighter, faster, smaller-hold ship moves the same food.** The pickup is capped by the store's free room
and the drop by the colonists' appetite, so buy a hold at least the store's size and spend nothing more
on it - the cells past that are worth nothing at any hull speed.

Before quoting the table, know that the seed is the line's index in the spec (`DefaultSeed + index`), so
appending a design re-rolls every earlier row. Regenerate the whole file and quote one run; never splice
rows from two runs.
