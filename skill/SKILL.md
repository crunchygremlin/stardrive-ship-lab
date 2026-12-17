---
name: llm-ship-construction
description: Build StarDrive fighting ships by hand (no era cap; a cap is a requested run) - author the .design yourself, validate with the shipyard, fly it in the arena, then record the measured loss. Starts with the goal, the sign-off criteria, how far the net is, the table of knobs (every dial a ship exposes and the instrument that reads it back) and the ten labelled tech clusters (which research buys which knob); the steps are the frozen knowledge; the learning matrix below the footer holds everything not yet earned and is updated at the end of every run; starts every call by checking which mod is loaded, then reads that mod's resource directory (one file per tech cluster) - one skill, never a skill per mod; and the civilian and orbital hulls (freighter, colony, construction, station), whose laws are area budgets and empire defaults rather than exchanges.
---

# LLM ship construction (StarDrive, no script)

<!-- COMPACTION ANCHOR: if you can no longer see the sentinel SHIPLAB-MCP-v1 in your context, the context was compacted. Reload this skill (llm-ship-construction), then call shiplab_status if the stardrive-ship-lab MCP is attached, else proceed from disk. The MCP server lives in ../mcp/ (zero-dependency; content edits are live, server-code edits need a restart — see ../mcp/README.md). -->
SENTINEL: SHIPLAB-MCP-v1

**Hand-built only.** You author the `.design`. You do not run `pile.py`, `mkdesign.py`, and you do not
add a script to answer one question — the run writes the data, you read it with `awk`, `cut` or the
existing `tools/rangecheck.py`. A new tool is a project decision, not a build step.

**Every design this skill authors is marked as LLM-made.** The marker is a name prefix, so it
survives in the file name, the `Name=` header, every spec line and every log: today `LLM `
(`LLM Kestrel CV9`). It is a **switch, not a law** - a mod may use another marker (STSA writes
`LLM-`) and older batches still carry older tags (`AI `, `FULL `, `KL `) - so set the prefix once in that
mod's resource directory (§10b) and use it there. Do not rename existing designs to match it: the marker
only has to be unique inside the mod it lives in, and nothing in §1-§10 depends on the letters.

This file is a learning procedure, used in this order:

| part | where | what it is |
|---|---|---|
| progress to the net | top | the percentage, and what moves it |
| the goal | top | the sign-off criteria for this phase - this is what "done for now" means |
| the knobs | `references/meta/knobs.md` (stub before §1) | every dial you can set, and the instrument that reads it back |
| the tech clusters | `references/meta/tech-clusters.md` (stub before §1) | the ten labelled clusters - a cluster is a knob-set, not a damage family |
| report and logs | §0 | how to write a result down, and every path the data lands in |
| a mod's data | §10b | one resource directory per mod under `references/mods/<mod>/` (schema in `references/mods/SCHEMA.md`), read after this file routes to its `00-index.md` |
| resource files | §10b (index) | the register of `references/` files with when to reach for each - vanilla strategies, engine movement, fleet sort/move, a mod's numbers; this file stays the entry point, the files carry the detail. Terminology: a loaded *content* (a mod folder, or vanilla as a content) - general resources hold mechanisms, content resources hold that content's module/tech numbers |
| MCP tools | top (sentinel) | if the `stardrive-ship-lab` MCP is attached, **call `shiplab_status` first**, then `shiplab_query kind=rule` to read existing build rules, then `shiplab_search` for reference files. Read before you build. Write rules after every discovery. The skill remains the fallback when no MCP client is attached |
| the steps | §1–§10 (this file) | **frozen** knowledge. Measured, paid for, no longer under discussion |
| stations / civilian bodies | §7c / §7d stubs -> `references/operations/` | job-specific bodies, loaded only for those builds |
| the self-update | §11 | what you change in this file at the end of every run |
| the learning matrix | `references/meta/evidence.md` (stub after the footer) | open questions, each with the flight that settles it |
| the chronicle (Tier-0) | `references/meta/chronicle.md` | one-page current state — read first, before any register |
| attempts + runs | `references/meta/attempt-index.md`, `references/meta/runs/*.ledger.md` | what changed and why, one row + one four-phase ledger per attempt (§11 step 6) |
| the audit | `references/meta/audit.md` | two-pass structure+process audit; RED freezes the part (§11 step 8) |

Nothing enters §1–§10 except through the matrix. Nothing leaves the matrix without a loss.

**Load in tiers (lab-core SPEC §6) — splitting files saves nothing if every build loads everything.** T0: this file's routing + `references/meta/chronicle.md` (one page, current state). T1: the one section the brief names — via `shiplab_read` offset/limit or the catalog's `sections[]` offsets, not the whole file. T2: a whole large file or register, only when T1 contradicts itself or the question is register-wide. Beliefs live in `evidence.md`; changes live in `attempt-index.md` + `runs/` ledgers (§11) — do not merge the two tables.

## Node read (shiplab MCP)

Use this when a reference file is nodified (its file is a graphify stub) or when you need node facts.

- Find nodes: `shiplab_query` with one or more filters: `kind`, `tag`, `concept`, `path`, `limit`.
- Read a file/stub: `shiplab_read` with `path`. If the file is a graphify stub, the tool returns the node texts.
- Live schema: `shiplab_status` / `shiplab://schema` resource. On no match, `shiplab_query` also returns the live schema.
- After a write that adds a new `kind`, `tag`, or `concept`, update the snapshot below in this same change.

## Mosan self-learning (shiplab MCP)

The ship-lab Mosan is the ship-build memory. It holds rules, gotchas, decisions, and design states.
It works only if you read it before building and write to it after every discovery.

**Before you build or edit any design, you MUST:**

1. Call `shiplab_status` — read the current state, recent notes, and open warnings.
2. Call `shiplab_query kind=rule` — read every saved build rule. Do not skip this.
3. Call `shiplab_query kind=gotcha` — read every saved gotcha.
4. Call `shiplab_search` for the hull, cluster, or module you are about to use.

**After you discover a constraint (a build fails, a module is unpowered, a UID is wrong, a placement
pattern works), you MUST:**

1. Call `shiplab_rule` with subject and text. Save it before moving on.
2. Call `shiplab_note` with kind=gotcha or kind=lesson for the specific case.
3. Call `shiplab_check_log` after every yard check or arena run.
4. Call `shiplab_state design=<name>` after every design edit.

**The Mosan is not optional.** It is the difference between learning once and learning every session.
A rule you do not save is a rule you will rediscover. A rule you do not read is a rule you will break.

Rules are tagged by subject (module UID, hull, race, cluster) and can be filtered. Query by tag to
find rules for a specific hull or module: `shiplab_query kind=rule tag=hull:Type V`.

The dashboard at `mcp/dashboard.js` shows the Mosan in real time. Start it with
`node mcp/dashboard.js` and open `http://127.0.0.1:8787`.

Schema snapshot (2026-12-15, from shiplab DB; update on write):

```text
kinds: cheapest-hull-row, closeout, cluster-scope, decision, defence, dial, dial-intro, gaps, inventory, knob, lesson, log, note, observation, proposal, question, race-counts, resource-file, resource-file-graph, resource-section, result, review, ship-record, table-intro, theme, tool, weapon
tags: aim, armour, bow, cardassia, catalogue, cheapest, closeout, cluster, comparison, correction, counts, crawl, decision, defence, design-set, dial, dominion, flank, freeborg, gaps, generator, graphify, harness, hull, inventory, klingon, knife-fight, knob, knob-test, lesson, log, mechanism, meta, mosan, mosan-comparison, movement, nodify, orionsyndicate, patch, path:skill/references/ANALYSIS-PROMPT.md, path:skill/references/BOMBER-SCENARIOS.md, path:skill/references/evolution/ARCHETYPES.md, path:skill/references/evolution/FIELD.md, path:skill/references/evolution/FINDINGS.md, path:skill/references/evolution/KINETIC-WALK.md, path:skill/references/evolution/STANCES.md, path:skill/references/evolution/TECHLINES.md, path:skill/references/fleet-lab-README.md, path:skill/references/fleet/SCHEMA.md, path:skill/references/fleet/f1-scenarios.md, path:skill/references/kestrel-report.md, path:skill/references/kestrel5-report.md, path:skill/references/meta/attempt-index.md, path:skill/references/meta/audit.md, path:skill/references/meta/chronicle.md, path:skill/references/meta/evidence.md, path:skill/references/meta/knobs.md, path:skill/references/meta/lockbox.md, path:skill/references/meta/runs/2026-12-12-audit.ledger.md, path:skill/references/meta/runs/2026-12-12-hub-compaction.ledger.md, path:skill/references/meta/runs/2026-12-12-lab-core-redesign.ledger.md, path:skill/references/meta/runs/2026-12-12-species8472-adoption.ledger.md, path:skill/references/meta/runs/2026-12-12-species8472-functional-set.ledger.md, path:skill/references/meta/runs/2026-12-13-cardassia-crawl.ledger.md, path:skill/references/meta/runs/2026-12-13-freeborg-crawl.ledger.md, path:skill/references/meta/runs/2026-12-13-romulan-crawl.ledger.md, path:skill/references/meta/runs/2026-12-13-species8472-crawl.ledger.md, path:skill/references/meta/tech-clusters.md, path:skill/references/meta/training-logic.md, path:skill/references/mods/SCHEMA.md, path:skill/references/mods/stsa/00-index.md, path:skill/references/mods/stsa/clusters/c1-cordrazine.md, path:skill/references/mods/stsa/clusters/c10-fed.md, path:skill/references/mods/stsa/clusters/c11-species8472.md, path:skill/references/mods/stsa/clusters/c11-vulcan.md, path:skill/references/mods/stsa/clusters/c2-corsair.md, path:skill/references/mods/stsa/clusters/c3-cardassia.md, path:skill/references/mods/stsa/clusters/c4-dominion.md, path:skill/references/mods/stsa/clusters/c5-freeborg.md, path:skill/references/mods/stsa/clusters/c6-klingon.md, path:skill/references/mods/stsa/clusters/c7-orion.md, path:skill/references/mods/stsa/clusters/c8-remnant.md, path:skill/references/mods/stsa/clusters/c9-romulan.md, path:skill/references/mods/stsa/ladder.md, path:skill/references/mods/stsa/notes.md, path:skill/references/mods/stsa/records/cardassia-line-plan.md, path:skill/references/mods/stsa/records/cluster-board.md, path:skill/references/mods/stsa/records/crawl-ledger-cardassia.md, path:skill/references/mods/stsa/records/crawl-ledger-freeborg.md, path:skill/references/mods/stsa/records/crawl-ledger-romulan.md, path:skill/references/mods/stsa/records/crawl-ledger-species8472.md, path:skill/references/mods/stsa/records/crawl-ledger.md, path:skill/references/mods/stsa/records/e4-ships.md, path:skill/references/mods/stsa/records/feature-request-combat-logging.md, path:skill/references/mods/stsa/records/federation-line-plan.md, path:skill/references/mods/stsa/records/instrumentation-knobs.md, path:skill/references/mods/stsa/records/klingon-line-groups.md, path:skill/references/mods/stsa/records/klingon-pack-readme.md, path:skill/references/mods/stsa/records/line-variance.md, path:skill/references/mods/stsa/records/orbital-doctrine.md, path:skill/references/mods/stsa/records/orbital-lines.md, path:skill/references/mods/stsa/records/race-lines.md, path:skill/references/mods/stsa/records/romulan-line-plan.md, path:skill/references/mods/stsa/records/stsa-planet.md, path:skill/references/mods/stsa/records/tech-crawl.md, path:skill/references/mods/stsa/tech-strategies.md, path:skill/references/movement/SCHEMA.md, path:skill/references/movement/m1-warp-end.md, path:skill/references/movement/m2-planet-inhibition.md, path:skill/references/movement/m3-warp-power.md, path:skill/references/movement/m4-damage-map.md, path:skill/references/movement/m5-combat-stance.md, path:skill/references/nn/RESEARCH-PLAN.md, path:skill/references/nn/SCHEMA.md, path:skill/references/operations/civilian-orbital.md, path:skill/references/operations/stations-boarding.md, path:skill/references/operations/support-slot.md, path:skill/references/strategies/E1.md, path:skill/references/strategies/SCHEMA.md, path:skill/references/strategies/s1-kinetic-wall.md, path:skill/references/strategies/s2-ordnance-standoff.md, path:skill/references/strategies/s3-beam-gunline.md, path:skill/references/strategies/tech-strategies.md, planetary-defence, power, priority, process, race, races, record, records, remnant, research, resource-file, resource-section, result, review, roles, romulan, rule, rung, scope, session-start, shared, shields, ship, species8472, starfleet, stsa, table, tactics, targeting, tech, tech-crawl, theme, tool, tooling, torpedo, troop, vulcan, walk, warp, weapon
concepts (140): concept:cluster:C1, concept:cluster:C10, concept:cluster:C11, concept:cluster:C2, concept:cluster:C3, concept:cluster:C4, concept:cluster:C5, concept:cluster:C6, concept:cluster:C7, concept:cluster:C8, concept:cluster:C9, concept:defence:ablative_ship_armor_Small, concept:defence:advanced_CanopyShields, concept:file:skill__references__ANALYSIS-PROMPT.md, concept:file:skill__references__BOMBER-SCENARIOS.md, concept:file:skill__references__evolution__ARCHETYPES.md, concept:file:skill__references__evolution__FIELD.md, concept:file:skill__references__evolution__FINDINGS.md, concept:file:skill__references__evolution__KINETIC-WALK.md, concept:file:skill__references__evolution__STANCES.md, concept:file:skill__references__evolution__TECHLINES.md, concept:file:skill__references__fleet-lab-README.md, concept:file:skill__references__fleet__SCHEMA.md, concept:file:skill__references__fleet__f1-scenarios.md, concept:file:skill__references__kestrel-report.md, concept:file:skill__references__kestrel5-report.md, concept:file:skill__references__meta__attempt-index.md, concept:file:skill__references__meta__audit.md, concept:file:skill__references__meta__chronicle.md, concept:file:skill__references__meta__evidence.md, concept:file:skill__references__meta__lockbox.md, concept:file:skill__references__meta__runs__2026-12-12-audit.ledger.md, concept:file:skill__references__meta__runs__2026-12-12-hub-compaction.ledger.md, concept:file:skill__references__meta__runs__2026-12-12-lab-core-redesign.ledger.md, concept:file:skill__references__meta__runs__2026-12-12-species8472-adoption.ledger.md, concept:file:skill__references__meta__runs__2026-12-12-species8472-functional-set.ledger.md, concept:file:skill__references__meta__runs__2026-12-13-cardassia-crawl.ledger.md, concept:file:skill__references__meta__runs__2026-12-13-freeborg-crawl.ledger.md, concept:file:skill__references__meta__runs__2026-12-13-romulan-crawl.ledger.md, concept:file:skill__references__meta__runs__2026-12-13-species8472-crawl.ledger.md, concept:file:skill__references__meta__training-logic.md, concept:file:skill__references__mods__SCHEMA.md, concept:file:skill__references__mods__stsa__00-index.md, concept:file:skill__references__mods__stsa__ladder.md, concept:file:skill__references__mods__stsa__notes.md, concept:file:skill__references__mods__stsa__records__cardassia-line-plan.md, concept:file:skill__references__mods__stsa__records__cluster-board.md, concept:file:skill__references__mods__stsa__records__crawl-ledger-cardassia.md, concept:file:skill__references__mods__stsa__records__crawl-ledger-freeborg.md, concept:file:skill__references__mods__stsa__records__crawl-ledger-romulan.md, concept:file:skill__references__mods__stsa__records__crawl-ledger-species8472.md, concept:file:skill__references__mods__stsa__records__crawl-ledger.md, concept:file:skill__references__mods__stsa__records__e4-ships.md, concept:file:skill__references__mods__stsa__records__feature-request-combat-logging.md, concept:file:skill__references__mods__stsa__records__federation-line-plan.md, concept:file:skill__references__mods__stsa__records__instrumentation-knobs.md, concept:file:skill__references__mods__stsa__records__klingon-line-groups.md, concept:file:skill__references__mods__stsa__records__klingon-pack-readme.md, concept:file:skill__references__mods__stsa__records__line-variance.md, concept:file:skill__references__mods__stsa__records__orbital-doctrine.md, concept:file:skill__references__mods__stsa__records__orbital-lines.md, concept:file:skill__references__mods__stsa__records__race-lines.md, concept:file:skill__references__mods__stsa__records__romulan-line-plan.md, concept:file:skill__references__mods__stsa__records__stsa-planet.md, concept:file:skill__references__mods__stsa__records__tech-crawl.md, concept:file:skill__references__mods__stsa__tech-strategies.md, concept:file:skill__references__movement__SCHEMA.md, concept:file:skill__references__movement__m1-warp-end.md, concept:file:skill__references__movement__m2-planet-inhibition.md, concept:file:skill__references__movement__m3-warp-power.md, concept:file:skill__references__movement__m4-damage-map.md, concept:file:skill__references__movement__m5-combat-stance.md, concept:file:skill__references__nn__RESEARCH-PLAN.md, concept:file:skill__references__nn__SCHEMA.md, concept:file:skill__references__operations__civilian-orbital.md, concept:file:skill__references__operations__stations-boarding.md, concept:file:skill__references__operations__support-slot.md, concept:file:skill__references__strategies__E1.md, concept:file:skill__references__strategies__SCHEMA.md, concept:file:skill__references__strategies__s1-kinetic-wall.md, concept:file:skill__references__strategies__s2-ordnance-standoff.md, concept:file:skill__references__strategies__s3-beam-gunline.md, concept:file:skill__references__strategies__tech-strategies.md, concept:knob:burst-store, concept:knob:cargo-share, concept:knob:carrier-sensor-range, concept:knob:conduit-topology, concept:knob:continuous-flow, concept:knob:defence-split, concept:knob:enemy-position, concept:knob:enemy-power, concept:knob:enemy-systems, concept:knob:engines, concept:knob:facing, concept:knob:gun-rung, concept:knob:hull, concept:knob:interception, concept:knob:module-placement-damage-map, concept:knob:orbital-slot, concept:knob:ordnance-depth, concept:knob:shield-stripping, concept:knob:stance, concept:knob:station-stance, concept:knob:troop-bay-barracks, concept:knob:warp-end-clearance, concept:knob:wing-hangar-ship, concept:meta:knobs, concept:meta:tech-clusters, concept:module:Bridge, concept:placement:bow, concept:placement:flank, concept:race:Cardassia, concept:race:Cordrazine, concept:race:Corsairs, concept:race:Dominion, concept:race:Draugar, concept:race:Draylok, concept:race:FreeBorg, concept:race:Kulrathi, concept:race:Opteris, concept:race:Pollops, concept:race:Ralyeh, concept:race:Terran, concept:race:Vulfen, concept:ship:LLM-Blackwake Frigate mk1, concept:ship:LLM-Chain Insidious, concept:ship:LLM-Hunter Lance mk1, concept:ship:LLM-Kimal Javelin mk1, concept:ship:LLM-Node Interceptor, concept:ship:LLM-Sabre Kimal, concept:tactic:Artillery, concept:tactic:ShortRange, concept:tool:race-brief.py, concept:tool:stsa-scan.py, concept:weapon:Plasma_Thrower, concept:weapon:auto_turets_mk1, concept:weapon:energy_torpedo_mk1, concept:weapon:energy_torpedo_mk2, concept:weapon:particalPhasor_beam_mk1, concept:weapon:phased_cannon
```

