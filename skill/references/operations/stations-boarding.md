# Stations and boarding (§7c) - the two jobs a manoeuvring hull cannot do

kind: body
topic: stations boarding capture
scope: general (engine mechanics; a mod adds its own station/troop numbers)
source: extracted verbatim from `../../SKILL.md` on 2026-12-10 (slim-pass); `SKILL.md` is the router and keeps a stub here. Edit this file, not a copy in SKILL.md.

### Stations are ordinary designs with zero thrust

`Role=station` in a normal `.design` on a station hull (`Terran/Terran_Station` 50×48,
`Terran_Station_Small` 28×28). Everything is a normal cell decision — armour, shields, guns, sensors,
bays — except propulsion: a station's engines read `Disabled` from spawn, `Thrust` and both speed
stats are **0**, and it cannot warp. Measured on `Terran Patrol Station mk2`: cost 7,018,
3.39 M HP, 94 k shields, sensor 48,000, 51 mounts at 9,303 dps, speed 0.

Consequences for design and for measurement:

* The station never picks its range. The start distance is the whole fight, and the weapons that can
  bear from a standing start are the only ones that matter. `DefaultCombatState` in the design file
  (`Artillery` on the patrol/line stations, `AttackRuns` on the small ones) is the only steering it has.
* Its guns still need arcs. A fixed mount on the wrong face of a 50×48 hull contributes nothing, which
  is the opposite of a ship that can turn its nose.
* HD/armour economy works differently: there is no speed to buy and no retreat, so the trade is
  "survive the first pass" against "kill before the pass ends".
* Hangar stations launch like carriers (`Raider Bay` on Patrol mk1/mk2, `Fighter Bay` on Small Patrol 1)
  and launch on the first tick — no approach needed.

Flown as a 93-flight corpus (`combat-data/arena-stations.txt`, 10 stations × 8 opponents plus defender
slots, station-vs-station and two wings): station-as-A **58 W / 4 L / 25 D** over 87 flights, and
station-as-B won 3 of its 6 flights. All **7** station-vs-station flights timed out — two fixed
emplacements with 930 dps and 3.4 M HP cannot finish each other in 45 s. The wing flights show the same
pattern as carriers: `Rocket Scout` 13–17 k wing damage on Patrol mk1, `Vulcan Scout` 0–8 k, while the
station's own 9.3 k dps decided the flight either way.

### Boarding and capture: what it actually takes

The chain is short and every link is a hard gate (`AssaultShipCombat.cs`, `CarrierBays.cs`,
`ShipModule.cs:1210`, `Ship_Troop.cs`, `Troop.cs`, `LoyaltyChanges.cs`):

1. **A troop bay.** `IsTroopBay` modules only (`TroopAssaultBay`, 2×3, `HangarTimerConstant` 30, one
   shuttle per bay). Fighter/supply/mining bays never board.
2. **Troops aboard at spawn.** Barracks modules carry `TroopsSupplied` (`MarineBarracks6x3` = 6) and
   `TroopCapacity`; troops are created in `Ship_Initialize` (`SpawnTroopsForNewShip`) and filled from the
   empire's unlocked troops. A `Space Marine` is Strength 10, `BoardingStrength` 45.
3. **A live, boardable target.** Hostile, `CanBeBoardedBy` (salvage platforms are pirate-only), and no
   NAP/peace/alliance (`Empire.MayNotBoard`), inside `DesiredCombatRange * 2`, and `SecondsAlive >= 2`.
   A non-faction boarder also refuses any target whose **role sorts at or below `drone`**
   (`Target.ShipData.Role <= RoleName.drone`), and the check sits in `TryBoardShip` *before* the launch, so
   such a target is never even approached. The AI only commits when committed strength beats **half** the
   target's `BoardingDefenseTotal` (`AssaultShipCombat.AssaultTargetShip`). Note that this is the *automatic*
   carrier tactic; a human order (`ShipMoveCommands.AttackSpecificShip`) checks only `CanBeBoardedBy` and
   `MayNotBoard`, so a player can board a support hull that the AI will not touch.
4. **Launch.** `ShipModule.LaunchBoardingParty` spawns the empire's `Assault Shuttle` design and moves
   one troop onto it; the shuttle escorts the carrier, then `ShipAI.DoBoardShip` flies it to
   `target.Radius + 300` and lands. Troops leaving the carrier lower its own boarding defence.
5. **The fight.** A landed troop becomes `HostileTroops` on the target. Each turn the boarders roll
   `BoardingStrength` per Strength point, strip `CurrentMechanicalBoardingDefense` (Bridge 30, CIC 50,
   cockpit modules; damaged by these rolls and by troop-damage effects), then damage defending troops.
6. **Capture.** When `OurTroops.Count == 0 && CurrentMechanicalBoardingDefense <= 0 && HostileTroops > 0`,
   `LoyaltyChangeFromBoarding` queues the switch; next update clears orders, removes the hull from its
   pool and fleet, logs a kill for both empires and hands it to the boarder. A treaty signed mid-board
   sends the boarders home instead (`SendBoardersHome`).

