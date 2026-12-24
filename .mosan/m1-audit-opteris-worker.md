# m1 audit — LLM Opteris Worker Beam

Race: Opteris
Hull: Worker
Cluster: corvette
Design: LLM Opteris Worker Beam

Iteration 2026-12-23. Previous check (2026-12-20): Gate 1 pass; Gate 2 vs b2c5
no pass — the AttackRuns fit (2× FusionTurret2x2, range 5,600; 2× LaserCannon,
range 3,200) spawned and closed but was disabled at gap 6,363 > 5,600, dealt 0
(arena-20261220-123706.json; log n_mxvubz09_3bbb4d).

## Change

- Dropped the 2× LaserCannon (1x1 O at (2,1) and (6,2)); kept both
  PlaSteelArmorSmall.
- Added RocketLauncher (1x1 O at (6,2), range 12,000, 3 ordnance) +
  OrdnanceLockerSmall (1x1 IO at (2,1)); 2× Structure fill (2,4) and (5,1).
- Stance AttackRuns -> Artillery. The 12,000-range rocket sets desired range
  10,400; the corvette holds at gap ~10,200 instead of closing to 5,600.
- Packer: `scripts/tools/mkdesign.py` on the spec (preplace), 19 modules,
  2 conduits at (2,3) and (5,2), mass 123, cost 143, hp 17,990, dps 304.
  Pack headers re-inserted after DefaultCombatState (Cluster=corvette,
  ClassChampion=False, ShipPackReady=True, Evolutions=1). Game Prototypes copy
  == content copy.

## Gate 1 (yard check)

- Result: PASS
- completion 100, slots 32, weapons 3, energy True, powerStore 1020,
  recharge 389, consumed -88.2, ordMax 25, ammoTime 133.33, ftl 117,000,
  stl 71.43, mass 140, gunRange 12,000
- POWER flow 460 / demand 371.8 = 124% OK
- REACH gap 0 (close 0.0 s)
- ISSUES 2, worst Informative: NoOrdnanceResupplyPlayerOrder,
  NoOrdnanceResupplyCombat
- verify.py: all power-drawing modules lit, 2 conduits connected
- Source: UnitTests runner check /tmp/spec-worker.txt (log
  /tmp/check-worker.log). Known runner CHECK-ERR SecondaryCarrier /
  DedicatedCarrier (TotalHangarArea) is pre-existing and not a fail.

## Gate 2 (flight test, range-first)

- Result: PASS (spawns, fires, hits in range; both pairs)
- Arena file: combat-data/arena-20261224-025220.json (pairs 0 and 1)
- Duel files: combat-data/duel-worker-0-20261224-025220.json,
  combat-data/duel-worker-1-20261224-025220.json
- Opponent: b2c5, startRange 10,232, desired range 10,400 vs 8,190
- Pair 0: B:b2c5 at 18.02 s (attacker destroyed), 101 damage ticks,
  dealt 262, taken 15,642; Rocket 1 shot, 1 connected, 262.5 absorbed,
  first hit 8.48 s at range 8,336.
- Pair 1: B:b2c5 at 18.02 s (attacker destroyed), dealt 262, taken 14,076;
  Rocket 1 shot, 1 connected, 262.5 absorbed, first hit 11.10 s at range
  8,412.
- Hit range 8,336 / 8,412 is inside the rocket's 12,000 range and the
  corvette's gunRange 12,000.
- Gap: start 10,232, min 8,167; b2c5 warps in and fires from 9.22 s
  (first hit at range 8,374) to 18.02 s. Rocket fired at ~0.5 s
  (ordnance 25->22).

## Verdict for m1

- Gate 1 present and passes (completion 100, 3 weapons, worst Informative).
- Gate 2 present and passes: both flights spawn, fire and land a hit in range
  (rocket, 8.48 s / 11.10 s, range 8,336 / 8,412 inside 12,000).
- m1 met for this design.
