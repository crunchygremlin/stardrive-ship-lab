# Fleet-vs-fleet in the planet harness

file: F1
status: measured
topic: fleet-vs-fleet in the planet harness


The `planet` verb builds a planet, a bare preset and a list of ours ships; it has no fleet on
either side. This adds one: a **defender's own AI fleet**, built and tasked the way the game does
it. What it answers is not "which ship wins" (the arena does that) but **what a fleet does**: how
the AI assigns ships to positions, which task it runs them under, and what a group of our ships
does when it meets that.

Everything here is read from the checkout on 2026-12-01 (vanilla `main`, commit `59ace0d70`).

## Running it

```bash
/mnt/fire/.dotnet8/dotnet build UnitTests/SDUnitTests.csproj -p:EnableWindowsTargeting=true -v q
cd UnitTests/bin/Debug
STARDRIVE_LOG_FILE=/tmp/blackbox-$$.log \
STARDRIVE_PLANET_SPEC=/mnt/fire/StarDrive/combat-data/planet-fleet.txt \
STARDRIVE_PLANET_DATA=/tmp/fleet-data \
WINEPREFIX=/mnt/fire/.wine-stardrive WINEDEBUG=-all \
  wine 'C:\Program Files\dotnet\dotnet.exe' TestRunner.dll planet \
       /mnt/fire/StarDrive/combat-data/planet-fleet.txt
```

`STARDRIVE_LOG_FILE` is not optional: the game opens `game/blackbox.log` exclusively, and any other
run holding it aborts the harness before a scenario starts.

Spec lines are the planet format; the new override is `defend=`:

```
attackers(csv) | preset | seconds | wing | tag | key=value;key=value
```

| override | what it does |
|---|---|
| `defend=a,b,c` | the planet owner's own warships, spawned as one group, formed into a `Fleet` and given a `ClearAreaOfEnemies` task |
| `escort=a,b` | our warships, ordered to orbit the planet aggressively (this is the fighting slot) |

**Put the attacking ships in `escort=`, not in the attacker slot.** The attacker slot orders each
ship to *bombard*; a gun ship with no bombs sits at the drop point for the whole run and never
engages. That mistake made the first three flights measure nothing.

## What is decided where

### The fleet is chosen, not listed

`defend=` is a **pool**, not a roster. The harness spawns the ships, then runs the requisition the
AI planner runs (`MilitaryTask.CreateTaskFleet` → `FindKeptForce` → `FormFleetFromPool` →
`FleetShips.ExtractShipSet`, `FleetShips.cs:305`). What that keeps out:

- **A ship with no warp range never joins a fleet.** `FleetShips.AddShip` calls
  `ShipIsGoodForGoals()` → `IsWarpRangeGood(MinAcceptableShipWarpRange)` (`Ship.cs:2202`). Eight
  spawned defenders gave a pool of four; fighters and short-range hulls were dropped outright.
- **The ratio table decides the tiers.** `FleetRatios.SetFleetRatios` picks the highest table the
  empire's build flags reach (`CanBuildCapitals` … `CanBuildFighters`), and those flags are set by
  `MarkShipRolesUsableForEmpire` (`Empire.cs:1485`) as designs become usable. In a harness empire
  with no turn the flags stay false, so the harness sets them from `defend=` — else the fleet is
  drawn from the fighter table and nothing fits.
- **One core set per fleet, not every ship.** `GetCoreFleet` takes `Ratios.GetWanted(role)` ships
  per role, one ship minimum where a role is wanted, and `ExtractShipSet` stops once the strength
  minimum is met. Measured: six spawned cruisers/frigates made a four-ship fleet; the two
  `LLM KIN R6 Dual` (role `cruiser`) were left out at the "can build cruisers" tier while two
  frigates and two of another role went in. The console line prints pool, `in=[…]` and `out=[…]`.

So a fleet's composition is the ratio table's opinion, and the spec's list bounds it only from
above. Two lines that name the same designs can produce different fleets once the build flags move.

### Positions: five flanks, then squads

`Fleet.AutoArrange` (`Fleet.cs:533`) sorts every ship into one flank, then into squads, then gives
each ship its offset. The flank rule is one function, `SortIntoFlanks` (`Fleet.cs:397`), applied in
this order:

1. **not a warship → Rear.** Carriers, troop ships, support, platforms.
   *Trap:* the `DesignRole == carrier → Left/Right` branch below it is unreachable for a carrier
   hull — a carrier's `RoleType` is `Carrier`, not `Warship`, so it is caught by rule 1 first and
   goes to the **Rear**. Measured: `LLM Kestrel CV16` sat in `rear=1` in every flight.
2. **the command ship → Center.**
3. **tougher than the fleet average → Screen.** `ScreenShip(ship) = ArmorMax + ShieldMax >=
   average` (`ShipAI.Combat.cs:287`). The screen is the *tank* flank, not the fast one.
4. **longer-ranged than the fleet average → Center.** `LongRange(ship) = WeaponsMaxRange >=
   average` (`ShipAI.Combat.cs:288`).
5. **everything else alternates Left / Right**, whichever side has fewer so far.

Rows are laid out from the middle out: screen at `y = -1000`, center at `y = +1000`, rear behind
the center's back edge (`Fleet.cs:515-527`), wings to the outside of the centre and the rear
(`FlankToCenterOffset`), squad spacing `FlockingSeparation + 100` (`Fleet.cs:3377`). A squad's
ships are placed up/left/right/down around the squad centre in declaration order.