So a boarding hull's real requirements are **troop bays × barracks × shuttle survivability**. It has to
cross the range, the shuttles have to survive PD, and the troops have to out-roll the mechanical defence
before the target kills the parent. That is why it is rare: it is the only win condition that needs three
independent things to go right.

Measured (`combat-data/arena-boarding-pilot.txt`, 60 s): a `Heavy Dropship mk2` (18 troops, 6 bays,
mechanical defence 30) boarded and took a `Ling mk1` (0 troops, mechanical defence 20) twice — capture at
**18 s** in one flight and **37 s** in the mirror — after hostile troops landed at 8.2 s and 10.5 s. It
did **not** take a `Vulcan Scout` (no shuttle survived to land) or a small station (took 150 k damage
while its shuttles failed to land). Boarding works, and it is decisive when the target has no troops.

**Measured: a carrier that boards takes the ship, not the round (2026-11-29).** `LLM Kestrel CV17` = CV16
minus 8 `MicroTorpedo` and 6 `OrdnanceLocker`, plus 4 `TroopAssaultBay` (2x3) and 6 `MarineBarracks2x2`
(2x2, hull caps at 6 marines). Gates clean, 1,532 rounds. 20 fights against the five stock light carriers at
`SECONDS_LIMIT=600`: **0 W / 19 D / 1 L**, with **19 enemy carriers taken** - at least one capture in 19
of 20 fights, two in four of them; the enemy took one of our `FA1` fighters in four fights in return.

`Boardings[]` spells the capture out: `{Side: B, Design: Light Carrier mk1-a, From: <their empire>, To:
<ours>, At: 20.0}`. The hull changes hands twenty seconds in - one Space Marine (`BoardingStrength` 45)
against `BoardingDefenseTotal` 30 - so `Boardings` counts captures, not attempts.

* **The carrier's own tactic never issues the boarding order.** Every gate in
  `AssaultShipCombat.AssaultTargetShip` was printed live and passes: `HasActiveTroopBays`,
  `NumTroopsInShipAndInSpace` 6, `AnyAssaultOpsAvailable` true, target 10.8 km inside
  `DesiredCombatRange*2` 32.4 km, in-space strength 40 > defence/2 15, `AllowBoardShip` true, no friendly
  treaty, `CanBeBoardedBy` true, `RoleName.carrier`. The shuttles still sat in `Escort` for 600 s, because
  the tactic returns one line earlier on `!Owner.Loyalty.IsFaction && Target.ShipData.Role <= RoleName.drone`
  and in `Ship_Game/Ships/RoleName.cs` the order runs `troopShip, support, bomber, carrier, fighter, scout,
  gunboat, drone, corvette, ...`: every carrier, bomber, fighter, scout, gunboat and troop ship is on the
  wrong side of that cut, so a non-faction empire only boards corvettes and up. Against a stock `Neutron Mk1`
  (role `cruiser`) the same CV17 boards and captures in 5 of 6 fights at 39-68 s **with no harness hook at
  all** (`combat-data/arena-board-role.txt`), which is the proof that the role gate is the whole story. Ordered
  directly (`shuttle.AI.OrderTroopToBoardShip(target)`) they board at once, so an absent `Boardings[]`
  measures the missing order, not the design. Env-gated hook: `STARDRIVE_COMBAT_BOARD=1` in
  `DriveBoarding()` (`CombatDataCollectionTests.cs`) scrambles the bays, calls `TryAssaultShipCombat()`,
  then orders each shuttle itself; `=2` also dumps every gate to `board-diag.txt` in the game folder.
* **Six marines cannot clear five carriers, and the bays are paid for out of the guns.** One marine per
  ship, six aboard, refit waves adding one or two: at most two captures a fight, four enemies keep flying,
  the clock runs out on a draw, and the torpedoes that used to kill them are gone. Boarding has to be the
  last blow on a fleet already stripped, not the whole plan.

**Measured: boarding a cruiser at our own tech needs EMP and a minute of survival (2026-11-29).** CV17 is
**10,970** research (CV16 9,870, `FA1` 1,960), so it was flown against three stock cruisers at that level:
`Blockade buster mk3-d` 10,080, `Apollo mk1-b` 10,580, `Blockade buster mk4-a` 11,230. Unaided, **0 captures
in 20 and 13 losses**: those cruisers carry `MechanicalBoardingDefense` **50**, against the **30** of the
`Neutron Mk1` that CV17 took 5 of 6 earlier, and the dice never beat 50. `LLM Kestrel CV19` = CV17 with both
`LRMmk1` (2x2) replaced by `EMPTurret2x2` and the `ArmoredMissile` by `AdvancedCellMed` - an EMP shot draws
**800** and CV17's store was **400**, so the turrets gated `OneTimeFireEfficiency|Critical` until the cell
went in - captures **`mk3-d` 2 of 6, at 55 s and 80 s**, and 0 of 6 against `Apollo` (2 troops aboard) and 0
of 8 against `mk4-a` (which kills CV19 every time). The rule is in `Ship_Troop.cs`: attackers roll
`Strength` x `BoardingStrength`, mechanical defence rolls 50 % per point (**20 % when EMPed**, `EMPBDisabled`),
and the defence damages landed troops first, so a capture needs EMP, no defending troops, and 60-90 s of
survival. Swap routes: `combat-data/arena-cap-cruiser.txt` (unaided), `arena-cap19.txt` (EMP), runs
`sdrun-capcru` and `sdrun-cap19`.

