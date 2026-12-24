# Draylok line — LLM ship pack

> The designs are in `content/vanilla/draylok/<role>/designs/ships/` (generic role folders) (moved 2026-12-20; see `ships/README.md`). This folder keeps the README and the `*.spec.json` pile specs.

Generated with `scripts/tools/mkdesign.py` (scaled piles per hull, Gate 1 ≥75% completion, ≥1 weapon).
Install: copy `*.design` into `game/Content/ShipDesigns/Prototypes/`.

| design | hull | role | stance |
|---|---|---|---|
| LLM Draylok BirdofPrey | Draylok/Bird of Prey | cruiser | BroadsideRight |
| LLM Draylok Crescent | Draylok/Crescent | corvette | Artillery |
| LLM Draylok Scythe | Draylok/Scythe | frigate | Artillery |
| LLM Draylok Sentinel | Draylok/Sentinel | capital | BroadsideRight |
| LLM Draylok Warbird | Draylok/Warbird | battleship | BroadsideRight |
| LLM Draylok Wisp | Draylok/Wisp | fighter | Artillery |

## m1 audit (2026-12-23)

The 2026-12-10 starters fail the current Gate 1 rules on all six designs
(SlowWarp Major on all; plus BackUpCommand, LowPdValue, LowTroops and
UnpoweredModules on the big hulls, and completion 89-95 on four of them) —
see `.mosan/m1-audit-draylok.md`. All six were refitted; the line is
complete (Gate 1 + Gate 2 pass on every design).

Gate 1 (yard check):
- Wisp — PASS: completion 100, weapons 2, flow 94 / demand 25 (376% OK),
  gunRange 12,000, 1 issue worst Informative (SlowWarp). `verify.py`: all lit,
  1 conduit connected.
- Crescent — PASS: completion 100, weapons 3, flow 230 / demand 62 (371% OK),
  gunRange 12,000, 0 issues. `verify.py`: all lit, 2 conduits connected.
- Scythe — PASS after the 2026-12-23 refit (HVTurret_2x2 x2 + WarpEngine_2x2 +
  2x WarpEngine_1x1, FrigateEngine, 2x Structure fill, Artillery): completion
  100, weapons 8, flow 460 / demand 169.92 (271% OK), ftl 30,677, stl 91.07,
  mass 672, gunRange 14,000, 2 issues worst Informative (SlowWarp,
  NoOrdnanceResupply). `verify.py`: all lit, 8 conduits connected.
- BirdofPrey — PASS after the 2026-12-23 refit (WarpEngine_4x4 x2 +
  CombatEngine_2x2 x2 + HVTurret_2x2 x6, 388/388 cells filled, BroadsideRight):
  completion 100, weapons 14, flow 930 / demand 446 (209% OK), ftl 41,585,
  stl 38.91, mass 5,336, gunRange 18,000, 2 issues worst Informative
  (SlowWarp, LowOrdnance). `verify.py`: all lit, 32 conduits connected.
- Warbird — PASS after the 2026-12-23 refit (WarpEngine_4x4 x4 + CombatEngine +
  HVTurret_2x2 x10 + Bridge + 3x MarineBarracks2x2 + 4x FlakAA Cannon, 1154/1154
  cells, BroadsideRight): completion 100, weapons 60, flow 2,800 / demand 1,099
  (255% OK), ftl 29,739, stl 30.03, mass 15,245, gunRange 18,000, 2 issues worst
  Minor (LowOrdnance, SlowWarp Informative). `verify.py`: all lit, 137 conduits.
