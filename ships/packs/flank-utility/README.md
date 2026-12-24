# Flank utility — LLM ship pack (vanilla, Human/Terran)

Two vanilla designs for the Left/Right flank billets of the fleet design skill
(§11): a B5 support hull and a B6 hangar escort. Hull `Terran/LightCruiser`
(310 cells), role `cruiser` for both, so the AI keeps them Warships and can sort
them to a flank (a support-role hull goes to the Rear).

Designs live in `content/vanilla/human/support/designs/ships/`.
Built with `scripts/tools/mkdesign.py` from the `*.spec.json` in this folder.

| design | hull | cells | stance | fit |
|---|---|---:|---|---|
| LLM B5 Flank Support | Terran/LightCruiser | 290 | Artillery | 1x HVTurret_3x3, 8x FlakAA Cannon, 2x VulcanCannon, 2x Main Engineering |
| LLM B6 Hangar Escort | Terran/LightCruiser | 299 | GuardMode | 2x HVTurret_3x3, 2x VulcanCannon, 1x FighterBay + 2x OrdnanceLocker |

Both carry Composite armour: 1x1 Crystal Armor Small outboard and Internal
Bulkhead inboard, plus CombatEngine_2x2 x3 and WarpEngine_3x3 for speed.

## Gate 1 (yard check)

| design | completion | weapons | worst issue | flow / store | ftl | stl | reach |
|---|---:|---:|---|---|---|---:|---|
| B5 Flank Support | 93 % | 1 | Minor (LowOrdnance; SlowWarp Informative) | 4200 / 6000 | 35,251 | 146 | ok, gap 1100 closed in 7.5 s |
| B6 Hangar Escort | 96 % | 2 | Minor (LowOrdnance; SlowWarp Informative) | 2100 / 3000 | 27,551 | 141 | ok, gap 1100 closed in 7.8 s |

`verify.py` reports every power-drawing module lit on both.

## Gate 2 (arena, 60 s, both seats, vs `b2c5`)

| design | seat | result | hits | dealt | taken |
|---|---|---|---:|---:|---:|
| B5 Flank Support | attacker | won at 44.2 s | HVTurret_3x3 n=108 | 33,125 | 77,575 |
| B5 Flank Support | defender | won at 44.2 s | HVTurret_3x3 n=83 | 23,313 | 10,534 |
| B6 Hangar Escort | attacker | won (defender destroyed) | HVTurret_3x3 n=114 | 37,836 | 53,319 |
| B6 Hangar Escort | defender | won (attacker destroyed) | HVTurret_3x3 n=114 + Vulcan Scout n=11 | 36,580 | 19,048 |

Data: `combat-data/arena-20261221-083722.json` (B5) and
`combat-data/arena-20261221-083315.json` (B6).

B6's hangar launches the stock `Vulcan Scout`; it adds 451 damage a flight.

## Fleet test (fleet lab, 2026-12-22)

Sort (`sortcheck.py`, `--seconds 3`, seed 12345): in a 4-hull group (B5, B6,
`LLM KIN R6 Dual`, `LLM Intcept PD`) both 310-cell hulls sort **screen** (mean
defence 739,925, range 7,775) and the fleet command is `LLM KIN R6 Dual`. In the
10-hull line (`FB B1 Flagship`, 2 `FB B2 Battery`, 3 `FB B3 Screen`, 2 `FB B4
Flanker`, 2 B5; mean defence 1,675,210, range 9,850) B5 sorts **left/right**, and
with B6 in for one `FB B4` B6 sorts **left**.

900 s, seeds 1111/12345/2222/3333/777, 36-hull attacker pool (12 KIN R6 Dual,
12 M10R Hellstorm PD4, 12 Broadside LRM), `fleet=clear`:

| arm | fleet | kept per seed | median | kills mean |
|---|---|---:|---:|---:|
| `util_line_base` | 1 B1, 2 B2, 3 B3, 4 B4 | 4/1/3/4/3 | 3 | 23.2 |
| `util_line_b5` | 1 B1, 2 B2, 3 B3, 2 B4, 2 B5 | 6/5/6/5/5 | 5 | 27.4 |
| `util_line_b6` | 1 B1, 2 B2, 3 B3, 1 B4, 2 B5, 1 B6 | 7/6/9/7/7 | 7 | 26.4 |

Data: `combat-data/fleet-lab/data/util_line_{base,b5,b6}/<seed>/`; rungs
`util_line_base`, `util_line_b5`, `util_line_b6` in `ladder.tsv`.

In the 4-hull 600 s flight (`util_missile`) B5 is not a stationary ship: it flies
its ~7,200 m `Artillery` standoff and backs from 9,500 m to 16,139 m (seed 12345)
and 15,378 m (seed 777), while B6 closes to 1,221 / 846 m. No stance or role
change: B5 stays `Artillery`, `Role=cruiser`.

## Notes

- The B5 first flew as `BroadsideLeft` and fired 19, 9 and then 0 shots: a
  forward main gun cannot bear on a broadside hull. Under `Artillery` it fired
  108 and 83 shots. The fit is unchanged.
- The B5 first carried one `Main Engineering` and was disabled at 15 s with
  `power=0`. Two plants (store 6000, recharge 3862) fixed that.
- The B6 first had no ordnance store and failed Gate 1 with a Critical
  `LowOrdnance`. Two `OrdnanceLocker` cells took `ordMax` from 163 to 294 and
  left a Minor issue.
- Research bill is late-tree, as the tech-cluster study warned: HVTurret_3x3
  needs HVTurrets 3000, Main Engineering needs Integrated Systems 2000 (behind
  Battleships 3500), Crystal Armor Small needs CrystalArmor 4400, and the B6
  FighterBay needs FighterTheory 550. Only FlakAA (HeavyPD 1200) and
  CombatEngine_2x2 are cheap.
