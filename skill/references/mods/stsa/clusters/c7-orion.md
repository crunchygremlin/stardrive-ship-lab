# STSA / C7 Orion - cluster

mod: Star Trek: Shattered Alliance
kind: cluster
id: C7
scope: Orion Syndicate

Data only; the method is `../../../../SKILL.md`.

## Numbers

| | |
|---|---:|
| designs | 24 |
| broken | 9 |
| on another race's hull | 14 |
| by era (E1..E6) | 16 · 0 · 2 · 0 · 4 · 2 |
| roles present | 5 of 19 |
| race | Orion Syndicate (`ShipType Corsair`), 94 modules |

Absent roles: battleship, bomber, capital, colony, construction, corvette, cruiser, freighter,
platform, scout, ssp, supply, support, troop.

## Catalogue

Shares `ShipType Corsair` with C2, so `Style=Corsair` is ambiguous and the scan is first-match-wins -
do not read this design count as authoritative. The same hull patch gives it
`Corsair/HeavyFrigate` at 480; the best gun at that rung is `auto_turets_mk1` (75 dps/cell, 5,000,
180°). No unique module family of its own.

## Theme

Pirate content fix first, layout second - identical to C2. `LLM-Ledger Corsair` mk1-mk3 flew the
corvette pass at rung 480: 0.16x / 0.39x / 0.54x, all losses, the 5,000-range turret never bearing on
the 10,000-range Gunship.

## Gaps

Nine broken designs, 14 foreign, five roles ever covered, and no era between E2 and E4. A pirate line
for Orion is the same tech-file fix plus its own chassis.

## Printed by

`docs/status.md`; `python3 tools/race-brief.py --race "Orion Syndicate" --json`.
