# Duel data as a graph: the shape

Nodes are **ship designs**, keyed by **role + stance + pile** - not by hull, because role normally
includes the hull (a capital design is built on a capital hull) and because the role is itself a
function of the pile. `tools/roleof.py` ports the game's `RoleData.GetDesignRole()`; `signature.py`
exposes `module_signature()` (no hull, no role) and `role_signature()`.

There are **two** relations, and only one of them is a fight:

- **Fights** (`edge_index` below): a schedule, one directed edge per flight.
- **Success** (`tools/success.py`): module pairs ranked by lift over winning piles, role stripped.
  Two modules that win together are adjacent even if they never shared a map. There is no starting
  adjacency in the fight graph, and none is wanted - see "Adjacency is success, not distance".

Edges are **fights**. One arena index is not a table of
independent battles, it is a batch of edges over a shared node set — which is exactly
what a graph net (or a two-tower model, or a pairwise ranker) consumes.

```
        design_i  --(fight, outcome)--> design_j
        design_k  --(fight, outcome)--> design_j
```

One fight gives one **directed** edge `a -> b`. Do not emit both directions: the mirror
fight was never run, and inventing it teaches the model that `p(a beats b) = 1 - p(b beats a)`,
which the data does not support (attacker/defender sit in different empires, start facing
each other, and the timeout is one-sided).

## Tensors

| array | shape | dtype | meaning |
|---|---|---|---|
| `x` | `[N, 36]` | float32 | node features, one row per design |
| `edge_index` | `[2, E]` | int32 | `[attacker_ids, defender_ids]` |
| `edge_attr` | `[E, 11]` | float32 | matchup features for that ordered pair |
| `y` | `[E, 7]` | float32 | outcomes; `NaN` where not observed |
| `node_names` | `[N]` | str | design name per row |

`N` is the size of the design pool, not the number of fights. A 5,000-fight run over two
designs is `N=2, E=5000` — one node pair, 5,000 observations on one edge.

## Node features (`x`)

Computed from the `.design` file plus `catalog.txt`, so a design that never flew still has
a vector. All are scale-free or log-scaled; see `FEATURES` in `tools/nnshape.py`.

- **Size / cost**: `log1p` of cost, mass, hull hp, shield hp, armour hp; cell count; module count.
- **Efficiency**: hp per 1,000 cost, shield-to-hp, armour share of hp.
- **Offence**: total dps (÷1000), dps per cost, max range, dps-weighted mean range,
  and the dps **share** in each damage family:
  `kinetic, energy, beam, plasma, explosive, guided, pd, other`.
- **Logistics**: ordnance use per second, power use per second, thrust per mass.
- **Defence**: area-weighted resistances for `kinetic, energy, plasma, beam, explosive`,
  shield recharge, max deflection.
- **Shape**: fraction of cells that are armour / shield / weapon / engine.

Damage families are assigned by first match on the module's tags, so a beam is `beam` and
never also `energy`; `cannon` is a delivery mechanism and is not a family. Guided covers
missiles and torpedoes; `pd` is weapons whose primary job is interception.

Numbers come from the `.design` file plus `catalog.txt`, so a design that never flew still
has a vector. The catalogue can lag a content change: the stock `Talon mk1-a` sums to
121,400 hull hp here against 145,680 in flight. Where a full-mode pair json exists, its
`ShipA`/`ShipB` snapshot overrides cost, mass, hull hp, shield, armour hp and thrust
(`--no-snapshots` keeps the derived values instead). Lite runs have no snapshot, so refresh
the catalogue with the runner's `dump` mode before building a set from lite data.

## Edge features (`edge_attr`)

Signed, attacker-minus-defender: Δ cost, Δ mass, Δ effective hp, Δ dps, Δ max range.
Then the interaction terms, which are the reason to model this as a graph at all:

- `eff_a` = A's dps discounted by B's **resistances, family by family**
  (`effective_dps`), and `eff_b` likewise,
- `eff_share_a` = `eff_a / (eff_a + eff_b)`,
- `log_eff_ratio`,
- Δ point-defence share (PD is what blunts missiles/torpedoes),
- Δ effective hp per cost.

These make "kinetic guns into ceramic armour" and "beams into shields" separable without
the model having to relearn the damage table from 200 rows.

## Targets (`y`)

| column | meaning | notes |
|---|---|---|
| `win_a` | 1 / 0 / NaN | a kill, or a 10:1 damage standoff; `NaN` only on an even trade at the cap |
| `timeout` | 1 if the cap was hit | 8–11 % in lopsided star runs, **32 %** when all-pairs; no longer means undecided |
| `hp_frac_a`, `hp_frac_b` | health fraction at the end | needs full-mode per-pair json |
| `log_dealt_per_cost_a`, `log_taken_per_cost_a` | `log1p(damage ÷ cost)` | available in lite mode |
| `log_hits` | `log1p(damage ticks)` | available in lite mode |

A cap hit is not an automatic `NaN`. If one side had dealt at least 10x the other's damage when
time ran out, the harness names it the winner (`StandoffWinner`), so `win_a` is 1 or 0 while
`timeout` is also 1 — the two columns answer different questions now (`timeout` = how the flight
ended, `win_a` = who was winning). On a 200-flight sample at the 120 s cap that settled 99 of 167
timeouts (49 attacker, 50 defender) and left 68 as even trades. The stricter "took no damage" test
settles 87, so the 10:1 ratio settles a little more while still handling zero without a special case. A pair where
neither side landed a shot stays `winner: none` / `win_a: NaN` and is flagged `no_engage` — that is
a design or approach bug, not a draw to average over.

The index's per-pair `duration` is the **arena** clock (every pair reports 90 s whether it
ended at 12 s or 90 s), so it is not a fight-length target. Use `log_hits`, or the samples
csv from a full-mode run. The csv also carries `no_engage` (1 when the pair exchanged zero
damage ticks); those flights are broken, not draws — drop them before training (40/1,200 =
3 % in the all-pairs run below).

