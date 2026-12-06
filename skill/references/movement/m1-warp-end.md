# M1 - where a warp step stops

mechanism: M1
status: measured
topic: warp-end

**Engine:** a warp step does not run to the ordered position and then brake. The step is clipped
where it crosses a boundary, and the ship is put down at the crossing point
(`Ship_Game/Ships/Ship_Warp.cs:93-115`, `LeaveWarpWhereTheStepCrosses`).

```csharp
float well       = System != null && !Loyalty.WeAreRemnants
                   ? System.GravityWellEntry(this, stepStart, stepEnd) : 2f;
float exitCircle = AI.WarpExitRadius > 0f
                   ? stepStart.SegmentCircleEntry(stepEnd, AI.WarpExitPos, AI.WarpExitRadius) : 2f;
float t = well < exitCircle ? well : exitCircle;
if (t > 1f) return;                       // the step crossed nothing: stay in warp
Position = stepStart + (stepEnd - stepStart) * t;
HyperspaceReturn();
if (well <= exitCircle)                   // put down by the well, not by its own exit circle
    SetWarpInhibited(InhibitionType.GravityWell, secondsToInhibit: 1f);
if (Velocity.Length() > MaxSTLSpeed)
    Velocity = Velocity.Normalized() * MaxSTLSpeed.Clamped(0, MaxSubLightSpeed);
```

**Trigger.** Two boundaries, the first one wins:

- **the gravity well** - `SolarSystem.GravityWellEntry` (`Ship_Game/Universe/SolarSystem.cs:383-397`)
  takes the nearest entry over every planet in the system, `a.SegmentCircleEntry(b, planet.Position,
  HoldingWellRadius(planet, ship))`. Radius is `Universe.P.GravityWellRange * (1 + ln(Scale)/1.5)`
  (`Ship_Game/Universe/SolarBodies/SolarSystemBody.cs:361`), so a big planet holds a big well.
- **its own exit circle** - `ShipAI.WarpExitPos` / `WarpExitRadius`
  (`Ship_Game/AI/ShipAI/ShipAI.Movement.cs:464-497`), set with the warp order: the ship leaves warp
  a little short of the target instead of at it.

Whichever boundary is nearer wins, and **being put down by the well inhibits warp for 1 s** - a ship
that lands on a hostile well edge cannot immediately re-jump, which is what makes a well a wall.

**After the step.** `HyperspaceReturn` (`Ship_Warp.cs:70-89`) clears `IsSpooling`, sets
`engineState = MoveState.Sublight` and calls `UpdateVelocityMax()` - the ship is a sublight hull
from that instant, with its own `MaxSTLSpeed`, not the warp speed. The stop margin is
`WarpOutDistance => 3200f + MaxSTLSpeed * 3f` (`Ship_Warp.cs:39`): a hull that cannot slow in that
distance overshoots its slot.

**A well that does not hold.** `HoldingWellRadius` (`SolarSystem.cs:405-411`) returns **0** - no
well at all - when the ship is inside a **friendly projector range** and the planet is not at war
with it and not inhibiting. That is how a fleet flies through its own system without being dragged
out of warp, and it is why "the enemy's well" and "a well" are not the same thing.

**Inhibition, checked every frame while warping** (`Ship_Warp.cs:145-180`):

| source | duration | test |
|---|---:|---|
| global event | 5 s | `Universe.Events.ActiveEvent.InhibitWarp` |
| unfriendly gravity well | 1 s | `IsInhibitedByUnfriendlyGravityWell` |
| enemy ship | 5 s | `IsInhibitedFromEnemyShips` - an active, non-dying inhibitor within `InhibitionRadius` |

**Readiness - the gate before a jump exists at all.** `WarpStatus` has exactly three values
(`Ship_Game/Ships/ShipEngines.cs:8-20`, with a warning not to add more):

- `GetWarpReadyStatus` (`:71-87`): engines disabled, ship inactive, **inhibited**, or
  `MaxFTLSpeed < 1` -> `UnableToWarp`; already warping -> `ReadyToWarp`; recalling fighters ->
  `WaitingOrRecalling`; `!IsWarpRangeGood(10000)` -> `UnableToWarp`.
- `GetFormationWarpReadyStatus` (`:100-158`): launching -> wait; in warp or cannot take fleet orders
  -> ready; **already within `AtFinalFleetPos` = 1 000 m of its own slot -> ready** (so the rest of
  the fleet is released); `RotateToFaceMovePosition` -> "Turning"; `MakeFinalApproach` -> "Final
  Approach"; `MoveToWithin1000` -> ready only when facing the thrust target within
  `RadMath.Deg10AsRads`, else "Precision Turning". The comment in that block says it plainly: too
  tight an angle and formation warp never fires.

**The fleet gate.** `Fleet.Update` (`Ship_Game/Fleets/Fleet.cs:3304`) sets
`ReadyForWarp = totalWarpSurface > 0 && readyWarpSurface >= totalWarpSurface * 0.95`
(`WarpReadySurfaceRatio`, `Ship_Game/ShipGroup.cs:581`). It is **surface-weighted**, and ships
`CatchingUpToFleet` are left out of both totals - a small straggler does not hold the body, and a
big one does.

**Design levers.** A hull changes this with: a warp drive (`BaseCanWarp`, `MaxFTLSpeed`), the
warp-range test (`IsWarpRangeGood(needed)` = power duration at `MoveState.Warp` against
`MaxFTLSpeed`, `Ship_Warp.cs:240-245`), engine count (`EnginesKnockedOut` -> `EngineStatus.Disabled`
-> `UnableToWarp`), and cells that survive long enough to keep the engines alive. Speed itself is
`MaxSTLSpeed` for the sublight leg; `LightSpeedConstant = 3000` is only the floor *while* warping
(`Ship_Warp.cs:11-21`).

