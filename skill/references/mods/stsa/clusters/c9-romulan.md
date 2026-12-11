# STSA / C9 Romulan - cluster

mod: Star Trek: Shattered Alliance
kind: cluster
id: C9
scope: Romulan

Data only; the method is `../../../../SKILL.md`.

## Numbers

| | |
|---|---:|
| designs | 102 |
| broken | 1 |
| on another race's hull | 7 |
| by era (E1..E6) | 71 · 3 · 5 · 2 · 18 · 3 |
| roles present | 12 of 19 |
| race | Romulan (`ShipType Romulan`), 144 modules |

Absent roles: colony, construction, freighter, prototype, ssp, supply, troop.

## Catalogue

No theme has been written down for this line. The only built evidence is the era-2 corvette pass on
`Rom_V1 Starglider` (74 cells, rung 600): `LLM-Talon V1 Starglider` mk1-mk3 at builds 543 / 543 / 578,
all 2W 0D 4L, exchange 1.70x / 1.92x / 0.95x. The mk2 added no cost over mk1 - a drive/gun fit that
does not change the bill.

The plan file is `specs/romulan-line-plan.md`; module numbers come from
`python3 tools/race-brief.py --race Romulan --json`.

## Theme

Unwritten. Do not infer one from the hull names; run the brief first.

## Gaps

No colony, construction, freighter, troop, supply or prototype design, and E4 has two ships against
E6's three. Romulan is 102 designs with one built corvette line and no written theme.

## Printed by

Scan for counts; `race-brief.py` for modules and hulls; `records/race-lines.md` for the corvette rows.