**Train on `hp_frac_b` as the primary head, not `win_a`.** Two identical 250-fight runs
disagreed on 58/250 labels and 45 of those were timeout↔win flips at the cap; decisive
outcomes flipped only 10/250. `hp_frac` moves continuously through those flips, so it is a
far lower-variance target, and `win_a` is available as a second head on the decisive subset.

## The pool: what "each node a different design" should mean

`tools/nnshape.py plan` prints this matrix. Hull × primary weapon family × defence, not a
blend grid around one centre — the point is to cover **the weapons that exist**:

- 6 hulls: Litving (corvette), Type V (corvette), Metving (frigate), Talon (frigate),
  Storving (cruiser), Dodaving (battleship).
- 8 weapon families: kinetic cannon, beam, energy cannon, plasma, missile, torpedo, EMP, PD.
- 3 defences: ceramic plate, shields, mixed.

= **144 designs**, 10,296 unordered matchups. At 20 reps that is 205,920 flights, ≈30 min
of simulation at the measured 114 flights/s (8 chunks of ~250 in parallel). A cheaper first
cut is 6 hulls × 6 families × 2 defences = 72 designs → 2,556 matchups → 51,120 flights at
20 reps, ≈7.5 min.

Designs also carry a **cost band** (the era gate in `grid.py`): gate each module against
`era-human.json` so the pool is legal at one era, or hold cost constant across the pool so
the model is not just learning "more cost wins". Both matter more than node count: 1,365
stock designs give a held-out set for free, since features need no simulation.

## Adjacency is success, not distance

A fight pair is adjacent because a spec scheduled it. That is a property of the run, not of the
ships, and it is why a design that never met a design can still be informative about it.
`tools/success.py` builds the relation the net should learn:

    python3 tools/success.py --edges set.edges.csv --pool pool-full.json --win 0.6 --min-flights 3

Winners are projected onto their piles with role stripped, **grouped by stance first** - the
signature is `stance + pile`, because the same modules brawling and kiting are different ships - and
each module pair gets support (winning designs holding both) and lift
`P(a and b) / (P(a) P(b))`. Lift > 1 = win together, lift < 1 = alternatives. The tool also reports
module x stance lift, i.e. whether a module only wins because of the distance its design fights at.
When pairing has no signature to match, `arena-spec.py --match sig` falls back to any design with the
same role. Verified on a planted rule over 810 synthetic flights: 44 designs cleared 60% and the
rewarded armour + kinetic pair ranked 2.3-2.8 while always-present modules (Armour, Engine, Plant,
Conduit) sat at 1.00. Use it beside the fight graph, not instead of it: the fight graph says how a
pair trades, the success graph says which parts belong together.

## Who each design fights (the anti-anchor rule)

A design that only ever meets one ship learns to beat that ship. Measured directly:
6 designs × 30 ordered matchups × 40 reps = 1,200 flights (`combat-data/nn-spread.txt`,
index `arena-nnspread-20261127-070428.json`), 814 decisive / 386 timeouts.

| rank the other 5 by their record against… | Kendall τ vs all-pairs ranking | scout's best | actual best |
|---|---|---|---|
| AI G1 V7 | +1.00 | AI G2 V1 | AI G4 V0 |
| AI G1 V8 | +0.78 | AI G4 V0 | AI G4 V0 |
| AI G2 V1 | +1.00 | AI G1 V8 | AI G4 V0 |
| AI G2 V8 | +1.00 | AI G2 V1 | AI G4 V0 |
| AI G4 V0 | **+0.00** | AI G1 V8 | AI P2 Anvil |
| AI P2 Anvil | +0.71 | AI G4 V0 | AI G4 V0 |

Four of six single-opponent scouts named the wrong design, and one anchor carried no
ranking information at all (everything loses to it). Strength is opponent-specific: across
its five opponents `AI G2 V1` went 0–100 %, `AI P2 Anvil` 0–100 %, `AI G1 V8` 2–100 %.

So:

1. **All-pairs, no anchor.** Every design meets every other design. Eight of the nine runs
already on disk are star topologies (`X vs Talon mk1-a`); that shape produces a ranking
against one ship, and is what the 76 prototype designs were bred on.
2. **Keep opponent features on the edge.** `eff_a`/`eff_b` are what let the model represent
"beats this one, loses to that one" instead of averaging into a single strength number.
3. **Split by design, not by fight.** Hold out entire designs (and all their edges); never
leave some reps of a held-out pair in train. A random fight split leaks the opponent.
4. **Hold out a family too.** Test on missile/torpedo opponents with every missile/torpedo
edge removed from train — that is the transfer test that exposes anchor tuning.
5. **Don't breed outside the support.** If designs are then optimised against the model, the
result is only valid inside the pool: the net has never seen a hull or family you did not
simulate, and a red-queen cycle will walk straight off that support.

All-pairs also raises the timeout share (32 % vs 8–11 % in the lopsided star runs), which is
the second reason `hp_frac` is the primary head. The original cause was the start distance: at
24,000 (max sensor range) a capital ship needs ~270 s of empty-sky closing before a shot is
possible. Since 2026-11-27 a pair starts 10,000 units apart hull-edge to hull-edge plus both hull radii
(`ApproachRange` in the harness) - the band the long mounts live in (BigCannon 12,500, QTCannon
12,000, beams 11,000), so both sides start inside their own reach. A 200-flight probe at that
distance ran start ranges 10,238-11,208, 8/200 zero-damage and 161/200 decisive.

## Budget and repetitions

Edge-level precision at `p ≈ 0.88`: ±4.0 pts at 250 flights, ±2.0 at 1,000, ±0.9 at 5,000 —
but that is for *one* matchup. Across 2,556 matchups with 20 reps each, the per-edge
uncertainty is ±0.2 on the win rate near 50/50, which is enough for ranking and for a
continuous target. Grow reps, not map size: a 5,000-fight single map costs 6:17 and buys one
edge, while 8×250 chunks flew 2,000 fights in 52 s.

