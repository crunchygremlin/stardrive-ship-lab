# F2 note-like nodes review

17 note-like nodes with no `about` edge. Annotate each with a topic and a decision.

Annotations:
- `keep` - link to a concept
- `delete` - remove (duplicate/unneeded)
- `leave` - leave unlinked

---

## n_mxlrkb1q_122efe
- kind: closeout
- text: Romulan STSA tech crawl done: 6 rungs (GallantWing r0 to DDeridex r23781), 36 flights, 0 FAIL, 5/5 transitions pass, exchange 0.09 to 64.22. Found that plasma_torpedo's ExcludesCorvettes flag blocks the bench's corvette-hull Support Drone (dealt 0, both seats). Audit GREEN A:6/6 B:4/4. Nothing committed.
- decision: 

## n_mxlrxw2x_9d91ee
- kind: closeout
- text: Klingon STSA tech crawl done with the Mosan test copy of the skill: 7 rungs (Brel r0 to NeghVar r23781), 42 flights, 0 FAIL, 6/7 transitions pass. Rungs r0-r4780 gain (exchange 0.08 to 68.19); r11280 Warblood falls to 8.62 because its 66 torpedo tubes sit on a 25% power budget; the top three rungs score dealt 0 against the Support Drone in both seats because their torpedoes set ExcludesCorvettes and the Drone is a corvette. Gate 1 run on all 7. No skill files written (test copy); nothing committed.
- decision: 

## n_mxmldq3p_b22f99
- kind: closeout
- text: Read SKILL.md (frontmatter + routing + §0–§8) to answer what the skill is for; no files changed.
- decision: 

## n_mxlpxso0_212dc7
- kind: lesson
- text: Mosan use in the 2026-12-13 crawl: 1 state write, 2 notes, 0 proposals across ~6 step changes and 3 skill-tree edits. State was stale from minute 0 (step said "wait for the build brief" after the crawl finished), so recovery-by-mosan would have been wrong. Rule that costs little and keeps the promise: write state at start and again before the final report, not at every step.
- decision: 

## n_mxlrk6fh_945a7a
- kind: lesson
- text: Mosan vs the skill loop, measured on this crawl: Mosan is better at state (one call sets step, next, open questions, and it survives a session), at the propose-before-edit audit trail, and at finding an old note by tag. It is weaker at everything numeric: it holds no ledger table, no structural check, no verdict rule, and mosan_read cannot diff two runs. It also did not catch two files I wrote to the hub root instead of the repo; git status did. Verdict for now: keep Mosan as the front door (state, decisions, lessons) and keep the skill ledgers + audit until Mosan can hold a table and run a check.
- decision: 