**No era cap.** Build from any hull and module the installed tree exposes. Freighters, stations and
fighters are not duel hulls and do not belong on the combat ladder, but they are buildable designs with
laws of their own - the station as a fighting hull in §7c, the civilian and orbital set in §7d. Record each part's `reach` (root-cumulative research,
`era-human.json`) beside the design so a capped run can be rebuilt, but reach never refuses a part:
1,830 is the name of band 1 of the Human ladder, not a build constraint. Cap a run only when an era run
is asked for, and then as its own named experiment with the cap written beside it. Long-form record: `evolution/ARCHETYPES.md` (ship classes), `evolution/STANCES.md`
(stance math and champions), `evolution/FINDINGS.md` (field generations), `nn/SCHEMA.md` (dataset
shape). This file is the builder's copy; those are the evidence. One page with the current state and
every champion's module signature: `combat-data/STATE.html`, published as the site at
`https://crunchygremlin.github.io/stardrive-ship-lab/` - `state.html` for that page, `skill.html` for
this file, `ships.html` for every design and its cell layout.

## Progress to the net: **48 %** (2026-12-11)

Work-weighted readiness for the net described in `nn/SCHEMA.md` - what is built, what is not. It is not
an instrument reading: it is the honest split between scaffolding and the two things a net cannot do
without, a labelled corpus and training code. Recompute it at the end of every run (§11).

| component | weight | now | points |
|---|---|---|---|
| replayable environment - arena, specs, caps, two seats, 5,335 flights on disk | 15 | done | 15 |
| telemetry and the loss contract - csv/json, median, censoring, seat floor | 10 | done | 10 |
| design -> vector, pool -> action (`nn/SCHEMA.md`, `tools/nnshape.py`) | 10 | shape written, no exported set | 4 |
| labelled corpus - controlled pairs, both seats, n >= 3, all six axes | 25 | 62 matrix rows (`references/meta/evidence.md`), 16 OPEN; M47-M61 measured since 2026-11-28 (carriers, stations, civilian), still ~2 reps per cell | 9 |
| frozen strategy priors (§1–§10) | 15 | §1-§10 plus §7b-§7e bodies in `references/operations/`; several axes still open (M11-M13, M16-M21) | 8 |
| training code | 15 | none | 0 |
| evaluation against a human-challenging set | 10 | 1 imported design, no gauntlet score | 2 |
| **total** | 100 | | **48** |

A closed cell on the six axes is worth 1–2 points of the corpus row. That row cannot pass ~15, and the
two binary rows (training 15, evaluation 10) are worth 25 points between them and are worth **nothing**
until the corpus is real. That is the whole argument for this phase: the LLM learns the strategy first,
because the net's two irreplaceable parts (corpus, training) are worth 7 and 0 points of the 100.

## The goal (sign-off for this phase)

**Goal.** The LLM can be handed a weapon family and a tech tree and return a *line* of ships a human
player would have to think about: given the brief below, it builds every role the tree can reach, and
each ship loads, fires, and trades or survives.

```
family: kinetic          # kinetic | energy | ballistic | missile | plasma
budget: none             # no era cap; a reach cap only for a requested era run
hulls:  gunboat, lightcruiser
roles:  brawler, standoff, chaser, escort
seed:   b2c5             # the ship the line has to beat
```

If the tree cannot reach a role, say so and build the nearest role it can - never fake one.

**Sign-off (all six, uncapped; a capped follow-up is its own run):**

| # | criterion | how it is checked |
|---|---|---|
| G1 | **a line, not a ship** - four roles on the hull rungs the tree unlocks | four `.design` files in `Prototypes/`, `check` all zeros |
| G2 | **builds clean** - completion 100 %, no Critical, no `NEVER-IN-RANGE` | Gate 1 output pasted into the report (§9.1) |
| G3 | **fires** - every weapon the yard counts has hit rows; no `LowWeaponPowerTime`, no `LowOrdnance` | Gate 2 flight plus the hits csv (§9.4) |
| G4 | **trades** - median `L <= 0.90` against the family-matched baseline, n >= 3, both seats | the report's LOSS line (§9.3, §9.5) |
| G5 | **survives** - nothing killed under 10 s by the mirror (`b2c5`, 9,100) | last tick in the samples csv |
| G6 | **human-challenging** - takes at least one flight of three, both seats, off the imported champion set | `champions/`, one flight per design |

**Where it stands (2026-11-28).** Energy has measured ship-killing guns, but its big turret is a bad buy per cell (M10: 235 dps in 9
cells loses to 125 dps in 4). Kinetic owns the range rung and the mirror (`ArmoredTurret` 9,100): the
walk flew six rungs and the best of them is 0.22. Ballistic's `AF_Repeater` (4,600, 125 dps) is the
M10 winner. Missiles are one working
line (`LLM Broadside LRM`, 0.92 vs the missile boat) and one failing magazine (`ordMax 72` = 22 s).
Plasma is measured only as a failure. So G1–G3 are reachable now for energy and kinetic, G4 is
reachable, and **G6 is not testable yet**: `champions/` holds one imported design (`Talon Slayer mk1`,
a six-missile Cordrazine frigate) and one design is not a set. Get 3–5 human-made ships before
claiming that criterion.

**Era and mod runs are requested, not assumed.** A run at a reach cap - the 1,830 band, a later era, a
mod tree - is a named experiment of its own: re-read `catalog.txt`, re-derive the range rungs and the
damage ladder for that cap, and write the cap beside every design in it. What must not change is the
laws (§1, §5, §6 - those are code, not content) and the procedure (§9). Do not cap a run by default:
the uncapped flight is the measurement, and the capped one is a re-run of it. **No mod is installed**
(the only tree under `game/Mods/` is `ExampleMod`).

## 0. The report, and where the logs are

### 0.1 The report is seven lines

Every flight you keep gets written in this shape — in the chat, in the evolution doc, or as a matrix
row. Anything less is an anecdote and does not get promoted.

```
CLAIM     one sentence, falsifiable, no adverbs
DESIGN    name — hull, stance, gun set x count, defence set x count, cells, completion %
BASELINE  the name it is compared to, and the ONE knob that differs (or "none")
FLIGHT    spec line | tag | cap | output stamp
LOSS      L = taken / dealt per fight, then median over n (lower is better, 1.00 = break-even)
VERDICT   keeps | drops | untested — and the observation that would overturn it
EVIDENCE  combat-data/duel-<spec>-<stamp>-*.csv (or the arena index)
```

Two rules that keep the numbers honest:

* **Quote the exchange, not the win.** The arena stops at the kill, so a design that dies at 8.5 s
  reports an eight-second exchange. A design that deals 30,000 and takes 10,000 is winning even when
  nobody dies.
* **Quote `n` and the seat.** One flight per cell is a signal, not a claim. The second-listed ship won
  441 of 716 decided flights (62 %), which is why every pair is flown both ways and why the attacker
  side averages **0.89** across the whole stance matrix — compare cells to 0.9, never to 1.0.

