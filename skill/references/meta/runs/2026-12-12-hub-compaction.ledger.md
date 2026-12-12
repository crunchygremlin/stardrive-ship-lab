# Run ledger — hub compaction sentinel + reload (lab-core SPEC §9)

date: 2026-12-12
slug: hub-compaction
kind: process / compaction detection (MOSAN follow-on)

## Phase 1 — Analyst (numbers only)

- Hub `AGENTS.md` start-of-session: 3 steps (read PROJECTS.md, read memory/<project>.md, refresh dashboard). No compaction sentinel, no reload protocol. (verified by grep: no `HUB-COMPACT`, no `sentinel` in `~/Code/AGENTS.md` / `lab-core/` before change.)
- Shiplab already had: `SENTINEL: SHIPLAB-MCP-v1` at `skill/SKILL.md:9`; reload protocol at `skill/SKILL.md:1216` ("Reload on compaction") referencing `shiplab_status` MCP. MCP tools (`shiplab_search/read/status`) present in `mcp/server.js` + `mcp/README.md`; server serves files live from disk (no symlink farm).
- Audit instrument before change: 9 checks (A1-A6, B1-B3), all GREEN on live tree.
- Files changed: `AGENTS.md` (+sentinel + reload section), `lab-core/SPEC.md` (+§9), `lab-core/README.md` (+adoption step 10 + summary line), `lab-core/templates/audit.md` (+B2 row), `stardrive-ship-lab/mcp/audit.js` (+B4), `stardrive-ship-lab/skill/references/meta/audit.md` (+B4 row), `stardrive-ship-lab/mcp/test-audit.js` (+B4 verdict/existence/live assertions), `stardrive-ship-lab/mcp/test-lab-core.js` (+sentinel/reload wiring assertions), `memory/lab-core.md` (note).
- No production/game code changed.

## Phase 2 — Theorist (falsifiable hypotheses)

- H1: a sentinel+reload at hub entry point reduces risk of post-compaction stale-memory action (T0 = PROJECTS.md + memory/<project>.md + project entry point re-read). Overturns if a real compaction occurs and the agent still acts on stale state because it missed the sentinel or the reload missed a needed artefact.
- H2: audit B4 (sentinel present + reload section present + pinned by test) catches accidental removal/drift of the compaction path. Overturns if sentinel is removed and audit still reports GREEN.
- Budget: process change only (no flights). Reserve step for running full test suites + audit --append.

## Phase 3 — Decider (execution log)

- Added `HUB-COMPACT-v1` sentinel comment + `SENTINEL: HUB-COMPACT-v1` and "Reload on compaction" section to `~/Code/AGENTS.md` (kept pre-existing uncommitted wall-rule diff intact; only additive hunks).
- Added lab-core `SPEC.md` §9 "Compaction detection" (sentinel form, reload protocol requirement, both-apply rule, compaction = audit trigger event).
- Updated `lab-core/README.md` summary and adoption checklist step 10.
- Added B2 compaction row to `lab-core/templates/audit.md`.
- Extended `stardrive-ship-lab/mcp/audit.js` with B4: checks SKILL.md contains `SENTINEL: SHIPLAB-MCP-v1` and `Reload on compaction`, and that `mcp/test-lab-core.js` pins the sentinel string.
- Extended `test-audit.js` (B4 in expected ids + live pass) and `test-lab-core.js` (SKILL.md sentinel + reload wiring assertions).
- Tests: `node mcp/test-lab-core.js` ALL PASS exit 0 (1151 checks, 252 chronicle words, 109 catalog files); `node mcp/test-client.js` ALL PASS exit 0; `node mcp/test-audit.js` ALL PASS exit 0 (live 10/10). `node mcp/audit.js --append` -> GREEN A:6/6 B:4/4.

## Phase 4 — Consolidator (strategic lesson)

- Lesson: compaction detection is an entry-point pair — a sentinel (tripwire) plus a reload protocol (the action). Hub now has it (`HUB-COMPACT-v1`) mirroring shiplab (`SHIPLAB-MCP-v1`); SPEC §9 makes it a core contract so future instances inherit it.
- OPEN: H1 not exercised by a real compaction yet (overturn: real compaction where reload is missed or insufficient). B4 is a static presence check, not a behavioural proof.
- Next: on the next real compaction or long session, confirm the reload actually happens; if a needed artefact is missed, add it to the reload list and to B4's instrument.