Chunk spec generation is mechanical: for each unordered pair `(i, j)` emit `design_i|design_j|tag`
`reps` times, split into 250-line arena specs, and run 8 at a time with the existing
`tools/arena.sh` (per-PID log, `NOBUILD=1`, `STARDRIVE_COMBAT_LITE=1` for exploration and
full mode for the final set that needs `hp_frac`).

## The per-era pools, as built

`tools/erapool.py` writes one all-pairs pool per Human era band from `era-human.json`:

    python3 tools/erapool.py list                 # what each era can legally field
    python3 tools/erapool.py build --era all --reps 20
    python3 tools/erapool.py check                # prove every design is legal

A node is **hull x primary weapon family x defence**, and a module is admitted only if the
research cost of the technology that unlocks it is at or below the era limit and no tech in
its chain is `secret`. That is 28 modules refused at era 1 (Ancient, Remnant, Owlwok
Freedom, Armor Phasing...), because a secret is not something this people can field.

Human means the race file's `ship_type`, which is **Terran** - not Cordrazine, which is how
the older hand-built pools were centred. Hull unlocks are research costs: Hunter 200,
Gunboat/Heavy Gunboat 480, LightCruiser 1,200, Battleship 3,500, Dreadnought 6,500.
Stations, freighters, transports and carriers are legal hulls but not duel hulls, so they
are excluded; that leaves 4 hulls at era 1, 5 from era 2 and 6 from era 5.

| era | limit | legal modules | hulls | nodes | flights | raw | on disk |
|---|---|---|---|---|---|---|---|
| full | - | 171 | 4 | 192 | 733,440 | 208.1 GB | 10.3 GB |

192 nodes and 733,440 flights, 208 GB raw / 10.3 GB on disk. There are no era pools any more:
one pool at the full tree, built by `python3 erapool.py build --reps 20`. `check` reports
zero secrets, zero off-era modules, zero unarmed designs and zero designs without a thruster.
That last column exists because it was missing: `WarpEngine_*` is typed `Engine` and carries no
thrust, so a picker that asks for the type hands small hulls two drives and no engine, and
`mkdesign` with `strict: false` drops the module that will not fit instead of failing. Such a
ship has zero speed, never closes, and produces a fight in which neither side fires - which
looks like an opponent bug and is really a design bug. The builder now asks for `thrust > 0`,
fits in engine-size order, and refuses a design without a real thruster. Four things the build exposes:

* **There are four families, not five.** Every bomb is a planet or orbital weapon, so there is
  no explosive family. Plasma is out of the current pool, but its reason has expired: the drop
  was measured against a 24,000 start, where the only plasma mount reaches 1,000, and E1 Gunboat
  and E1 LightCruiser plasma designs dealt exactly 0 in 12 of 12 flights. The start distance is
  now 10 s of sublight travel (~1,000 units), so a 1,000-range mount is no longer dead — adding
  plasma back is a pool decision (`MIN_RANGE = 4000` still drops it), not a harness one.
* **e2, e3 and e4 are the same node set.** Only two weapons arrive at 5,140 and one at 6,390,
  so the pool does not change; only the strongest kinetic swaps at e4 (`BigCannon`). One
dataset covers all three bands; splitting them is wasted simulation.
* **A frigate cannot fight a cruiser.** Era-1 and era-2 frigates lose 0/9 against light
  cruisers, dead in 11 s; the era-1 champion beats every corvette and frigate in both eras and
  loses every flight to a light cruiser. One era of technology is worth about one hull class.
* **The hull ladder is where eras actually differ.** Hunter 200, Gunboat 480, LightCruiser
  1,200 (all legal at era 1), Battleship 3,500 (era 2), Dreadnought 6,500 (era 5). Each rung is
  a wall a smaller hull cannot build around: frigates go 0/9 against light cruisers, and light
  cruisers go 0/12 against battleships, dead in 15 s while taking 54,525-88,516. So the
  LightCruiser is an *era-1* hull, not an era-2 one; era 2's new hull is the Battleship. And
  because e3 and e4 add weapons but no hull, the five bands are three hull eras: cruiser (e1),
  battleship (e2-e4), dreadnought (e5). The engine's `RoleName` also has a **destroyer** slot
  between frigate and cruiser, but no hull in this tree uses it - not Terran, not any of the
  nine styles - so the ladder here is corvette 42 cells, frigate 70-94, cruiser 310, battleship
  780, capital 1,378. There is no heavy cruiser either; `capital` is the top role. The one
  cruiser-role hull left out is the 420-cell Light Carrier, dropped as a carrier by name, so it
  is the biggest human hull that a duel pool ignores.
* **The Hunter is a two-cell hull.** Its two outward cells fit only 1x2 and 2x2 mounts, so the
  corvette carries one 1x2 gun or one missile rack and nothing else.
  A dud is a property of one mount, not of the class: Hunter beam (`IonCannon1x2`, 3,000 range)
  dealt 6,144 and won 2 of 2 against a gunboat, while Hunter kinetic (`HVVulcanCannon`, 3,100)
  dealt 0 in 4 of 4. Only flying a design tells you which it is.

## Signatures: the pile, not the label

`tools/signature.py` reduces a `.design` to `hull|module xN;...`, placement discarded:

    python3 tools/signature.py show "E1 LightCruiser kinetic plate"
    python3 tools/signature.py roles --era e1
    python3 tools/signature.py group --era all

That is what a policy would actually choose - hull, role, and how many of each legal module -
and it maps back to exactly one design file, because `mkdesign.py` is deterministic: same spec,
same cells, same order. Measured on the 200-node build:

- **200 designs collapse to 106 signatures.** 42 signatures appear in more than one era, so 94
  of the 200 nodes are the same ship under a different era tag. Within an era every node is
  distinct, so the signature earns its keep across bands, not inside one.
