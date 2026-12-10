# Bomber scenarios — what to test and how

Plan for testing bombers against planets: what the code already does, what the AI believes,
what is measurable today, and the scenarios worth building. Written from reading the code, no
flights yet. Every number below is either read from content XML or derived by arithmetic from
the code path, and is marked as such.

Status: plan only. Nothing here is implemented.

---

## 1. The mechanism, exactly as coded

### Who counts as a bomber

- `RoleData.GetDesignRole` (`Ship_Game/Ships/RoleData.cs`) derives the role from module area.
  `bomber` needs **> 5 %** of hull surface in `ShipModuleType.Bomb`. Two earlier tests win first:
  **troopShip at > 10 %** troop bays and **support at > 10 %** support modules, and `RoleName.carrier`
  is tested after bomber.
- `ShipDesign.IsBomber` is `Role == RoleName.bomber` (`ShipDesign_Stats.cs`).
- **Every behaviour keys off `Ship.HasBombs` (`BombBays.Count > 0`), not the role.** A ship that
  derives to `troopShip`, `capital` or `support` still bombards.

This split is the single biggest trap in the corpus (see §3).

### Ordering a bombardment

| Path | Trigger |
|---|---|
| Player | right-click a planet with bombs aboard — `ShipMoveCommands.PlanetRightClickBomber`; the player's own planet needs Shift |
| Fleet AI | `Fleet.StartBombing` — every `HasBombs` ship in the fleet with `ShipStatusWithPendingRearm() >= Critical` gets `OrderBombardPlanet` + priority order |
| Remnant | `Ship.RemnantGuardianBombard` — a fleetless guardian in `Orbit` state picks any non-own planet in the system |
| Defence goal | `AssaultBombers` (defender launches troops to board the bombers; only when the attacker `isPlayer`) |

`DoBombard` (`ShipAI.DoAction.cs`) routes to the planet, orbits, and drops only while
`Orbit.InOrbit`.

### A bomb

`ShipAI.Combat.DropBombsAtGoal` loops the bomb bays each tick; a bay with a live cooldown is
skipped, one bomb is created and its cooldown set to `FireDelay`. It needs
`Owner.Ordinance > OrdnanceRequiredToFire` — **strictly greater**, so the last 2 ordnance of a
magazine can never be spent.

`NuclearBomb` (`game/Content/Weapons/Bombs/NuclearBomb.xml`):

| field | value |
|---|---|
| FireDelay | 4.0 s |
| OrdinanceRequiredToFire | 2 |
| Range | 5 000 |
| BombHardDamage | 1 (min = max) |
| BombTroopDamage | 1 |
| BombPopulationKillPerHit | .025 (billions → 25 M) |
| FertilityDamage | absent → 0 |

Bomb bays carry **4 ordnance each**; `OrdnanceLocker` 130, `OrdnanceLockerSmall` 22. All of it is
one ship-wide pool (`ShipDesign_Stats` `baseOrdnanceMax`, `Ship.Initialize`).

`DeathSporeBay` has `BombType = Death Spores` — 0 hard damage, 3 troop damage, .1 pop.
`Owlwok Liberator` has 0/0/0 and `HardCodedAction = Free Owlwoks`.

### Impact

`GeodeticManager.DropBomb`, then either:

**Shield up** (`ShieldStrengthCurrent > 0`): `P.ChangeCurrentplanetaryShield(-bomb.HardDamageMax)`.
**Exactly 1 shield point per bomb, nothing else.** No ground damage, no `BombingIntensity`, no
feedback of any kind. Shields are summed from buildings
(`Planet_ConstructionQueue.SetShieldStrengthMax`, `Sum(PlanetaryShieldStrengthAdded) * (1 + race
ShieldPowerMod)`) and recharged in `Planet.RechargePlanetaryShields`:

```
maxRate = threatPresent ? 1 : ShieldStrengthMax * 0.05
rate    = clamp(current * 0.2, 1, maxRate)
```

**The recharge runs per planet turn, not per second.** `Planet.UpdateOwnedPlanet` - which calls
`RechargePlanetaryShields` - is documented in the code as "done once per turn" and the harness ticks
it every `UState.P.TurnTimer` (5 s in a default game). So **while a threat is in the system a planet
regains exactly 1 shield per turn, i.e. 0.2/s**, at any level; with no threat it regains 20 % of
current per turn, capped at 5 % of max (30/turn on a 600 shield), and the clamp's floor of 1 keeps
the first points slow - empty to 600 is ~30 turns (**~150 s**), not the 40 s a per-second reading
gives. Measured: the +1 steps in the shield traces land on the 5 s boundaries (the STSA arm's
`10.0, 15.0, ... 245.0` in §17, and the `shield-*` flights of §10.1).

**Shield down**: `SelectTargetTile` picks a tile. Hit chance
`clamp((85 + shipLevel) * shipHealthPercent, 10, 100)`; a miss still lands on a **random** tile.
A hit prefers a tile with a `CombatBuildingOnTile` (attackable building) or enemy troops, else a
random tile. `OrbitalDrop.DamageColonySurface` then applies, all at once:

- `DamageTile`: `RollDice(hardDamage * 0.25)` (building on tile) or `* 0.5` → `DestroyTile`
- `DamageTroops`: per troop on the tile, `RollDice(50 - level*4)` (× 0.25 for friendly)
- `DamageBuildings`: `RollDice(clamp(50 + shipLevel*5 - building.Defense, 10, 95))` → `Strength -= 1`
- `Surface.ApplyBombEnvEffects`: pop, fertility (0 for nuclear)
- `Surface.AddBombingIntensity(hardDamage * 2)` → +2, capped 100

`BombingIntensity` is the "softening" status: `Planet.CanRepairOrHeal` is
`BombingIntensity == 0 || RollDice(100 - BombingIntensity)`, and `Mend` decays it.

### Planetary defence buildings (`game/Content/Buildings/Military`)

| building | Strength (HP) | Defense | Shield add | CombatStr | InvadeInjure | notes |
|---|---:|---:|---:|---:|---:|---|
| Bunker | 40 | 40 | — | 50 | — | hit chance floor: 10 % |
| Planet Fortification | 50 | — | 1000 | 50 | 2 | Soft/Hard 50 |
| Planetary Shield | 20 | — | 600 | 20 | 2 | |
| Colony Shield | 5 | — | 300 | 5 | — | |
| Military Outpost | 15 | 20 | — | 15 | — | |
| Gun Emplacement | 16 | 20 | — | 16 | 1 | Soft 55 / Hard 20 |
| Heavy Autocannon | 17 | 20 | — | 17 | — | Soft 60 / Hard 30 |
| System Defence Torpedo | 15 | — | — | 15 | — | Soft 70 / Hard 60 |
| Corvette/Frigate Launch Pad | 5/10 | 30/25 | — | 5/10 | — | launches defence ships |

Min-max shield a planet can show: 300 (one Colony Shield) to 1900 (Fortification + 2 Planetary
Shields) before racial modifiers.

Landing spots: `PlanetGridSquare.IsTileFree` is false for a tile with a **combat building** or
troops. It does **not** test habitability. So killing the building frees the tile; the tile
itself is only destroyed on that 0.25 %/0.5 % roll, which then makes it uninhabitable but still
free.

### What the AI plans against

`MilitaryTask` carries `TaskBombTimeNeeded` in "bay-minutes" (one bomb bay firing for one minute):

```
BombTimeNeeded      = TotalDefensiveStrength * level / 20 + ShieldStrengthMax / 50   (min 3 for AssaultPlanet)
GlassBombTimeNeeded = TotalDefensiveStrength * level /  5 + ceil(popB) * 2           (min 5)
```

`TotalDefensiveStrength` is **ground troop strength only** (`Planet.UpdateIncomes`); buildings
never enter it. `BuildingGeodeticOffense` (ground guns) enters `EnemyStrength` instead.

`ShieldStrengthMax / 50` assumes a bomb bay strips **50 shield per minute**. A bay actually
delivers 60/4 = **15 bombs per minute** = 15 shield. The constant is **3.3× optimistic**.

`FleetShips` (`BombSecsAvailable`, `GetBombers`, `ExtractShipSet`) and `Fleet.ReadyBombSecs` count
**only `DesignRole == bomber`**, and `Ship.BombsGoodFor60Secs` returns
`bombBays × statusFraction` (Critical ÷10, Poor ÷5, Average/Good ÷2, Max ×1) — bays, not ordnance.

Fleet-side gates:
- `OrderShipsToInvade`: when the planet **is** being bombed, `landingSpotsNeeded = 0` and the
  invasion is allowed with no free tiles; when it is not, the fleet needs free tiles or troops
  already fighting, else it refuses.
- `TroopsHoldBack` = `BombersStillLead` (5 turns from `TroopsFollowBombersAt`) **or**
  `PlanetDefensesStand` — the latter checks orbital stations and ships homed to the planet only.
  **Ground buildings and garrison do not hold the troops back.**
- `DoGlassPlanet` aborts the task when no ship has `Bomb60SecStatus` better than `Critical`.

Task selection (`Empire_War.CreateWarTask`): `GlassPlanet` only when `IsAlreadyStriking()` **and**
`CanBuildBombers` **and** (pop < 1 B **or** `ColonyPotentialValue(enemy)/ColonyPotentialValue(us) >
DoomFleetThreshold`); otherwise `AssaultPlanet`. `LeavesToBombers` keeps capitals off the target
list for empires that cannot build bombers.

---

## 2. What one bomber actually delivers (arithmetic from the `.design` files)

Ordnance per ship, and therefore bombs per full magazine (`(ordnance - 1) / 2`):

| design | role | bays | ordnance | bombs | shield removed |
|---|---|---:|---:|---:|---:|
| Acolyte bomber mk1-a | bomber | 8 | 1818 | 908 | 908 |
| Quark Bomber Mk1 | bomber | 12 | 486 | 242 | 242 |
| Neutron Bomber Mk2 | bomber | 8 | 338 | 168 | 168 |
| Fang / Talon Bomber mk1 | bomber | 6 | 440 | 219 | 219 |
| Sweeper mk3-a | bomber | 7 | 160 | 79 | 79 |
| Hellmaker mk1-a | bomber | 6 | 178 | 88 | 88 |
| Maggot Bomber mk1-a | bomber | 2 | 74 | 36 | 36 |
| Nature Culling mk2-a | bomber | 6 | 24 | **11** | 11 |
| Light Ancient Bomber | bomber | 2 | 52 | 25 | 25 |
| Moonlight Veil mk1-a | **troopShip** | 8 | 208 | 103 | 103 |
| Heavy Dropship mk2 | **troopShip** | 8 | 796 | 397 | 397 |
| Hiver Invader mk1-a | **troopShip** | 12 | 1884 | 941 | 941 |
| Queen mk1 | **capital** | 10 | 40 | 19 | 19 |

Time to empty: `bays × 4 s` (Neutron Mk2 = 84 s of fire). At that point the ship must rearm at a
supply planet; the AI model has no rearm leg at all.

So for a 600-point Planetary Shield: one Neutron Bomber Mk2 needs **~4 magazines (3.5 reloads,
plus travel)**, while the AI's `BombTimeNeeded` credits it with 400 shield in its first minute and
would send 2 of them expecting the job done. A Nature Culling mk2-a would need **55 sorties**.

Nastiest building for bombers: **Bunker** (40 HP, Defense 40). At ship level 4 the hit chance is
`clamp(70 - 40) = 30 %`, so ~133 bombs; at level 1 it is the 10 % floor, ~400 bombs. A
Fortification is 1 000 shield first, then 50 HP at ~70 % hit — about 70 more bombs.

---

## 3. Non-planetary bombers (bomb ships whose role is not bomber)

From the corpus scan, these carry 3–12 bomb bays but derive to another role:

`Moonlight Veil` (troopShip, 8 bays), `Heavy Dropship` (troopShip, 7–8), `Hiver Invader`
(troopShip, 12), `Sceptre Invader` (troopShip, 11), `Cocoon` (troopShip, 8), `ManOfWar`
(troopShip, 3), `Type X Opressor` (troopShip, 6–7), `Wild Hunt` (troopShip, 12), `Freedom`
(troopShip, 4), `Queen mk1` (capital, 10).

Consequences to verify, in order of severity:

1. They **do** bombard — `StartBombing` filters on `HasBombs`, so a "troop ship" can strip a
   shield on its way in. No code stops it.
2. They **do not** count toward `BombSecsAvailable` / `ReadyBombSecs`, so a fleet whose bombs all
   sit on troop-ship hulls reads as having no bombing at all: `GlassPlanet` is not even attempted
   (`CanBuildBombers` comes from *any* buildable bomber-role design, so the empire may still pass
   that gate) and `ExtractShipSet` returns empty when `BombSecsAvailable < TaskBombTimeNeeded`.
3. `GetBombers` will not pull them in for a task that needs bombs; they are pulled only as troops.

---

## 4. Hypotheses the scenarios should settle

| id | claim | how it is falsified |
|---|---|---|
| B1 | One bomb removes one shield point, and nothing else | 1-bomb unit test, shield 600 → 599, no intensity, no building damage |
| B2 | A planet under threat regenerates exactly 1 shield/s | empty shield + a hostile ship in system, sample every second |
| B3 | Sustained strip rate = `bays/4 - 1` shield/s | flight with N bays, slope of shield over time |
| B4 | A magazine, not the bay count, is the limit: `(ordnance-1)/2` bombs | dry time vs `bays × 4 s` |
| B5 | `BombTimeNeeded` is ~3.3× optimistic on the shield term | compare predicted bay-minutes with measured |
| B6 | Bombing to open tiles frees the tile but can also destroy it (value loss) | count free tiles vs habitable tiles after N bombs |
| B7 | A ship whose role is not `bomber` bombards but is invisible to fleet requisition | one troopShip-bomber in a GlassPlanet task |
| B8 | `PlanetDefensesStand` lets troops land into a fortified planet | task with buildings + garrison, no orbitals |
| B9 | Shield phase gives the defender free repair (no intensity) | track troop HP and building HP while shield > 0 |
| B10 | Damaged bombers waste bombs: hit chance scales with `HealthPercent` | same bomber at 100 % vs 40 % health |

---

## 5. Scenarios

Presets, cheapest first. `P` = planet, `A` = attacker.

### S0 — mechanics, no flight (MSTest, milliseconds)
New `UnitTests/Planets/BombVsPlanetTests.cs`, in the style of `TestOrbitalBomb`:

1. `OneBombTakesOneShieldAndNothingElse` — shield 600, one `Bomb`, assert 599/0 intensity.
2. `ShieldTakesAllBombsUntilItIsEmpty` — drop 600 bombs by hand, assert first ground damage on
   bomb 601.
3. `ABayEmptiesInBaysTimesFireDelay` — spawn a bomber, let `DropBombsAtGoal` run, assert bomb
   count = `(ordnance-1)/2` and the dry timestamp.
4. `TheLastTwoOrdnanceCannotFire` — ordnance back to 2, assert no bomb.
5. `ADestroyedBuildingFreesItsTile` — Gun Emplacement on a tile, 16 bombs, `IsTileFree` true.
6. `IntensityBlocksRepair` — intensity 100, `CanRepairOrHeal` false over 50 rolls.
7. `AShieldRechargesOnePerSecondUnderThreat` — `RechargePlanetaryShields` with a hostile in system.
8. `ANonBomberRoleStillBombs` — a troopShip-role design with bays; assert `HasBombs` and
   `BombsGoodFor60Secs == 0` (i.e. the accounting gap is real).

### S1 — bare planet, one bomber (flight, 600 s)
P: owner set, `ShieldStrengthMax = 0`, no buildings, no troops, no orbitals.
A: one bomber, hold at the planet.
Measures: time to first bomb, bombs/min, orbit geometry, bombs that miss the planet.
Purpose: baseline rate and approach cost. Everything else is a delta off this.

### S2 — shield only
P: one Planetary Shield (600). A: one Neutron Bomber Mk2. 1 200 s.
Expected from arithmetic: 168 bombs in 84 s, shield 432, dry, rearm leg.
Also run: 4 bombers (should strip it in ~90 s if B3 holds).
Purpose: the 3.3× model error, and whether the AI ever forms the right force.

### S3 — shield + fortification
P: Planetary Shield + Fortification (1 600 shield, 50 HP). A: the same bomber count S3 suggests.
Then repeat with the buildings' HP zeroed to isolate the shield from the building phase.

### S4 — garrison and bunkers (the "soften" case)
P: no shield; Bunker + 2 Gun Emplacements + 6 troops on the map.
A: one bomber, 1 200 s.
Measures: bombs to first free tile, buildings killed, troop losses, intensity curve, free tiles
over time, tiles destroyed, pop/fertility, and *habitable* tiles left.
Purpose: the cost side of softening — how much colony value is spent to make landing room.