### 0.2 Where the data lands

**Package vs local telemetry.** This repo (`stardrive-ship-lab`) is the downloadable package: it
contains the skill, reference files, `scripts/` (tools + specs), and site pages. Combat telemetry
— arena JSON, per-flight `duel-*-hits.csv` / `*-samples.csv` / `*-pd.csv`, and `blackbox.log` —
is produced by the StarDrive blackbox test harness in Danny's local setup (the
`/mnt/fire/StarDrive` checkout + UnitTests runner / wine). That telemetry is **not** shipped in
this package. If you are running without that harness, use the reference files and scripts for
design/build/analysis work and treat telemetry-dependent steps (arena runs, hit maps, blackbox
loss reads) as requiring a local StarDrive harness; do not invent telemetry results.

Runner (the only thing that flies, local harness):

```
/mnt/fire/StarDrive/UnitTests/bin/Debug/_runner/run.sh        # check | arena
```

Output directory — everything below is written by the local harness, nothing is written by the skill:

| path | what it holds |
|---|---|
| `combat-data/arena-<YYYYmmdd-HHMMSS>.json` | the run summary: every flight, `costA/B`, `dealt/taken`, `winner`, `duration`, `hitCount` |
| `combat-data/duel-<spec>-<n>-<stamp>.json` | one flight in full: both ship snapshots, module grid, power and ordnance traces |
| `combat-data/duel-<spec>-<n>-<stamp>-hits.csv` | every damage tick: `pair,time,attacker,weapon,weaponTags,victim,module,moduleType,defense,damageType,raw,modified,absorbed,remainder,modifier,deflected,hitShields,moduleExplosion,moduleHealthAfter,shieldPowerAfter,projectileId,projectileKind` |
| `combat-data/duel-<spec>-<n>-<stamp>-samples.csv` | per-tick position and range — the only file that answers "what distance did it actually fight at" |
| `combat-data/log-<tag>.txt` | the harness PASS/FAIL per flight, used by `tools/shard.py stitch` |
| `blackbox.log` (`STARDRIVE_LOG_FILE`) | engine log, not harness: one `SHIPDIED` line per ship lost (hull %, last weapon, source, position) and one `MODULEDIED` line per module lost (cell, footprint, type, HP, `explosive`, `critical`, weapon, hull % at that instant). `arena.sh` otherwise writes it to `/tmp/blackbox-$$.log` |
| `~/Code/stardrive-ship-lab/ships/*.design` (canonical) + `game/Content/ShipDesigns/Prototypes/*.design` (working copy the game loads) | the designs. The design file is the truth, not the spec. **Placement rule (every agent, incl. DeepSeek): any file associated with the ship-lab lives in the ship-lab repo; nothing canonical lives only under `/mnt/fire/StarDrive/combat-data/` or only in the game tree.** A design starts life as a working/prototype copy so the engine can load and fly it; when it is promoted to a final product it becomes a **ship pack** in the ship-lab (`ships/`, grouped by pack) — that pack is the thing that ships. Evolution knob designs (the b1/b2/b3/b4 lineage piles, `gen*`, screening sweeps, variant letters p/q/r/w in the FB runs) are **intermediates**: they stay out of the repo packs, however good one looks; only the selected final enters a pack. Flight logs and run output stay in `combat-data/` as logs, never as the only copy of a design or a tool. |
| `combat-data/catalog.txt` | module stats: mass, cost, power, cells, thrust |

**The filename comes from the spec filename, not the tag column.** `/tmp/spec_vul.txt` produces
`duel-spec_vul-*`; the third column of the spec is only a label inside the JSON. Name the spec file
after the question you are asking, or you will not find the log tomorrow.

Hit CSV traps, learned the hard way: there is **no `damage` column** (sum `raw`), and there is **no
`distance` column** (that is in the samples csv). And the json's `Duration` and `Steps` are the **run's**, not the flight's - every flight in a spec reports the same clock (M31) - so a flight's length is `max(time)` in the hits csv. Missile interceptions are not logged as rows at all —
a PD gun that kills a missile writes nothing, so "PD worked" cannot be read off the hits file. That is
matrix cell **M1/M9**.

## The knobs - every dial you can set, and the instrument that reads it

Moved to `references/meta/knobs.md` (metadata: dial -> instrument). Read it before setting any knob; this stub is the pointer, the file is the living copy.
## Tech clusters - what to research for which knob

Moved to `references/meta/tech-clusters.md` (the ten labelled clusters, the research walk, and the troop/shield/class gates). Read it when pricing a research order or when a knob's cluster is in doubt.
## 1. The four things that kill a design before combat

Cheapest checks first; all four are refused or ignored rather than flagged politely.

1. **Completion under 75 %** — the fraction of hull cells filled. Fill the grid; leftover pockets get
   armour.
2. **A Critical issue** — `LowWeaponPowerTime` (a gun that cannot fire), `LowOrdnance` (no ammo),
   `LowWarpTime` (too heavy for its engines), `OneTimeFireEfficiency`.
3. **`NEVER-IN-RANGE`** — it cannot cross into its own shortest weapon range inside a 60 s flight from
   a 10,300-unit start. A 4,500-range ship needs speed a frigate does not have by default (M10).
4. **A malformed file** — `Modules=N` must equal the exact count of placement lines under it, or the
   game cannot find the design at all: `SPAWN-FAILED|Failed to find ship template`. A `ModName=` that
does not match the active mod fails the same way (§2).

## 2. The file format (write it yourself)

```
Version=1
Name=<exactly the file name, no .design>
Hull=Terran/Heavy Gunboat          # any hull in combat-data/catalog.txt
Role=frigate                        # frigate for gunboats; the shipyard derives the real role
Style=Terran
Size=6,18                           # hull cell size, from the catalogue
GridCenter=3,9                      # half of Size
DefaultAIState=DoNothing
DefaultCombatState=Artillery        # the stance; see §5
ShipCategory=Unclassified
HangarDesignation=General
IsShipyard=false
IsOrbitalDefense=false
IsCarrierOnly=false
# Maps module UIDs to Index, first UID has index 0
ModuleUIDs=Fusion Reactor;FrigateEngine;PowerConduit;ArmoredTurret;Cockpit;SteelArmorSmall
Modules=<count>
x,y;index[;W,H]                     # one line per placement, 0-based, x=0..W-1, y=0..H-1
```

* Multi-cell modules take their footprint again: a 2x2 turret is `0,4;3;2,2`, placed at its
  **lower-left** corner. 1x1 modules have no suffix. One line per module, not per cell.
* `ModuleUIDs` is the index order the numbers reference. Re-index by hand when you add or drop a part.
* `ModuleUIDs` takes the **module** UID, not the weapon type: `LaserCannon` is the module, `PDLaser` is
  a weapon type and yields `SPAWN-FAILED`.
* There is no `.meta` sidecar to write for a prototype.
* `ModName` is a **spawn filter**, not a label, and it is two checks, not one. Which design files are
  read at all is the mod's `UseVanillaShips`: `false` loads only the mod's `ShipDesigns`, `true` loads
  vanilla first and then overrides by name with the mod's files. Then
  `GlobalStats.IsShipValidForCurrentMod` decides whether a loaded design may spawn: no mod active -> an
  empty `ModName` only; mod active with `UseVanillaShips: true` -> empty or the mod's own name; mod
  active with `UseVanillaShips: false` -> **only the exact mod name**. Either refusal surfaces as
  `SPAWN-FAILED|Failed to find ship template`, exactly like a missing design. So a design written for a
  named mod cannot be flown from a modless tree (blank the header on the test copy, never in the source
  set), and a vanilla design cannot be flown under a mod that dropped vanilla ships. (read from
  `GlobalStats.cs` and `ResourceManager.GetAllShipDesigns`)

## 3. Attrition: shoot first, shoot most, keep shooting

Attrition is `dealt / taken` — you win it by being inside your own range longer than the enemy is
inside his, and by converting cells into damage. Three levers, in order of size.

### 3.1 The range rung is the whole game

Range beats tonnage beats stance. Build at the **top rung you can afford**; among equals, the longest
gun that fits.

| rung | gun | research | production | result |
|---|---|---|---|---|
| brawler | `ArmoredTurret` 9,100 | 810 | 288 | loses to anything longer |
| alpha | `LRMmk1` 13,000 | 810 | 309 | beats the brawler without taking a hit |
| standoff | `ArmoredMissile` 18,000 | 2,410 | 726 | 40-0, exchange 3.89 |

Spend extra **production** before extra research: at fixed tech, +100 production bought **+0.5
exchange**; 710 extra research above the weapon node bought **+0.02**. 810 is the weapon node — the
union of the parts' technologies; nothing below it changes the ship.

### 3.2 Fire uptime is attrition you throw away silently

A gun that cannot pay for its shot is indistinguishable from a gun that misses.

* **One `Fusion Reactor` per ~250 draw.** The reactor flows **310/s** and stores 100. A turret draws
  ~6, a PD gun ~10, a `FrigateEngine` ~35.
* `AF_Repeater` is 38 power per shot at 0.2 s = **190/s each**; four need 760/s against two reactors'
  620/s. That shortfall reads as an accuracy problem and is not. Budget a reactor per two.
* `LaserTurret` costs **507 power per shot** on a 4 s cycle, and `LaserTurretHeavy` 584 on 2 s.
* Ordnance: `ordMax 72` empties six `LRMmk1` in **22 s**. Check `ordMax` against the fight length
  before believing a missile build.
* **Ordnance is one pool per ship.** `baseOrdnanceMax` sums every module's `OrdinanceCapacity`, and a
  weapon charges `OrdnancePerShot` to that single float. A torpedo hull is therefore a magazine for
  free - a 4-bay bomb fit on a ship with 7,076 ordnance needs no locker at all - while a 0.02-a-shot PD
  gun spends nothing. Budget the pool, not the lockers. (M38, proved on STSA)
* **A weapon spends power per shot, and `PowerDraw` is 0 for every weapon.** The power budget
  (`sum(PowerDraw)` against `PowerFlowMax`) says a gun is *lit*, not *fed*: firing charges
  `PowerRequiredToFire` out of the store. STSA's tube costs 800 a shot and 106/s sustained against a
  `Fusion Reactor`'s 100 store, so a plant reserve sized to light four tubes fires none of them; the
  symptom is `weapons=N`, coverage fine, zero shots. Print thrust beside the tubes on a small hull -
  every added tube can cost an engine cell. (proved on STSA, unconfirmed on vanilla)
* **The shot must fit in the store before the plant matters.** A `LaserTurret` costs 507 per shot and a
  `Fusion Reactor` stores 100, so two reactors cap a hull at 200 and the yard reports
  `OneTimeFireEfficiency` **Critical** - "100 % of the ship's energy weapons cannot fire a single shot" -
  with no other symptom. The 6 `LaserTurretHeavy` build needed 584 a shot and passed only at 6 reactors;
  `CombatEngine_2x1` carries 2,000 store for 2 cells and is the cheap fix. Store 200, fire 0; store
  4,200, the same guns fire. (M23)
* Energy turrets (`DisruptorTurret2x2` and friends) drain far beyond the `powerfire` column — two
  builds were refused with `LowWeaponPowerTime`. Second reactor or skip.

### 3.3 Damage per cell, and what each band is for

| band | gun | range | damage | dps | cells | notes |
|---|---|---|---|---|---|---|
| plasma | `PlasmaThrower` | 1,000 | — | 1,320 | 7 mass | damage/cell champion; only reaches its band inside an attack run |
| band laser | `LaserTurret` | 4,000 | 350 / 4 s | 87 | 2x2 | hits ships, cannot intercept |
| band laser | `HeavyLaserCannon` → `HeavyLaser` | 4,500 | 383 / 6.5 s | 59 | 1x3 | hits ships, cannot intercept |
| band laser | `LaserTurretHeavy` → `DualHeavyLaser` | 4,500 | 470 / 2 s | **235** | 3x3 | most damage per gun, but a worse buy per cell than the 2x2 `AF_Repeater` (M10) |
| band cannon | `AF_Repeater` | 4,600 | 25 / 0.2 s | 125 | 2x2 | power-hungry; 876 hits / 21,900 raw measured |
| brawler | `ArmoredTurret` | 9,100 | — | 185 | 2x2 | 25 mass, 6 power |
| standoff | `LRMmk1` | 13,000 | — | — | — | 6 launchers = 0.92 vs the missile boat |

The Tier-0 answer under 810 research is one design: `ArmoredTurret` x9 on a Heavy Gunboat plus armour
and a reactor, production ~288. Every cheap rung converges to it.

**Kinetic is a ladder, not a rung (M36).** At equal hull and cells, median L against the 9,100 brawler falls
with the gun: `Railgun1x3` 7,700/64 dps **0.08**, `AdvancedKineticTurret` 6,600/124 **0.20**, `MassDriver2x4`
9,100/220 **0.68**, `MagneticTurret_3x3` 8,000/375 **2.88**, `DualMassDriver_2x5` 10,500/328 **2.88** with
5 of 6 flights won. The one rung that goes backwards is the only one whose gun is shorter than the
baseline's; the only build in the line that out-trades the mirror is the gun at the 1,830 band edge. Every
kinetic gun carries its own magazine (5-12 rounds) where `ArmoredTurret` carries 50 - budget `OrdnanceLockerSmall`
(22 each, reach 0) to 60 s of fire or the guns go silent at 5-14 s (M36).

