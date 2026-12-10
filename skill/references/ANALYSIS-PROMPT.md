# Handoff prompt — why is this win/loss split so lopsided?

Paste the block below into a new Freebuff session (it can read `/mnt/fire/StarDrive` directly).

---

I have a StarDrive combat dataset being generated on this machine and I need the win/loss result
explained before I trust it. Do not change the running job; read the data and tell me what is
actually happening.

## Where things are

- Repo: `/mnt/fire/StarDrive` (C# game + the combat harness in `UnitTests/Ships/CombatDataCollectionTests.cs`).
- Data contract: `/home/danny/Code/stardrive-ship-lab/skill/references/nn/SCHEMA.md`.
- Live run output: `/mnt/fire/sdrun-run1/inst*/combat-data/arena-*.json` (one index per map, 400 pairs each).
  Each pair carries: `attackerDesign`, `defenderDesign`, `startRange`, `winner` (`A:`/`B:`/`none`/`draw`),
  `endReason` (`timeout`/`defender destroyed`/`attacker destroyed`/`both destroyed`), `duration`,
  `hitCount`, `dealt` (damage by A), `taken` (damage by B), `costA`, `costB`, and paths to that pair's
  hit and sample csv.
- The server side of it: `<root>.fly.log` is the driver log (`/mnt/fire/sdrun-run1.fly.log`).
- Spec: `/mnt/fire/StarDrive/combat-data/arena-ai-first-run.txt` (244 attacker AI designs x 168 FULL
  defender designs = 40,992 flights, one each).
- Dashboard: `/mnt/fire/StarDrive/combat-data/dashboard.html` (`python3 tools/dashboard.py` regenerates it).

## What the experiment is

Attacker side = the 244 Terran `AI …` prototype designs (the ships the game's own AI builds).
Defender side = the 168 `FULL …` designs our builder generated (7 hulls x 4 weapon families x 2
defences x 3 stances, built with every module in the tree unlocked).
Both fly on the stock AI, start about 10 s of travel apart (~370–1,470 units, hull edge to hull
edge), 120 s clock. A timeout with a 10:1 damage ratio is scored as a win for the side ahead.

## The questions

1. The split is lopsided in both directions and I do not believe either end. Why do the AI ships
   beat most `FULL` designs (they are max-tech, the AI ships are era builds), and why do a few
   `FULL` designs win almost everything?
2. A block of `FULL Battleship` designs deal **exactly 0 damage in every flight** while taking
   heavy damage (`FULL Battleship guided shield Artillery` with `QTCannon`,
   `FULL Battleship beam plate ShortRange` with `DisintegratorArray`, and neighbours). They carry a
   single gun on a 400–600 cell hull with one `PowerPlant`. Is this a power budget, an arc/hardpoint,
   a range, or a builder placement bug? Check the per-pair hit csv / samples csv to see whether the
   weapon ever fired at all, and the `samples` csv for charge/energy if it is there.
3. Does the 120 s cap cut fights that would resolve, and does the 10:1 standoff rule flatter one
   side? Compare timeout share and damage ratio by stance and by family.
4. Is there a map-level artefact? Pairs are packed on a 200,000-unit grid and all ships on a map run
   in one universe — check whether a pair's outcome correlates with its position, its neighbours, or
   which chunk it landed in.
5. Then tell me what the first fix should be, with numbers.

Start by summarising the split overall, per defender design, and per attacker hull, then dig into
the zero-damage designs. Read `/home/danny/Code/stardrive-ship-lab/scripts/tools/erapool.py` for how the designs were built, and
`nn/SCHEMA.md` for what each field means before you conclude anything from it.
