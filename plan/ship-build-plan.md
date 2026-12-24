# Ship build plan — race packs and the full empire probe

Date: 2026-12-23. Owner: Danny. Executor: ship-lab sessions.
Status: PLAN. Mosan milestone: m1 active (m2–m7 open).
Process: Mosan plan mode v0.24.0 (plan + milestones with done_when proofs;
integrator, test-lead, playtester and director calls) — see "Mosan plan process"
below.
Companion: `race-mod-buildout-plan.md` (Pass 0–5 build-out), `pass0-vanilla.md`
(vanilla ladder and prices), `../ships/README.md` (content tree, packs, metadata),
`../mods/llm-ships/README.md` (test mod), `AI_Prompts/ai-only-game-probe.txt`
in the StarDrive checkout (probe instructions).
Mosan: decision `n_my001604_a52101`; plan proposed and applied as `p_my001er3_82d6a0` (mosan: p_my001er3_82d6a0). Plan-process alignment proposed and applied as `p_my00wvxz_f74479` (mosan: p_my00wvxz_f74479). Non-research race rules added as `p_my115nri_401b29` (mosan: p_my115nri_401b29).

## Goal

Build one complete, playtested ship pack for every race in scope, then check
the ships in a full game.

The order is fixed:

1. Make each race ready for its ship pack.
2. Create a ship pack for each race.
3. Run a full empire probe game with the packs.
4. Check the results of the ships in that full game.

**A race is ready to create its ship pack when all four checks pass:**

- the race has been playtested;
- it has enough ships to fill out the research path;
- the fleet picker works;
- the fleet tasks work.

A race earns none of these checks from a Gate 1 sheet alone. Every check has
a proof recorded in Mosan or in the fleet-lab data. A race that fails a check
goes back to fit or roster work; it does not get a final pack.

## Mosan plan process (v0.24.0)

This plan runs in Mosan plan mode. State holds the short `plan` text and the
ordered milestones m1–m7 with their `done_when` proofs; the milestone table at
the end of this file mirrors them. Mosan state is the live source for milestone
status and role calls; update it with `shiplab_state` (ship-lab state) and
`mosan_state` (hub record), not by editing this file.

- **One current milestone.** Only one milestone is `active`; the current
  milestone is the active one, or the first open one. Work only the current
  milestone. Mark it `done` only when its `done_when` proof passes; then the
  next open milestone becomes `active`. Do not call the whole goal done while
  any milestone is open.
- **Blocked proof.** If the current milestone cannot pass because of a missing
  input (for example the STSA mod is not installed), keep it active. The
  playtest call says `achieved: false` with the blocker as evidence; the
  director call says `hold`. Record the blocker in state and in this plan.
