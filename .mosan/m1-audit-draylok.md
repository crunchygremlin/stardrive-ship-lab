# m1 audit — Draylok line

Race: Draylok
Designs: LLM Draylok Wisp (fighter), Crescent (corvette), Scythe (frigate),
BirdofPrey (cruiser), Warbird (battleship), Sentinel (capital)

## Gate 1 re-check of the 6 starters (2026-12-23)

The pack README said "validated starters", but the current Gate 1 rules fail
all six (runner check /tmp/spec-draylok.txt, log /tmp/check-draylok.log):

| design | completion | issues (worst) | ftl |
|---|---:|---|---:|
| Wisp | 100 | SlowWarp Major, Accuracy Info | 6,391 |
| Crescent | 93 | SlowWarp Major, Accuracy Info | 6,062 |
| Scythe | 100 | SlowWarp Major, NoOrdnanceResupply Info | 3,000 |
| BirdofPrey | 89 | SlowWarp Major | 3,000 |
| Warbird | 93 | BackUpCommand Major, SlowWarp Major, LowPdValue Major, LowTroops Minor | 3,000 |
| Sentinel | 95 | BackUpCommand Major, UnpoweredModules Major (35), SlowWarp Major, LowPdValue Major, LowTroops Major, LowOrdnance Info | 3,000 |

Why: no warp engine on any starter (or Engine only), so warp speed is far
below half the military average (50.17k → Major under 25,085); the big hulls
(>= 500 slots) need a second command module (BackUpCommand) and point defence
above size/60 (LowPdValue), and troops of ceil(size/500) (LowTroops); the
Sentinel had 35 unpowered modules.

## Iteration 1 — Wisp and Crescent (2026-12-23)

### LLM Draylok Wisp (fighter, 6x3, 12 cells)

- Fit: 2× NuclearReactorSmall, WarpEngine_1x1, Engine, 1× HVVulcanCannon (1x2),
  RocketLauncher, 3× OrdnanceLockerSmall, Cockpit, 1 conduit.
- Change: swapped one Engine for WarpEngine_1x1 (ftl 6,391 → 42,140), then
  dropped 1 locker for a RocketLauncher and set stance AttackRuns -> Artillery
  (range 12,000 sets desired range 10,800 and the fighter holds at gap ~10,200
  instead of closing to 3,100).
- Gate 1: PASS (completion 100, slots 12, weapons 2, flow 94 / demand 25 =
  376% OK, gunRange 12,000, SlowWarp Informative only). verify.py: all
  power-drawing modules lit, 1 conduit connected.
- Gate 2 vs b2c5 (arena-20261224-031718.json, pairs 0 and 1, startRange 10,205):
  PASS. Rocket 1 shot / 1 connected each; pair 0 first hit 8.22 s at range
  8,778, dealt 265; pair 1 first hit 11.97 s at range 9,111, dealt 285.
  Both flights B:b2c5 at 20.5 s (attacker destroyed), taken 4,445 / 4,449.
- Earlier flight of the no-rocket fit (arena-20261224-031525.json, pairs 0/1):
  B:b2c5 at 11.7 s, dealt 0, taken 3,163 / 4,745 — never in 3,100 range.

### LLM Draylok Crescent (corvette, 10x6, 30 cells)

- Fit: NuclearReactorMed, WarpEngine_2x2, 2× Engine, 2× HVVulcanCannon (1x2),
  RocketLauncher, 5× OrdnanceLockerSmall, Cockpit, 2 conduits, 7× Structure.
- Change: replaced 2 of the 4 engines with WarpEngine_2x2 on the 2x2 E block
  (4,4)-(5,5) (ftl 6,062 → 148,875), dropped 1 locker for a RocketLauncher,
  filled the leftover cells with Structure (completion 93 → 100), stance
  ShortRange -> Artillery.
- Gate 1: PASS (completion 100, slots 30, weapons 3, flow 230 / demand 62 =
  371% OK, gunRange 12,000, 0 issues). verify.py: all power-drawing modules
  lit, 2 conduits connected.
- Gate 2 vs b2c5 (arena-20261224-031718.json, pairs 2 and 3, startRange 10,245):
  PASS. Rocket 1 shot / 1 connected each; first hit 8.25 s and 8.27 s at range
  8,746 and 8,749, dealt 265 each. Both flights B:b2c5 at 20.5 s (attacker
  destroyed), taken 5,729 / 5,497.
- Earlier flight of the no-rocket fit (arena-20261224-031525.json, pairs 2/3):
  B:b2c5 at 11.7 s, dealt 0, taken 4,798 / 8,464.

## Iteration 2 — Scythe (2026-12-23)

### LLM Draylok Scythe (frigate, 14x10, 88 cells)

