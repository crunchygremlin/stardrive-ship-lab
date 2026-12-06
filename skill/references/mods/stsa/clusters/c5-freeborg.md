# STSA / C5 FreeBorg - cluster

mod: Star Trek: Shattered Alliance
kind: cluster
id: C5
scope: FreeBorg

Data only; the method is `../../../../SKILL.md`.

## Numbers

| | |
|---|---:|
| designs | 167 |
| broken | 1 |
| on another race's hull | 164 |
| by era (E1..E6) | 110 · 12 · 10 · 3 · 25 · 7 |
| roles present | 13 of 19 |
| race | FreeBorg (`ShipType FreeBorg`), 157 modules |

Absent roles: battleship, bomber, construction, platform, ssp, supply.

## Catalogue

-30 % build, +20 % module hp, +10 % research, not Militaristic: the cheapest hull point in the game,
with weaker modules (`borg_torpedo` 751 dps/cell by 700, 45°, 4,500;
`borg_gravametric_cannon_mk1` 83/cell by 480). `Bor_warpcore_6x6` is 803 flow/cell against the generic
`warpcore_6x6`'s 944, so the race's own core is worse per cell. Hulls: `Borg_Scout` 84 at 100,
`Borg_Coffin` 260 at 480, `Borg_Cylinder` 774 at 1,380, `Borg_Sphere` 1,148 at 4,880, `Pyramid` 1,984 at
11,380, `Borg_Cube` 4,096 at 23,881.

## Theme

Quantity, not quality: the C1 Lean fit costs 30 % less here. Corvette pass `LLM-Node Interceptor`
mk1-mk3 at rung 700, exchanges 2.86x / **5.73x** / 2.14x - the best damage exchange in the pass after
Ralyeh.

## Gaps

164 of 167 designs sit on another race's hull, and there is no battleship, bomber, construction,
platform, supply or prototype design.

## Printed by

`python3 tools/race-brief.py --race FreeBorg --json`; scan for counts.