- **Turn order.** Every ship-lab turn ends in the hub Mosan order: work →
  closeout → review → notes sweep → integrator pass → test lead call → final
  state.
  - **Integrator pass:** one proposal per review cause, checked for fit against
    the target and its past proposals; pick the smallest safe change; record
    `integrator: {decision: take|queue|reject, reason}` (take = applied,
    queue = deferred, reject = rejected). An applied plan change carries its
    `(mosan: p_...)` pointer.
  - **Test lead call:** if the turn changed code, a rule or balance, run the
    smallest re-test now. Otherwise `next` says no re-test is needed or names
    the next action.
  - **Final state:** while a milestone is current, include the playtester call
    `playtest: {goals, achieved, evidence}` (did this run meet the current
    milestone's `done_when`?) and then the director call
    `director: {decision: advance|hold, reason}` (does the plan move to the
    next step?). `advance` needs `achieved: true`; it marks the current
    milestone done and makes the next open milestone active. Otherwise `hold`
    and fix the gap.
- **Tool versions.** These fields and calls need hub Mosan 0.24.0 and shiplab
  MCP 0.5.0 or later. Restart the MCP clients after an update so the live tool
  schema includes them.

## The four readiness checks

### 1. Playtested

Every final design in the race's line has:

- **Gate 1** (shipyard check): completion >= 75, at least one weapon, gun range
  > 0, no Major/Critical issue, no never-in-range weapon. Run `_runner check`
  and save `shiplab_check_log` gate 1.
- **Gate 2** or the class instrument: arena duel (`_runner arena`) or the class
  flight (fleet, carrier, cargo, station, billet). Save `shiplab_check_log`
  gate 2 with the result path.

Proof: one Gate 1 log and one Gate 2/class flight record for every final
design in the race's pack.

### 2. Enough ships to fill the research path

The picker does the research, so the ship set is the research order.

- **One design on every hull rung** of the race's ladder, from the starting
  hull to the race ceiling. Vanilla ladders are in `pass0-vanilla.md` §2; STSA
  ladders need the mod installed and `scripts/stsa/tech-line.py`.
- **Locked-bill order is the research order.** `UseShipTechProgression`
  (`Ship_Game/AI/Research/ShipTechProgresion.cs`) buys the cheapest locked
  design first, and a design two hull techs out is filtered out of the picker.
  Keep one hull step per design. A wide step is split only by a Pass 4 helper
  that passes the four tests in `race-mod-buildout-plan.md` §6.
- **Roles the fleet builder asks for** where the tree reaches them: freighter,
  colony and construction defaults, carrier (Carriers [3,5] from cruiser
  tier), support (Support [1,2] every tier), bomber (Bombers [1,3]), station,
  platform and shipyard defaults. Name tree limits (for example STSA civil
  above E1; vanilla Opteris has no non-salvage support stock) instead of
  padding.
- **Race default names resolve.** Every design name listed in
  `Races/<race>.xml` resolves to a real design in the pack (or its mod), so a
  new game loads without missing-design errors.

Proof: per race, a table row for each hull rung and role slot naming the
design, locked bill and floor. `scripts/tools/techline.py` (vanilla) or
`scripts/stsa/tech-line.py` (STSA) shows no gap; no design is two hull techs
out; the cheapest locked bill is the next rung.

### 3. Fleet picker works

Two pickers must choose the race's designs:

- **Ship picker / research picker**: `UseShipTechProgression` and
  `PickShipToResearch.FindCheapestShipInList` pick the line in bill order.
- **Fleet picker**: `FleetShips.GetCoreFleet`, `FleetBuildRatios.yaml`
  (Support [1,2] every tier, Carriers [3,5] from cruiser tier, Bombers
  [1,3]), `RoleCounts.CalculateDesiredShips` (cost-blind slots) and
  `RoleData.GetDesignRole` (bomber above 5 % bomb area, carrier above 10 %
  hangar, support above 10 % supply/troop/special; station/platform from
  Role). The picker checks the label, never the modules, so a support design
  must carry the bay or drone its label claims.

Proof: a picker/requisition check or a test game shows the AI researches and
builds the race's designs in bill order, derives the declared roles, and fills
the wanted fleet slots with the pack's designs. Record what the picker picked
and what it skipped.

### 4. Fleet tasks work

The race's ships must work in a fleet, not only in a duel.

- `Fleet.SortIntoFlanks` (`Fleet.cs:397-437`) puts each hull on the flank its
  billet names. `SetAIDefaultTactics` stamps `Artillery` on screen/centre and
  leaves `GuardMode` on the design for left/right/rear. `Fleet.InvadeTactics`
  and `ClearOrders` reset stances on task changes.
- Billets B1–B6 (`skills/fleet-design/archive/SKILL.md` §11): flagship, centre
  battery, screen anvil, flanker, flank support, hangar escort. A billet
  passes when its hull lands in the named flank in >= 6 of 7 seeds, holds its
  stance, loses no more health than the stock hull it replaces, and the
  fleet's kept hulls and kills are not worse than the control when losses are
  priced in production to replace them.
- Instruments: `scripts/fleet-lab/sortcheck.py` (3 s sort read-back),
  `billet_report.py`, `flank_losses.py`, `endgame.py`, and `_runner planet`
  fleet specs (`fleet=clear`, `glass`, `assault`; tasks `ClearAreaOfEnemies`,
  `StrikeForce`, `GlassPlanet`).

Proof: per race, a `sortcheck` read-back for the intended fleet and a fleet
task flight record where the line fires, holds and completes or trades. Any
hull on the wrong flank is refitted or its billet corrected, then re-flown.

## Races that do not research (minor factions)

The Remnant, the Corsairs and the Draugar do not research. They are factions
(`<Faction>1</Faction>` in `game/Content/Races/<race>.xml`; the Remnant has
`IsRemnantFaction`, the Corsairs and the Draugar have `IsPirateFaction`);
Revoran and Unknown are factions too and have no hulls. The four readiness
checks do not all apply to them. Their ships are set ships and event ships.

- **Set ships.** The game spawns them from names in the race XML.
  `Races/Remnant.xml` lists the Remnant design names it uses (`StartingShip`,
  `RemnantFighter`, `RemnantCorvette`, ..., `RemnantBehemoth`); `Remnants.cs`
  (`SpawnShip`, `AddGuardians`) spawns the guardian ships at game creation from
  those fields. `Races/Corsairs.xml` and `Races/Draugar.xml` list the pirate
  names (`StartingShip`, `PirateFighterBasic/Improved/Advanced`,
  `PirateFrigate*`, `PirateSlaver*`, `PirateBase*`, `PirateStation*`,
  `PirateFlagShip`); `Pirates.cs` (`PirateForces`) picks the basic, improved or
  advanced tier by pirate level, and `PopulateDefaultBasicShips` adds the basic
  names to `ShipsWeCanSpawn`.
- **Event ships.** Exploration events spawn ships by name.
  `Outcome.ShipGrants` (`StoryAndEvents/Outcome.cs`) creates a ship for each
  name in `RemnantShipsToSpawn` or `PirateShipsToSpawn` (for example
  `Remnant Inhibitor`, `Heavy Drone`, `Xeno Fighter` in
  `game/Content/Exploration Events/*.xml`).
- **Names are the link.** The code finds the design by its exact name in the
  race XML or the event file. A design with another name is never used. The
  lab designs now are named `LLM Remnant XenoFighter`, `LLM Corsair
  HeavyFrigate` and `LLM Draugar DraugFighter`; these names match no race XML
  name and no event name. The stock designs (`Xeno Fighter`, `Heavy Drone`,
  `Corsair`, `Draug-Fighter`, ...) are the ships the game uses.
- **They can be redesigned.** Redesign the ship on its own hull and keep the
  exact stock design name, so the race XML and the events still find it. Use
  the modules that are mostly theirs: Remnant ships use ancient modules
  (`DarkMatterCannon_1x2`, `RemnantSmallReactor`, `RemnantEngine1`,
  `AncientShield2kw`, `RemnantDrisruptor_2x2`), Draug ships use
  `DarkMatterCannon_1x2` and `RemnantEngine1`, and Corsair ships use their stock
  mix (`LaserBeamTurret2x2`, `MissileLauncher1x3`, `Shield_1KW`, ...).
- **Checks for these races.** No techline, no locked-bill order and no
  research-path proof (m2). The proof instead is: every race XML name and every
  event name resolves to a design, the redesigned design passes Gate 1 and a
  Gate 2 or class flight record (m1), and the race has a written
  classification (bench, stock or pack).

## Current state — 2026-12-23

- **Content:** 314 designs (203 vanilla, 111 STSA), 11 vanilla race folders and
  18 STSA race folders. 13 packs in `ships/packs/` (11 race-line packs,
  `fb-line`, `flank-utility`). 103 vanilla designs have `ShipPackReady=True`,
  0 STSA.
- **Human (Terran):** the combat hull ladder now has a design on all 8 hulls
  (`LLM Terran Gunboat` added 2026-12-23); §11 billets B1–B6 are built and
  flown (B5/B6 in `content/vanilla/human/support/`). 116 human designs.
- **Existing vanilla packs** are validated starters: Gate 1 passed, but not
  every design has a Gate 2/fleet task record yet, and the research-path and
  picker/task proofs are still owed per race.
- **STSA:** mod not installed (`shiplab_mod_detect`: only ExampleMod and
  LLM Ships). 13 in-scope races have 80 designs; 5 dead race folders keep 31.
  No STSA design can be checked or flown until `Mods/Star Trek` is installed.
- **LLM Ships mod** (`mods/llm-ships/`): built 2026-12-20 with 200 designs;
  `content/vanilla/` has 203 now (LLM B5 Flank Support, LLM B6 Hangar Escort
  and LLM Terran Gunboat were added after the build). It ships no utility
  designs, so a normal new game logs missing race-default asserts. Rebuild
  with `scripts/tools/make-mod.py` and cover the race defaults before the
  probe.

## Races and scope

### Vanilla (11 race folders)

| race | line | hulls | designs | pack now | note |
|---|---|---:|---:|---|---|
| Human (Terran) | full | 8 | 116 | terran-line, flank-utility | Human billets B1–B6 built and flown; checks 1–4 owed for the whole pack |
| Kulrathi | full | 7 | 7 | kulrathi-line | checks 1–4 owed |
| Vulfen | full | 7 | 30 | vulfen-line | checks 1–4 owed |
| Opteris | full | 6 | 15 | opteris-line (6 starters + 6 beam refits) | checks 1–4 owed; support slot has no stock bay/drone |
| Cordrazine | full | 6 | 7 | cordrazine-line | checks 1–4 owed; Polaron store gate on small hulls |
| Draylok | full | 6 | 6 | draylok-line | checks 1–4 owed |
| Pollops | full | 6 | 6 | pollops-line | checks 1–4 owed; Polaron store gate on small hulls |
| Ralyeh | full | 6 | 6 | ralyeh-line | checks 1–4 owed |
| Remnant | bench | 1 reachable | 6 | remnant-line | minor faction, no research; set/event ships by name (see "Races that do not research"); secret-tech signature; bench only, do not price a line on secret tech |
| Corsairs | short (ceiling) | 2, no unlock tech | 2 | corsair-line | minor faction, no research; set/event ships by name (see "Races that do not research"); stock/bench; do not pad |
| Draugar | out/short | none unlockable | 2 | draugar-line | minor faction, no research; set/event ships by name (see "Races that do not research"); fighters only, no unlock tech; stock/bench |
| Revoran, Unknown | out | 0 | 0 | none | no hulls |

### STSA (needs `Mods/Star Trek` installed)

In scope, 13 races / 80 designs: StarFleet, Human, Vulcan, Vulfen (6 each);
Klingon 7; Romulan 6; Cardassia 8; Dominion 6; FreeBorg 8; Cordrazine 6;
Corsairs 2; Orion Syndicate 2; Species8472 11.
Bench/out: Remnant (bench), Draugar (out), Unknown (out). Five crawl folders
(Draylok, Kulrathi, Opteris, Pollops, Ralyeh; 31 designs) are 0014 leftovers
for races 0017 removed; they are not a line.

STSA packs use `ships/packs/stsa-<race>-line/` and `ModName=Star Trek`.

## Stage 1 — Finish and prove each race (milestones m1–m4)

Stage 1 is the four readiness milestones, worked in order: m1 playtest every
race line, m2 fill every race research path, m3 prove the fleet picker, m4 prove
fleet tasks. Work the current milestone only; all four must be done before
Stage 2 starts. Within a milestone, order the races: vanilla full lines first,
then short/bench races as records, then STSA when `Mods/Star Trek` is installed.
Minor factions (Remnant, Corsairs, Draugar) follow "Races that do not research":
no research path, set/event ships found by their stock design name.

- **m1 — Playtest every race line.** Audit each line (hull ladder, current
  designs, pack membership, missing rungs and roles; use `pass0-vanilla.md`,
  `ships/RACE-SCHEME.md`, `ships/packs/<race>-line/README.md` and
  `ships/README.md`). Playtest every final design: Gate 1 (`_runner check` +
  `shiplab_check_log`) and Gate 2 or the class flight (`_runner arena` or the
  class instrument + check log). List missing rungs and roles for m2; do not
  build them here. Classify bench/short races in writing. For minor factions
  (Remnant, Corsairs, Draugar), audit the race XML names and event names and
  keep the stock design name (see "Races that do not research").
- **m2 — Fill every race research path.** Build the missing rungs, helpers or
  roles found in m1 with `scripts/tools/mkdesign.py` (vanilla) or
  `scripts/stsa/shiplayout.py` (STSA); pass Gate 1 and Gate 2 on every new
  design; update the pack spec. Prove the ladder, locked-bill order and role
  coverage with `techline.py` / `tech-line.py`. Re-check Gate 1 and derived
  roles over the final race set. For minor factions, replace the techline
  proof with the name and spawn check in "Races that do not research".
- **m3 — Prove the fleet picker.** Run the picker/requisition check (or test
  game) for each race and record what the picker picked and skipped.
- **m4 — Prove fleet tasks.** Run `sortcheck` and the fleet task flight for
  each race; refit or correct the billet of any hull on the wrong flank, then
  re-fly.

Exit criteria for Stage 1: m1–m4 are done; every in-scope race has a proof row
for checks 1–4; bench and short races have a written classification instead of
a forced full pack.

## Stage 2 — Create the ship pack for each race (milestone m5)

When milestones m1–m4 are done (every in-scope race passes checks 1–4):

- Put its final designs in `content/<content>/<race>/<cluster|role>/designs/ships/`
  and its pack in `ships/packs/<race>-line/` (`README.md` + `*.spec.json`);
  STSA packs go to `ships/packs/stsa-<race>-line/` with `ModName=Star Trek`.
- Set `ShipPackReady=True` only on the final pack designs. Run
  `scripts/tools/tag-designs.py`, rebuild `viewer.html` with `build-site.py`,
  and update the `ships/README.md` counts and pack table.
- Build the pack mod and test a new game: no missing-design asserts, every
  `Races/<race>.xml` default resolves, every design loads. `make-mod.py`
  builds the LLM Ships test mod; keep the `content/` source untagged, and put
  `ModName=` after `Hull=` (the parser filter rule).
- Update the Mosan ship/check records (design state, notes, pack decision).

Exit: one pack per in-scope race (bench/short races have a bench record if the
tree cannot reach a line); every pack loads; `ships/README.md` lists them.

## Stage 3 — Full empire probe game (milestone m6)

After all race packs are ready, run the AI-only full-game probe with the pack
mod. This is the probe in `AI_Prompts/ai-only-game-probe.txt` (Kind C look
only, or Kind B against a base arm); the player is locked out and the AI
empires play saved galaxies to the end.

- **Instrument:** `UnitTests/Probes/AiGameProbe.cs`, `UnitTests/Probes/ai_probe_compare.py`,
  `AI_Prompts/ai-only-game-probe.txt`. The local telemetry copy
  `/mnt/fire/StarDrive-telemetry/UnitTests/Probes/AiGameProbe.cs` adds
  score/tech columns and `designs.tsv` (per empire/design: hull, role,
  turns_seen, lost, lost_str, sections_lost, lost_per_100turns). Run the same
  probe code on every side.
- **Setup:** work in a git worktree outside the StarDrive checkout; never build
  or run while StarDrive is open. Build with
  `dotnet build UnitTests/SDUnitTests.csproj -c Release -p:Platform=x64`;
  copy untracked native files (at least `game/SDNative.dll`); put the pack mod
  in `game/Mods/<name>`; use `PROBE_MOD="<name>"`. Save saves and results in
  one folder outside the repo. Do not commit saves, results or probe changes.
- **Generate galaxies once:** `PROBE_MODE=generate PROBE_SAVES=<abs> PROBE_MOD="<name>"`
  (defaults: 5 AI empires, Medium galaxy, Brutal; 5 galaxies are enough for
  Kind C). Set `PROBE_PLAYER` to a race not measured.
- **Calibrate first:** one galaxy for 1,000 turns or 15 minutes, into its own
  `PROBE_OUT`. Report time per 50 turns and check the samples and errors.
  **Ask Danny before the calibration run.**
- **Full run:** `PROBE_MODE=run PROBE_ARM=<arm> PROBE_SAVES=<abs> PROBE_OUT=<abs> PROBE_MOD="<name>" PROBE_TURNS=1500 PROBE_FPS=20 PROBE_SAMPLE=10 PROBE_LIMIT=900 PROBE_THREADS=4`
  with `dotnet test UnitTests/SDUnitTests.csproj -c Release -p:Platform=x64 --no-build --filter "FullyQualifiedName~AiGameProbe"`.
  **Ask Danny before the full run.**
- **Outputs:** `summary.tsv`, `samples.tsv`, `progress.tsv`, `errors.tsv`,
  `warnings.tsv` (plus `designs.tsv` from the design-stats probe);
  `python3 UnitTests/Probes/ai_probe_compare.py <out> <arm>` (one arm) or
  `base new` (two arms). The sim is not deterministic: pair galaxies and
  treat a difference under 2 standard errors as no difference; trust
  differences that agree with each other.
- **Extra ship measures:** ships built per design, designs researched/unlocked
  by turn 500, per-design losses, lost strength and sections lost. Add them
  identically to the probe in the run worktrees if the design-stats copy does
  not already have them.

Exit: the calibration and full run finish on the complete pack mod; outputs
are stored and readable; `errors.tsv` and `warnings.tsv` are reviewed. After
the run, remind Danny that loading the probe content changes the selected mod
in the user config, and offer to remove the worktrees.

## Stage 4 — Check the ship results in the full game (milestone m7)

Read the probe outputs for the ships, not only the empire totals.

1. **Research path:** techs unlocked and every pack design's first appearance
   follow the planned locked-bill order; no rung is skipped and no design is
   filtered out.
2. **Build and use:** each pack design is built and used (design rows with
   turns_seen > 0; ships built per design). List any design never built.
3. **Fleet picker and roles:** each design appears in the role the pack
   declares (design role rows; fleet metrics `fleets`, `kept`, `share_task`,
   `share_idle`, `share_pool`); carrier, support and bomber slots are filled by
   the intended ships.
4. **Fleet tasks:** `share_task` is active, `tasks_waiting` is low, and fleets
   fight and complete tasks; read per-design losses and lost strength.
5. **Errors and warnings:** list every message with its count and the games it
   appeared in. Missing race-default designs, content errors or load failures
   block the check.
6. **Verdict per race:** name the ships seen, what they did, what failed, and
   the fix. Feed any failure back to that race's Stage 1 check and re-run the
   check after the fix.

Exit: a written report on the full-game ship results, one section per race,
with a pass/fix verdict and the next action.

## Blockers and decisions to make

- **STSA mod is not installed.** STSA races stay at "no check, no pack" until
  `/mnt/fire/StarDrive/game/Mods/Star Trek` exists (deferred proposal
  `p_mxzy5obw_c72587`), or Danny picks a vanilla race to start next.
- **LLM Ships mod is stale and thin.** It has 200 designs against 203 in
  `content/vanilla/`, and no utility defaults. Rebuild and cover the race
  defaults before the full probe.
- **Bench/short races** (Remnant, Corsairs, Draugar): they do not research;
  their ships are set and event ships found by exact design name, and they can
  be redesigned under the stock name with their own modules (see "Races that
  do not research"). Still open: decide whether each gets a bench pack, a stock
  pack or no pack. Do not fake a research line the tree cannot reach.
- **Role coverage** (carrier, support, bomber) is part of the research-path
  check because the fleet picker wants those slots. Build only where the tree
  unlocks them, and record the tree limit otherwise.

## Milestones (Mosan state)

Current milestone: **m1** (active). m2–m7 are open. Status and role calls live
in Mosan state; update them with `shiplab_state` and `mosan_state`. Each
milestone's `done_when` is the proof that must pass before it can be marked
done and the next open milestone made active. Stage 1 = m1–m4; Stage 2 = m5;
Stage 3 = m6; Stage 4 = m7. For minor factions (Remnant, Corsairs, Draugar),
the m2 research-path proof is replaced by the name and spawn check in "Races
that do not research".

| id | status | milestone | done when |
|---|---|---|---|
| m1 | active | Playtest every race line | Every final design of each in-scope race has a Gate 1 check log and a Gate 2/class flight record; bench/short races have a written classification. |
| m2 | open | Fill every race research path | Per race, every hull rung from the race ladder has a design; locked-bill order is the research order; one hull step per design; techline.py or tech-line.py shows no rung gap; every design added in m2 has a Gate 1 check log and a Gate 2/class flight record. |
| m3 | open | Prove the fleet picker | A picker/requisition check or test game shows each race's designs are researched in bill order, derive their declared roles, and fill the wanted fleet slots. |
| m4 | open | Prove fleet tasks | Per race, sortcheck puts every billet hull in its named flank in >= 6 of 7 seeds and a fleet task flight fires, holds and trades or completes. |
| m5 | open | Create a ship pack for each race | Every in-scope race has ships/packs/<race>-line/ README and specs, designs at ShipPackReady=True, updated ships/README.md, and a pack mod that loads a new game with no missing-design errors. |
| m6 | open | Run the full empire probe game | Calibration and full AiGameProbe run finished on the pack mod; summary/samples/progress/errors/warnings TSVs and ai_probe_compare.py output stored outside the repo. |
| m7 | open | Check ship results in the full game | A written per-race report names designs researched, built, used and lost, picker order, errors/warnings and the fix list; failures are fed back to Stage 1. |
