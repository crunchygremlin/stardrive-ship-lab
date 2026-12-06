# Star Trek: Shattered Alliance - ladder

mod: Star Trek: Shattered Alliance
kind: ladder
id: -
scope: research rungs, prices, race dials, plate

Data only; the method is `../../../SKILL.md`.

## Rungs

Reach = root-cumulative research; real = the mod's own points. Klingon, via
`python3 tools/tech-line.py --race Klingon`. Every race shares this skeleton except the trait-gated
start: 8 races start at 0, 7 at 100, Remnant's first combat hull is a 700 corvette, and five race files
own none.

| reach | real | hulls (cells) |
|---|---:|---|
| 0 | 0 | D12Brel corvette (48), KTar scout (18) |
| 380 | 420 | D10Riskadh frigate (170), Kvek frigate (158) |
| 600 | 720 | L24KomoVal corvette (130), D11OneWing corvette (70) |
| 1,280 | 1,820 | Vorcha cruiser (358), SuQJagh cruiser (280) |
| 1,600 | 2,450 | Kvort frigate (258), Raptor fighter (38) |
| 2,600 | 4,850 | VoDleh frigate (280), D4Predator corvette (108) |
| 4,780 | 9,560 | Kron battleship (758), BirdOfDeath (725), D7Ktinga frigate (262) |
| 6,600 | 13,200 | FekLhr cruiser (438) |
| 11,280 | 22,560 | C9Warblood capital (1,124) |
| 14,781 | 29,560 | QehRal capital (1,188) |
| 23,781 | 47,560 | NeghVar capital (1,665) |

The bottom three rungs are 720 real points together; 4,780 is 9,560 by itself, and everything past
FekLhr at 6,600 is 34,360 of the 47,560 to the top.

## What a rung buys

`tech-line.py --fruit` gives what a rung can buy off its own path. The last two are the trap: 18,621
and 81,144 dps, but `StationModule`/`PlatformModule` role flags, so no ship can mount them.

| module | reach | real | cells | dps | range |
|---|---:|---:|---|---:|---:|
| `Kling_DisruptorCannonMk1` | 150 | 150 | 2x2 | 224 | 4,000 |
| `auto_turets_mk1` | 160 | 160 | 2x4 | 600 | 5,000 |
| `MissileLauncher1x3` | 380 | 420 | 1x3 | 52 | 13,000 |
| `AdvancedKineticTurret_3x3` | 400 | 450 | 3x3 | 321 | 6,600 |
| `DisruptorTurret3x3` | 440 | 500 | 3x3 | 300 | 6,500 |
| `PlasmaThrower` | 530 | 620 | 2x2 | 1,120 | 800 |
| `Kling_PhotonTorpedoMk1` | 560 | 660 | 1x4 | 1,594 | 4,500 |
| `Kling_DisruptorBeamMk2` | 590 | 700 | 3x8 | 315 | 7,200 |
| `MRM mk1` / `LRMmk2` | 3,200 | 6,400 | 2x2 / 3x3 | 178 / 354 | 5,000 / 13,000 |
| `Klingon_kenetic_disrupter` | 4,540 | 9,080 | 4x6 | 3,180 | 10,800 |
| `Kli_orbital_defence_torpedo` | 480 | 550 | - | 18,621 | station only |
| `Kli_station_hevey_torpedo_mk1` | 5,380 | - | 5x6 | 81,144 | station only |

## Race dials

`ShipDesign.GetCost` = module `Cost` sum x `ProductionPace` x (1 + `Traits.ShipCostMod`); the same
trait stack sets `ModHpModifier`. Printed by `race-brief.py --json`, 2026-12-02.

| races | build cost | module hp | traits |
|---|---:|---:|---|
| StarFleet | **+25 %** | **+45 %** | Starfleet Standards + Skilled Engineers |
| Cardassia | **-25 %** | **-25 %** | Forced Labour |
| FreeBorg | -30 % | +20 % | Drone Shipyards + Collective Adaptation |
| Klingon, Kulrathi, Dominion | -20 % | +20 % | Naval Tradition + Skilled Engineers |
| Draylok | -20 % | 0 | Naval Tradition |
| Vulfen | -20 % | **-20 %** | Naval Tradition + Haphazard Engineers |
| Romulan, Cordrazine, Ralyeh, vulcan | 0 | +20 % | Skilled Engineers |
| Human, Opteris, Pollops, Remnant, Corsairs, Draugar, Orion | 0 | 0 | - |

Free kit, two shapes: 33 modules for the eight Militaristic peoples (Human, Kulrathi, Opteris, Vulfen,
Klingon, Cardassia, Romulan, Dominion), 23 for everyone else. The ten extra are steel plate, six laser
batteries and `Fighter_Shield` at 0 instead of 250; the same trait puts the free corvette at 0 instead
of 100.

## Plate

`ArmorTheory` (210) unlocks steel; the module is per people:

| people | steel `SteelArmorSmall` |
|---|---:|
| generic (13 peoples) | 2,000 hp, 1 credit, mass 6 |
| vulcan | `Vul_` 2,640 |
| StarFleet | `Fed_` 2,508 |
| FreeBorg | `Bor_` 2,244 |
| Klingon | `Kli_` 1,628; `Kli_PlaSteelArmorSmall` 1,791, 3 credits, mass 3 |
| Dominion | `dom_` 1,494 |
| Romulan | `Rom_` 1,476 |
| Cardassia | `Car_` **756** |

`Structure` (200 hp, `IO`, free) is the 0-rung filler until the 210 is paid.

## The built line

`designs/` by folder (2026-12-03): Klingon line in the root (39 files), `fed/` 16, `vul/` 6, `car/` 5,
`rom/` 5, `cor/` 4, `e4/` 4, `c1/` 25, `dom/` 3, `borg/` 3, `orion/` 3, `wip/` 2. `docs/designs/` holds
the 40 published ones the line pages quote.

The era-2 corvette pass (`specs/race-lines.md`): 18 races, one hull each, three fits, **52 designs**,
256 bench flights at tags `<race>-`; rungs 480-700, bills 1,060-3,400, builds 543-2,283, **rung == hull
rung** on all 52. Bench is `Support Drone` (winnable), `Captured Gunship` (10,000-range kiter) and
`Ancient Frigate` (144 cells, rung 4,570, ceiling).

| best | exchange | worst | exchange |
|---|---:|---|---:|
| Ralyeh `Priest` mk1 | 8.55x (550k / 64k) | Corsairs `Wake Corsair` mk1 | 0.11x |
| FreeBorg `Interceptor` mk2 | 5.73x (1.2M / 201k) | `Taurik Lance` mk2 (missiles) | 0.21x |
| Ralyeh `Priest` mk3 | 5.48x | Corsairs mk3 | 0.36x |
| Cardassia `Sabre Kimal` mk3 | 3.85x | Pollops `Coppice` mk2/mk3 | 0.00x (zero shots) |
| Vulfen `Type V` mk2 | 3.82x | Dominion `Insidious` mk2 | 0.48x |

Newer rungs of record: `LLM-Hunter Lance mk1` (Human, 48 cells, rung 560, build 436) 2W 0D 2L;
`LLM-Sovereign Vanguard mk1` (1,096 cells, build 8,350, rung 11,380, eight 3x8 heavy photon Mk2,
70,637 dps) 4W 4D 2L at 90 s; `LLM-Akira Spear mk1` and `Lance mk1` (642 cells, rung 10,700), the
Lance trading 51k bow dps for 31k at fwd45 and 10,000 range. Per-design rows:
`specs/race-lines.md`; group prices: `tools/line-groups.py`.
