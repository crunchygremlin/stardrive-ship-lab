# S3 - beam gunline

strategy: S3
status: measured (E1 flown 2026-12-04) - loses; the line is a research detour until a longer beam lands
concept: damage per cell from the beam cluster, on a hull that holds the range the beam is built for.

primary:   beam
secondary: defence
tertiary:  power

ratios (frigate, `LLM E1 Gunline`, 108 cells):

| cluster | cells | share |
|---|---:|---:|
| beam (6 x `PhasorTurret2x2`) | 24 | 22 % |
| defence (3 x `Shield_1KW` + armour) | 41 | 38 % |
| power (7 x `Fusion Reactor` + 2 x `CombatEngine_2x1` as store) | 32 | 30 % |
| command + conduit | 11 | 10 % |

why
- **Beam is the cheap damage path on paper**: `LaserBeamTurrets` enters at 160 and `Phasors` at 1,200
  lands a 6,300-range turret at 192 dps in 2x2 - 48 dps a cell, which beats `ArmoredTurret`'s 46.
- **But the range is the wrong side of the fight**: the stance aims at 0.9 x 6,300 = 5,670, and from
  the arena's 10,300 start the ship has to cross every rival's envelope to get there. The measured
  opening is 7 s and the firing stops at 10-20 s.
- **Power is the hidden cost of the cluster**: phasors draw ~237/s each, so six of them need more
  flow than five reactors give. The E1 fit therefore runs 7 reactors and two combat-engine stores
  (4,700 store, 130 % coverage). Without that, Gate 1 reports `LowWeaponPowerTime` and
  `LowBurstPowerTime` Critical - a beam hull that never fires.

ships

| rung | design | hull | cells | bill (locked) | status | E1 same-rung L |
|---|---|---|---:|---|---|---|
| frigate | `LLM E1 Gunline` | Terran/Heavy Gunboat | 108 | 1,200 (`Phasors`) + plant | flown | 2.27 (0/4) |
| cruiser | `LLM E1 Beam Cruiser` | Terran/LightCruiser | 270 | 1,680 hull + 1,200 `Phasors` | flown | 6.07 (0/4) |

research order (the picker's order, cheapest locked bill first)
1. `LaserBeamTurrets` 160 -> `LaserTurret2x3`; `FocusedLaserBeam` 200 / `Energy Cannons` 200 -> the
   4,000-4,500 band.
2. `Phasors` 1,200 -> `PhasorTurret2x2` (6,300). Lands `LLM E1 Gunline` - but its bill is above the
   S1 frigate's 810, so the picker buys S1 first.
3. `Cruisers` 1,200 -> `Terran/LightCruiser` (reach 1,680). Lands `LLM E1 Beam Cruiser`.
4. `Photon Cannons` 1,200 -> the 7,200 photon step; the next build's gun.
5. `PlasmaThrowers` 350 / `Thalaron Blaster` 450 / `Fusion Beam` 460 / `FocusedFusionBeam` 660 -> the
   short bands and the fusion turret; no ship built, and the short bands cannot cross the 10,300 start.
6. The cluster's last gun is the 7,200 photon. Nothing above it exists in this tree, which is why
   the line cannot be repaired by spending more research.

measured (E1 field, tag `e1` / `e1bench`, arena `arena-20261204-071817.json`)
- `LLM E1 Gunline`: same-rung 2.27 median, 0 of 4 won; lost to the brawler 5.74 / 3.76 and split the
  standoff 0.68 / 0.78. vs `b2c5` 3.92 / 3.67; vs `b3c6` 14.40 / 16.12.
- `LLM E1 Beam Cruiser`: same-rung 6.07 median, 0 of 4 won; lost to the kinetic cruiser 3.37 / 8.77
  and to the missile cruiser 0.00 with **zero damage dealt** - it never closed inside 10,532.
- Flight read: the guns do fire (`PhasorBeam` 16-104 shots a flight, 783 damage a shot), so this is
  not a power or acquisition failure. The mechanism is the band: at 6,300 the ship is inside every
  rival's envelope for the whole exchange and cannot trade with a 9,100-13,000 battery.
- Verdict: **drop the beam gunline as a line**; keep the cluster as a source of the next gunrung
  (`PhotonCannons` 7,200) and as the PD-band laser module.

evolution
- Do not buy more phasors. The next beam test is a **single 7,200+ photon fit** at cruiser cells, or
  nothing - a 6,300 gun on a hull that must close is a worse kinetic ship.
- The PD screen (`pd` cluster) is still unbuilt: the slow hull fails Gate 1 with `NEVER-IN-RANGE`
  at 4,600, and the fast hull (`LLM Intcept PD` chassis) needs a re-lay before real `VulcanCannon`
  mounts can join the spine conduits. Status: open, no legal E1 build.
- Re-open if a beam module at 9,000+ lands, or if the start range becomes an arena option.
