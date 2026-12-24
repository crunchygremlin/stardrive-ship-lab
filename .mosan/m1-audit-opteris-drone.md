# m1 audit — LLM Opteris Drone Beam

Race: Opteris
Hull: Drone
Cluster: fighter
Design: LLM Opteris Drone Beam

Iteration 2026-12-23. Previous audit (2026-12-20): Gate 1 pass, Gate 2 vs b2c5
fail — the AttackRuns fit (2× Beam1x2, 5× NuclearReactorSmall, PlaSteelArmorSmall)
was disabled at 7.98 s at gap 5,967 > its 2,100 gun range, dealt 0
(arena-20261220-123706.json pair 1, old check logs n_my026lr9_3a1d58 /
n_my026x2m_b75197).

## Step 1 — AttackRuns + RocketLauncher (rejected)

Fit: 2× Beam1x2 + 1× RocketLauncher (1x1 O, range 12,000, 3 ordnance) +
OrdnanceLockerSmall, 4× NuclearReactorSmall, WarpEngine_1x1, Engine, Cockpit,
BasicFuelCell. Dropped the 5th reactor and PlaSteelArmorSmall to free the two
cells. Stance AttackRuns.
- Gate 1: pass (completion 100, weapons 3, flow 188/demand 163 = 115% OK,
  store 960, gunRange 12000, 3 issues worst Informative).
- Gate 2 (arena-20261223-215830.json): rocket fired once (ordnance 25→22),
  0 connected, dealt 0. The b2c5 salvo at 7.32–7.35 s destroyed the drone's
  fuel cell and a reactor; the drone was inactive at 7.35 s and the arena
  stopped there (attacker destroyed, 7.35 s, taken 4,509 / 4,019). The rocket
  was still in flight (~9 s to impact) — no pass.

## Step 2 — Artillery stance (kept)

Same fit, `DefaultCombatState=Artillery`. The 12,000-range rocket sets
DesiredCombatRange 10,800; the drone holds at gap ~10,250–10,780 instead of
closing.

Gate 1 (yard check)
- Result: PASS
- completion 100, weapons 3, energy True, powerStore 960, recharge 161,
  consumed -25, ordMax 25, ammoTime 133.33, ftl 33,983.87, stl 204.84,
  mass 62, gunRange 12,000
- POWER flow 188 / demand 163 = 115% OK
- REACH gap 0 (close 0.0 s)
- ISSUES 3, worst Informative: SlowWarp, NoOrdnanceResupplyPlayerOrder,
  NoOrdnanceResupplyCombat
- verify.py: all drawing modules lit (0 conduits; every drawing module touches
  a reactor: rocket (2,0) is lit by the reactor at (2,1))
- Source: UnitTests runner check /tmp/spec.txt (log /tmp/check-drone3.log)

Fit (module, cell):
- 4× NuclearReactorSmall: (1,1), (1,2), (2,1), (3,3)
- Engine (1,3), WarpEngine_1x1 (2,3)
- 2× Beam1x2: (0,1)-(0,2) and (3,1)-(3,2)
- Cockpit (2,2), RocketLauncher (2,0), OrdnanceLockerSmall (0,3),
  BasicFuelCell (1,0)

Gate 2 (flight test, range-first)
- Result: PASS (spawns, fires, hits in range; both pairs)
- Arena file: combat-data/arena-20261223-220510.json (pairs 0 and 1)
- Duel files: combat-data/duel-drone-0-20261223-220510.json,
  combat-data/duel-drone-1-20261223-220510.json
- Opponent: b2c5, startRange 10,197, desired range 10,800 vs 8,190
- Pair 0: winner B:b2c5 in 12.58 s (attacker destroyed), hitCount 28,
  dealt 367, taken 4,525. Rocket: 1 shot, 1 connected, 367.4 absorbed,
  first hit 8.23 s at range 8,213 (3 damage ticks).
- Pair 1: winner B:b2c5 in 12.58 s (attacker destroyed), hitCount 23,
  dealt 463, taken 4,400. Rocket: 1 shot, 1 connected, 462.7 absorbed,
  first hit 8.22 s at range 8,353 (4 damage ticks).
- Hit range 8,213 / 8,353 is inside the rocket's 12,000 range and the
  drone's gunRange 12,000.
- Timeline (pair 0): rocket fired at ~0.5 s (ordnance 25→22); drone holds
  (gap 10,239 → 10,257, speed 0); b2c5 warps ~2,100 m at 6–8 s → gap 8,180;
  drone backs off at 153–200 m/s to gap 8,856; b2c5 fires at 12.55–12.58 s
  (ArmoredTurret, 4 connected) and disables the drone (health 0.233).
- No check-log id yet: Gate 1 and Gate 2 check logs are saved in the shiplab
  DB in the same turn.

## Verdict for m1
- Gate 1 present and passes (completion 100, 3 weapons, worst Informative).
- Gate 2 present and passes: both flights spawn, fire and land a hit in range
  (rocket, 8.2 s, range 8,213 / 8,353 inside 12,000). The drone is then
  disabled at 12.6 s when b2c5's warp jump brings it inside its own 9,150
  gun range.
- m1 met for this design.

## Notes
- The arena loop ends a pair once every pair has an inactive ship
  (CombatDataCollectionTests.cs:676). A lone pair stops the sim the moment the
  drone loses its cockpit; a projectile still in flight does not land. The old
  multi-pair arena ran the drone pair's clock to 46.33 s only because other
  pairs were still fighting.
- Older Gate 2 evidence: arena-20261220-123706.json pair 1 (fail, 7.98 s,
  dealt 0) and arena-20261220-123947.json (pass vs own starter, old fit).
