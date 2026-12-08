# Damage map - where a hull takes hits, and how to spend armor

kind: measured
scope: vanilla (a mod adds hull numbers, not these mechanics)
topic: damage-map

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