# Evolutions — lineage depth of the 311 content designs

`Evolutions=N` in a `.design` header is the number of recorded evolution steps
from the design's **root** in its own testing lineage. The root is `0`; each
recorded rebuild, knob, gun, stance, armour or layout change from the parent
adds `1`. This is the same convention as `FIELD.md` (`evo` = distance from the
root: 6 authored roots at 0, 24 children kept at 1–4).

Rules used to derive the counts:

- The root of a line is its first design; a stock design used only as a
  starting skeleton is the start, not a step (`LLM Kestrel FA1`, `FB Rocket
  Fighter`, `FB Polaron Fighter`, `FB B6 Escort`, `FB CV LongRange` = 0).
- A recorded intermediate that is no longer in `content/` still counts as a
  step on the chain (for example `LLM Kestrel CV18`, the Kestrel `CV` root,
  `FB B1/B2/B3`, `FB G1` is in content, `FB Worker MicroTorpedo Mk1`, the
  Kulrathi baselines, `LLM Kestrel CV8` etc.).
- Parallel arms built from the same generator/skeleton, and unrelated one-off
  test fits, are separate roots (`0`): the three `LLM S *` gun fits, the four
  `LLM G *`/`LLM G * S1` grid fits (each `S2` is one engine step from its
  `S1`), the six `LLM KIN R*` python builds are one walk (per rung, see
  below), the two `LLM M10R Hellstorm PD4/PD8` arms, `LLM Support Frigate
  L2/L3` and the two packer layouts `LLM M10R Hellstorm PD4 G/Gs` are each
  parallel variants of their stated parent, not steps from each other.
- A stance or armour-grade swap recorded against one parent is one step.
- All 311 content designs were checked: **89 are nonzero** (1–15 steps) and
  **222 are 0** (no recorded predecessor: fresh race-line packs, STSA crawl
  rungs, vulfen-line/all-hulls, old one-off test arms). Race lines were
  validated starters and not ablation-tuned; only the three Kulrathi tuned
  variants and the six Opteris beam refits carry a step.

## Source transcripts and records

Session transcripts live under
`~/.config/manicode/projects/<project>/chats/<timestamp>/chat-messages.json`
(read 2026-12-19; read-only evidence):

| record | what it holds |
|---|---|
| `Code/2026-11-26T08-11-22` | old flat test corpus: defence/shield series, `S`/`G` beam fits, `M10`/`M10R` line, `Intcept` PD series, `KIN` walk (`#249`), `Siphon`, `Beam Band`, `Aegis`, `E1`-precursors; `KINETIC-WALK.md` archived under `plan/mosan-audit/files/skill_references_evolution_KINETIC-WALK.md.json` |
| `aiinstructions/2026-11-29T00-22-23` | Wasp trio, Hammer, Kestrel CV/FA line start; `archive/carriers-2026-11-29.html` is the frozen Kestrel record |
| `Code/2026-11-29T06-11-19` | Kestrel CV15–CV26, TA1/TA1 SR/TA1 Flak SR |
| `Code/2026-11-29T23-54-28` | E1 strategy set (2026-12-04 within this long chat; `#108` copies/converts parents; `E1.md` archived under `plan/mosan-audit/files/skill_references_strategies_E1.md.json`), Support Frigate L1–L3, Locker Frigate L1 |
| `Code/2026-12-05T21-46-06`, `Code/2026-12-06T09-14-32`, `Code/2026-12-07T01-28-50`, `Code/2026-12-08T04-17-43` | FB fleet line: pace variants B1p/B2p/B3w, G1→G4 chain, `build_human_billet.py`; hub memory `memory/stardrive-ship-lab.md` 2026-12-06/07 entries |
| `Code/2026-12-09T06-15-40` | FB B6 Escort, CV LongRange, Polaron/Rocket fighters, Worker LRM/Polaron/MicroTorpedo Mk2, pack finals |
| `ships/packs/kulrathi-line/README.md` | 2026-12-10 one-knob ablation; Fang/Razor/Mauler promoted tuned variants, Talon/Ravager/Yamamoto baseline |

## Lineages

### Kestrel carriers and wings

- `LLM Kestrel CV` (root) `0`
- CV → CV2 `1` (flank armour → MicroTorpedo)
- CV2 → CV3 `2` (+2 RaiderBay); CV2 → CV4 `2` (turrets → lockers)
- CV2 → CV4 → CV5 `3` → CV6 `4` → CV7 `5` (CV7 = CV6 chassis + 2 Flak)
- CV7 → CV8 `6` (+2 Flak); CV7 → CV9 `6`, CV10 `6`, CV11 `6`, CV12 `6` (one knob each: plate→lockers, big lockers, CompositeAlloys, Ceramic)
- CV12 → CV13 `7` (+2 LRMmk1)
- CV13 → CV14 `8` (hangar pin FA1 on 4 bays); CV13 → CV15 `8` (PlaSteel + 2 LRMmk2); CV13 → CV16 `8` (+8 big lockers)
- CV16 → CV17 `9` (troop bays/barracks) → CV18 `10` (not in content: +2 EMP) → CV19 `11` (+AdvancedCellMed) → CV20 `12` (+2 barracks)
- CV20 → CV21 `13`, CV24 `13`, CV26 `13`, TA1 `13`
- TA1 → TA1 SR `14` (ShortRange stance) → TA1 Flak SR `15` (FlakTurret replacing 2 EMP)
- `LLM Kestrel FA1` `0` (first wing arm from stock Vulcan Scout template) → FA1P `1` (Ceramic → PlaSteel)
- `LLM Kestrel Talon` `0` (new wing design)
- `LLM Wasp Interceptor` `0` → `LLM Wasp Short` `1` (ShortRange stance); → `LLM Wasp Duo` `1` (gun/locker layout)
- `LLM Hammer Bomber` `0`