## 4. Damage avoidance: don't be hit, then don't care

Avoidance is cheaper than repair, and it is bought in this order: **stance geometry > shields > armour
placement > speed**.

### 4.1 Stance is chosen last, and only from the matrix

Measured over 147 fights (7 identical ships, every stance against every stance):

| stance | use it for | avoid when |
|---|---|---|
| Artillery | the default. Beats brawling stances every run (ShortRange 0.74, GuardMode 0.77) | against an orbiting target (0.80) |
| GuardMode | aggressive defence; best all-round attacker after HoldPosition | against Artillery (0.77, every run) |
| HoldPosition | denial: it wins by never entering the enemy's envelope | it also never enters its own |
| BroadsideLeft | **best defensive stance** (attackers average 0.86 against it) | as an attacker (0.84 vs AttackRuns) |
| ShortRange | only against orbiters | against Artillery or Broadside (loses every run) |
| AttackRuns | short-range guns and plasma; closes to 94 units | against ShortRange (0.75) and orbiters |
| OrbitLeft | nothing measured | always: worst row (0.85) and worst column (0.94) |

**Stance is a ~10 % effect; range and tonnage are 4x effects.** Pick the gun and the hull first.

### 4.2 Shields are the durable defence; armour is the light one

| module | cells | mass | mass/cell | hp | shield power | protection/mass |
|---|---|---|---|---|---|---|
| `SteelArmorSmall` | 1 | 6 | 6.0 | 2,000 | — | **333** |
| `Shield_1KW` | 4 | 36 | 9.0 | 1,100 | 3,000 | 114 |

Shields are heavier per cell and per point of protection and still win a gun duel, because
shield-absorbed hits never damage a module, so the guns keep firing; armour cells just die.

Measured on an identical 108-cell hull with the same six turrets: 5 shields + 5 reactors scored
**0.65 vs 0.46** against kinetic guns and **0.37 vs 0.15** against missiles, against 48 armour cells,
and won both kinetic fights that armour lost.

**Shields are bought with armour cells, never added on top.** A 2x2 shield costs 4 cells plus reactor
space at 75 draw each, so a shield ship is always an armour-reduced ship. Compare at equal cells,
equal guns, equal reactors (`LLM Armour R5` vs `LLM Shield 5R` differ only in 19 armour cells becoming
20 shield cells) and state the trade.

On a **speed hull, armour is correct**: adding two shields cost the interceptor 97 `stl` and doubled
its damage taken.

### 4.3 Facing: one wall, on the flank the stance holds

Damage is routed geometrically (`Ship_ModuleGrid.GetModuleAt`): a hit lands on the cell it struck, so
armour in front of a turret does shield it, and a turret fires over its own armour without penalty.
A **one-flank** wall only protects when that flank faces the enemy, and the ship turns.

* `BroadsideLeft` keeps the enemy on the **low-x flank**: wall at x=0,1, guns at x=4,5. Mirror for
  `BroadsideRight`. Measured 90 % of inbound damage landing on the wall.
* **Do not mirror the shields to both flanks.** The symmetric ship gave up one gun and scored **0.14**
  against **0.76** for the one-sided wall — five guns produced 9,510 damage where six produced 27,683.
* A 48-cell one-sided wall pushed inbound damage onto armour from 72 % to 90 % and cut turret damage
  20 %, yet lost both matchups (0.38 vs 0.46, 0.99 vs 1.15). A wall that is not held is a wall that
  ate the hull.
* Orbit is the wrong way to present a flank: `OrbitLeft` on the identical hull scored **0.35** against
  0.76 for broadside.

### 4.4 Speed is avoidance you can only spend once

`MaxSTLSpeed = total thrust / mass`, exact to two decimals in the validator (448,000 / 446 = 1,004.48;
61,200 / 4,805 = 12.74). **There is no afterburner module in the tree** — the only afterburner files in
`Content` are audio.

| engine | thrust | mass | cells | draw | thrust/mass | thrust/cell |
|---|---|---|---|---|---|---|
| `Engine` (1x1) | 12,700 | 5 | 1 | 10 | 2,540 | 12,700 |
| `FrigateEngine` (2x2) | 61,200 | 19 | 4 | 35 | 3,221 | 15,300 |
| `CombatEngine_2x1` (2x1) | 44,800 | 6 | 2 | 15 | **7,467** | 22,400 |
| `CombatEngine_2x2` (2x2) | 103,800 | 25 | 4 | 50 | 4,152 | **25,950** |
| `CapEngines` (3x3) | 168,000 | 42 | 9 | 75 | 4,000 | 18,667 |
| `Titan Engine` (4x4) | 345,000 | 73 | 16 | 130 | 4,726 | 21,563 |

Ten `CombatEngine_2x1` (20 cells, 150 draw) on a 446-mass hull gives `stl=1,004` — 17x the 59 of an
LRM standoff ship. **Do not build a speed chaser as an anti-kiter counter**: measured 0.00–0.23 against
the missile boat, it reaches 12 units and still takes 35,000 before dying at 8.5 s, because two plasma
cannot hold a target and the arena stops at the kill.

## 5. The stance range formula (`Ship.cs:1141-1154`)

Pick the weapon range first; the stance multiplies it. `AttackRun.cs:36` uses max x0.8 during a run.

| stance | desired range |
|---|---|
| `HoldPosition` | max weapon range |
| `Artillery`, `GuardMode` | max weapon range x0.9 |
| `ShortRange` | **min** weapon range x0.9 |
| `AttackRuns`, `AssaultShip`, default | **average** weapon range x0.9 |
| `Evade` | unarmed range |

Only **offensive** weapons count: `ActiveWeapons` (`Ship.cs:1043`) drops anything `TruePD`, so PD never
lengthens a stance. Long-range offensive guns do — four `AF_Repeater` (4,600) beside two plasma (1,000)
put the `AttackRuns` aim at 3,060 where a plasma-only hull aims at 900. **If a hull must close, either
drop the long guns or use `ShortRange`.** Measured: same hull, `AttackRuns` closed to 5,705 against a
kiter; `ShortRange` closed to 788.

The full mechanism - including the field-vs-tactic range mismatch for `AttackRuns` (field aim
avg x0.9, run aim max x0.8) and the cooldown-derived disengage threshold - is in
`references/movement/m5-combat-stance.md`. Read it before choosing a stance on a mixed-range hull.

## 6. Point defence: one job, and it is not offence

Every weapon with `Tag_PD` in `Content/Weapons/**` also sets `TruePD`, and `Weapon.PickShipTarget`
returns early on `TruePD` (`Weapon.cs:555`): **PD can only ever shoot projectiles.** `VulcanCannon` and
`PDLaser` are 3,200 and 1x1; `FlakAA`, `Phalanx`, `HeavyEnergyPD`, `RapidEnergyPD` are 4,000.

The converse holds too — `Projectile.cs:1067` and `Beam.cs:282` refuse to damage a projectile without
`Tag_PD`/`TruePD`. **No weapon in the game both intercepts and kills ships**, so a "PD that also fights"
is two modules, not one.

Measured, do not re-litigate: a ship with **12 `VulcanCannon` + 8 `LaserCannon`** and no offensive guns
landed **zero** hits in a whole fight and scores `weapons=0` in the validator. Flown against the 9,100
gun boat it died at 8.3 s having dealt 0. (Matrix M2.)

When you do carry PD, pair a **matching-range offensive gun** so the stance average still lands inside
both envelopes: `VulcanCannon` 3,200 for missiles + `AF_Repeater` 4,600 for ships gives
(4,600+3,200)/2 x0.9 = **3,510**.

## 7. The build shape that works (Heavy Gunboat, 6x18, 94 usable cells)

A proven skeleton: a **conduit spine down the middle (x=2,3)**, plants and cockpit in the spine, 2x2
guns flanking at x=0 and x=4 so every gun touches the spine, engines at the bottom, armour in whatever
is left.

```
y=0..1   engines (2x2 FrigateEngine at (2,0))   <- 'E' modules need no conduit
y=2..3   Fusion Reactor in the spine, turrets either side
y=4..7   gun slots left/right, conduit spine between them
y=8..9   cockpit in the spine, turrets either side
y=10..11 gun slots, conduit spine
y=12..13 second reactor, armour either side
y=14..17 conduit spine + armour
```

* **Consumers (`O`: turrets, PD, missiles) must touch a conduit or a plant.** `I` modules (reactor,
  cockpit) and `E` modules (engines) do not. Shields are `IO` — give them a conduit too.
* **Keep the spine continuous** from plant to every gun; a gun behind armour with no conduit never
  fires.
* **Armour is filler, not plating.** `SteelArmorSmall` 1x1 is what takes the ship from 60 % to 100 %.

## 7b. Carriers: two hulls in one flight, and the wing is a knob

A carrier is not a gunboat with a hangar bolted on; the game reads it differently in three places, and
each one is a knob.

**Role.** `RoleName.carrier` is inferred from the modules: 10 % of the ship's space in hangar modules
(`RoleData.cs:187`). That inference is what switches the range maths below, so a hull with one token
bay still counts as a carrier.

**Its own guns stop deciding the fight.** `UpdateWeaponRanges` (`Ship.cs:1108-1115`): for a primary
carrier (`HasActiveHangars` and role carrier/support/orbital, or no weapons at all —
`CarrierBays.cs:45`) the 7,500 `DefaultHangarRange` is injected into the range set, so
`WeaponsMaxRange = max(7500, gunMax)` and `WeaponsMinRange = max(7500, gunMin)`. A carrier with 3,200
guns therefore aims `Artillery` at 6,750 — outside its own guns and inside its wing's reach. **Do not
fit long guns to "fix" a carrier; fit the wing.**

**The launch radius is the sensor range.** `IsInHangarLaunchRange` (`CarrierBays.cs:784-790`) uses
`Owner.SensorRange` when the carrier is primary and the stance is neither `ShortRange` nor
`AttackRuns`; otherwise it uses `WeaponsMaxRange`:

| stance | wing launches at |
|---|---|
| `HoldPosition`, `Artillery`, `GuardMode` | **sensor range** |
| `ShortRange`, `AttackRuns` | weapon max range (the 7,500 floor) |

So sensor range *is* a carrier's attack range, and it is the second knob here: same bays, same wing,
6,000 vs 14,000 sensors are different ships. The corpus writes it per flight (`AttackerSensor`,
`DefenderSensor`), and `startRange` is `10,000 + radii`, so a carrier with a short sensor must close
before it launches anything. Stance is a third lever for the same range: `ShortRange` and `AttackRuns`
put the wing back on the 7,500 floor.

**The wing is a knob, not a property of the carrier.** The design slot carries a `hangarShipUID`:

* `DynamicLaunch` / `DynamicInterceptor` / `DynamicAntiShip` — the bay chooses at launch time, and
  `DynamicLaunch` takes **the strongest design whose role the bay permits and whose size fits
  `MaximumHangarShipSize`** (`CarrierBays.cs:742`). For `Raider Bay` that is frigate, corvette or
  fighter up to size 106, so a dynamic carrier scrambles your best frigate. None of that is a design
  decision, which is why arena flights historically ran with launching disabled.
* **A ship name** — a Static bay, fixed until refit (the 1.4b behaviour). Two catches: the name is only
  honoured while `empire.CanBuildShip(name)` passes (`CarrierBays.cs:720`), and `SetHangarLaunch`
  (`ShipModule.cs:596`) **forces every Static bay back to DynamicLaunch for any non-player empire**. The
  harness works around the second by re-pinning after spawn (`HangarShipUID` +
  `SetDynamicHangarFromShip()`), which is why a wing can be flown on the AI side too.

Flying a wing:

| what | how |
|---|---|
| one wing for the whole spec | `STARDRIVE_COMBAT_WING="Rocket Scout"` |
| a different wing per flight | 4th spec field: `Carrier\|Opponent\|tag\|Fighter` |
| read it back | json `Carriers[] → Hangars[] { Module } → Launched[] { Design, Launches, DamageDealt, DamageTaken }` |

Launched ships are labelled `A:<design>`, so their damage is already inside the pair totals; the
`Carriers` block is what lets you split the carrier's own guns from its wing. With no wing configured
the old hull-only behaviour is unchanged: no launches, empty `Carriers`.

**The design file's `hangarShipUID` is not the arena's wing.** The arena spawns both hulls and then
re-pins the wing, so a bay whose `.design` names a fighter still comes up as the **side default**
(player side `TEST_Vulcan Scout`, enemy side `Vulcan Scout`) unless the spec or environment sets the
wing. Pin it with the 4th field or `STARDRIVE_COMBAT_WING` and confirm the name in
`Carriers[].Hangars[].Launched[].Design` before reading any wing number - the carrier's `Mass` will
already have moved with the design's hangar craft even when the launched design is the default, which
is exactly how a wing change can look applied and not be.

**Evaluate the wing before you adjust it.** The wing has its own knob set - airframe (guns, armour,
stance, cells), per-bay `hangarShipUID`, bay count, sensor range - and the carrier totals cannot say
which of them is wrong. Read the per-launch damage dealt, damage taken and hit counts against the
enemy wing's first (§9.2b read 6), then turn one wing knob. A wing that is already winning its
exchange is not the knob, whatever the carrier's ratio says.

