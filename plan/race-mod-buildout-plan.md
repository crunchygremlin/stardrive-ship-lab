# Build-out plan: ships for all races, for each mod — multiple passes

Date: 2026-12-11. Owner: Danny. Executor: ship-lab sessions (skill `llm-ship-construction`).
Status: PLAN — no builds started. Companion rules: `../PLACEMENT.md` (canonical in ship-lab,
working copies in `Prototypes/` only to fly), `../skill/SKILL.md` §9 (three gates, §9.2b
mechanism read before any knob turn).

The loop Danny asked for, in order:

```text
Pass 0  tech analysis per cluster        (what each race can buy, in what order, at what marginal)
Pass 1  skeleton set audit               (what already exists per race/mod, what is stale or dead)
Pass 2  build-out                        (one design per race rung, signature fit per RACE-SCHEME / cluster)
Pass 3  review flights                   (ladder vs bench, both seats, n>=3; promote or kill; evidence rows)
Pass 4  helper fill                      (intermediates split wide research steps — only where the test below fires)
Pass 5  late roles                       (carrier/bomber/station/troop/civil — scheduled late, off-path budget)
```

Nothing skips a pass. A design that has not passed Pass 3 is not a product, whatever its
Gate 1 numbers say (`ships/README.md`: validated starters ≠ selected finals).

## 1. Scope — the two contents, the races in each

"Each mod" on this machine is exactly two contents (§10b check, quoted 2026-12-11:
fire `Mods/` = `ExampleMod` only → vanilla; `stardrive1..4` → `Star Trek` v1.60.0017,
`UseVanillaShips: false`, `UseVanillaTechs: false`). No third mod exists to plan for.

### Vanilla (content = the pristine tree)

Races with hulls (`ships/RACE-SCHEME.md`): Terran/Human, Kulrathi, Vulfen, Cordrazine,
Draylok, Opteris, Pollops, Ralyeh, Remnant (bench-grade content, but it has hulls and a
pack), Corsairs (2 hulls), Draugar (fighters only). Revoran: no race file, no hulls —
**out of scope until hulls exist**, same rule as STSA's Unknown.

Already built: 11 packs in `ships/packs/` (70 designs: 6 per major race, Terran 4 + the
14-design `fb-line`, Corsair/Draugar 2 each) plus the 100 flat corpus designs.
Known defect going in (RACE-SCHEME cross-check): `cordrazine-line`/`pollops-line` starters
are generic kinetic/torpedo, not their Polaron signatures; `opteris-line` is generic
kinetic, not beams; `remnant-line` is generic torpedo/gun, not drain. Kulrathi and Terran
are consistent. So vanilla Pass 2 is mostly **tuning existing packs to their signatures**,
not greenfield.

### STSA v1.60.0017 (content = `Mods/Star Trek`)

16 races in the tree. Scope per `skill/references/mods/stsa/00-index.md` — rebuild only
races that can research ships:

| in scope (13) | ceiling / notes |
|---|---|
| StarFleet, Federation-adjacent `human`, `vulcan`, Vulfen | dials: StarFleet +25% cost/+45% hp; Vulfen −20%/−20% |
| Klingon, Romulan, Cardassia, Dominion, FreeBorg, Cordrazine | Cardassia plate 756 hp is a placeholder wall; FreeBorg −30%/+20% |
| Corsairs, Orion Syndicate | **one rung each** (480 HeavyFrigate) — content ceiling, not a research plan (ST5). `Style=Corsair` is ambiguous between them; do not trust either count alone |
| Species8472 | new in 0017; **no cluster file yet, race dial unverified** — Pass 0 must produce both |

| out of scope | why |
|---|---|
| Remnant | the bench, not a line (secret-tech event content, ST11) — it flies *against* every rung |
| Draugar | designs but no hull any reach unlocks — cannot build one |
| Unknown | no designs, modules or hulls |

