# M5 - how a combat stance sets the range a hull fights at

mechanism: M5
status: read
topic: combat-stance-movement (how `CombatState` becomes `DesiredCombatRange` and drives the combat AI)

**Engine.** A stance does not move a ship by itself. It (a) sets `Ship.DesiredCombatRange` via
`CalcDesiredDesiredCombatRange` (`Ship_Game/Ships/Ship.cs:1141-1154`) when weapon ranges are
recalculated, and (b) selects a `CombatMovement` tactic (`Ship_Game/AI/ShipAI/CombatAI.cs:40-80`)
whose `OverrideCombatValues` may **replace** that range for the actual maneuver. The two numbers
are not the same for every stance - that is the trap this file exists to catch.

```csharp
// Ship.cs:1141-1154
float CalcDesiredDesiredCombatRange(float[] ranges, CombatState state)
{
    if (ranges.Length == 0) return UnarmedRange;   // 10000
    switch (state)
    {
        case CombatState.GuardMode:    return WeaponsMaxRange * 0.9f;
        case CombatState.Evade:        return UnarmedRange;
        case CombatState.HoldPosition: return WeaponsMaxRange;
        case CombatState.ShortRange:   return WeaponsMinRange * 0.9f;
        case CombatState.Artillery:    return WeaponsMaxRange * 0.9f;
        case CombatState.AssaultShip:
        case CombatState.AttackRuns:
        default:                       return WeaponsAvgRange * 0.9f;
    }
}
```

Only **offensive** weapons count: `ActiveWeapons` (`Ship.cs:1043`) drops anything `TruePD`, so PD
never lengthens a stance. `WeaponsMin/Max/AvgRange` come from `UpdateWeaponRanges`
(`Ship.cs:1095-1138`); carriers inject the 7500 hangar floor into min and max (see SKILL.md §7b).

**Trigger.** `UpdateWeaponRanges` runs when the ship's status changes (`ShipStatusChanged`,
set by `SetCombatStance`), so a stance change re-derives the range. The tactic's
`OverrideCombatValues` then runs every combat frame and may overwrite the tactic-local
`DesiredCombatRange` (a separate field on `CombatMovement`, seeded from `ai.Owner.DesiredCombatRange`
in the constructor at `CombatMovement.cs:95-98`).

**Design.** The ranges that actually drive engagement are several, and they are not interchangeable:

| range | source | who uses it |
|---|---|---|
| `WeaponsMinRange` | min offensive weapon range (or max(7500, min) for carriers) | `ShortRange` stance aim (min x0.9); carrier launch gate |
| `WeaponsMaxRange` | max offensive weapon range (or max(7500, max) for carriers) | `Artillery`/`GuardMode` aim (max x0.9); `AttackRun.OverrideCombatValues` (max x0.8); firing-range extension in `CheckRangeToTarget` |
| `WeaponsAvgRange` | average offensive weapon range | `AttackRuns`/`AssaultShip`/default aim (avg x0.9) - the field value |
| `Ship.DesiredCombatRange` | the field above, chosen by stance | carrier launch radius (`CarrierBays.cs:784`); `CheckRangeToTarget` attack-run range; fleet/UI display |
| `CombatMovement.DesiredCombatRange` | tactic-local, seeded from the field, then overridden per stance | the number the maneuver code actually compares `DistanceToTarget` against |
| `SpacerDistance` | `Owner.Radius + Target.Radius` | collision/engagement floor; clamps and disengage thresholds |
| `DistanceToTarget` | live distance | compared to all of the above every frame |

**The AttackRuns trap (the "multiple ranges" effect).** For an `AttackRuns` hull:

- `Ship.DesiredCombatRange` = `WeaponsAvgRange * 0.9` (the field, avg-based).
- But `AttackRun.OverrideCombatValues` (`ShipAI.AttackRun.cs:34-38`) overwrites the tactic-local
  value with `WeaponsMaxRange * 0.8`:
  ```csharp
  DesiredCombatRange = Owner.WeaponsMaxRange * 0.8f;
  if (SpacerDistance > DesiredCombatRange)
      SpacerDistance = DesiredCombatRange;
  ```
