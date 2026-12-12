# Attempt index — ship lab

kind: attempt-index
topic: what was changed, why, and what it measured (lab-core SPEC §3)
scope: whole skill — one row per attempt; failed probes stay OPEN

| date | baseline → variant | the one knob | hypothesis | n / seats | result | verdict | evidence |
|---|---|---|---|---|---|---|---|
| 2026-11-29 | LLM Kestrel CV v1 → v2 | 12 armour columns → 12× 1x3 `MicroTorpedo` (turrets kept) | flank battery adds damage in unused cells | 112 flights vs 28 stock carriers | ratio 0.56→**0.81**, dealt +47%, 5 fewer losses | keeps — overturned if re-flight at 300 s inverts it | `SKILL.md` §7b (measured table) |
| 2026-11-29 | Kestrel CV v2 → v3 | 4 → 6 `Raider Bay` (two turrets traded) | more bays, more launches | 112 flights | ratio 0.81→0.55, launches 2,496→2,295 | drops — bay count saturates; the 30 s timer gates, not bays | `SKILL.md` §7b |
| 2026-12-11 | Species8472 (0017, 9/13 defaults unbuildable) → local patch | +5 tech unlock rows (no new designs) | gating borrowed hulls in unblocks loading | static check only, no flights | 13/13 defaults pass hull+module gates | superseded-by 0018 row below | `runs/2026-12-12-species8472-adoption.ledger.md` |
| 2026-12-12 | Species8472 0017 + local patch → upstream v1.60.0018 | adopt upstream's own auxiliaries (8 repointed defaults) | upstream fix is the correct form (own ships, not borrowed) | static check only, no flights | 13/13 defaults pass in all 4 installs | keeps — in-game load test still outstanding | `runs/2026-12-12-species8472-adoption.ledger.md`; cluster `references/mods/stsa/clusters/c11-species8472.md` |
| 2026-12-12 | lab process (no attempt ledger, whole-tree loads) → lab-core | add chronicle + attempt index + run ledgers + T0/T1/T2 routing | recorded attempts + tiered loading cut context waste and reconstruction | n/a (process change) | unrecorded — first measured by the next build run | OPEN — overturned if next run loads whole registers anyway | `runs/2026-12-12-lab-core-redesign.ledger.md` |

| 2026-12-12 | no standing audit → two-pass audit register + `mcp/audit.js` | event-triggered A/B audit with RED deep-eval trigger (SPEC §8) | gaps found ad hoc (calendar review would miss) | n/a (process) | first run GREEN A:6/6 B:3/3; A4 caught 2 prose citations | OPEN — overturned if next real gap surfaces outside an audit run | `runs/2026-12-12-audit.ledger.md` |
| 2026-12-12 | compaction reload only in shiplab (SENTINEL `SHIPLAB-MCP-v1`) → hub + SPEC | add hub `HUB-COMPACT-v1` sentinel+reload, SPEC §9, audit B4 | compacted session won't keep acting on stale memory if sentinel is gone | n/a (process) | hub AGENTS.md + SPEC §9 + B4 check added; verified by audit GREEN and test suites | OPEN — overturned if a compaction occurs and the reload is not actually followed / misses a needed artefact | `runs/2026-12-12-hub-compaction.ledger.md` |

| 2026-12-12 | `ships/LLM-8472 Venom mk1.design` | S8472_Frigate hull | Gate1 PASS worst Major (replaced generic laser with DisruptorBeamMk1) | `skill/references/meta/runs/2026-12-12-species8472-functional-set.ledger.md` |
Rules: `unrecorded` is honest; failed probes stay OPEN; a claim-id
hypothesis links both ways with `evidence.md`.