Already built: `crawl/designs/` 99 designs across 17 folders is the **0014 crawl** —
31 of them (Draylok 6, Kulrathi 7, Opteris 6, Pollops 6, Ralyeh 6) are for races 0017
removed and are unplayable in STSA (their hulls are vanilla-only now, covered above).
Usable residue: **68 designs / 12 races**, all pre-rebalance (513 modules changed
Cost/HP in 0017), so they are Pass 1 audit input, not Pass 3 evidence. The deprecated
`~/Code/STSA-Ship/designs/` (294) + 4 installs are archive/search input only.

### Naming (collision rule)

Same race name exists in both contents (Cordrazine, Vulfen, Human…). Packs therefore
carry the content: vanilla stays `ships/packs/<race>-line/`; STSA packs go to
`ships/packs/stsa-<race>-line/`. `LLM`/`LLM-` marker per content (§10b), `ModName=`
exactly the mod name for STSA designs (spawn filter, `notes.md`).

## 2. Pass 0 — tech analysis per cluster (no flights)

Deliverable per content: one analysis table per race —
**hull ladder × weapon tier × marginal bill**, with the empty cells named. This is the
pass that decides everything downstream; a build order written before it is a guess.

Vanilla, per race:
1. Hull ladder from `catalog.txt` reaches (shell cluster: Corvettes 200 → FrigateConstruction
   480 → Cruisers 1,680 → Battleships 5,180 → Titans 11,680; per-race hulls/cells differ).
2. The ten labelled clusters (`references/meta/tech-clusters.md`) priced per race:
   beam/kinetic damage path from 160, defence from 210, pd dearest (520) and
   uninstrumented — pd is *not* bought to answer a question. Drain = support row.
3. Signature fit per `RACE-SCHEME.md` (stock signature weapons + stance by tier), with the
   law conflicts flagged up front (M23 store-before-flow kills Polaron-on-small-hulls;
   Broadside aims at 0.9× average range, so mixed batteries stall ~11 km).
4. Trait column: only ship-affecting modifiers change a `.design` (HP/targeting/dodge/
   repair/cost). Personality weights are noted, never built for.

STSA, per race (this pass is bigger because the data is stale):
1. **Re-scan 0017 first**: `scripts/stsa/stsa-scan.py` + `build-page.py`, then
   `tech-line.py --switches/--races/--fruit` per race. Regenerate `cluster-board.md`
   (the migrated copy is 0014 numbers with a superseded banner — do not quote it).
2. **Renumber the cluster files** to 0017's 13 clusters (current `clusters/cN-*.md`
   carry 0014 numbering) and write the missing Species8472 file. Verify the 8472 race
   dial via `race-brief.py` before quoting cost/hp anywhere.
3. Per race: hull rungs (Klingon skeleton in `ladder.md`: 0/380/600/1,280/1,600/2,600/
   4,780/6,600/11,280/14,781/23,781 — every race shares the skeleton except trait-gated
   starts), plate per people (`Vul_` 3,000 … `Car_` 756 at the same `ArmorTheory` 210),
   free kit (33 vs 23 modules), and the module catalogue by cluster with arc/power/store.
4. Name the three structural gaps the 0014 data already showed, re-verified on 0017:
   **E4 empty** (18 buildable mod-wide; Klingon/Cardassia/Dominion/vulcan zero — the
   18,200-reach signature torpedoes, most mounted by zero designs), **civil/bomber/
   scout roles stop at E1** (above E1 is new content, ST11), **33 hulls with no
   unlocking tech** (unreachable — never plan a rung on one).
5. Price every rung by its **deepest node** (ST2: era = band of the most expensive node
   in the bill) and its **marginal** (`line-groups.py` output: `new mod`/`new hull`/`dead`
   per group). Hulls are almost free in STSA; the module signature is the cost (ST1).

Pass 0 exit criteria: per race, a rung table whose every row prices (hull reach, deepest
node, marginal, dead-end share) and names the signature weapon tier for that rung; races
classified `full line` / `short line (ceiling)` / `bench` / `out`. Doubtful cells are
written as doubtful — a scan is a reading, not a measurement (§10b step 4: fly one rung
for real before trusting a number).