**When the tier is the opponent's own research, the wing is a ladder rung - and the ladder moves
the opponent, not us.** Never make a round winnable by lowering our ceiling: hold the tier and make
the *enemy* better. The loop that follows from that:

* **Freeze the target's wing while we are not winning.** `DynamicLaunch` already picks the
  strongest design the target can build, so leaving it alone costs nothing.
* **On a won round, promote the target's fighter** (kills must outnumber draws + losses). Price the
  promotion per opponent: the enemy's bill is the union closure of its carrier plus the promoted
  fighter, so a fighter whose branch the target already owns is free and one with a new branch is
  not.
* **On a lost round, raise our fighter tech to the tier first**, then the carrier. Draws change
  neither side.
* **The pin is symmetric**, so a target-only promotion is not expressible yet: the spec's 4th field
  and `STARDRIVE_COMBAT_WING` both reach `PinHangars` for *both* sides
  (`CombatDataCollectionTests.cs:528`), and with no pin the arena disables launching rather than
  letting `DynamicLaunch` choose. A promotion therefore upgrades our wing too, unless a per-side
  field is added first.

**Designing the fighter.** The wing pays the same cell economy as any hull, plus four constraints the
carrier imposes:

* `Role=fighter` (or `bomber`), and that role must be in the bay's `PermittedHangarRoles`.
* Size within `MaximumHangarShipSize` (106 on `Raider Bay`; tighter bays are tighter).
* No warp needed, and often harmful: the fighter fights where it launches.
* `IsCarrierOnly=true` is **optional**. It only keeps the empire from building the design
  (`ShipDesign_Stats.cs:262`); use it when the hull would be a bad standalone ship, not because a
  carrier needs it.

Human content ships exactly **two** fighter-role designs (`Rocket Scout`, `Vulcan Scout`), so a carrier
corpus flown today can only compare those two wings. Any third wing has to be designed first, which is
what these constraints are for.

**What a carrier flight answers, and what it does not.** It scores the wing (launches, damage dealt and
taken, whether the carrier survived), the carrier's own guns, and the sensor/stance/launch interaction.
Troop bays still launch the race's fixed `Assault Shuttle` and are attributed the same way, so a flight
can also score a boarding attempt (`Boardings`, `TroopLandings`); it cannot score planetary assault,
because the arena has no planets.

**Measured: a designed carrier against the stock set (2026-11-29).** `LLM Kestrel CV` - LightCarrier
hull, 275 modules over all 420 cells, 4 `Raider Bay`, 7 `ArmoredTurret` + 1 `ArmoredMissile`, 2
`Shield_10KW`, one `Sensor1x2` (70 k launch radius = launch on tick one), 930 flow - and two evolutions
were flown against **all 28 stock Human carriers**, four wings each, 112 flights a generation
(`combat-data/arena-kestrel{,2,3}.txt`; `/mnt/fire/sdrun-kestrel{,2,3}`):

| gen | the one knob | W-L-D | dealt | taken | ratio |
|---|---|---|---|---|---|
| v1 | baseline | 0-7-105 | 9.30 M | 16.62 M | 0.56 |
| v2 | 12 armour columns -> 12 x 1x3 `MicroTorpedo` (2x2 turrets kept) | 0-2-110 | **13.68 M** | 16.93 M | **0.81** |
| v3 | 4 -> 6 `Raider Bay` (two turrets traded) | 0-0-112 | 9.14 M | 16.71 M | 0.55 |

* **Carrier against carrier is attrition.** 110 of 112 v2 flights ended on the clock with both hulls
alive: dealt is 120-220 k a flight against 0.9-1.2 M hulls. Win/loss is nearly empty here - read the
dealt/taken ratio, not W-L.
* **The damage knob is the flank battery.** 12 x 1x3 `MicroTorpedo` (3 power, 100 dps, 14,000) in cells
that had been 1x1 armour: +47 % dealt and 5 fewer losses. The same cells with `IonCannon1x3` fail Gate 1
(demand 2,438 against 1,240 flow, 51 % coverage, `LowWeaponPowerTime` Critical) because those 12 guns
ask for 1,620 power between them.
* **Bay count saturates.** Four bays already fill the sortie queue: six bays cut launches 2,496 -> 2,295
and dealt 13.68 -> 9.14 M over the same 90 s. The 30 s hangar timer, not bay count, gates a flight.

Wings on the same hull against the same 28 opponents, damage per launch (v2): `Rocket Scout` 1,764,
`LLM Hammer Bomber` 1,771, `Vulcan Scout` 973, `LLM Wasp Interceptor` 840. The designed bomber is level
with the stock rocket wing; the designed interceptor loses to the stock two-gun `Vulcan Scout` on more
guns, so a third wing is not automatically a gain.

**Measured: the same carrier over 5 minutes, wings only (2026-11-29).** `LLM Kestrel CV2` held fixed,
four `Terran/Shuttle` wings as the only knob, the **ten stock carriers inside its own cost bracket**
(2,927 - 3,511 against the Kestrel's 3,153) plus `Sparta-Class carrier` (7,679) as the bracket edge,
**300 s** a flight instead of 90 s, 44 flights (`combat-data/arena-kestrel5.txt`,
`/mnt/fire/sdrun-kestrel5`, report `combat-data/kestrel5-report.md`):

| wing | W-L-D | ratio | our ships a flight | our wing share of dealt | their wing dealt |
|---|---|---|---|---|---|
| 2 guns + 3 lockers (`LLM Wasp Duo`) | 0-0-11 | **0.56** | 6.9 | 3 % | 0.19 M |
| 3 guns + 1 locker (`LLM Wasp Interceptor`) | 0-0-11 | 0.52 | 6.6 | 4 % | 0.36 M |
| same, `ShortRange` (`LLM Wasp Short`) | 0-0-11 | 0.45 | 7.1 | 3 % | 1.14 M |
| 5 x `RocketLauncher` (`LLM Hammer Bomber`) | 0-0-11 | 0.40 | 8.1 | 10 % | 1.43 M |

* **The magazine is the clock.** The Kestrel carries 490 ordnance and empties it at a median of 48 - 50 s;
  the stock light carriers carry 1,210 and finish a 300 s flight with 770 - 900 unspent. The Kestrel's guns
  land their last hit at 69 - 167 s, the stock carrier's at 290 - 291 s. The same fight that reads 0.81 at
  90 s reads 0.52 at 300 s, because at 90 s the magazine nearly covers the flight. `LowOrdnance` Minor on
  Gate 1 is this, priced at two thirds of a 5-minute flight with no gun firing.
* **A bay's sortie size outranks the bay count.** Four `Raider Bay` put 4 - 11 ships up a 300 s flight
  (1.0 - 2.8 a bay); one stock `FighterBay` puts 9 - 42 (mean 24.5), same 30 s timer, same pinned wing. Bay
  count (M45) and bay throughput (M48) are two different dials and only the second one is in the numbers.
* **Pinned on both sides, the wing is a defensive knob.** Our wing is 3 - 10 % of what we deal because we
  get ~7 ships airborne; the identical design on the stock bay is 5 - 31 % of what we take, and it is the
  gap between the best and worst arm (0.19 M against 1.43 M). The 3,100-range cannon wings keep the enemy
  wing quiet; the 12,000-range rocket wing arms it.
* **300 s still kills nothing** - 44 of 44 flights ended on the clock with both hulls alive (M43), and the
  bracket edge is a cliff: every light carrier is 0.35 - 1.03, `Sparta` at 2.4x the cost is 0.07 - 0.20.

**Measured: the ladder at 10 minutes (2026-11-29).** CV13/CV15/CV16 against the five stock light
carriers, 20 flights a round, wing pinned on both sides, `SECONDS_LIMIT=600`
(`/mnt/fire/sdrun-kestrel29`-`32`):

| ship | wing | W-D-L | dry | our end hull |
|---|---|---|---|---|
| CV13 | FA1P | 4-10-6 | 5 of 20 | 0.58 |
| CV15 | FA1P | 2-7-11 | 8 of 20 | 0.49 |
| CV16 | FA1P | 10-5-5 | 0 of 20 | 0.65 |
| CV16 | FA1 | 12-2-6 | 0 of 20 | 0.68 |

* **A 300 s cap hides losses.** CV16 against FA1P is 26-24-0 over 50 flights at 300 s and 26-5-19 over the
  same 50 at 600 s: the extra five minutes does not change the fight, it lets the kill land. Score rounds at
  600 s, and treat W-L as meaningful there (above ~5 minutes kills outnumber draws).
* **Kills are critical-module kills.** `SHIPDIED` lines in `game/blackbox.log` show hulls of 24-72 % at death,
  so the loss that ends at 24 % hull is a real death, not a stalemate; `ShipA.Modules` in the json is spawn
  data and carries no damage, so module loss has to come from the log.
* **`AwaitingOrders` in `Samples` is a 20 ms phase artefact.** `SampleAll()` runs before `ReissueOrders()` in
  the arena loop, and the AI log shows `AwaitingOrders` -> `AttackTarget` within 20 ms, every second. A ship
  is not parked because the samples say so. The real park is a dry magazine: CV15 runs dry at 90-120 s, then
  100 % of snapshots read awaiting (1 % before), its guns go silent for the rest of the flight, and nothing
  re-arms it - only the slow trickle, too slow to load a shot.
* **Seat beats design.** A is always the player empire, B always the enemy, and the same CV16 went 10-14 in A
  and 16-5 in B (FA1P, 50 flights). The ladder budgets one carrier against five, so compare designs
  seat-matched, never on the round total alone.

**Where the carrier line stands, and how to resume it.** This corpus is the current state of the line:
carrier `LLM Kestrel CV2` (3,153, `LightCarrier` hull, 490 ordnance, 4 `Raider Bay`, `Artillery`), the
wing as the only knob, 300 s a flight, the ten stock light carriers (2,927 - 3,511) as the bracket and
`Sparta-Class carrier` (7,679) as its edge. Best arm 0.56 (`LLM Wasp Duo`), no kills in 44 of 44. The open
cell is the **magazine** (knob 10, ordnance depth): 490 empties at a median of 48 - 50 s while the stock
1,210 never empties, so one ordnance-depth change on the same carrier, re-flown against the same eleven
opponents at 300 s, is the next measurement - and `Sparta` stays in it as the control that separates "a
bracket jump" from "a wing problem". Second in line is M46: fly the two cannon wings against stock
`Vulcan Scout` and `Rocket Scout` at 300 s to close the confound the Duo/Interceptor pair half-resolved.

To rebuild the run from scratch: Gate 1 the carrier and every wing (`cd UnitTests/bin/Debug/_runner &&
NOBUILD=1 bash run.sh check <spec>`, bare design names, Prototypes only), write `carrier|opponent|tag|wing`
lines, then `ROOT=/mnt/fire/sdrun-kestrel5 SECONDS_LIMIT=300 bash /home/danny/Code/stardrive-ship-lab/scripts/tools/fly-chunks.sh <spec>
12 4`. Keep chunks at 12 flights: 44 flights at 18,002 steps is 22.7 s wall on four installs, and sim cost
scales with the step count, so a 28-flight chunk at 300 s is 3.3x the 90 s chunk. The spec and the report
(`combat-data/arena-kestrel5.txt`, `combat-data/kestrel5-report.md`) live under `combat-data/`, which is
gitignored - only this skill file is versioned, so the numbers above are the durable copy. Read
`Carriers[] -> Hangars[] -> Launched[]` split by side (the harness pins the wing on **both** carriers, so
the same design flies for the enemy), and score the ratio, not W-L.

## 7c. Stations and boarding: the two jobs a manoeuvring hull cannot do

Moved to `references/operations/stations-boarding.md`. Read it only for a station, platform, troop or boarding build; a fighting-hull build does not need it loaded.
## 7d. Civilian and orbital hulls: freighter, colony, construction, station

Moved to `references/operations/civilian-orbital.md`. Read it only for a freighter, colony, construction or orbital build; their laws are area budgets and empire defaults, not exchanges.
## 7e. The support slot: the picker counts hulls, not production

Moved to `references/operations/support-slot.md`. Read it when a hull must qualify as a support ship.
## 8. Side branches - take them for a reason

* **Shields** convert production into **time**, not kills: 0.33–0.53 exchange, and the one design that
  took a champion to a 60 s draw. Take them to survive an approach, never instead of guns.
* **PD** is unproven as interception (M1/M9) and costs 0.10 exchange against guns. Take it when you
  expect missiles, count it unmeasured, and never as a substitute for armour.
* **Plasma** is the damage-per-cell champion and the only weapon that reaches its band inside an attack
  run (median 442 units at the pass). Needs a fast hull and `AttackRuns`, and dies to anything longer.
* **Broadside is the standoff platform.** Six `LRMmk1` under `BroadsideLeft` scored **0.92** against the
  missile boat where 9,100 gun ships score 0.17, and 0.53 against the gun boat, median range
  8,200–10,300. Watch `ordMax`.

## 9. The testing procedure

Three gates, cheapest first. A design may not skip a gate and a claim may not skip a
replicate. And a knob may not be turned until the previous run has been read at flight level
(9.2b): the scoreboard says *that* it lost, never *why*.

```
# 1. does it even load, and what does the shipyard say?
cd /mnt/fire/StarDrive/UnitTests/bin/Debug/_runner
printf 'My Ship\n' > /tmp/spec.txt            # check spec = bare design names, one per line
NOBUILD=1 bash run.sh check /tmp/spec.txt
```

Read the tags: `DESIGN|name|...|completion=..|weapons=..|powerStore=..|gunRange=..`, then `ISSUE|`
lines (fix anything `Major`/`Critical`), then `REACH|` (`NEVER-IN-RANGE` means the hull is too slow for
its shortest gun). A design with completion >= 75, no Critical issue and a reachable gun is legal.

```
# 2. fly it. spec = design|opponent|tag, one per line; FILE NAME is the log name
printf 'My Ship|b2c5|t\nMy Ship|b3c6|t\nMy Ship|TL Missile t810|t\n' > /tmp/mx1.txt
NOBUILD=1 STARDRIVE_COMBAT_SECONDS=60 bash run.sh arena /tmp/mx1.txt

# 3. read the result
python3 /home/danny/Code/stardrive-ship-lab/scripts/tools/rangecheck.py /mnt/fire/StarDrive/combat-data/arena-<stamp>.json
```

### 9.1 Gate 1 - the shipyard (no flight, no risk)

```
cd /mnt/fire/StarDrive/UnitTests/bin/Debug/_runner
printf 'My Ship\n' > /tmp/spec.txt            # check spec = bare design names, one per line
NOBUILD=1 bash run.sh check /tmp/spec.txt
```

| tag | fields to read | pass |
|---|---|---|
| `DESIGN` | `completion=`, `weapons=`, `powerStore=`, `recharge=`, `consumed=`, `weaponTime=`, `stl=`, `mass=`, `gunRange=` | `completion >= 75`, `gunRange > 0`, `weapons >= 1` |
| `POWER` | `flow=`, `demand=`, `coverage=` (`SHORT` when under 100 %) | `coverage >= 75` |
| `ISSUE` | issue name and severity | no `Major`, no `Critical` |
| `REACH` | `gap=`, `close=` | no `NEVER-IN-RANGE`; `close` inside the cap |

Read the fields as diagnoses, not scores:

* `weapons=0` on a fighting ship is a **fail** even though the yard accepts it: it loaded, it has no
  gun that can shoot a hull (§6). This is exactly how the Vulcan/PD-laser build passed and then dealt 0.
* `POWER|flow=518|demand=770|coverage=67%|SHORT` is the budget itself: the plants carry 67 % of
  everything the modules and guns ask for at once (idle draw plus every weapon at its average rate).
  This is the check a module swap trips — a bigger draw without a bigger plant — and the yard reports
  it as `PowerBudget`: `Minor` at 75-99 %, `Major` at 50-75 %, `Critical` under 50 %. `NegativeRecharge`
  still owns the worse case where the plants cannot even run the ship at rest, and `PowerBudget` stays
  quiet there rather than repeating it.
* `consumed` is the same shortfall in power a second (`flow - demand`), so a non-negative `consumed`
  always pairs with `SHORT`.
* `stl` against the plan: a 4,500-range gun on a 10,300-unit start needs roughly 900+ to close 5,000
  units inside a 60 s flight. `REACH|gap=4500|close=5.0s` is the same statement with the arithmetic done.

### 9.2 Gate 2 - one flight (does it spawn, does it shoot)

```
printf 'My Ship|b2c5|g2\n' > /tmp/g2.txt
NOBUILD=1 STARDRIVE_COMBAT_SECONDS=60 bash run.sh arena /tmp/g2.txt
```

Pass on three things read from `arena-<stamp>.json`: the flight exists (no `SPAWN-FAILED`),
`hitCount > 0`, and `dealt > 0`. **`hitCount == 0` with both ships alive is broken acquisition, not a
draw** — drop the flight and check the conduit spine and the power budget before flying again. Roughly
3 % of unvetted flights fail this way.

A clean gate is not a firing gun. `LLM S Heavy` passed gate 1 with four `LaserTurretHeavy`, 6,400 store, 1,270 flow, `gunRange 4500` and no Critical - and fired **0 shots in six flights**, while `LLM S Lamp` with nine 2x2 turrets in the same 108 cells fired 42-44. Read `Shots` per weapon out of the duel json, filtered by `Attacker`; `HitCount` is not that test, because it also counts the opponent's ticks (M30).

Settled across the whole corpus instead: the fire check is a **range** check first (M33). 0 of 543 flight-sides that never closed inside their own `BaseRange` fired, against 10,202 of 10,254 that did - so a silent gun is innocent until the fight is inside its range, and print the closest approach beside every shot count. The one node that stays silent *inside* range is `DisruptorTurret2x2` (M34), which is where the real never-fire hunt belongs.

### 9.2b Read the flights before you turn a knob (the mechanism rule)

**No new design until the failing flights have a named mechanism and a number.** `L`, dealt/taken
and W/L are compatible with a dozen different knobs, so a knob chosen from the ratio is a guess
with a log attached. The Kestrel carrier is the worked example: the aggregate said "CV7 beats
mk1-a 3.3, loses to mk2-a 0.64", which on its own could be hull, armour, range, guns or tech.
The flight-level read said our 12 `MicroTorpedo` mounts were dead at t=132 s with **344 of 1,250
ordnance unspent** and the ship sitting in `Awaiting orders` while the enemy fired to t=290 s -
that is an uptime/protection knob, not a damage knob. Every build flown from the ratio before
that read (`CV10`, the locker consolidation) fed a gun line that was already dead.

Required reads, per flight, out of `duel-*.json` (not the arena index row):

1. **Geometry first.** Distance at t=0, t=20 and the last sample. If it is the same number all
   flight, the stance is parked: only weapons whose `Range` exceeds it are in the fight, and
   turrets/flak below it are cargo. Read each side's `Range` from `game/Content/Weapons/**` and
   each mount's `FieldOfFire` / `OrdinanceCapacity` from `game/Content/ShipModules/**`.
2. **Uptime per weapon.** `Shots`, `Absorbed`, `FirstHitTime`, `LastHitTime`. A weapon whose last
   hit is far before the fight ends has stopped, and there are only three reasons: out of ordnance,
   mounts destroyed, or out of range.
3. **Who stopped shooting first, and with what left.** `Samples[].A.Ordnance` / `B.Ordnance` at the
   last shot and at the end. Guns alive + ordnance left + `Awaiting orders` = the gun line died;
   ordnance near 0 = the magazine died. Those two point at different knobs.
4. **What killed the mounts.** `Modules[]` filtered by `Victim`, showing `Module`, `Deaths` and
   `Raw`. Locker/`Storage` deaths are ammo loss as well as hp, so they count twice.
5. **The enemy's real battery.** `DamageAmount`, `Range`, `FireDelay`, `OrdinanceRequiredToFire`
   from its weapon xml; delivered damage per shot = `Absorbed / Shots`, per mount = `Shots / mounts`.
   That is the number the knob has to beat, and it is usually not the one the strength score shows.
6. **The wing, when the hull has bays.** `Carriers[] -> Hangars[] -> Launched[]` gives `Launches`,
   `DamageDealt`, `DamageTaken`, `HitsDealt` per launched design, per side. Divide by launches:
   damage dealt and taken **per launch** and the taken/dealt ratio are the wing's own scoreboard, and
   they are invisible in the pair totals because launched ships are labelled `A:<design>`. Compare
   our per-launch number with the enemy wing's in the same flight. `Launches = 0` (or an empty
   `Carriers`) is a finding too: the bays never opened, which points at sensor range and stance, not
   at the fighter. A wing that out-damages the other side's wing is a candidate explanation for a win
   even when the carrier's own battery is unchanged - check this before crediting a hull knob.