**Measured: practising on the one cruiser that falls stops at ~43 % (2026-11-29).** Best build `CV20` =
CV19 with the 2 `OrdnanceLocker` (2x2) swapped for `MarineBarracks2x2` - **8 marines, 4 bays, FA1 wing, 2
EMP turrets, 11,100 research** - took `mk3-d` **13 of 30** fights, captures at 30-80 s. Nothing else moved it:

* **Bays are not the limit.** CV20 (4 bays) landed 79 troops in 10 fights, CV21 (8 bays, wing traded away)
only 68 for 4 captures in 10. Landing *simultaneity* sounds like the lever and is not; bays reload at
`HangarTimerConstant` 30 and the shuttle pool is what runs dry.
* **EMP is not the lever either.** CV24 = CV20 with `LRMmk1` back in the EMP slots took **5 of 10**, and the
target's `Samples` show no stun gap - `EmpCannon` fires and connects (2-26 shots per fight) but a cruiser's
EMP tolerance absorbs it. EMP only helps if it actually sets `EMPDisabled`, which drops the defence roll to
20 %.
* **Troop count is capped by cells, not by intent.** The `LightCarrier` hull is 20x36 and the design uses
418 of the cells that accept modules; **two free cells remain**, and no 2x3 or 2x2 block of armour filler
accepts a `TroopAssaultBay` or `MarineBarracks2x2` (`mkdesign.fits`), so 8 marines is the ceiling. A player
Space Marine is 10 Strength at 45 dice and the empire's troop is fixed, so the attack pool cannot be
upgraded from the design side.
* **The failures are pool exhaustion, not time.** Every miss was a 600 s timeout with our hull at 0.61-0.63
and their defence still up: all 8 marines were dead, so nothing could strip the defence and nothing could
land. `RepairMechanicalBoardingDefense` only runs `if (!InCombat)`, so defence never comes back during the
fight - the race is purely "strip 50 before the pool dies", which the dice win ~40 % of the time.

Specs `arena-cap2021.txt`, `arena-cap24.txt`, `arena-cap20.txt`; runs `sdrun-cap2021`, `sdrun-cap24`,
`sdrun-cap20`. Do not reopen this as a consistency question without a bigger troop pool or a working stun.

**Boarding defence is a pool of control points, and 50 is a wall of about six marines (2026-11-29).** What
boarding has to strip is not armour, troops or power: it is `CurrentMechanicalBoardingDefense`, summed in
`ShipStats.cs:103` from **`Active` and `Powered` command modules only** - `Bridge` 30 (2x2), `Cockpit` 10
(1x1), `CIC` 50 (4x4), floored at **1** for a hull with no command module (`Ship_Initialize.cs:787`). Two
consequences decide the design:

* **It cannot be switched off from outside.** `Powered` is the conduit graph (`Ship_PowerCalc.cs` 203-220),
  recomputed at spawn and on `OnModuleDeath`, not `PowerCurrent`; draining the enemy's power store leaves
  every point of defence rolling. Only destroying the module removes its points, and
  `RepairMechanicalBoardingDefense` is gated `if (!InCombat)` (`Ship_Repair.cs:98`), so inside a fight the
  pool only goes down. It is a one-way race, and that is what makes extra boarders add up.
* **Each point must be beaten separately.** Every landed troop rolls `Strength` dice at `BoardingStrength` %
  per boarding round; each success takes 1 point off the pool, and points past 0 kill defending troops
  (`Ship_Troop.cs` 408-430). A player `Space Marine` is 10 x 45 % = **4.5 points a round**. The defence
  rolls `50 - attacker level` % per remaining point (**20 % when `EMPDisabled`**), each success taking 1
  `Strength` off a landed troop. Against a pool of 20 or more a landed marine dies in its first defence
  round (0.5 x 20 = its whole 10 `Strength`), so its contribution is the one attack it got in first - the
  pool, not the clock, decides a boarding.

**Measured: the wall sits at six marines per 50 defence (2026-11-29).** `CV26` flew `mk3-d` (defence **50**)
20 times, both seats, landing 4-8 troops a fight. In the player seat, which lands `Space Marine`s, **every
fight that landed 6 or more captured (5 of 5) and every fight that landed 5 or fewer did not (0 of 5)**; the
enemy seat lands `Owlwok Infantry` (7 Strength) and sits at 4 of 10 with overlapping landings. The working
rule is **~8 defence points per marine you want to stop**:

| command fit | cells | defence | marines it holds |
|---|---|---|---|
| none (floor) | 0 | 1 | 0 - the first marine through takes the ship |
| `Cockpit` | 1 | 10 | 1, and only across two rounds |
| `Bridge` | 4 (2x2) | 30 | 3-4 |
| `Bridge` + 2 `Cockpit` (`mk3-d`, `mk4-a`) | 6 | 50 | **5-6 - measured** |
| `CIC` | 16 (4x4) | 50 | same 5-6, in one module |
| `CIC` + `Bridge` | 20 | 80 | 9-10 |

