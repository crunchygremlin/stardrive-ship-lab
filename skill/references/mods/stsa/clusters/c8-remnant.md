# STSA / C8 Remnant - cluster

mod: Star Trek: Shattered Alliance
kind: cluster
id: C8
scope: Remnant

Data only; the method is `../../../../SKILL.md`.

## Numbers

| | |
|---|---:|
| designs | 22 |
| broken | 22 |
| on another race's hull | 0 |
| by era (E1..E6) | 15 · 4 · 1 · 0 · 1 · 1 |
| roles present | 11 of 19 |
| race | Remnant (`ShipType Remnant`), 102 modules |

Absent roles: colony, construction, freighter, platform, prototype, scout, ssp, supply.

## Catalogue

No traits, no dials, no racial module. Early menu: `auto_turets_mk1` (75 dps/cell), `PlasmaThrower`
(280/cell), `FusionTurret3x3`. First torpedo does not appear until the **11,380** rung, so a 480-rung
frigate has no tube at all.

Hulls are researchable at a 480 reach (`FrigateConstruction` unlocks `Remnant/AncientFrigate` for
`<ShipType>Remnant</ShipType>`), and every Remnant hull also has a duplicate entry on a `Secret` tech
nobody can buy - which is how the stock designs exist. A Remnant *player* ladder: `XenoGunship` 44 at
700, `Xeno Cruiser` 368 at 1,380, `Mothership` 1,380 and `Behemoth` 4,096 at 11,380,
`XenoHeavyCruiser` 474 at 14,881.

## Theme

The bench, and it should stay one. All 22 stock designs are broken (secret-tech hulls/modules), so C8
is not a line; `Ancient Frigate` (144 cells, rung 4,570) and `Support Drone` are the two wall opponents
the race pass flies against. Nothing about it is tuned, which is what makes it fair.

## Gaps

Every design is broken; no colonial, civilian or scout content. Do not build a Remnant line.

## Printed by

`docs/status.md` (0017 snapshot, in deprecated `~/Code/STSA-Ship`; numbers in `00-index.md`); `python3 scripts/stsa/tech-line.py --race Remnant`.