### FB line

- B1 `0` → `FB B1p Flagship` `1` (pace warp); B2 `0` → `FB B2p Battery` `1` (pace warp); B3 `0` → `FB B3w Screen` `1` (pace warp)
- `FB G1 Generalist` `0` → `FB G2 Generalist` `1` (169 armour + pace warp) → `FB G3 Generalist` `2` (cost-trimmed to 3,040: shields/5 armour removed) → `FB G4 Generalist` `3` (+259 Internal Bulkhead + plate)
- `FB Worker MicroTorpedo Mk1` `0` → `FB Worker MicroTorpedo Mk2` `1` (edge-O Crystal armour)
- `FB B6 Escort`, `FB CV LongRange`, `FB Polaron Fighter`, `FB Rocket Fighter`, `FB Worker LRM`, `FB Worker Polaron` `0` (new billets; no earlier design of their own)

### Kulrathi pack

- Baseline starter `0` → promoted tuned `1`: `LLM Kulrathi Fang` (CombatEngine_2x1 swap), `LLM Kulrathi Razor` (CombatEngine_2x1 swap), `LLM Kulrathi Mauler` (gun-heavy ArmoredTurret fit)
- `LLM Kulrathi Talon`, `Ravager`, `Yamamoto` `0` (baseline kept; rejected variants not promoted)

### Beam

- `LLM S Lamp`, `LLM S Heavy`, `LLM S Fusion` `0` (three parallel gun arms on one skeleton)
- `LLM S Heavy` → `LLM S Heavy BS` `1` (BroadsideLeft stance copy); → `LLM S Heavy P` `1` (rebuilt full-width 4-heavy layout) → `LLM S Heavy F` `2` (FusionTurret3x3 swap)
- `LLM G Lamp S1` `0` → `LLM G Lamp S2` `1` (extra engine row); `LLM G Heavy S1` `0` → `LLM G Heavy S2` `1` (extra engine row)
- `LLM M10 Heavy` `0` → `LLM M10 Repeater` `1` (AF_Repeater gun swap)
- `LLM Beam Band` `0` (single new build)
- `LLM Shield 5R` (`1`) → `LLM E1 Gunline` `2` (PhasorTurret2x2 swap + Artillery; rebuilt at Gate 1 for power store)
- `LLM KIN R6 Cruiser` (`5`) → `LLM E1 Beam Cruiser` `6` (Phasor gun fit; rebuilt at Gate 1 for power store)

### Defence

- `LLM Spread Broad` `0` (48-armour control) → `LLM Wall Arty` `1` (same parts, wall layout)
- `LLM Spread Broad` → `LLM Shield Broad` `1` (10 shields), `LLM HalfShield Broad` `1` (4 shields), `LLM Shield 5` `1` (5 shields), `LLM Shield 8` `1` (8 shields), `LLM Shield 5R` `1` (legal comparison arm: 5 shields + 5 reactors)
- `LLM Armour 48` `0` (2-reactor 48-armour control) → `LLM Armour R5` `1` (5-reactor control)
- `LLM Shield 5R` → `LLM Shield 5R BR` `2` (BroadsideRight), `LLM Shield 5R OL` `2` (OrbitLeft), `LLM Arm Pla` `2` (SteelArmorSmall → PlaSteelArmorSmall), `LLM E1 Brawler` `2` (Artillery stance copy)
- `LLM Plain Escort` `0` → `LLM PD Escort` `1` (+4 AF_Repeater, 16 armour removed)
- `LLM Aegis BS` `0` → `LLM Aegis OL` `1` (OrbitLeft stance)

### Drain

- `LLM Siphon` `0` → `LLM Siphon Ctrl` `1` (siphon turrets replaced by armour in the same layout)

### Kinetic walk

- `LLM KIN R1 Rail` `0` → R2 AK `1` → R3 Mass `2` → R4 Mag `3` → R5 Dual `4` → R6 Cruiser `5` (KINETIC-WALK.md: one knob per rung; R6 steps hull to LightCruiser)
- first-pass same-rung arms (built before the walk was rebuilt): `LLM KIN R5 Cruiser` `4` (LightCruiser with R4's MagneticTurret_3x3), `LLM KIN R6 Dual` `5` (LightCruiser with R5 Dual's DualMassDriver_2x5)

### Ordnance

