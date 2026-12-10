# The kinetic walk (2026-11-28)

One cluster, six rungs, each built at the reach where its gun lands and flown against `b2c5` (9,100
kinetic brawler), both seats, n=3, 60 s cap. Hull held at Heavy Gunboat for rungs 1-5 so the gun is the
only knob; rung 6 steps to the LightCruiser (`Cruisers`, reach 1,680).

| rung | reach | gun | range | dps | ordnance | L attacker | L defender | median L | won/6 |
|---|---|---|---|---|---|---|---|---|---|
| R1 Rail  | 0 | `Railgun1x3` | 7,700 | 64 | 140 | 12.77 | 13.04 | **12.90** | 0/6 |
| R2 AK    | 400 | `AdvancedKineticTurret` | 6,600 | 124 | 112 | 6.17 | 4.09 | **4.99** | 0/6 |
| R3 Mass  | 530 | `MassDriver2x4` | 9,100 | 220 | 314 | 1.59 | 1.45 | **1.46** | 4/6 |
| R4 Mag   | 1400 | `MagneticTurret_3x3` | 8,000 | 376 | 468 | 5.04 | 0.19 | **0.50** | 4/6 |
| R5 Dual  | 1830 | `DualMassDriver_2x5` | 10,500 | 328 | 336 | 0.37 | 0.00 | **0.22** | 5/6 |
| R6 Cruiser | 1680 | `MagneticTurret_2x2` | 7,700 | 145 | 970 | 0.77 | 0.63 | **0.65** | 5/6 |

Spec `/tmp/kin-ladder2.txt`, tags `r<n>a<k>` (my ship first) and `r<n>d<k>` (b2c5 first). 36 flights in
one arena call, 2.5 s of simulation. Console log `/tmp/kin-arena.txt`; index is the 15:12 `arena-*.json`.

## What the line says

* **L falls at every gun rung:** 12.90 -> 4.99 -> 1.46 -> 0.50 -> **0.22**. Five builds, one direction,
  and the endpoint is the gun that names the era: `DualMassDriver_2x5` at 10,500, the last weapon inside
  1,830. Rung 6 steps hulls instead of guns and climbs back to **0.65**.
* **The top rung out-trades the mirror.** Median L **0.22**, 5 of 6 won, and three of its six
  flights are shutouts (b2c5 dealt 0: L 0.00). That is M5's range law reached from inside the kinetic
  cluster instead of imported from the missile boat, and the first kinetic build on file to beat `b2c5`.
* **Range, not dps, orders the rungs.** Rung 4 carries the most damage in the line (375 dps) and lands
  mid-table (0.50), because its gun is 1,100 short of the baseline's. Its seat split is the whole warning:
  L 5.04 attacking, 0.19 defending - the same ship, the same cells, opposite verdicts. Quote the seat.
* **Rung 1 is a floor, not a step.** 7,700 range with 63.8 dps loses 12.90:1 and never wins. A long gun
  with no damage behind it does not hold a band.
* **Ordnance was the invisible knob.** Kinetic guns carry their own magazine (railgun 5, 3x3 turret 12)
  where `ArmoredTurret` carries 50, so every first build reported `LowOrdnance` at ammoTime 5-14 s.
  `OrdnanceLockerSmall` (22 each, reach 0) sized to 60 s of fire cleared it and cost 4-18 cells of armour:
  a kinetic line's cells are guns, then lockers, then armour.

## The rung that was blocked, and the rebuild (M37)

`LLM KIN R6 Cruiser` first flew with 6 of its 18 guns lit: 12 turrets and the cockpit reported
`UnpoweredModules` (13 modules), so it dealt 0 in all six flights while `stl` read 51.2 and the power
budget 1,319 %. Nothing was dropped - every module was placed, they were dark. `Fusion Reactor` is
`PowerRadius` 1 and a touched cell lights a module's whole footprint, so the ring around the plant block
reaches one cell out; the gun line sits 4-5 cells out on the O wedge and the design's only conduits ran
aft to the engine rows. The six stern turrets those columns touched were the whole live battery.

The rebuild runs a conduit trunk down each flank, seeded from the forward and aft plants, so every
power-drawing module has a conduit in its own row or column within 3 cells. Gate 1: `weapons=18`, zero
unpowered, `stl` 118.5, mass 1,549 (the old build carried armour outside the hull and massed 3,584).
Six flights: L 0.55 / 0.91 / 0.77 attacking, 0.37 / 0.68 / 0.63 defending, median **0.65**, 5 of 6 won
plus one both-destroyed draw.

It still loses to the five-rung frigate (0.65 against 0.22). The cruiser's gun is `MagneticTurret_2x2` at
7,700 facing a 10,500 baseline: eighteen short guns do not buy back 2,800 of range. Rung 6 is a hull rung
(`Cruisers`, 1,680), not a gun rung - the gun available at that reach is a step down from
`DualMassDriver_2x5` at 1,830, and the flight says so.

## What this says about automating the walk

| step | automatable | why |
|---|---|---|
| reach -> rung list | **yes** | `era-human.json` `reach` + the cluster table is a pure lookup |
| cell-map emission | **partly** | decision-free once a skeleton is chosen, but skeletons are per hull
  shape. Encode the invariant, not the skeleton: every power-drawing module needs a conduit in its own row
  or column within 3 cells of its top-left, asserted before emit. That one line is what the cruiser cost |
| Gate 1 -> fix loop | **no** | reading `ISSUE|`/`POWER|`/`REACH|` and naming the knob each points at is
  where all three defects of this run were found, two of them invisible in the design file |
| flight + L table | **yes** | one spec, one arena call, parse `dealt`/`taken` by tag; 36 flights = 2.5 s |
| recording | **after judgement** | the row needs the one knob and the claim, which is not a loop |

