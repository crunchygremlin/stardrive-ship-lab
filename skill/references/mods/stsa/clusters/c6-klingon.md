# STSA / C6 Klingon - cluster

mod: Star Trek: Shattered Alliance
kind: cluster
id: C6
scope: Klingon

Data only; the method is `../../../../SKILL.md`. Rungs and rung buys: `../ladder.md`.

## Numbers

| | |
|---|---:|
| designs | 188 |
| broken | 1 |
| on another race's hull | 5 |
| by era (E1..E6) | 137 · 12 · 13 · 8 · 9 · 9 |
| roles present | 13 of 19 |
| race | Klingon (`ShipType Klingon`), 158 modules |

Absent roles: colony, construction, platform, prototype, ssp, supply.

## Catalogue

Disruptors first: `Kling_DisruptorCannonMk1` (2x2, 224 dps, 4,000, reach 150) on corvettes and
frigates, `Kling_DisruptorBeamMk1/Mk2` (3x8, 7,200) on cruisers, `Klingon_kenetic_disrupter` (4x6,
3,180 dps, 10,800, reach 4,540) from the battleship rung. Then photons
(`Kling_PhotonTorpedoMk1` 1x4, 1,594 dps, 4,500, reach 560; Mk2) and the 4,480-reach
`torpedo_bomb_mk1` battery on battleships and capitals; plasma throwers from Plasma Vectoring II;
missiles for standoff.

Hull ladder: D12Brel 48 (0), D10Riskadh 170 (380), D11OneWing 70 (600), Vorcha 358 (1,280), Kvort 258
(1,600), VoDleh 280 (2,600), Kron 758 / BirdOfDeath 725 / D7Ktinga 262 (4,780), FekLhr 438 (6,600),
C9Warblood 1,124 (11,280), QehRal 1,188 (14,781), NeghVar 1,665 (23,781).

## Theme

Fast and cramped: fill the E block with `CombatEngine_2x1`, keep mass down, cockpit and sensor only,
no barracks or hangar unless the role demands it. `ShortRange` for cannon and plasma; `Artillery` only
when the damage is torpedoes and long beams.

Arcs are wide and merging: main tubes and heavy beams on the centreline (`x = GuiDWidth/2`) so their
arcs overlap into one forward cone, turrets on the flanks. Front-line ships are attack-run ships -
weapons-forward bow, `ShortRange` or `AttackRuns` on a fast hull; the capital's damage comes from the
heavy beam on the centreline with torpedoes as the signature and arc-widener. Point defence is not
optional once the enemy mounts it.

The line is the largest built one: 39 `.design` files in the root of `designs/`, plus the `e4/`
variants, priced by `scripts/stsa/line-groups.py`.

## Gaps

No colony, construction, platform, supply or prototype design. `Klingon_cloaked_torpedo` (2x6, 1,000
ordnance) is mounted by zero designs; the BirdOfDeath line jumps E3 to E5 with nothing between.

## Printed by

`python3 scripts/stsa/tech-line.py --race Klingon` for rungs; `python3 scripts/stsa/line-groups.py` for the line.