- `LLM Broadside LRM` `0` → `LLM LRM Orbit` `1` (OrbitLeft stance copy); → `LLM E1 Standoff` `1` (2 lockers replace 2 armour, same fit)
- `LLM KIN R6 Cruiser` (`5`) → `LLM E1 Missile Cruiser` `6` (18 LRMmk1 replace 18 MagneticTurret_2x2)
- `LLM M10R Rocket` `0` (first rocket-arm build, built alongside Hellstorm)
- `LLM Wasp Short` `1`, `LLM Wasp Duo` `1` (see Kestrel/Wasp)

### PD

- `LLM Intcept PD` `0` → `LLM Intcept PD SR` `1` (ShortRange stance), `LLM Intcept NoPD` `1` (AF_Repeater replaced by 8 armour), `LLM Intcept Shield` `1` (+2 shields for 4 armour)
- `LLM Intcept PD` → `LLM Intcept Vulcan` `1` (4 AF_Repeater → 4 VulcanCannon +1 reactor) → `LLM Intcept Laser` `2` (+4 LaserTurret); → `LLM PDTEST` `2` (12 VulcanCannon + 8 LaserCannon fit)
- `LLM PD Probe` `0` (36 VulcanCannon probe build)
- `LLM M10 Heavy` `0` → `LLM M10 Repeater` `1` (AF_Repeater gun swap)

### Relic

- `LLM M10R Hellstorm` `0` → `LLM M10R Hellstorm PD4` `1` (1 Hellstorm → 4 VulcanCannon), `LLM M10R Hellstorm PD8` `1` (2 Hellstorm → 8 VulcanCannon)
- PD4 → `LLM M10R Hellstorm PD4 AF` `2` (armour-forward bow-wall rebuild)
- PD4 AF → `LLM M10R Hellstorm PD4 AF Sh` `3` (+2 Shield_1KW for two 2x2 armour blocks); PD4 AF fit rebuilt through `mkdesign.py` → `LLM M10R Hellstorm PD4 G` `3` and `LLM M10R Hellstorm PD4 Gs` `3` (same inventory, packer seeds 12 and 7)

### Support

- `LLM Support Frigate L1` `0` → `LLM Support Frigate L2` `1` (3 supply bays, no LRM/bomb bay), `LLM Support Frigate L3` `1` (2 supply bays, drone, 3 large lockers, no armament)
- `LLM Locker Frigate L1` `0` (one-off locker test)

### Opteris

- `LLM Opteris Chitin` `0` (race-line starter) → `LLM Opteris Chitin Beam` `1` (signature beam refit: Phasor battery, Extreme Fusion Reactor plant, warp drive; Artillery stance)
- `LLM Opteris Drone` `0` (race-line starter) → `LLM Opteris Drone Beam` `1` (2× Beam1x2 + 1× RocketLauncher, 4× NuclearReactorSmall plant + OrdnanceLockerSmall + BasicFuelCell, WarpEngine_1x1 + Engine; Artillery stance — rebuilt 2026-12-23 after the AttackRuns fit failed Gate 2)
- `LLM Opteris Worker` `0` (race-line starter) → `LLM Opteris Worker Beam` `1` (2× FusionTurret2x2 + RocketLauncher + OrdnanceLockerSmall, 2× Structure, Extreme Fusion Reactor + WarpEngine_2x2; Artillery stance; 2026-12-23 rocket fit for Gate 2 vs b2c5)
- `LLM Opteris Soldier` `0` (race-line starter) → `LLM Opteris Soldier Beam` `1` (5× FusionTurret2x2 + 2× LaserCannon, 3× Extreme Fusion Reactor; ShortRange stance)
- `LLM Opteris Hiver` `0` (race-line starter) → `LLM Opteris Hiver Beam` `1` (8× PhasorTurret3x3 + 24× PhasorTurret2x2 + 3× LaserCannon, 27× Extreme Fusion Reactor, BosonTransmiter relay; Artillery stance)
- `LLM Opteris Queen` `0` (race-line starter) → `LLM Opteris Queen Beam` `1` (12× PhasorTurret3x3 + 36× PhasorTurret2x2 + 6× LaserCannon, 41× Extreme Fusion Reactor, BosonTransmiter relay; Artillery stance)

### Zero-count groups

- STSA crawl rungs (18 races; `LLM-*-... r<rung>`): generated rungs from the crawl tool, no recorded predecessor.
- Race-line packs other than the three Kulrathi tuned variants, vulfen-line/vulfen-all-hulls and the six Opteris beam refits: validated starters, not ablation-tuned.
- Old one-off test fits without a recorded parent: `LLM Beam Band`, `LLM PD Probe`, `LLM Armour 48`/`LLM Spread Broad`/`LLM Plain Escort`/`LLM Aegis BS`, `LLM Support Frigate L1`, `LLM S *`/`LLM G * S1`, `LLM Kestrel CV/Talon/FA1`, `LLM Wasp Interceptor`, `LLM Hammer Bomber`, `LLM M10R Rocket/Hellstorm`, `LLM Terran *` pack starters, `FB G1`, and fresh FB finals.