### S5 — defended planet (the realistic case)
P: fortified + 2 Gun Emplacements + launch pad (2 corvettes) + 1 orbital platform.
A: 2 bombers + 3 warships.
Measures: bomber survival, `HealthPercent` at each drop (hit chance), PD, whether
`StartBombing` keeps them bombing or they get pulled into the ship fight.
Purpose: B10 and the interaction with `DoGlassPlanet`'s `bombOk` abort.

### S6 — soften vs glass (the strategy question)
Same P for both arms (S4's planet), same fleet, only `Type` differs:
`AssaultPlanet` (needs 40 troop strength + `minBombMinutes: 3`) vs `GlassPlanet`.
Outcome: captured / glassed / timed out; turns taken; colony value, pop and habitable tiles left;
troops lost; ships lost.
This is the only scenario that answers the user-facing question, and it needs the fleet AI running,
not a scripted drop.

### S7 — non-bomber-role bomb ship (B7)
Fleet = 1 `Moonlight Veil mk1-a` (troopShip, 8 bays) + 2 warships, `GlassPlanet` against a 600
shield. Expect: task never forms (`NotEnoughBomberStrength`) or forms with 0 bombing and aborts at
`DoGlassPlanet`'s `bombOk`. Same fleet with an `Acolyte bomber` substituted as the control.

### S8 — rearm and the second wave
S2's planet, supply planet 60 000 away. Measures: sorties per hour, `ShipStatusWithPendingRearm`,
whether the fleet keeps its priority bombard order across a rearm, and whether the target shield
has recharged to full while the bomber was away (1 per 5 s turn with a threat, so yes if anything
stays).

### S9 — defender's counter (only with a player attacker)
`AssaultBombers` when shield < 25 %: troops launch from the planet and board the bombers in orbit.
Measures: launches, captures, whether the AI attacker ever recovers. Low priority — the goal only
fires when the attacker `isPlayer`.

---

## 6. Harness work

The arena (`_runner arena`, `CombatDataCollectionTests`) is ship-vs-ship only: `SpawnArena` places
two ships per line and `PrepareHarness` has no planet. The pieces needed already exist:

- `StarDriveTest.AddDummyPlanetToEmpire` / `AddHomeWorldToEmpire`, `SpawnShip`, `RunSimWhile`.
- `PlanetGridSquare.PlaceBuilding(ResourceManager.CreateBuilding(p, name), p)`.
- `ResourceManager.CreateTroop("Wyvern", empire)` + `planet.AddTroop(troop, tile)`.
- `Planet.SetShieldStrengthMax` (private) — reach it through the building sum or reflection; tests
  already use reflection for `TotalDefensiveStrength`, `BuildingGeodeticOffense`, `GravityWellRadius`.

**Implemented** as a `planet` verb in `_runner` (`UnitTests/bin/Debug/_runner/Program.cs`),
backed by `UnitTests/Planets/PlanetScenarioTests.cs`. The arena is untouched.

```
cd UnitTests/bin/Debug/_runner && ./run.sh planet /mnt/fire/StarDrive/combat-data/planet-scenarios.txt
```

- `STARDRIVE_PLANET_SPEC` — spec path (default `../combat-data/planet-scenarios.txt`).
- `STARDRIVE_PLANET_DATA` — JSON directory (default `combat-data`).

One spec line is one flight; the tag names the file `planet-<tag>-<timestamp>.json`.

Spec line (6 fields, `|` separated, overrides last):

```
attacker design[,design ...] | preset | seconds | wing | tag | overrides
```

`wing` is accepted and ignored (all attackers spawn together). Presets live in the test class so
specs stay reviewable: `bare`, `shield`, `shield+fort`, `garrison`, `defended`, `full`. Overrides
are `;` separated `key=value`: `level=`, `shield=`, `troops=`, `orbitals=`, `pop=` (millions),
`buildings=a,b,c`.

Simulation: `UState.Objects.Update` (which also ticks solar systems, so planet guns, troop combat
and `BombingIntensity` decay run) + an explicit bomb tick (bombs live in the screen loop, not the
object sim) + `planet.UpdateOwnedPlanet(new SeededRandom(...))` every `UState.P.TurnTimer` seconds
— 5 s in a default game — so shield recharge, repair and population run on the planet's own
cadence without empire AI. Spawn distance is 600 000 from the system centre, 600 000 apart.

JSON per flight:

```
run:      tag, preset, attackers, seconds, steps, simMs, turnSeconds, turns, shieldMax/End,
          intensityEnd, buildings/combatBuildings/habitable/freeTiles Start+End, popStart/End,
          troopsStart/End, troopStrengthStart/End, bombs, shieldHits, aimedHits, captured,
          wiped, wipedAt, jsonFile
samples:  one per simulated second: at, shield, shieldMax, intensity, freeTiles, habitableTiles,
          buildings, combatBuildings, troops, troopStrength, pop, popMax, orbitals, owner,
          recentCombat, spaceCombatNear, canRepair
bombers:  one per second per ship: at, design, alive, health, ordnance, ordnanceMax, bomb60,
          bombsGoodFor60, state (the ShipAI plan)
bombEvents: one per bomb: at, design, shipHealth, hard, shieldHit, aimed, tile, building,
          shieldAfter, buildingHpBefore, buildingHpAfter
```

`bombEvents` is the important one: it turns "the shield did not move" into "the bombs never
fired", "the bombs missed", "the building was hit but repaired" or "the shield out-regenerated
them". `buildingHpBefore/After` (-1 = no building, 0 = this bomb destroyed it) is what separates a
miss from damage; a building count alone cannot. `recentCombat` / `spaceCombatNear` / `canRepair`
are the gates on repair and on shield recharge rate, so without them a flat shield is unreadable.

---

## 7. Code risks this plan already found (not to fix yet, only to verify)

1. `BombTimeNeeded`'s `ShieldStrengthMax / 50` is 3.3× the delivered rate, and there is no term
   for ordnance, rearm travel or the 1-per-turn recharge.
2. Fleet bombing accounting (`BombSecsAvailable`, `GetBombers`, `ReadyBombSecs`) reads the role,
   while the order to bomb reads `HasBombs`. Troop-ship bombers are free firepower the AI cannot
   plan with.
3. `PlanetDefensesStand` ignores ground buildings, so `TroopsHoldBack` releases troops onto a
   fortified planet the moment the orbitals are gone.
4. `BombsGoodFor60Secs` counts bays, not magazines, and `>` on the ordnance check wastes 2.
5. Bombing to open tiles also lowers colony value (tiles die, buildings die, pop dies), which
   `DoGlassPlanet` and `AssaultPlanet` both ignore when picking a target.
6. `SelectTargetTile`'s miss branch still damages a random tile, and the hit chance scales with
   the bomber's health, so a damaged bomber quietly becomes an area-bombarder.

---

## 8. Order of work

1. S0 unit tests (half a day, no flight) — locks the mechanics and gives the numbers for free.
2. S1 + S2 (bare and shield) — the baseline rate and the model error.
3. S4 + S6 (soften vs glass) — the actual strategy question.
4. S5 (defended) — survival and abort behaviour.
5. S3, S7, S8 as needed.
6. Only then decide whether the AI's `BombTimeNeeded` / `GetBombers` should change.

---

## 9. Open questions for the owner

- Should a bomb ship that derives to `troopShip` count as a bomber for fleet planning, or should
  the role derivation be changed instead?
- Is destroying a planet's tiles to open landing spots acceptable (glass-lite), or should the
  assault wait for buildings to be killed and keep the tiles?
- For `GlassPlanet`: is the goal population to zero, or "no defense left"? The current task ends on
  `bombOk` (no bay with ordnance), not on any planet state.

---

## 10. First flight — 2026-11-30

The five exploratory flights in `planet-scenarios.txt` ran end to end (`PASS planet`, ~33 s for
2 700 simulated seconds). Everything below is read out of the JSON, not inferred.

### 10.1 What the telemetry already answers

| flight | bombs | shield | ground | outcome |
|---|---|---|---|---|
| `bare-bomb` (Neutron Mk2) | 151–155 | none | pop 4.53 → 1.27 B | one magazine kills 3/4 of the colony, tiles unchanged |
| `shield-1` | 162–166 | 600 → 549 | — | 144–150 stripped, then 1 per 5 s recharge refills it |
| `shield-4` | 648–656 | 600 → 0…97 | 31–38 bombs | four magazines strip the shield; ~35 more kill the Planetary Shield building and clear a tile |
| `garrison-1` | 153–155 | none | 126–135 aimed, 24 damaging hits for 63 HP, 1 of 3 buildings destroyed, troops 6 → 0 | one bomber flattens the garrison but only dents the bunker line |
| `full-1` (Acolyte, 1 bay) | 252–305 | 1600 → 1600 | none | driven to `Flee` at 49 % hull by t ≈ 182 s, then parks in `Orbit` at ~40 % with 1 199 ordnance for 400 s; shield back to full |

Three things this settles:

1. **Shield regen is the wall, not shield HP.** Under threat, recharge is 1 per 5 s; a Neutron Mk2
delivers ~2/s, so one bomber strips ~145 and stalls. Four sustain enough to break 600. The AI's
`/50` (`BombTimeNeeded`) is 3× optimistic per shield point *and* ignores recharge entirely.
2. **The bomber goes dry and then just stays.** `Bomb60SecStatus` drops to `Critical` with 2
ordnance left (`Ordnance > required` wastes the last 2), and the ship sits in `Bombard`/`Flee` for
the remaining 500 s instead of rearming — no `Reload` plan is ever entered in 600 s.
3. **A defended planet wins by attrition.** Six military buildings flak a lone Acolyte from 100 %
to 49 % in 182 s; it flees, never re-engages, never repairs, and the shield is back at 1600 before
it could try again. `Flee` at 40–50 % hull is what ends the run, not the shield.

### 10.2 Gaps the first flight exposed (now fixed)

- **Building HP before/after** per bomb. The garrison run showed 126 aimed hits and no destroyed
building; without the HP pair there was no way to tell a miss (25–45 % hit chance) from damage that
was repaired. Added to `BombImpactEvent` and captured around `DamageColonySurface`.
- **Repair gates per sample** (`recentCombat`, `spaceCombatNear`, `canRepair`). `RepairBuildings`
returns early on `RecentCombat` and rolls `100 - BombingIntensity` otherwise, so a flat building is
only explicable with these three.
- **Turn cadence** (`turnSeconds`, `turns`). "Per turn" numbers are meaningless without it; the
harness ticks the planet every 5 s.
- **`popMax`** per sample. A `pop=` override above `MaxPopulation` is clamped down over time and
looked exactly like bombing losses until `popMax` was recorded.
- **`wiped` / `wipedAt`**, because a colony that hits zero population loses its owner and the rest
of the flight means nothing.
- **Crash**: `WipeOutColony` null-referenced `Universe.Notifications` (no `NotificationManager` in
a headless run). Guarded with `?.` — this is the one game-code change outside telemetry.

### 10.3 Still missing before these can be assertions

- **No seed seam.** `SolarSystemBody.Random` is `readonly ThreadSafeRandom`, and bomb hit chance
uses it, so identical specs vary: `shield-4` ended with the shield at 0 in one run and 97 in
another, and `full-1` fired 252 or 305 bombs. A `seed=` knob needs the RNG to become assignable (or
behind a telemetry-supplied source) before any pass/fail threshold is stable.
- **Empire AI is not simulated.** Only the planet's own turn code runs; no rebuilding, no ship
launches, no `TryCreateAssaultBombersGoal` response. Against a real AI these numbers are a floor.
- **`BombsGoodFor60Secs` counts bays, not magazines**, so a ship with a full locker reports
`Critical`/`NotApplicable`. `ordnance` (the ship total) is the field to assert on.

---

## 11. Defenders — 2026-12-01 (UTC)

The garrison side of §5 was under-specified: `garrison`/`full` stacked two Gun Emplacements,
which the game does not allow. This pass read the building and troop rules, rebuilt the presets
to be legal, added per-building/per-troop telemetry and a landing probe, and flew
`planet-defense-scenarios.txt` (14 flights, `PASS planet`, 116 s for ~7 400 simulated seconds).

### 11.1 The rules that decide what a legal garrison is

| rule | code | consequence |
|---|---|---|
| military buildings are **unique per planet** | `Building.Unique` default true; `Planet_ConstructionQueue.OnBuildingComplete` refuses a second copy of the same `BID` | the largest ground defence is **one of each** military building, not a stack. The old 2× Gun presets were illegal; they are now Bunker + Gun + Heavy Autocannon etc. |
| a tile holds **one troop per empire** | `PlanetGridSquare.IsTileFree` rejects a tile that already has a troop of that empire (`MaxAllowedTroops = 2` is one of each side) | 35 tiles → at most 35 defenders, less one per combat building on the tile |
| combat buildings block troops | `IsTileFree` rejects `CombatBuildingOnTile`; `SBProduction.TroopsCanStandOn` = no building or non-combat building | 12 combat buildings leave 23 troop slots, which is what `packed` uses |
| buildings only on habitable tiles | `CanPlaceBuildingHere` = `Habitable` or `CanBuildAnywhere` | a planet's building count is capped by its habitable tiles. The dummy roll gives 9; `habitable=` grows that (Terran_29 rolls 50–80 %, i.e. 18–28 of 35) |
| unique build cost | `Building.Defense`, `Strength`, `CombatStrength`, `InvadeInjurePoints` from `game/Content/Buildings/Military/*.xml` | Bunker 40 HP / Def 40 / 50 CS, Gun 16 HP / Def 20 / 16 CS / 1 injure, Heavy AC 17/20/17, Ion 10/0/10, Military Outpost 15/20/15, Planetary Shield 20/–/20 / 2 injure +600 shield, Fortification 50/–/50 / 2 injure +1000 shield, Colony Shield 5 CS +300 shield |
| troop hit by bomb | `OrbitalDrop.DamageTroops`: hit chance `50 - 4*Level` per troop on the tile, damage = `Bomb.TroopDamageMin/Max` | bombs do kill ground troops; veterans dodge more |
| building hit by bomb | `OrbitalDrop.DamageBuildings`: `clamp(50 + 5*ShipLevel - Defense, 10, 95)` %, damage = `HardDamageMax` | Bunker (Def 40) takes ~30 % of bombs at level 4, Ion Cannon (Def 0) ~70 % |
| landing injury | `Troop.TryLandTroop` → `DamageTroop(planet.TotalInvadeInjure)`; `Planet.TotalInvadeInjure` = sum of `InvadeInjurePoints` | every landing troop takes the **full sum**, so `packed` (5) removes half a 10 HP militia on touchdown |
| shield regen | `RechargePlanetaryShields`: under threat `clamp(Current*0.2, 1, 1)` per turn; no threat `clamp(Current*0.2, 1, 5 % of max)` | 1/turn (0.2/s) under bombardment, 5 %/s after the bombers die or leave |
| garrison sally | `GeodeticManager.TryLaunchTroopsVsBombers`, `AssaultBombers.LaunchBoardingShips` | below 25 % shield the planet launches its **own troops** at the bombers; with no shield at all the chance is `bomb bays × 2` % |

### 11.2 Results

| flight | attackers | defenders | bombs | shield | buildings (HP) | troops | outcome |
|---|---|---|---|---|---|---|---|
| `def-few` | 1 Neutron Mk2 | outpost: Bunker + Gun, 2 troops, 2 B | 133 | none | 2 → 1 (56 → 37) | 2 → 0 | pop wiped in 300 s |
| `def-garrison` | 2 Neutron Mk2 | Bunker + Gun + Heavy AC, 6 troops, 3 B | 220 | none | 3 → 3 (73 → 60) | 6 → 0 | pop wiped; one building damaged only |
| `def-battalion` | 4 Neutron Mk2 | 6 buildings (900 shield), 18 troops | 657 | min 262, ends 900 | 6 → 6 (113) | 18 → 18 | all bombers dead by t ≈ 313 s |
| `def-battalion-tank` | 2 Neutron Mk2 | same, Spider Tank troops (15 HP) | 228 | min 687, ends 900 | 6 → 6 (113) | 18 → 18 | same wall |
| `def-packed-1` | 1 Acolyte | 12 buildings (1900 shield), 23 troops | **0** | 1900 | 12 (218) | 23 | bomber dead by t ≈ 40 s before a single bomb |
| `def-packed-8` | 8 Neutron Mk2 | packed | 86–119 | min 1818, ends 1900 | 12 (218) | 23 | all bombers dead by t ≈ 132 s, one pass only |
| `def-packed-16` | 16 Neutron Mk2 | packed | 1 107–1 515 | min 405, ends 1900 | 12 (218) | **23 → 5** | shield never breaks; 18 troops launch at the bombers and die in space; all bombers dead by t ≈ 560 s |
| `def-packed-noshield` | 8 Neutron Mk2, `shield=0.1` | packed | 654 (436 aimed) | 0 | 12 → 11 (218 → 125) | 23 → 1 | surface phase: one building destroyed, troops wiped |
| `def-no-long` | 8 Neutron Mk2 | packed minus Torpedo/Cloud Peak/pads | 1 307 | min 616, ends 646 | 8 (173) | 23 | **no bomber dies**; bombs stop at t ≈ 150 s (magazines empty) |
| `def-long-only` | 8 Neutron Mk2 | only System Defence Torpedo + Cloud Peak | 343 (290 aimed) | none | 2 → 2 (30 → 19) | 23 → 14 | long-range fire alone damages but does not kill |
| `def-no-long-16` | 16 Neutron Mk2 | 8 buildings, no long-range | 2 243 (1 916 shield) | 1900 → 0 at t ≈ 116 | 8 → 6 (173 → 87) | 23 → 0 | shield breaks, two buildings die, garrison wiped |
| `def-packed-32` | 32 Neutron Mk2 | packed | 2 295 (1 910 shield) | 1900 → 0 at t ≈ 84 | 12 → 7 (218 → 109) | 23 → 0 | **colony wiped at t ≈ 87 s** (`wiped`), 29/32 bombers still alive, 7 buildings left on an ownerless world |
| `def-landing-30` | 2 Neutron Mk2, `invade=30` | packed | 0 | 1900 | 12 (218) | 23 → 22 | 23 of 30 land, 300 → 185 HP on touchdown, 185 → 0; invaders kill 1 defender |
| `def-troops-24` | 4 Neutron Mk2 | 3 buildings, 24 troops, 20 habitable | 479 (369 aimed) | none | 3 → 2 (73 → 10) | 24 → 0 | troops are the soft target; buildings outlast them |

### 11.3 What this settles

1. **Long-range buildings, not flak, are what stop bombers.** Remove System Defence Torpedo and
   Cloud Peak and 8 bombers live through 300 s and keep firing (1 307 bombs). Leave only those
   two and nothing dies in 300 s. Together they kill 8 of 8 by t ≈ 132 s; 16 last 560 s; 32 wipe
   the colony at t ≈ 87 s and 29 of them are still flying at the end (one magazine, ~70 bombs each).
   The Corvette/Frigate launch pads launched nothing in that pass (`defenderShips` stayed 0: no
   buildable corvette/frigate design and no docked hangar ships were set up); §12 measures them.
2. **A packed world's shield is effectively unbreakable to one wave.** 16 Neutron Mk2 (1 515
   bombs) get 1 900 → 405 and the regen returns it to 1 900 after they die. 32 break it at t ≈ 84 s.
   The number that matters is not shield HP but *bombs per second vs 1 per 5 s regen*, and whether
   the bombers survive long enough to spend their magazines.
