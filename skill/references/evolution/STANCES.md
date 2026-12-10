# Combat stances: what the code actually does

Read from `Ship_Game/AI/CombatTactics/*`, `Ship_Game/AI/ShipMovement/CombatManeuvers/CombatMovement.cs`
and `Ship_Game/Ships/Ship.cs` on 2026-11-28. Everything in *Code* sections is a fact about the
source; everything under **Measured** comes from an arena round and names the run.

## 1. The stance picks one number: `DesiredCombatRange`

`Ship.CalcDesiredDesiredCombatRange(ranges, state)` runs on spawn/when the stance changes and is the
only place a stance touches the ship's geometry. `ranges` are the actual ranges of **active, damage-
dealing** weapons - utility, repair and true-PD weapons are excluded:

| state | DesiredCombatRange |
|---|---|
| `Artillery` | `WeaponsMaxRange * 0.9` |
| `GuardMode` | `WeaponsMaxRange * 0.9` |
| `HoldPosition` | `WeaponsMaxRange` |
| `ShortRange` | `WeaponsMinRange * 0.9` |
| `AttackRuns` | `WeaponsAvgRange * 0.9`, then overridden to `WeaponsMaxRange * 0.8` by the plan |
| `AssaultShip` | `WeaponsAvgRange * 0.9` |
| `BroadsideLeft/Right`, `OrbitLeft/Right` | fall through to the default: `WeaponsAvgRange * 0.9` |
| `Evade` | `UnarmedRange` = 10,000 (it runs) |
| `None` / `OrbitalDefense` | no combat movement |

Three consequences that drive everything else:

* **`ShortRange` is the only stance keyed to the *minimum* range.** It is the "everything fires at
  once" stance: it drives the ship inside its shortest gun, so every longer gun is comfortably in
  band. It pays for that in closing time and in standing inside the enemy's reach.
* **`Artillery` is keyed to the *maximum*.** A mixed loadout therefore parks where only the longest
  gun reaches. The short guns do not fire, and - worse - the ship has paid tonnage and power for
  them.
* **Broadside and Orbit are keyed to the *average*,** not the max. That is a third regime: a
  broadside ship with one long gun parks *inside* that gun's reach and outside a pure-max standoff.
  Same ship, same guns, different stance, different fight.

`AttackRuns` is the only stance that re-decides its range every frame (`WeaponsMaxRange * 0.8`), and
it is the only one that intends to leave.

## 2. What each plan does with that number

**Artillery** (`Artillery.cs`). Face the target, reverse-thrust to hold station.
`maxDistance = DesiredCombatRange - ceil(Radius/10)`, `minDistance = max(range-500, range*0.9)`,
both clamped up to the collision distance `ourRadius + targetRadius` (+150). It starts braking when
the remaining gap to standoff is within `1.2 * GetMinDecelerationDistance(closingSpeed)`, so it
coasts to a stop at the standoff instead of ploughing through it. Too close ⇒ reverse. It
**never disengages** (`AllowDisengage => false`): the anti-chase turn-and-burn fights its own
face-the-target logic and drives the ship into the enemy.

**ShortRange** uses the same Artillery plan. The only difference is the number it holds.

**HoldPosition** (`HoldPosition.cs`). Reverse-thrust to a stop, rotate onto the lead point, and
never translate again. Because it is keyed to max range it starts shooting at the extreme edge of
its reach and then loses the range race as the other ship closes. It is a turret emplacement, not a
ship.

**AttackRuns** (`ShipAI.AttackRun.cs`). Three states: `Strafing` → `Disengage1` → `Disengage2` →
`Strafing`. Strafing flies at an offset attack point, `target.Position + targetFacing.Rotated(±90°) *
targetRadius` - i.e. over the *side* of the hull, not into the nose. Inside 500 it stops thrusting and
just points at `Target.Center`. It disengages when it is not firing at its main target (the gate
`IsFiringAtMainTarget && !EnginesKnockedOut` returns "keep going"), when it is inside
`OwnerRadius + TargetRadius`, when it is closer than 25 % of its desired range, or when it would
overshoot during the current weapon cooldown (`InterceptSpeed * cooldown > distance`). Disengage1
flies to a point `(0.25*range + spacer)` off the target's rotated axis; on arrival it picks a new
attack quadrant (left or right) and does Disengage2 out to `maxSTL * maxCooldown`, then re-enters.
This is the only plan with a rear arc by design: after a pass, the ship is pointing away from the
target and re-approaching from a new quarter.