**How many boarding ships, then.** The pool is cumulative and never repairs, so boarders add their landings
rather than compete. One Kestrel (4 bays, 8 `MarineBarracks2x2`) lands 4-8 troops, mean 6.0 over 600 s; at 8
defence points a marine that is one 50-defence cruiser per ~1.3 ships:

| target | defence | ships, arithmetic |
|---|---|---|
| `Apollo mk1-b` | 30 + 2 defending troops | 2 |
| `Blockade buster mk3-d`, `mk4-a` | 50 | 2 |
| any `CIC` fit | 80 | 3 |

That table is arithmetic, not a flight: the arena spawns one hull a side, so 2-v-1 is not flyable today. The
practical cap is that the target also shoots the boarder (`mk4-a` kills CV19 in every flight, so the second
ship has to survive the approach, not merely land).

**Siphon does not help boarding, and the code says why (2026-11-29).** `LLM Kestrel CV26` = CV20 with the two
`EMPTurret2x2` replaced by `SiphonBeamTurret2x2` in the same 2x2 cells - one knob, research **10,400**
against 11,100, gate clean (completion 99, coverage 195 %, 6 weapons) - took `mk3-d` **9 of 20** (5 in the A
seat, 4 in B) against CV20's 13 of 30: the same rate, for 700 fewer points. It has no path to the defence
pool. `CauseSiphonDamage` is called only from `CauseSpecialBeamDamageToShield` (`ShipModule.cs:1085`), the
beam's `DamageAmount` is **0**, and its `PowerDamage` is unset, so a `SiphonBeam` does no module damage,
drains no power store and only moves shield power into ours; the defence pool is `Powered` wiring, not the
store. `IonBeamTurret2x2` (`PowerDamage`) is the one drain that touches the store, and it silences guns, not
boarding. `SiphonBeamTurret2x2` also costs **400/s** of *our* power per turret
(`BeamPowerCostPerSecond`), which is the only thing it changes. Spec `arena-cap26.txt`, run `sdrun-v26`.

**A boarder's own defence is its marines, not its cockpit (2026-11-29).** `CurrentMechanicalBoardingDefense`
is only half of it: `TroopCombatDefenseTurn` also rolls every **troop still aboard** at its
`BoardingStrength` per point of `Strength` (`Ship_Troop.cs` 393-396), so a hull's real defence is
`mechanical + TroopBoardingDefense`. Both numbers are in the arena JSON at spawn - the `CV26` run measures
them:

| ship | mechanical | troops aboard | troop defence | total |
|---|---|---|---|---|
| `LLM Kestrel CV26`, player seat | 10 (one `Cockpit`) | 8 `Space Marine` (10) | 80 | **90** |
| same hull, Cordrazine seat | 10 | 8 `Owlwok Infantry` (7) | 56 | 66 |
| `Blockade buster mk3-d` | 50 (`Bridge` + 2 `Cockpit`) | 0 | 0 | 50 |

So "a `Cockpit` is one marine" is true of an **empty** Kestrel, not of the hull as flown: 8 troops at 45 %
roll about **36** successes in the first defence round, which deletes a single landed marine before it takes
anything. The boarding carrier's real exposure is the reverse side of its job - every marine it launches at
`HangarTimerConstant` 30 is 10 points of its own defence that has left the building, so a hull that has emptied
its bays is back to `Cockpit` 10 and one marine from capture. In the 20 `CV26` flights no Kestrel was ever
taken (all 9 `Boardings[]` records are `mk3-d`), so the empty-hull case is arithmetic, not measured. Design
consequence: a boarding ship cannot also be its own garrison unless it keeps a marine home, and a second
barracks' worth of troops is defence before it is offence.

**EMP is a rate race against a 550-point tolerance, not a shield problem (2026-11-29).** Both gates are in
code:

* **Shields are per module, not a ship-wide pool.** `HitsShields` is an instance test - `ShieldsAreActive =>
  Active && ShieldPower > 1f` on the plate being hit (`ShipModule.cs:254`, `:832`) - so EMP lands on any plate
  whose own shield power is 0 or 1 even while six other shield modules are up, and a shot that meets a live
  plate's shield does **no EMP at all** (`:966`). The tooltip says it plainly: "useful for disabling enemy
  ships, provided their shields are down" (`GameText.yaml` 4583). `ShieldPenChance` is rolled per projectile
  (`Weapon.cs:688`) and is the only way through: `EmpCannon` **45 %**, `DualEmpCannon` 55 %, `EmpTorpedo` **0**.
  So "tear the shields down first" is not a precondition for EMP on a bare plate - it doubles the output on
  the plates that are actually shielded. Beams have no `EmpDamage` path at all.
