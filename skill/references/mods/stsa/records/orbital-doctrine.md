# Orbital doctrine: what a station should buy

> Migrated 2026-12-10 from `~/Code/STSA-Ship` (deprecated; STSA = Star Trek: Shattered Alliance). Paths/numbers below may reference the original repo layout.

**2026-12-04.** What a station is, how it takes damage, and which of the three
levers - a huge sensor array, hangars, or long-range weapons - actually keeps it
alive. Read with `records/orbital-lines.md` (the designs) and
`records/stsa-planet.md` (the planet-attack scenario).

## A station is a hull that cannot move

`ShipStats.IsStationaryHull` is true for `RoleName.station` and `RoleName.platform`.
From there the whole fight changes:

- `GetThrust` returns `(0, 0, 0)` for a stationary hull, so it cannot close,
  retreat or kite. `UpdateVelocityAndPosition` treats thrust 0 as
  `EnginesKnockedOut`.
- `ApplyImpulse` returns early, so hits and blasts never push it.
- `RollsFromHits` is false, so it never banks from a hit. This is visual, not a
  damage reduction: a station takes the same hit a ship does, it just cannot
  present a fresh side.
- It does not need engines at all. Every cell a ship spends on thrust is a cell
  a station spends on a battery, a shield, plate or PD. A 2 276-cell Klingon
  star base carries ~600 modules and 100% of its cells are payload.

The one thing immobility does **not** cost is coverage, as long as the guns are
360°. The Klingon `Kli_orbital_defence_torpedo` and
`Kli_station_torpedo_launcher_mk1` are `FieldOfFire 360`, so the station's dps
is the same on every bearing. A 180° beam does not: C1's
`station_phasor_beem_mk2` is 77 100 dps at 180°, and on a hull that cannot turn
that is a hemisphere the enemy can sit in. That is why the line's primary is
full circle first and damage second.

## How it takes damage

The exchange is the same shield → armour → module chain a ship uses, with three
station-specific consequences:

1. **Shields are a rate gate, and a station cannot disengage to recharge.** A
   station's shield recharge is its modules' `ShieldRechargeRate`; sustained
   fire is the counter, because the station cannot break contact. The planet
   work in `records/stsa-planet.md` measured the same law from the other side:
   `packed` recharges 1 shield per 5 s, and anything under ~12 bombs a minute is
   invisible to it.
2. **A module lost is a battery lost, and the battery is the station.** Ships
   lose thrust first and can still shoot; a station's guns are on the outer
   ring (`Restrictions O`), so the same hits that would take a ship's drive take
   the station's launchers. PD and shields protect the battery; armour does not
   cover an `O`-only mount.
3. **The station cannot choose the range.** A ship picks its `DesiredCombatRange`
   (`WeaponsMaxRange * 0.8` in `Artillery`); the station fights where it is
   built. Its only range decision is the one made in the designer.

## The three levers, with the numbers

### A huge sensor array: not a damage lever

`ShipStats` starts `SensorRange` at 1 000 and takes the best module's. A
platform gets a 10 000 floor (`if (S.IsPlatform) SensorRange = LowerBound(10000)`);
a star base does not. The old orbital designs carried **no sensor at all**, so a
2 276-cell star base detected at 1 000 while its launcher reached 13 500.

What a sensor does **not** do is extend ship weapon range. Only a planet's
weapons are capped by sensor range (`Planet.cs`: `weaponRange = weaponRange
.UpperBound(SensorRange)`); a ship's `WeaponsMaxRange` is the maximum of its
weapons' own ranges. A sensor array does not make a 13 500 gun hit at 90 000.

What it does buy:

- **Detection and target pickup.** In a real game the station acquires what
  enters its sensor radius; the arena's `OrderAttackSpecificTarget` bypasses
  that, which is why a flight cannot measure this lever.
- **The fighter leash.** `CarrierBays` returns a fighter to the carrier when
  `rangeToCarrier > Owner.SensorRange`, and uses the carrier's sensor range as
  the hangar range floor. A carrier station with a 1 000 sensor cannot operate a
  wing; a `SubspaceSensors` (2x2, 90 000, 15 draw) can.
- **Fleet sensor coverage.** A station is a fixed listening post; that is a
  real job, but it is a *second* station's job, not the gun line's.

So: **fit one `SubspaceSensors` (2x2, 90 000) on every station** - the line does
now - and do not spend a 3x3, 600-draw `Astrometrics_3x3` on a gun platform.

### Hangars: a mobile screen, not a second battery