**Broadside** (`BroadSides.cs`). Stops, then rotates to hold the target 90° off the nose; drift is
cancelled with reverse thrust. It does not orbit - it pivots on the spot, so a broadside ship
presents one flank and its forward guns are pointed at nothing.

**Orbit** (`OrbitTarget.cs`). Maintains the desired range on a circle around the *predicted* target
position, thrust-capped at 300 so it cannot overshoot the orbit point. Good for a rotating mount set,
poor for a ship that needs a fixed nose on target.

**Evade** (`Evade.cs`). Runs 7,500 units directly away from the average hostile direction. It has no
weapon logic at all; a ship in Evade that shoots does so by accident of the rotate-to-aim in other
plans.

## 3. Shared movement layer (`CombatMovement`)

* `SpacerDistance = ourRadius + targetRadius`, recomputed every frame. Every "too close" test is
  relative to it.
* `TargetIsMighty = (target.TotalDps * 5) / ((ourShieldMax + ourArmorMax) * healthPercent) >= ratio`
  - the AI's own read of "that thing outguns me".
* Anti-chase disengage: when the ship cannot catch its target (speed ratio < 1 and distance ratio >
  0.9) and it is level 2+, or a mighty target is chasing it, non-Artillery plans turn sideways and
  burn away. `AllowDisengage` is `true` for everything except Artillery.
* `ChaseStates` needs both ships moving and roughly aligned; a stationary target is never "chased",
  so a standoff ship against a HoldPosition target never enters the chase branches.

## 4. What this means for weapon layout (analysis, before measurement)

1. **A short-range gun on an Artillery ship is dead tonnage.** It sets nothing, because max dominates
   - and it does not even set the minimum, because `minDistance` is `range - 500` clamped to 0.9× the
   *desired* range, not to the shortest gun.
2. **A long-range gun on a ShortRange ship is free damage** - it is inside its band the whole time -
   but the ship still has to close to the *shortest* gun to fire everything, which is a pure loss
   against anything that out-ranges it.
3. **Mixed loadouts only make sense when the short gun is genuinely defensive** (PD or a
   close-in deterrent) *or* when the stance is `AttackRuns`, which ignores the average and flies to
   `0.8 * max` with a terminal pass regardless.
4. **`AttackRuns` is the only way to use a 1,000-range weapon on a ship that also has long guns**,
   because the terminal run closes to 500 independently of the weapons. That is the drive-by plasma
   question, and it is measurable: the hit log records the weapon, so we can count whether the
   thrower ever fired.
5. **Broadside is the one stance where flank placement pays**, because the ship holds 90° off the
   nose; every forward-facing gun is wasted and every side-facing gun gets a firing solution. Without
   facing control in the packer, today's prototypes cannot express it - see Limits.

## 5. Measured (rounds `arena-20261128-1005xx`, `-1006xx`, `-1007xx`)

Same hull, same four 9,100-range turrets, same seed, only the stance changed. Desired range 8,190 in
every row; exchange is dealt/taken.

| stance | fought at | vs stationary | vs b2c5 (9,100) | vs b3c6 (18,000) |
|---|---|---|---|---|
| Artillery | 5,969-6,030 | 1.00 | **0.48** | **0.18** |
| AttackRuns | 5,962-5,994 | 1.15 (WIN) | 0.44 | 0.00 |
| BroadsideLeft | 5,969-6,040 | 1.12 (WIN) | 0.38 | 0.00 |
| OrbitLeft | ~5,970 | 1.20 (WIN) | 0.38 | 0.00 |
| GuardMode | ~5,970 | 1.19 (WIN) | 0.36 | 0.00 |
| ShortRange | 5,970-6,090 | 0.69 | 0.34 | 0.00 |

Findings that correct the reading above:

* **No stance holds its desired range.** Every row fought at ~0.73x of the 8,190 it asked for. The
  plans overshoot the standoff and settle inside it. Treat `DesiredCombatRange` as an aim point, not
  a position.
* **Movement stances win the static fight and lose the closing one.** Orbit 1.20 and GuardMode 1.19
  beat Artillery 1.00 against a target that cannot respond; both lose to it badly (0.36-0.38 vs
  0.48) against one that can.