## 3. Pass 1 — skeleton audit (what exists, what's dead)

Per race/mod, reconcile three inventories: ship-lab packs + flat corpus, STSA crawl,
STSA-Ship archive. Classify every existing design: `keep` (current content, flown or
Gate-1-clean), `refit` (right hull/role, wrong signature or pre-0017 numbers),
`dead` (hull removed / no unlocking tech / secret-tech-gated), `intermediate`
(evolution piles — stay in `combat-data/`, never packed).

Vanilla expected verdicts (from RACE-SCHEME cross-check, to confirm): Kulrathi/Terran
`keep`; Cordrazine/Pollops/Opteris/Remnant `refit` to signature; Draylok/Ralyeh `refit`
light (flavour exists, ladder incomplete).

STSA expected verdicts: crawl 68 usable → mostly `refit`/re-fly (0014 prices), 31 dead
(removed races), Species8472 greenfield. The crawl's own build rule carries over where
it measured well: **35% of cells to guns, defence floor before extra mounts** (ST6 —
14 of 82 crawl transitions failed `taken/hp` at small-to-mid jumps precisely because
new cells went to guns), stance `Artillery` ≥9,000 range else `ShortRange`, guns ranked
by dps/cell × range-weight not brief dps (ST7).

## 4. Pass 2 — build-out (one design per rung, signature fit)

One design per (race rung × signature family). A rung = a hull that grows the race's
maximum affordable combat hull (ST5); same-reach hulls are branches, built only if a
role needs them (and scheduled in Pass 5).

Build order inside the pass — cheapest closure first, because each design must be
Gate-1-clean before the next is attempted, and the picker buys cheapest-bill first:
1. Vanilla signature refits where the pack already exists (Cordrazine Polaron on big
   hulls only — store gate checked first; Pollops Polaron+LRM dodge fit; Opteris beam
   fit close-range; Remnant drain variant as a probe, M22/M25 still OPEN).
2. Vanilla missing rungs/branches per race (fighter → dreadnought ladder completion).
3. STSA per race, in this order (cluster-board build order, re-based on 0017):
   Klingon E4 battleship first (cloaked torpedo on BirdOfDeath — the worked example,
   hull already right), then Cardassia/Dominion/vulcan E4 (their 18,200 torpedoes;
   Cardassia has no battleship at all), StarFleet E4 non-carrier, then Species8472
   greenfield, then the remaining races' rung completions. Corsairs/Orion: 2 rungs
   each and stop — report the ceiling, don't pad it.

Per design, hand-authored per skill law (STSA packs are generated by
`scripts/stsa/shiplayout.py`/`race-fill.py` — `mkdesign.py` is vanilla-only, notes.md):
completion ≥75% (aim 100), power store ≥ heaviest single shot before flow is even
discussed (M23), ordnance pool budgeted to fight length (M20/M38), defence floor,
signature weapon present at its tier reach, `rung == hull rung` printed beside it.

Size estimate (for effort, not a promise): vanilla ~56 pack designs to refit/complete
+ Terran corpus already flown; STSA ~13 races × 6–11 rungs ≈ **90–110 designs**, of
which E4/signature steps are ~13 (one per in-scope race). At ~2–4 knob variants per
design in Pass 3, figure **250–450 Gate-1/Gate-2 cycles** across both contents.

## 5. Pass 3 — review flights (the pass that decides)

Bench per content: STSA = Remnant set (`Support Drone`, `Captured Gunship` kiter,
`Ancient Frigate` ceiling — the race-lines bench); vanilla = the §9.6 battery
(`b2c5` mirror, `TL Missile t810`, `b3c6` wall) plus per-race predecessor.

Protocol per design (§9.3/§9.5, no exceptions):
- Ladder flights vs predecessor rung **and** bench; both seats; **n≥3**; median `L`,
  youth of the exchange quoted not the win; `|ΔL| ≥ 0.11` or it did not happen.