**Stance is set by the AI, for AI fleets only** (`SetAIDefaultTactics`, `Fleet.cs:591`): Center is
`Artillery`; Screen is `Artillery` if the ship is faster than the fleet average, else `ShortRange`;
the orders radius becomes the fleet's longest sensor range. A player fleet gets none of this — its
slots keep whatever stance the design or the player chose.

### The task is the fleet's brain

`Fleet.UpdateAI` (`Fleet.cs:2904`) dispatches on `MilitaryTask.TaskType`
(`MilitaryTask.cs:467`, 19 types) through `EvaluateTask` (`Fleet.cs:785`). Only these are fleet
combat tasks: `AssaultPlanet`, `ReclaimPlanet`, `StrikeForce` (one shared handler),
`ClearAreaOfEnemies`, `StageFleet`, `GlassPlanet`, `DefendPostInvasion`, `DefendClaim`,
`DefendVsRemnants`, `RemnantEngagement`, `AssaultPirateBase`, `Patrol`.

`ClearAreaOfEnemies` (`Fleet.cs:1995`) is the defender's task, and its steps are the whole story:

| step | what it means |
|---|---|
| 0 | if already inside the target system's projector radius, gather at the AO; else go to a rally planet or straight to the AO |
| 1 | at the rally planet until the majority of the fleet is assembled |
| 2 | **gather at the combat rally point** — `ArrivedAtCombatRally(FinalPosition)` gates the next step |
| 3 | **dispatch**: `AttackEnemyStrengthClumpsInAO` sends ships at threat clusters, strongest first at Insane |
| 4 | orbit the best planet in the system, then back to 3 while enemy strength remains; enemy strength `< 1` moves to 5 (nothing left) or 6 (a parked threat) |
| 5 | look for an enemy station, else end; a planet of an enemy sends a reclaim fleet instead |
| 6 | hunt the fleet the empire's threat list points at |

Step 3 is the only step that issues **fleet** orders, and it is where the group behaviour lives:

- `FindHostileClustersByDist(task.AO, task.AORadius)` — the cluster comes from the empire's
  `ThreatMatrix`, which is fed by what its ships have *seen* (`SetSeen`), not by what exists.
- Ships are fed in until their summed strength reaches the cluster's strength; each batch gets
  `OrderAttackMoveTo` at the cluster centre (`SendAtGroup`, `Fleet.Flank.cs:148`).
- **Splitting is difficulty- and empire-gated**: `Flanks(empire)` is false for the player and for
  factions (`Fleet.Flank.cs:46`), and `canSplit` needs `Difficulty > Normal`. When it splits, Left
  and Right ships go round the group's side (`PlanRounds`), the fastest third of them to the rear at
  Brutal+, long-range Centre ships to the rear at Brutal+, and at Insane a side covered by enemy
  planet guns is barred. The split needs `freeStr >= clusterStrength * 1.5` (`SplitAtStrength`).
- Anything left over escorts the rear ships (troop carriers); the rest just moves to the AO.

**The fight gate** is `CanTakeWeightedFight` (`Fleet.cs:2518`): a fleet on task weighs the enemy at
`StayInFightEnemyShare = 0.75` of its value against
`PersonalityModifiers.CanWeTakeThisFightMultiplier`. Lose a fight and the empire's
`FleetStrEmpireMultiplier` rises for that opponent, so the next task asks for more ships.

### What the harness has to drive

A scenario has no empire turn, so `Empire.UpdateFleets` never runs and nobody tells the empire's
`ThreatMatrix` what it can see. The harness therefore, every step: marks each of our active ships
`Enemy.Threats.SetSeen(...)`, rebuilds the clusters once a second with `Threats.Update`, and calls
`fleet.Update` + `fleet.UpdateAI` itself. Anything that only happens inside `Empire.Update` —
`ShipsReadyForFleet`, rally points, build flags, `UpdateIdleFleets`, the kept-fleet cap — is either
set up by hand here or does not happen at all.

Also: **the same universe runs every line of a spec**, so a fleet left over from line 1 is still an
idle fleet that line 2's requisition will find. The harness resets every existing `Enemy` fleet
before it builds a new one.

## First readings (2026-12-01, three flights, 180 s, bare planet)

| flight | attackers (escort) | fleet formed | task | attackers at 180 s | defenders at 180 s |
|---|---|---|---|---|---|
| fleet-a | R6, Hellstorm, Broadside, Intcept PD | 2x Broadside LRM, 2x Hellstorm | step 2 → 3 at 68 s | 2/4, both at 50-60 % | 4/4 at 100 % |
| fleet-b | 2x R6, 2x Hellstorm | 2x Hellstorm | step 2 all run | 4/4, one at 60 % | 2/2 at 100 % (a 3rd joined at 150 s) |
| fleet-c | R6, Hellstorm, Broadside, 2x Intcept PD | Broadside, 2x Hellstorm, CV16 | step 2 all run | 3/5 | 4/4, carrier at 70 % |

What they already say:

- **A defending fleet can spend the whole fight in step 2.** Two of three flights never satisfied
  `ArrivedAtCombatRally` — the fleet's formation centre never reached the rally point — so no fleet
  order was ever issued. The ships still fought: `ShipAI` acquires targets on its own. So "the
  fleet fought" and "the fleet gave an order" are different claims, and only the `step` column
  separates them.
- **Reach decides these fights, not numbers.** The defenders were 4 x 100 % while killing two
  attackers: `LLM Broadside LRM` (13,000 range missiles) and the Hellstorm sat outside the reach of
  the short-range attackers, which stayed at 9,500 from the planet and never closed. The one
  attacker that flew in (`LLM Broadside LRM`, 9,500 → 1,500) died.
