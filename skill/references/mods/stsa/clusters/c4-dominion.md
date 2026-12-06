# STSA / C4 dominion - cluster

mod: Star Trek: Shattered Alliance
kind: cluster
id: C4
scope: Dominion

Data only; the method is `../../../../SKILL.md`.

## Numbers

| | |
|---|---:|
| designs | 121 |
| broken | 1 |
| on another race's hull | 6 |
| by era (E1..E6) | 90 · 5 · 2 · 2 · 15 · 7 |
| roles present | 12 of 19 |
| race | Dominion (`ShipType dominion`), 132 modules |

Absent roles: bomber, construction, fighter, platform, prototype, ssp, supply.

## Catalogue

The cost/hp pair is the best in the tree (-20 % build, +20 % module hp, Militaristic), but the modules
are weaker at every node: `dom_energy_torpedo_mk1` 816 dps/cell by 600 against C1's 875,
`dom_particalPhasor_beam_mk1` 97/cell at 5,400, `Dom_ablative_ship_armor_Small` 12,302/cell against the
generic 16,469. Hulls: `Dom_Chimera` 128 at 380, `Dom_Leviathan` 460 at 1,280, `Dom_Enslaver` 651 at
4,780, `Dom_Devastator` 843 at 11,280.

## Theme

Hulls and discounts, not modules: the deepest small hull it owns with the race's 45° torpedoes, and
the saved 20 % spent on more hulls. `ShortRange`. `Engineered Soldiers` (+0.4 ground) makes the troop
rung a real step here. Corvette pass `LLM-Chain Insidious` mk1-mk3 at rung 600, exchange 1.85x / 0.48x
/ 0.85x - the extra guns did not buy damage on this hull.

## Gaps

No bomber, fighter, platform, construction, supply or prototype design; E4 has two ships.

## Printed by

`python3 tools/race-brief.py --race Dominion --json`; scan for counts.