- Cross-band scoring by exchange (`dealt/taken`), never W-D-L (ST6/ST10 saturation:
  top rungs win the health bar inside a 60–90 s window and lose time-to-kill — quote
  kill time from samples' last tick beside every top-rung exchange).
- §9.2b read before any knob turn: geometry, per-weapon uptime/last-hit, ordnance at
  last shot, dead mounts by name. One named mechanism + two numbers, or no new variant.
- A design graduates to its pack only as the *selected final* of its variants
  (`ships/README.md`); variants stay in `combat-data/` as logs.

Outputs: `line-groups.py` table per race with flown W-D-L per group (labels permanent),
`aar.py` per-opponent detail for failures, matrix rows in `evidence.md` (promote →
§-sentence with `(M#)`; failed probe stays OPEN with the observation), header %
recomputed (§11). A rung that cannot be made to trade is reported as a tree limit
(ST11 — "what is not on the tree cannot be bought"), never faked with a nearest role
silently: if the tree cannot reach a role, say so and build the nearest (§goal).

## 6. Pass 4 — helper designs (split wide steps)

The mechanism (skill roster rules + ST9): a step is cuttable only where no later design
mounts the node; otherwise cutting just moves the buy forward and raises the next
group. The fix for a wide step is the opposite move — **an intermediate on a hull
already unlocked, buying part of the next marginal**, so the next marginal falls by
exactly that amount. Labels: inserted group takes the label it follows + a letter
(`G10b`), nothing renumbered. Ever.

A helper is built **only when all four tests pass**:

1. **Wide-step test (the trigger Danny asked for).** Price the race's line with
   `line-groups.py`. Flag a step when its marginal (`new all`) is wide against the
   race's own ladder — working heuristic, calibrate on Pass 3 data: marginal ≥ ~2×
   the median marginal of the line's earlier steps, **or** the `dead` (no later design
   needs it) share of the marginal ≥ ~40%. Both numbers come from the tool output,
   quoted in the report; neither is a vibe. (Klingon shape of the problem: bottom
   three rungs cost 720 real points together; the 4,780 rung alone is 9,560; everything
   past 6,600 is 34,360 of the 47,560 — those two jumps are the first candidates.)
2. **Mountable-early test.** Some already-unlocked hull can mount a *subset* of the
   next tier (≥1 mount, arc ≥90°, power store and flow pass Gate 1, ordnance pool
   covers the bench window). The E4 case is the archetype: the 18,200 signature
   torpedo on `BirdOfDeath` (already unlocked) splits the E3→E5 jump into
   hull-exists + weapon-tier steps. If no hull fits it early, the step stays wide —
   reported, not papered over.
3. **Buys-the-marginal test.** Every node the helper mounts must be a node in the
   *next* step's marginal (re-run `line-groups.py` with the helper inserted; the next
   group's `new all` must fall by the helper's off-path spend). A helper that opens a
   dead branch is a detour wearing a hard hat — reject it.
4. **Sits-between test (flight).** Helper beats its predecessor and trades with the
   next rung (both seats, n≥3, §9 protocol). A helper that dominates the next rung
   means the next rung was mis-priced; a helper that loses to its predecessor is a
   weight problem, not a rung.

Two helper shapes, both legitimate: (a) **weapon-tier intermediate** — same hull,
subset of next battery (above); (b) **defence-floor refit** — same hull/rung as its
predecessor, new cells to plate/shield/PD instead of guns, for the ST6 failure shape
where the hull jump itself was fine but the fit wasn't. Shape (b) is a variant of the
predecessor rung, labelled with the letter, and only promoted if it is the final fit
users would actually fly.

Nothing in Pass 4 touches cluster files: helpers are designs, priced by `line-groups.py`,
reported in the race's group table. If a helper keeps recurring across races (same
wide-step shape), that observation goes to `evidence.md` as a candidate law — it does
not edit ST9 by hand.