- **The carrier is a rear-flank hull**: CV16 went to `rear`, launched four fighters inside 90 s
  (system ships 6 → 10), and took 30 % damage without ever leaving the flank.
- Left out of every fleet: the two `LLM KIN R6 Dual` (`role cruiser`) — the ratio table at the
  "build cruisers" tier does not want them.

## The fleets, as flown

Each `fleetSamples` entry carries, per ship, the flank it was sorted into and the slot the layout
gave it (`RelativeFleetOffset`, fleet frame, unrotated). Printed from one run of the three lines
above, `at` = 0 s. **`y-` is ahead of the fleet, `y+` astern**: screen row at `-1000`, centre row
at `+1000`, the rear one row behind the centre's back edge. The layout does not change over the
run; only who is alive in it does.

```
flight a  strength 26247   attackers: KIN R6 Dual, Hellstorm, Broadside LRM, Intcept PD
        ahead   y=-1375  Hellstorm (screen)            <- the screen row
                y=-1000  Hellstorm (screen) -375 x
        centre  y=+1036  Broadside LRM (center)
                y=+1288  Broadside LRM (center) -252 x
  end   3 alive, step 3, 19443: screen pair in Combat vs 'LLM KIN R6 Dual', the surviving
        centre Broadside at 6970 and never engaged

flight b  strength 12638   attackers: 2x KIN R6 Dual, 2x Hellstorm
        ahead   y=-1375  Hellstorm (screen)
                y=-1000  Hellstorm (screen) -375 x
        (no centre, no rear: both survivors are tanks, so the whole fleet is one screen row)
  end   2 alive, step 2, 12638: both in Combat, both targeting 'LLM M10R Hellstorm PD4'

flight c  strength 31406   attackers: KIN R6 Dual, Hellstorm, Broadside LRM, 2x Intcept PD
        ahead   y=-1375  Hellstorm (screen)
                y=-1000  Hellstorm (screen) -375 x
        centre  y=+1036  Broadside LRM (center)
        astern  y=+2091  Kestrel CV16 (rear)
  end   4 alive, step 2, 27091: screen pair in Combat, CV16 at 67 % still in the rear row,
        Broadside in `Resupply`
```

What the slots say:

- **Flank is a property of the ship, not of the fight.** `Hellstorm` is a cruiser by role but the
  toughest hull present, so it takes the *screen* (tank) row; `Broadside LRM` has the longest
  reach, so it takes the *centre*; both are `Artillery` by `SetAIDefaultTactics`. Nothing about
  the enemy moves a ship between rows.
- **Only two rows exist in practice.** Across the 10 fleet-ships of the three flights, `left` and `right`
  were never occupied: a ship only reaches a wing if it is neither the toughest nor the longest
  ranged, and the ratio tables drawn above always sent the frigates to the centre and the cruisers
  to the screen. Wing behaviour (`PlanRounds`, the split) needs a mixed fleet that this roster does
  not produce.
- **The centre sits 700 units behind the screen** (`+1036` against `-1000`) and the rear 1000 more
  behind the centre: the formation is a line, not a blob, so a ship's reach and the row it stands
  in are the same decision.
- **The fleet's own step is not the ships' states.** Flight a is on step 3 with two ships in
  `Combat` and one in `FormationMoveTo` at 6970 from the planet; flight c is on step 2 with three
  ships fighting and the carrier damaged. `Fleet.TaskStep` says what the fleet is *trying* to do;
  `ShipAI.State` says what is actually happening.

## Knobs (re-flown 2026-12-02, orders radius untouched)

The dials the game exposes, as spec keys. All optional, all applied **after** the fleet is formed so
they overwrite the AI's defaults:

| key | what it sets | where it lives |
|---|---|---|
| `stance=Artillery` | `AI.CombatState` on every **attacker** (`escort=`) | `Ship.SetCombatStance` |
| `fleetstance=Artillery` | `AI.CombatState` on every **defender** ship, after `AutoArrange` | overwrites `Fleet.SetAIDefaultTactics` |
| `tactic=offensive\|defensive` | the per-slot target weights (Vulture/Defender/DPS/Size/Assist/Armored/Shield) | `Fleet.OffensiveTactic` / `DefensiveTactic` → `CombatPreferences` |
| `difficulty=Insane` | `Universe.P.Difficulty`, that line only | gates the wing split in `Fleet.Flank.cs` |
| `seed=12345` | every RNG the line uses | without it line *i* is seeded `12345+i` and two equal lines differ |
| `orders=20000` | `FleetNode.OrdersRadius` on every slot | **diagnostic only — no measured line uses it.** It overwrites a value the game leaves at 0 by a defect, so a line carrying it measures a patched game, not vanilla |

### Defect 1: the orders radius starts at 0

`Fleet.AutoArrange` → `SetAIDefaultTactics` sets each slot's leash to
`AverageFleetAttributes.MaxSensorRange`, but that struct is only filled by `Fleet.Update`, which has
never run on a brand-new fleet. Measured: `radius=0` on every slot at every sample, and
`CombatPreferences.ChangeNodeWeight` cannot repair it (it only writes when the value is ≈0.5).

That is a bug, not a dial. The runs below leave it alone and print the value they used
(`knobs ... orders=0 ... radius=0`). With leash 0 the fleet still fights — `ShipAI` acquires targets
on its own — but it never pulls back to its own missile range.