- **A pile is small and lumpy.** Era-1 designs hold 7-8 distinct module types in 16-86 copies:
  `E1 LightCruiser kinetic plate` is 86 parts, 53 of them `PowerConduit` (62 %). The
  `kinetic plate` label does not say that; the signature does.
- **One design per role is one bit.** Era 1 has three roles (corvette, frigate, cruiser) and the
  three role champions flew a pure ladder: cruiser 6/6, gunboat 1/6, hunter 0/6. That measures
  hull size. Module-level signal only exists between signatures on the *same* hull.
- **Winning is not dealing.** `E1 Gunboat guided plate` out-damaged `E1 LightCruiser guided
  plate` 24,998 to 12,644 and still went 0/3, all three at the 90 s cap - the same reason
  `hp_frac_b` is the primary head.

### Groups are a projection of the pile

`tools/groups.py` treats every module type and every catalogue tag as a group, so a design
belongs to many at once - armour, shield, kinetic, hangar - which is a multi-label feature
vector, not a partition. The catalogue holds 199 modules and **31 groups**:

- **2^31 = 2.1 billion** group sets are possible in principle; 20-23 of the 31 groups hold
  three or more modules in any one era, so the usable space is around 2^20 per era.
- **The pools realize 26-28 patterns** from 32-48 designs, and no pattern covers more than
  **4 piles** (2 at era 1, 4 at era 5).
- The coarsest era-1 pattern merges exactly one thing, the same loadout on two hulls:
  `E1 Gunboat kinetic plate` (19 parts) and `E1 LightCruiser kinetic plate` (86 parts) both
  read as `Turret + Armor + Engine + PowerPlant + PowerConduit + Storage + Command + cannon`.

So a group set is nearly as fine as the node label for this pool, and it loses the counts that
matter (19 parts against 86). Use groups as **features** - with their area share, because
`RoleData.GetDesignRole` thresholds on area rather than count - and keep the pile as the
identity.

## The battle tensor: three axes, not two

A flight is a cell in `[era, my design, their design]`. Role is a **derived** label, not a free
axis: `RoleData.GetDesignRole()` computes it from the hull role, the declared `Role=` field,
`ShipCategory` and the **surface-area share** of certain module classes, then clamps the result.
The thresholds, in the order the method tests them:

| role | needs | share of surface area |
|---|---|---|
| colony | any `Colony` module | - |
| support | a salvage bay | - |
| freighter | cargo holds, `ShipCategory=Civilian` | 50 % |
| troopShip | troop bays *and* one troop capacity | 10 % |
| bomber | bomb modules | 5 % |
| carrier | hangars (not supply, not troop) | 10 % |
| support | supply bay, ordnance transport, inhibitor, tractor/EMP/repulsor/siphon/troop-damage weapon, repair drone | 10 % |
| scout | `ShipCategory=Recon` and no weapon at all | - |

Then `fixRole`: gunboat and corvette report **corvette**, carrier reports **battleship**,
destroyer and frigate report **frigate**, and an armed fighter reports fighter. So role is a
function of hull, pile and category - two piles on one hull can be different roles, but one
pile cannot be two roles - and the count stays

    battles = signatures x signatures x reps        (within an era)

Role and group are views of the same object, not extra axes: `role x group x signature` counts
one design three times. Era 1 has 3 roles, 26 realised group patterns and 32 signatures, so the
product would claim 4,992 pairs where the pool holds 992; era 5 would claim 13,440 where it
holds 2,256. The `x 2` is the factor that *is* real - ordered against unordered - because A-vs-B
and B-vs-A are different flights (different empires, facing, and a one-sided timeout), which is
why the pairs are ordered, `N x (N-1)`. Where the product does earn its keep is as a **coverage
grid**: era 1 has 3 roles x 26 patterns = 78 cells for 32 designs and era 5 has 5 x 28 = 140
cells for 48, so the pool is 2-3x under-filled, and closing that gap is exactly what adding
role modules and loadout variants buys.

| era | designs | signatures | roles | ordered pairs | flights @ 20 reps |
|---|---|---|---|---|---|
| full | 192 | 192 | 4 | 36,672 | 733,440 |

The built set is one pool: 192 designs, 36,672 ordered pairs, 733,440 flights (208 GB raw /
10.3 GB disk). That is the complete all-pairs matrix over the designs the builder can make -
nothing skipped, no pair flown twice - and at the measured 65.7 flights/s it is ~3.1 h on 8
installs.

## Beyond eras: one pool per race

The era axis was nearly free to drop. At e5 the Human tree reaches 153 of the 199 catalogued
modules; dropping the research cap entirely adds exactly **one** more (`CanopyShield`), so the
e1-e5 ladder spans 113 -> 153 modules while full tech is 154. Seventeen modules sit on no Human
research path at all (Remnant reactors and disruptors, EMP torpedoes, `QTCannon`, salvage cargo,
`MarineBarracks8x4`, `FlakTurret3x3`, three test dummies) and 28 more are secret-gated, which is
why one tree cannot reach the whole catalogue.

What does expand is the race axis. The hull file already carries every race: 125 hull files and
**57 combat hulls** over the ten real races plus `Misc` (Terran 10, Remnant 7, Kulrathi 6,
Vulfen 6, Cordrazine 5, Draylok 5, Opteris 5, Pollops 5, Ralyeh 5, Corsair 2). At the five nodes
per hull these pools use, that is about 285 designs at one tech level rather than 200 over five:

| | designs | ordered pairs | flights @ 20 | wall | raw |
|---|---|---|---|---|---|
| today, e1-e5 Human | 200 | 39,800 | 796,000 | 1h56m | 226 GB |
| per-race, full tech | ~285 | ~80,900 | ~1.6 M | ~3h55m | ~460 GB |

`docs/era-explorer/era-scan.py --race <Name> --json <path>` already emits a per-race dataset, so
the node set becomes a loop over races rather than new machinery. Cross-race pairs are the part
no era pool can fly, which is the argument for the change. The race axis also changes what the
net is given: a **tech envelope** (which modules this people can field) rather than an era
number, with the era kept only as a filter on that envelope.