## 7. Pass 5 — late roles (scheduled, not drifted)

Carrier, bomber, troop, station, civil hulls open a *role* not a family — the largest
single detour a rung can take, so they are scheduled in the late half against an
off-path budget of roughly the rung's own bill (tech-clusters walk; ST9). Rules already
earned:
- Carriers: wing is a knob (§7b) — sensor range is the launch radius; never fix a
  carrier with long guns; score per-launch wing damage before touching the hull.
- Stations: 360° torpedoes first, cannot turn (orbital doctrine, migrated records);
  STSA stations buy ship tech (patch 0002), hulls stay on the station chain.
- STSA civil above E1 = new content, not refits (ST11) — Pass 5 there is a content
  decision for Danny, flagged, not silently built.
- Vanilla civil/orbital per §7d laws (area budgets, empire defaults), loaded only for
  those builds.

## 8. Sequencing & effort shape

```text
Pass 0   both contents' analysis        ~2–3 sessions, no flights (STSA re-scan dominates)
Pass 1   audit tables                   ~1 session (tooling exists: stsa-scan, line-groups)
Pass 2+3 vanilla (packs exist)          per race ≈ 1 session build + 1 review round
Pass 2+3 STSA (greenfield per race)     per race ≈ 1–2 sessions build + 1–2 review rounds,
                                         Klingon first (best-documented ladder = template race)
Pass 4   helpers                        only where tests 1–4 fire; expect a handful per long line,
                                         zero on short ones (Corsairs/Orion have no wide step to split)
Pass 5   late roles                     per race where the tree reaches them
```

Per-race loops are independent once Pass 0 lands — races can be picked off in any
order without invalidating each other (shared bench, shared laws, per-race packs).
Contents are independent except for harness installs (vanilla = fire tree, STSA = the
4 `stardrives/` installs; patches 0001–0004 reapplied after any reinstall).

## 9. Risks / known walls (priced in, not discovered later)

- **No time-to-kill instrument.** Top-rung and E4 verdicts are bounded by the 60–90 s
  window until samples' last-tick is quoted religiously (ST10). If E4 review stalls on
  this, the fix is a harness knob, which is a project decision, not a build step.
- **No controlled research ladder in STSA** (crawl varied hull + modules together;
  vanilla `techline.py` has no STSA equivalent). Pass 3 gains are hull+tier combined —
  helpers (Pass 4) are partly how we buy that separation back.
- **Race-dial effects quoted, not ablated.** Trait table is content; no flight isolates
  a dial from the fit. STSA dials are per-race design inputs in Pass 2, verdicts only
  via Pass 3 exchanges.
- **Dead content**: 9 dead modules, 33 unreachable hulls, 189 broken mod designs
  (92 unbuildable + 68 overflow + 69 removed-hull). Pass 1 classifies; fixing stock
  content is patch work (0003/0004 pattern), out of scope unless Danny asks.
- **Orion/Corsair attribution** shares `ShipType Corsair` — their Pass 0 tables carry
  a caveat line; counts are first-match-wins, not authoritative.

## 10. Open decisions for Danny (do not guess)

1. **Order of contents**: vanilla-first (packs exist, tuning only, faster visible wins)
   or STSA-first (the bigger tree, but everything needs the Pass 0 re-scan)? Plan above
   assumes Pass 0 for both, then vanilla loops while STSA races queue behind Klingon.
2. **The wide-step heuristic numbers** (§6 test 1: 2× median / 40% dead). Working values
   to calibrate after the first two race lines are priced — flag if you want different
   defaults before Pass 4 runs.
3. **STSA civil content above E1** (ST11): accept E1-only civil/scout/bomber, or author
   new content (tech nodes + designs) as its own project?
4. **Remnant vanilla pack**: keep as a playable line, or reclassify as bench-only to
   match STSA doctrine? RACE-SCHEME currently builds it as a line (drain probes M22/M25).