* **Tolerance and recovery are flat numbers, not percentages.** `EmpTolerance = SurfaceArea +
  BonusEMPProtection` (`Ship.cs:418`), `EMPDisabled = EMPDamage > EmpTolerance` (`:538`), and `EMPDamage`
  decays **60/s** on high alert, 1200/s otherwise (`:421-423`; `OnHighAlert` is 10 s, refreshed every combat
  tick). The protection is carried by the same modules that give boarding defence - `Cockpit` 20, `Bridge`
  200, `CIC` 400 (`ShipStats.cs:92` sums them) - so tolerance = hull area + command protection:

| target | `SurfaceArea` | EMP protection | **tolerance** | combat shield regen |
|---|---|---|---|---|
| `Blockade buster mk3-d` | 310 | 240 (Bridge 200 + 2 Cockpit) | **550** | 160/s |
| `Blockade buster mk4-a` | 310 | 240 | **550** | 155/s |
| `Apollo mk1-b` | 420 | 200 (Bridge) | **620** | 90/s |
| our `LLM Kestrel` | 420 | 20 (Cockpit) | **440** | 0 - no shield module is actually placed |
| any `CIC` fit | 310 | 400 | **710** | - |

* **A stun is a rate race, and two 2x2 turrets cannot enter it.** `EmpCannon` is 100 EMP a shot every 4 s =
  **25 EMP/s** a mount, `DualEmpCannon` 250 / 4 s = 62.5, `EmpTorpedo` 4,500 in one hit. Against **60/s** of
  recovery what counts is `25N - 60`:

| EMP fit | EMP/s | net | time to 550 |
|---|---|---|---|
| 1 x `EMPTurret2x2` | 25 | -35 | never |
| 2 x `EMPTurret2x2` | 50 | **-10** | **never** |
| 3 x `EMPTurret2x2` | 75 | 15 | 37 s |
| 4 x `EMPTurret2x2` | 100 | 40 | 14 s |
| 5 x `EMPTurret2x2` | 125 | 65 | 8.5 s |
| 2 x `EMPTurret3x3` | 125 | 65 | 8.5 s |
| 1 x `EMPTorpedo` | 4,500 a hit | - | instant, and holds (4,500 - 550) / 60 = **66 s** |

  Those times assume every shot lands on a plate whose own shield is flat; with shields up only the
  penetrating share counts (3 x 2x2 is really 33.75/s) and none of them gets there. That is why CV24's
  two-turret EMP fit moved nothing (5/10 against CV20's 13/30) with shots connecting 2-26 a fight: **two
  turrets are below the floor by design, not by luck.**
* **A stun is total, so it is worth chasing with the right count.** `EMPDisabled` stops `Weapons[i].Update`
  (`Ship_Update.cs:1196`), the whole AI update (`UniverseObjectManager.cs:546`), engines
  (`ShipEngines.cs:65`), regeneration (`Ship_Repair.cs:94`), and drops the boarding defence roll to **20 %**
  (`Ship_Troop.cs:388`). A stunned cruiser neither shoots the shuttles nor rolls half its defence.
* **Siphon is 221 shield/s a turret, and only on shielded plates.** A beam ticks at 60 Hz (`Beam.cs:279`,
  `damageModifier = FixedTime * 60`) for `BeamDuration` 2 s every `NetFireDelay` 6.5 s, so `SiphonBeam`'s 12
  is **1,440 a volley = 221.5/s**; `CauseSiphonDamage` runs only in the `damagingShields` branch, per module,
  and the drained power goes to our `PowerCurrent` (we have no shield to feed). `mk3-d` is 25,100 across 7
  bubbles (5 x 4,300 + 2 x 1,800) at **160/s** regen, so `25N - 160`:

| siphons | net shield/s | time to flat |
|---|---|---|
| 1 | 61 | 411 s |
| 2 (CV26) | 283 | 89 s |
| 4 | 726 | 35 s |
| 6 | 1,169 | 21 s |

* **75/25 is the losing ratio, and the wrong way round.** 23 % EMP on an eight-mount fit is two 2x2 turrets
  = 50 EMP/s, under the 60/s floor: it can never stun, no matter what the siphons do. The EMP share has to be
  at least **3 of 8 mounts (37.5 %)** to stun at all and **4 of 8 (50 %)** to stun inside a boarding window
  (14 s). The workable split at this hull is **3 EMP + 5 siphon**: 37 s to 550, and 21-27 s for five siphons
  to flatten 160/s of regen over 25,100, so the stun lands around 35-45 s and then holds while the marines
  land. Cells: 8 x 2x2 = 32 against the 2 mounts CV20 carries - it costs both `FighterBay`s (24 cells) and
  the `MicroTorpedo` row, i.e. the FA1 wing. Power: 5 siphons at 123/s average plus 3 EMP at 200/s is
  **1,215/s against `PowerFlowMax` 1,240**, so it flies only on the siphon refund or another cell of reactor.
* **`EmpCannon`'s `SiphonDamage` 1200 is dead data.** `CauseSiphonDamage` takes a `Beam`
  (`ShipModule.cs:1085`) and is called only from `CauseSpecialBeamDamageToShield`, so a projectile's
  `SiphonDamage` is never applied. CV20's EMP slots siphoned nothing; CV26 against CV20 was EMP alone against
  siphon alone, which is why the two rows agreeing means both are the same nothing.
* Worth a flight rather than a fit: `EMPTorpedo` is **4,500 EMP a hit**, eight times `mk3-d`'s tolerance, in a
  2x5 module - but 4,200 range, speed 400, 15 ordnance a shot and interceptable. One tube stuns where five
  cannons cannot.

**A stun cuts the boarding load from six marines to four, not to one (2026-11-29).** `mechanicalDefenseChance`
is the only term EMP touches (`Ship_Troop.cs:388`): 50 becomes 20, so the pool deals 0.2 damage a point a
round instead of 0.5. Model that faithfully - 10-`Strength` marines, `BoardingStrength` 45, pool 50, level 0,
5 s rounds (`TurnTimer`), 40,000 trials an entry - and the 50 % column must reproduce the measured wall before
the 20 % column is worth anything. It does: 4 marines 32 %, 5 marines 98 %, and 6 or more certain, against the
arena's measured "6 landings capture, 5 or fewer never".

| marines landed together | no EMP (50 %) | **EMPed (20 %)** | capture time, EMPed |
|---|---|---|---|
| 1 | 0 % | **0 %** | - (dies in round 2, having taken 5 of 50) |
| 2 | 0 % | 0.1 % | - |
| 3 | 0 % | **67 %** | 6 rounds = 30 s |
| 4 | 32 % | **99.9 %** | 4 rounds = 20 s |
| 5 | 98 % | 100 % | 3 rounds = 15 s |
| 6 | 100 % | 100 % | 2 rounds = 10 s |

Against other pools at 20 %: 30 defence falls to 2 marines (88 %) and 3 certain; an 80-defence `CIC` fit still
needs 5 (85 %) or 6 (certain). So:

* **One trooper is not a boarding party at any defence.** Its 4.5 attack a round takes 5 points off a 50 pool
  before the defence round deletes it - 10 % of the wall for 100 % of one marine.
* **Four is the number to build for**, because 4 `TroopAssaultBay`s put 4 in the air at once and 99.9 % at
  pool 50 means the stun, not the dice, decides. Three works but is a coin-flip-and-a-bit at 67 %.
* **The stun has to outlast the boarding:** 20-30 s for 3-4 marines. One `EMPTorpedo` hit (<= 66 s of
  `EMPDisabled`) covers it; cannons have to keep firing, because the 60/s decay lifts the stun the moment they
  stop.
* **This is what makes the EMP fit worth its cells:** the load drops from 6-8 marines to 4, so a stun build
  can trade `MarineBarracks2x2` cells for EMP mounts and still board more reliably than CV20 ever did. The
  model does not credit the other half of a stun either - a disabled target stops firing at the shuttles
  (`Ship_Update.cs:1196`), so the real odds are at least these.

**Benchmark: the best vanilla cruiser the budget allows wins nothing (2026-11-29).** `Blockade buster mk4-a`
is the most expensive stock Terran cruiser inside the allowance - `Terran/LightCruiser`, **11,230** of the
11,610 points, gate completion 100, 10 weapons, 310 slots, 2,199 mass, `stl` 185, `gunRange` 13,000, and only
`ordMax` **528** (`ammoTime` 121 s). Against the five stock light carriers, 20 fights at `SECONDS_LIMIT=600`
and both seats: **0 W / 17 D / 3 L**, our hull 0.57 against theirs 0.80, and it **ran dry in 18 of 20 at a
median of 230 s** (`combat-data/arena-bcruiser.txt`, `sdrun-bc4`). It outranges nothing - the carriers reach
18 km - but it closes anyway and the magazine, not the hull, ends the fight. Any custom hull at this budget
has to beat that row to be worth the design time, and the row says the same thing CV13 and CV15 said: rounds
in the locker decide these fights.

**Measured: removing the fighter bays turns the hull into a four-star boarder (2026-11-29).** `LLM Kestrel
TA1` = CV20 with all four `FighterBay` (48 cells) out and eight more `MarineBarracks2x2` plus 16 armour in:
**16 marines, 4 `TroopAssaultBay`**, role `troopShip` (so the 7,500 hangar floor is gone), completion 99,
1,240 flow / 760 demand, gate clean apart from CV20's inherited `SlowWarp`. Against the same three cruisers
at 600 s, both seats: `Blockade buster mk3-d` **40 of 40** (CV20 13/30), `mk4-a` **29 of 30** (CV19 0/8),
`Apollo mk1-b` **0 of 30**. Captures at 50-120 s, one 327 s outlier; median 9-16 landings a fight.

* **Troop count is the lever, not bays.** Swapping four barracks back for two more bays (6 bays, 12 marines)
dropped `mk3-d` to **16 of 20**, and that 12-marine fit landed 23 troops on `Apollo` and still took nothing.
The 16-marine fit wins because a 4-6 marine wave lands at once.
* **Apollo is the wall this hull cannot climb.** Its 2 defending troops add 20 Strength to a 30-point
mechanical pool - 50 points, about 27 defence successes a round - so a 4-marine wave dies before it strips
anything; and the 6-bay fit that did land 10+ troops lost the parent instead (our hull at 32 % and out of
combat by 100 s). Eight simultaneous marines would clear it on paper (36 attack a round against 27), but
shuttle losses in the approach keep the real wave below that.
* **The two `EMPTurret2x2` in this fit never fire.** `EmpCannon` is 5,500 range against an `Artillery` hold
of 12,600, and two turrets are 50 EMP/s against the 60/s decay anyway, so the stun half of the ship is still
dead. `EmpTorpedo` has no ship module in the tree - weapon data only - so there is no instant stun to fit.

**Measured: what the corpus carries, and what TA1 does to it (2026-11-29).** A scan of all 1,315
non-prototype `.design` files (1,965 with prototypes) sums each hull's boarding package from `TroopsSupplied`
and `MechanicalBoardingDefense` (`Cockpit` 10, `Bridge` 30, `CIC` 50, `MeteorPart` 100; every ship floors at
1): **749 carry no troops, 566 carry at least one (43 %)**, of those 261 carry 1-2, 76 carry 3-5, 141 carry 6-8,
59 carry 9-12, 27 carry 13-20 and two carry 48. Apollo's package is 2 troops x 10 + 30 = **50 points, which 574 designs
(44 %) exceed**; 307 exceed 100 and 37 exceed 200. The break-even wave is `troops + mech/10` marines, so Apollo
needs 5, a 6-troop carrier 9, and `Quark Troopship` (20 troops + 50) 25 - past the 16 this hull holds.

Ten opponents, 10 flights each, both seats, 600 s (`combat-data/arena-ta1-survey.txt`, `/mnt/fire/sdrun-ta5`):

| opponent | package | captured | landed | our hull | their hull |
|---|---|---|---|---|---|
| `Venom mk1` (Opteris frigate) | 0 + 10 | **10 / 10** | 10 | 1.00 | 1.00 |
| `Dodaving mk2-a` (Cordrazine battleship) | 2 + 30 | 1 / 10 | 8 | 0.54 | 1.00 |
| `Apollo mk1-b` | 2 + 30 | 0 / 10 | 10 | 0.35 | 1.00 |
| `DeathScythe mk2` (Draylok support) | 0 + 10 | 0 / 10 | **0** | 0.86 | 0.71 |
| `Crimson Night mk2-d` (Draylok bomber) | 6 + 30 | 0 / 10 | 0 | 0.50 | 1.00 |
| `Quark Troopship Mk1` | 20 + 50 | 0 / 10 | 0 | 0.68 | 1.00 |
| `RazorLeaf mk3-d` (Pollops carrier) | 0 + 30 | 0 / 10 | 0 | 0.29 | 1.00 |
| `Ralyeh Salvage Ship Mk3` | 0 + 50 | 0 / 10 | 0 | 0.53 | 1.00 |
| `Opteris Station mk2-a` | 8 + 120 | 0 / 10 | 0 | 0.27 | 1.00 |
| `Yamamoto Colider mk2` (Kulrathi capital) | 18 + 110 | 0 / 10 | 0 | 0.34 | 1.00 |

* **Six of the ten rows were never boardable, and it is a role gate, not a hull trait.** `RoleName` numbers
`station` 4, `troopShip` 10, `support` 11, `bomber` 12, `carrier` 13, then `drone` 17 - and every zero row
sits under it: `DeathScythe` and `Ralyeh Salvage Ship Mk3` (`support`), `Quark Troopship` (`troopShip`),
`Crimson Night` (`bomber`), `RazorLeaf` (`carrier`), `Opteris Station` (`station`). Telemetry agrees exactly:
**0 `TroopAssaultBay` launches in 10 flights against each of them**, while all four targets above the line
launched (`Venom` 27, `Yamamoto` 33, `Dodaving` 89, `Apollo` 112). The salvage ship is not special -
`CanBeBoardedBy` restricts only the design literally named `Salvage Platform` (a pirate-held derelict marker),
while `Ralyeh` is refused because its `Role=support` falls below `drone`, exactly like a carrier or a bomber.
So a boarding hull's target list is **corvette and up**; everything the game files under support, carrier,
bomber, troop ship or station cannot be boarded by the AI at all, however soft its defence.
* **The wall is delivery, not defence.** `Yamamoto Colider mk2` is the one genuine delivery failure above the
role line: 33 shuttle launches, **zero** landings in 10 flights, both hulls alive at 34 % / 100 %. Shuttle
attrition in the approach, not the dice, is what stops a legal target. A soft target that the AI refuses to
engage is boarded no more often than a hard one.
* **Capture happens only where the target cannot shoot back.** 10 of the 11 captures in 100 flights are
`Venom` (median 42 s); the same 50-point package as Apollo took 1 of 10 on `Dodaving` and 0 of 10 on Apollo,
so hull shape and approach matter as much as the dice.
* **TA1 is not a warship.** 65 of 100 flights ended with our hull destroyed (Apollo, Yamamoto and the station
10 of 10 each) and no flight ever destroyed an enemy hull; median hull left was 0.27-0.68 against every armed
opponent.
* **A fleeing target is uncapturable:** 5 of 10 `RazorLeaf` flights ended with it at warp.
* **Nothing boarded us** - 0 `Boardings` rows against our design in 100 flights, so the 16 marines are a
garrison, not a shield.

**Measured: the flak turret is a range anchor, not a damage source (2026-11-29).** Three arms, four
opponents x 20 flights each, both seats, 600 s (`combat-data/arena-ta1-flak.txt`, `/mnt/fire/sdrun-ta1flak`):
`LLM Kestrel TA1` (Artillery, baseline), `LLM Kestrel TA1 SR` (stance `ShortRange`, EMP kept) and
`LLM Kestrel TA1 Flak SR` (same stance, the two `EMPTurret2x2` swapped for two `FlakTurret` in the same
2x2 cells - one knob).

| arm | stance | park | captures / 80 | landings | median L | flak shots |
|---|---|---|---|---|---|---|
| `TA1` | Artillery | 12,600 | 20 (Venom only) | 56 | 4.32 | 0 |
| `TA1 SR` | ShortRange | **12,600** | 20 (Venom only) | 59 | 1.13 | 0 |
| `TA1 Flak SR` | ShortRange | **4,050** | **30 (Venom 20, Apollo 10)** | 114 | 1.34 | 4,321 |

* **The mechanism is `WeaponsMinRange`, and it only counts damage-dealing guns.** `UpdateWeaponRanges`
  (`Ship.cs:1103-1126`) builds its range array from `ActiveWeapons` = `DamageAmount > 0.1 && !TruePD
  && Ordinance >= OrdnancePerShot`, then `CalcDesiredDesiredCombatRange` returns `WeaponsMinRange * 0.9f`
  for `ShortRange` (`Ship.cs:1149`). TA1's `ArmoredTurret` is in `ModuleUIDs` but **has no grid line** (0
  placed), so before the swap the only counted gun is the four `MicroTorpedo` at 14,000: min = max =
  14,000 and `ShortRange` parks at 12,600, identical to `Artillery`. `EmpCannon` is 0 damage, so two EMP
  turrets can never anchor a stance - a `ShortRange` fit without a real short gun is `Artillery` with a