### A design has to be able to fire, not just pack

`erapool.py` sizes the plant from the battery and the ammo from the clock, and refuses a design that
fails either: power flow >= 1.25 x (continuous fire + every module's `PowerDraw`, which is what warp
is billed as), power store >= 1.1 x the most expensive single shot (a shot bigger than the store can
never be paid for - `PowerCurrent` is clamped at it), ordnance >= 3 x the average fight (360 s at the
120 s cap), and a warp drive unless the design is carrier-only.

Why it is written down twice: the pool used to rank plants by footprint, and `BosonTransmiter` -
typed `PowerPlant`, 1x1, `PowerFlowMax` 1, no store, it is the power *transmitter* - won that tie for
**96 of the 168 FULL designs**. They carried thirteen of them and one `QTCannon` that needs 2,850 for
a single shot, and dealt exactly 0 damage in every flight. They read as a losing weapon family and
were ships with no engine room. `check` now reports `no pow`, `no shot` and `dry` counts beside the
secret/off-era columns.

### Hull validity: a hull no technology unlocks is not a hull

"No empire can use hulls it can not normally research" (owner, 2026-11-27). A node is legal only
when some **non-secret** technology lists the hull in `HullsUnlocked`: `Player.CanBuildShip` asks
for the hull tech in `UnlockedHullsDict`, and nothing grants a hull that no tech names. Parsed from
`game/Content/Technology/**/*.xml` (190 techs, 125 hull files), the researchable combat fleet is
**53 hulls over 8 races** - 45 after single-seat fighters, which reach a fight only by hangar:

| race | combat | duel hulls | unlocking techs |
|---|---|---|---|
| Terran | 8 | 7 | Hunter 200, Gunboat + HeavyGunboat 480, LightCruiser + LightCarrier 1,200, Battleship 3,500, Dreadnought 6,500, Shuttle 50 |
| Kulrathi | 7 | 6 | Razor 200, Claw + Talon 480, Mauler 1,200, Ravager 3,500, Yamamoto 6,500 |
| Vulfen | 7 | 6 | Type III 200, Type V + Type VII 480, Type X 1,200, Type XIII 3,500, Type XIX 6,500 |
| Cordrazine, Draylok, Opteris, Pollops, Ralyeh | 6 each | 5 each | same five ladder techs, one hull per class |
| Remnant | 1 | 1 | Xeno Cruiser only, `Cruisers` 1,200 |
| Corsair, Draugar, Meteors, Misc | 0 | 0 | not one hull carries a `HullsUnlocked` entry |

What that exposed in the 192-design pool, and the fix:

- `Terran/Caravan` has `VisibleName=Military Transport`, `Role=frigate` and **no** unlock entry: it
  is the transport. Its 200 s of zero damage across 48 pairs is a freighter that cannot fight, not
  the packer bug the lineage table assumed.
- `Terran/Heavy Gunboat` and `Terran/Light Carrier` (spaced) duplicate `Terran/HeavyGunboat` and
  `Terran/LightCarrier` - same role, same `Size` 6,18 and 20,36 - and no technology names the
  spaced files. 48 of the 192 designs (24 + 24) were built on those orphan files, including the
  Light Carrier lineage whose fitness saturated at 209,601.
- `Terran/LightCruiser` **is** researchable (`Cruisers`, 1,200, `ShipHull`, no prerequisites), so
  its zero engagement remains the open packer/power defect, and fixing it comes before the pool
  grows.

`erapool.py` now records `gated` per hull and refuses an ungated one, instead of reading "no tech
lists this hull" as "free at the start"; when two files share a visible name it keeps the
gated copy. That takes the Terran pool from 8 hulls to 7 and from 192 designs to 168.

### Flying it in shards

`tools/shard.py plan|check|stitch` splits the pair matrix into N specs, `tools/shard-run.sh` or
`tools/install-arena.sh` flies them, and `stitch` merges the results. Era 1 plans as 992 ordered pairs in
8 shards of 124 and `check` proves every pair appears exactly once. `stitch` reads the
`log-*.txt` PASS/FAIL lines instead of the duel JSONs - the full matrix is 460 GB of per-flight
files - and writes `index-<tag>.json` holding the glob of per-flight JSONs that `nnshape.py export`
takes, plus the missing-pair list when the run is short. The arena summary is named
`arena-<YYYYmmdd-HHMMSS>.json`, with no tag in it, so parallel instances must keep separate output
directories (each install writes to its own `combat-data` by default) and `stitch` has to glob across
them.

Measured wall clock, 12 cores, arena mode (one sim per map), one 124-pair shard per process. A
shard is ~5.7 s of work, of which the sim is 2.7 s and *writing the JSON is 2.8 s*.

Two files are shared by every instance and both have to be private before shards can overlap:
`game/blackbox.log`, an exclusive lock held for the process lifetime, and the Wine prefix's
`AppData/Roaming/StarDrive/StarDrive.user.config`, which `GlobalStats.LoadConfig` rewrites on every
start - the second instance then dies in setup at ~110 ms with
`ConfigurationErrorsException: The configuration file has been changed by another program`.
`tools/install-arena.sh` gives each instance its own `<root>/game`, `<root>/UnitTests/bin/Debug`
(the test cds to `../../../game`, so the DLLs must sit two levels under the same root) and
`<root>/prefix`. On btrfs those copies are reflinks: 12 installs show 30 GB apparent and leave `df`
unmoved.

| N shards | wall | flights | flights/s | per shard |
|---|---|---|---|---|
| 1  | 7.9 s  | 124   | 15.6 | 7.9 s |
| 2  | 8.2 s  | 248   | 30.1 | 8.2 s |
| 4  | 9.5 s  | 496   | 52.2 | 9.5 s |
| 6  | 12.1 s | 744   | 61.7 | 12.1 s |
| 8  | 15.1 s | 992   | **65.7** | 15.1 s |
| 12 | 24.5 s | 1,488 | 60.6 | 24.5 s |