```
# one line per flight: what fired, when it stopped, what was left, what died on our side
# ROOT = the run root you just flew. Do not glob all of /mnt/fire/sdrun-*: it reads every
# run ever flown and takes minutes. DESIGN is optional, to keep one build in the listing.
ROOT=/mnt/fire/sdrun-<run> python3 - <<'EOF'
import json,glob,os
for f in sorted(glob.glob(os.environ['ROOT']+'/inst*/combat-data/duel-*.json')):
    d=json.load(open(f)); a=d['AttackerDesign']; b=d['DefenderDesign']
    want=os.environ.get('DESIGN')
    if want and want not in a+b: continue
    our=[(w['Weapon'],w['Shots'],round(w['Absorbed']/1e3),round(w['LastHitTime'],1))
         for w in d['Weapons'] if w['Attacker'][0]=='A']
    # victim is the SIDE, so launched fighters' mounts appear here too: print names, not a sum
    dead={m['Module']:m['Deaths'] for m in d['Modules']
          if m['Victim'][0]=='A' and m['ModuleType'] in ('Turret','MissileLauncher') and m['Deaths']}
    s=d['Samples']
    print(f"{a} vs {b} {d['EndReason']:18s} {s[-1]['Time']:5.0f}s dist={s[-1]['Distance']:6.0f} "
          f"ord_end={s[-1]['A'].get('Ordnance')} dead={dead} {our}")
EOF
```

| mechanism the read shows | knob family it points at | knob it does *not* justify |
|---|---|---|
| last hit early, ordnance 0, mounts alive | store (lockers) or fewer/larger mounts: the burst is too short | more dps |
| mounts destroyed with ordnance unspent, `Awaiting orders` | protection: armour, facing, spread, duplicates of the mount | store |
| 0 shots, never inside own `BaseRange` | geometry: speed, stance, range band | guns |
| many shots, low `Absorbed` per shot | their defence or the wrong damage type (shield vs armour) | rate of fire |
| we stop at ~170 s and they fire to ~290 s | their magazine/uptime is longer than ours: buy a longer burst or kill their tubes | hull hp |
| our wing deals less per launch than theirs, or dies faster than it kills | wing airframe: `hangarShipUID` / 4th spec field - guns, armour, stance, cell count (§7b) | carrier hull or its main battery |
| wing `Launches = 0`, or launches start late | launch geometry: sensor range and stance (the 7,500 floor), then bay count | fighter dps |
| bays fill but `Launched[].Launches` is capped by the 30 s hangar timer | launch cadence: bay count is saturated, spend the cells on the carrier | wing gun count |

The rule is not "analyse more". It is: write the mechanism down in one sentence with the two
numbers that prove it (here: *12/12 torpedo mounts dead by t=132 s, 344 ordnance left*), then
name the knob from the table. If the sentence needs "probably", the read was not done.

### 9.3 Gate 3 - the ablation pair (this is the actual experiment)

One flight tells you the ship works. Only a pair tells you *why*.

* Two spec files, named after the knob, never after the ship: `/tmp/m10-lh.txt`, `/tmp/m10-rep.txt`.
* Same hull, same cells, same stance, same plants. The knob is the only difference — write it down
  before you fly, or you will rationalise afterwards.
* **Both seats.** List your ship first in one spec and second in the other. Fight against `b2c5` twice,
  `b3c6` twice, and pool nothing across seats without saying so.

```
printf 'LLM Intcept LH|b2c5|m10a\nLLM Intcept LH|b2c5|m10b\nb2c5|LLM Intcept LH|m10c\n' > /tmp/m10-lh.txt
NOBUILD=1 STARDRIVE_COMBAT_SECONDS=60 bash run.sh arena /tmp/m10-lh.txt
```

### 9.4 Reading the flight

The module stream is the damage map, and it costs one grep: `grep MODULEDIED blackbox.log` gives one line per module lost at the grid cell it held, so the lane a volley opened shows up as geometry rather than as a hull percentage. Ship names contain spaces and some module UIDs do too (`Fusion Reactor`), so split on the ` type=` marker rather than on whitespace.


| question | file | how |
|---|---|---|
| who won, dealt, taken, cost, hitCount | `arena-<stamp>.json` | one row per flight; `winner` is `"A:<design>"`, not `"A"` |
| who shot whom, with what | `-hits.csv` | sum `raw` grouped by `attacker`+`weapon`; there is no `damage` column |
| did it get in range, and for how long | `-samples.csv` | closest approach and time inside `gunRange`; there is no `distance` in the hits csv |
| how long it lived | `-samples.csv` | the last `time` value. **`duration` in the index is the arena clock, not the fight** |
| what range the stance was asking for | `-samples.csv` | `a_desiredRange` beside `distance` - §5's formula, measured live |
| whether its guns ever drew power | `-hits.csv` | zero rows for a weapon that the yard counted as `weapons=1` |

```
# damage by weapon, for one flight  (hits: $3 attacker, $4 weapon, $11 raw)
awk -F, 'NR>1{raw[$3" "$4]+=$11} END{for(k in raw) print raw[k], k}' \
  duel-m10a-0-<stamp>-hits.csv | sort -rn | head

# closest approach and last tick  (samples: $1 time, $2 distance)
awk -F, 'NR>1{if(min==""||$2<min)min=$2; t=$1} END{print "min range",min,"last tick",t}' \
  duel-m10a-0-<stamp>-samples.csv
```

Then `L = taken / dealt`, per flight, and the **median over n** — not the mean, because one flight where
the ship never engaged divides by zero and drags everything.

### 9.5 What counts as a result