- So the **maneuver** aims at max x0.8 while the **field** (carrier launch gate, `CheckRangeToTarget`
  firing extension, UI) still says avg x0.9. A hull with one long-range offensive gun (e.g. an
  `AF_Repeater` 4600 beside two plasma 1000) therefore has an `AttackRuns` field aim of
  (4600+1000+1000)/3 x0.9 = 2200 while the run actually closes to 4600 x0.8 = 3680. The long gun
  pulls the run outward and drags the hull into the enemy's envelope - matrix cell M12 is exactly
  this ("a 4,500-range offensive gun in the battery stalls AttackRuns short of its own plasma").

On top of that, `AttackRun.ExecuteAttack` uses further derived thresholds off the tactic-local
`DesiredCombatRange`:
- terminal stop: `DistanceToTarget < 500f` (hardcoded) -> stop thrusting, face target.
- engage/disengage: `engageDistance = DesiredCombatRange * 0.25 + SpacerDistance`;
  `ShouldDisengage` returns true when `distanceToTarget <= spacerDistance`, or when
  `distanceToTarget / DesiredCombatRange < 0.25`, or when the weapon cooldown implies the ship would
  cover more ground than the remaining distance before it can fire again
  (`distanceBeforeFire = InterceptSpeed * cooldownTime > distanceToTarget`).
- strafe speed: `GetStrafeSpeed` returns `(distance - DesiredCombatRange * 0.6)` clamped to
  `[targetSpeed + 5% Vmax, Vmax]` when chasing; `STLSpeedLimit * 0.75` when the target is moving;
  `(distance - Vmax*0.4)` clamped to `[Vmax*0.15, Vmax*0.9]` when the target is slow.
- disengage distance: `disengageLimit = DesiredCombatRange * 0.25 + SpacerDistance`.

So an AttackRuns ship is governed by **at least five distinct ranges** (avg field, max*0.8 tactic,
spacer, 500 terminal, and the cooldown-derived `distanceBeforeFire`), and the long-gun trap comes
from the field/tactic mismatch, not from any single number.

**Per-stance movement summary (read from the tactic files):**

| stance | tactic | DesiredCombatRange used in maneuver | movement character |
|---|---|---|---|
| `Artillery` | `Artillery` | field max x0.9 | face target, hold/retrograde to keep `maxDistance = DCR - radius`, min `max(DCR-500, DCR*0.9)`; braking starts when `distToStandoff <= brakingDistance` (1.2x decel distance) so it does not overshoot; `AllowDisengage=false` (fixed facing, reverse thrust) |
| `GuardMode` | `Artillery` (alias) | field max x0.9 | same as Artillery |
| `ShortRange` | `Artillery` (alias) | field min x0.9 | same as Artillery but at the short envelope |
| `AssaultShip` | `Artillery` (alias) | field avg x0.9 | same as Artillery |
| `HoldPosition` | `HoldPosition` | field max | stop thrust, rotate to predicted aim; never moves |
| `Evade` | `Evade` | unarmed (10000) | thrust away from the average enemy direction by 7500 |
| `BroadsideLeft/Right` | `BroadSides` (via `OrbitPlan`) | field (avg x0.9 for these, since not in the switch) | approach until `DCR + radius`, then hold broadside facing; mighty targets push to `DCR*0.75` |
| `OrbitLeft/Right` | `OrbitTarget` (via `OrbitPlan`) | field (avg x0.9) | approach until `DCR + radius`, then orbit at `DCR` with a `DCR*0.25` lateral offset, thrust capped at 300 |
| `AttackRuns` | `AttackRun` | tactic max x0.8 (overrides field avg x0.9) | strafe toward a side quadrant of the target, disengage (turn-and-burn) when too close or when cooldown outruns distance, re-engage; terminal stop under 500 |

**Design levers (what a hull spends cells on to change this):**

- **Weapon mix.** Offensive weapons only. Adding a long-range offensive gun raises `WeaponsMaxRange`
  (and `WeaponsAvgRange`), which raises both the AttackRuns field aim and its run aim (max x0.8).
  Dropping long guns (or switching them to PD, which is excluded) lowers the aim and lets the hull
  close. This is the lever behind M12.
- **Stance.** `ShortRange` is the only stance that aims at `WeaponsMinRange` instead of max/avg -
  use it when the hull must close and carries mixed ranges.
- **Hull radius.** Enters `SpacerDistance` and the Artillery min/max offsets; a bigger hull
  keeps a bigger engagement floor.
- **Speed.** `InterceptSpeed` (from `CalcInterceptSpeed`) feeds `distanceBeforeFire` in the
  AttackRuns disengage test; a faster hull disengages later.