All launched at once with no stagger, and every instance passed at every count. Throughput peaks at
8 installs (4.1x one process), then falls: at 12 a shard takes 3.1x as long as it does alone, which
is memory pressure on this 15 GB box plus the shared 2.8 s write, not the locks any more. The earlier
flat ~15.5 flights/s ramp (N=2 15.5 s, N=12 94.4 s, dead instances at every gap below 8 s) was those
two shared files, not the CPU. What did not change is the per-shard cost: half of it is still the
JSON write (~284 KB per flight), so the next lever is shrinking the write, not more installs. At
65.7 flights/s, 1.6 M flights extrapolate to ~6.8 h and 222,600 flights (the 106-design pool, 20
reps) to ~1 h; the earlier 28 h and 4 h estimates are both withdrawn.

A single process is 15.6 flights/s end to end, its 1.5 s game load included; only 2.7 s of its 5.7 s
of work is simulation. For reference, `matrix` mode is roughly 100x slower per flight and was the
source of an earlier "field size" claim of mine: 124 lines there run as sequential duels, 76 in 570 s.

One trap worth keeping in the tool: the harness resolves the spec path against its own working
directory, so `shard-run.sh` resolves every spec to an absolute path *before* it changes
directory.

### Stance and hangars sit on the node, not the edge

`DefaultCombatState` is written into the `.design` (`mkdesign.py`) and `Ship_Initialize` applies it
at spawn, so combat stance is an attribute of the design: the net has to emit it, and it multiplies
the pair matrix. `Ship_Game/AI/ShipAI/CombatState.cs` has 13 values, of which seven are ranged
movement (Artillery, BroadsideLeft, BroadsideRight, OrbitLeft, OrbitRight, AttackRuns, ShortRange),
two are stationary (HoldPosition, OrbitalDefense) and the rest never fight (Evade, AssaultShip,
GuardMode, None). Stance is a build axis and the pool carries the **three range-decision stances for now** (owner,
2026-11-27: "we likely can reduce it by taking only these stances for now"): `STANCES` in
`erapool.py` is ShortRange, Artillery, AttackRuns. Those are the values where the ship picks a
distance against its weapon range - brawl, kite at max range, or run in and loop out - which is the
decision a missile boat gets wrong by closing. The other six fighting values (BroadsideLeft/Right,
OrbitLeft/Right, HoldPosition, OrbitalDefense) are legal designs but out of the pool for now: the
mirrors add pairs without adding a decision and the stationary two are fixed targets. Cost of the
difference, measured: 9 stances is 504 Terran designs / 5.07 M flights / 21.5 h / 1.44 TB raw; 3
stances is 168 / 561 k / 2.4 h / 159 GB. Evade, AssaultShip, GuardMode and None never fight and stay
out entirely.

What is built: 192 designs (8 Terran hulls x 4 families x 2 defences x 3 stances), 36,672 ordered
pairs, 733,440 flights at 20 reps. Hunter is in there only because the builder now falls back to
1x1/1x2 modules: at the full tree every best-fit module is a 3x3/4x4 and the 42-cell corvette could
not hold one beside a reactor.

Carriers are where the design file stops describing the ship. The Terran Light Carrier hull is free
(no technology gates it) and its `FighterBay` module needs FighterTheory at 550 research points,
and there is no research ceiling left, so it is legal everywhere. `P.DebugDisableShipLaunch`, which
`PrepareHarness` sets, only blocks *planet and shipyard* launch plans (`Ship_Initialize.InitLaunch`);
hangar fighters launch through `CarrierBays`, gated by `CarrierBays.DisableFighterLaunch`, which
nothing in the arena sets. A carrier here has no fighters because no design carries a hangar - not
because the harness forbids it.
Two honest options: enable launch and fill each hangar with the current champion fighter designs (the
node becomes time-dependent - same hull, different complement), or leave carriers out of the fight
pool and say they are scored as gun platforms. Fighter hulls are 12 cells and reach a fight only through a hangar. To build one: a design slot line
carries the fighter's name in a 4th optional field (`x,y;idx;w,h;;;FighterName`), `mkdesign` does not
write that field yet, and the name has to resolve through `ResourceManager.GetShipTemplate`, so the
fighter design must exist first.That is the next change; a premade fighter per flight is the cheap version of the champion-complement idea.

