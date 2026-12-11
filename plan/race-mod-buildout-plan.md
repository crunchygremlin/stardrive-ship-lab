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
Pass 5  late roles + fleet support     (freighters, hangar ships, orbitals, the §7e support slot,
                                       §7b/§7c/§7d roles — scheduled late, off-path budget,
                                       verified in fleets and cargo/station runs, not duels)
                                       + warship fleet billets B1–B6 checked against every Pass 2 set (fleet-design §11)
```

Nothing skips a pass. A design that has not passed Pass 3 is not a product, whatever its
Gate 1 numbers say (`ships/README.md`: validated starters ≠ selected finals).

## 0. The loop per step — Plan / Execute / Review (formal gate)

Every pass (and every mini-loop inside a pass) is three phases, in order. A phase is
recorded in the pass's deliverable; a phase that lives only in chat did not happen.

- **Plan** — before touching anything: freeze the inputs, write the method and
  definitions the step will use, state the exit criteria, and name the evidence that
  counts. Decide up front how a doubtful case is handled (a `?`/named-empty cell is a
  legitimate output; filling it silently is not). The plan is the contract the review
  checks against.
- **Execute** — produce the artifact, with receipts: commands run, raw counts,
  file:line anchors, and the generated intermediates named (or explicitly ephemeral).
  The artifact is the deliverable, not a chat summary.
- **Review** — an *independent* re-derivation by a **different method** than Execute
  used (hand re-price vs script; raw-XML recount vs era JSON; a flown check vs a table
  lookup; an independent inventory vs the one that was just built). Diff the
  re-derivation against the artifact. Corrections are applied **in place** in the
  deliverable, dated, with the cause named.

Review is a gate with a verdict, not a courtesy re-read (a re-read by the same method
that produced an error repeats it — Pass 0 proved this: the §7e stock count missed
`Military/` subfolders and the self-review missed them too until a raw recount caught
it). Verdict, recorded in the deliverable:

- **pass** — the independent check reproduces the artifact (mismatches named and
  resolved). The step may feed the next pass.
- **bounce → Execute** — the artifact is wrong but the method/plan was right; fix the
  artifact under the same plan, then re-review the fixed part.
- **bounce → Plan** — the method itself was wrong or underspecified (the wrong thing
  was counted / the wrong source was trusted); amend the plan/method first, then
  re-execute, then re-review. No "fixed the cell" without fixing the method that made
  the bad cell.

No pass exits until its review verdict is `pass` and recorded. A bounced step does not
feed the next pass. The `Review —` sub-step in each section below is this gate; the
word "review" in a heading is not the verdict — the recorded pass/bounce is.

**Granularity (where the loop runs):** at pass level for every pass, *and* as a
mini-loop inside the build-heavy passes so errors are caught at the smallest loop that
can see them — **per race** in Pass 2 (Gate-1/`check` + signature-vs-Pass-0 diff before
the race is declared built) and **per design** in Pass 3 (the §9.2b read + both-seat
n≥3 verdict before a variant is promoted or the next variant is attempted). Pass 3 is
the review flight proper; its mini-loop is the flight protocol itself. Waiting for a
pass-end review to catch a per-design or per-race error means spending flight/build
cycles on wrong inputs.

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
5. Price the auxiliaries on the same walk, not after it: freighter hulls and `ContainerDeck`
   reach, colony/construction modules, station/platform/shipyard hulls, hangar modules
   (fighter/raider/troop/supply), and a non-salvage support design for the §7e slot
   (vanilla Opteris has none — salvage never fills it). Each is an off-path buy against
   the rung it serves; name the rung, or it is not in the line.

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
6. Price the auxiliaries per race from the 0017 role totals (station 320, platform 140,
   carrier 107, freighter 42, troop 46, colony 13, support 15, supply 9, construction 4,
   bomber 16, scout 22 — mod-wide, class files carry the per-race absences, e.g. Romulan
   has no colony/construction/freighter/troop/supply at all, Orion almost nothing).
   Auxiliaries are almost all vanilla stock in STSA (notes.md); a per-race auxiliary is
   new or refit content, priced node-by-node like a rung, never assumed. Orbital hulls
   still carry 0014 numbers in the migrated records — re-scan before quoting one.

Pass 0 exit criteria: per race, a rung table whose every row prices (hull reach, deepest
node, marginal, dead-end share) and names the signature weapon tier for that rung; races
classified `full line` / `short line (ceiling)` / `bench` / `out`. Doubtful cells are
written as doubtful — a scan is a reading, not a measurement (§10b step 4: fly one rung
for real before trusting a number).

**Review —** (inside Pass 0, before Pass 1 starts): re-price two sample rungs per race
by hand from the raw module XML (one cheap, one near the ceiling) and diff against the
table; re-run `race-brief.py`/`tech-line.py` on the finished tables and confirm every
quoted reach, dial and marginal reproduces; a cell that does not reproduce is marked
doubtful and re-scanned, never carried forward silently. One rung per content is flown
for real (§10b step 4) before the tables are trusted as build orders.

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
(removed races), Species8472 greenfield. The same keep/refit/dead classification is run
over each race's auxiliary stock — freighter, hangar/carrier, troop, station/platform,
colony/construction, supply/support designs already on disk — because Pass 5 builds
only the gaps this audit names. A race whose only `support` files are salvage ships has
no §7e slot (vanilla Opteris is the measured case) and is classified `missing-support`,
not `keep`. The crawl's own build rule carries over where
it measured well: **35% of cells to guns, defence floor before extra mounts** (ST6 —
14 of 82 crawl transitions failed `taken/hp` at small-to-mid jumps precisely because
new cells went to guns), stance `Artillery` ≥9,000 range else `ShortRange`, guns ranked
by dps/cell × range-weight not brief dps (ST7).

**Review —** (inside Pass 1): recount each inventory independently (packs, flat corpus,
crawl, STSA-Ship archive) and diff against the classifications — every design on disk
accounted for exactly once (`keep`/`refit`/`dead`/`intermediate`, plus `missing-support`
for auxiliaries); Gate-1 a sample of `keep` verdicts on current content and demote any
that fail; spot-check every `dead` verdict against a live hull/tech scan so a stale
0014 reading cannot kill a buildable design. The audit tables are corrected in place
and dated — a classification nobody rechecked is an assumption, not an audit.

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

**Review —** (inside Pass 2, per race as its build-out closes): re-run Gate 1 and
`check` over the race's whole new set (derived roles, criticals, completion, store
before flow) and read `rung == hull rung` + deepest node beside every design; diff the
fitted signature module against the Pass 0 table's named tier for that rung — a design
mounting the wrong tier is a Pass 0 error or a Pass 2 error, and the review says which
before Pass 3 flights are spent on it. Auxiliaries built in Pass 2 branches are
re-derived here too (a hull that no longer derives as freighter/carrier/support is
caught now, not in a save).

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

**Review —** (the review pass, with its own review inside it): after each race's
ladder, an independent re-read of the flown rows — seat symmetry checked (a result
that only holds in one seat is a harness/geometry finding, not a promotion), `|ΔL| ≥
0.11` re-applied to the medians, kill-time quoted beside every top-rung exchange, and
every failed rung's §9.2b mechanism named in one line. The `line-groups.py` table is
then re-run from the promoted designs only (not the variants) so Pass 4 prices the
line as flown; header % recomputed and dated. A verdict with no re-read is a draft.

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

**Review —** (inside Pass 4): re-run `line-groups.py` with all helpers inserted and
confirm, per helper, that the next group's `new all` actually fell by the helper's
off-path spend (test 3 re-checked on the finished line, not the proposal); re-fly the
sits-between pair (predecessor/helper/next, both seats) on the final fits; check
labels — every inserted group is `Gxb` on its predecessor, nothing renumbered, ground
table diffed against the pre-Pass-4 table in the report. A helper whose marginal did
not fall is a detour: demote it to a variant, log why, and the wide step it was meant
to split is reported wide.

## 7. Pass 5 — late roles, auxiliaries and fleet support (scheduled, not drifted)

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

The five classes Danny named are built and checked as five separate deliverables.
None of them graduates on a duel exchange — the arena reads `dealt/taken`, and a
freighter, a station, a resupply hull and a screen tank each carry something else
(cargo, a shipyard flag, ordnance for other ships, or a place in a formation). Each
class has its own instrument; a build that has not passed its class instrument is not
a product, whatever Gate 1 says.

### 7a. Freighters (+ colony / construction defaults)

Build rule (§7d, area budgets): role is derived from module area, not the header —
`Role=freighter` + `Civilian` + cargo cells ≥ **50 %** of hull surface (on a freighter
hull, ≥ 1 % cargo suffices and sets `ShipCategory=Civilian`; no cargo at all reverts to
`Unclassified`). Buy `ContainerDeck` (3x4, 35 cap, 2.92 cap/cell, 1.46 cap/credit) —
salvage pods are denser but a salvage bay makes the hull `support`, and trade never
takes a salvage ship. Holds past **~400 cargo buy nothing**: shuttles cap at 20, so
loading time stops improving (`CargoShuttles.cs`; asserted in `CargoShuttleTests`).
Size the hold to the store it serves — planet stores and, for station runners, the
station's own hold (`MiningStationCargoSpaceMax` = half its `CargoSpaceMax`; one ship
per station is the whole lever — past that, extra hulls come home loaded). Never
mount a `<FreighterModule>false</FreighterModule>` module (23 vanilla heavy guns etc.):
a player cannot rebuild that design in the yard. Stock band for reference: 22 of 24
vanilla freighters carry no gun at all.

Same subsection: the colony ship (`Colony` module → role `colony`) and constructor
(`Construction` module on a ≥freighter hull → `construction`) as empire defaults —
one priced default per race/content, checked as defaults (Gate 1 derived role + cost),
not flown as duelists. In STSA both are near-absent (colony 13, construction 4 mod-wide,
mostly the vanilla `Colony Ship` / `Terran Constructor`); building per-race versions
is the §10 decision, not an assumption.

Review instrument: Gate 1 derived-role/critical-issue check, then `_runner cargo`
(planet trade: hold × importers / cycle; delivered food, stocked-by turn) and
`_runner station` (station supply: delivered vs the cluster's burn + buffer, shortfall).
Reference builds: `LLM Owl Freighter`, `LLM Kuma Station Runner` (§7d).

### 7b. Hangar ships (carriers, wings, escorts, troop/bomber hangars)

Role arithmetic first (`RoleData`, fleet-design §11): >10 % of hull area in hangars
→ `carrier` (WarSupport, Rear); ≤ 10 % (one `FighterBay` = 12 cells, one `Raider Bay`
= 15 — 3.9 % of a 310-cell LightCruiser) stays a warship and keeps its flank (the
B6 hangar escort, §7e below). >5 % bomb bay → `bomber` (tested before hangar); a
supply/troop bay >10 % → `support`. The same bay therefore makes three different
ships depending on the hull it lands on — price the share before placing the bay.

Carrier builds per §7b: the wing is a knob, not a fixture — pin it (spec 4th field
or `STARDRIVE_COMBAT_WING`), confirm launches in `Carriers[].Hangars[].Launched[].Design`;
sensor range is the launch radius for a primary carrier (7,500 m floor; `ShortRange`/
`AttackRuns` carriers are pulled to weapons range). Score per-launch wing damage
before touching hull guns; never fix a carrier with long guns. Wing economics at
600 s are measured poor (a Light Carrier group kept 1/4 and killed nothing against a
cost-matched gun group's 2/5 — bays × wing / cooldown is paid in minutes), so a
carrier is built where the tree/slot demands one — `FleetBuildRatios` wants Carriers
[3,5] from cruiser tier — not because it out-trades guns. Troop hangars are §7c
boarding ships (troop bays × barracks × shuttle survivability; ~8 defence points
per marine; measured CV17–CV26/TA1) and are scheduled here, priced as a role, not
a gun variant. Bomber hangars are §7e's bomber-first role test — above 5 % the hull
stops being support and starts being the fleet's bomb budget.

Review instrument: Gate 1 + carrier flights read per-launch (wing damage, launches,
respawn), `Boardings[]`/`TroopLandings[]` for troop fits — never a bare W-D-L.

### 7c. Orbitals (stations, platforms, shipyards)

A station is an ordinary design with zero thrust (§7c): `Role=station` on a station
hull, engines read `Disabled`, speed 0, no warp. The start distance is the whole
fight — the station never picks its range, so only weapons that bear from a standing
start matter, arcs included (a fixed mount on the wrong face of a 50x48 hull
contributes nothing). `DefaultCombatState` is the only steering. Trade is "survive
the first pass" vs "kill before the pass ends"; hangar stations launch on tick one.

Build gate differs from a ship's (`ShipDesignIssues`, §7d table): no command module
= Critical (platforms exempt); ≥ 500 cells needs **2** command modules (Major);
hangars + `HoldPosition` = Critical; platforms skip the low-ammo check entirely.
`Role=station`/`platform` are taken at face value; `IsShipyard` is a **hull** property
— declaring a hull a shipyard changes what the design is (`IsStation = Role==station
&& !IsShipyard`), it is not a flag you set. Economy classes are flagged by modules,
not names: research needs `ResearchArray`/`ResearchLab`, mining needs `ProcessingUnit`
(`IsResearchStation`/`IsMiningStation`) — a `ResearchArray`-less "research station"
is a gun platform.

Price and fleet consequences (§7d): 27 orbitals per planet, **3 shipyards** max; the
governor builds by `BestStationWeCanBuild` — **cheapest wins and becomes the empire
default**, so a second station design does not sit beside the first, it replaces it
everywhere. Upkeep is x0.35 (cheapest in the game). Wanted counts rise with colony
rank and halve out of war. STSA doctrine (migrated records): 360° torpedoes first;
stations buy ship tech (patch 0002), hulls stay on the station chain. Stock classes
for sizing: small 784 cells / 1,640–3,548, line 2,300–2,842 / 4,900–16,500,
economy 1,768–2,500 with 5–10 % cargo cells.

Review instrument: Gate 1 (station criticals above) + station corpus flights
(station-as-A/B, station-vs-station will mostly time out — quote survival and wing
damage, not kills) + `_runner station` for the supply side. In STSA, re-scan orbital
hull numbers first (migrated records still carry 0014 values).

### 7d. Fleet support ships — the §7e support slot (supply / repair)

Read the picker before designing (§7e): `FleetBuildRatios.yaml` wants **Support [1,2]
at every tier** (Carriers [3,5] from cruiser tier, Bombers [1,3]); the slot count is
**cost-blind** (`Ceiling(buildBudget / PerUnitMaintenanceMax)` — a cheaper support
hull buys no extra slots, but an expensive one shrinks the denominator every other
role divides by). Role is inferred >10 % supply/special (supply bay, repair drone,
warp inhibitor, transporter) — after the bomber (>5 %) and carrier (>10 %) tests, so
**one** 2x2 bomb bay on a 94-slot hull (4.26 %) is the most a support hull can carry
and stay support; bombs on it are cargo, never the fleet's bomb package. Salvage
never fills the slot (`CanBuildSupportShips` needs `Role=support && !IsSalvageShip`);
a race with only salvage `support` files has **no support slot at all** (vanilla
Opteris) — and the opposite failure is commoner: races declaring `Role=support` on
hulls with no bay and no drone fill the slot with a ship that resupplies nothing
(Corsair/Draug/Kulrathi/Ralyeh/Vulfar in vanilla). The picker checks the label, never
the modules — so the build rule is: a support design must carry the bay/drone the
label claims, verified, not assumed.

Measured shape (§7e, fleet lab 180 s): `LLM Support Frigate L1/L2/L3` (280/277/255
production) — a gun on the support hull is paid twice (spends its ferry reserve and
takes the damage); resupply tempo caps at **1 launch / bay / 60 s**, ~141 ordnance per
shuttle (module text "50" is wrong); bay count matters only while `pool / 141 > bays ×
window / 60`, past ~5 loads in 600 s the pool is the limit. Repair drones heal only
hulls <90 % within 20,000 m — they do nothing in a continuous fight, so do not credit
a support ship with repairs it cannot deliver mid-battle. STSA stock is thin:
support 15 + supply 9 designs mod-wide (0017) — per-race §7e ships are mostly
new builds, priced in Pass 0.

Review instrument: fleet-lab flights (arbitrated group ± support hull(s), 180 s and
600 s arms, per-sample ordnance for the missile boat, support hull's own damage taken)
— never a duel. A support ship that dies in the first volley or arrives after the
magazines empty has failed, whatever its Gate 1 sheet says.

### 7e. Warship fleet support — the B1–B6 billets (fleet-design §11)

The warship half of fleet support is not a role in the header — it is where the AI
sorts the hull (`Fleet.SortIntoFlanks`, `Fleet.cs:397-437`: non-warship → Rear;
flagship → Centre; defence ≥ fleet mean → Screen; range ≥ mean → Centre;
both below → Left/Right, side by list order). The six billets: **B1** flagship
(largest grid → Centre, sticky pick, drags its sensor into the fleet leash; the
preset it stamps is cosmetic — nothing reads the weights), **B2** centre battery
(range > mean, defence < mean — a hull above both means is a screen, never a
centre gun), **B3** screen anvil (defence ≥ mean, speed ≥ mean so `Artillery`
holds it at its own guns' range instead of `ShortRange` closing it through the kill
zone, grid smaller than B1 or it takes the flag), **B4** flanker (both below mean,
`GuardMode` design field — Left/Right/Rear stances are never stamped by the fleet,
the design's `DefaultCombatState` is the only lever), **B5** flank support
(PD-heavy, range strictly below the fleet mean — build the centre longer first
or the escort sorts Centre: with k centre hulls at Rc and N−k escorts at Rf,
mean = (k·Rc + (N−k)·Rf)/N), **B6** hangar escort (one bay <10 % stays a
warship, §7b above). Grid order is promotion order: flagship > centre > screen >
flank, so a dead flagship promotes a battery, not the anvil.

This is a *check* pass over every Pass 2 set, not a seventh ship family: for each
race's completed line, assemble the intended fleet, run `sortcheck.py` (3 s read-back:
every hull's flank beside the four numbers the sort compared), and confirm each
design sorts where its billet says, in ≥ 6/7 seeds over 180 s, with losses priced by
replacement cost (`billet_report.py`, `flank_losses.py`). A design that sorts
elsewhere is re-fitted (armour cells, longest gun, grid, speed — the §6 levers,
cheapest first) or its billet is corrected — the sort is read back from the flight,
never assumed. Human B1–B4 are flown (7 seeds each in named flanks); B5, B6 and
the Klingon fit are still plans (fleet-design §11) and enter Pass 5 as builds
where a race's stock cannot fill the billet (e.g. vanilla Human stock tops out at
8,000 m — no B2 at 15,000 exists to requisition).

Pass 5 exit criteria, per race: one freighter (and colony/construction default where
in scope) Gate-1-clean at its derived role and flown on `cargo`/`station`; hangar
ships scored per-launch; orbitals Gate-1-clean under the station gate and flown as
stations; a §7e support hull carrying the modules its label claims, proven in a
fleet arm; and the race's warship set read back through `sortcheck` with every
design in its named billet. Roles the tree cannot reach are reported as tree limits
(§5 rule), not silently substituted.

**Review —** (inside Pass 5, per class): re-derive every role from area (freighter
share, hangar share, bomb share, supply share) and confirm the header matches the
derived role — a ship that derives as something else is reclassified or rebuilt, not
flown under a false label; re-run each class instrument on the final fits (cargo/
station for freighters, per-launch carrier read, station corpus, fleet arm for the
§7e slot, `sortcheck` + 7-seed billet read-back for warships); cheapest-station and
picker checks re-run so a new default has not silently displaced the empire's
station or emptied the support slot. Failures are logged per class with the
instrument number that failed — Gate 1 alone never graduates a Pass 5 design.

## 8. Sequencing & effort shape

```text
Pass 0   both contents' analysis        ~2–3 sessions, no flights (STSA re-scan dominates)
Pass 1   audit tables                   ~1 session (tooling exists: stsa-scan, line-groups)
Pass 2+3 vanilla (packs exist)          per race ≈ 1 session build + 1 review round
Pass 2+3 STSA (greenfield per race)     per race ≈ 1–2 sessions build + 1–2 review rounds,
                                         Klingon first (best-documented ladder = template race)