3. **The garrison's own sally is a loss.** When the shield crosses 25 %, `packed` launches 18 troops
   at the bombers (23 → 5 on the ground) and all 18 die in space; the planet loses far more ground
   strength to its own counter-attack than the bombs did. `AssaultBombers` also null-referenced
   `Universe.Notifications` in a headless run (guarded with `?.`, same fix as `WipeOutColony`).
4. **Bombs do kill troops, and troops are the softest target.** 24 militia (168 HP) are gone in
   600 s under 4 bombers while the 3 buildings lose 63 of 73 HP. A garrison is not a shield.
5. **Landing is gated by tiles and injury, not by troop count.** 30 troops sent to a 23-tile surface
   land 23; `TotalInvadeInjure` 5 takes 115 of their 300 HP; they then lose to 23 full-health
   defenders while killing one. Taking a packed world needs the defenders ground down first.
6. **Small colonies die to one bomber; military buildings survive.** Outpost (2 B pop) is wiped in
   300 s and the garrison (6 troops) in 600 s by one/two bombers, but Bunker/Gun HP only falls
   ~20–35 %. Bombing kills the colony, not the fortifications.

### 11.4 Harness changes in this pass

- Presets made legal: `garrison`/`defended`/`full` no longer duplicate a unique building; new
  `outpost`, `battalion` (20 habitable, 18 troops), `packed` (28 habitable, 12 buildings, 23 troops).
- `habitable=`, `troop=`, `invade=`, `invadeSeconds=` overrides; `uniqueBlocked` in the result
  proves a preset never relied on an illegal duplicate (all final flights: 0 skipped).
- Per-sample `buildingStates` and `troopStates`, written only when the roster changes, plus
  `buildingHp`, `invadeInjure`, `defenderShips`, `attackerShips`.
- Landing phase: lands N Player troops through `Troop.TryLandTroop` and keeps the same sim running,
  recording `invadersLanded`, HP before/after touchdown/end and defender survivors.
- Grid origin moved off 0 (a 2×2 spec used to place a system at `(0,0)` and throw).
- Game code: `AssaultBombers` notification null guard (headless only).

### 11.5 Still open

- **No RNG seed** in this pass; identical flights varied (packed-8 fired 86 or 119 bombs). §12 adds
  the `seed=` seam and proves it reproducible.
- **No empire AI**: launch pads never buy ships, no rebuilding, no fleet response. All numbers are
  a floor.
- **Player capture** was only reachable with defenders at 0; a landing after a proper bombardment
  (`packed-noshield` then invade) is the next flight worth adding.

---

## 12. Seeded runs and planetary launchers — 2026-12-01 (UTC)

### 12.1 The seed seam

`Random` was `readonly` on the four objects the bomb path rolls against, so a flight could not be
reproduced. It is now a settable field (the game never assigns it) on `SolarSystemBody`, `Empire`,
`UniverseState` and `PlanetTypes`. The harness takes `seed=` per line, defaulting to
`STARDRIVE_PLANET_SEED` (12345) plus the scenario index, and sets:

| object | seed | covers |
|---|---|---|
| `UState.Random` | seed | universe-level sim rolls |
| `Enemy.Random` | seed+1 | bomb damage ranges, defence fire, defence-ship pick |
| `Player.Random` | seed+2 | bomber AI, bomb damage ranges |
| `ResourceManager.Planets.Random` | seed+3 | which planet type and its pop/fertility rolls |
| `planet.Random` | seed | tile hit, tile destruction, troop hit, building hit chance |

Proof: `planet-seed-check.txt` (`seed-a` 8 bombers, `seed-b` 4 bombers, seed 777) run twice. The
two runs are identical in **every bomb event** (time, tile, building, shield-after) and every
per-second sample (301 samples), not just the summary: `seed-a` 206 bombs both times, `seed-b`
0 bombs both times. Different seeds still give different planets (pop 1.89 B vs 4.02 B), which is
the point. `planet-pad-control.txt` (3 packed flights with pads) is also identical across runs.

The seed is exact **within one universe**. The 15-line defender spec still drifts in 3 late
flights (`def-no-long-16`, `def-packed-32`, `def-troops-24`: bombs 2 206/2 304, 2 264/2 330,
519/469) while every other line is identical. Those three lines, given the same explicit seeds and
run in their own spec (`planet-drift-check.txt`), reproduce exactly across runs. The difference is
cross-scenario state: all lines share the one `Enemy` empire (money, AI goals, construction) and
the earlier scenarios' planets and ships keep simulating, so a flight does not start from a clean
world. For exact numbers, keep one scenario per spec; the proper fix is a fresh universe per line.

### 12.2 What a launch pad actually needs

| requirement | code | consequence |
|---|---|---|
| a design of the pad's role | `Building.GetDefenseShipName` → `ShipBuilder.PickCostEffectiveShipToBuild(role, empire, Money-90, Money/10)`; role from `CorvetteLaunchPad` (6, corvette) / `FrigateLaunchPad` (4, frigate) | a corvette/frigate design must be in `empire.ShipsWeCanBuild`, not merely loaded in `ResourceManager` |
| credits | `CanLaunchDefenseShips` needs `empire.Money > 100`; every launch calls `ChargeCreditsHomeDefense` | a broke empire's pads are decoration |
| hangar ships | `CurrentNumDefenseShips`, refilled by `Planet.UpdateHomeDefenseHangars` **one per calm turn per pad**, stopped while `System.DangerousForcesPresent` | a pad built during an attack has an empty hangar and launches nothing |
| a target in range | `Planet.ScanForSpaceCombatTargets`, one launch per scan | the launched ship then fights by normal ship rules |

Harness: `Eletron Mk1` (corvette) and `Ling mk1` (frigate) are always loaded and added to Enemy's
buildable list via `Empire.AddBuildableShip` — the same call a pirate carrier uses for its
fighters. `money=` and `dock=` overrides control credits and the calm-turn fill; `packed` defaults
to 4 000 credits and a full hangar. Results carry `dockedShips`, `maxDefenseShips` and
`defenderShipsPeak`.

### 12.3 Same planet, same seed, only the pad changes (`planet-pad-control.txt`)

| flight | pad state | docked | launched (peak ships) | bombs | shield | buildings |
|---|---|---|---|---|---|---|
| `pad-off` | `dock=0;money=0` | 2/10 | 0 | **91** | 1900 → 1900 | 12, 218 HP |
| `pad-partial` | `dock=0;money=1200` | 2/10 | 4 | **62** | 1900 → 1900 | 12, 218 HP |
| `pad-full` | packed 4 000 credits, calm turns | 10/10 | 10 | **23** | 1900 → 1900 | 12, 218 HP |

All three are the identical packed world and seed 12350. Filling the hangars and paying for the
ships cuts delivered bombs by **75 %**. The peak also counts launched troop ships, which is why
`pad-partial` (2 docked ships) peaks at 4 once the garrison sallies. With the pads active the full defender spec changes:

- `def-packed-1` (one Acolyte): **0 bombs**, 10 ships launched, the bomber dies before bombing.
- `def-packed-8`: 103 bombs (was 86–119 with inert pads, same order).
- `def-packed-16`: 1 705 bombs, shield still 1 900, all 23 troops sallied and died.
- `def-packed-32`: 2 257 bombs, shield 0, colony wiped, peak 23 ships.
- `def-packed-noshield`: 84 bombs only; 10 ships stop an 8-bomber wave even with the shield down.
- `def-no-long` (no pads in its building set): unchanged, 8 bombers live and drop 1 314 bombs.

### 12.4 Still open

- **Cross-scenario drift** (above): a per-line universe, or clearing every other system and the
  enemy's AI state between lines, is needed before a multi-line spec is exactly repeatable.
- The pads were filled by calm turns in the harness, not by an empire that built and launched the
  ships itself; against a real AI these numbers remain a floor.