Fighters are also their own dataset (owner, 2026-11-27: "single pilot fights are also important. its
what the empire starts with and they are used in carriers"). `erapool.py build --fighters` builds the
eight researchable fighter hulls - Shuttle 4x4, Fang 6x4, Type I, Ving 6x3, Wisp 6x3, Drone 4x4,
Thorn 4x5, Inquisitor 4x4 - at families x defences x the same three stances, with two differences: a carrier-only design is built
with **no warp engine at all** (a hangar fighter needs no FTL drive and the 1x1 warp costs a cell
and a module slot), and the design is written
`IsCarrierOnly=true`. That flag is the "carrier only" tag on a design: `ShipDesign_WriterParser.cs:64`
writes it, `ShipTechLineFocusing.cs:112` will not target such a design unless `CanBuildCarriers`,
`ShipAI.OrderAction.cs:885` keeps it with the carrier and `ShipDesign_Stats.cs:262` drops it from the
pickable set. The game AI therefore never builds one; a spawn is the only way it reaches a fight,
which is exactly what the arena does.

### Seeding: a league, not one target

A target that changes every five rounds does not confuse the net as a *function* - its input is
the opponent's design tensor, so a new opponent is a new input - it confuses the *measurement*
and the *data mix*. Three things stay fixed:

- **A frozen anchor set.** Win rate against a moving target is not comparable across rounds. Score
  every round against the same held-out designs (vanilla ships plus the first LLM seed) that are
  never trained on; that number, not the loss, says whether round 6 beats round 1.
- **The whole league in the buffer.** Train on every past target, not only the current one, or the
  net forgets matchups it already solved. Sample opponents from all rounds with a recency weight.
- **Rebuild on a trigger, not a clock.** Five rounds can fire while the net still loses 70 % of its
  flights (a wall worth learning) or after it already wins 95 % (wasted flights). Rebuild when the
  win rate against the live target passes roughly 70 %.

The LLM proposes signatures, not geometry: `signature.py` -> `mkdesign.py` already turns a pile
into a legal, placed design, so a seed is validated by the builder before it ever flies. Keeping
several LLM seeds plus the vanilla hulls alive at once is the difference between a curriculum and
an opponent the net overfits to.

## How many designs fit, per era

Three separate ceilings, and the net is the least binding one.

**Parameters do not scale with N.** An inductive 2-layer message-passing net (36 node and
11 edge features in, hidden 128) is ~139 k parameters (6.3 k encoders, 131.8 k in the two
blocks, 0.9 k head) whether the pool holds 28 designs or 2,000 — there is no per-design
embedding table, so N is bounded by data, not by capacity.

**Simulation and storage are the real ceilings.** `N` designs all-pairs, both directions,
20 reps, at the measured 114 flights/s and ~390 KB per full-mode pair:

| N | matchups | flights | sim wall | full-mode storage | edges | edges/node |
|---|---|---|---|---|---|---|
| 28 | 378 | 15,120 | 2 min | 5.8 GB | 15 k | 540 |
| 70 | 2,415 | 96,600 | 14 min | 36 GB | 97 k | 1,380 |
| 144 | 10,296 | 411,840 | 60 min | 157 GB | 412 k | 2,860 |
| 300 | 44,850 | 1,794,000 | 4.4 h | 683 GB | 1.8 M | 5,980 |

A 24 GB card holds a few million edges in one pass (activations ≈ `E × 128 × 4 B × layers`,
so 412 k edges is ~420 MB), i.e. roughly 1,000-2,000 designs before chunking. That is far
past anything worth simulating, and far past the ~300 edges per node an embedding needs.

**Era bands are cumulative, so per-era pools overlap.** Human bands by research points:
B1 0–1830, B2 2470–4400, B3 5140, B4 6390, B5 8700–10140 (`docs/era-explorer/human-eras.md`).
Legal modules per band: **113, 138, 142, 149, 154**, and the new weapon types per band are
**48, 12, 2, 1, 5** — band 2 adds four of its twelve as point defence and not one new plasma
or kinetic turret. Hulls unlock the same way (corvette and frigate at start, cruiser 1,200,
battleship 3,500), so the era-1 pool is ~5 hulls, not 6.

That means the pool barely grows after era 1: **~28 designs in era 1** (2 free hulls x 7
families x 2 defences) is already a legal, varied set, ~70 by era 2, and the same nodes stay
legal in every later band. Build one cumulative graph with an era field rather than five
disjoint ones, and the whole 28 → 154 progression is ~100 k-500 k edges — a one-evening
simulation, and a very small training set.

The binding constraint on quality is reps per edge, not node count: `sqrt(p(1-p)/reps)` is
+-11 pts at 20 reps, +-8 at 40, +-5 at 100. If designs need ranking 10 points apart, 40-60
reps per matchup, not more designs.

**What it really costs on disk.** One full-mode flight writes 283,796 B of text, and
`/mnt/fire` is mounted `compress-force=zstd:1`, which turns that into 14,101 B — **20.1x**.
So the scary raw totals shrink by themselves: N=130 -> 68 GB raw but 3.4 GB on disk, N=300
-> 509 GB raw but 25 GB. Do not plan around the raw number, and do not tar the files to save
space; the filesystem already does it better than gzip -9 (11,531 B).

A **lite** index is cheaper still at ~540 B per flight (129 MB for the whole cumulative set),
and a distilled edge table (targets only, 40 B per flight) is ~10 MB. That last one is the
thing to keep: the raw flights are **reconstructible** — the sim is deterministic from the
design files and the spec txt — so prune the pair jsons once the tensor export is frozen.
Keep the design files (KB), the spec (KB) and the exported tensors (MB); delete the rest.

**The net never lives in VRAM at dataset scale.** 139,015 params is 543 KB fp32, 272 KB fp16,
2.2 MB with Adam state. Training memory is set by the batch, not the dataset: 65 k-edge
batches peak around 0.8 GB, a full-batch pass over 412 k edges around 2.9 GB. Only archive
the weights and the exported edge table.

## Tools, output and index traps

```
python3 /home/danny/Code/stardrive-ship-lab/scripts/tools/nnshape.py nodes                      # the 76 prototypes, one row each
python3 /home/danny/Code/stardrive-ship-lab/scripts/tools/nnshape.py plan [--json pool.json]    # matrix + flight/time budget
python3 /home/danny/Code/stardrive-ship-lab/scripts/tools/nnshape.py export arena-*.json --out /tmp/nn/set
```

`export` writes `set.nodes.csv`, `set.edges.csv`, `set.meta.json` and (when numpy is
installed) `set.npz`. This machine's `python3` has no numpy, so the CSV pair is the output;
load with `csv.DictReader`, `design` is the node key and `a`/`b` index it. Column order is
`a,b,fight`, the 11 edge features, the 7 targets, then `no_engage`. Glob arguments are
expanded by the tool, so an unmatched shell pattern prints `no files match …` instead of
silently reading nothing.

Traps in the arena index, all confirmed against real runs:

- `winner` is `"A:<design>"` / `"B:<design>"`, not `"A"` / `"B"`. Matching on the bare letter
  labels every flight a timeout (386 real timeouts looked like 1,200).
- `duration` is the **arena** clock, identical for every pair in a run (90 s), so per-pair
  fight length is not in the index at all.
- `outputDir` is a Windows-mapped path (`Z:\\mnt\\fire\\StarDrive\\combat-data`); the pair
  files are next to the index, so join on the basename.
- `samples` and `json` are empty in lite mode, so `hp_frac` can only come from a full run.
- 3 % of flights exchange zero damage ticks (`hitCount == 0`) — broken target acquisition,
  not a draw.

## Scenarios that are not duels

These run **after** the combat matrix, and they are a second dataset, not more edges in the
battle graph: same node features, different targets. Do not merge them into the duel edge table —
the net that predicts "who wins" is not the net that predicts "tons per turn".

A scenario is still one row per (design, world or route), flown on the same harness: a `scenario`
mode beside `arena` in `UnitTests/bin/Debug/_runner/Program.cs`, one spec line per case, one map,
one sim loop.

| scenario | what the ship controls | what the engine already gives you | target |
|---|---|---|---|
| freighter | cargo capacity, cargo/engine/warp count | `ShipAI_Trade` pickup and drop-off; `Planet_Trade` keeps `AverageFoodImportTurns` / `AverageProdImportTurns` (EMA of the round trip) | goods delivered per turn |
| colony | `Ship_Cargo.StartingEquipment()` — sums `NumberOfFood`, `NumberOfEquipment`, `NumberOfColonists`, `DeployBuildingOnColonize` over every module — plus time to the target | `Planet.Colonize` → `CreateStartingEquipment` → `SpawnExtraBuildings`; `AddMaxBaseFertility` | colony output at turn N, split into the ship's part and the planet's |
| troop | troop bays, `Troop.Strength` of the marines carried, armour/shield to survive the approach | `Ship_Troop.LandTroopsOnPlanet` returns the landed count; `TryLandTroop` fails on a full world; defences from `Planet_BuildDefenses` (`WantedPlatforms`, `GarrisonSize`) | troops landed under fire |
| scout | `Ship.SensorRange` (20,000 default), `ExploreSystemDistance` = sensor × trait, engine/warp | range is a stat, so most of this needs no flight at all | planets revealed per turn; time to first contact |
| carrier | already a duel node; the extra question is wing rebuild (`CarrierBays`), not a new dataset | the `TheCarrierStaysBackAcrossStancesAndRebuildsItsWing` test | wing back to full after losses |

Two corrections to the obvious framing, both from the code:

- **Colony production and population are not the ship's.** Tiles, biosphere and fertility are
  planet state (`Planet_EvaluateBuildings`, `PlanetGridSquare.Habitable`); the ship contributes its
  equipment vector and the fact that it arrived. So a colony scenario scores equipment value at
  t0 (free — parse the `.design`, no flight), arrival time (flight) and survived (flight). The
  planet's output is a constant per world type, measured once, not per design.
- **A freighter needs an economy to trade in.** `CanSupplyStation` wants two colonies of the same
  empire with free export/import slots, and `ShipAI_Trade` cancels the plan when the export planet
  runs dry. Building and seeding two colonies is the real cost of that scenario; the flight is trivial.

Cost order, cheapest first: scout (mostly geometry) → colony (one-way flight, no combat) →
freighter (two colonies plus storage) → troop (planet with defences and a garrison). Each is one
map and a short sim, so the 733 k-flight matrix stays the long pole.

## Lineages: how far the self-play walk actually went

The pool is the breadth; a lineage is the depth. `/home/danny/Code/stardrive-ship-lab/scripts/tools/lineage.py` screens every
stance design for one hull against same-hull anchors plus one weak reference, hands the ranking
to `evolve.py`, and repeats until the elite stops improving. Round zero has to be a screen
rather than a chosen seed, because a design in the pool is not proof of a design that fights.

Measured 2026-11-27, cap 8 generations, stop after 2 flat rounds (+2%):

| hull | generations | designs | best fitness |
|---|---|---|---|
| Light Carrier | 7 | 63 | 209,601 (saturated) |
| Hunter | 5 | 45 | 6.40 |
| Heavy Gunboat | 5 | 45 | 10.42 |
| Gunboat | 4 | 36 | 9.84 |
| Battleship | 4 | 36 | 3.25 |
| Dreadnought | 2 | 18 | 368,125 (saturated) |
| Military Transport | 0 | 0 | - |
| LightCruiser | 0 | 0 | - |

243 designs, all on disk as `AI L*`. Three things the walk exposed:

- **A pool node can be flight-inert.** All 24 Hunter designs carry a gun and thrust, yet the 18
  kinetic/energy/beam ones dealt 0 in every stance; only the guided mounts landed hits
  (10,560 dealt / 2,033 taken). `erapool.py check` counts guns, not hits, so this is invisible
  until something flies.
- **Fitness against a weak anchor saturates.** `dealt / (taken + 1)` divides by ~0 against a
  vanilla frigate, which is where 209,601 and 368,125 come from. The ranking still picks a
  ship; the absolute number is meaningless and must not be compared across anchors.
- **Two hulls never engaged.** Military Transport and LightCruiser exchanged zero damage in
  200 s across 48 pairs each, while all 24 designs on both have dps > 0 and thrust/mass ~= 20.
  That is a packer/power defect (the conduit network does not reach the mounts), not a
  geometry problem, and it is open.

`evolve.py` also had to learn the game's mount types: it treated only `Turret` and `Weapon` as
weapons, but the catalogue uses `MainGun`, `MissileLauncher`, `Bomb` and `Drone` too, so every
mutation on a missile elite reported "no legal mutation" and the round came back with one ship.

## What not to do

- Do not treat each fight as an independent row with fixed columns `feat_a..., feat_b...`.
  It works for a plain MLP but throws away the shared-node structure, needs 2× the features,
  and cannot score an unseen design without retraining.
- Do not feed the 5,000-fight single matchup as 5,000 training rows. It is 1 edge, and the
  model will memorise that pair.
- Do not train a win/loss classifier and expect it to rank designs near the timeout
  boundary: 13 % of fights sit there, and the label is a coin flip.
