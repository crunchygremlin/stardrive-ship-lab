# STSA / C11 vulcan - cluster

mod: Star Trek: Shattered Alliance
kind: cluster
id: C11
scope: vulcan

Data only; the method is `../../../../SKILL.md`.

## Numbers

| | |
|---|---:|
| designs | 113 |
| broken | 0 |
| on another race's hull | 46 |
| by era (E1..E6) | 85 · 6 · 4 · 2 · 14 · 2 |
| roles present | 14 of 19 |
| race | vulcan (`ShipType vulcan`), 125 modules |

Absent roles: bomber, construction, prototype, ssp, supply.

## Catalogue

The armour race: `Vul_ablative_ship_armor_Small` 21,739 hp/cell at 19,330; even
`Vul_Ceramic_Armor_Small` is 4,290/cell at 1,760 against the generic 3,250, with Skilled Engineers
(+20 % module hp) and no cost modifier.

Guns are cannon-first: `vul_phased_cannon` (2x2, **180°**, 92 dps/cell, 4,400) is the wide-arc mount by
the 480 rung. `vul_particalPhasor_beam_mk1` is 103 dps/cell at 6,600 but **15°** - a bow lance only;
mk2 110/cell, 8,800, same 15°. `vul_energy_torpedo_mk1` 870/cell at 700.

21 hulls, the most of any race: Hellis 68 / Minta 46 at 100, Taurik 196 and Ktra 188 at 480, Mirres 342
at 1,380, Tran 678 at 4,880, Trankis 962 at 11,380.

## Theme

Ceramo-plated 180° cannon ships at `ShortRange`, closing to 4,400 and holding; the lance is a refit for
a bow-on hull, torpedoes the finisher, and neither replaces the cannon. `Logic and Discipline` is +10 %
research, -10 % maintenance, so the quicker lab goes on plate, not a second gun family.

Built: `LLM-Minta Vanguard mk1` (46 cells, rung 510, build 230) 0W 0D 4L; `LLM-Taurik Lance mk1` (196
cells, rung 510, build 1,278) 0W 0D 4L with 5,121 dps; `LLM-Taurik Lance mk2` (25 x
`MissileLauncher1x3`, 1,312 dps at 13,000, rung 510) 69.7 % against the Ancient Frigate but zero damage
to either opponent. Corvette pass `LLM-Sehlat Sovar` mk1-mk3 at rung 700, 1.98x / 1.33x / 1.18x.

## Gaps

No bomber, construction, supply or prototype design; E4 has two ships. 46 designs sit on another
race's hull, the largest foreign share after C1 and C5.

## Printed by

`python3 tools/race-brief.py --race vulcan --json`; `specs/vulcan-line-plan.md`.
