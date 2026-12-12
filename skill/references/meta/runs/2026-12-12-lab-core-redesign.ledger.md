# Run ledger — 2026-12-12 lab-core-redesign

project: stardrive-ship-lab (+ hub `~/Code/lab-core`)
artefact: learning structure — chronicle, attempt index, run ledgers, tiers
baseline: no attempt ledger; `SKILL.md` 88 KB loaded whole + 986 KB tree
budget: docs + catalog metadata only; no behaviour change to builds

## Phase 1 — Analyst (numbers only)

- Tree on disk: `SKILL.md` 1210 lines / 88342 bytes; skill tree 14556
  lines / 986025 bytes; `BOMBER-SCENARIOS.md` 120768 bytes,
  `evidence.md` 43157 bytes.
- Existing partial ledgers: `evidence.md` (belief register, tiers
  LAW/MEASURED/OPEN, noise floor |ΔL| < 0.11), §0.1 seven-line reports
  scattered across chat/evolution/matrix, `records/crawl-ledger.md`.
  No single record of what changed and why.
- MCP today: `shiplab_search` (file-level), `shiplab_read`
  (offset/limit exists), `shiplab_status`; no section entries, no pool.

## Phase 2 — Theorist (hypotheses)

1. H: a ≤320-word chronicle as Tier-0 load replaces whole-file reads of
   `evidence.md` for orientation — knob = chronicle exists or not;
   overturned if builds still load the full register to answer state
   questions.
2. H: section offsets + pool tiers in the catalog make T1 (one section)
   the default read — knob = catalog metadata; overturned if search
   still surfaces whole files as the smallest unit.
3. H: per-run ledgers stop rationale reconstruction — knob = ledger per
   attempt; overturned if the next fix's why still needs a transcript.

## Phase 3 — Decider (execution log)

- Core written at `~/Code/lab-core/` (`PLAN.md`, `SPEC.md`, `README.md`,
  `templates/` ×4), MOSAN steals/non-steals recorded there.
- Shiplab seeded: `references/meta/chronicle.md`, `attempt-index.md`,
  `lockbox.md`, this run + the Species8472 adoption ledger.
- `SKILL.md` §0/§10b/§11 wired to the loop; MCP catalog gains
  `sections[]` + `pool`. Verification results appended below at close.

## Phase 4 — Consolidator (strategic lesson)

- Lesson: beliefs (evidence.md) and changes (attempt-index + ledgers)
  are different tables; conflating them is why the rationale was lost.
  Retrieval unit must be the section, not the file.
- Stays OPEN: first build run under the new loop (does T0/T1/T2 hold?);
  backfill of pre-2026-12-12 attempts beyond verified rows = unrecorded.
- attempt-index row: added (lab-core adoption, verdict OPEN).
- chronicle updated: yes (standing lesson recorded).
