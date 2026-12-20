# Kulrathi line — LLM ship pack

> The designs are in `content/vanilla/kulrathi/<role>/designs/ships/` (generic role folders) (moved 2026-12-20; see `ships/README.md`). This folder keeps the README and the `*.spec.json` pile specs.

Generated with `scripts/tools/mkdesign.py` (scaled piles per hull, Gate 1 ≥75% completion, ≥1 weapon), then tuned by one-knob ablation (2026-12-10, 60s arena, n=6 both seats per comparison, median `L = taken/dealt`).
Install: copy `*.design` into `game/Content/ShipDesigns/Prototypes/`.

| design | hull | role | stance | status | note |
|---|---|---|---|---|---|
| LLM Kulrathi Fang | Kulrathi/Fang | fighter | AttackRuns | PROMOTED (tuned) | CombatEngine_2x1 swap (1 engine + 2000 store). median L 0.20 vs `LLM Wasp Duo` (n=6), baseline Fang 0.93. ΔL=0.73. Ion/3-gun/extra-mag variants rejected (burst-starve / worse L). |
| LLM Kulrathi Razor | Kulrathi/Razor | corvette | ShortRange | PROMOTED (tuned) | CombatEngine_2x1 for Engine x4. median L 0.35 vs `LLM Cordrazine Litving` (n=6, baseline 1.75) and 0.20 vs `LLM Terran Hunter` (baseline 0.17, holds). |
| LLM Kulrathi Talon | Kulrathi/Talon | frigate | ShortRange | baseline (parity) | median L 1.04 vs `LLM Vulfen TypeVII`, 0.92 vs `LLM Draylok Scythe` (n=6). CombatEngine variant noisy/regressed vs Scythe (1.71) — not promoted. |
| LLM Kulrathi Mauler | Kulrathi/Mauler | cruiser | BroadsideRight | TUNED (partial) | Gun-heavy (ArmoredTurret 10, MicroTorpedo 2) over baseline missiles. median L 0.97 vs `LLM Vulfen TypeX` (n=6, baseline 1.72) and 1.98 vs `LLM Terran LightCarrier` (baseline 3.74, still losing). Guns+Artillery similar (0.87/1.65). Still weak vs LC — open. |
| LLM Kulrathi Ravager | Kulrathi/Ravager | battleship | BroadsideRight | baseline | median L 0.81 vs `LLM Vulfen TypeXIII`, 1.14 vs `LLM Terran Dreadnought` (n=6). Gun-heavy variant regressed vs Dreadnought (1.95) — rejected. |
| LLM Kulrathi Yamamoto | Kulrathi/Yamamoto | capital | BroadsideRight | baseline | median L 1.02 vs `LLM Vulfen TypeXIX`, 1.47 vs `LLM Draylok Sentinel` (n=6; Sentinel is a larger 2534-cell hull). Gun-heavy variant regressed (1.55/2.87) — rejected. |

**Caveats.** All duels 60s, n=6, both seats, seed/default map, censored timeouts common on big ships (Broadside standoff stalls at ~11 km; M27-class). Mauler-vs-LC and Talon-vs-Scythe show high variance (outliers). No mirror-stall re-fly at 240s, no module-loss read on big ships. "Promoted" here = pack default over the previous starter, not a global champion claim.