- **Carrier stance.** `ShortRange`/`AttackRuns` put the wing launch radius on the 7500 floor
  instead of sensor range (`CarrierBays.cs:784-790`); other stances launch at sensor range.

**Evidence.** Read from the checkout on 2026-12-08. Code refs:
`Ship_Game/Ships/Ship.cs:1043` (`ActiveWeapons`), `:1095-1138` (`UpdateWeaponRanges`),
`:1141-1154` (`CalcDesiredDesiredCombatRange`), `:1180+` (`CheckRangeToTarget`);
`Ship_Game/AI/ShipAI/CombatAI.cs:40-80` (tactic selection);
`Ship_Game/AI/CombatTactics/ShipAI.AttackRun.cs:30-120` (OverrideCombatValues, ExecuteAttack,
ShouldDisengage, GetStrafeSpeed, PrepareToDisengage);
`Ship_Game/AI/CombatTactics/Artillery.cs` (max/min/braking logic);
`Ship_Game/AI/ShipMovement/CombatManeuvers/CombatMovement.cs:95-196` (constructor seeding,
Initialize, SpacerDistance);
`Ship_Game/Ships/CarrierBays.cs:784-790` (launch radius by stance).

**Open.** (1) The field/tactic range mismatch for AttackRuns is not surfaced anywhere except this
file and SKILL.md §5 - a design tool that reported only `Ship.DesiredCombatRange` would mislead.
(2) Whether the OverrideCombatValues `SpacerDistance = DesiredCombatRange` clamp (when spacer exceeds
the run aim) ever triggers on small hulls, and what it does to the disengage thresholds there.
(3) Clean stance-only A/B (same guns, stance only) at N>=5 to decide whether AttackRuns' lower
1v1 performance is stance or loadout - current evidence is confounded (B4a swapped guns).

## Empirical stance A/B (2026-12-08)

Clean isolators: identical hull + weapons, only `DefaultCombatState` differs. Flown in the local
StarDrive harness (arena specs `arena-stance-ab.txt`, `arena-stance-brawler.txt`,
`arena-stance-full.txt`). L = taken/dealt per fight, median over n; lower is better.

| hull | weapons | Artillery L | AttackRuns L | verdict |
|---|---|---|---|---|
| LightCruiser | PhotonTurret3x3 + PolaronTurret4x4 + VulcanCannon (B4p) | ~0.01-0.18 (won 4/5) | ~40-98 (lost 5/5) | AttackRuns catastrophic |
| Heavy Gunboat | ArmoredTurret x? (SC brawler) | lost 4/6 (AttackRuns won as defender 4/6) | won 2/3 as attacker | AttackRuns wins |
| LightCruiser (FULL) | kinetic plate (max tech) | lost both seats | won both seats (~0.17, ~0.33) | AttackRuns wins |
| LightCruiser (FULL) | energy plate (max tech) | ~0.98 (timeout) | ~0.98 / ~1.11 | toss-up |

**Reading.** AttackRuns is not universally better or worse; its performance tracks the weapon's
range/cooldown against the tactic's `max x0.8` aim and the `distanceBeforeFire` disengage test:

- **Short-range / high-fire-rate weapons (brawler ArmoredTurret, kinetic) land inside the
  `max x0.8` run aim, so the run closes, fires, and re-engages.** AttackRuns wins or ties.
- **Long-range / long-cooldown weapons (PhotonTurret 4500+, Polaron) push the run aim
  outward while the disengage test (`InterceptSpeed * cooldown > distance`) triggers early,
  so the hull orbits at range and never commits.** Artillery, which holds at `max x0.9` with
  no disengage, wins.
- **Energy is marginal** because its turrets carry long cooldowns and high power draw, which
  feeds the disengage test even though the range is moderate.

This is the field/tactic mismatch from the trap section made measurable: the same hull+guns
flip from "AttackRuns wins" to "AttackRuns loses" based only on whether the weapon's range
and cooldown fit inside `WeaponsMaxRange * 0.8`. The fix is not a better AttackRuns hull; it
is matching the weapon mix to the stance (short-range, fast-cycling guns for AttackRuns; long
range for Artillery) - or picking `ShortRange`/`Artillery` when the guns are long.

**Status update.** Open item (3) (clean stance-only A/B, confounded by gun swap) is now
resolved for four (hull, weapon-family) cells; N is small (3-5 per cell) and the energy cell
is a toss-up pending more seeds. Carrier and PD interactions with AttackRuns are untested.
