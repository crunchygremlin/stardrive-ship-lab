# M2 - the planet's warp inhibition

mechanism: M2
status: read
topic: planet-inhibition

**Engine:** a well is not just a boundary a warp step is clipped at (M1). It is also an inhibitor, and
the same radius drives both, so a hull that stops on the edge is a hull that cannot jump again for a
second:

- `SolarSystem.IdentifyGravityWell` (`Ship_Game/Universe/SolarSystem.cs:363-381`) returns the first
  planet in the system whose holding radius contains the ship. `Ship.IsInhibitedByUnfriendlyGravityWell`
  (`Ship_Game/Ships/Ship.cs:815-826`) is exactly that lookup - nothing else.
- `Ship_Warp.UpdateHyperspaceInhibited` (`Ship_Game/Ships/Ship_Warp.cs:141-179`) polls it every frame
  while the hull is warp-capable, and while it is warping or spooling *any* inhibitor calls
  `HyperspaceReturn()` and sets `Inhibited = true`, `source = GravityWell`, `timer = 1 s`.

The radius is `GravityWellRadius = Universe.P.GravityWellRange * (1 + Math.Log(Scale) / 1.5)`
(`Ship_Game/Universe/SolarBodies/SolarSystemBody.cs:356-362`). Default range 8000
(`game/Content/Globals.yaml:27`), so a scale-1 planet holds 8000 m and a scale-4 one ~17.8 km.

**Who it holds.** `SolarSystem.HoldingWellRadius` (`SolarSystem.cs:400-411`) is the whole rule:

| ship is | planet | radius |
|---|---|---|
| in friendly projector range | not at war with it, or not inhibiting | **0 - no well at all** |
| in friendly projector range | at war and inhibiting | `GravityWellRadius * (1 - EnemyPlanetInhibitionPercentCounter)` |
| outside friendly projectors | anything | `GravityWellRadius` |

`EnemyPlanetInhibitionPercentCounter` is a racial-trait tech, 0 to 0.75
(`Ship_Game/Data/RacialTrait.cs:110`, raised by `TechEntry.cs:1040`): it shrinks a hostile well rather
than removing it. `Empire.WillInhibit` (`Ship_Game/Empire.cs:2924`) is "at war and not me, unless I am
a remnant", so a neutral or allied planet never holds a ship, and neither does any planet to a remnant.

**What it does to a fleet.** Two consequences that a scenario has to model:

1. **The jump ends at the well edge, not at the planet**, and the hull lands inhibited for 1 s even
   though it is only on the edge (M1). A fleet ordered at a planet therefore does its last
   `GravityWellRadius` metres at `MaxSTLSpeed` - 26 to 176 m/s for the stock hulls - and cannot warp
   out of or into that ring while it is inside.
2. **A hull inside the well is a sublight hull, so the fleet's pace is set by the well, not by the
   formation.** Every hull that crossed the edge separately (different lateral slots, different FTL
   speeds) lands at a different point on the rim and then crawls in on its own.

**Measured** (`fb_wellprobe`, 2026-12-05, target planet scale 1, well 8000): the Dreadnought and the
three Apollos were held at 7 558-7 818 m with `IdentifyGravityWell` = the target planet at
`@7819/8000`, `Inhibited = true`, `source = GravityWell`; the two Hades at 23.9-31.1 km and the
Blockade busters at 26.9-28.7 km were **not** inhibited. So the well is a hard edge at its radius and
nothing outside it inhibits - which also means a fleet that stalls 20 km out is not being held by the
planet at all, and the cause has to be looked for somewhere else (M3 for the jump budget, M1 for the
gate).

**Design levers.** The well is not a dial a hull can turn; what a hull can do is (a) stay out of it
until the fleet is ready, (b) carry enough `MaxSTLSpeed` to cross it in a useful time, and (c) matter
to the enemy's own approach by being the planet that holds *them*. Tech that raises
`EnemyPlanetInhibitionPercentCounter` shrinks the enemy's hold on you - the only design-side lever.

**Open.** (1) Whether a fleet's `Fleet.MoveTo` should stop short of a hostile well by construction.
The game's task code does it by hand in places (`Fleet.cs:1142`, `combatOffset` at
`GravityWellRadius`), but a plain fleet move to a planet position aims inside the well and lets the
clip happen per ship. (2) Whether the 1 s inhibition on the *edge* is enough to stop a hull
re-spooling inside the well - it is not, since being inside sets the flag again every frame; the
edge case only matters for a hull that stops exactly on the rim.
