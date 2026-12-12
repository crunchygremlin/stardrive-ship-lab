# Run ledger — 2026-12-12 species8472-adoption

project: stardrive-ship-lab (STSA mod set)
artefact: Species8472 race defaults, mod v1.60.0017 → v1.60.0018
baseline: 0017 with local 5-row tech patch (9/13 defaults gated off pre-fix)
budget: static checks only; no flights, no in-game load test

## Phase 1 — Analyst (numbers only)

- 0017 pre-fix: 9 of 13 Species8472 defaults unbuildable — hulls or
  modules never tech-unlocked for `Species8472`; only starting ship,
  scout, prototype, research station buildable.
- 0017 local fix: 5 `Species8472` unlock rows added to 4 tech files;
  all 13 defaults then pass hull + module gates (static check).
- Upstream 0018: 8 defaults repointed to own auxiliary designs
  (`S8472 Small Transport/Troop/Colony/Constructor/Supply/Mining/
  Basic Mining Station/Salvage Ship`); `ShipDesigns/Species8472/`
  77 → 89 designs. All 4 local installs updated (`Version:
  "v1.60.0018"`, local `LLM-*`/`KL *` designs preserved).
- Post-update static check: 13/13 defaults pass in the upstream clone
  and in all 4 installs. No flight or game-load measurement exists.

## Phase 2 — Theorist (hypotheses)

1. H: upstream's own auxiliaries load where borrowed designs did not —
   knob = adopt 0018 wholesale vs keep the 0017 tech patch; predicts
   13/13 defaults buildable in-game on a fresh Species8472 start;
   overturned if any default still refuses to spawn.
2. H: the 0017 patch is strictly inferior (borrowed hulls, generic
   shield row upstream never needed) — knob = which fix ships;
   overturned by a default that works under 0017-patch but not 0018.

## Phase 3 — Decider (execution log)

- Local 0017 patch applied to all 4 installs, then superseded: rsync
  from upstream `fca11c69` (v1.60.0018) with local-design excludes;
  `*.bak-8472fix` originals removed by the sync.
- Distribution zip `~/Code/STSA-Species8472-LoadFix-v1.60.0017.zip`
  built for 0017 installs; redundant on 0018.
- No arena flights run (owner instruction: logic/static only).

## Phase 4 — Consolidator (strategic lesson)

- Lesson: gate every race's 13 defaults (hull unlock + module unlock
  per mounted module) before trusting a shipset; "design exists" is
  not "design buildable". Recorded in cluster `c11-species8472.md`.
- Stays OPEN: in-game load test of a Species8472 start on 0018;
  redesign pass (bomber/carrier roles, two mis-labelled hull `Role`
  fields) deferred by owner.
- attempt-index rows: added (0017 patch superseded-by 0018 adoption).
- chronicle updated: no (no claim in evidence.md changed tier).