different label.
* **Adding `FlakTurret` (191 damage, 4,500) drops the park to 4,050** and the ship arrives: closest
  approach median 450 units in both SR arms, but only the flak arm lands (5-6 landings, capture at 19 s).
  `Apollo mk1-b` - 0/40 for every earlier TA1 fit - is taken **10 of 20**, all 10 in the player seat
  (0 in the Cordrazine seat, whose troop is weaker); both EMP arms are 0/20. `DeathScythe mk2` and
  `Ralyeh` stay at 0 in all three arms, so the flak did not touch the shuttle-attrition wall.
* **What it does not buy: the exchange.** Median L is 1.34 for flak against 1.13 for the same hull
  without it (Artillery 4.32). The flak's 812 k absorbed over 80 flights is real (§9.4: 191 per hit at
  4,500) but it is a 2,500-4,500 band gun; a brawler still wants `ArmoredTurret` (185 dps in the same 4
  cells for 700 mass against flak's 91 dps for 24). Its 2,400 hp and 6 cost are the other half of the
  trade.
* **The 3x3 `FlakTurret3x3` is not a live option at all.** Its `<UnlockedMod>` block is **commented out**
  in `Technology/Ballistics/KineticWeapons.xml`, so no empire can research it (the earlier rare-tech
  census read the commented lines as an unlock - corrected here), and the LightCarrier hull has **zero**
  free 3x3 blocks of `O`/`IO` cells once TA1 is packed. `DualFlak` is also `Tag_Intercept=false` (not PD)
  and its 16-unit `ExplosionRadius` only just reaches the lateral-splash branch (`>= 16f`,
  `Ship_ModuleGrid.cs:630`, `LateralSplashFraction` 0.5).

### Reading it back

| what | hook | arena json |
|---|---|---|
| a hull taken by boarding | `CombatTelemetry.OnShipBoarded(ship, from, to)` | `Boardings[] { Side, Design, From, To, At }`, index `captures` |
| a troop landed on a hull | `CombatTelemetry.OnTroopLanded(troop, ship, null)` | `TroopLandings[] { Hull, HullSide, Hostile, Troop, Strength, At }`, index `troopLandings` / `hostileLandings` |
| a troop landed on a planet | `CombatTelemetry.OnTroopLanded(troop, null, planet)` | n/a in the arena (no planets) |
| a colony taken by invasion | `CombatTelemetry.OnPlanetCaptured(planet, from, to)` | n/a in the arena |

The landing hook fires only when a troop moves between hulls or lands from one — the spawn load and a
re-landing on its own hull are not landings. `Hostile` in the row is the one flag to filter on: `true` is
a boarding landing, `false` is a friendly rebase or a recovered shuttle. The spawn snapshot also carries
`TroopCount`, `TroopCapacity`, `MechanicalBoardingDefense`, `TroopBoardingDefense` and `TroopBays`, so a
flight can be read without guessing what the hull brought.