- Sentinel — PASS after the 2026-12-23 refit (2x WarpEngine_4x4, 2x WarpEngine_3x3,
  7x WarpEngine_2x2, 31x WarpEngine_1x1, 2x CombatEngine_2x2, 10x Fusion Reactor,
  Cockpit, Bridge, Sensor1x2, 20x HVTurret_2x2, 16x MicroTorpedo, 9x FlakAA Cannon,
  7x MarineBarracks2x2, OrdnanceSupplyBay, 30x OrdnanceLockerSmall, 320x
  CompositeAlloys Small, 1,613x Structure, 211 conduits, 2534/2534 cells,
  BroadsideRight): completion 100, weapons 36, flow 3,100 / demand 1,352
  (229% OK), ftl 33,623, stl 14.15, mass 14,669, gunRange 14,000, 2 issues worst
  Minor (LowOrdnance Minor, SlowWarp Informative). `verify.py`: all lit, 211
  conduits connected. Gate 1 log n_my146tt7_a29a18.

Gate 2 (arena flights vs `b2c5`, 2 pairs each):
- Wisp — PASS after the 2026-12-23 refit (WarpEngine_1x1 + RocketLauncher,
  Artillery; arena-20261224-031718.json pairs 0/1): rocket 1 shot / 1 connected,
  first hit 8.22 s at range 8,778 and 11.97 s at range 9,111 (inside 12,000),
  dealt 265 / 285; disabled at 20.5 s (taken 4,445 / 4,449). The earlier
  no-rocket fit was disabled at 11.7 s without firing in range (dealt 0).
- Crescent — PASS after the 2026-12-23 refit (WarpEngine_2x2 + RocketLauncher,
  Artillery; arena-20261224-031718.json pairs 2/3): rocket 1 shot / 1 connected,
  first hit 8.25 s / 8.27 s at range 8,746 / 8,749 (inside 12,000), dealt 265
  each; disabled at 20.5 s (taken 5,729 / 5,497). The earlier no-rocket fit was
  disabled at 11.7 s without firing in range (dealt 0).
- Scythe — PASS after the 2026-12-23 refit (arena-20261224-035804.json pairs
  0/1, startRange 10,289): MicroTorpedo 12 shots / 8 connected (pair 0) and
  11 / 8 (pair 1), first hit 8.05 s / 8.12 s at range 10,760 / 10,765 (inside
  14,000), dealt 36,518 / 34,605. Pair 0: b2c5 destroyed at 55.4 s, took 0.
  Pair 1: b2c5 closed to 8,147 at 37.9 s and its ArmoredTurret hit for 51,205,
  Scythe destroyed at 55.4 s. Holds at gap 10,760-12,061 (desired 12,600).
- BirdofPrey — PASS after the 2026-12-23 refit (arena-20261224-041137.json
  pairs 0/1, startRange 10,465, BroadsideRight): MicroTorpedo 6 shots / 5 and
  6 connected, first hit 6.43 s / 6.35 s at range 8,169; ArmoredMissile 6
  shots / 5 and 4 connected, first hit 6.73 s / 6.85 s; dealt 55,731 / 51,969,
  taken 65,351 / 64,318; won both pairs at 32.8 s (b2c5 destroyed). The gap
  fell to 8,159-8,241 so the HVTurret_2x2 (range 8,000) fired 0 shots.
- Warbird — PASS after the 2026-12-23 refit (arena-20261224-043129.json pairs
  0/1, startRange 10,644, BroadsideRight): MicroTorpedo 46 shots / 11 and 10
  connected, first hit 6.27 s / 6.32 s at range 8,170, dealt 51,677 / 47,894,
  took 0; won both pairs at 6.5 s (b2c5 destroyed).
- Sentinel — PASS after the 2026-12-23 refit (arena-20261224-051938.json pairs
  0/1, startRange 10,921, BroadsideRight): MicroTorpedo 85 shots / 42,165 damage
  (pair 0) and 97 / 49,971 (pair 1), first hit 7.15 s / 7.17 s at range 8,161
  (inside 14,000); HVTurret_2x2 85 shots / 14,393 in pair 0; took 660 / 1,109;
  won both pairs at 8.7 s (b2c5 destroyed). Gate 2 log n_my146tur_645227.
