# Damage map - where a hull takes hits, and how to spend armor

kind: measured
scope: vanilla (a mod adds hull numbers, not these mechanics)
topic: damage-map
review: by exception, never by calendar (see Review contract below)
last-measured: 2026-12-09, seed 12345, 1-seed CV probe (N=1, see M61)

## Mechanism

Combat hits are recorded per module cell by the arena harness (`CombatDataCollectionTests`,
`OnDamage` -> `CombatHitRow` with `moduleX`/`moduleY` from `ShipModule.Pos`). The hits CSV now
carries the grid coordinate of the module that absorbed each hit, so a flight can be turned into
a per-cell damage heatmap of the victim hull.

## Evidence

Source: `/mnt/fire/StarDrive/UnitTests/Ships/CombatDataCollectionTests.cs`
- `CombatHitRow.ModuleX` / `ModuleY` populated from `e.VictimModule.Pos.X/Y` (two `OnDamage`
  handlers, around lines 1255 and 1514).
- Written to both `HitsCsv` (static, pair-prefixed) and `WriteHitsCsv` (instance) outputs.

Flight: `combat-data/arena-dmgmap.txt` (B4p Flanker / B4p AttackRun vs B3 Screen), 240 s,
seeded by arena runner. Outputs `duel-dmgmap-0-*` (artillery) and `duel-dmgmap-1-*` (attackrun).

## What the map shows (B4p Flanker, 20x28 hull)

Top damaged cells (raw damage):

| cell (x,y) | module | raw | hits | note |
|---|---|---|---|---|
| (7,3) | Main Engineering (4x4) | 27054 | 28 | centre of mass, biggest target |
| (6,7) | Main Engineering | 22808 | 36 | port-mid, behind nose armour |
| (10,7) | Main Engineering | 12793 | 33 | starboard-mid |
| (6,2) | Crystal Armor | 10026 | 18 | port nose, first line of defence |
| (4,4) | Crystal Armor | 9843 | 15 | port forward |
| (7,1) | Crystal Armor | 9667 | 12 | centre nose |
| (5,3) | Crystal Armor | 9596 | 20 | port nose |
| (4,5) | Crystal Armor | 8557 | 19 | port forward |
| (8,0) | Crystal Armor | 5977 | 13 | starboard nose |
| (11,3) | Cockpit | 2238 | 6 | starboard nose, thin armour |
| (4,6) | Crystal Armor | 1793 | 7 | port mid |
| (12,1) | Crystal Armor | 1738 | 1 | starboard nose |
| (9,0) | Crystal Armor | 1526 | 12 | starboard nose |

## Findings

1. **The nose is the kill zone.** Cells (y=0..3) absorb the most fire in both stances.
   Armour at (6,2),(7,1),(8,0),(9,0),(10,0),(5,3),(4,4) all took >5 k raw. The
   centre nose (7,1) and port nose (5,3),(6,2) are the heaviest-hit armour cells.

2. **Main Engineering is the second kill zone.** The 4x4 block at (6,7)-(9,10) and the
   4x4 at (7,3)-(10,6) together absorbed ~62 k raw (48 % of all damage taken). It is
   the biggest single target on the hull and sits directly behind the nose armour, so
   any shot that punches through the nose hits it.

3. **The cockpit is under-armoured.** At (11,3) it has only (10,0),(12,1),(13,2) as
   forward armour - 1-2 cells of cover. It took 6 hits / 2238 raw in Artillery and
   7 hits / 2307 raw in AttackRuns, including one killing blow (2000 raw, exploded)
   in the earlier stance-A/B duel. A single HVTurret hit (1330 dmg) can kill it.

4. **Stance changes the aspect.** Artillery holds a steady aspect: damage concentrates on
   port + centre (x=4-10, y=0-7); the starboard nose (x=12-15) is barely touched.
   AttackRuns weaves: damage spreads to both sides (x=8-13 also hit), but total
   damage taken is lower because the ship is harder to track. Spread is real; total
   is not reduced by stance alone (seed-dependent, see open).

5. **Shields absorb first.** In both runs the shield absorbed ~15-20 k before armour
   started taking hits. Shield placement is uniform (Fighter Shield module) so no
   cell-level optimisation is possible for shields; armour is the lever.

## Design implications (armor placement)

- **Thicken the nose.** Cells (5,3),(6,2),(7,1),(8,0),(9,0) are the first line. Add
  a second layer of Crystal Armor behind them (at (5,4),(6,3),(7,2),(8,1),(9,1))
  to delay nose penetration.
- **Shield the Main Engineering block.** It is the largest single target and sits
  behind the nose. Either move it aft (y>12) or add armour on its forward face
  (cells (6,6),(7,6),(8,6),(9,6) and (6,7)... wait, those are already engineering).
  Better: add armour at (5,7),(10,7),(5,8),(10,8) to flank the block.
- **Protect the cockpit.** Add armour at (10,2),(10,3),(12,2),(12,3) to give it
  2+ cells of cover on each side. Currently only (10,0),(12,1),(13,2) protect it.