- Fit: 2× HVTurret_2x2, WarpEngine_2x2, FrigateEngine, 2× WarpEngine_1x1,
  2× NuclearReactorMed, 4× MicroTorpedo, 2× IonCannon1x2, OrdnanceSupplyBay,
  10× OrdnanceLockerSmall, Cockpit, 8 conduits, 2× Structure, Artillery.
- Why: warp speed = WarpThrust × 35 / mass with a floor of 3,000; the starter
  (mass 2,024) had only 26,400 thrust. The E block is only 2 rows, so the max
  warp thrust is 2× WarpEngine_2x2 + 2× WarpEngine_1x1 = 1,048,000. The two
  ArmoredTurrets were 1,400 of the 2,024 mass, so they became HVTurret_2x2
  (mass 24 each, dps 173.6, range 8,000); one FrigateEngine (5,8) became
  WarpEngine_2x2, both Engines (4,8)/(9,8) became WarpEngine_1x1, one
  FrigateEngine stayed at (7,8). Stance ShortRange -> Artillery.
- Gate 1: PASS (completion 100, weapons 8, flow 460 / demand 169.92 = 271% OK,
  ftl 30,677, stl 91.07, mass 672, gunRange 14,000, 2 issues worst
  Informative: SlowWarp, NoOrdnanceResupply). Log n_my119rgt_751d02.
- Gate 2 vs b2c5 (arena-20261224-035804.json, pairs 0/1, startRange 10,289):
  PASS. MicroTorpedo 12 shots / 8 connected (pair 0), 11 / 8 (pair 1); first
  hit 8.05 s / 8.12 s at range 10,760 / 10,765 (inside 14,000); dealt 36,518 /
  34,605. Pair 0: b2c5 destroyed at 55.4 s, Scythe took 0. Pair 1: b2c5 closed
  to 8,147 at 37.9 s, ArmoredTurret hit for 51,205, Scythe destroyed at 55.4 s.
  Log n_my119ri5_b80988.

## Iteration 3 — BirdofPrey (2026-12-23)

### LLM Draylok BirdofPrey (cruiser, 24x31, 388 cells)

- Fit: 2× WarpEngine_4x4, 2× CombatEngine_2x2, 3× Fusion Reactor, Cockpit,
  Sensor1x2, 6× HVTurret_2x2, 2× ArmoredMissile, 6× MicroTorpedo,
  OrdnanceSupplyBay, 16× OrdnanceLockerSmall, 32 conduits, armor to 388/388,
  BroadsideRight.
- Why: the E block is 4 rows high (rows 26-29); only two 4x4 blocks fit
  (x=8..15), plus two 2x2 at (6,26) and (16,26). 2× WarpEngine_4x4 + 2×
  CombatEngine_2x2 gives warp 6.34M and thrust 207,600. The starter mass 9,076
  (two ArmoredTurret at 700 and two ArmoredMissile at 1,300) made ftl 24.5k,
  so the six ArmoredTurrets (4,200 mass) became HVTurret_2x2 (24 each);
  armor piles raised to fill the 40 empty cells (completion 89 -> 100).
- Gate 1: PASS (completion 100, weapons 14, flow 930 / demand 446 = 209% OK,
  ftl 41,585, stl 38.91, mass 5,336, 2 issues worst Informative: SlowWarp,
  LowOrdnance). Log n_my11q41p_3d53a9.
- Gate 2 vs b2c5 (arena-20261224-041137.json, pairs 0/1, startRange 10,465):
  PASS. MicroTorpedo 6 shots / 5 and 6 connected, first hit 6.43 s / 6.35 s at
  range 8,169; ArmoredMissile 6 shots / 5 and 4 connected, first hit 6.73 s /
  6.85 s; dealt 55,731 / 51,969, taken 65,351 / 64,318; won both pairs at
  32.8 s. The gap fell to 8,159-8,241 (desired 10,800), so the HVTurret_2x2
  (range 8,000) fired 0 shots. Log n_my11q435_e50a1c.

## Iteration 4 — Warbird (2026-12-23)

### LLM Draylok Warbird (battleship, 44x43, 1154 cells)

- Fit: 4× WarpEngine_4x4 (rows 36-39, x=13..29), 4× WarpEngine_1x1 (x=30),
  3× CombatEngine_2x2, 1× CombatEngine_2x1, 8× Engine (rows 40-42) with a
  1-wide conduit channel at x=21 (rows 36-41); 9× Fusion Reactor, Cockpit,
  Bridge, Sensor1x2, 10× HVTurret_2x2, 4× ArmoredMissile, 46× MicroTorpedo,
  4× FlakAA Cannon, 3× MarineBarracks2x2, OrdnanceSupplyBay, 28×
  OrdnanceLockerSmall, 137 conduits, 1154/1154 cells, BroadsideRight.