* **Only Artillery draws blood from a standoff ship** (0.18 vs 0.00 for every other stance): it is
  already inside its own gun at the 10,300 start, so it banks the approach window the others spend.
* **AttackRuns closes as designed**: against a stationary target the closest approach was 94 units
  (inside the hull), with 1,000-range plasma firing at a median 442 and a minimum of 24. Against the
  standoff ship it never got closer than 9,244 and dealt nothing - a run cannot cross the envelope.
* **Point-defence guns are excluded from the range calculation and never fire at ships**: four
  `AF_Repeater` (4,600, `TruePD`) left the desired range at exactly 0.9 x 9,100 and appear zero times
  in the hit log - including twelve fights against a missile ship (see `ARCHETYPES.md` §9). They exist
  for missiles only, and this telemetry cannot see an interception.


## 6. The range math, exactly (`Ship.cs:1141-1154`)

`DesiredCombatRange` is one `switch` on `CombatState`, computed from the battery's ranges:

| stance | formula | what decides it |
|---|---|---|
| `HoldPosition` | `WeaponsMaxRange` | the longest gun, no discount |
| `Artillery` | `WeaponsMaxRange * 0.9` | the longest gun |
| `GuardMode` | `WeaponsMaxRange * 0.9` | the longest gun |
| `ShortRange` | **`WeaponsMinRange * 0.9`** | the **shortest** gun |
| `AttackRuns` / `AssaultShip` / default | **`WeaponsAvgRange * 0.9`** | the **average** gun |
| `Evade` | `UnarmedRange` | not a firing stance |

`AttackRun.cs:36` overrides this with `WeaponsMaxRange * 0.8` while a run is executing.

Consequences that have now bitten twice in measurement:

* **A mixed battery changes the stance, not just the ship.** `ShortRange` is the only stance driven by the
  *shortest* weapon, so it is the only reliable way to force a close. Measured on the same hull with four
  4,600 `AF_Repeater` beside two 1,000 plasma: `AttackRuns` came no closer than **5,705** to the kiter, while
  `ShortRange` closed to **788** and spent 78 % of the fight inside 5,000.
* **PD is range-neutral, and so is anything else `TruePD`.** `Ship.ActiveWeapons` (`Ship.cs:1043`) filters
  `!w.TruePD` before the ranges are measured, so a `VulcanCannon` or `PDLaser` can never lengthen a stance -
  the S5 note holds for every stance. What does lengthen it is an **offensive** gun with long reach:
  `AF_Repeater` at 4,600 is a normal cannon (no `Tag_PD`, no `TruePD`), and four of them beside two plasma
  put the `AttackRuns` aim point at (4x4,600 + 2x1,000)/6 x0.9 = **3,060** instead of **900**.
* **The number is an aim point, not a position.** S5 measured ships fighting at ~0.73x their desired range.
  Use the formula to compare batteries and stances, not to predict the parking distance.

## Limits

* The packer (`mkdesign.py`) places by class and size, not by facing: there is no "rear mount" or
  "port battery" yet, so broadside and rear-vulcan layouts can be *priced* but not *built* honestly.
  Every design in this doc faces its guns the way the packer chose.
* Samples are recorded at 1 Hz, so "parked distance" is accurate to a second; hit events are exact.
* A 60 s arena cap means a standoff ship that kites may never be caught, which flatters Artillery.

## Broadside heading (code + measured)

`BroadSides.ExecuteBroadside` takes the direction to the target and rotates to a heading **perpendicular**
to it - `dir.RightVector()` for `BroadsideLeft`, `dir.LeftVector()` for `BroadsideRight` - then holds it
with `RotateTowardsPosition(..., 0.02f)` while reversing thrust. The chosen flank therefore stays pointed
at the enemy for as long as the tactic is executing; it is not a transient manoeuvre.

Measured on `LLM Wall Arty` (48 of 108 cells armour, wall at x=0,1, `BroadsideLeft`): **90 %** of absorbed
damage landed on armour against a 44 % random baseline. So under `BroadsideLeft` the **low-x flank faces
the enemy**; use `BroadsideRight` to present the x=4,5 flank instead.

Residual leaks (the other 10 %) are the approach and turn-in before the heading settles, plus module
explosions - not the steady-state posture.