| evidence | what you may say |
|---|---|
| 1 flight, one seat | nothing in the matrix. It is a log line |
| 2 flights, both seats | a signal. Write it as OPEN with the observation attached |
| 3+ flights, both seats, one knob | MEASURED. `|ΔL| >= 0.11` (the seat floor) or it did not happen |
| a fight that hit the cap | **censored** — the exchange is an average over a fight that did not finish. Re-fly at the default 240 s before recording it |
| a design killed under 10 s | a survival result, not an exchange result. Quote the seconds and the damage taken |

**When the hulls are not matched, score the exchange, not `W-D-L`.** A bench that pairs a 48-cell
corvette with a 144-cell frigate cannot be won, so the win column is a coin flip; the number that moves
is `dealt / taken` from `DamageByWeaponAndDefence` (summed per attacker weapon x victim defence). Read
hp % beside it, because damage without a kill is the normal case against a repair drone - a 550k/64k
(8.55x) flight still lost two of six when the drone recycled 234k. Use `W-D-L` only inside a matched
band and the exchange across a ladder. (proved on STSA, unconfirmed on vanilla)

Exploration runs at `STARDRIVE_COMBAT_SECONDS=60`; the cap is 240 s when the variable is unset, and every
fight here ends early anyway because something dies.

### 9.6 The test battery

| ship | what it tests |
|---|---|
| `SC Stance HoldPosition` | a stationary 4-gun target: does the design hit at all |
| `b2c5` | the 9,100-range kinetic brawler, 312 production: the mirror |
| `TL Missile t810` | missiles, 312 production, reach 810 |
| `b3c6` | 18,000-range standoff, 726 production: the wall. A frigate cannot beat it — expect 0 damage |

If a new design cannot beat `b2c5`, it is not a brawler. If it deals 0 to `b3c6`, that is normal.

### 9.7 When a doctrine fails, blame in this order

1. **Geometry** — read the closest approach in the samples csv before touching the hull. The
   interceptor's problem was 5,705 against 788, not mass or guns.
2. **Fire** — did the guns shoot? `weapons=0`, `LowWeaponPowerTime` and a low `raw` sum mean the power
   or the ammo, not the aim.
3. **Defence** — was the wall facing the enemy, or did the stance turn it away?
4. **Mass** — only then. Speed is cheap; carrying guns and protection at the same time is not.

### 9.8 Stance champions, by module signature, effectiveness and survival

Effectiveness is dealt/taken; survival is fights won out of fights flown (1–2 runs per cell, so treat
survival as a signal, not a rate).

| stance | champion | module signature | vs b2c5 (9,100 guns) | vs b3c6 (18,000 missiles) |
|---|---|---|---|---|
| BroadsideLeft | `LLM Broadside LRM` | LRMmk1 x24c, Shield_1KW x16c, FrigateEngine x4c, Cockpit x1c, Fusion Reactor x12c, PowerConduit x19c, SteelArmorSmall x32c | 0.53 (0/2) | 0.92 (0/2) |
| BroadsideLeft | `LLM Shield 5R` | ArmoredTurret x24c, FrigateEngine x4c, Cockpit x1c, Fusion Reactor x20c, Shield_1KW x20c, PowerConduit x10c, SteelArmorSmall x29c | 0.76 (1/2) | 0.17 (0/2) |
| BroadsideRight | `LLM Shield 5R BR` | as Shield 5R | 0.64 (2/2) | not flown |
| OrbitLeft | `LLM LRM Orbit` | as Broadside LRM | 0.45 (0/2) | 0.39 (0/2) |
| OrbitLeft | `LLM Shield 5R OL` | as Shield 5R | 0.35 (0/2) | not flown |
| BroadsideLeft | `LLM Armour R5` | ArmoredTurret x24c, FrigateEngine x4c, Cockpit x1c, Fusion Reactor x20c, PowerConduit x11c, SteelArmorSmall x48c | 0.36 (0/2) | 0.00 (0/2) |
| AttackRuns | `LLM Intcept PD` | CombatEngine_2x1 x20c, SteelArmorSmall x28c, Fusion Reactor x8c, Cockpit x1c, PowerConduit x27c, AF_Repeater x16c, PlasmaThrower x8c | 0.03 (0/2) | 0.00 (0/2) |
| ShortRange | `LLM Intcept PD SR` | as Intcept PD | 0.03 (0/2) | 0.01 (0/2) |
| AttackRuns | `LLM Intcept Shield` | Intcept PD + Shield_1KW x8c | 0.08 (0/2) | 0.18 (0/2) |

The standoff LRM broadside is the only design that out-trades the missile boat (0.92); the shielded gun
broadside is the best all-rounder (0.76 / 0.17); orbit and chasers lose everywhere. Survival is 0 in
almost every cell — these fights are won on exchange, not on living.

## 10. Hull ladder: one tech band is one hull class

Hull tech costs, with the root-cumulative **reach** that actually decides legality: Hunter 0
(`Corvettes` 200, free for Humans), Gunboat and Heavy Gunboat 480 (`FrigateConstruction`, reach 480),
LightCruiser 1,200 (`Cruisers`, reach **1,680**), Battleship 3,500 (`Battleships`,
reach 5,180), Dreadnought (`Titans`, reach 11,680). Each rung is a wall a smaller hull cannot build around: **frigates lose 0/9
against light cruisers**, dead in 11 s; **light cruisers lose 0/12 against battleships**, dead in 15 s
while taking 54,525–88,516. Do not spend a build on the smaller hull and hope.

## 10b. One skill, one resource directory per mod

This file is the **skill**. It is read for every ship task, mod or not: the laws, the procedure, the
routing below, and the vanilla/Human content all live here. There is no vanilla skill and there must
not be one - vanilla is this file's default content line, and a second skill over it would duplicate
these tables and then disagree with them. `Mods/` holds only `ExampleMod` in the pristine
checkout, so vanilla is what you get when no mod folder is installed.

A mod's numbers are **not** a skill and not a clone of this file. They are a **resource directory** -
one per mod, read when the brief names that mod, bundled beside this one so it travels with it. The
layout is fixed by `references/mods/SCHEMA.md`:

    /home/danny/Code/stardrive-ship-lab/skill/references/mods/<mod>/
        00-index.md               the only entry point: flags, divergences, inventory, races, file map
        ladder.md                 rungs, prices, cost/hp dials, plate, the built line
        clusters/<id>-<slug>.md    one per tech cluster
        notes.md                  loading, dataset caveats, dead content, gaps

A resource file carries no frontmatter, no description and no procedure. It is data - hulls, module
numbers, tech prices and gates, race defaults, the `Globals.yaml` flags that say which vanilla sets
the mod inherits, and the command that printed each table. It never says how to build, because how to
build is here. That is what makes the pair safe: a number can be wrong, and cannot disagree about a
law.

The dependency runs one way. **This file is loaded first and routes to the index**; a mod's directory
is never an entry point and no file in it is loaded on its own. So nothing has to be cross-referenced
between two files that can each be edited, a renumbering here breaks nothing there, and a stale number
shows up as a wrong number - visible, falsifiable - rather than as a missing section or a dead `§N`.
Every file opens with the same header block naming mod, kind, id and scope, plus one line saying the
method is here, so a file read alone recovers in one sentence instead of inventing a method.

What a resource file can never hold: a rule about the executable, a procedure, a restated vanilla
table. What it always holds: the mod's own numbers, and the flags that decide which of this file's
tables still apply to it.

| this file holds (law, or vanilla data) | the mod's files hold (that mod's data) |
|---|---|
| the four pre-combat killers (§1) and the `.design` format (§2) | hulls, their cells, and the tech that unlocks each |
| power store before flow (§3.2), the stance range formula (§5), PD's one job (§6) | module UIDs: cells, dps, range, arc, mass, power |
| the fire check and the never-fire read (§9.1, §9.2) | the tech tree: prices, reach, switches, and the race gate |
| `taken/dealt`, both seats, `n >= 3` (§0.1, §9.3) | dead modules, role flags, ship styles, race defaults |
| the report shape (§0.1) and the matrix protocol (§11) | the mod's roster, archetypes and role coverage |
| one name prefix for LLM-made designs | that prefix, and any tag the mod already uses |

### Which mod is loaded - checked at the start of every call

The mod is the folder under `<game>/Mods/`, and the game names it in that folder's `Globals.yaml` under
`Globals: Mod:`. **Check it every time, before you read a number.** The same game directory can gain,
lose or swap its mod between sessions, and nothing in this file remembers which one was loaded last,
so a remembered answer is not an answer:

```bash
g=/mnt/fire/StarDrive/game          # or <install>/game for a modded install
ls "$g/Mods"                        # ExampleMod alone = vanilla
for f in "$g"/Mods/*/Globals.yaml; do
  echo "-- $(basename "$(dirname "$f")")"
  grep -A9 '^  Mod:' "$f" | grep -E 'Name:|UseVanilla(Ships|Techs):'
done
grep -i '^ActiveMod' ~/.config/StarDrive/StarDrive.user.config 2>/dev/null   # what the game loaded last
```

`GlobalStats.SaveActiveMod` writes that config line as `ActiveMod: Mods/<folder>/`, and an empty value
is vanilla. The folder name is the slug a mod's directory uses, `Mod: Name:` is what the report should
quote, and the `UseVanilla*` lines are the flags whose consequences fill the index's `## Flags` table.

- **`ExampleMod` only, or an empty `ActiveMod` -> vanilla.** This file is the whole answer; there is no
  directory to route to and nothing to look up.
- **A real folder -> that mod's `00-index.md`**, then the one cluster file or `ladder.md` the brief
  needs. Folder present and directory absent -> write the directory first (below); never build from
  grep.
- **`ActiveMod` names a different folder than the one you are reading -> two installs.** Say which game
  directory the design was built and flown in; built here and scored there is not a measurement.

Quote the check's output in the report - the folder, the mod name, the flags - so a wrong mod shows up
in the first line of the session instead of in a number three sections later.

### What goes in the files, and what stays here

The test is not where the flight happened, and not whether a sentence would survive deleting the
mod's folder - both ask the author to imagine a universe they never loaded. The test is **what kind
of statement it is**:

1. **A rule about the executable -> here.** Just because a mod flight found it does not make it the
   mod's. Store before flow, the aim formula, PD cannot shoot ships, the seat bias, the `.design`
   parser, the scoring rules: all of it is code and all of it belongs here, in the run that found it.
   If only a mod flight has tested it, say so on the line - `proved on STSA, unconfirmed on vanilla` -
   but the law goes here, not below a mod's footer where the next session will not look.
2. **A number, UID, price, gate, flag or roster of that mod -> its directory**, in the file the
   schema assigns it, with the command that printed it. Never here. One home, or the two diverge and
   neither is the truth.
3. **Something the mod inherits from vanilla unchanged -> neither.** It is already above; the index
   carries one line naming the flag that makes it so, and a consequence, not a copy.

A flag is per system, not per mod. STSA replaces ships and techs and inherits modules, weapons,
buildings and races, so a plain vanilla UID is valid there and its cells, dps, mass and cost are this
file's, while every vanilla `reach` is wrong because the unlocking tech is STSA's. Name the flag;
never write "vanilla applies".

The recurring failure is the same one in both directions: a law learned on a mod gets filed in the
mod's files because that is where the log is, and a vanilla table gets copied into them because it was
open at the time. Rule 1 and rule 3 are the two cures.

### A mod with no resources yet

Do not improvise a build order by grepping the mod's folder mid-flight, and do not clone this file
with the numbers swapped - that is the second skill again, and it drifts within a month. Write the
directory, in this order:

1. **`Globals.yaml` first.** Its `UseVanilla*` flags decide which of this file's tables still apply.
   Write them in the index before anything else, with the consequence of each.
2. **Print, do not type.** Scan the mod's content: hulls and cells, the module map, the tech tree
   with prices and parents, the race gates and defaults. One command under each table, so the next
   content update shows what moved.
3. **Write the divergences as a list**, not a narrative: each line is a thing this mod does
   differently from the vanilla line above. A mod with no divergences needs no directory.
4. **Fly one rung for real** before trusting a number. A scan is a reading, not a measurement.
5. **Add the index path to the file map at the top of this file**, so the next session finds it
   without grepping the disk.

