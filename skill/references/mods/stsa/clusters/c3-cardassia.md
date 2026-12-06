# STSA / C3 Cardassia - cluster

mod: Star Trek: Shattered Alliance
kind: cluster
id: C3
scope: Cardassia

Data only; the method is `../../../../SKILL.md`.

## Numbers

| | |
|---|---:|
| designs | 143 |
| broken | 1 |
| on another race's hull | 10 |
| by era (E1..E6) | 95 · 14 · 6 · 2 · 24 · 2 |
| roles present | 12 of 19 |
| race | Cardassia (`ShipType Cardassia`), 135 modules |

Absent roles: battleship, colony, construction, platform, prototype, ssp, supply.

## Catalogue

Torpedoes first: `Car_PhotonTorpedoMk1` 560, Mk2 2x3 5,273, `Car_HeavyPhotonTorpedoMk1/2`,
`torpedo_bomb_mk1` 2x5 11,250. Disruptors second: `Car_DisruptorCannonMk1-3` and the 3x8
`Car_DisruptorBeamMk3`. Free `LaserBeamTurret2x2` as filler. Race shields: `Car_frigate_shealds`,
`Car_advanced_crusier_sheaild`, `Car_ArmoredShield4x4`, `Car_CanopyShield`.

**The generic plates are dead here; the race's own is not.** `SteelArmorSmall`,
`PlaSteelArmorSmall` and `CompositeAlloys` are DEAD for Cardassia, but `Car_SteelArmorSmall` is live at
**reach 0** from free `ArmorTheory` (`race-brief.py --race Cardassia`). Ceramic (1,550) is the first
upgrade. `PowerSolar` on the Dagger is a power decision, not a plate shortage.

`Hull:` takes the HullName tag (`Cardassia/Car_Kimal`, not `Cardassian/Car_Kimal`); the wrong path
compiles and then the game refuses it.

## Theme

The gunboat that arrives with more tubes than it should. Forced Labour (-25 % build, -25 % module hp)
plus a free corvette hull: more hulls, leaner. Militaristic + Eagle Eyed, so massed 45-degree torpedoes
land at bills where a beam ship would miss. `ShortRange` on tubes, `Artillery` from the 90/180° heavy
battery. `LLM-Kimal Javelin mk1` (rung 560, 100 cells, 14,289 dps in six tubes) went 8-0 in four
matchups; the corvette pass is `LLM-Sabre Kimal` mk1-mk3 at rung 600, exchange 1.95x / 3.30x / 3.85x.

## Gaps

No battleship at any era and no colony, construction, platform, supply or prototype design; E4 has no
combat ship.

## Printed by

`python3 tools/race-brief.py --race Cardassia --json` for the live plate and hulls; scan for counts.