## n_mxlrxvvw_1ec4d1
- kind: lesson
- text: Mosan-only run test (crawl 4, Klingon). What worked without the skill loop: mosan_status at start recovered the step, next probe and open questions in one call, so I did not re-read the chronicle; mosan_log took the whole 7-rung result with a data_ref in one write, where the skill loop needed a ledger file, an attempt-index row, a chronicle lesson and an audit run. What Mosan cannot do yet: hold the rung table itself (the numbers live in a gitignored crawl/specs file, so a fresh clone loses them), run a structural check (the skill's audit caught nothing this run because there was nothing to audit - that is the point: no check means no guard), or give the next session a race record when it reads the skill. Verdict so far: Mosan works as the run log and the state, but the numeric ledger still needs a versioned home before the skill loop can be removed.
- decision: 

## n_mxltcp4n_f809ad
- kind: lesson
- text: Three harness traps cost this run its first hour. (1) Gate 1 must run with STARDRIVE_TEST_MOD set, or every mod design is SPAWN-FAILED; (2) the installs' Content/mod Model was 232 files behind the mod tree and the load died on the missing Fed_OrbitalHabitat model; (3) a STARDRIVE_COMBAT_LITE=1 arena run leaves no duel JSON, so `--score` falls back to the newest duel file it finds and reproduced the 2026-12-04 ledger exactly. Fly without LITE before scoring, and check that the ledger numbers moved.
- decision: 

## n_mxmle571_ae0c0f
- kind: lesson
- text: A closeout that names SKILL.md gets the warning "path not found under project root", although the file reads fine from the project folder. Check the path the server resolves before you trust a files[] entry.
- decision: 

## n_mxloxbzx_18177f
- kind: log
- text: Species8472 first tech crawl: 6 rungs, 36 flights, 36/36 PASS, 6.11 flights/s. 4/5 transitions ok; r380 hp share up 0.57->0.66. Race dial verified (-0.20 cost, +0.20 hp, +0.20 targeting). Repaired scripts/stsa path breakage from the tools/ migration.
- decision: 

## n_mxlrk68k_01c24e
- kind: log
- text: Romulan STSA crawl on v1.60.0018: 6 designs, 36 flights, 0 FAIL, 5.72 flights/s, 5/5 transitions pass. Audit GREEN A:6/6 B:4/4. Mosan used first-class this run: status, 2 state writes, 5 notes, 1 proposal (applied), 1 log.
- decision: 

## n_mxlrxd1m_372de0
- kind: log
- text: Klingon STSA tech crawl: 7 designs (r0 Brel 48 cells to r23781 NeghVar 1665 cells), 42 flights, 0 FAIL, 6.06 flights/s. Exchange 0.08 / 0.51 / 3.63 / 68.19 / 8.62 / 31.54 / 33.80; 6 of 7 transitions pass. The one failure is r11280 Warblood (dealt down, hp share up), caused by a 25% power budget on 66 torpedo tubes. Gate 1 run on all 7: completion 100/94/94/93/93/89/99, no Critical below r4780; from r4780 up: LongRechargeTime, PowerBudget, SalvoFirePowerEfficiency, and on NeghVar LowOrdnance/HighBurstOrdnance.
- decision: 

## n_mxltcgrq_c0b2c6
- kind: log
- text: StarFleet STSA re-crawl (0018): 6 designs r100 Oberth 46 cells to r23881 Galaxy 2038 cells, 36 flights, 0 FAIL, 5.6 flights/s. Exchange 0.01 / 1.22 / 0.51 / 0.50 / n-a / n-a; 2 of 5 transitions pass. Gate 1 on all six: completion 100/90/96/84/86/100, no NEVER-IN-RANGE, PowerBudget Critical at r4880 (26 %) and r11380 (34 %).
- decision: 

## n_mxlopn59_faa2d1
- kind: note
- text: Switched to the ship lab: reloaded hub AGENTS.md/PROJECTS.md, memory/stardrive-ship-lab.md, skill/SKILL.md routing + meta/chronicle.md (T0). Repo on main, dirty 5, 20 commits ahead of origin/main.
- decision: 

## n_mxlrjv0j_938248
- kind: observation
- text: Both top Romulan rungs deal 0 to the bench's Support Drone in both seats, 0 hits both ways, range pinned at 5,415. Cause: plasma_torpedo sets ExcludesCorvettes and the Drone's HullRole is corvette (Weapon.cs:768-786 rejects by HullRole). micro_torpedo has no flag and kills it. An exclusion flag reads as dealt 0, never a weak fit.
- decision: 

## n_mxlqyin1_b4c799
- kind: review
- text: Helped: Status call showed one project and its root at once, so no setup guess was needed. | Blocked: No notes or state were written during the long crawl, so the run details only exist in the skill ledgers, not in Mosan. | Better: Ask for a mosan_log at the end of each crawl, with the ledger path as data_ref, so the run is findable from Mosan too.
- decision: 

## n_mxmldqao_b919f8
- kind: review
- text: Question-only turn: the SKILL.md frontmatter and routing table answer it; no check was needed and nothing changed.
- decision: 

## n_mxltcp4k_1a1682
- kind: question
- text: Correction to the crawl-6 decision note: StarFleet is not an uncrawled race. The 17-race pass of 2026-12-04 already flew it, and `skill/references/mods/stsa/records/crawl-ledger.md` holds those numbers. This run is a 0018 re-crawl, which is why it carries a 2026-12-04 column: the middle of the line is much worse now (1.53 -> 0.51 at r1380, 4.34 -> 0.50 at r4880) and the top is better read (taken 0 at both top rungs instead of 618k/106k).
- decision: 