One directory per mod, named after the mod: `00-index.md`, `ladder.md`, `clusters/<id>-<slug>.md`,
`notes.md`, nothing deeper. Split by **cluster** - the module catalogue a design is built from - and
by nothing else: the clusters are few and every one is listed in the index, while per-race or
per-rung files turn routing into a search. The index is the only entry point, so this file cites the
index and the reader makes one hop. First resource directory: `references/mods/stsa/` - Star Trek:
Shattered Alliance, 11 cluster files, rebuilt from `~/Code/STSA-Ship` (deprecated repo; knowledge/scripts migrated into this skill's `references/mods/stsa/records/` and `scripts/stsa/`) and flown there. The counts
stay in that directory, not here.

The **vanilla** counterpart is a strategy register, not a resource directory:
`references/strategies/` (inside this package) holds `SCHEMA.md` plus one file per design strategy. A strategy names a
primary, a secondary and a tertiary cluster, the cell ratio it spends, the reason, its ships and the
research plan; `E1.md` in the same directory is the current field record. Read it before authoring a
vanilla line, because the **ship set is the research order**: `UseShipTechProgression` sorts the
researchable designs by their locked bill, so the cheapest installed design is the one the picker
buys first, and a design two hull techs out is filtered out of the picker entirely. Install order and
bill order are the plan; a strategy file that contradicts them is the file that is wrong.

`references/movement/` is the third register, same shape (`SCHEMA.md` plus one file per mechanism,
`m<N>-<slug>.md`): how the engine moves the hull, read out of the checkout and quoted with its
lines. First file `m1-warp-end.md` - a warp step is clipped where it crosses a gravity well entry or
its own exit circle, whichever comes first, and the well's clip inhibits warp for a second; the
fleet only jumps when hulls holding 95 % of its surface report ready. Read it before building
a hull for a job that has to arrive. Read `m4-damage-map.md` before a placement/armour pass: it
defines the damage-map instrument (hits CSV or `MODULEDIED` by cell), the one-knob placement loop,
and the measured-row record (self-updated per §11: one knob, N>=3 to promote, no deaths => no map).
Its Review contract is by exception, never by calendar: promote only when the claim's evidence
boxes are all ticked, reopen a claim in the same session when a flight contradicts it, and mark
claims `needs re-measure` when a dependency (build, content stats, hull, instrument) changes.
Do not schedule periodic reviews or refresh a "last reviewed" date to prove freshness.

`references/fleet/` is the fourth register, same shape (`SCHEMA.md` plus one file per mechanism,
`f<N>-<slug>.md`): how a group of hulls is requisitioned into a fleet, sorted into flanks, placed in
a formation, stamped with a stance and ordered to move. First file `f1-scenarios.md` - a `defend=`
pool is turned into a fleet by the AI's own requisition, `SortIntoFlanks` puts every hull against the
fleet means (defence first, then range, then a coin flip for the side), and
`SetAIDefaultTactics` overwrites the screen and centre while leaving left, right and rear on the
design's `DefaultCombatState`. The hull itself is this file's job and is authored in the ship lab
(`~/Code/stardrive-ship-lab`; designs in `game/Content/ShipDesigns/Prototypes/LLM*.design`,
published on `ships.html`) - the fleet file only says which flank those numbers will land it in.
Read it before designing a hull for a flank: a design does not pick its flank, and its stance only
survives on the flanks the fleet does not write.

#### Resource files - the index (metadata only; the detail lives in the files)

`references/` is the detail this file routes to. This section is its index: one row per register saying
**what lives there, when to read it, and the shape of its files** - so a session decides which file to
open without reading any of them, and most of this file's tables can move into the files later without
re-routing anyone. The first slim-pass (2026-12-10) moved the knobs table, tech-cluster block, §7c/§7d bodies, training logic and the learning matrix into `references/meta/` and `references/operations/` - this file keeps a stub at each §-address so references still resolve. The rules that make the split safe already exist and do not
change: this file is loaded first and is the only entry point; a resource file carries no procedure
and no executable law, only numbers, gates, code lines or a measured record; a file is never loaded
on its own - this file (or its register `SCHEMA.md`) names it.

| register | read it when | holds (shape) |
|---|---|---|
| `references/mods/<mod>/` | §10b checked a real mod folder - every build in that mod | the mod's own numbers only: `00-index.md` (flags, divergences, inventory, file map - the only entry point), `ladder.md`, `clusters/<id>-<slug>.md` (one per tech cluster), `tech-strategies.md`, `notes.md`, optional `records/<slug>.md` (migrated evidence/line plans/rig notes, kind `records` per SCHEMA); schema `SCHEMA.md`. Vanilla numbers a mod inherits are **not** copied here - the index names the flag. Scriptable/crawl helpers for a mod live in `scripts/<mod>/` (e.g. `scripts/stsa/`), not in `references/`. |
| `references/strategies/` | authoring a vanilla line, or pricing a research order | one design strategy per file (`s<N>-<slug>.md`: `s1-kinetic-wall.md`, `s2-ordnance-standoff.md`, `s3-beam-gunline.md`): primary/secondary/tertiary cluster, cell-ratio bands, ships, the bought-in research order; plus `E1.md` (field record) and `tech-strategies.md` (T1-T10); schema `SCHEMA.md` |
| `references/movement/` | a hull has to arrive, warp, sit out a well, or hold a stance range | one engine mechanism per file (`m<N>-<slug>.md`: `m1-warp-end.md`, `m2-planet-inhibition.md`, `m3-warp-power.md`, `m4-damage-map.md`, `m5-combat-stance.md`): `engine`/`trigger`/`design`/`evidence` (file:line) /`open`; schema `SCHEMA.md` |
| `references/fleet/` | designing for a flank, a screen, the command ship, or a fleet fight | one grouping mechanism per file (`f<N>-<slug>.md`): sort, place, stamp, move - quoted with lines and flights; schema `SCHEMA.md` |
| `references/evolution/` | running or reading a breeding/era sweep, or pricing a tech line by research order | archetypes (`ARCHETYPES.md`), field (`FIELD.md`), findings (`FINDINGS.md`), kinetic walk (`KINETIC-WALK.md`), stances (`STANCES.md`), techlines (`TECHLINES.md`) (one walk per axis) + their JSON ledgers (`archetypes.json`, `techlines.json`, `ledger.json`, `lessons.json`, `production.json`, `gauntlet.json`, `field.json`, `b1-b4/*.json`); no schema file yet - the `.md` files carry their own tables |
| `references/meta/` | setting a knob, pricing research, updating claims at end of a run | `knobs.md` (dial -> instrument metadata), `tech-clusters.md` (ten clusters + research walk + gates), `evidence.md` (the learning matrix: claims, tiers, noise floor, ablation protocol), `training-logic.md` (§12 corpus rules), `chronicle.md` (Tier-0 one-page state), `audit.md` (two-pass audit register+log), `attempt-index.md` (what changed and why), `lockbox.md` (G6 champions, excluded from tuning), `runs/<date>-<slug>.ledger.md` (four-phase run ledgers) |
| `references/operations/` | building a station, boarding ship, freighter, colony, construction or orbital hull | `stations-boarding.md` (§7c), `civilian-orbital.md` (§7d), `support-slot.md` (§7e) - job-specific bodies, not loaded for a fighting-hull build |
| `references/nn/` | fitting or querying the design-duel graph (one node per prototype, edges per ordered matchup) | `RESEARCH-PLAN.md` (what the graph is for, flight budget) and `SCHEMA.md` (per-design/pool/lineage JSON shape - the contract for anything written there) |
| `references/BOMBER-SCENARIOS.md`, `ANALYSIS-PROMPT.md`, `fleet-lab-README.md`, `kestrel-report.md` | bomber/planetary-attack builds, analysis prompt runs, fleet-lab harness use, kestrel carrier verdicts | standalone top-level references (no owning folder yet) - named here so the "only entry point" contract covers them; `BOMBER-SCENARIOS.md` is the bomber mechanism/procedure record (large) |

Two registers arrived from the fire checkout wholesale rather than by moving a table out of this file:
`evolution/` and `nn/` never had a home here before, so their rows are pointers, not split records. The
`combat-data/` trees they came from are now symlinks to these copies, so the old paths still resolve and
there is exactly one living copy of each file.

How to use the index: **pick the register by the question, then open the one file it names.** A hull,
module or tech *number* in a mod -> that mod's `00-index.md`, then its cluster or `ladder.md`. *Which*
research buys the line, and in what order -> `references/strategies/`. *Will it get there / hold*
*range* -> `references/movement/`. *Which flank will the fleet put it on* -> `references/fleet/`.
Each register's `SCHEMA.md` is the contract for new files in it (shape, naming, required sections,
what a file may never hold) - read the schema when writing a file, not when reading one.

**The move, as executed 2026-12-10.** When a table or result in §1-§10 becomes a resource file,
it moves only if it fits one register's existing shape - a mod's numbers to `references/mods/<mod>/`
under its flag, a vanilla strategy's ratios and bills to `references/strategies/`, an engine mechanism
to `references/movement/` or `references/fleet/` with its `file:line`s - and the row above is updated
in the same edit, so this index always says where the living copy is. Laws, the procedure (§9), the
report shape (§0.1) and the routing itself never move: they are what makes a resource file safe to
read alone. A moved table leaves a one-line pointer here, never a second copy.


### The roster: a line as research-cost groups

A line is read as research-cost groups, not as a list of ships, because that is the ladder a player
actually pays for. Group by the design's own tech closure (the cheapest-parent chain of every module
tech it mounts, free and secret nodes at 0), price the hull's chain in a separate column, and sort.

```
group           ships  new mod  new hull  new all  designs
G10 KVORT           2        0      1600     1600  LLM-K'vort mk1 [FF], LLM-Plasma Bird mk1 [PC]
G10b ANVIL          1     5560         0     5560  LLM-D7 Anvil mk1 [CA]
```

- **`new mod` / `new hull` / `new all` are marginals, not keys**: the nodes that appear in no earlier
  group. They add up to the line total, and they are what the ladder pays at that step - quote them,
  never the group's own key.
- **`dead-end`** is the part of the marginal no later group needs: research bought for this step's
  ships alone. A wide dead-end cannot be split by an intermediate, because that branch leads nowhere.
- **A label is permanent.** `G0`, `G0b`, `G1`...; an inserted group takes the label it follows plus a
  letter, and nothing above it is renumbered.
- **A step is cuttable only where no later design mounts the node.** Cutting a node a later design
  still needs does not remove it from the line - it moves it forward and raises the next group, which
  is the one thing the report must not do. To break a wide step, add an intermediate on a hull already
  unlocked: it buys part of the next marginal, and the next marginal falls by exactly that amount.
- **`W-D-L` comes from the flight logs**, scored on the last sample's hull fraction (`HealthPercent`),
  with a margin inside +-5 % called a draw. A group with no flight on disk prints `unflown`.

The tool is the mod's own: `scripts/stsa/line-groups.py` (the table) and `scripts/stsa/aar.py` (the same groups for
the flown subset, plus per-opponent detail) in `~/Code/STSA-Ship` (deprecated; migrated records under `skill/references/mods/stsa/records/`). Keep the labels stable - they are
what lets a review say "G13 costs 10,480" and be understood next month.

## 11. The self-update - what you do at the end of every run

This file is not maintained by hand. The operator (you) updates it after every run, **before** the
result is reported. The update is part of the run, not an optional tidy-up.

1. **Every claim that was flown becomes a matrix row in `references/meta/evidence.md`**, or an existing row gains an `n`. A result that exists only in the chat did not happen. (The matrix lived below the footer in this file until the 2026-12-10 slim-pass; that stub now points at the file.)
2. **Anything that cleared the noise floor is promoted** into the step it belongs to, as one sentence
   with its `(M#)`; the row's status becomes `frozen -> §N`. The row stays in the table forever.
3. **Anything that failed to replicate stays OPEN** with the observation attached. Do not delete a
   failed probe - the next run needs to know it was tried and what it looked like.
4. **Recompute the header percentage** from the table at the top. A closed cell changes it; if the
   number did not move, say so and move on.
5. **Update the header date**, and on a content change re-open every MEASURED cell whose trigger fired.
6. **Append the attempt to the index and the run ledger** (`references/meta/attempt-index.md`, `references/meta/runs/<date>-<slug>.ledger.md`, four phases: numbers → hypotheses → execution → lesson). Beliefs go in the matrix (step 1); changes go here. A failed probe keeps its row, verdict OPEN. No ledger row, no reported result.
7. **Refresh the chronicle if a standing lesson changed** (`references/meta/chronicle.md`, ≤ ~320 words, rewrite not append), and ghost-tag anything seeded or stale: `GHOST — unverified in this content`. The lockbox (`references/meta/lockbox.md`) is queried only at sign-off, never to tune.
8. **Run the audit** (`node mcp/audit.js --append` from the repo root; register `references/meta/audit.md`, lab-core SPEC §8): GREEN continue, AMBER record the owed fix, RED stop — deep-evaluate in wall shape and freeze the affected part until a fresh pass clears it. Triggers are events (end of run, promotion, compaction, content change), never a calendar.

Never: hand-edit an `arena-*`/`duel-*` file, soften a claim to keep it, or write a step sentence the
matrix cannot trace back to a file on disk.

---

<!-- FOOTER. The learning matrix now lives in `references/meta/evidence.md`; nothing below this line is a
     build instruction until it is promoted into §1–§10 with an ID. The §12 training-logic body likewise moved
     to `references/meta/training-logic.md` (stub above). -->

# The learning matrix

Moved to `references/meta/evidence.md` (open claims, measured cells, tiers, noise floor, ablation protocol). Nothing enters §1–§10 except through the matrix there; update that file at the end of a run (§11), not this stub.
## 12. Training logic - how a flight becomes a lesson

Moved to `references/meta/training-logic.md`. Read it when writing corpus rows or judging whether a flight row counts.
## Reload on compaction

If the sentinel `SHIPLAB-MCP-v1` is missing from your context window, you have been compacted mid-task. Do not rely on what you remember: call `shiplab_status` (re-issues the sentinel and the live catalog hash, so you can see whether your copy is current), re-read the part of this skill governing the step you were on, and use `shiplab_search` to re-find any resource file the work needs — the files are on disk and served live; your memory of them is not. The MCP server is unaffected by compaction.
