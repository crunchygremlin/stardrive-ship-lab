# STSA / C1 Cordrazine - cluster

mod: Star Trek: Shattered Alliance
kind: cluster
id: C1
scope: Cordrazine, Draylok, Human, Kulrathi, Opteris, Pollops, Ralyeh, Vulfen

Data only; the method is `../../../../SKILL.md`. Flags and the rung ladder: `../00-index.md`,
`../ladder.md`.

## Numbers

`docs/roster.md` and `docs/status.md`, scan 2026-12-03.

| | |
|---|---:|
| designs | 1,182 |
| broken | 43 |
| on another race's hull | 466 |
| by era (E1..E6) | 793 · 85 · 36 · 11 · 168 · 89 |
| roles present | 19 of 19 |
| races | 8 |

| race | `ShipType` | designs | modules |
|---|---|---:|---:|
| Cordrazine | `Cordrazine` | 140 | 147 |
| Draylok | `Draylok` | 156 | 151 |
| Human | `Terran` | 268 | 194 |
| Kulrathi | `Kulrathi` | 227 | 163 |
| Opteris | `Opteris` | 100 | 153 |
| Pollops | `Pollops` | 81 | 125 |
| Ralyeh | `Ralyeh` | 135 | 141 |
| Vulfen | `Vulfen` | 75 | 126 |

## Catalogue

Shared `energy_torpedo_mk1` (1x3, 45°, **875 dps/cell**, 5,000, by 700 or 600 Militaristic),
`energy_torpedo_mk2` (2x4, 727/cell, 8,000, by 2,600-2,700), `phased_cannon` (2x2, 180°, 72/cell,
4,000, by 150) and `auto_turets_mk1` (2x4, 180°, 75/cell, 5,000) on the flanks, the 15°
`particalPhasor_beam_mk1` (1x3, 80/cell, 6,000) as a bow gun, `Plasma_Thrower_Red`/`Purple` as the
knife fight, `ablative_ship_armor_Small` (16,469 hp/cell at 19,330) and `advanced_CanopyShields`
(14,000 shield/cell at 18,200).

Cheapest hull per rung, cells in brackets (`race-brief.py`):

| race | corvette | frigate | cruiser | battleship | capital |
|---|---|---|---|---|---|
| Cordrazine | 100 Litving 36 | 480 Metving 88 | 1,380 Storving 214 | 4,880 Dodaving 422 | 11,380 Mordaving 971 |
| Draylok | 100 Crescent 40 | 480 Scythe 96 | 1,380 Bird of Prey 388 | 4,880 Warbird 1,154 | 11,380 Sentinel 2,576 |
| Human | 0 Hunter 48 | 380 HeavyGunboat 98 | 1,280 LightCarrier 420 | 4,780 Battleship 780 | 11,280 Dreadnought 1,376 |
| Kulrathi | 0 Razor 40 | 380 Claw 170 | 1,280 Mauler 336 | 4,780 Ravager 900 | 11,280 Yamamoto 1,616 |
| Opteris | 0 Worker 40 | 380 Soldier 104 | 1,280 Chitin 388 | 4,780 Hiver 818 | 11,280 Queen 1,686 |
| Pollops | 100 Thicket 26 | 480 Fern 92 | 1,380 Chrysalis 242 | 4,880 Corpse Flower 592 | 11,380 Entangler 1,621 |
| Ralyeh | 100 Missionary 18 | 480 Zion 66 | 1,380 Acolyte 268 | 4,880 Sceptre 447 | 11,380 Godcaller 1,202 |
| Vulfen | 0 Type III 28 | 380 Type VII 142 | 1,280 Type X1 320 | 4,780 Type XIII 708 | 11,280 Type XIX1 1,411 |

## Theme

Torpedoes on the centreline, cannons on the flanks, the lance on the bow; `ShortRange` while the
battery is inside 5,000, `Artillery` once the mk2 and plasma arrive.

Dial separates them, not design: Vulfen assault (-20 % cost, +0.2 aim, -20 % module hp), Kulrathi
house (-20 %/+20 %), Human plain Militaristic, Opteris `Blind` (-0.2 aim, so a `Bridge` +6
`TargetAccuracy` is worth most there), Cordrazine and Ralyeh +20 % hp but start at 100, Draylok -20 %
cost, Pollops no dial at all.

First ship of record: `LLM-Hunter Lance mk1` (Human, 48 cells, rung 560, build 436) 2W 0D 2L after the
engine swap, tube lands 186,733 raw on the drone and cannot return fire from the 10,000-range gunship.

## Gaps

466 designs sit on another race's hull, the largest foreign share in the mod; 43 are broken. Roles are
all present. The corvette pass covered all eight races at rungs 600-700 with three fits each.

## Printed by

`python3 tools/stsa-scan.py --repo stardrives/stardrive1 --mod "Star Trek" --out docs` for the
inventory; `python3 tools/race-brief.py --race <race> --json` for the hulls and dials.