- Why: BackUpCommand needs 2 command modules (size >= 500) -> Bridge;
  LowPdValue needs PD value > 1154/60 = 19 -> 4× FlakAA (4×5 = 20);
  LowTroops needs ceil(1154/500) = 3 -> 3× MarineBarracks2x2 (1 troop each);
  the 10 ArmoredTurrets (7,000 mass) became HVTurret_2x2 (24 each) and the E
  block carried 4× 4x4 warp engines (12.68M). A 1-wide free channel lets the
  packer route a conduit down the engine block; without it row 42 was dark.
  LowWarpTime (Critical) with 6 reactors: warp draw = 2 x power draw = 2,118
  vs flow 1,860 -> 9 reactors (flow 2,800).
- Gate 1: PASS (completion 100, weapons 60, flow 2,800 / demand 1,099 = 255%
  OK, ftl 29,739, stl 30.03, mass 15,245, 2 issues worst Minor: LowOrdnance
  Minor, SlowWarp Informative). Log n_my12eub5_816250.
- Gate 2 vs b2c5 (arena-20261224-043129.json, pairs 0/1, startRange 10,644):
  PASS. MicroTorpedo 46 shots / 11 and 10 connected, first hit 6.27 s / 6.32 s
  at range 8,170 (inside 14,000), dealt 51,677 / 47,894, took 0; both pairs
  won at 6.5 s (b2c5 destroyed). Log n_my12eucl_78f2ff.

## Iteration 5 — Sentinel (2026-12-23)

### LLM Draylok Sentinel (capital, 70x66, 2534 cells, 136 E cells)

- Fit: E block (rows 55-65) preplaced: 2× WarpEngine_4x4 (25,55 and 39,55),
  4× WarpEngine_2x2 at the tower edges, 20× WarpEngine_1x1 on row 59 and 3 on
  row 60, 3× WarpEngine_2x2 + 2× CombatEngine_2x2 + 2× WarpEngine_1x1 on rows
  61-62, 2× WarpEngine_3x3 at 31,63 and 36,63, 6× WarpEngine_1x1 at
  (34-35, 63-65); row 60 is a free 20-cell conduit trunk and x=34 rows 61-62
  stay free (211 conduits). 10× Fusion Reactor, Cockpit, Bridge, Sensor1x2,
  20× HVTurret_2x2, 16× MicroTorpedo, 9× FlakAA Cannon, 7× MarineBarracks2x2,
  OrdnanceSupplyBay, 30× OrdnanceLockerSmall, 320× CompositeAlloys Small,
  1,613× Structure, 2534/2534 cells, BroadsideRight.
- Why: the starter took 44,972 mass (16 ArmoredTurret 11,200, 6 ArmoredMissile
  7,800, 127 MicroTorpedo 7,620) so ftl stayed at the 3,000 floor; those
  became HVTurret_2x2 (24 each) + 16 MicroTorpedo and the filler is Structure
  (mass 1, restrict IO) with CompositeAlloys Small only on the free O cells ->
  game mass 14,669 (about 2x the mkdesign catalog sum), ftl 33,623.
  BackUpCommand -> Bridge; LowPdValue needs PD > 2534/60 = 42 -> 9× FlakAA
  (45); LowTroops uses int size/500 = 5 -> 7× MarineBarracks2x2;
  LowWarpTime -> 10 reactors (flow 3,100 = 229% of demand 1,352; ChargeAtWarp
  > 0). Warp engines only gave stl 0 (NoSpeed Critical), so two 2x2 warp
  blocks on rows 61-62 became CombatEngine_2x2 (stl 14.15). The conduit BFS
  stops at the first zone cell, so the free channel cells below (34,63-65)
  stayed empty (completion 99); filling them with warp 1x1 engines made the
  BFS lay conduits at (34,61)-(34,62) and lit them.
- Gate 1: PASS (completion 100, weapons 36, flow 3,100 / demand 1,352 = 229%
  OK, ftl 33,623, stl 14.15, mass 14,669, gunRange 14,000, 2 issues worst
  Minor: LowOrdnance Minor, SlowWarp Informative). Log n_my146tt7_a29a18.
- Gate 2 vs b2c5 (arena-20261224-051938.json, pairs 0/1, startRange 10,921):
  PASS. MicroTorpedo 85 shots / 42,165 damage (pair 0) and 97 / 49,971
  (pair 1), first hit 7.15 s / 7.17 s at range 8,161 (inside 14,000);
  HVTurret_2x2 85 shots / 14,393 in pair 0; took 660 / 1,109; both pairs won
  at 8.7 s (b2c5 destroyed). Log n_my146tur_645227.

## Remaining for this line

- None: all six Draylok designs pass Gate 1 and Gate 2 (Wisp, Crescent,
  Scythe, BirdofPrey, Warbird, Sentinel).

Route note: RACE-SCHEME.md says Draylok big hulls should be `Artillery`
(kite at max range), small `ShortRange` — the rocket + Artillery refit matches
that for the small hulls.
