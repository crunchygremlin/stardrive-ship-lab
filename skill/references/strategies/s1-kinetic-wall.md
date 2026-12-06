# S1 - kinetic wall

strategy: S1
status: measured (E1 flown 2026-12-04)
concept: a gun line at the best kinetic range the tree has reached, behind a shield wall on the flank the stance holds.

primary:   kinetic
secondary: defence
tertiary:  power

ratios (frigate, `LLM E1 Brawler`, 108 cells):

| cluster | cells | share |
|---|---:|---:|
| kinetic (6 x `ArmoredTurret`) | 24 | 22 % |
| defence (`Shield_1KW` 20 + armour 29) | 49 | 45 % |
| power (5 x `Fusion Reactor`) | 20 | 19 % |
| engines (`FrigateEngine`) | 4 | 4 % |
| command + conduit | 11 | 10 % |

why
- **Kinetic is the cheap damage path**: `ArmoredTurret` is free at reach 0 and the whole fit is 810
  research, so the line exists before any other cluster finishes paying. (M28, TECHLINES.)
- **The wall is shields, not more armour**: at equal cells shields beat armour 0.65 vs 0.46 against
  kinetic guns and 0.37 vs 0.15 against missiles, because absorbed damage regenerates and the guns
  stay alive. (M6, ARCHETYPES §11.)
- **Stance is part of the build**: `Artillery` is the anti-brawler stance and the only one no other
  stance beats consistently; `BroadsideLeft` keeps the wall facing the enemy. S1 flies the frigate at
  `Artillery` and the cruiser at `Artillery` - the wall is in `x`, the stance only chooses the range.
- **Power is bought as store before flow**: 5 reactors = 500 store, enough for one `ArmoredTurret`
  shot (no burst deficit), and 1,550 flow against 448 demand. (M23.)

ships

| rung | design | hull | cells | bill (locked) | status | E1 same-rung L |
|---|---|---|---:|---|---|---|
| frigate | `LLM E1 Brawler` | Terran/Heavy Gunboat | 108 | 810 (free turret + plant + armour) | flown | **0.27** (3/4) |
| frigate+ | `LLM KIN R5 Dual` | Terran/Heavy Gunboat | 108 | 1,830 (`SubspaceArtillery`) | measured earlier 0.22 | not in E1 |
| cruiser | `LLM KIN R6 Cruiser` | Terran/LightCruiser | 270 | 1,680 hull (`Cruisers`) + 1,000 `MagneticTurrets` | flown | **0.30** (2/4) |

research order (the picker's order, cheapest locked bill first)
1. `ArmorTheory` 210 -> steel plate; `Energy` 50 + `FusionReactor` 450 -> the plant. Lands
   `LLM E1 Brawler` at 810.
2. `KineticWeapons` 160 -> `Railgun1x3`; `AdvancedKineticTurrets` 400 -> `AdvancedKineticTurret`
   (reach 400); `MagneticArtillery` 530 -> `MassDriver2x4` (reach 530).
3. `Cruisers` 1,200 -> `Terran/LightCruiser` (reach 1,680). Lands `LLM KIN R6 Cruiser`.
4. `MagneticTurrets` 1,000 -> `MagneticTurret_2x2` (reach 1,400).
5. `SubspaceArtillery` 1,300 -> `DualMassDriver_2x5` (reach 1,830). Lands `LLM KIN R5 Dual`.
6. `Black matter weaponry` 1,200 -> `DarkMatterCannon` (the cluster's top; no ship built yet).

The kinetic cluster ends at 1,830 in practice: step 6 is the last node and it lands after the tree's
last hull step. Nothing else in the plan is bought before the launcher line (S2) outruns it.

measured (E1 field, tag `e1` / `e1bench`, arena `arena-20261204-071817.json`)
- `LLM E1 Brawler`: same-rung 0.27 median, 3 of 4 won; beat the standoff frigate 0.58 and the
  gunline 0.17 / 0.27, and lost the seat where the standoff attacked first (killed before it closed,
  zero damage dealt). vs `b2c5` 1.47 W / 0.98 W, vs `b3c6` 2.01 L.
- `LLM KIN R6 Cruiser`: same-rung 0.30 median, 2 of 4 won; beat the beam cruiser 0.30 / 0.11, lost to
  the missile cruiser 2.00. vs `b2c5` 0.57 / 0.81 W, vs `b3c6` 2.31 / 1.64 L.
- The frigate is the better buy at equal cells; the cruiser's 18 x 7,700 guns do not out-trade the
  missile cruiser's 18 x 13,000 launchers at any point in the flight.

evolution
- **The cruiser's gun is too short, not too few**: 18 turrets at 7,700 lose to 6-18 launchers at
  13,000 because they never open fire before the exchange is decided. Next build moves the same hull
  to `DualMassDriver_2x5` (10,500) before adding armour.
- **The frigate's last rung is the 1,830 gun** (0.22 measured), so the line's evolution is a gun
  swap, not a re-lay.
- Re-open if a content change moves `ArmoredTurret`, `Shield_1KW` or `MagneticTurret_2x2`.