**The gate refuses a class, not a ship.** The three refusal terms that matter for a fleet are
measurable per hull, and one of them silently disables a whole design:

- `owner.EnginesKnockedOut` is set whenever `Stats.Thrust <= 0f` or `Mass <= 0f`
  (`Ship_Game/Ships/Ship_Movement.cs:255-262`); a hull with no engine modules is `EngineStatus.Disabled`
  and can never contribute to `ReadyForWarp`, whatever else it carries.
- **`!owner.HasCommand` disables the engines too** (`ShipEngines.cs:65`), and `HasCommand` needs an
  `Active` **and Powered** command module (`ShipStats.cs:87`). Power is reachability, not a budget
  (`Ship_PowerCalc.Recalculate`): a plant lights its footprint plus `PowerRadius` cells and only a
  plant seeds a conduit, so a cockpit a few cells off the network is dark and the hull is
  `EngineStatus.Disabled` with its thrust fully intact. This is the failure the billets actually
  had - see the table below.
- `!owner.IsWarpRangeGood(10000f)` refuses a hull whose **one jump** is under 10 km (M3).
- `owner.MaxFTLSpeed < 1` refuses a hull with no warp drive at all.

`ReadyForWarp` is surface-weighted, so one large hull that always refuses holds the whole body under
0.95 while a fleet of small eligible hulls would have jumped.

**Evidence.** Read from the checkout on 2026-12-05. The earlier approach flights were flown before the
scenario had any gravity wells at all (see M2) and with hulls that could not pass the gate, so they
measured neither the well nor the formation warp: on `fb_approach35` the fleet split into 5 hulls that
moved 28 km in 15 s and 5 that stayed, and on `fb_approach60` every hull crawled at
`MaxSTLSpeed` (25.7 m/s) for 900 s with `state = AwaitingOrders`.

Measured with the gate logged (`fb_warpgate`, 2026-12-05, `spawnat=60000`):

| hull | `MaxFTLSpeed` | warp power | one jump | thrust | `cmd` | `ReadyForFormationWarp` |
|---|---:|---:|---:|---:|---|---|
| FB B1 Flagship | 1 500 | 6 s | 9.0 km | 190 500 | **false** | `UnableToWarp` |
| FB B2 Battery | 3 000 | 3 s | 9.0 km | 114 300 | true | `UnableToWarp` (range) |
| FB B3 Screen | 1 500 | unlimited | unlimited | 863 600 | **false** | `UnableToWarp` |
| FB B4 Flanker | 37 253 | unlimited | unlimited | 38 100 | true | `ReadyToWarp` |

Six of the ten billet hulls are ineligible, so `ReadyForWarp` was false for all 900 s of `fb_form60`
and the fleet never warped; only the four 310-cell Flankers (15 % of the surface) could. **The two
Dreadnoughts were not engine-damaged - they had 190 kN and 864 kN of thrust and `engines=Disabled`
anyway**, because their cockpit was dark: the `FULL` prototypes in `Content/ShipDesigns/Prototypes`
put the 1x1 `Cockpit` at (14,49) with the nearest powered conduit four cells away. The fault is in
the prototype, not in the harness - the unmodified `FULL Dreadnought kinetic shield Artillery` flies
with `cmd=false engines=Disabled` exactly like the billets built from it (3 flights, 2026-12-05).

**The fix is one module, not a redesign.** A command module orthogonally next to a plant is powered
by construction (plant `PowerRadius` 1), so `build_human_billet.py`'s `move_command_to_plant()`
moves the cockpit beside a reactor: B1 (15,4) and B3 (15,3), cost 0 and 1 armour cell. The jump
budget was the second half: the gate's 10 km is `PowerDuration(Warp) * MaxFTLSpeed`, and
`MaxFTLSpeed` is multiplied by `WarpPercent` in flight (`Ship_Movement.SetMaxFTLSpeed`) - B1's paper
12 km read **5.9 km** in the air, so it was still refused. One more reactor per centre hull turns
`store / (draw - flow)` negative, which `PowerDuration` reports as `float.MaxValue`: the jump is then
gated by the 10 km test, not the budget. B2's 2x2 warp engine (468 kN warp thrust) plus that reactor
is the same fix from the other side.

**After the fix the same fleet flies.** `fb_billetform60` (seed 3333, 60 km spawn, 900 s), all ten
hulls `ReadyToWarp`: spool at t=2, **all ten in warp at t=4**, the body's width growing 6.9 km -> 37
km -> 45 km as the 18.6 km/s Flankers run away from the 1.5 km/s Dreadnoughts; the first hull is put
down on the well edge at 7.9 km by t=10 while the slow half is still 52 km out. The fleet's own
gravity is one warp, not one arrival - the gate releases the body and each hull's speed decides
where it lands (M3). Result: **7 of 10 hulls kept, all 36 defenders destroyed**, the fight starting
when the last hulls arrive at 40 s.

**Open.** (1) A leg length that keeps a mixed stock fleet together: see M3 - the gate releases the
body, then each hull's own budget and speed decide where it ends up. (2) Whether `ShipAI`'s
`CatchingUpToFleet` exclusion is what should absorb the stragglers of a hop, rather than the whole
fleet waiting; `Fleet.Update` excludes them from both totals, but nothing re-gathers them once the
body has moved on.
