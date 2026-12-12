# Audit — ship lab

kind: audit
topic: running two-pass audit (lab-core SPEC §8)
scope: whole skill — structure (A) + self-improvement process (B); instrument `mcp/audit.js`

Trigger: same check failing twice in a row, any Pass-B fail, or ≥2
Pass-A fails in one audit ⇒ **RED**: deep evaluation in wall shape
(BLOCKED/CAUSE/LEFT/CHOICE), affected part frozen until a fresh pass
clears it. Exactly one first Pass-A fail ⇒ **AMBER** (recorded debt,
must clear next audit). Fires on events — end of run (§11 step 8),
promotion, compaction, content change — never on a calendar.

## Pass A — structure

| id | expectation | instrument | last result | status |
|---|---|---|---|---|
| A1 | chronicle present, ≤ 320 words | `node mcp/audit.js` | (see log) | |
| A2 | attempt-index, lockbox, runs/ present | audit.js | | |
| A3 | every runs/*.ledger.md has Phase 1–4 | audit.js | | |
| A4 | attempt-index evidence paths resolve | audit.js | | |
| A5 | SKILL.md cites only files on disk (meta set) | audit.js | | |
| A6 | catalog pool+sections agree with tree | audit.js + `mcp/test-lab-core.js` | | |

## Pass B — self-improvement process

| id | expectation | instrument | last result | status |
|---|---|---|---|---|
| B1 | every attempt row pairs with a runs/ ledger | audit.js | | |
| B2 | failed probes stay OPEN (no row deleted; verdicts present) | audit.js | | |
| B3 | lockbox has no sign-off queries from tuning runs | audit.js | | |
| B4 | compaction reload path: sentinel + reload section in SKILL.md, sentinel pinned by test-lab-core.js (SPEC §9) | audit.js + `mcp/test-lab-core.js` | | |

## Log (append-only, one line per audit run)

| date | verdict | A | B | failing ids | note |
|---|---|---|---|---|---|
| 2026-12-12 | GREEN | 6/6 | 3/3 | — | first run, seeded with lab-core adoption |
| 2026-12-12 | GREEN | 6/6 | 3/3 | — | audit.js |
| 2026-12-12 | GREEN | 6/6 | 4/4 | — | audit.js |
| 2026-12-12 | GREEN | 6/6 | 4/4 | — | audit.js |
| 2026-12-12 | GREEN | 6/6 | 4/4 | — | audit.js |
| 2026-12-12 | RED | 6/6 | 3/4 | B2 | audit.js |
| 2026-12-12 | GREEN | 6/6 | 4/4 | — | audit.js |
