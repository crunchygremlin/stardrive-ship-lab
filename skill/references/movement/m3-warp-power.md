# M3 - how far one jump goes: the warp power budget

mechanism: M3
status: measured
topic: jump-budget

**Engine:** a jump is limited by power, not by the order. `Ship.IsWarpRangeGood(needed)`
(`Ship_Game/Ships/Ship_Warp.cs:240-245`) compares the power the hull has at
`MoveState.Warp` with the distance the jump needs:

```csharp
float powerDuration = NetPower.PowerDuration(MoveState.Warp, PowerCurrent);
return ShipStats.IsWarpRangeGood(neededRange, powerDuration, MaxFTLSpeed);
```

so **one jump's reach = warp power duration x `MaxFTLSpeed`**, and the hull drops to sublight when that
power is spent, not when it arrives. `PowerCurrent` is what the hull has *now*: a jump that empties it
leaves the next leg waiting on recharge.

**The gate does not check the leg.** `GetWarpReadyStatus` (`Ship_Game/Ships/ShipEngines.cs:71-87`)
refuses a hull only when `!IsWarpRangeGood(10000f)` - a flat 10 km. A hull cleared for 10 km is cleared
for a 45 km leg it cannot fly in one jump, so the fleet launches and then falls apart where the power
runs out.

**Measured** (2026-12-05, `fb_stockgate` prints the numbers at t=0):

| hull | `MaxFTLSpeed` | warp power | one jump | gate |
|---|---:|---:|---:|---|
| Dreadnought mk1-a | 15 737 | unlimited (`float.Max`) | unlimited | pass |
| Apollo mk4-e | 26 848 | unlimited | unlimited | pass |
| Hades mk4 | 20 676 | 2 s | 41.4 km | pass |
| Blockade buster mk5-c | 42 306 | 1 s | 42.3 km | pass |

A **44.5 km leg** (`fb_stockform60`: spawn 60 km, staging ring 14.1 km) is just past the two finite
budgets. The fleet spooled together at t=1, was all in warp at t=3 at 8 088 m/s mean, and then:

- t=5: the 4 unlimited hulls still in warp, the 6 finite ones out of it (41-42 km flown, 2-3 km short);
- t=7: 4 in warp again, 6 spooling a second jump; the body was **20.8-53.6 km wide**;
- t=10: the unlimited hulls were at their slots (7.6 km), the finite ones at 47.6 km, still jumping.

The same fleet on an **11 km leg** (`fb_stockform25`) did not run out of power at all - 9 of 10 were
in warp at t=3 and at the ring by t=5 - and still spread 11.4-25.9 km, because with a leg that short
the fast hulls (42.3 km/s) arrive in a quarter of a second while the slow ones (15.7 km/s) are still
spooling. The gate is a *start* gate: it releases the body once 95 % of its surface is ready, and then
every hull flies its own jump at its own speed and budget.

**Design levers.** Warp power (reactors/`PowerDuration`), `MaxFTLSpeed`, and the leg the fleet is
given. A hull that joins a long approach with a 1-2 s warp budget is the reason the body arrives in
hops; a hull that is fast enough to finish a short leg in under a second is the reason it arrives
alone. Neither is a formation bug - they are the same arithmetic read at two leg lengths.

**The budget in the air is not the budget on paper.** `MaxFTLSpeed` is
`Stats.MaxFTLSpeed * FTLModifier * warpExoticBonus * WarpPercent` (`Ship_Movement.SetMaxFTLSpeed`),
and `WarpPercent` falls when the hull's heading drifts. Measured on `FB B1 Flagship` (2026-12-05):
`ftl=3000` and `warpPower=4` at spawn, **`ftl=1500` and a 5.9 km jump once it was flying** - so a
hull that clears the 10 km gate in the setup log can still be refused in the air, and the fleet gate
never reaches 0.95. Read `warpRange` (the sample's charged `duration * MaxFTLSpeed`) at t>=1, not the
spawn line, before blaming the design.

**Two design fixes move the whole number, and they are different fixes:**

* **more warp thrust** (`WarpEngine_2x2` 468 kN against the 1x1's 56 kN) raises `MaxFTLSpeed`, so the
  jump grows with the same seconds - but the module also draws 35 power, which *shortens* the
  duration, so it is the weaker of the two on a hull already short of flow.
* **one more reactor** (1 450 flow) turns `store / (draw - flow)` negative, and `PowerDuration`
  reports that as `float.MaxValue`: the jump is then limited only by the 10 km gate. This is the fix
  that made B1 and B2 single-jump capable; `add_plant()` in `build_human_billet.py` carves the 3x3
  from the cheapest filler it can find (one `LRMmk3` on B2, nothing at all on B1).
* **a dark bridge looks exactly like a dead warp drive.** `HasCommand` needs an `Active` **and
  Powered** command module (`ShipStats.cs:87`) and `!HasCommand` disables the engines
  (`ShipEngines.cs:65`); power is reachability (`Ship_PowerCalc.Recalculate`), so a cockpit off the
  conduit/plant network refuses the jump with its thrust intact. Fix: move the cockpit beside a
  reactor (`move_command_to_plant()`), one 1x1 module, no cells lost.

**Measured end to end** (`fb_billetform60`, seed 3333, 60 km spawn, 900 s, 2026-12-05): after the
bridge and reactor fixes the ten billets spool together at t=2 and are **all ten in warp at t=4**;
the body is 6.9 km wide at t=4, 37 km at t=6 and 45 km at t=10, because the Flankers make 18.6 km/s
against the Dreadnoughts' 1.5 km/s. The first hull is on the well edge (7.9 km) at t=10, the slow
ones arrive at 33.5 s, and the fight runs from there: **7 of 10 kept, 36 of 36 defenders destroyed**.
Everything below the warp - the arrival - is M1's well clip and the fleet's own formation order.

**Open.** (1) Whether `Fleet.GetFormationSpeedFor`'s `FTLSpeedLimit` is meant to cap the body to its
slowest hull: it did not, or the four unlimited hulls would not have been 33 km ahead at t=7. The
field is set by `Fleet.UpdateSpeedLimit`, so the next read is that function and what it takes the min
over. (2) A leg length that keeps a mixed fleet together: the measurement says "inside every hull's
power budget *and* under ~1 s of flight for the fastest hull", which for these designs is a few km -
i.e. below `FormationWarpExitDistance` (7 500), where formation warp does not engage at all. (3) A
matched-FTL fleet (same `MaxFTLSpeed` on every hull) is the one configuration where the body could
arrive together; it has not been flown - the billets span 1.5 to 18.6 km/s and the stock set 15.7 to
42.3 km/s, so every arm so far is mixed by construction.