### Defect 2: the spec file moves the battle

`Grid(lines.Length)` (`PlanetScenarioTests.cs:141`) sizes a scenario grid from the number of lines in
the spec, and the loop places line *i* at `301001 + (i % cols - (cols-1)/2) * Spacing` with
`Spacing = 600_000` (`:61`, `:167`). A line's world position therefore depends on **how many lines
share the file**, and the fight is not translation-invariant at that precision:

| file | the same control line, seed 12345 | attackers | fleet | fleet strength |
|---|---|---|---|---|
| 1 line | index 0 | 2/4 | 4/6 | 26247 |
| 2 lines (2x1) | index 0 | 2/4 | 4/6 | 26247 |
| 12 lines (4x3) | index 0 | 2/4 | 4/6 | 26247 |
| 5 lines (3x2) | index 0 | 3/4 | 3/6 | 19443 |
| 17 lines (5x4) | index 0 | 3/4 | 3/6 | 19443 |

Same designs, same seed, same knobs; only the position moved (escorts spawn at
`planet.Position + (radius + 9000)` along their orbit angle). The sensitivity is not monotone, so it
cannot be corrected for after the fact.

Consequence: **a sweep inside one file compares battle positions, not knob settings.** Everything in
round one — `planet-fleet-knobs.txt` (17 lines), `planet-fleet-knobs2.txt` (9 lines),
`planet-fleet-knobs3.txt` (4 lines) — is an artefact of that, including its headline ("a leash ≥20k
costs the attackers a ship", "a fleet of Artillery kills one more"). Those files stay on disk as
records; none of their numbers is reproduced here.

The 3-line baseline `planet-fleet.txt` still reproduces exactly (flight a 2/4, fleet 3/6, 19443), so
the "First readings" section stands as a record of that file's layout, not as a general result.

### The method that works: one line per file

A one-line spec is always a 1x1 map at `301001, 302003`, so every run sits in the same place and the
only difference between two runs is the knob. `combat-data/fleet-solo.sh` flies a variant that way:

```bash
./fleet-solo.sh stanceart 777 ';stance=Artillery'
```

Six seeds, flight a's lineup, leash untouched. Attackers alive are listed in seed order
(12345, 777, 9, 42, 2024, 31337); `defence` is the system's ships at the end — the fleet plus the
launch-pad platforms:

| variant | attackers alive | mean | fleet lost a ship | fleet strength at 180 s |
|---|---|---|---|---|
| control | 2,2,2,2,2,2 | 2.0 | 0/6 | 26247 in all six |
| `fleetstance=Artillery` | 2,2,2,2,2,2 | 2.0 | 0/6 | 26247 in all six — identical to control |
| `stance=Artillery` (attackers) | 3,2,3,2,3,3 | 2.7 | 4/6 | 19928 ×4, 26235, 26247 |
| `stance=ShortRange` (attackers) | 2,2,3,2,3,3 | 2.5 | 2/6 | 26197, 26217, 19443, 26241, 26220, 19928 |

`tactic=offensive`, `tactic=defensive` and `difficulty=Insane` were flown solo at seeds 12345 and 777:
all three returned the control's numbers exactly (2/4, fleet 4/6, 26247, step 3).

### What helps

- **The attackers' own stance is the only dial that moves this fight.** Anything but the designs'
  default keeps one more attacker alive on average (2.0 → 2.5-2.7 of 4) and costs the defender a ship
  in 2-4 of 6 seeds; the control never loses one. Artillery and ShortRange are within noise of each
  other here (both 3/4 on three seeds), so this lineup does not separate them.
- **Fleet-level dials are inert.** `fleetstance`, both tactic presets and `difficulty=Insane` gave
  byte-identical fights at every seed flown: the leash is 0, the fleet ends on `step 3` either way,
  and the weights are only read when it dispatches a batch at a threat cluster, which these runs do
  not.
- **The old leash result does not survive.** It came from `orders=`, which repairs defect 1, and it
  was compared across positions, which defect 2 moves. Whether a repaired radius helps is untested,
  not settled.

### Reach flip, re-flown solo (seed 12345)

2x Broadside LRM (13,000) + 2x Intcept PD against 3x Hellstorm (9,000), one line per file:

| variant | attackers | fleet | fleet strength |
|---|---|---|---|
| control | 1/4 | 3/3 | 17695 |
| `stance=Artillery` on the long-reach attackers | **0/4** | 3/3 | 15909 |
| `fleetstance=Artillery` on the short-reach fleet | 1/4 | 3/3 | 17695 |

The short-reach fleet is unchanged by the stance (its 9,000 cannot reach anyway), and giving Artillery
to the long-reach attackers cost their last ship at this position. One flight each: enough to refute
the old "Artillery belongs to the longer-reach side" line, not enough to replace it with a new one.

## Baseline v1 (vanilla, 2026-12-02)

`combat-data/baseline-v1/` is the pinned instrument the ship builder scores against. A baseline is
three things, the same shape on every install: **a fixed opponent ladder with a win rule**, **pinned
instrument settings**, and **a reference group the builder must keep reproducing**. This one is
vanilla, blackbox: no game code changed, every number read out of the harness.

Pinned: 180 s, seeds `12345 777 9 42 2024 31337`, preset `bare`, one line per file, one process per
flight, and none of `orders` / `stance` / `fleetstance` / `tactic` / `difficulty`. Reference group is
flight a of `planet-fleet.txt` (`KIN R6 Dual`, `Hellstorm PD4`, `Broadside LRM`, `Intcept PD`) in
`escort=`. Every flight writes its own JSON into `data/<rung>/<seed>/`; `score.py` flattens it to
`results.csv`, one row per (rung, seed).

**Win rule: `escortsEnd > 0`** — the reference group survives. Survival only, on purpose: the
harness records no attribution and the fleet can lose ships with the reference group untouched
(`r1_spearhead` seeds 9/42/777: both defenders gone, escort hp still 4.0/4.0), so "the fleet lost a
ship" is not the reference group's kill.

Flown 2026-12-02: 36 flights, 30 + 6 re-flown after the ladder changed, 0 failures, 0 hangs, 93 s
for the full 30.

| rung | `defend=` pool | ref alive | ref hp | fleet out | fleet strength | step | won |
|---|---|---|---|---|---|---|---|
| `control` | 2x KIN R6 Dual, 2x Hellstorm, 2x Broadside | 2,2,2,2,2,2 | 1.59-1.69 | 2 every seed | 26248 every seed | 3 | 6/6 |
| `r1_spearhead` | 2x Spearhead mk1-a | 4 every seed | 3.90-4.00 | 1 or 2 | 0-650 | 0, 2 | 6/6 |
| `r2_hellmaker` | 2x Hellmaker mk1-a | 4 every seed | 4.00 | 1 or 2 | 0 | 0 | 6/6 |
| `r3_mixed` | Apollo mk1-a + Hellmaker mk1-a | 1,2,2,2,2,3 | 0.60-2.10 | 1 every seed | 18224-21150 | 2 | 6/6 |
| `r4_apollo` | 2x Apollo mk1-a | 0 every seed | 0.00 | 0 every seed | 42254-42308 | 2 | 0/6 |
| `r5_dreadnought` | 2x Dreadnought mk1-a | 0 every seed | 0.00 | 0 or 2 | 0-216441 | 0, 2 | 0/6 |

What the ladder is worth:

- **The anchor is exact.** `control` at seed 12345 is escorts 2/4, fleet 4/6, step 3, strength
  26247.457 — the 2026-12-01 flight-a number — and it is identical at all six seeds. Only escort hp
  moves (1.59-1.69): ships, fleet strength and step do not.
- **`r3_mixed` is the rung with spread.** 1-3 of 4 alive across the six seeds, fleet loses exactly
  one every time, strength 18-21k. It is the only rung where a design change has room to show.
- **`r1`/`r2` give no gradient** (reference group takes 0-0.1 hp of damage in 11 of 12 flights) and
  **`r4`/`r5` have no spread** (both wipe it at 0/4 every seed). They bracket the ladder, they do
  not measure a design.
- **A rung is not just a design name.** Two corvettes pooled 601 against a 625 requisition minimum
  (`FailedToCreateAFleet`); `Sweeper` (bomber), `ManOfWar` (troopShip) and three Hellmakers formed
  no fleet at all. The `pool=` line in `console.log` is the proof a rung exists.
- **`IronMaiden mk1` hangs the harness.** Two of them ran 3.5 minutes of wall clock past a 180 s
  duration, spamming `ThreatMatrix.SetSeen does not accept our own ships!` with no JSON written. It
  is excluded and `run.sh` times out every flight at 120 s. A hang looks like a slow run: check for
  a missing `PASS` and a log full of `(!) Error:`.

Still open on this baseline: the ladder is Human-military only and rung order is outcome at one
seed; nothing here has been flown at another duration, and the `r3_mixed` spread (1-3 of 4 over six
seeds) is too wide to call a difference between two designs without more seeds.

## Baseline v2 (vanilla, 2026-12-03): the era ladder

`combat-data/baseline-v2/` keeps v1's instrument and reference group, and replaces the design rungs
with **era rungs**: one full fleet per vanilla build tier, 10–30 ships instead of 1–4. The rung shape
is not invented — `FleetShips.GetCoreFleet` pulls one ship set per role and the counts come from
`game/Content/FleetBuildRatios.yaml`, chosen by the best hull the pool can build. With
`EnableRandomizedAIFleetSizes` off the AI takes the minimum of every range, so `CanBuildFrigates` is
6 corvettes + 4 frigates (10 ships), `CanBuildCruisers` adds 3 cruisers (18), `CanBuildBattleships`
adds 2 battleships (19), `CanBuildCapitals` fills out to 30. Pools are pruned to exactly that roster.

Production costs are measured, not read: each design was flown against itself in the arena and
`costA` is the harness's own `GetCost` — Hunter 104, Spearhead 222, Apollo 1,656, Hades 3,302,
Dreadnought 7,578 (full table in the baseline README).

The colony output was measured too, and it is the reason the budget is the fleet table rather than
production income: the harness planet prints `Prod.GrossIncome` = **0.04–0.15 per turn** at 1–2 B
pop (yield 0.111/colonist, worker split not a knob), so the cheapest hull is a 700-turn build.

Flown 2026-12-03: 36 flights, 6 seeds, 180 s, 0 failures, 0 hangs, 2 min. `control` reproduces v1
exactly (escorts 2/4, fleet 4/6, step 3, strength 26247.457).

| rung | fleet | ships | production | ref alive | ref survived | won |
|---|---|---|---|---|---|---|
| `control` | v1 pool → 2 Broadside + 2 Hellstorm | 4 | 5,086 | 2.00/4 | 180 s | 6/6 |
| `e1_frigate` | 6 Hunter + 4 Spearhead | 10 | 1,512 | 3.83/4 | 180 s | 6/6 |
| `e1b_cruisers` | + 2 Apollo | 12 | 4,824 | 0.50/4 | 142 s | 1/6 |
| `e2_cruiser` | 9 Hunter + 6 Spearhead + 3 Apollo | 18 | 7,236 | 0.00/4 | 118 s | 0/6 |
| `e3_battleship` | + 2 Hades | 19 | 13,736 | 0.00/4 | 70 s | 0/6 |
| `e4_capital` | 4 Hunter + 6 Spearhead + 8 Apollo + 8 Hades + 4 Dreadnought | 30 | 71,724 | 0.00/4 | 52 s | 0/6 |

- **x5 per era holds twice, then is clipped.** 1,512 → 7,236 (4.8x) → 13,736 (1.9x) → 71,724
  (5.2x). The battleship tier is a two-battleship step, not a new ladder; its full ratio fill is
  19,776 (2.7x), so 5x there is a `FleetBuildRatios.yaml` change. The capital ceiling is 107,586.
- **More ships is not more production.** `e1_frigate` puts ten ships in the fight for 1,512 — a
  third of `control`'s four ships — and the reference group finishes at 3.83 of 4 alive, untouched.
- **Hull quality outranks count and total strength.** `e1b_cruisers` fields 46,700 strength against
  `control`'s 26,247 and loses the group in 5 of 6 flights; `control` never loses it.
- **The ladder saturates at the cruiser era.** From `e2` up the group dies at every seed, so above
  `e1b` the usable signal is survival seconds (142 / 118 / 70 / 52), not win/lose.

`rm -rf data specs` before re-running the sweep: `run.sh` stamps each flight's JSON into the same
per-rung directory, so a second pass doubles the rows `score.py` reads.

## Fleet lab (2026-12-03): stance, carriers, support, tactics

`combat-data/fleet-lab/` is the knob bench: `ladder.tsv` (one knob per rung), `run.sh`,
`score.py`, `README.md` with the mechanics and the full tables. 76 flights, 0 fail, 0 hang;
one line per file, the `control` pool as the defender, the reference group as the attackers.

- **A stance is a range and a movement plan, not a damage modifier.** `Ship.cs:1137` gives
  Artillery 0.9x max range, ShortRange 0.9x *min*, HoldPosition max, GuardMode 0.9x max, and
  **0.9x average** to everything else — which includes BroadsideLeft/Right and OrbitLeft/Right,
  despite the enum comment saying "max weapons range". Guard/Hold also join a fight only inside
  their own short range (`ShipAI.Combat.cs:835`), and a player ship on HoldPosition never enters
  combat from an Aggressive move order (`:811`).
- **Over three seeds the stance spread inside one stance is as large as between stances.** The
  reference group keeps 2-4 of 4 whatever it flies; `AttackRuns` is the only stance that never
  reached 3/4 (2/4 at every seed), `Evade` is the only stable one (3/4 at every seed, first loss
  37-39 s) and it killed no defenders at all.
- **The fleet tactic buttons are inert on an AI-formed fleet.** `CombatPreferences.ChangeNodeWeight`
  only rewrites a weight still at exactly 0.5, and the requisition already wrote its own tactics:
  `tactic=offensive`, `tactic=defensive` and no tactic produce byte-identical flights and identical
  slot weights. `fleetstance=ShortRange` cost the defender two of four ships; `HoldPosition` cost it
  nothing and let the attackers close.
- **Carriers did not pay in a 2-3 minute fight.** The light carrier group (7,613, +48 %) kept 2/4
  like the 5,146 head group; the heavy carrier group (10,770, +109 %) kept 2/3. Bays worked —
  peak attackers 4+8 and 3+12 — including a heavy carrier with its railers pinned to a `Spearhead
  mk1-a` frigate, so this is the 80/120 s bay cooldown and the wing's own dps, not a failed launch.
  The cheaper gun groups (5,388 and 9,408) kept 4/5 and killed defenders in the same flights.
- **One more hull is the biggest lever measured.** Adding any ~2.7k hull to the head group moved
  survival from 2/4 to 4-5 of 5-6 and put the attackers past 180 s with nobody lost.
- **A missile boat is a magazine.** `LLM Broadside LRM` holds 72 ordnance, empties in 15-40 s and
  never recovers (four of them end at 0.08 with the defender fleet untouched at 4/4). With a
  `Kwark support mk1` in the group the same boat runs `1.00 -> 0.08 -> 1.00` at 60 s: 50 ordnance
  per supply shuttle, one shuttle per bay per 60 s (`OrdnanceSupplyBay.xml`).
- **The support hull was the best single addition but not provably for its abilities.** ref +
  Kwark support (7,927) reached 5/5 alive on both seeds, the only arm that did; the gun group at the
  same cost (2 KIN + Hellstorm + LRM, 7,265) stayed 2/4, and ref + KIN + PD (7,749) reached 5/6 once
  and 4/6 once. In-combat
  repair is switched off by `Ship.CanRepair` (5 s since the last hit), so the survival edge is the
  hull soaking alpha; the resupply refill is the part this lab can attribute.
- Harness: `wing=` was added to the untracked `PlanetScenarioTests.cs` (unlocks all designs for
  both sides, pins every hangar, same as the arena's `PinHangars`). Without it a Dynamic bay
  launches nothing in a test empire and every carrier reads as a gun ship.

## Fleet lab follow-ups (2026-12-03): length, your own fleet, the support curve

58 more flights in `combat-data/fleet-lab/` (0 fail), the three open questions from the section above.
Two harness additions in the untracked `PlanetScenarioTests.cs`: `seconds=` (a rung's own length) and
`fleet=clear|glass|assault` (the attackers as a real player `Fleet` on that task, so `tactic=` and
`orders=` act on your side and `stance=` on your ships after the fleet arranged).

- **A carrier's deck survives and its wing does nothing, at any length.** The 7,613 deck at 120, 300
  and 600 s: sent hulls 2-3/4, then 1/4, then 1/4; ships in the air 10-11, 9 and 7-9 of 12, so the
  bay does refill; the defender fleet stays at 4/6 at **full hp in all six flights**. Pinning a real
  fighter wing (`wing=LLM Wasp Interceptor`) changes nothing. The 5,388 gun group killed 3, 3-4 and
  3-5 defender ships over the same lengths. Score a carrier in ships in the air, not in sent hulls.
- **Your own fleet fights like your loose ships, and its tactic buttons are inert too.** `ref` loose
  and `af_clear` (the same 4 hulls on `ClearAreaOfEnemies`) are identical on both seeds, and so are
  the `tactic=offensive`/`defensive` arms even though `OffensiveTactic()` really does rewrite the
  slots (`def=1,dps=0.25,assist=0,...`, because `SetAIDefaultTactics` leaves a player's fleet alone).
  `stance=` after the fleet arranged is the one knob that bites: `af_glass_short` ends 8/8, 8/8 with
  the defender down to 1/6 and 3/6 where the same 8 hulls loose leave it at 4/6. A gun fleet cannot
  hold a planet task at all (`DoGlassPlanet` ends itself on `bombOk`), and a `LLM Hammer Bomber`
  fleet holds the task and has still dropped no bomb by 120 s.
- **Support is a 1x purchase.** At 1x, ref + 1 Kwark (7,927, +54 %) keeps 5/5 and costs the defender
  a ship, where cost-matched guns (7,265, +41 %) do nothing at all. At 2x the arms are level (10,482
  guns 7/8+6/8 against 10,708 support 5/6+5/6, the same 3 defender ships); at 3x guns nearly wipe the
  defender fleet (1/6, hp 1.00) while support keeps all 8 hulls and leaves 1-2 defender ships. Above
  1x the support hull is the arm that keeps its ships, not the arm that wins.

## Design stance in an AI fleet (2026-12-03): the fleet writes over most of it

33 more flights in `combat-data/fleet-lab/` (0 fail) on the question the stance sections above left
open: not whether a *runtime* stance helps, but whether the stance an AI empire's ships are **built**
with (`ShipDesign.DefaultCombatState`) helps in the fleet fights that are most of the AI's offence.
One harness addition, `designstance=` (rewrite that field on the defenders' designs before their
hulls exist - a yard building the design that way; untracked `PlanetScenarioTests.cs`), and
`score.py` now carries `stanceMix` / `stanceEnd`, the stance each fleet ship actually flies.

- **An AI fleet restances its screen and its centre; only left, right and rear keep the design
  stance.** `Fleet.SetAIDefaultTactics` (`Fleets/Fleet.cs:591`) writes Artillery on the centre and
  Artillery or ShortRange on the screen at arrange, `SortIntoFlanks` (`:397`) decides who goes where,
  and `ClearOrders` (`:2230`) would put the design stance back on every ship - but the fleet never
  clears its orders in these fights. Measured: `designstance=ShortRange` on the whole 8-ship pool
  flies 4 of 8 ships on ShortRange and leaves the two Broadsides and two Hellstorms on Artillery from
  t=1 to t=180 on all three seeds.
- **Where it survives it matters: `ShortRange` cost the AI no flanker.** Flank-ship flights lost (the
  two Intcept PD in left/right, six flights per stance): ShortRange **0**, Artillery 2, AttackRuns 2,
  OrbitLeft 3, Evade 4, GuardMode 5. The samples show the mechanism - on AttackRuns the flankers
  orbit out to 24 km and one is caught alone (dead at 72 and 81 s); on ShortRange both hold at 9-11 km
  with the fleet and keep firing to 180 s at hp 0.61 and 0.79.
- **The whole-fleet size of it is one hull.** Best arm (design ShortRange) keeps 7, 7, 7 of 8, kills
  6.0 of 12 attackers and ends at 6.25 fleet hp; the shipped mix keeps 6, 6, 7, kills 4.7 and ends at
  5.60. The spread inside any arm is two hulls, so the flanker count is the part that repeats.
- **Forcing that stance on all eight is worse than leaving the missile boats alone.**
  `fleetstance=ShortRange` keeps 5, 6, 7 at 5.64 hp, against the design arm's 7, 7, 7 and 6.25: the
  fleet's own habit of holding the Broadsides at Artillery is worth more than the stance it discards,
  so build the *flankers* for the stance rather than overriding the fleet.
- **Evade is a duel result that does not transfer.** The only stance stable across seeds in the duel
  table (it was never in the fight) is the worst fleet arm on ships kept, 5, 5, 6: one flanker dies
  at 19-26 s on the way out and the other parks at 30.1 km on `AwaitingOrders`, holding a target it
  never fires at again.
- **A one-design fleet has no design stance at all.** 8 identical Hellstorms: every hull is the fleet
  average, so all land in the screen and all get Artillery. The samples read `screen:Artillery=3`
  whether the design says ShortRange or not - 0 of 3 ships kept it (the requisition took 3 of the 8).

## Flank target range (2026-12-03): GuardMode on the flanks is the one change that pays

106 more flights in `combat-data/fleet-lab/` (1 fail, a wine config race, reflew clean), on the
follow-up the design-stance section
leaves open: the stance is the target range (`DesiredCombatRange` = min/avg/max of the ship's own
weapons x 0.9, `Ships/Ship.cs:1153`), so what the *flanks* fly is the only range knob an AI fleet
leaves free. New knob `flankstance=` sets `AI.CombatState` on the left and right ships after the
arrange and re-applies it after a cleared order - the same thing a change in
`Fleet.SetAIDefaultTactics` would do, with no game-code change. 6 defender fleets x 5 stances x 3
seeds; `score.py` now samples `DesiredCombatRange` and the gap to the target per ship.

- **GuardMode on the flanks never loses and wins twice.** PD wall fleet (3 Hellstorm, 4 Intcept, 2
  Broadside): 9.0 of 9 kept and 8.20 hp against the shipped stance's 6.7 and 5.79, all four flankers
  alive. Swarm fleet (8 Intcept, 2 Hellstorm, carrier): 4.7 of 9 against 1.7. Heavy fleet +0.7. Flat
  in the mix, the 4-tank and the LRM-only fleet. It costs kills once, in the mix (4.0 against 4.7).
- **Over 7 seeds in those two fleets the win holds.** PD wall ships kept: 79 % under the shipped
  stance (two seeds at 56 %) against 95 % under flank `GuardMode` (worst seed 89 %), for about one
  attacker kill (6.4 -> 5.6 killed). Swarm: 14 % against 43 % (five seed-wipes against three), and
  more attackers killed (3.1 -> 3.7).
- **Artillery on the flanks is the one arm that reliably loses** - it wiped both the 4-tank and the
  swarm fleets and cost the PD wall 1.7 hulls. `ShortRange` and `AttackRuns` are flat or help only
  the one pool where the flankers are expendable frigates.
- **Composition is the bigger lever.** On the shipped stances the six fleets keep 0-79 % of what
  they field; the best (PD hulls in numbers) kills 6.3 of 12 attackers, the LRM-only fleet is wiped
  in all five arms and kills 0.3-0.7.
- **The requisition refused every `LLM KIN R6 Dual` in every flight whose pool had one (75 of the
  90)** while taking `LLM M10R Hellstorm PD4`, also a cruiser, in the same pools. Leftover pool ships never fight, so a hull's
  role/ratio fit comes before any stance question.
- **Correction to the section above:** `fw_mix_base` reproduces `ds_base` exactly, and moving only
  the flanks to `ShortRange` keeps 7, 7, 5 at 5.82 hp where `designstance=ShortRange` kept 7, 7, 7 at
  6.25 - that arm also put the carrier and support (the rear) on `ShortRange`. Read 7, 7, 7 as its
  upper edge; the flanker count moved from 0 of 6 lost to 1 of 6 once the rear was left alone.
- **No military task chooses a stance.** The only task-side write is `Fleet.InvadeTactics`
  (`Fleets/Fleet.cs:2666`) resetting ships to the design default; `CombatPreferences` (what
  `OffensiveTactic`/`DefensiveTactic` call) changes target weights and `OrdersRadius` only. A runtime
  flank stance is therefore a change at `SetAIDefaultTactics` or in the task itself.

## Next

- Make the flank change in game code (`Fleet.SetAIDefaultTactics` writing `GuardMode` on the left and
  right squads) and re-fly these 90 flights against it, so the measurement and the shipped rule are
  the same code path.
- Fly the stance rule against a real STSA AI fleet built to it (mid-line skirmishers at ShortRange),
  not a lab pool, and check the requisition's role cap has not reshaped the fleet.
- A carrier stance arm with a real wing: `ShortRange`/`AttackRuns` change both a carrier's movement
  and its bays' launch range (`Ships/CarrierBays.cs:779`), and only the movement half is measured.

- Print each fleet's role table (wanted vs. taken) once, so "why was that ship left out" is
  answered by the run instead of by reading `FleetShips`.
- Longer runs and a second line with the same fleet but the enemy at 0.5x / 2x strength, to find
  the point where `CanTakeWeightedFight` refuses and the fleet retreats instead of fighting.
- Difficulty sweep (`Universe.P.Difficulty`): Normal / Hard / Brutal / Insane to switch the split
  and the flank rounds on — that is the only code path in `Fleet.Flank.cs` that nobody has flown.
- A line per role pair on the same hull to see whether the *flank* (not the ship) decides the
  damage, the way the capital flights did for arcs.
- Fix the scenario placement so a line's world position depends on nothing but itself (`Grid` /
  `Spacing`, `PlanetScenarioTests.cs:141-168`); until then sweep with `fleet-solo.sh`, one line per
  file.
- Stance over 20+ seeds with the fixed-position method, so 2.5 / 2.7 of 4 becomes a count with an
  interval instead of six numbers.
- Whether a repaired orders radius (defect 1) helps at all, once the placement no longer moves the
  battle.
- A both-sides-Hellstorm line (equal reach) to see whether stance still moves the result once reach
  is not the deciding factor.
- A wing-filling roster (ships neither the toughest nor the longest-ranged) so the Insane split and
  `PlanRounds` can be flown at all.
- A bombing measurement at all: no flight in the fleet lab has ever put a bomb on the planet (0 in
  every arm, shield never moved), so a bomber-only setup with a docked, undefended colony is
  unmeasured.
- Wings that fight: the wing the bay launches (PD drone or `LLM Wasp Interceptor`) kills nothing in
  any of 12 flights, so whether a *real* wing's dps pays at 600 s is still open.