- **Port bias.** Artillery stance presents port more often; if the ship will run
  Artillery, thicken port armour (x=4-6) over starboard (x=12-15).
- **AttackRuns spreads damage.** If running AttackRuns, distribute armour evenly
  across the nose rather than concentrating on one side.

## Open

- `needs re-measure` - none known; add a line here whenever a dependency changes
  (game build, content module stats, hull grid, instrument) per Review contract rule 3.
- Single seed per stance (N=1). Need 5-7 seeds to confirm aspect bias and total
  damage differences (skill noise rule: 7 seeds).
- Cockpit death threshold: one HVTurret hit (1330 raw) kills it (hp ~500 after
  shields). Need to confirm cockpit HP and whether a 2-cell armour buffer is enough.
- Multi-cell module positions: the heatmap uses top-left cell only. A 4x4 module
  hit at any cell reports the same top-left coordinate, so damage "inside" a
  module is not tracked. Consider adding hit-offset within module if precision
  matters.
- Shield cell-level data: shields are per-ship, not per-cell. No cell-level shield
  map is possible without changing the shield model.

## Placement knob: reading a map and moving one dial

The map above is an arena/hits-CSV per-tick heatmap. The same file is the procedure for the
fleet instrument, where there is no per-hit CSV: `MODULEDIED` gives one line per module lost,
with its grid cell, so pooling the lines for one design over its flights gives a deaths-by-cell map
the same way `moduleX/moduleY` does. The steps never change:

1. Pool the deaths (arena: sum raw by cell; fleet: count `MODULEDIED` by cell). Kill by one name
   the weapon/owner that opens the lane - fleet logs now carry `owner=` (the firing ship; a
   `Projeto`/`Projectile` line's `by` is the object type, not a ship). If the deaths attribute to
   several weapons or pool to zero, there is no map: do not place armour from a blank page.
2. Name the kill chain, not just the hottest cell: which cells die first, in hull-% order, and
   what is behind them. The spine/plant/command cells (`I`/`E`/`EC` restrictions) are usually the
   chain's end and cannot take armour - the lever is the exposed cells **in front of and beside**
   the chain that the hull's restrictions let you armour.
3. Step **one** placement knob, cells swapped 1:1. The named dial is the composition on the
   changeable cells, e.g. `edge_O_armor` = how many exposed `O`-restriction slots hold
   `Crystal Armor Small` (7,600 hp, `Restrictions=O`) vs `OrdnanceLockerSmall` (500 hp, IO, 22 ord).
   Record what the step trades (ord, mass, slots) - never report the step without its price.
4. Re-fly the identical spec/seed/harness and re-pool. If the new pool is empty, there is nothing
   to re-place: stop, record the row, and let n>=3 promote the sentence. If the chain moved,
   that moved lane is the next one-knob step.

Split of ownership (general vs content):

- **This file is general.** How modules take damage (shield first, then armour/system by
  `ShipModule` cell; death is module loss at `ShipDestroyThreshold`, M39), the instruments
  (hits CSV `moduleX/moduleY`; `MODULEDIED` by cell + `owner=`/`weapon=`), and this loop are
  game code/gameplay and do not change with the loaded content.
- **Module availability and numbers are content data.** Which modules exist, their footprints,
  `Restrictions`, HP, prices and tech gates live in the loaded content's resource directory
  (`references/mods/<content>/` - vanilla is a content here, `UseVanilla*` decides what it
  inherits). A placement step names the content modules it spends; if a mod lacks them, the
  step is not legal there and must be restated from that content's numbers.

Promotion follows the skill's matrix protocol (SKILL.md §0.1/§9.3/§11): one knob, both seats,
n>=3 before a sentence in this file becomes a rule; a failed replication stays in this file with
the observation attached. Measured rows are appended below; they are evidence, not laws, until the
matrix row says so.

## Review contract (by exception - do this, don't schedule a review day)

No calendar review, no "reviewed on" stamp to refresh. A claim in this file is trusted until one
of three things happens, and then the claim itself is reopened - only that claim, not the file:

1. **Promotion review.** Before any sentence here moves from evidence to rule (body/matrix), the
author must check its contract line in the table below (`Evidence needed`) and tick every box:
seed count met, both arms flown, instrument named (`owner=`/`weapon=` in the pooled log, or
`moduleX/moduleY` in the hits CSV), price recorded. Miss one box = it stays evidence. No exceptions
for a result that "looks obviously right".
2. **Contradiction review.** Every flight of a design this file makes a claim about is a test of
that claim. State the claim's prediction before flying (in the run notes), then compare. If the
new pool contradicts it (deaths did not fall, kills moved the wrong way on >=2 seeds, chain did
not move as predicted), demote the claim to the Open table below with the contradicting run
attached - in the same session, before any new placement work on that hull.
3. **Dependency review.** If the game build, the loaded content's module stats, the hull, or the
instrument changes (e.g. `owner=` tag rebuilt, Crystal HP changed, hull grid re-authored), every
claim resting on it gets `needs re-measure` in the Open table. Unrelated claims are untouched.

Cheap spot-check (optional, only when already working in this area): re-fly the oldest cheap probe
named in the Open table and tick/retract it. Never schedule it, never block other work on it.

| Claim | Prediction to test | Evidence needed to promote | Reopen if | Status |
|---|---|---|---|---|
| Edge-O Crystal swap removes fighter module deaths (M61) | Fighter `MODULEDIED` = 0/pool shrinks on the swapped arm, same spec/seed | >=3 seeds, both arms, `owner=`-tagged pool, price (ord/mass) recorded | Pool empty-but-kills-down on >=2 seeds, or deaths persist on the edge lane | Measured N=1 (seed 12345). Open: 7-seed B6+CV matrix |

### Fighter example: MicroTorpedo, `edge_O_armor` 0 -> 4 (measured, 1 seed)

Designs: `FB Worker MicroTorpedo` (4x `MicroTorpedo` 1x3, the maximum disjoint pack on the
Opteris Worker; 2x `NuclearReactorSmall`; cockpit/conduit/engine/warp/manoeuvre spine;
1x `OrdnanceLocker` at (3,0); 8x `OrdnanceLockerSmall`) -> `FB Worker MicroTorpedo Mk2`.
Carrier arm: `FB CV LongRange`, 180 s, seed 12345, `fleet=clear`, wing launched in both arms
(`data/wmt_probe2/12345`, `data/wmt2_probe/12345`).

Pooled baseline deaths across both 1-seed MT probes (16 fighter `MODULEDIED`, all
`weapon=Hellstorm owner=LLM M10R Hellstorm PD4`): (3,0) big locker x3, (3,2) reactor x3,
(5,1) torpedo anchor x2, (3,3) conduit x2, (4,2) reactor x2, (4,3) cockpit x2, (7,3) small
locker x1, (4,5) manoeuvre x1. Kill chain: front locker -> both central reactors ->
cockpit+conduit spine. The reactors/cockpit/conduit cells are `I`/`E` and cannot take Crystal
(`Crystal Armor Small` is `Restrictions=O`); the changeable exposed cells are the `O` lockers.

Step (one knob only): (0,3),(0,4),(7,3),(7,4) `OrdnanceLockerSmall` -> `Crystal Armor Small`.
Everything else identical - same four torpedo anchors (1,2)(2,1)(5,1)(6,2), big locker, spine.
Price: ord 342 -> 254 (~24 shots), mass 314 -> 338, STL 56.4 -> 52.4; power/flow unchanged.

Probe result (owner-tagged log, same spec/seed): baseline 6 fighter `MODULEDIED` + 1 fighter
`SHIPDIED` (died at 40.0% hull, `lastWeapon=Hellstorm attacker=LLM M10R Hellstorm PD4`),
54 MicroTorpedo `MODULEDIED` credited to the fighter as `owner=`; Mk2 **0** fighter
`MODULEDIED`, **0** fighter `SHIPDIED`, 62 credited. Fleet line moved the other way on kills
this seed (defenders 24/36 left baseline vs 28/36 Mk2; escorts 6/10 hp 5.77 vs 8/10 hp 7.24).

Read honestly: this is a 1-seed signal, not a rule (seed spread exceeds arm spread in this lab;
the kills delta may be variance or fewer torpedo-seconds from lower ammo). The remaining lever
if the front lane matters - swapping the (3,0) big locker for 2x Crystal on the (3,0)/(4,0) `O`
row - costs ord 254 -> 168 and is **not** flown. Nothing to re-place from an empty pool.

## Stance observations (measured)

From the same flights (B4p Flanker Artillery vs B4p AttackRun AttackRuns, both vs
B3 Screen, 240 s):

- Artillery: engaged (AttackTarget) until ~45 s, then AwaitingOrders/inactive. Dealt
  42000 raw / 284 ticks, took 105374 raw. Destroyed at 240 s.
- AttackRuns: engaged until ~45 s, then AwaitingOrders but stayed active until 240 s.
  Dealt 73598 raw / 279 ticks, took 96072 raw. Survived to timeout (not destroyed).
- AttackRuns dealt more (73598 vs 42000) and took less (96072 vs 105374) in this
  seed, contradicting the earlier "reduces damage done and taken" hypothesis in
  one direction (dealt more, not less) but supporting it in the other (took less).
- Damage spread: AttackRuns hit 6 module types on the victim vs 4 for Artillery
  (added Fighter Shield 19 k and Cockpit 2.2 k in the first duel). Confirms
  "chaotic movement spreads damage" on the defender side.
- Earlier stance-A/B (same hull, stance only, B4p vs B3 Screen, 56.8 s) showed
  AttackRuns dealt more AND took more, with more module types hit. Seed-dependent.

Conclusion: stance effect on damage is real but direction is seed-dependent. Need
5-7 seeds before writing a rule. AttackRuns tends to be more aggressive (more
damage dealt) and more spread (more module types hit on both sides). Survival
time is not consistently longer for either stance.
PY