# Vulfen all-hulls line — vanilla content, Gate 1 clean

10 vanilla Vulfen designs covering every researchable Vulfen hull (7 combat hulls + 3 freighters).
The designs are in `content/vanilla/vulfen/beam/designs/ships/` (7 combat hulls) and
`content/vanilla/vulfen/freighter/designs/ships/` (3 freighters); moved 2026-12-20.
See `ships/README.md`. Install: copy them into `game/Content/ShipDesigns/Prototypes/`.

Gate 1 = completion >= 75, weapons >= 1, gunRange > 0, no Major/Critical issue, no NEVER-IN-RANGE.

| design | hull | role | stance | weapons | gunRange | power | Gate 1 |
|---|---|---|---|---|---|---|---|
| LLM Vulfen Type I Fighter Beam mk1 | Vulfen/Type I | fighter | AttackRuns | 3 | 3000 | 102% | pass (SlowWarp Info, Accuracy Info, ExcessPowerCells Minor) |
| LLM Vulfen Type III Corvette Beam mk1 | Vulfen/Type III | corvette | Artillery | 2 | 6300 | 104% | pass (0 issues) |
| LLM Vulfen Corvette Beam mk1 | Vulfen/Type V | corvette | Artillery | 4 | 6300 | 131% | pass (0 issues) |
| LLM Vulfen Frigate Beam mk1 | Vulfen/Type VII | frigate | Artillery | 4 | 6300 | 174% | pass (0 issues) |
| LLM Vulfen Cruiser Beam mk1 | Vulfen/Type X | cruiser | Artillery | 16 | 6300 | 110% | pass (SlowWarp Info) |
| LLM Vulfen Type XIII Battleship Beam mk1 | Vulfen/Type XIII | battleship | Artillery | 40 | 6300 | 114% | pass (SlowWarp Info) |
| LLM Vulfen Type XIX Titan Beam mk1 | Vulfen/Type XIX | capital | Artillery | 70 | 6300 | 106% | pass (0 issues) |
| LLM Vulfen Type WI Freighter mk1 | Vulfen/Type WI | freighter | Evade | 1 | 3000 | 172% | pass (Accuracy Info) |
| LLM Vulfen Type WII Freighter mk1 | Vulfen/Type WII | freighter | Evade | 1 | 3000 | 623% | pass (Accuracy Info) |
| LLM Vulfen Type WIII Freighter mk1 | Vulfen/Type WIII | freighter | Evade | 1 | 4000 | 229% | pass (0 issues) |

All 10: completion 100, REACH clears under 60 s, all power-drawing modules lit (`verify.py`).
The freighter gun is one IonCannon1x2 (LaserTurret on WIII). WII has no valid 2x2 O-capable block for a 2x2 turret.