- `dock=0` still leaves the one hangar ship per pad the setup turn docks. `money=0` now really
  forces zero credits (previously `money=0` left the empire's starting 1 000).
- The seed pins the planet/bomb layer exactly; it does not make the JSON byte-identical if other
  systems (particles, notifications) are added later.

---

## 13. Doctrine: attrition waves vs line bombers — 2026-12-01 (UTC)

The design question, in the owner's words: *a bigger ship with more defences and more bombs, or an
attrition approach with small cheap bombers that are expected to die?* The rules are fixed, so the
only levers are module choice, cell budget and how many hulls are committed. Six flights below
measure the two schools at equal bay count against the same planet.

### 13.1 What a bomber is made of, in credits

| module | cells | cost | mass | hp | ordnance |
|---|---:|---:|---:|---:|---:|
| `NuclearBombBay2x2` | 4 | 4 | 40 | 2 000 | 4 |
| `OrdnanceLocker` | 4 | 3 | 10 | 2 100 | 130 |
| `OrdnanceLockerSmall` | 1 | 1 | 2 | 500 | 22 |
| `Kli_PlaSteelArmorSmall` (1x1 plate) | 1 | 3 | 3 | 1 791 | — |
| `Kli_Organic_cristal_Small` (orbital armour) | 1 | 7 | 3 | 16 280 | — |

Ordnance is **1 credit per 22–32 points**; a bay costs 4 credits and arrives with 4. That is the
whole economics of the module: **the bay is expensive and its magazine is nearly free.**

And a bare bay is worse than it looks. `DropBombsAtGoal` fires only while
`Owner.Ordinance > OrdinanceRequiredToFire` (2, strict), so a bay with its own 4 ordnance fires
**one bomb** and stops at 2. One `OrdnanceLockerSmall` (1 cell, 1 credit) takes that bay to 12
bombs; one `OrdnanceLocker` (4 cells, 3 credits) takes four bays to 67 each. **A bomber without a
locker is 1/12th of a bomber**, and the fix costs one cell and one credit per bay.

### 13.2 The three reference designs, from their `.design` files

| design | cells | bays | ordnance | bombs | cost | hull hp | armour cells | bombs/credit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Maggot Bomber mk1-a` (Opteris, 8x6) | 32 | 2 | 74 | 36 | 76 | 20 000 | 4 | 0.47 |
| `Fang Bomber mk1` (Kulrathi, 18x15) | 130 | 6 | 456 | 227 | 310 | 119 800 | 36 | **0.73** |
| `Neutron Bomber Mk2` (Cordrazine, 18x18) | 214 | 8 | 338 | 168 | 811 | 215 480 | 56 | 0.21 |

Cost is the module sum (`ShipDesign.GetCost` = `BaseCost x ProductionPace x (1 + ShipCostMod)`), so
it is the price of one hull, not of the research behind it. The middle hull is the value winner on
paper: three times the Maggot's bombs for four times its price and four times its hit points.

### 13.3 The flights

`packed` planet (1 900 shield, 23 troops), seed 41600, launchers off (`money=0;dock=0`), one
scenario per universe because a multi-line spec drifts (§12.4). Specs live in
`combat-data/planet-doctrine{,2,3}.txt` and `combat-data/doc/<tag>.txt`.

| arm | attackers | credits | bays | magazine | bombs delivered | alive at 600 s | shield |
|---|---|---:|---:|---:|---:|---:|---:|
| `nl32-wave16` | 16x Maggot | 1 216 | 32 | 576 | 254 | 0 | 1 900→1 900 |
| `nl32-line4` | 4x Neutron Mk2 | 3 244 | 32 | 672 | **652** | 0 | 1 900→1 900 |
| `nl16-wave8` | 8x Maggot | 608 | 16 | 288 | **4** | 0 | 1 900→1 900 |
| `nl16-line2` | 2x Neutron Mk2 | 1 622 | 16 | 336 | 54 | 0 | 1 900→1 900 |
| `lg32-wave16` | 16x Maggot, long-range kept | 1 216 | 32 | 576 | 254 | 0 | 1 900→1 900 |
| `lg32-line4` | 4x Neutron Mk2, long-range kept | 3 244 | 32 | 672 | **0** | 0 | 1 900→1 900 |

`nl` = the packed building set minus System Defence Torpedo and Cloud Peak; `lg` = the full set.
No arm broke the shield; that needs ~32 bays for four minutes against 1/turn regen (§11.3), and
every ship in every arm is dead before then. Population drops in the samples here are `popMax`
clamping, not bombing: no bomb reached the surface in any arm.

### 13.4 What the flights say

1. **The attrition wave has a threshold, and below it it delivers nothing.** 8 Maggots put 4 bombs
   on the planet — they were at 66 % health by t = 30 s and dead by t = 120 s, and two of eight
   fired a single volley. 16 identical hulls, same planet, same seed, delivered 254. Doubling the
   hulls multiplied delivery by 60. Cheap bombers are free kills unless there are enough of them to
   split the planet's fire.
2. **The line bomber spends its magazine completely.** 4 Neutron Mk2 fired 652 of their 672 bombs,
   holding 60–90 % health for 240 s and losing one hull by t = 300 s. It is the most efficient
   *conversion* of magazine into bombs that any arm achieved.
3. **The long-range pair decides the approach.** Add System Defence Torpedo + Cloud Peak and the
   four Neutrons drop **0** bombs: two die inside 60 s and both survivors flee at ~40 % health with
   their magazines full. The sixteen Maggots are unaffected (254 either way) — the extra buildings
   change nothing once the fixed guns already out-kill them.
4. **Nobody survives a packed world.** All 50 attackers across the six arms were dead by t = 360 s. A
   planet that is worth bombing is a fleet-scale target: `packed` needs ~32 bays sustained for four
   minutes, and no single-hull design has four minutes of life over a defended surface.
5. **Per credit the two schools tie; per hull and per risk they do not.** 254 bombs for 1 216
   credits (0.21/credit) against 652 for 3 244 (0.20/credit). The wave is not cheaper per bomb, it
   is a third of the price per bay, at four times the hulls to build and four times the losses to
   replace — and it is the only school that lands anything at all through long-range defences.
6. **Health is accuracy, not just survival.** `SelectTargetTile` hits at
   `((85 + shipLevel) x HealthPercent)`; a bomber at 50 % health halves its aimed hits, and below
   ~40 % it flees and stops dropping entirely. Plate is what keeps a bomber aimed and on station —
   which is why the armoured hull converts its magazine and the paper one does not.

### 13.5 The doctrine, as design rules

- **Ammo is the cheap part, so never skimp on it.** One small locker per bay (1 cell, 1 credit,
  12 bombs), or one large locker per four bays. A "cheap bomber that carries little ammo" is the
  worst of both: it pays 4 credits for a bay that fires once.
- **Armour is not durability, it is accuracy and uptime.** Enough plate to stay above ~60 % health
  through the approach is worth more than the same cells in bays, because bays at 40 % health are
  bays in `Flee`.
- **The cheap hull is a saturation weapon, not a cost saving.** It only works in waves large enough
  that the planet cannot kill them all before they empty (16 here; 8 delivered 4 bombs). Buy it for
  the approach through long-range defences, not to save credits — per credit it is a wash.
- **The armoured hull is the magazine converter, and it needs the long-range buildings already
  gone** (escort, or a previous wave). Sent in first, it dies with its magazine full.
- So the two schools are a **sequence**, not a choice: a light wave to eat the long-range fire and
  open the approach, then armoured bombers (or troop ships behind them — `HasBombs` is what
  bombards, see §3) to convert magazines into a broken shield. One design cannot do both.
- **Design target:** ~2 bays per 30–60 cells with the rest plate and one small locker per bay; rank
  candidates by bombs per credit at full magazine, not by bays. On the vanilla set the 6-bay/130-cell
  `Fang Bomber mk1` is the best on paper (0.73 bombs/credit) and is the one design nobody has flown.

### 13.6 Next flights

1. `Fang Bomber mk1` x8 vs 16x Maggot vs 4x Neutron (equal-ish credits, not equal bays), `packed`
   minus long-range: does the middle hull really dominate both?
2. The same three with the long-range pair kept, to see whether the middle hull reaches orbit where
   the fat one does not.
3. Escort arm: 4 Neutron Mk2 + 4 warships, to price "get the magazine to orbit" properly.
4. `shipLevel=` override (still missing) for the 10 %→60 % bunker hit curve.

## 14. How the AI chooses bombers, and how it pairs them with troops — 2026-12-01 (UTC)

This records the concept the designs have to fit, read out of the military planner. All paths are in
`/mnt/fire/StarDrive`; nothing here was changed.

### 14.1 The build ratio a fleet is entitled to (`game/Content/FleetBuildRatios.yaml`)

The empire gets one ratio table, chosen by the best hull it can build
(`FleetRatios.SetFleetRatios`, `Ship_Game/AI/StrategyAI/FleetRatios.cs:59`). Columns are
`Fighters, Corvettes, Frigates, Cruisers, Battleships, Capitals, TroopShips, Bombers, Carriers, Support`:

| tier | Fighters | Corvettes | Frigates | Cruisers | Battleships | Capitals | TroopShips | **Bombers** | Carriers | Support |
|---|---|---|---|---|---|---|---|---|---|---|
| CanBuildFighters | 24–36 | 0 | 0 | 0 | 0 | 0 | 1 | **2–3** | 1 | 1–2 |
| CanBuildCorvettes | 12–16 | 6–9 | 0 | 0 | 0 | 0 | 1 | **1–2** | 1 | 1–2 |
| CanBuildFrigates | 6–9 | 6–9 | 4–6 | 0 | 0 | 0 | 1–2 | **1–2** | 1 | 1–2 |
| CanBuildCruisers | 3–9 | 9–15 | 6–9 | 3–5 | 0 | 0 | 1–2 | **1–3** | 3–5 | 1–2 |
| CanBuildBattleships | 2–4 | 8–12 | 6–9 | 3–4 | 2–3 | 0 | 1–2 | **1–3** | 3–5 | 1–2 |
| CanBuildCapitals | 1–4 | 4–6 | 6–9 | 8–12 | 8–12 | 4–6 | 1–1 | **1–2** | 2–3 | 1–2 |

With randomised fleet sizes the count is rolled from `[min,max]` by `FleetRatioSeed`; otherwise the
min is used. **`MinBombers` is set to 0 outright if the empire cannot build bombers**, so the role
disappears from the fleet and from the build planner together.

### 14.2 From ratio to hulls: the budget is maintenance, not count

`EmpireAI.RoleBuildInfo` (`Ship_Game/AI/EmpireAI/EmpireAI.RunMilitaryPlanner.cs:274`) converts each
role ratio into a maintenance budget:

```
PerUnitMaintenanceMax = max upkeep of the buildable designs of that role
RoleBuildBudget       = PerUnitMaintenanceMax x (BuildCapacity / TotalFleetMaintenanceMin) x wantedMin
DesiredCount          = ceil(RoleBuildBudget / PerUnitMaintenanceMax)
BuildPriority         = RoleBuildBudget / CurrentMaintenance
```

`GetAShip` then takes the role with the highest priority and asks `ShipBuilder` for a hull of it. The
consequence for design: **bombers are bought as a share of upkeep, so one expensive bomber displaces
several cheap ones and the budget maths knows nothing about bay count.** A cheap 7-bay hull and an
expensive 7-bay hull compete on upkeep, not on bombs delivered.

### 14.3 Which bomber gets built (`Ship_Game/AI/EmpireAI/ShipBuilder.cs:97`)

Candidates are the designs in `empire.ShipsWeCanBuildSnapshot` whose **`Role == RoleName.bomber`**.
The picker:

1. takes the strongest candidate by `GetStrength(empire)` (strength is normalised per hull, so raw
   size does not win on its own),
2. keeps every candidate whose strength is inside `[ShipBuildStrMin, ShipBuildStrMax] x maxStrength`
   (difficulty modifiers), falling back to the whole list if that band is empty,
3. picks at random among them for the AI; the player always gets the first (strongest).

So the AI does not pick the best bombs-per-credit design — it picks the **strongest bomber inside a
strength band**. Strength is the only lever a design has over being built; bays have to earn their
place by raising it.

### 14.4 What counts as a bomber at all (`Ship_Game/Ships/RoleData.cs:70`)

`GetDesignRole` walks the hull and returns `RoleName.bomber` when **bomb modules cover more than 5 %
of the hull's surface area**, on a hull whose role is `>= freighter`. Troop ship needs >10 % troop
modules plus a troop bay and capacity, carrier >10 % hangars. The 5 % test is on *surface area*, not
module count, so a 2x2 bay can tip a small hull in and a large hull needs several. A hull under 5 %
is not a bomber to the planner even if it carries bombs and can be ordered to bombard by hand — the
`HasBombs` bluff from §3.

### 14.5 What a fleet counts (`Ship_Game/AI/StrategyAI/FleetShips.cs`)

```
BombSecsAvailable     += ship.BombsGoodFor60Secs    // only DesignRole == bomber
InvasionTroopStrength += ship.Carrier.PlanetAssaultStrength  // troops aboard, capped by assault spots
```

`BombsGoodFor60Secs` (`Ship_Game/Ships/Ship.cs:745`) is **bomb bays x an ordnance-status fraction**:
`Critical = bays/10`, `Poor = bays/5`, `Average/Good = bays/2`, `Excellent/Max = bays`. It is a
one-minute rate, not the magazine. The fleet's bomber load is then:

- `ExtractShipSet` refuses to form at all if the pool's bomb-seconds are below the task's need and
the task asks for no troops,
- `GetBombers(ships, task.TaskBombTimeNeeded, fleetCount)` adds bombers until the bomb-seconds are
  covered **or** `fleetCount x MinBombers` hulls have been added, whichever comes first.

So the fleet carries 1–3 bombers per fleet ratio by default, and only more when the task's bombing
budget demands it — a bomber that rates few bomb-seconds is topped up with *more hulls*, a bomber
that rates many is not.

### 14.6 The bombing budget the task asks for (`MilitaryTask_Requistions.cs:132`)

```
BombTimeNeeded      = TotalDefensiveStrength x Level / 20 + ShieldStrengthMax / 50
GlassBombTimeNeeded = TotalDefensiveStrength x Level / 5 + ceil(PopulationBillion) x 2, min 5
```

`TotalDefensiveStrength` is the owner's ground strength (`Planet.UpdateIncomes`). For `packed`
(23 x 7-strength troops = 161, level 4, 1 900 shield): `161 x 4 / 20 = 32`, plus `1 900 / 50 = 38`,
= **70 s**, but `RequisitionAssaultForces` passes `minBombMinutes: 3`, so an invasion fleet is asked
for **180 bomb-seconds**. Glassing the same world asks `161 x 4 / 5 + 2 x 2 = 134 s`.

Our eight Sweepers rated `7 x 8 = 56` bomb-seconds. **The requisition maths would have asked for
~26 of them (3.2 fleets)** — the flight below was under-strength by the code's own yardstick.

### 14.7 Troops are a *substitute* for bombers, not a companion

This is the part that matters for doctrine. `CheckSupportNeeds` → `CoverMissingBombingWithTroops`
(`MilitaryTask_Requistions.cs:537`) converts a bombing shortfall into ground strength:

```
bombDeficit        = max(TaskBombTimeNeeded - bombSecsAvailable, 0)
NeededTroopStrength += bombDeficit x 10
TaskBombTimeNeeded  -= bombDeficit
```

**The code's exchange rate is 10 troop strength per bomb-second.** The invader troop measured in the
flights is 10 strength each, so the game values one ground troop as one second of bombing. A fleet
with no bombers can still be sent if it brings enough troops — the shortfall is not a blocker when
the task also needs troops. For `GlassPlanet` (no troops needed) it *is* a blocker:
`NotEnoughBomberStrength`.

The landing gate is separate (`Fleet.OrderShipsToInvade`, `Fleet.cs:2816`):

```
landingSpotsNeeded = targetBeingBombed ? 0 : (groundStrength / ourAssaultStrength).Clamped(1, 10)
if (!targetBeingBombed && no troops fighting && freeLandingSpots < landingSpotsNeeded) -> don't land
```

So troops can land into a planet that simply has open tiles, but a tight or fortified world only gets
troops down **while bombs are falling**. `BombersStillLead` gives the bombers a lead before the troops
follow: `TroopsFollowBombersAt = starDate + 5 x 0.1`, and `TroopsHoldBack` holds the troops while
that lead lasts or while `PlanetDefensesStand` (any live orbital defender).

### 14.8 Capture is a building check, not a troop count

`TroopManager.Forces` (`TroopManager.cs:709`) counts defenders as **defending troops + every
attackable building**, and capture only fires on
`InvadingForces > 0 && DefendingForces == 0 && Owner != null` → `ChangeOwnerByInvasion`. Two
consequences:

- a planet whose combat buildings survived is not captured even with every defender dead and our
troops standing on it (measured: c1, c5);
- a planet glassed to zero population loses its owner (`SetOwner(null)`), so there is nothing left to
  capture either (measured: c1, c5, c8 — `wiped=true`, `captured=false`).

Glassing and invasion are therefore mutually exclusive goals, which is why `RequisitionAssaultForces`
asks for 3 bomb-minutes and `RequisitionGlassForce` asks for the population formula.

### 14.9 Design rules that follow

- **Be a bomber on paper first:** bomb modules > 5 % of hull surface area, or the planner will never
  buy the hull for the bomber role and the fleet will never count its bombs.
- **Strength is the build gate, bays are the fleet gate.** The picker buys the strongest bomber in a
  band; the task then asks for bomb-seconds (`bays x ordnance status`). A hull that is strong *and*
  bay-heavy wins both.
- **A fleet is entitled to only 1–3 bombers by ratio**; extra bombers appear only when the task's
  bomb-seconds demand them. So a single bomber should carry as many bays as its hull can stand — the
  task will not add hulls to cover a weak one unless the shortfall is large.
- **One bomb-second ≈ one troop** in the planner's arithmetic, so a bomber that rates 7 bomb-seconds
  is worth seven troops it saves the fleet from carrying — and troops are the cheaper thing to lose.
- **Design for the assault budget, not the glass budget.** ~180 bomb-seconds for a level-4 world with
a 1 900 shield, vs ~134 for glassing the same world; the assault is the harder ask because it must
stop before the colony dies.

### 14.10 Pinned for later — the fleet task's planet-assault sequence

Answered in §16 (same day): the full `Fleet.EvaluateTask` → `StatusOfPlanetAssault` path, the fixed
constants that time it, and the seven validation flights that land troops on the fleet's real clock.

## 15. Combined arms and progressive tech — 2026-12-01 (UTC)

The owner's question: *consider using troops and bombers at the same time, and do the scenario with
progressive tech.* Eight flights on the human bomber ladder, one scenario per universe (§12.4),
seed 41600, 600 s of bombing, 12 troops landed at t = 300 s while the bombers were still flying
(16 in the troops-only control), then 600 s of ground combat (1 800 s in `c8`). Specs:
`combat-data/doc/c1..c8.txt`; run with `./run.sh planet <spec>` from `UnitTests/bin/Debug/_runner`.

### 15.1 The ladder

| tier | design | hull | bays | lockers | armour |
|---|---|---|---:|---:|---|
| T1 | `Hellmaker mk1-a` | Terran/HeavyGunboat 6x18 | 6 | 7 | light |
| T2 | `Sweeper mk2-a` | Terran/LightCruiser 20x28 | 7 | 8 | CompositeAlloys |
| T3 | `Sweeper mk3-a` | Terran/LightCruiser 20x28 | 7 | 6 | CompositeAlloys |
| T4 | `Sweeper mk4-a` | Terran/LightCruiser 20x28 | 7 | **0** | Crystal Armor + ArmoredShield4x4 |

Eight hulls in every bomber arm. `packed` = level 4, 1 900 shield, 23 troops, 12 military buildings
including System Defence Torpedo and Cloud Peak; `outpost` = level 2, 2 troops, Bunker + Gun
Emplacement.

### 15.2 The flights

| tag | planet | bombs | on shield | aimed | shield end | buildings | defenders | invaders | captured |
|---|---|---:|---:|---:|---:|---|---:|---:|---|
| c1 T1 | outpost | 120 | 0 | 99 | none | 2 (hp 56→42) | 2→0 | 12/12 alive | no (colony wiped) |
| c2 T1 | packed | **0** | 0 | 0 | 1 900 | 12 (218) | 23 | 0/12 | no |
| c3 T2 | packed | 341 | 341 | 0 | 1 900 | 12 (218) | 23 | 0/12 | no |
| c4 T3 | packed | 663 | 663 | 0 | 1 900 | 12 (218) | 23→22 | 0/12 | no |
| c6 T3, no troops | packed | 663 | 663 | 0 | 1 900 | 12 (218) | 23 | — | no |
| c7 no bombers, 16 troops | packed | 0 | 0 | 0 | 1 900 | 12 (218) | 23 | 0/16 | no |
| c5 T4 | packed | 2 453 | 1 934 | 405 | **0** (at min 4) | 12→8 (100) | 23→0 | 12/12 alive | no (colony wiped) |
| c8 T4, 1 800 s ground | packed | 2 296 | 1 934 | 291 | **0** | 12→8 (108) | 23→0 | 12/12 alive | no (colony wiped) |

Shield sampled per minute: c3 `1900→1751→1577→1900`, c4 `1900→1777→1396→1266→1278→1900`, c5
`1900→1565→797→121→0`. Attackers alive at t = 600: c3 0/8, c4 1/8, c5 **8/8**, c6 0/8.

### 15.3 What the flights say

1. **T1 cannot open a defended world at all.** 8 Hellmakers bombed an outpost to zero population (120
   bombs, 99 aimed) but dropped **0 bombs** on `packed` — the long-range pair kills the 6-bay gunboat
   before release, the same finding as §13.4.
2. **T2/T3 lose the shield-recharge race, and losing it means literally nothing happens.** 341 and
   663 bombs, every one absorbed, **zero aimed hits**, shield back to 1 900 by minute 5. Below the
   recharge rate a bomb is a no-op; there is no partial credit.
3. **T4 wins by surviving, not by bombing harder.** The only arm with all eight hulls alive at 600 s
   broke the shield (minute 4) and put 405 bombs through it. Its **0 ordnance lockers never
   mattered** — magazines are not the limiter in a ten-minute fight (consistent with §13). The
   difference between T3 and T4 is plate: Crystal Armor and ArmoredShield4x4 against CompositeAlloys.
4. **Troops neither help nor hurt while the shield holds.** c4 and c6 are identical to the bomb
   (663), because not one bomb reached the surface to open a tile. `BombersStillLead` keeps them back
   in the real code for the same reason.
5. **Troops alone cannot take a defended planet.** c7: 16 landed, 16 died, 23 defenders untouched.
   `Forces` counts 12 attackable buildings as defenders too, so even the ground fight was 16 vs 35.
6. **Ground combat does not demolish combat buildings.** c8 gave the troops 30 extra minutes and the
   building count never moved (12→8 was all bombing). Buildings must be bombed; troops cannot chew
   through them.
7. **A successful bombing still did not capture.** In c5/c8 the shield fell, all 23 defenders died,
   and 12 invaders stood on the world — but the 8 surviving attackable buildings meant
   `DefendingForces > 0`, and the population hit zero first (`wiped=true`, owner null). **Glassers do
   not conquer.** To capture, the bombers have to stop short: buildings down, colony still alive, then
   troops. That is exactly what the 3-bomb-minute assault budget buys and the population-based glass
   budget does not.

### 15.4 Caveats

- Troops were landed as raw `Troop` objects (no troop ships, shuttles or `PlanetAssaultStrength`
  path); the flight measures ground combat, not the launch/land pipeline.
- Identical bombing phases still varied a few per cent between runs (c5 vs c8: 2 453 vs 2 296 bombs,
  invader hp 60 vs 84), so margins under ~10 % are not meaningful; single-universe specs are required,
  and multi-line specs drift badly (same flight 361 vs 719 bombs, §12.4).
- `c2` ends with `FAIL` because the harness asserts that a spec with attackers puts at least one bomb
  down — here the result is *zero*, which is the finding, not a broken order.
- A headless volcano activation threw in `Volcano.TryActivate` (the warning goes through
  `Universe.Screen.NotificationManager`); the harness now sets `DisableVolcanoWarning`,
  `DisableCrashSiteWarning` and `DisableStationBuiltWarning`.

### 15.5 Next flights

1. **Stop-short arm:** T4 bombers, bombing stops at the moment the shield falls and the buildings are
   down (add a `bombSeconds=` cut-off), then land troops — does the colony survive to be captured?
   (Still open; the fleet-timed flights in §16 say the population clock, not the shield, is the
   thing a stop-short rule has to beat.)
2. **Assault-strength arm:** 26 Sweeper mk3-a (the requisition maths' own answer, ~180 bomb-seconds)
   against `packed`, troops behind them — does the code's budget actually take the planet?
3. **Troop carrier arm:** land troops via real troop ships (`Carrier.PlanetAssaultStrength`) with
   bombers, so `FleetShips.GetTroops` and `OrderShipsToInvade` are exercised rather than simulated.
4. **Escort arm** from §13.6, now with troops: do warships keep the T4 hulls alive long enough to
   stop bombing before the colony dies?

## 16. The fleet task's planet assault, and the knobs it turns — 2026-12-01 (UTC)

The owner's question: *read the fleet code and the planet-assault task types, see how they work, look
for knobs, explain what twisting each one means, and validate the scenario.* Code read only — no game
file was changed. The harness gained one gate (`holdorbitals`, below) and nothing else.

Files: `Ship_Game/Fleets/Fleet.cs` (the whole sequence), `Ship_Game/AI/Tasks/MilitaryTask.cs`
(`WaveNeverLanded`), `MilitaryTask_Requistions.cs` (troop numbers), `Universe/SolarBodies/Planet.cs`,
`TroopManager.cs`, `Ships/CarrierBays.cs`, `Ships/Ship.cs`, `Empire.cs` (`InvasionBlockedNotEnoughWarmup`).

### 16.1 The path

`Fleet.UpdateAI` → `EvaluateTask` (`Fleet.cs:785`) switches on `MilitaryTask.TaskType`. The planetary
branch is `DoAssaultPlanet` (`Fleet.cs:1050`), task steps 0–8:

| step | what it does | gate that moves it on |
|---:|---|---|
| 0 | already within 2 system radii? jump to 5. Else gather at rally or projector | `AveragePos.InRadius(system.Position, system.Radius * 2)` |
| 1–3 | rally → projector → gather outside the system at `system.Radius * 2`; step 3 also reacts to a rear ship under attack | `ArrivedAtCombatRally(FinalPosition)` |
| 4 | assemble the combat formation outside the planet | `MoveStatus.MajorityAssembled` |
| 5 | `EngageCombatToPlanet` at the gravity-well edge, `task.WentIn = true` | any ship inside the well → step 6 |
| 6 | `OrbitWhileTroopsLand` if troops are going in, else `RearShipsToCombat`; then `StatusOfPlanetAssault` | Good → 7, Critical → 8 |
| 7 | bounce between 5 and 6 while troops are still landing/on the planet | `!TroopsGoingIn && ShipsOffMission` |
| 8 | retarget (`TryGetNewTargetPlanet` + `GetMoreTroops`) or end: post-invasion fleet, or `EndInvalidTask` when `WaveNeverLanded` | next planet or task end |

`StatusOfPlanetAssault(task)` (`Fleet.cs:2493`) is the heart of it:

```
bombing       = task.Type != Exploration && StartBombing(TargetPlanet)
readyToInvade = any fleet ship within TargetPlanet.GravityWellRadius
if (!readyToInvade)                          return NotApplicable
if (TroopsHoldBack(task, bombing))           return Good      // troops wait, bombing continues
invading = OrderShipsToInvade(RearShips, task, bombing)
return (bombing || invading) ? Good : Critical
```

So a Critical answer needs **no bombs going down and no troops ordered in**. That is when step 8 runs.
`TroopsHoldBack = bombing && BombersStillLead || PlanetDefensesStand`.

### 16.2 The task types that reach it

| type | handler | troops? | what decides the end |
|---|---|---|---|
| `AssaultPlanet`, `StrikeForce`, `ReclaimPlanet` | `DoAssaultPlanet` | yes | step 8 chain: retarget, post-invasion, or `WaveNeverLanded` |
| `GlassPlanet` | `DoGlassPlanet` (`Fleet.cs:1940`) | **no** | owner null → retarget; or no hull keeps `Bomb60SecStatus` ≥ Poor → `EndInvalidTask` |
| `DefendClaim` | `DoClaimDefense` (`Fleet.cs:1360`) | yes | invades with `targetBeingBombed: false` once `ClaimNeedsTroops` |
| `DefendPostInvasion` | `DoPostInvasionDefense` | no (troop ships removed) | `PostInvasionTurns` and system threat |
| `Exploration` | `DoExplorePlanet` | yes | calls the same `StatusOfPlanetAssault`, with bombing forced off |
| `AssaultPirateBase`, `RemnantEngagement` | own handlers | — | out of scope here |

The three assault types share every step and every gate; they differ only in **where they retarget**:
`ReclaimPlanet` stays in the same system, `StrikeForce` hunts the enemy's nearest planet, `AssaultPlanet`
takes `SafestToInvade` over the five closest systems. All of them skip planets in
`task.PlanetsThatRepelledAWave` and planets the empire `LeavesToBombers` (`Empire_War.cs:72`: only when
the empire cannot build bombers and the target has a capital while the enemy still has a non-capital).

### 16.3 The sequence in numbers (all fixed constants — none of it is moddable)

1. **Bombing lead: 25 seconds.** `BombersStillLead` sets `TroopsFollowBombersAt = StarDate + 5 * 0.1`
   (`BombingLeadTurns = 5`). Star date advances 0.1 per empire turn and `TurnTimer = 5 s`, so the lead
   is **5 turns = 25 s**, plus the `StarDate + 0.05` grace (half a turn = 2.5 s). It is a *clock*, not
   a condition: the shield, the buildings and the garrison are not consulted.
2. **The lead expires before the first bomb falls.** In every fleet-timed flight the first impact was
   at **30.7 s** (T4) or **36.6 s** (T3) — 5.7–11.6 s after the troops are already ordered down.
   Zero bombs land inside the lead window (0 in 0–25 s in f1 and f2, verified from `bombEvents`).
3. **`PlanetDefensesStand` is an absolute gate.** Any live orbital station, or any attackable ship
   whose `HomePlanet` is the target, keeps `TroopsHoldBack` true *regardless of bombing*. Bombs target
   the planet and cannot kill the station, so a bomber-only force never lands on such a world.
4. **Landing spots are tiles.** `GetFreeTiles(us)` counts the 35 tiles that have **no combat building**,
   fewer than 2 troops, and none of our own. `OrderShipsToInvade` sends
   `troopsToSend = freeLandingSpots - troopsLanding` (**carriers first**, then troop ships; each ship
   contributes its whole `TroopCount`). Combat buildings therefore delete landing space one tile each.
5. **Without bombers the fleet needs a strength ratio *and* the tiles.** `landingSpotsNeeded =
   theirGroundStrength / ourAssaultStrength` clamped 1–10 — but **only when `targetBeingBombed` is
   false**, where it is 0 and any single free tile will do. With neither bombing nor enough tiles, all
   three of `ourGroundStrength`, `troopsLanding` and free spots being empty returns false → Critical.
6. **`TroopsLanded` means one of our troops is alive on the planet.** `WaveNeverLanded = TroopsSent &&
   !TroopsLanded` (`MilitaryTask.cs:37`) is terminal: the planet is added to `PlanetsThatRepelledAWave`
   and, if it is still attackable, `EndInvalidTask(true)` ends the whole task. No second wave from that
   fleet.
7. **The fleet must keep 75 % of its troop ships inside the well** (`MajorityTroopShipsAreInWell`), or
   have troops on the ground / assault ships alive (`StillInvasionEffective`) plus a fight it can win,
   or the task ends at the bottom of `DoAssaultPlanet`.
8. **Troop demand is level-scaled.** The task creation asks
   `groundStrengthOther × InvasionResistance − ourGroundStrength` (floor 40); the retarget top-up wants
   `groundStrengthOther × InvasionResistance × Level` (floor 40). `InvasionResistance` is 1.5 on a
   capital. On `packed` (487.5 ground strength) that is ~2 900 troop strength — ~290 vanilla troops —
   so in practice the fleet lands whatever it has and the honest budgets never converge.
9. **The player pays a warm-up tax the AI does not.** `InvasionBlockedNotEnoughWarmup`
   (`Empire.cs:1877`) refuses `OrderLandAllTroops` for the **player only** while `TurnsAtWar < 5`.
10. **Bombers never come off the run.** `StartBombing` orders `Bombard` on every ship with `BombBays`
    and not already bombarding, and sets a priority order. Those ships are then excluded from
    `OrbitWhileTroopsLand`, `RearShipsToCombat` and `FreeShipsGoingIn` — by design they keep bombing
    through the landing, and a hull that dies in the run is one the fleet never replaces mid-task.

### 16.4 The knobs, and what twisting each one buys

| knob | where | ours? | twist → effect |
|---|---|---|---|
| `BombingLeadTurns = 5` | `Fleet.cs:2459` | no | fixed 25 s; cannot be stretched, so **the design must fit leverage into it** |
| time to first bomb | design: run-in speed, weapon range, approach | **yes** | the only way a bomb lands inside the lead; T4 needs 30.7 s, T3 36.6 s — both late |
| `PlanetDefensesStand` | `Fleet.cs:2471` | no | any orbital/homed defender blocks landing; our side can only supply warships, not bombers, to clear it |
| free tiles | `PlanetGridSquare.IsTileFree` | partly | combat buildings consume tiles; destroying one opens a landing slot |
| `landingSpotsNeeded` 1–10 | `Fleet.cs:2842` | no | only bites without bombing; bombing makes any tile enough |
| `WaveNeverLanded` | `MilitaryTask.cs:37` | no | one repelled wave blacklists the planet for that task |
| bombers per fleet (`MinBombers` 1–3, ratio) | `FleetShips.cs` | design | only hulls that count as bombers are added; see §14 |
| a bomber is a bomber | `RoleData.GetDesignRole` (5 % surface) | **yes** | below 5 % the planner never buys it, whatever its bays |
| `BombsGoodFor60Secs` | `Ship.cs:743` | **yes** (bays × ordnance band) | the fleet's unit of bomber strength; the 180 s assault budget is spent in it |
| `PlanetAssaultStrength` | `CarrierBays.cs:467` | **yes** (troop bays) | a carrier adds `min(troops, assault spots)` strength per hull; that is what `CanInvadeNow` compares |
| bomb damage profile (hard vs pop) | weapon choice | **yes** | decides whether buildings die before the population does — the capture window |
| bomb bay on a warship hull | `StartBombing` (`:2787`) filters `HasBombs`, not role | **yes** | the hull is pulled out of this fleet into `Bombard` and loses cluster/escort/orbit duty — it keeps bombing alone |
| bomb surface share 5 % | `RoleData.GetDesignRole` (`RoleData.cs:68`) | **yes** | above → `RearShips` + fleet-ordered `Bombard`; below → treated as a fighting ship (orbits, gets sent at clusters) and only bombs on a manual order |

### 16.5 Validation flights (fleet timing, one scenario per universe, seed 41600)

`packed`: level 4, 1 900 shield, 23 troops (487.5 ground strength), 12 military buildings including
System Defence Torpedo and Cloud Peak, 23 free tiles at t = 0. Eight hulls, 600 s of bombing, 12
troops (16 in the control), 600 s of ground combat afterwards. Specs: `combat-data/doc/f1..f7.txt`.

| tag | force | troops land at | at the moment the troops land | outcome |
|---|---|---:|---|---|
| f4 | **no bombers**, 16 troops | 25 s | shield 1 900, 23 def, 12 bldgs | 0/16 survive, 23 defenders at 170 hp — untouched |
| f2 | 8 × T3 `Sweeper mk3-a`, 16 troops | 25 s | shield 1 900, 23 def, 12 bldgs | 0/16 survive, 23 defenders at 172 hp — **identical to f4** |
| f1 | 8 × T4 `Sweeper mk4-a`, 12 troops | 25 s | shield 1 900, 23 def, 12 bldgs | 0/12 survive; defenders and population die later, `wiped` — no capture |
| f6 | 8 × T4, 12 troops | 60 s | shield 1 565 | 0/12 survive; `wiped` |
| f7 | 8 × T4, 12 troops | 120 s | shield 797 | 0/12 survive; `wiped` |
| f5 | 8 × T4, 12 troops | 240 s | shield **0**, **0 defenders left**, pop 0 | **12/12 survive**, defenders 0 — but the colony is already dead, so no capture |
| f3 | 8 × T4, 12 troops, `orbitals=1;holdorbitals=1` | never | 1 orbital alive | landing blocked for the whole run; 2 365 bombs glass the world (pop 0), 8 combat buildings survive |

Bomb timing, from `bombEvents`: f1 first impact 30.7 s, last 257.5 s, 2 296 bombs, of which **zero
before 25 s**, 325 in 25–60 s, 674 in 60–120 s, 1 139 in 120–240 s. f2 first 36.6 s, last 143.5 s, 748
bombs, **all absorbed** (shield 1 900→1 193→back to 1 900 by 600 s), 0 aimed. After the colony died,
the surviving T4 hulls sat at full magazines (164/164) in `Combat` — the bombing window closes on the
colony, not on ordnance.

### 16.6 What the flights say

1. **The 25 s lead is worth nothing on any hull we have.** The first bomb needs ~31 s to arrive, so
   the troops go down before the bombers have fired once. The T3 arm is indistinguishable from the
   troops-only control (23 defenders at 172 vs 170 hp, within run-to-run noise).
2. **The lead is not a shield timer, it is a garrison timer.** T4 at 25 s, 60 s and 120 s all lost the
   landing wave, with the shield at 1 900, 1 565 and 797 respectively. Only at 240 s — when the
   garrison itself had been bombed to zero — did 12 troops survive, and *nothing else was left on the
   planet*.
3. **A bomber-only force cannot take a world with one orbital station.** f3 never even attempted a
   landing; the gate is absolute and the bomber kit has no answer to a station. The fleet's warships
   are the only thing that opens it.
4. **The bombing window is ~200 s, twice over.** It closes either when the hulls die (T3: last bomb
   143.5 s) or when the population reaches zero (T4: last bomb 257.5 s, `StartBombing` returns false
   once `Owner == null`). A ten-minute budget is fiction; the useful payload is the first three minutes.
5. **The code's own arithmetic fights itself.** `GetBombers` wants ~180 bomb-seconds and troops
   substitute at 10 strength per second; `GetMoreTroops` wants level × ground-strength troop strength
   (~2 900 for `packed`) that no fleet carries. The result is a fleet that lands a token wave into a
   full garrison, loses `WaveNeverLanded` eligibility, and glassed the prize anyway.
6. **Design consequence: the first 25–31 seconds are the whole design problem.** A bomber that reaches
   its release point 10 s sooner puts bombs inside the lead that every other hull wastes.

### 16.7 Story → knob cheat sheet

| if the story is… | the knob that did it | what to change on our side |
|---|---|---|
| “the fleet glassed the planet instead of taking it” | population reaches 0 before the buildings | fewer/lighter anti-pop bombs, or a stop-short rule; buildings outlive pop on every preset so far |
| “the troops were thrown into an intact garrison” | `BombingLeadTurns` 25 s vs ~31 s to first bomb | shorten time-to-first-bomb (speed, range, approach), never the lead |
| “the fleet gave up after one wave” | `WaveNeverLanded` → `PlanetsThatRepelledAWave` | keep at least one troop alive on the ground (`TroopsLanded`) |
| “troops sat in orbit and never went down” | `PlanetDefensesStand` (orbital/homed ship) or 75 %-in-well | escort with warships; do not expect bombers to open it |
| “only one or two bombers showed up” | `GetBombers` = `fleetCount × MinBombers` (1–3) + bomb-second shortfall | more bays per hull so the shortfall is covered by fewer hulls |
| “the AI never bought my bomber at all” | 5 % bomb surface area, or the strength band in `PickFromCandidates` | hull surface share and total strength, not bomb count |
| “the fleet turned away before arriving” | `CanStayInFight` 0.75 share, `LostFightStrengthShare` 0.75, 120 s third-party hold | survivability and fleet strength, not payload |
| “the player could not land for five turns” | `InvasionBlockedNotEnoughWarmup` (player only) | none — wait, or fight the war longer |
| “the bombers died alone in orbit” | `OrbitWhileTroopsLand`/`RearShipsToCombat` skip `IsBomber`; `CanBeSentAtGroup` skips `Bombard` | no warship is ever assigned to a bomber — the hull must survive on its own, or arrive with the orbiting warships |

### 16.8 Caveats

- The harness drives `OrderBombardPlanet` + raw `Troop.TryLandTroop`; it does **not** execute
  `Fleet.EvaluateTask`, shuttle flight or `OrderShipsToInvade`'s per-ship loop. What is validated is the
  *timing and state* each gate sees, not the fleet object itself.
- `holdorbitals=1` reproduces `PlanetDefensesStand` (skip the landing while a live orbital exists); the
  orbital is a `Platform Base mk1-a` that nothing in the flight attacks, which is exactly the bomber-only
  case being measured.
- Landing troops directly bypasses `InvasionBlockedNotEnoughWarmup`, shuttles and `PlanetAssaultStrength`.
  The `CanInvadeNow` / 75 %-in-well gates are read from code, not flown.
- Run-to-run variance is a few per cent (§12.4/§15.4); the f1/f6/f7 arms are all “die”, so their ordering
  is not meaningful, only the 25→240 s step change is.

### 16.9 Escort: what actually covers the bombers and the troops

Short answer: **nothing is assigned to them.** There is no escort order, no formation slot tying a
warship to a bomber, and no path that sends a warship *with* a troop ship during an assault. What
covers them is position, one retaliation trigger, and one one-to-one `DoEscort` living in a different
routine.

**Bombers and troops are “rear ships”.** `SortIntoFlanks` (`Fleet.cs:405`) puts every ship whose
`RoleType != Warship` into `RearShips`. `bomber` is `WarSupport`, `carrier` is `WarSupport`, and
`troop`/`troopShip` are `Troop` (`ShipDesign.cs:298-309`) — so bombers, carriers and troop ships all
share `RearShips`, and only Screen/Center/Left/Right ever hold a true warship. (The
`RoleName.carrier` flank branch under the role-type test therefore never runs.)

| where | what it does to the rear |
|---|---|
| step 5, `EngageCombatToPlanet` (`:2736`) | orders Screen, Center, Left, Right only. Rear ships get **no order** and keep their gather/formation move, so the warships go in first |
| `EscortingToPlanet` (`:2722`) | the only tactic that names the rear: `InvasionTactics.Wait` — hold position — while the warships advance. Used on retarget (step 8) and in `DoClaimDefense` (`:878`) |
| step 3 (`:1105`) | `ShipsUnderAttackInAo(RearShips, target.Position, system.Radius)`: if a rear ship is targeted **anywhere in the target system**, the whole fleet `EngageCombatToPlanet`s at that ship's position and jumps to step 6. This is the escort reflex — it fires after the shooting starts |
| step 6, troops going in, `OrbitWhileTroopsLand` (`:2756`) | every ship that is not a single troop ship, not a bomber, not already landing and not in Bombard/Resupply/Flee orbits the target aggressively. Same well = the cover. Bombers are explicitly skipped |
| step 6, no troops, `RearShipsToCombat` (`:2771`) | rear ships that are neither troop ships nor bombers get `Screen` tactics (front rank). Carriers and armed support go forward; bombers and transports never |
| `OrderShipsToInvade(RearShips, …)` (`:2503`) | only rear ships are ordered to land, so only rear ships are in the landing list at all |
| `ShipsOffMission` (`:2433`) | uses `AllButRearShips`: a rear ship off station cannot hold the fleet at step 7 or trip `EndInvalidTask` |
| `SendAtGroup` (`:2407`) | the one literal `DoEscort`: warships left over after a cluster split are paired to `RearShips[j++]` — but only in `AttackEnemyStrengthClumpsInAO` (Hard+ with flanks enabled), and `CanBeSentAtGroup` excludes priority-ordered, in-combat, bombarding and landing ships |

**Consequences for a design**

1. **A bombing ship leaves the fleet the moment it starts bombing.** `StartBombing` sets a priority
   `Bombard`; `CanBeSentAtGroup` returns false for Bombard, so it can never be picked for cluster or
   escort duty, and `OrbitWhileTroopsLand` skips it. Nothing will be sent to protect it.
2. **The pull is role-blind, and bombing *is* orbiting.** `StartBombing` filters `HasBombs && supply >=
   Critical`, not role. A warship hull carrying a bomb bay is dragged into `Bombard` and stops being a
   warship for the fleet: not screened, not sent at clusters, not orbited. But `DoBombard`
   (`ShipAI.DoAction.cs:1160`) calls `Orbit.Orbit(planet)` and then `DropBombsAtGoal(goal, Orbit.InOrbit)`
   (`ShipAI.Combat.cs:990`), which returns immediately unless `InOrbit` is true — so the bombard goal
   orbits the planet and drops from orbit. There is no separate bombing run, and the drop has **no role
   check**: a bomb bay off cooldown plus `Ordinance > OrdinanceRequiredToFire` is the whole gate. A
   warship that keeps supply below the threshold is never picked by `StartBombing`, is not `IsBomber`,
   so `OrbitWhileTroopsLand` orbits it with the fleet and it drops nothing.
3. **The 5 % surface rule cuts both ways, and never applies to a warship hull.** A freighter-or-larger
   hull under 5 % bomb area is not `RoleName.bomber` (`RoleData.cs:68`), so `OrbitWhileTroopsLand` sends
   it to orbit and `RearShipsToCombat` treats it as a fighting ship, even though it can still bombard on
   its own order. The classification lives inside the `HullRole >= RoleName.freighter` branch
   (`RoleData.cs:57`), so a destroyer/cruiser/capital is **never** `RoleName.bomber` however many bomb
   bays it carries — it stays a `Warship`, sits in Screen/Center/flank, and is still picked by the
   role-blind `StartBombing`. Its turrets keep firing (`FireWeapons` runs whenever `BadGuysNear`), but
   it gets no fleet movement, cluster or orbit orders while it is in `Bombard`.
4. **The escort is ahead of the bombers, not beside them.** Warships enter at step 5, the first bomb
   lands ~31 s, troops are ordered in at 25 s. A bomber arriving early (`landat` short) meets no orbit
   and no warships; the only moment it has cover is when it arrives with the fleet and the warships
   settle into orbit.
5. **If the flight dies alone in orbit, there is no fleet knob for it.** Both rear-handling paths skip
   `IsBomber` by design, so the answer is on the hull (shields, PD, armour, time in the well) or in
   flying it with the fleet’s timing — not in asking the fleet to escort.

### 16.10 The escort flight: what four warships change — 2026-12-01 (UTC)

Harness gained `escort=<designs>`, which spawns warships and gives them
`OrderToOrbit(planet, clearOrders: true, MoveOrder.Aggressive)` — the same call
`OrbitWhileTroopsLand` makes. They carry no bombs, so they can only fight the planet’s launch-pad
ships and soak its fire. Same seed, same planet, same 8 × T4 and 12 troops at 25 s in both arms
(`combat-data/doc/e1.txt`, `e2.txt`).

| tag | force | defence ships t=25 → peak → end | bombers at 600 s | first / last bomb | outcome |
|---|---|---|---|---|---|
| e1 | 8 × `Sweeper mk4-a`, **no escort** | 10 → 27 → 27 | **7/8**, min hp 0.43, avg 0.80 | 30.7 s / 257.5 s | 2 296 bombs, glassed, 12/12 troops die, no capture |
| e2 | same + **4 × `Hades mk4`** in orbit | 3 → 17 → **0** | **8/8**, min hp 0.85, avg **1.00** | 30.7 s / **199.7 s** | 2 244 bombs, glassed ~58 s sooner, 12/12 troops die, no capture |

1. **The escort works, and only on what it can shoot.** The launch pads’ ships are gone by 60 s
   (27 → 0, peak 17 vs 27) and the bombers go from “one hull dead by 400 s, another at 43 %” to 8/8
   at full health from 300 s on. Average bomber health at 599 s: **0.80 → 1.00**.
2. **It changes nothing the planet report is about.** First bomb still **30.7 s**, still zero bombs
   inside the 25 s lead, troops still land at 25 s into 23 defenders and still all die, population
   still reaches 0, capture still false. The bombs arrive slightly *faster* (shield 731 vs 919 at
   120 s) because every bomber keeps shooting, so the colony dies ~58 s earlier — the last bomb is
   at 199.7 s instead of 257.5 s.
3. **The escort pays for itself in hulls, not in outcome.** 3/4 Hades survive; one dies between 240 s
   and 400 s and another ends at 39 % — planet weapons, not the launch pads, are what hurt them. The
   buildings end at 10 combat / 142 hp versus 10 / 132 without, i.e. the escort leaves the world
   slightly *less* wrecked only because it finishes the population sooner.
4. **Time-to-first-bomb is untouched.** 30.7 s in both arms, because it is hull geometry (run-in,
   weapon range), not who is shooting at the fleet. No amount of escort fits a bomb inside 25 s.
5. **So on `packed` an escort buys one bomber hull and zero planet outcome.** The bomber report’s real
   weakness is not “it dies to fighters” — with or without escort the bombs do the same work. It is
   “the troops are ordered in 5.7 s before the first bomb, and nothing but a shorter run-in fixes
   that”.

Caveats: this arm orbits the planet (`OrbitWhileTroopsLand`); it does **not** exercise
`EscortingToPlanet`’s `Wait`, the step-3 rear-ship retaliation, or `SendAtGroup`’s `DoEscort` pairing.
The only mobile threat is the planet’s own launch pads — no enemy fleet, so the escort’s anti-ship value
is measured against corvettes and frigates only. The orbital gate is not in these two arms; see §16.6
item 3 for why a bomber force alone cannot open it.

### 16.11 Where the 30.7 s goes: is it cruise speed? — 2026-12-01 (UTC)

The harness now samples each attacker’s `speed`, `velocityMax` and `distance` to the planet centre, so
the approach can be broken down (`combat-data/doc/e3.txt`, `e4.txt`, 60 s arms).

| hull | `VelocityMax` | cruise | first bomb | mean distance closed/s |
|---|---:|---:|---:|---:|
| `Sweeper mk4-a` (T4) | **172.7** | ~165 | **30.67 s** | 202 (one 1 756-unit jump, rest ~165, dips to ~145) |
| `Sweeper mk3-a` (T3) | **174.4** | ~165 | **36.6 s** | 196 |

1. **The clock is mostly STL travel, not the bombs.** Bombs launch at 1 350 u/s (`Bomb.cs:134`) and
   slow ×0.65 once inside 1 000 of the surface (`Bomb.cs:168`), so the fall from the orbit radius is
   **2–3 s** of the 30.7. The rest is the ship closing ~6 400 units from the spawn point, with one short
   warp micro-jump (~1 750 units in one second around t = 3–4) and ~25 s at cruise.
2. **There is a hard ceiling of 300.** `OrbitPlan` clamps the terminal approach to
   `precisionSpeed = Math.Min(OrbitalSpeedLimit = 300, 0.95 × VelocityMax)`, and the orbit radius is
   `min(planet.Radius × 2 + ship.Radius × (1 if the planet can shoot back else 4), WarpExitDistance = 7 500)`.
   A hull faster than ~316 gets nothing extra in the phase that matters.
3. **But top speed is not the whole story.** T3 and T4 have the same ceiling (174.4 vs 172.7) and still
   differ by 5.9 s. Thrust, turn rate and how the ship settles onto the orbit arc are in that gap —
   the T4 trace drops to ~145 u/s for ten seconds while it turns onto the circle.
4. **What a faster hull is worth:** cruise is ~25 of the 30.7 s, so holding 300 instead of 165 shortens
   that leg to ~14 s and puts the first bomb near **20 s** — finally inside the 25 s lead. Speed alone,
   without thrust to hold it through the turn, gets maybe half of that.
5. **Design targets:** max speed ≈ 300 is the point of the curve (above ~316 wasted); thrust and turn
   matter as much as top speed because the ship must round onto the orbit before `DoBombard` will drop
   anything (`Orbit.InOrbit`); and the drop radius is planet geometry, not something the hull can
   shorten, so the last 2–3 s are fixed by the bomb, not the ship.

### 16.12 A faster bomber: `Sweeper mk4-f`, first bomb at 22.7 s — 2026-12-01 (UTC)

The one-module test: `Sweeper mk4-a` with **one of its two `WarpEngine_3x3` swapped for a second
`CapEngines`** (both 3×3, both 168 000 STL thrust vs 0 for the warp engine). Same 122 modules, same
grid; only `6,22;17;3,3` → `6,22;19;3,3`. File
`game/Content/ShipDesigns/Human/Military/Sweeper mk4-f.design` (`check` spec `doc/e5check.txt`).

| | `mk4-a` | `mk4-f` |
|---|---:|---:|
| check `stl` (ceiling) | 172.7 | **246.1** |
| check `ftl` | 42 122 | 21 446 |
| mass / power coverage | 2 300 / 87 % SHORT | 2 297 / 87 % SHORT |
| check issues | 3, worst Critical | 3, worst Critical (`LowWarpTime`) |
| cruise in flight | ~165 | ~234 |
| **first bomb** | 30.67 s | **22.68 s** |
| bombs before 25 s | 0 | **7** |
| bombs in the first 60 s | 341 | 452 |

1. **+42 % ceiling bought −8.0 s.** That is more than the linear share of the closing leg, because the
   faster hull also spends less time in the turn-and-settle phase. Extrapolating the same curve, a hull
   at the 300 clamp lands its first bomb near 20 s — the only hull change that fits the 25 s lead.
2. **The troops do not care (e6).** Same 12 troops at 25 s: 6 alive at t = 30 (5 without the fast hull),
   2 at t = 40 (3), all dead by t = 50 in both arms. The seven bombs before 25 s take the shield from
   1 900 to 1 894 — nothing the 23 defenders feel.
3. **The cost is strategic.** FTL drops from 42 122 to 21 446 and the check flips to `LowWarpTime`
   Critical: this is a run-in hull, not a fleet-of-the-line one. A live doctrine would want the speed
   without losing half its warp, i.e. find the thrust in the reactor/armour budget instead of the
   warp drive.

### 16.13 The fleet’s approach: the order exists, the bomber is not in it

The owner’s pointer was right: the wanted and mandatory approach is all in `Fleet` and `ShipAI`.

- **The mandatory target is the planet, not the well edge.** Step 5 computes
  `resetPos = task.AO.OffsetTowards(AveragePosition(), TargetPlanet.Radius)` and calls
  `EngageCombatToPlanet(resetPos, Aggressive)` (`Fleet.cs:1150`). `FleetMoveStatus(GravityWellRadius,
  combatOffset)` is only the “assembled” test that flips to step 6, not where the ships are sent.
- **`EngageCombatToPlanet` (`:2736`) addresses Screen, Center, Left and Right only.** `RearShips` —
  bombers, carriers, troop ships — get no order at step 5, and the only order they ever get
  (`EscortingToPlanet`, `:2722`) is `InvasionTactics.Wait`. That is the whole “escort” (§16.9).
- **Bombing starts from wherever the rear ships are.** `StartBombing` runs inside
  `StatusOfPlanetAssault`, which is step 6; step 6 is entered when **any** ship is inside the well
  (`ReadyToInvade`, `:2450`), normally a warship that was just sent to `planet.Radius`. The bombers’
  `Bombard` is issued while they are still on the last fleet move, whose gather point
  (`GatherAtAO(..., distanceFromAO: system.Radius * 2)`, steps 2–3) can be far outside the system.
- **Movement terms.** Formation moves warp to `FormationWarpExitDistance = 7 500` short of the slot
  (`ShipAI.Movement.cs:272`) and `MakeFinalApproach` stops within 75 units of
  `Fleet.GetFinalPos(ship)`; the per-ship slot is `FleetDataNode.RelativeFleetOffset` (the wanted
  position, a few hundred units at most), the fleet’s `FinalPosition`/`FinalDirection` are the
  mandatory move, and `SetOrdersRadius(Ships, 5000)` (`:1102`, `:1120`) is a mandatory *engage* radius,
  not a move.
- **Measured, same T4 hull, spawn distance only changed** (`doc/e7..e9`, 240 s, no troops):

| spawn from planet centre | first bomb |
|---|---:|
| 6 000 | **4.72 s** |
| 9 300 (default) | 30.67 s |
| 12 000 | 34.8 s |
| 30 000 | 35.4 s |

So the run-in **saturates at ~35 s** beyond the warp-exit band (30 000 costs 0.6 s more than 12 000 —
warp makes the extra distance nearly free) and **collapses only inside the well** (4.7 s at 6 000).
The 25 s lead is not reachable by shortening the cruise; it is reachable by starting inside the well,
which is exactly the order the fleet gives its warships and withholds from its bombers.

**Conclusion for the story:** the fleet already computes the approach that would put the bomber in
range (`resetPos` at `planet.Radius`); it just never gives it to a rear ship, and the one time it does
speak to the rear it says `Wait`. Nothing on our side changes that. What our side controls is the
terminal speed (172.7 → 246 gives 30.7 → 22.7 s; the 300 clamp gives ~20 s) and arriving with the
fleet’s warships before `StartBombing` fires — a timing story, not a hull parameter.

---

## 17. Cross-mod check: the payload is stock, and so are the walls — 2026-12-01 (UTC)

The Star Trek Shattered Alliance install ships `game/Content/Weapons/Bombs/NuclearBomb.xml` identical
to this checkout (the diff is line endings only), so a total-conversion mod that keeps
`UseVanillaWeapons` changes the hulls, not the bomb. One arm through the same `planet` verb - a mod
design with 8 bays and 208 ordnance, its fleet's battleship and 2 frigates in `escort=`, `packed`,
`seed=41600`, 600 s - reproduced §10 and §13 without changing a rule:

| arm | bombs | aimed | shield | building hp | population |
|---|---:|---:|---|---:|---:|
| `packed`, `shield=100` | 48, all in 5.6-37.0 s | 0 | floor 58, +1 per 5 s, full at 245 s | 218 -> 218 | 2.16 -> 2.16 B |
| shield buildings removed | 61 | 32 (52 %) | 0 | 143 -> 139 at 24 s, back to 143 at 145 s | 2.16 -> 1.25 B |

1. **100 shield points is already a siege.** 48 bombs are 48 hard damage against 12 shield a minute
   of recharge, so even that small shield never emptied - the `def-packed-16` result
   (1 107-1 515 bombs, floor 405, ends 1 900) in miniature. No hull in either corpus changes the
   arithmetic.
2. **Buildings heal, population does not.** `RepairBuildings(1)` runs every turn behind
   `CanRepairOrHeal`'s `RollDice(100 - intensity)`, and `canRepair` sampled True on roughly one turn
   in five, so 4 hp of ground damage was whole again in two minutes even at intensity 74-99. The
   0.91 B dead never came back. That is the mechanical reason the glass route can only ever work on
   population.
3. **So `packed`'s numbers are content, not hull.** Any mod that keeps the vanilla bomb tree inherits
   the wall; delivery is what a hull changes, and §13.4 and §16.12 already price that.

---

## 18. Bombs on the line: a battleship with a "few bays" — 2026-12-02 (UTC)

The owner's question: warships can carry a few bombs and will assist, so what does a spin-off
battleship with a small bomb fit actually deliver — and if there are enough of them, is a bomber
hull needed at all? Flown in the STSA install (same `planet` verb, same rules), one arm per spec,
`packed`, seed 41600, launchers off (`money=0;dock=0`), 600 s.

### 18.1 The hull

`LLM-C9 Warblood Bombardier mk1` — the line's `LLM-C9 Warblood Rampage mk1` battleship with
**4 × `NuclearBombBay2x2` and 2 × `OrdnanceLocker`** added to its port wing band, nothing removed.
Compiled from `specs/layouts/LLM-C9 Warblood Bombardier mk1.layout` (0 errors, 710 modules, fill
100 %, rung unchanged at 11,280; the 24 cells were organic-crystal filler).

| fit | cells | share of 1,124 | cost | role |
|---|---:|---:|---:|---|
| 4 bays (16 cells) + 2 lockers (8) | 24 | 2.1 % | 22 credits | **battleship** — bomb surface 1.4 %, under `RoleData`'s 5 % line |

So it is deliberately *not* a bomber: `Role` stays `battleship`, the fleet keeps it in a flank, and
the bombs work only because `StartBombing` filters `HasBombs` and not the role (§1, §16.9).

**The magazine is the whole finding.** A C9's `OrdinanceMax` is **7,076**, and it is not the two
lockers (260) — it is the ship's own weapons: 2 `Kling_HeavyPhotonTorpedoMk2` × 500 + 4
`Kling_TriTorpedoMk1` × 1 000 + 4 `auto_turets_mk4` × 450 + 260 lockers + 16 base. Every module's
`OrdinanceCapacity` is summed into one ship pool (`ShipDesign_Stats.baseOrdnanceMax`), and
`DropBombsAtGoal` spends from that same pool. **A torpedo battleship already carries 27× a
bomber's whole locker load before a single bay is fitted**; the bays just start drawing on it.

### 18.2 The flights

| arm | hulls | bays | bombs | first/last | shield @30/60/120/180/240/300 s | end | survivors |
|---|---|---:|---:|---|---|---|---|
| `base1` | 1 × Rampage (no fit) | 0 | **0** | — | 1900 / 1900 / 1900 / 1900 / 1900 / 1900 | 1 900, 12 bldgs 218 hp, 23 troops | 1/1 at 75 % |
| `bb1` | 1 × Bombardier | 4 | 54 | 14.0 / 148.4 s | 1885 / 1868 / 1872 / 1880 / 1892 / 1900 | 1 900 | **0/1** (dead) |
| `bb8` | 8 × Bombardier | 32 | **2 091** (1 955 shield) | 14.0 / 291.9 s | 1840 / 1618 / 1165 / 708 / 250 / **0** | shield 0, pop 0, 12 bldgs 173 hp, **wiped 290 s** | **8/8 at 100 %** |
| `d7x4` | 4 × `LLM-D7 Bomber mk1` | 32 | 389 | **5.6** / 80.2 s | 1843 / 1647 / 1534 / 1546 / 1558 / 1570 | 1 900 | **0/4** (4–23 % at death) |
| `bb8ns` | 8 × Bombardier, shield buildings stripped | 32 | 985 (853 aimed) | 14.1 / 156.6 s | 0 throughout | 9 → 4 buildings, 143 → 55 hp, free tiles 26 → **32**, pop 0, wiped 44 s | 8/8 at 100 % |

`base1` is the control that matters: the same battleship hull with no bays fires **zero** bombs and
the shield never moves. Every bomb in the other arms came from the fit.

### 18.3 What it says

1. **Equal bays, five times the delivery.** 32 bays as 8 battleships delivered **2 091** bombs and
   wiped `packed`; 32 bays as 4 dedicated D7 bombers delivered **389** and were all dead by 80 s.
   The vanilla corpus says the same thing from the other end (§13.3): 32 bays as 4 Neutron Mk2 =
   652 bombs, as 16 Maggots = 254. **The bay count is the payload; the hull decides how much of it
   is ever fired.**
2. **It is not "a few bombs help a little". It replaces the bomber wing.** 8 hulls × 4 bays matched
   the 32-hull/256-bay Neutron strike that wiped `packed` in §11.3 (2 295 bombs at 87 s), with a
   quarter of the bays and no losses. The shield goes 1 900 → 0 over ~290 s, and the delivery is
   sustained, not one volley: 292 bombs in the first minute, 465 in the second, 939 between 120 and
   240 s, 395 after 240 s.
3. **The lockers are nearly pointless on a torpedo hull, and essential on a clean one.** The fit's
   two lockers add 260 of 7 076 ordnance (3.7 %); the 2 091 bombs cost 4 182 ordnance, 7.4 % of the
   eight ships' pool, and each ship ended at 6 516/7 076. A hull without torpedo tubes (a pure gun
   battleship) has no such pool and would need lockers proper. **Check `OrdinanceMax` before pricing
   a bomb fit: on a torpedo ship the magazine is already paid for.**
4. **One battleship's fit is worse than nothing.** `bb1` fired 54 bombs (shield 1 900 → 1 868 and
   back) and died; the unarmed control survived at 75 %. The `Bombard` order takes the ship off the
   line and parks it in orbit alone (§16.9 item 1), which is where `packed`'s long-range buildings
   want it. **The fit is a squadron weapon — below ~8 hulls it converts a battleship into a target.**
5. **Bombs still cannot open a colony.** The shield is the wall, and even 2 091 bombs only reached
   the surface after it hit 0 at ~290 s. `bb8ns` (no shield buildings) is the surface case: 853
   aimed hits took 4 buildings off the map, freed 6 landing tiles, and killed the population — the
   same "buildings outlive pop" result as §11.3, with battleship guns adding to the same 143 → 55 hp
   of building damage.
6. **It does not solve the timing problem.** First bomb 14.0 s for the battleship against 5.6 s for
   the D7 — the 25 s landing lead (§16.6) is a bomber/approach question, not a bay question. A bomb
   fit on a slow capital arrives later than the bombers it replaces.

### 18.4 Design rules this adds

- **On a line hull with torpedo tubes, price a bomb fit before you price a bomber.** 4 bays + 2
  lockers is 22 credits and 2.1 % of the hull, keeps the `battleship` role, and inherits a
  7 000-point magazine. The bays are the cheapest payload in either corpus.
- **8 hulls, not 1.** A bomb fit below squadron strength pulls its ship out of the line to die
  alone; the delivery curve is flat at 1 hull and jumps at 8.
- **The fit costs armour, not guns.** 24 cells of organic crystal (~391k hp on a 6–8M hull) is the
  price; the battery is untouched, and the ship keeps firing while it bombards.
- **Do not expect a bomber's timing.** It arrives ~8 s later and cannot be the hull that lands
  bombs inside `BombingLeadTurns`.

### 18.5 Caveats

- The harness puts every attacker on `OrderBombardPlanet`; a real fleet decides that in step 6
  (`StartBombing`) and a `Bombard` ship is excluded from cluster/escort/orbit orders while it runs
  (§16.9). What is measured is the payload, not the fleet's willingness to spend 8 battleships on it.
- No empire AI, launchers off, one arm per spec (§12.4). `popEnd` in the non-wiped arms (3.15 → 2.16)
  is `popMax` clamping, not bombing.
- `bb1`'s last sample is a dead hull, so its ordnance/health are that sample, not an end state.
- Specs: `~/Code/STSA-Ship/specs/bbombs-*.txt`; data `/tmp/stsa-bbombs/`; design and layout in
  `~/Code/STSA-Ship/{designs,specs/layouts}`.

---

## 19. The defence-tech gate: the research that ends the bomber — 2026-12-02 (UTC)

The owner's question: the planet's defensive buildings sit on the tech *time* scale, so at which
point does the defender's research make bombers stop being useful? Flown as a ladder, once in the
vanilla checkout and once in the STSA install, with **the same planet at every tier and each
universe's own 8-bay bomber**: 4 hulls = 32 bays as the base arm, 8 = 64 and 16 = 128 at the two
top tiers. `bare` preset plus `buildings=`, `level=4;habitable=28;troops=23;money=0;dock=0`,
`seed=41700`, 600 s, one arm per spec. Both data sets are `/tmp/tech-{vanilla,stsa}`; the `t3` arm
was flown twice in each and repeated exactly.

### 19.1 The ladder (legality: only buildings the tech has unlocked)

| tier | reach | buildings added | shield |
|---|---:|---|---:|
| `t0` | 0 | none | 0 |
| `t1` | 150 `Military` | Bunker, Military Outpost | 0 |
| `t2` | 650 `PlanetaryDefenseI` | Gun Emplacement, Colony Shield | 300 |
| `t3` | 1 650 `PlanetaryDefenseII` | Heavy Autocannon, Planetary Shield | 900 |
| `t4` | 3 850 `PlanetaryDefenseIII` | Planet Fortification, System Defence Torpedo, Cloud Peak | 1 900 |

### 19.2 Vanilla — `Neutron Bomber Mk2` (338 ordnance = 169 bombs a hull)

| arm | bays | shield | bombs (shield) | first/last | min shield (@s) | outcome |
|---|---:|---:|---:|---|---:|---|
| t0 | 32 | 0 | 362 | 28.9 / 86.7 | - | **wiped 56 s**, 23 troops gone |
| t1 | 32 | 0 | 422 | 28.9 / 94.5 | - | **wiped 54 s**, 2 buildings 55 → 46 hp |
| t2 | 32 | 300 | 461 (311) | 28.9 / 98.7 | 0 @ 79 | **wiped 97 s**, 1 building destroyed |
| t3 | 32 | 900 | 660 (660) | 28.9 / 138.4 | **262 @ 139**, ends 900 | 0 aimed, 0/4 alive, magazines dry |
| t3 ×2 | 64 | 900 | 1 208 (918) | 28.9 / 131.6 | 0 @ 105 | **wiped 116 s**, 8/8 alive |
| t3 ×4 | 128 | 900 | 1 091 (910) | 28.9 / 82.2 | 0 @ 76 | **wiped 80 s**, 13/16 alive |
| t4 | 32 | 1 900 | 8 (8) | 42.5 / 42.7 | 1 892 @ 43 | 0/4 alive, dead at 17 s |
| t4 ×2 | 64 | 1 900 | 134 (134) | 42.5 / 79.1 | 1 774 @ 79 | 0/8 alive |
| t4 ×4 | 128 | 1 900 | 959 (959) | 39.0 / 118.9 | 957 @ 119 | 0/16 alive |

### 19.3 STSA — `LLM-D7 Bomber mk1` (208 ordnance = 104 bombs a hull)

| arm | bays | shield | bombs (shield) | first/last | min shield (@s) | outcome |
|---|---:|---:|---:|---|---:|---|
| t0 | 32 | 0 | 382 | 5.7 / 77.5 | - | **wiped 35 s** |
| t1 | 32 | 0 | 373 | 5.7 / 77.5 | - | **wiped 34 s** |
| t2 | 32 | 300 | 392 (311) | 5.6 / 77.4 | 0 @ 59 | shield down; **not wiped**, pop 3.33 → 1.14 B, troops 23 → 0, 1 building destroyed, 4/4 alive and dry |
| t3 | 32 | 900 | 407 (407) | 5.6 / 77.3 | **507 @ 78**, ends 612 | 0 aimed |
| t3 ×2 | 64 | 900 | 808 (808) | 5.6 / 78.5 | 106 @ 79, ends 211 | still no ground damage |
| t3 ×4 | 128 | 900 | 1 097 (910) | 5.6 / 57.6 | 0 @ 51 | **wiped 56 s**, 16/16 alive |
| t4 | 32 | 1 900 | 393 (393) | 5.6 / 77.5 | 1 521 @ 78 | 0/4 alive (dead by 145 s) |
| t4 ×2 | 64 | 1 900 | 799 (799) | 5.6 / 78.4 | 1 115 @ 79 | 0/8 alive |
| t4 ×4 | 128 | 1 900 | 1 593 (1 593) | 5.6 / 82.8 | 322 @ 83, ends 426 | 16/16 alive, magazines empty |

### 19.4 The law this settles

1. **The crossover is `PlanetaryDefenseII`, reach 1 650.** Below it a 32-bay wing still kills the
   colony (PD 0 and `Military`: wiped in 34–56 s; PD I: shield broken, vanilla wiped at 97 s). At it,
   the same wing cannot put a single bomb on the ground: 900 shield is 2.2× its whole magazine, and
   it ends at 262 (vanilla) / 612 (STSA). Above it the wing is not a siege unit at all.
2. **The arithmetic is supply vs `shieldMax + 0.2 × seconds`.** One bomb is one shield point
   (`BombHardDamage 1`) and the planet recharges 1 per 5 s under threat. Requirement: PD I 300 +
   0.2×70 ≈ 314 against 676 (vanilla) / 416 (STSA) carried; PD II 900 + 0.2×110 ≈ 922 against the
   same, which is exactly the 262 / 507 floor measured. The wing's supply is `bays × 169` or
   `bays × 104`; the tech raises the requirement, never the supply.
3. **So the bay count a world costs multiplies with its tech.** PD II needs ~6 Neutron hulls or
   ~9 D7 hulls; PD III needs ~12 / ~19 on paper — and the 128-bay vanilla arm failed anyway because
   **the wing died before it could spend the supply** (0/16 alive), while the 128-bay STSA arm lived
   (16/16) and missed the break by 322 points. Attrition replaces arithmetic as the limit at PD III.
4. **The long-range buildings are the PD III kill, not the 1 900 shield.** At `t4` the vanilla wing
   lands 8 bombs and is dead at 17 s; §11.3 found the same with System Defence Torpedo and Cloud
   Peak alone. Strip those two and a PD III world is still a 1 900-point shield, which is the
   supply problem above.
5. **The two universes agree on the wall and differ on the wing.** Same buildings, same tech costs
   (the 7 military XMLs are byte-identical in both installs), same regen: the ladder is a property
   of the rules, not of STSA. The mod-specific part is the hull: the D7 carries 104 bombs against
   the stock bomber's 169 (so the bay crossover moves 6 → 9 hulls) but reaches the target at 5.6 s
   against 28.9 s and survives PD III at 128 bays where the Neutron wing is wiped.
6. **Timing is a tech too.** The stock bomber's first bomb at 28.9 s is outside the 25 s
   `BombingLeadTurns` window; the D7's 5.6 s is inside it. A defender that has only reached PD I can
   still be killed by a wing that lands inside the lead; at PD II no arrival time helps.

**Design rule:** treat 1 650 defence reach as the bomber's expiry. A bomber rung is worth buying
while the target's reach is under it, or when the fleet is fielding 128+ bays against a PD III
world as a shield-stripping wave rather than a siege. Do not plan a 32-bay wing against PD II+.

### 19.5 Bombs on the line at PD II

The follow-up: if the wing cannot carry the bill at PD II, does a hull that survives?
`specs/bb-shield-{2,4,8}.txt` in `~/Code/STSA-Ship`, same PD II planet and seed.

| arm | hulls | bays | bombs (shield) | shield 0 at | outcome |
|---|---:|---:|---:|---:|---|
| 2 × Bombardier | 2 | 8 | 1 120 (1 017) | 543 s | not wiped; pop 3.33 → 0.76 B, troops 0 |
| 4 × Bombardier | 4 | 16 | 1 107 (958) | 263 s | **wiped 302 s**, 4/4 alive |
| 8 × Bombardier | 8 | 32 | 1 090 (930) | 141 s | **wiped 162 s**, 8/8 alive |
| 4 × D7 bomber | 4 | 32 | 407 | never | floor 507, no ground hits |

- Delivery is the bay **rate**, not the magazine: 1.9 / 3.8 / 7.3 bombs a second at 8 / 16 / 32
  bays, and every C9 ended at ~6 500 of 7 076 ordnance. 16 battleship bays wipe the world 32
  bomber bays cannot touch; 8 bays break its shield.
- **Answer:** yes, bombs belong on mainline hulls - but the requirement is *surviving bays*, and
  the fit is 4 hulls at PD II, 8 at PD III, not a token bay per ship.

## 20. Bombs on a line hull, and what the order costs — 2026-12-02 (UTC)

Two questions after §19.5: vanilla's own answer to "bombs on mainline ships", and what `Bombard`
costs the line when the fitted hull is in a fleet fight.

### 20.1 The hull

Vanilla has exactly one bomb module, `NuclearBombBay2x2` (Tactical Nuclear Bomb Bay, 4 internal, 2×2,
`ModuleType=Bomb`); the magazine is `OrdnanceLocker` (130) and `OrdnanceLockerSmall` (22), 2 ordnance
a bomb. 143 designs carry a bay; the ones with a real siege magazine:

| design | hull | role | bays | ordnance | bombs | a bay |
|---|---|---|---:|---:|---:|---:|
| `Alliance-Class Mk Ia Hvy Assault` | Terran/Battleship | bomber | 10 | 3 411 | ~1 700 | 170 |
| `Hiver Invader mk1-a` | Opteris/Hiver | troopShip | 12 | 1 836 | 918 | 77 |
| `Acolyte bomber mk1-a` | Ralyeh/Acolyte | bomber | 8 | 1 786 | 893 | 112 |
| `DevilSpore mk1-c` | Pollops/Corpse Flower | bomber | 14 | 616 | 308 | 22 |

Bays and lockers are separate choices: `DevilSpore` has the most bays in the game and a fifth of the
bombs a hull, so it is a burst, not a siege. `Alliance-Class` is the mainline pick - a battleship
hull, a bomber role, 1 700 bombs and 10 launch tubes.

### 20.2 PD II, one planet, three arms

`combat-data/bb-shield-{1,2,4}.txt`, `bare` +
`level=4;habitable=28;troops=23;pop=4000;money=0;dock=0;seed=41700;buildings=` the six PD II
buildings, 600 s:

| arm | hulls | bays | bombs (shield) | first bomb | shield 0 | outcome |
|---|---:|---:|---:|---:|---:|---|
| `vb1` | 1 | 10 | 258 (258) | 90.6 s | never | **destroyed 191 s**, 0 ground hits |
| `vb2` | 2 | 20 | 1 102 (953) | 90.1 s | 283 s | **wiped 355 s**, 55 % / 73 % |
| `vb4` | 4 | 40 | 1 273 (923) | 84.9 s | 182 s | **wiped 198 s**, 4/4 at 100 % |

Against 4 × `Neutron Bomber Mk2` (32 bays): 660 bombs, floor 262, nothing on the ground. **20
battleship bays did what 32 bomber bays could not**, which is the same result the STSA C9 gave
(§19.5) - the constraint is surviving bays, not the flag on the hull.

### 20.3 The cost to the line

Same 4 × `Alliance-Class`, same seed (12345), 180 s, one line per file, against a requisitioned
3-ship `LLM M10R Hellstorm PD4` fleet on a `bare` planet (`bb-line-orbit.txt` /
`bb-line-bombard.txt`):

| arm | our ships | cruisers killed | our damage | planet | fleet step |
|---|---|---|---|---|---|
| `escort=` (orbit, fight) | 4/4 | **3/3** | none, all 100 % | untouched | 0 (fleet wiped) |
| attacker slot (`Bombard`) | 4/4 | 1/3 | two ships at 89 % / 75 % | **wiped 116 s** | 2 |

- **The order does not disarm the ship.** Bombers stay in `Combat`, fire back and are shot at; they
  hold the bomb orbit rather than chase, so they lose the space fight they would otherwise win.
- **The price is the space line**: two thirds of the kills and all of the damage taken, in exchange
  for the planet. The hulls are not the loss here - the fleet action is.
- Fit two hulls at PD II and three or four at PD III; leave the rest of the line gun-fit.

## 21. Which class carries the bill: gunship, frigate, cruiser, battleship - 2026-12-02 (UTC)

A bomb is one shield point and the colony recharges 1 per 5 s, so PD II needs ~950 bombs. The class
question is how many hulls that is, and the answer is set by **bombs a hull**.

Vanilla stock bomb designs, one per class:

| class (hull) | design | bays | bombs a hull |
|---|---|---:|---:|
| gunship / corvette (Remnant/XenoGunship, 6x16) | `Light Ancient Bomber` | 2 | 26 |
| frigate (Terran/HeavyGunboat, 6x18) | `Hellmaker mk1-a` | 6 | 90 |
| cruiser (Terran/LightCruiser, 20x28) | `Sweeper mk1-a` | 7 | 264 |
| battleship (Terran/Battleship, 26x48) | `Alliance-Class Mk Ia Hvy Assault` | 10 | 1 705 |

`bare` + the six PD II buildings, `seed=41700`, 600 s, one arm per file (`combat-data/bb-class-*.txt`):

| arm | hulls | bombs | shield floor | outcome | alive | first bomb |
|---|---:|---:|---:|---|---:|---:|
| `vgs24` / `vgs36` / `vgs48` | 24 / 36 / 48 | 525 / 827 / 1 063 | 388 / 86 / 0 | fail / fail / **wiped 94 s** | 21/24, 20/36, 37/48 | 35 / 35 / 34 s |
| `vfr14` / `vfr15` / `vfr16` / `vfr18` | 14 / 15 / 16 / 18 | 818 / 885 / 953 / 1 156 | 97 / 30 / 0 / 0 | fail / fail / shield only (pop 1.80) / **wiped 116 s** | 6/14, 10/15, 11/16, 13/18 | 45 s |
| `vcr4` / `vcr5` / `vcr6` / `vcr8` | 4 / 5 / 6 / 8 | 873 / 1 064 / 1 082 / 1 091 | 58 / 0 / 0 / 0 | fail / **wiped 174 s** / **wiped 152 s** / **wiped 118 s** | 1/4, 5/5, 6/6, 7/8 | 23 s |

- **The crossover is 48 / 18 / 5 / 2 hulls** for gunship / frigate / cruiser / battleship - tracking
  `950 / bombs a hull` plus attrition. **Cruisers are the first class where a line-sized formation
  pays**: 5 hulls, all alive, planet dead at 174 s. Two battleships still do it faster per hull (355 s
  at 2 hulls) but arrive 60 s later.
- **Below cruiser the magazine is the wall.** Bays are almost flat up the ladder (2 / 6 / 7 / 10)
  while capacity is not (26 / 90 / 264 / 1 705). You do not buy a better bomber going up a class,
  you buy a bigger magazine - which is the same conclusion §20 reached from the battleship side.
- **Small hulls die first**: 14 frigates end 6/14 and deliver 818 of 1 260, so the paper bill and the
  delivered bill diverge; the cruiser wing ends 5/5.
- **Caveat:** stock designs only, and vanilla ships no corvette/frigate *mainline* bomb hull. The
  magazine is a design choice - a HeavyGunboat packed with lockers instead of guns would move the
  ladder - so read these as "what the stock roster buys", not a hull-volume limit.


## 22. The hand-built magazine, the cruiser line cost, and PD III - 2026-12-02 (UTC)

Three follow-ups to §20-21: whether the class ladder is a stock-roster artifact or a hull-volume
limit, what the 5-cruiser fit costs in a fleet fight, and whether any class crosses at PD III.
Specs `combat-data/round3-*.txt`, data `/tmp/round3{,b,c,d,e}-out/`, design
`game/Content/ShipDesigns/Prototypes/LLM Locker Frigate L1.design` (built by hand, not picked
from the roster).

### 22.1 The magazine is a roster artifact; the crossover is not

A `Terran/HeavyGunboat` (6x18, 108 cells) was built to the other extreme of the same hull: **10
Tactical Nuclear Bomb Bays** (rows 0-9, two a band), **26 `OrdnanceLocker`** and two `HVVulcanCannon`
for the approach, on a conduit spine up column 2 into the stock Hellmaker reactor block. Result:
**3 422 ordnance = 1 711 bombs a hull**, 114 % completion, 648 s of ammo at 238 % power. The stock
`Hellmaker mk1-a` on the same hull carries **90**.

| arm | hulls | bays | bombs (shield) | first bomb | shield 0 | outcome |
|---|---:|---:|---:|---:|---:|---|
| `lk1` | 1 | 10 | **0** | - | never | flees at 13 s, destroyed 37 s |
| `lk8` | 8 | 80 | 364 | 71.9 s | never | 0/8 alive |
| `lk12` | 12 | 120 | 919 | 68.5 s | never | 9/12 alive, 39 895 of 41 064 ordnance left |
| `lk16` | 16 | 160 | **1 077** | 69.1 s | 116 s | **wiped 132.9 s**, 10/16 alive, 143 aimed |
| `lkctl` (2 x Alliance) | 2 | 20 | 1 093 | 90.1 s | 281 s | **wiped 334.7 s** |

- **The magazine was never the hull.** 1 711 bombs fits in a frigate: 26 cells of locker and 40 of
  bay, leaving 42 for cockpit, reactor, conduit, engines and two guns. The stock 90 is a roster
  choice (6 bays, 4 small lockers, 67 modules of armour and gun), not a volume limit.
- **It buys almost nothing.** The crossover moves 18 -> **16 hulls**, not 18 -> 2. Twelve hulls
  carrying 20 532 bombs between them delivered 919 of them, because each hull is a 10-bay launcher
  (about 1.5 bombs a second for the wing that engages) and the wing spends the run in and out of
  `Flee`. The constraint that survives is **surviving bays x launch rate**, exactly what §19.5 and
  §20 found from the battleship side.
- **A zero-weapon hull cannot bomb at all.** The first build (all lockers, no guns) closed to 5 400
  and was ordered off: `ShipAI.Combat` flees any ship with `Weapons.Count == 0`. Two Vulcans are
  enough to keep it in the fight - they are part of the design's cost, not decoration.
- **Custom hulls pay for their own approach.** First bomb at 68-72 s against the stock frigate's
  45 s: the locker hull has no armour to absorb the approach and spends the first minute fleeing
  and re-approaching.

### 22.2 What five cruisers cost the line

The §20.3 fight rerun with the cruiser fit instead of the battleship one: 5 x `Sweeper mk1-a`
against 4 x `LLM M10R Hellstorm PD4` defending fleet on a `bare` planet, seed 12345, 180 s.

| arm | our ships | defenders killed | our damage | planet |
|---|---|---|---|---|
| `lo3` (`escort=`, orbit fight) | 5/5 | **1/4** (fleet hp 3.00 -> 2.66) | none | untouched, pop 1.00 -> 1.06 |
| `lb3` (attacker slot, `Bombard`) | 5/5 | **1/4** | none | **wiped 64.5 s** |

- **On this wing the order costs nothing.** The same kill, no damage and a dead planet in 64.5 s -
  half the 116 s the 4-battleship fit needed, and the battleship wing took 55 % / 73 % hull damage
  for its one kill.
- **Caveat: it is not the same fight.** Five attackers against four defenders is a winning
  engagement; §20.3 was four against four. Read the pair as "the order does not disarm the wing",
  not as "bombing is free" - the kill, the damage and the planet all come from the same hulls being
  in the fight either way.

### 22.3 PD III: no stock class crosses

The PD III world (1 900 shield, plus `Planet Fortification`, `System Defence Torpedo` and
`Cloud Peak`), `seed=41700`, 600 s, the same three class leaders as §21:

| arm | hulls | bays | bombs | shield floor | alive at end |
|---|---:|---:|---:|---:|---:|
| `p3cr5` / `p3cr8` / `p3cr12` | 5 / 8 / 12 | 35 / 56 / 84 | 69 / 461 / 1 547 | 1 900 (never broken) | 0/5, 0/8, 0/12 |
| `p3fr18` / `p3fr24` / `p3fr32` | 18 / 24 / 32 | 108 / 144 / 192 | 149 / 400 / 1 109 | 1 900 | 0/18, 0/24, 0/32 |
| `p3bb2` / `p3bb4` | 2 / 4 | 20 / 40 | 0 / 98 | 1 900 | 0/2, 0/4 |

- **The shield never moves.** Every arm ends at 1 900 with the wing dead. Twelve cruisers deliver
  1 547 bombs - 81 % of the shield alone, before the 0.2 a second recharge - and that is the best
  any stock wing does; the battleship that wipes PD II in 355 s lands 98 bombs here.
- **Attrition is the wall, and it is the buildings.** PD III doubles the shield (900 -> 1 900) and
  adds the two long-range batteries that killed the 128-bay wing in §19.4. On paper the crossovers
  are 8 cruisers / 22 frigates / 2 battleships; flown, none survives long enough to spend its
  magazine, so the paper ladder is meaningless above PD II.
- **The class question stops being useful at PD III.** Bombs are a stripping wave there (128+ bays,
  §19.4), not a siege, whatever hull carries them. A custom locker hull changes the magazine, not
  the survivability (§22.1), so it does not reopen the ladder either.