Pass 4   helpers                        only where tests 1–4 fire; expect a handful per long line,
                                         zero on short ones (Corsairs/Orion have no wide step to split)
Pass 5   late roles + fleet support     §7a–§7e per race where the tree reaches them; freighters/orbitals
                                         are Gate-1 + cargo/station flights (no duel), the §7e slot is proven in
                                         fleet arms, and warship billets are sortcheck read-backs over the
                                         Pass 2 set — budget separately, none graduates on exchange ratio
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
- **Auxiliaries and billets are not duel-scored, and billets are mean-relative.**
  A freighter/station/support verdict needs its §7a–§7e instrument; a warship's
  billet changes when the fleet around it changes (adding one hull can move an
  existing hull Screen→Left). Pass 2 winners do not carry a permanent billet.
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
5. **Auxiliary scope per race**: one freighter + colony/construction default + station/
   platform set *per race*, or one empire default per content? §7d's cheapest-station-
   becomes-default rule makes per-race orbital sets partly moot (the governor builds one
design everywhere) — recommend one priced default per class per content, per-race
   freighters only where the hull/route differs. STSA auxiliaries are mostly vanilla
   stock today (support 15 / colony 13 / construction 4 mod-wide), so “per race” there
   is new content, not refits — same gating as decision 3.
6. **Warship billets: verify-first or build-the-set?** §7e above assumes Pass 2 sets are
   *checked* through `sortcheck` and re-fitted only where a design misses its billet.
   The alternative — deliberately building a full B1–B6 set per race (Human template
   exists; Klingon/B5/B6 unflown) — roughly doubles Pass 5 for long lines. Recommend
   verify-first, build billets only into measured gaps.
