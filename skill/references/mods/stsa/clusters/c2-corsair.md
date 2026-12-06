# STSA / C2 Corsair - cluster

mod: Star Trek: Shattered Alliance
kind: cluster
id: C2
scope: Corsairs, Draugar

Data only; the method is `../../../../SKILL.md`.

## Numbers

| | |
|---|---:|
| designs | 29 |
| broken | 25 |
| on another race's hull | 28 |
| by era (E1..E6) | 25 · 3 · 1 · 0 · 0 · 0 |
| roles present | 7 of 19 |
| races | 2 |

| race | `ShipType` | designs | modules |
|---|---|---:|---:|
| Corsairs | `Corsair` | 13 | 86 |
| Draugar | `Draug` | 16 | 87 |

Absent roles: battleship, bomber, carrier, colony, construction, corvette, freighter, platform,
prototype, scout, supply, ssp.

## Catalogue

Both races are `ShipType Corsair` and as shipped have **no reachable combat hull**: the only combat
entry names `<ShipType>Corsairs</ShipType>`, which no empire is. With the hull patch (below) both get a
480-research `Corsair/HeavyFrigate`, 200 cells. Best gun at that rung is `auto_turets_mk1` (2x4, 180°,
4,200 dps at 5,000, 75/cell); `Fighter_Shield` and a Bridge fill the rest.

Draugar is a wing and a titan: three fighter hulls on `StarshipConstruction`/`Corvettes` and one
`Draug Flagship Hull` at `Titans`, with no corvette, frigate, cruiser or battleship between.

## Theme

Pirate line begins with a tech-file fix, not a layout:
`python3 specs/mod-patches/0001-corsair-heavyfrigate-hull.py` adds one `UnlockedHull` entry
(`Corsair/HeavyFrigate`, `<ShipType>Corsair</ShipType>`) to `FrigateConstruction` in every install,
idempotently. It is a script, not a `.patch`, because the folder `Technology/Ship construction/` has a
space. Reapply after a reinstall.

`LLM-Blackwake Frigate mk1` (200 cells, rung 510, build 794, 100 % fill) mounts 7 x `auto_turets_mk1`,
Bridge, 6 x `Fighter_Shield`, 2 x `Fusion Reactor`, 9 x `CombatEngine_2x1`; flew 0W 0D 4L at `cor-`,
0-7 connected hits against the 10,000-range Ancient Frigate.

## Gaps

C2 is the only cluster that stops before E6 (nothing past 13,000), 25 of 29 designs are broken, and 12
roles have never had a design. Draugar has no hull at any rung and cannot be built.

## Printed by

`docs/status.md` and `docs/roster.md` (scan); `python3 tools/race-brief.py --race Corsairs --json` for
the patched hull and rung.
