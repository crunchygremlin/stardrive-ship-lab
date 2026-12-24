# Opteris line — LLM ship pack

> The designs are in `content/vanilla/opteris/<role>/designs/ships/` (generic role folders) (moved 2026-12-20; see `ships/README.md`). This folder keeps the README and the `*.spec.json` pile specs.

Generated with `scripts/tools/mkdesign.py` (scaled piles per hull, Gate 1 ≥75% completion, ≥1 weapon).
Install: copy `*.design` into `game/Content/ShipDesigns/Prototypes/`.

| design | hull | role | stance |
|---|---|---|---|
| LLM Opteris Chitin | Opteris/Chitin | cruiser | BroadsideRight |
| LLM Opteris Drone | Opteris/Drone | fighter | AttackRuns |
| LLM Opteris Hiver | Opteris/Hiver | battleship | BroadsideRight |
| LLM Opteris Queen | Opteris/Queen | capital | BroadsideRight |
| LLM Opteris Soldier | Opteris/Soldier | frigate | ShortRange |
| LLM Opteris Worker | Opteris/Worker | corvette | ShortRange |
| LLM Opteris Chitin Beam | Opteris/Chitin | cruiser | Artillery |
| LLM Opteris Drone Beam | Opteris/Drone | fighter | Artillery |
| LLM Opteris Hiver Beam | Opteris/Hiver | battleship | Artillery |
| LLM Opteris Queen Beam | Opteris/Queen | capital | Artillery |
| LLM Opteris Soldier Beam | Opteris/Soldier | frigate | ShortRange |
| LLM Opteris Worker Beam | Opteris/Worker | corvette | Artillery |

The six `LLM Opteris <Hull> Beam` designs are signature beam refits of their
starters (children, `Evolutions=1`, `ShipPackReady=True`, `ClassChampion=False`),
not starters. Each sits in the starter's role folder with `Cluster=<role>`.
Drone Beam keeps its 2× Beam1x2 main guns but adds a RocketLauncher and
Artillery stance: its AttackRuns fit was disabled by `b2c5` before it could
reach 2,100 range (see Gate 2).
Worker Beam keeps its 2× FusionTurret2x2 main guns and adds a RocketLauncher +
OrdnanceLockerSmall (dropping the 2× LaserCannon), with Artillery stance: its
AttackRuns fit was disabled by `b2c5` before it could reach 5,600 range.

Gate 1 (yard check): all six pass — completion 100, weapons ≥1, no Major or
Critical issue. Chitin Beam and Queen Beam have 0 issues; Soldier Beam and
Hiver Beam have one SlowWarp Informative issue; Drone Beam has SlowWarp plus
two NoOrdnanceResupply Informative issues (3 issues, worst Informative);
Worker Beam has two NoOrdnanceResupply Informative issues (2 issues, worst
Informative). `verify.py` shows all drawing modules lit for all six (Drone Beam
has 0 conduits — every drawing module touches a reactor; Worker Beam has 2
conduits, both connected).

Gate 2 (one arena flight each, 60 s):
- vs `b2c5`: Chitin Beam pass (hitCount 1515, dealt 31,598), Soldier Beam pass
  (hitCount 2717, dealt 29,904), Hiver Beam pass (hitCount 1418, dealt 31,082),
  Queen Beam pass (hitCount 1084, dealt 24,964).
- vs `b2c5`: Drone Beam pass after its 2026-12-23 iteration (2× Beam1x2 +
  1× RocketLauncher, 4× NuclearReactorSmall + OrdnanceLockerSmall, Artillery;
  arena-20261223-220510.json): the 12,000-range rocket fired at ~0.5 s and hit
  at 8.2 s in both pairs — dealt 367 and 463, first-hit range 8,213 and 8,353
  (inside gunRange 12,000). `b2c5` then warped to gap ~8,180 and disabled the
  drone at 12.6 s (taken 4,525 / 4,400). The earlier AttackRuns fit spawned and
  closed but was disabled at 7.98 s at gap 5,967 > 2,100 (dealt 0).
- vs `b2c5`: Worker Beam pass after its 2026-12-23 iteration (2× FusionTurret2x2
  + 1× RocketLauncher + 1× OrdnanceLockerSmall, 2× Structure, Artillery;
  arena-20261224-025220.json): the 12,000-range rocket fired once at ~0.5 s
  and hit in both pairs at 8.48 s and 11.10 s — range 8,336 and 8,412 (inside
  gunRange 12,000), dealt 262. `b2c5` then warped in and fired from 9.2 s,
  disabling the corvette at 18.0 s (taken 15,642 / 14,076). The earlier
  AttackRuns fit spawned and closed but was disabled at gap 6,363 > 5,600
  (dealt 0) — no pass.
- vs their own starters: Drone Beam pass (hitCount 176, dealt 474; pre-iteration
  AttackRuns fit), Worker Beam pass (hitCount 969, dealt 12,094, won).