`FighterBay` is 3x4, 9 600 hp, 10 draw, `IO`, and launches one fighter or
corvette at a time, respawning on a cooldown. It is legal on a station (the
mod's own `Klingon-klingon Star Base mk1` carries a `FighterBay` and a
`SubspaceSensors`), and it gives the station the one thing it cannot otherwise
have: something that moves.

But the wing is attrition, and the station's main battery cannot help it:
`Kli_orbital_defence_torpedo` and `Kli_station_torpedo_launcher_mk2` are both
`ExcludesFighters = true`. Enemy fighters and bombers are therefore a job for
`FlakAA Cannon` (120° arc, 4 000 range) and other PD, and a 120° mount only
covers a third of the sky per mount - a station needs several, spread around
the hull, not one.

A hangar is worth it when the station is a **carrier post** (a forward base that
projects a wing) and not when it is a **battery** (a star base that wants maximum
dps per cell). On the line hull, four bays cost 48 cells and 40 draw, and the
fighters do not add to the 300k dps the torpedoes already put on a capital ship.

### Long-range weapons: the station's only opening move

The Klingon launcher mk2 reaches 15 300; the defence tube 10 800. The arena
spawns a duel at 10 000 plus both radii (`StartDistance` in
`CombatDataCollectionTests`), so the station is already inside its own reach when
the fight starts, and a ship closing to 0.8 of its own range stops inside the
station's envelope anyway. Range buys the opening seconds, not a free kill.

Range also costs power. `Kli_station_torpedo_launcher_mk2` is
`PowerRequiredToFire 4 000` on a 4 s delay = 1 000/s per mount; the defence tube
is 1 500 on 3 s = 500/s. The O5 star base's ten tubes plus four launchers ask for
**9 000/s sustained**, and `shiplayout.py` does not model flow - it checks draw
radius, not `PowerRequiredToFire`. A battery that cannot be fed fires at the
reactor's rate, so the real ceiling is the reactor, not the cell count.

The right long-range fit is therefore a small number of 360° launchers with the
reactors to feed them, not a hull full of tubes.

## The recommendation

For the line (a station that holds a colony or a yard, one per system):

1. **One 360° torpedo battery as the primary**, sized by
   `max(1, min(4, cells // 120))`, because a station cannot turn and the torpedo
   is the only full-circle heavy mount.
2. **A shield that the rung has bought**, and PD in several arcs. PD is the
   answer to fighters and bombers; the main battery cannot target them.
3. **One `SubspaceSensors`**, not a huge array. It is the detection radius and
   the fighter leash, and it costs 4 cells.
4. **No hangar on the line hull.** A wing is a carrier post's job; on a battery
   it is 48 cells and 40 draw that do not add to the exchange.
5. **A reactor that can feed the battery.** The flow, not the paper dps, is what
   the station actually fires.

That is the "make the enemy think twice" station: it cannot chase, it cannot
dodge, and it cannot leave - but it opens at 13 500-15 300 with full-circle
torpedoes, it has a shield and PD, and taking it costs a fleet more time than
bypassing it.

## Flying it: the planetary-defence scenario

The scenario in `records/stsa-planet.md` is ships against a planet. The station's
version is the same arena with the station as one side and a matched ship (or a
squadron) as the other, at the same rung - the station is the fleet that does not
leave. `records/orbital-bench.txt` is that spec:

```bash
bash scripts/stsa/arena-parallel.sh records/orbital-bench.txt 8 90 4
python3 scripts/stsa/aar.py --race Klingon --tag orb-
```

Arms: the line star base against the C9 Rampage and the D7 K'tinga, in both
directions, plus a two-ship squadron arm. Read `dealt/taken`, `Duration` against
`MaxSeconds` (a cap hit is censored, not a draw), and the per-weapon rows - a
station that never fires is a power or sensor failure, not a bad design.

**It has not been flown.** This session's display cannot create a GL context
(`glxinfo` fails `X_GLXCreateContext` on the current Xwayland `:0`, and `Xvfb`
is not installed), so `TestRunner.dll arena` dies at
`StarDriveTestContext.InitializeStarDriveTests` before spawning. The spec is the
resume point; run it on a display where the arena works.

## What the line does now

`records/orbital-lines.md`: 79 designs, one per rung, the battery priced by the
ship tech that unlocks it (patch 0002), a 360° primary, a reach-filtered plate,
shield, PD, reactor and sensor, and a verified bill. The station is part of the
ship tree: research the ship's torpedoes and the station's launchers arrive with
them.
