# STSA / C10 StarFleet - cluster

mod: Star Trek: Shattered Alliance
kind: cluster
id: C10
scope: StarFleet

Data only; the method is `../../../../SKILL.md`.

## Numbers

| | |
|---|---:|
| designs | 199 |
| broken | 17 |
| on another race's hull | 43 |
| by era (E1..E6) | 145 · 11 · 13 · 2 · 19 · 9 |
| roles present | 16 of 19 |
| race | StarFleet (`ShipType fed`), 168 modules |

Absent roles: bomber, construction, ssp.

## Catalogue

**Phasers, and only the cannon family has wide arcs**: free `Fed_PhaserCannon` 90°, the 2x2 180° at
150, the 3x3 **360°** at 2,210, the 4x4 heavy 180° at 6,070. `Phasor_Beam_mk1/2/3` are 15/45/90° bow
lances; mk3 is 3x8, 11,000, and only fits the bow triangle. **Photons** are the signature: Mk1 (1x3,
45°) and Mk2 (2x6, 45°) as a massed forward rake, Heavy Mk1 (3x6, 90°) and Heavy Mk2 (3x8, **180°**,
8,593 dps, 11,000) as the standoff battery. Quantum is skipped: 5,480 and 12,340 buy range and cells,
not the photon identity.

**Shields**: `Fed_Shield_1KW` (600 research, 12,665 hp in 4 cells) tiles; `Fed_CanopyShield` (10,700,
100,556 in a 3x6) is the bow wall, two side by side for 6x6; `Fed_ArmoredShield4x4` (5,200) is bought
as the canopy gate, not for 2,155 hp/cell. `Fed_Shield_10KW` (1,978/cell) is not bought.
`Fed_frigate_shealds` is FrigateModule-only.

**Armour**: steel 210 -> plastic 660 -> ceramic 1,760 -> `Fed_Organic_Bioplates_Small` (18,810 hp/cell
at 4,260) -> `Fed_Organic_cristal_Small` (25,080 at 9,360). Composite, crystal and ablative ship plate
(20,652 at 19,330) are dominated.

**Engines** are warp-heavy and STL-light: `WarpEngine_2x2` (360, 468k warp) fits the Excelsior,
`WarpEngine_3x3` (960, 1.37M) starts at the Akira (38 origins), `WarpEngine_4x4` (2,960, 3.17M) fits
only the Sovereign and Galaxy. Hulls: Oberth, Miranda, Excelsior (450 cells), Akira (642), Sovereign
(1,096).

## Theme

Defence is the identity; the Federation closes once and volleys, it does not attack-run. `ShortRange`
while the battery is 45° photons, `Artillery` from the 90° heavy photon and the 11,000-range beam.
Excelsior ordering of record: plate first, then arcs, then interceptors, then block shields, canopy
last. A detached nacelle needs a relay: `BosonTransmiter` is a 1x1 `PowerPlant` with `Restrictions IOE`
and `PowerRadius 4`, so it carries power onto an engine cell and relays light each other.

The line's rungs 210-10,700 are built in `designs/fed/` (16 files): Cutter, Sabre, Bulwark, Flak,
Halberd, Rampart, Aegis, Sentinel, Shield, Phalanx, and the Akiras Spear and Lance. `LLM-Sovereign
Vanguard mk1` (1,096 cells, build 8,350, rung 11,380) adds eight 3x8 heavy photon Mk2 and 70,637 dps,
4W 4D 2L at 90 s. The corvette pass is `LLM-Sabre Defiant` mk1-mk3 at rung 700, 1.24x / 1.20x / 1.50x.

## Gaps

No bomber, construction or ssp design; only 5 battleships; E4 is two carriers. 43 designs sit on
another race's hull.

## Printed by

`python3 tools/race-brief.py --race StarFleet --json`; `python3 tools/design-bill.py designs/*.design --race
StarFleet` (on the default Klingon race every Fed module reads DEAD and every rung 0).
