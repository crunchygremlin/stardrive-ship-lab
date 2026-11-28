---
name: llm-ship-construction
description: Build StarDrive era-1 fighting ships by hand - author the .design yourself, validate with the shipyard, fly it in the arena, then record the measured loss. Starts with the goal, the sign-off criteria, how far the net is, the table of knobs (every dial a ship exposes and the instrument that reads it back) and the ten labelled tech clusters (which research buys which knob); the steps are the frozen knowledge; the learning matrix below the footer holds everything not yet earned and is updated at the end of every run.
---

# LLM ship construction (StarDrive, no script)

**Hand-built only.** You author the `.design`. You do not run `pile.py`, `mkdesign.py`, and you do not
add a script to answer one question — the run writes the data, you read it with `awk`, `cut` or the
existing `tools/rangecheck.py`. A new tool is a project decision, not a build step.

This file is a learning procedure, used in this order:

| part | where | what it is |
|---|---|---|
| progress to the net | top | the percentage, and what moves it |
| the goal | top | the sign-off criteria for this phase - this is what "done for now" means |
| the knobs | before §1 | every dial you can set, and the instrument that reads it back |
| the tech clusters | before §1 | the ten labelled clusters - a cluster is a knob-set, not a damage family |
| report and logs | §0 | how to write a result down, and every path the data lands in |
| the steps | §1–§10 | **frozen** knowledge. Measured, paid for, no longer under discussion |
| the self-update | §11 | what you change in this file at the end of every run |
| the learning matrix | after the footer | open questions, each with the flight that settles it |

Nothing enters §1–§10 except through the matrix. Nothing leaves the matrix without a loss.

Era 1 = **1,830 root-cumulative research**: only unlockable hulls and modules, no freighters, stations
or fighters. Long-form record: `evolution/ARCHETYPES.md` (ship classes), `evolution/STANCES.md`
(stance math and champions), `evolution/FINDINGS.md` (field generations), `nn/SCHEMA.md` (dataset
shape). This file is the builder's copy; those are the evidence. One page with the current state and
every champion's module signature: `combat-data/STATE.html`, published as the site at
`https://crunchygremlin.github.io/stardrive-ship-lab/` - `state.html` for that page, `skill.html` for
this file, `ships.html` for every design and its cell layout.

## Progress to the net: **45 %** (2026-11-28)

Work-weighted readiness for the net described in `nn/SCHEMA.md` - what is built, what is not. It is not
an instrument reading: it is the honest split between scaffolding and the two things a net cannot do
without, a labelled corpus and training code. Recompute it at the end of every run (§11).

| component | weight | now | points |
|---|---|---|---|
| replayable environment - arena, specs, caps, two seats, 5,335 flights on disk | 15 | done | 15 |
| telemetry and the loss contract - csv/json, median, censoring, seat floor | 10 | done | 10 |
| design -> vector, pool -> action (`nn/SCHEMA.md`, `tools/nnshape.py`) | 10 | shape written, no exported set | 4 |
| labelled corpus - controlled pairs, both seats, n >= 3, all six axes | 25 | 35 rows, 17 open, ~2 reps each | 7 |
| frozen strategy priors (§1–§10) | 15 | six axes, two of them rung'd | 7 |
| training code | 15 | none | 0 |
| evaluation against a human-challenging set | 10 | 1 imported design, no gauntlet score | 2 |
| **total** | 100 | | **45** |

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
budget: 1830             # root-cumulative research, or "era 1"
hulls:  gunboat, lightcruiser
roles:  brawler, standoff, chaser, escort
seed:   b2c5             # the ship the line has to beat
```

If the tree cannot reach a role, say so and build the nearest role it can - never fake one.

**Sign-off (all six, on era 1, then again on a mod tech tree):**

| # | criterion | how it is checked |
|---|---|---|
| G1 | **a line, not a ship** - four roles on the hull rungs the tree unlocks | four `.design` files in `Prototypes/`, `check` all zeros |
| G2 | **builds clean** - completion 100 %, no Critical, no `NEVER-IN-RANGE` | Gate 1 output pasted into the report (§9.1) |
| G3 | **fires** - every weapon the yard counts has hit rows; no `LowWeaponPowerTime`, no `LowOrdnance` | Gate 2 flight plus the hits csv (§9.4) |
| G4 | **trades** - median `L <= 0.90` against the family-matched baseline, n >= 3, both seats | the report's LOSS line (§9.3, §9.5) |
| G5 | **survives** - nothing killed under 10 s by the era-1 mirror (`b2c5`) | last tick in the samples csv |
| G6 | **human-challenging** - takes at least one flight of three, both seats, off the imported champion set | `champions/`, one flight per design |

**Where it stands (2026-11-28).** Energy is the only family with measured ship-killing guns
(`LaserTurret` 87 dps, `LaserTurretHeavy` 235 dps untested as a build). Kinetic owns the range rung and
the mirror (`ArmoredTurret` 9,100) but no build above it has been flown, so 810 research still
converges to one ship. Ballistic is one `AF_Repeater` test (4,600, 125 dps). Missiles are one working
line (`LLM Broadside LRM`, 0.92 vs the missile boat) and one failing magazine (`ordMax 72` = 22 s).
Plasma is measured only as a failure. So G1–G3 are reachable now for energy and kinetic, G4 is
reachable, and **G6 is not testable yet**: `champions/` holds one imported design (`Talon Slayer mk1`,
a six-missile Cordrazine frigate) and one design is not a set. Get 3–5 human-made ships before
claiming that criterion.

**The mod test, after sign-off.** The same six criteria on a tree that is not era 1. What must not
change: the laws (§1, §5, §6 - those are code, not content) and the procedure (§9). What changes is the
module map - re-read `catalog.txt`, re-derive the range rungs and the damage ladder, and expect
`era 1 = 1,830` to be a different number. **No mod is installed** (the only tree under `game/Mods/` is
`ExampleMod`), so this phase has not started.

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

Runner (the only thing that flies):

```
/mnt/fire/StarDrive/UnitTests/bin/Debug/_runner/run.sh        # check | arena
```

Output directory — everything below is written here, nothing is written by the skill:

| path | what it holds |
|---|---|
| `combat-data/arena-<YYYYmmdd-HHMMSS>.json` | the run summary: every flight, `costA/B`, `dealt/taken`, `winner`, `duration`, `hitCount` |
| `combat-data/duel-<spec>-<n>-<stamp>.json` | one flight in full: both ship snapshots, module grid, power and ordnance traces |
| `combat-data/duel-<spec>-<n>-<stamp>-hits.csv` | every damage tick: `pair,time,attacker,weapon,weaponTags,victim,module,moduleType,defense,damageType,raw,modified,absorbed,remainder,modifier,deflected,hitShields,moduleExplosion,moduleHealthAfter,shieldPowerAfter,projectileId,projectileKind` |
| `combat-data/duel-<spec>-<n>-<stamp>-samples.csv` | per-tick position and range — the only file that answers "what distance did it actually fight at" |
| `combat-data/log-<tag>.txt` | the harness PASS/FAIL per flight, used by `tools/shard.py stitch` |
| `game/Content/ShipDesigns/Prototypes/*.design` | the designs. The design file is the truth, not the spec |
| `combat-data/catalog.txt` | module stats: mass, cost, power, cells, thrust |

**The filename comes from the spec filename, not the tag column.** `/tmp/spec_vul.txt` produces
`duel-spec_vul-*`; the third column of the spec is only a label inside the JSON. Name the spec file
after the question you are asking, or you will not find the log tomorrow.

Hit CSV traps, learned the hard way: there is **no `damage` column** (sum `raw`), and there is **no
`distance` column** (that is in the samples csv). And the json's `Duration` and `Steps` are the **run's**, not the flight's - every flight in a spec reports the same clock (M31) - so a flight's length is `max(time)` in the hits csv. Missile interceptions are not logged as rows at all —
a PD gun that kills a missile writes nothing, so "PD worked" cannot be read off the hits file. That is
matrix cell **M1/M9**.

## The knobs - every dial you can set, and the instrument that reads it

Damage dealt and damage taken are **not knobs**. They are the scoreboard, and they sit downstream of
every dial below. A result that names a scoreboard number and no dial has no cause in it and cannot be
reproduced; a probe that moves two dials at once is measured against nothing.

| # | knob | what you set, in the file | the instrument that reads it back | row |
|---|---|---|---|---|
| 1 | hull | `Hull=` - cells, role, mass headroom | `slots`, `mass`, completion %, REACH gap | §10 |
| 2 | gun rung | weapon module x count | `gunRange`, samples `desiredRange`, hits csv `weapon` | §3.1, M5 |
| 3 | burst store | reactors (~100 store each) + `CombatEngine_2x1` (2,000) | `powerStore` vs `energyPerShot`; `OneTimeFireEfficiency`, `LowBurstPowerTime` | §3.2, M23 |
| 4 | continuous flow | `Fusion Reactor` count (310/s each) | `recharge` vs `consumed`; `LowWeaponPowerTime` | §3.2, M19 |
| 5 | defence split | shield cells vs armour cells | json `ShieldAbsorbed` / `ArmorAbsorbed` / `SystemAbsorbed` per weapon | §4.2, M6, M18 |
| 6 | facing | where the wall and the guns sit in x | hits csv `defense` per row | §4.3, M7 |
| 7 | engines | engine module x count | `MaxSTLSpeed`, REACH close time, samples `a_speed` | §4.4, M17 |
| 8 | conduit topology | which cells are `PowerConduit` | `weaponTime` - a consumer with no producer never fires | §7 |
| 9 | stance | `DefaultCombatState` | samples `desiredRange`, closest approach | §4.1, §5 |
| 10 | ordnance depth | lockers vs launchers | `ordMax`, `ammoTime`, hit rows after the magazine empties | §3.2, M20 |
| 11 | shield stripping | `SiphonBeamTurret2x2` x count | victim `shieldPowerAfter` falling ~12/tick while `raw` stays 0 | M22 |
| 12 | enemy power | `IonBeamTurret2x2` (`PowerDamage`) | victim power store, then its `LowWeaponPowerTime` | M24 |
| 13 | enemy systems | `EMPTurret2x2` (`EMPDamage` > `EmpTolerance`) | module shutdown; armour only, never through shields (`ShipModule.cs:963`) | M25 |
| 14 | enemy position | tractor / repulsion beams | samples `distance` over time | M26 |
| 15 | interception | PD modules | missile rows that stop landing - currently invisible, M9 | M9 |

Two rules the table encodes:

* **One knob, one instrument.** If you cannot name the column that reads a dial back, you cannot claim
  the dial - you can only describe the fight.
* **Store before flow, flow before guns** (M23). A hull whose store is smaller than one shot has zero
  dps whatever the reactor arithmetic says, and the yard says so before you spend a flight on it.

Knobs 1-10 are cell-for-cell trades: every one is bought by giving up cells of something else, so a
knob is only ever worth its opportunity cost. Knobs 11-15 are the drain family - they spend cells on
denying the enemy rather than damaging him, and 11 is the only one with a measured answer so far.

## Tech clusters - what to research for which knob

The tree is **135 nodes** inside the 1,830 band, and 65 of them carry no ship module at all -
Aeroponics, MiningSpeed, Biospheres, ColonyModule, the freighters. A duel is built out of the **70**
that do. Those 70 sort into **ten labelled clusters - nine you can research and one you can only find** -
and the label is not a damage family:

> Two technologies are in the same cluster when the second one lands a module that turns a dial you
> already have an instrument for. Same cluster = a substitution, settled by a flight you already know
> how to read. Different cluster = a new dial, a new matrix cell.

That is why the table is also a purchase order. Research is cumulative, so every buy is paid for by the
buy it delays; a cluster is the cheapest unit of a controlled experiment, and a cross-cluster buy is two
experiments wearing one module name.

| cluster | entry | buys (cost) | lands | knob | cells |
|---|---|---|---|---|---|
| **shell** | 50 | StarshipConstruction 50, Corvettes 200, FrigateConstruction 480, AdvancedCells 800, Cruisers 1,200 | grids, cockpit, engine 1x1, `PowerConduit`, `ArmoredTurret`, all 46 hulls in band | 1, 8 | M15, M17 |
| **power** | 50 | Energy 50, CombatReadiness 200, WirelessPower 400, Ace Training 410, FusionReactor 450, Pulse Capacitors 600, Amplifier 650, ExtremeFusionReactor 1,000 | reactors (100 store / 310 flow), `CombatEngine_2x1` (2,000 store + 44,800 thrust), `Pulse Capacitor`, `BosonTransmiter` | 3, 4 | M19, M23 |
| **beam** | 160 | LaserBeamTurrets 160, FocusedLaserBeam 200, Energy Cannons 200, PlasmaThrowers 350, Thalaron Blaster 450, Fusion Beam 460, FocusedFusionBeam 660, Phasors 1,200, Photon Cannons 1,200 | `LaserBeam2x3`, `LaserTurret` (87 dps), `LaserTurretHeavy` (235 dps, 4,500), `PlasmaThrower`, `FusionTurret`, `PhasorTurret`, `PhotonTurret` | 2 | M5, M10, M12, M13 |
| **kinetic** | 160 | KineticWeapons 160, AdvancedKineticTurrets 400, MagneticArtillery 530, MagneticTurrets 1,000, Black matter weaponry 1,200, SubspaceArtillery 1,300 | `Railgun1x3`, `FlakTurret`, `AdvancedKineticTurret`, `MassDriver2x4`, `MagneticTurret`, `DualMassDriver_2x5`, `DarkMatterCannon` | 2 | M5, M21 |
| **drain** | 50 | Ancient Repulsor 50, Ionic Weaponry 350, Tractor Beam 400, Disruptors 440, Siphon Beam 450, Ancient Ion Technology 500, EMP Cannons 700, SubspatialDynamics 700, MassiveDisruptors 1,000 | `Repulsor`, `IonBeamTurret2x2` (`PowerDamage`), `TractorBeamTurret2x2`, `DisruptorTurret2x2`, `SiphonBeamTurret2x2`, `EMPTurret2x2`, `Warp Inhibitor` | 11-15 | M22-M26 |
| **defence** | 210 | ArmorTheory 210, Advanced Materials 450, AncientArmor 450, Dispersion 500, Armor Piercing 600, EnergyShielding 650, Nanoweave Metallurgy 750, Armor Phasing 1,000, CeramicArmor 1,100, HeavyShields 1,500, Reactive Armor 1,500 | armour in three sizes across four metallurgies, `Shield_1KW` (500 store / 1,550 flow), `Shield_10KW`, phase and pierce mods | 5, 6 | M6, M18 |
| **pd** | 350 | Fighter Shields 350, Point Defense 520, AntiFighterSystems 900, RapidFirePD 1,050, HeavyPD 1,200 | `VulcanCannon`, `LaserCannon`, `AF_Repeater`, `Flechette AF Turret`, `Phalanx PD`, `EnergyPDHeavy`, `FlakAA Cannon` | 15 | M1, M2, M9 |
| **ordnance** | 50 | SpaceWeapons 50, MissileTheory 380, OrdnanceDevelopment 500, Fleet Supply 500, LargeOrdStorage 650, WarheadDevelopment 800, MissileTurret 820, MicroTorpedo 860 | lockers, `RocketLauncher`, `MissileLauncher1x3`, `LRMmk1` (18,000), `MicroTorpedo`, supply bay | 10 | M20 |
| **engines** | 220 | ReactionDrive 220, FigateEngines 220, CruiserEngines 600 | `Engine`, `FrigateEngine`, `CapEngines`, `WarpEngine_2x2/3x3`, `Maneuvering_Thruster_1x2/1x3` | 7 | M3, M17 |
| **relic** | found | RemnantTechs 400, Remnant Assembly 620, Remnant Studies 650, Remnant Shielding 700, Ancient Shield Technology 750, Owlwok Freedom 1,500 | `ClusterMissile`, `Hellstorm`, `AncientShield_3x3`, `REDisintegratorArray`, `REAegis`, `Owlwok Liberator` | any | none |

Gone in order of what the table says:

* **beam and kinetic are the damage path, and they enter cheapest (160).** Between them they hold most
  of the era's 16 beam and 11 kinetic weapons, and M5, M10 and M12 already live there. A champion that is
  not the missile boat comes out of this row or it does not exist.
* **defence is the survival path (entry 210).** M6 and M18 say the split between shields and armour moves
  the exchange more than the total does, so this is the cluster where cells are cheapest per point of
  survival - and where the chaser dies today (8.3-8.5 s).
* **drain is a support row, not a champion row.** Nine nodes, entirely legal inside 1,830, and the one
  measured member (siphon, M22) is a negative. Its cells belong on a hull that already wins without them.
* **pd is the dearest combat entry (520) and the only cluster with no instrument.** `PickShipTarget`
  returns on `TruePD` and interceptions write no row (M1, M2, M9), so nothing in this cluster can be
  scored until the log grows. Do not buy it to answer a question.
* **ordnance stays out of champion hunting** by standing order - the LRM signature prevents every other
  family - so treat it as measured and frozen rather than a candidate (M20 remains open and off this path).
* **relic cannot be researched at all.** It is found, not bought, so it is not in the purchase order and
  never competes with a research choice. It is also unlearnable either way: a node that lands a missile, a
  shield and a disintegrator at once moves three dials and measures none.

### The walk: the frontier is modules and hulls, not bands

Era 1 is a **budget**, and 1,830 is where the Human ladder cuts band 1 - a cut made on **weapons**
(`MassDriver_dual` 1,830, then 640 points with no new gun). It is not a cut in the tree. Every module
and hull lands at its own `reach` (root-cumulative research, `era-human.json`), and the ones that
matter at the edge are:

| reach | what lands | state |
|---|---|---|
| 0 | `NuclearReactorSmall`/`Med`, `BasicFuelCell`, `Engine` 1x1, `Cockpit`, `PowerConduit`, `SteelArmorSmall`, `ArmoredTurret`, `LaserTurret`, `LaserTurretHeavy`, `Railgun` - the Human free opening | in use |
| 480 | Gunboat 70 cells, Heavy Gunboat 94 cells (`FrigateConstruction`) | in use |
| **1,680** | **LightCruiser 310 cells, Light Carrier 420** (`Cruisers` 1,200) | **never flown** |
| 1,830 | `DualMassDriver_2x5` - the last gun inside the cap | unbuilt |
| 2,150 | `Shield_10KW` (`HeavyShields` 1,500) | above the cap by 320 |
| 2,470 / 2,620 | `EnergyPDRapid`, `Phalanx PD` / `EnergyPDHeavy`, `FlakAA Cannon` | above the cap |

Two builds follow, and neither needs a new dial:

* **The LightCruiser is legal at 1,830 and has never been flown.** `Cruisers` reaches at 1,680 and
every part it needs is reach 0, so hull + free reactor + free `ArmoredTurret` + free armour fits with
150 points spare; only `FrigateEngine` (360) and `Fusion Reactor` (450) do not. It is 310 cells
against the Heavy Gunboat's 94 - a hull rung *inside* the era, not above it. Fly it before buying
anything over the cap.
* **The first rung above the cap is 320 away, not 640.** `Shield_10KW` at 2,150 is nearer than the
first PD gun at 2,470, and every measured champion's defence is `Shield_1KW`, so the shield upgrade is
a substitution inside the defence cluster - one dial, one instrument (§4.2), which is what a cell needs.

Counted from `reach`: 113 of 168 non-secret modules sit at or below 1,830, the same 113 `nn/SCHEMA.md`
records for band 1. The walk is ordered by that number, cheapest first: build at each module and hull
that turns a dial an instrument already reads, write the reach beside the design, and treat a band as a
name for where the guns ran out, not an edge of the tree (M35).

### How a knob becomes a flight

The cluster table is a purchase order; the knobs are the work. Every flight in this phase is one of three
kinds, and they run in this order:

1. **Screen - one knob, two builds.** Read the scoreboard first: `L`, dealt, taken, and the time the last
   hit landed. Whichever of the four is wrong names the knob in the table above, the cluster table says
   which research owns it, and the pair is two builds that differ in that one dial and nothing else: same
   hull, same stance, same defence, same cell count, cells swapped 1:1. That is a **cell**, worth n >= 3
   both seats. A build that moves two dials is not a screen, it is a guess with a log attached.
2. **Saturate - the same knob, the next node up.** Stay inside the cluster while the next node can still
   move the reading. That is the stopping rule the cluster table buys: when the best node in a cluster has
   been flown and no other node at that band turns the same dial, the knob is done for era 1 and the cell
   closes. Beam has nine nodes; after `LaserTurretHeavy` (235 dps at 4,500) there is nothing left at that
   band to buy, so the beam rung is finished rather than merely measured.
3. **Compose - two knobs, four builds.** Knobs are not additive: store x gun cost (M23), shields x facing
   (M7), speed x band (M17). A ladder of one-knob cells can therefore sit on a local best, and coordinate
   descent will call it a champion. Once three or four knobs are screened, fly the **2-knob grid over the
   winners only** - four builds, both seats, two levels each - and read the interaction off the diagonal.
   That grid is where a champion comes from; the screens only decide which knobs earn a place in it.

The order inside stage 1 is fixed by what invalidates what: **store, then flow, then guns, then defence,
then speed.** An upstream knob can zero a downstream reading - a starved gun shows 0 dps whatever the gun
is worth (M23) - so a screen flown out of order does not just waste a flight, it files a false cell.

What this is not: a dimension. The corpus records dimensions; a knob is a thing the experiment moves. The
clusters add no axis to the data - they answer one question, *where does the next cell's module come from*,
and they answer it with a cost instead of an opinion.

## 1. The four things that kill a design before combat

Cheapest checks first; all four are refused or ignored rather than flagged politely.

1. **Completion under 75 %** — the fraction of hull cells filled. Fill the grid; leftover pockets get
   armour.
2. **A Critical issue** — `LowWeaponPowerTime` (a gun that cannot fire), `LowOrdnance` (no ammo),
   `LowWarpTime` (too heavy for its engines), `OneTimeFireEfficiency`.
3. **`NEVER-IN-RANGE`** — it cannot cross into its own shortest weapon range inside a 60 s flight from
   a 10,300-unit start. A 4,500-range ship needs speed you do not have in era 1.
4. **A malformed file** — `Modules=N` must equal the exact count of placement lines under it, or the
   game cannot find the design at all: `SPAWN-FAILED|Failed to find ship template`.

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

## 3. Attrition: shoot first, shoot most, keep shooting

Attrition is `dealt / taken` — you win it by being inside your own range longer than the enemy is
inside his, and by converting cells into damage. Three levers, in order of size.

### 3.1 The range rung is the whole game

Range beats tonnage beats stance. Build at the **top rung you can afford**; among equals, the longest
gun that fits.

| rung | gun | research | production | result |
|---|---|---|---|---|
| brawler | `ArmoredTurret` 9,100 | 810 | 288 | loses to anything longer |
| alpha | `LRMmk1` 13,000 | 810 (era 1) | 309 | beats the brawler without taking a hit |
| standoff | `ArmoredMissile` 18,000 | 2,410 (above era 1) | 726 | 40-0, exchange 3.89 |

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
| band laser | `LaserTurretHeavy` → `DualHeavyLaser` | 4,500 | 470 / 2 s | **235** | 3x3 | best damage in the band, untested as a build (M10) |
| band cannon | `AF_Repeater` | 4,600 | 25 / 0.2 s | 125 | 2x2 | power-hungry; 876 hits / 21,900 raw measured |
| brawler | `ArmoredTurret` | 9,100 | — | 185 | 2x2 | 25 mass, 6 power |
| standoff | `LRMmk1` | 13,000 | — | — | — | 6 launchers = 0.92 vs the missile boat |

The Tier-0 answer under 810 research is one design: `ArmoredTurret` x9 on a Heavy Gunboat plus armour
and a reactor, production ~288. Every cheap rung converges to it.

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
61,200 / 4,805 = 12.74). **There is no afterburner module in era 1** — the only afterburner files in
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
replicate.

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
python3 /mnt/fire/StarDrive/combat-data/tools/rangecheck.py /mnt/fire/StarDrive/combat-data/arena-<stamp>.json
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

Exploration runs at `STARDRIVE_COMBAT_SECONDS=60`; the cap is 240 s when the variable is unset, and every
fight here ends early anyway because something dies.

### 9.6 The test battery

| ship | what it tests |
|---|---|
| `SC Stance HoldPosition` | a stationary 4-gun target: does the design hit at all |
| `b2c5` | the 9,100-range kinetic brawler, 312 production: the era-1 mirror |
| `TL Missile t810` | era-1 missiles, 312 production |
| `b3c6` | 18,000-range standoff, 726 production: the wall. Era 1 cannot beat it — expect 0 damage |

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

## 10. Hull ladder: one era of technology is one hull class

Hull tech costs, with the root-cumulative **reach** that actually decides legality: Hunter 0
(`Corvettes` 200, free for Humans), Gunboat and Heavy Gunboat 480 (`FrigateConstruction`, reach 480),
LightCruiser 1,200 (`Cruisers`, reach **1,680** - inside era 1), Battleship 3,500 (`Battleships`,
reach 5,180), Dreadnought (`Titans`, reach 11,680). Each rung is a wall a smaller hull cannot build around: era-1 and era-2 **frigates lose 0/9
against light cruisers**, dead in 11 s; **light cruisers lose 0/12 against battleships**, dead in 15 s
while taking 54,525–88,516. Do not spend a build on the smaller hull and hope.

## 11. The self-update - what you do at the end of every run

This file is not maintained by hand. The operator (you) updates it after every run, **before** the
result is reported. The update is part of the run, not an optional tidy-up.

1. **Every claim that was flown becomes a matrix row**, or an existing row gains an `n`. A result that
   exists only in the chat did not happen.
2. **Anything that cleared the noise floor is promoted** into the step it belongs to, as one sentence
   with its `(M#)`; the row's status becomes `frozen -> §N`. The row stays in the table forever.
3. **Anything that failed to replicate stays OPEN** with the observation attached. Do not delete a
   failed probe - the next run needs to know it was tried and what it looked like.
4. **Recompute the header percentage** from the table at the top. A closed cell changes it; if the
   number did not move, say so and move on.
5. **Update the header date**, and on a content change re-open every MEASURED cell whose trigger fired.

Never: hand-edit an `arena-*`/`duel-*` file, soften a claim to keep it, or write a step sentence the
matrix cannot trace back to a file on disk.

---

<!-- FOOTER. Everything below is the learning matrix: open questions and their evidence.
     Nothing below this line is a build instruction until it is promoted into §1-§10 with an ID. -->

# The learning matrix

## What this is, and what it is not

It is tempting to call this a neural net: inputs, a forward pass, a loss, and learned units that freeze
into the procedure. The vocabulary is useful where it touches data and misleading everywhere else.

**What is real:**

| net word | here |
|---|---|
| input `x` | the design vector: hull, cell budget, gun set x count, defence set x count, plant count, engine set, stance. ~10 discrete knobs |
| forward pass | §1–§10. The steps *are* the current weights |
| loss `L` | `taken / dealt` per fight, median over n. Lower is better; `1.00` is break-even |
| gradient | **ablation** — change one knob class, hold everything else bit-identical, re-fly |
| weight | confidence: `n` flights and the margin over the noise floor |
| freeze | promotion into a numbered step, keeping the cell ID as a backreference |

**What is not real, and why it matters:**

* **There is no parameter vector to descend.** The rules are ~20 hand-written constraints and most of
  the knob→outcome mapping is already closed-form: `stl = Σthrust/mass`, stance aim = f(offensive
  ranges), power = shots/shot cost. Gradients on a solved equation is a sledgehammer; the equation is
  right, and it is right in one line.
* **What is genuinely unknown is not differentiable.** "Does PD kill missiles", "does one wall survive
  a flank", "does 4,500 in the battery stall the close" are discrete structural questions. One
  controlled flight pair answers each; ten thousand gradient steps average the answer away.
* **The outcome is gated by the seat and the bell.** The second-listed ship wins 62 %, and 13 % of
  flights sit at the timeout coin-flip. A net trained on raw wins learns the seat first. Fit it out and
  the residual signal on 2 reps per cell is inside the noise.
* **An unfalsifiable frozen rule rots.** The content has moved past 14b (owner, 2026-11-28): every
  MEASURED cell records the version it flew on, and a content update re-opens all of them by default.
  A step with no falsifier cannot be re-opened, so it is quietly wrong forever.

So the ledger is what gets written down: three tiers, one claim per row, each row reproducible from its
spec.

### Tiers

| tier | meaning | how it got there |
|---|---|---|
| **LAW** | true by reading the content or the code. Reproducible without flying | quote the file and line |
| **MEASURED** | flew, paid, replicated. n >= 3 or both seats twice | the loss and the evidence path |
| **OPEN** | a question with a probe attached | the probe must name the baseline and the one knob |

### Noise floor, before any claim

* `|ΔL| < 0.11` is inside the seat effect. Do not call it.
* `n < 3` is a signal. Write it as OPEN with the observation, not as MEASURED.
* A fight that ends by kill reports an exchange over the time it lived. Compare lives too, or a fast
  death will look like a large exchange.
* Both seats, always: the same design listed first and second. The seat is not symmetric.

### The ablation protocol (this is the optimizer)

1. Freeze the baseline: same hull, same cell count, same stance, same plant count. Write the one knob
   that differs.
2. Fly both, both seats, `n=3` minimum.
3. Compute `L` per fight; take the median. ΔL is the credit assigned to that knob — no other knob gets
   any.
4. If `|ΔL| >= 0.11` and it repeats, the knob is a cell. If it does not repeat, the cell stays OPEN and
   the observation goes in with it.

## Adding a cell

A cell is one table row and four rules:

* **One claim, one sentence, falsifiable.** "Shields beat equal-cell armour in a gun duel" — not
  "shields are good".
* **The probe is a spec line.** If you cannot write the flight that settles it, it is not a cell.
* **The evidence path is a file on disk.** A claim with no file is a guess with a table around it.
* **The re-open trigger is mandatory.** `content update`, `hull or module change`, `stance code change`,
  or a named contradiction. A frozen cell without a trigger stays wrong.

Promotion: MEASURED → append it to the relevant step as one sentence with `(M#)` at the end, and flip
the row's status to `frozen -> §N`. The row stays in the table forever; the step carries the claim, the
matrix carries the evidence. Demotion is the same operation in reverse: status back to OPEN, and the
step sentence is deleted, not softened.

## The six axes, which is what this phase is learning

These are the knobs the LLM is being taught before any net is trained. The net inherits them as its
input space; the matrix is where each one is earned.

| axis | the question | cells | state |
|---|---|---|---|
| **defensive weaponry** | does PD pay for its cells, and against what | M9, §6 | laws measured, benefit unmeasurable (blocked) |
| **speed** | when do cells of thrust beat cells of armour | M17, §4.4 | formula closed-form, the trade unflown |
| **armour and shields** | which defence, and at what split | M6, M11, M18 | endpoints measured, the split open |
| **layout vs stance** | which flank, which wall, what aim | M7, M8, M12, M13 | two measured, two open |
| **power** | does the plant cover simultaneous fire, not average draw | M19, §3.2 | per-shot numbers known, stall never read back |
| **ordnance** | does the magazine outlast the fight | M20, §3.2 | one number known (`ordMax 72` = 22 s), no probe |
| **drain and disable** | does tech that deals no damage pay for its cells | M22, M24, M25, M26 | siphon measured and negative; ion, EMP, tractor unflown |

And one thing that is not an axis but is the goal: **the build has to transfer across damage families**
(M21). Everything above is taught on one family at a time; that cell is what makes the line
family-agnostic instead of a pile of laser ships with the labels changed.

## The matrix, as it stands (2026-11-28)

| id | tier | claim | probe / input | loss | n | status |
|---|---|---|---|---|---|---|
| M1 | LAW | PD cannot target ships; `PickShipTarget` returns on `TruePD` (`Weapon.cs:555`) | 12 `VulcanCannon` + 8 `LaserCannon`, no offensive guns | dealt 0 | 1 | frozen → §6 |
| M2 | LAW | nothing that shoots ships can intercept missiles (`Projectile.cs:1067`, `Beam.cs:282`) | code read | — | — | frozen → §6 |
| M3 | LAW | no afterburner exists; `stl = Σthrust/mass` | engine table, validator | — | — | frozen → §4.4 |
| M4 | LAW | stance aim uses **offensive** ranges only; `TruePD` filtered (`Ship.cs:1043`) | `ActiveWeapons` + formula | — | — | frozen → §5 |
| M5 | MEASURED | the longer gun wins: 18,000 missile vs 9,100 turret | `b3c6` vs `b2c5` | ex **3.89**, 40-0 | 40 | frozen → §3.1 |
| M6 | MEASURED | shields beat equal-cell armour in a gun duel | 5 `Shield_1KW` + 5 reactors vs 48 armour | 0.65 vs 0.46; 0.37 vs 0.15 | 2+2 | frozen → §4.2 |
| M7 | MEASURED | one wall on the held flank beats a symmetric wall | `LLM Shield 5R` vs `LLM Shield 5R BR` | 0.76 vs 0.14 | 2 | frozen → §4.3 |
| M8 | MEASURED | broadside holds range better than orbit at every band | `LLM Broadside LRM` vs `LLM LRM Orbit` | 0.92 vs 0.39; 0.53 vs 0.45 | 2 each | frozen → §4.3 |
| M9 | OPEN | PD actually kills incoming missiles | ±PD on one hull vs `TL Missile t810`; count `ArmoredMissile` launches vs hits in the hits csv | unknown — interceptions write no row | 0 usable | open. Blocker: no interception log. Needs a missile-row count, not a PD-row count |
| M10 | OPEN | `LaserTurretHeavy` (4,500, 235 dps) is the chaser's gun | 4 `LaserTurretHeavy` on the intcep hull vs `b2c5`, vs an `AF_Repeater` twin | 87 dps `LaserTurret` measured 350 dmg in 8.5 s | 0 | open. Highest-value probe in the matrix |
| M11 | OPEN | the chaser dies because of defence, not guns: armour vs shields on the speed hull | `LLM Intcept NoPD` (0.23) ± 2 `Shield_1KW` (`LLM Intcept Shield`, 0.08) | 0.23 vs 0.08 | 4 | open. Shields cost 97 `stl` and doubled damage taken — but n is 2, so this is a signal |
| M12 | OPEN | a 4,500-range offensive gun in the battery stalls `AttackRuns` short of its own plasma | aim 3,060 vs 900 on the same hull; closest 5,705 vs 788 | dealt 0–8,111 | 10 | open. Confounded with the PD fit — re-run the ablation with stance held |
| M13 | OPEN | plasma works at 1,000 if the stance is `ShortRange` and nothing longer is aboard | plasma-only hull, `ShortRange`, vs `b2c5` | closest 788 | 2 | open |
| M14 | MEASURED | the seat is worth ~0.11 of exchange; attacker side averages 0.89 | whole stance matrix, both seats | — | 716 | frozen as the noise floor (§0.1) |
| M15 | MEASURED | one era of tech = one hull class | frigates 0/9 vs cruisers; cruisers 0/12 vs battleships | — | 21 | frozen → §10 |
| M16 | OPEN | 1v1 cannot see formation effects; two brawlers cost less than one missile ship and the arena cannot fly them | needs 2v2, which the harness has no mode for | — | 0 | blocked. Not a ship question until the harness grows |
| M17 | OPEN | speed is a budget, not a stat: at constant total cells, 8 cells of thrust beat 8 cells of armour on the intcep hull | `LLM Intcept NoPD` (20 `CombatEngine_2x1`) vs the same hull at 16 engines + 8 `SteelArmorSmall`; read closest approach and last tick | 0.23, dead 8.5 s | 2 | open. `stl = Σthrust/mass` is closed-form (§4.4); whether the cells pay is not |
| M18 | OPEN | the shield/armour **split** decides the exchange, not the total defence cells | `LLM Shield 5R` (20 `Shield_1KW` + 29 armour) vs a twin at 10 shields + 33 armour, same hull, guns, reactors, stance, vs `b2c5` | endpoints 0.76 vs 0.36 (§4.2) | 2+2 | open. Both endpoints are measured; the middle of the curve is the build question |
| M19 | OPEN | the plant must cover simultaneous fire, and `LowWeaponPowerTime` is dps the matrix has never counted | `LLM Shield 5R` at 20 `Fusion Reactor` vs 18 + 8 armour cells; read `LowWeaponPowerTime` and dealt on both | — | 0 | open. §3.2 has every per-shot number; no flight has ever read the stall back |
| M20 | OPEN | ordnance depth, not launcher count, caps a missile line at ~22 s | same six `LRMmk1`, +2 `OrdnanceLockerSmall` in place of the armour cells that fill that space, vs `b2c5`; read `LowOrdnance` and hit rows after 22 s | 0.92 baseline | 2 | open. `ordMax 72` ÷ 6 launchers = 12 salvos is arithmetic; the locker's worth is not |
| M21 | OPEN | family is second-order to band: at equal cells and the same range rung, a kinetic and an energy fit are inside the seat floor | first the legal list (`tools/erapool.py legal` + `catalog.txt`, budget <= 1,830) per damage family, then the closest same-band cross-family pair at 18 cells on §7's skeleton, both seats, n = 3. Era-1 candidates miss by a rung: `ArmoredTurret` (kinetic, 9,100) vs `LaserTurretHeavy` (energy, 4,500) | — | 0 | open. **The goal depends on it.** If era 1 has no same-band cross-family pair, the family switch is a mod-phase question and G1 must be claimed per family, not across families |
| M22 | MEASURED | siphon strips **shield power** into the firer's own store and deals no hull damage (`ShipModule.cs:1081-1088`) | 4 `SiphonBeamTurret2x2` (16 cells) + 3 `LaserTurret` vs the identical hull with those same cells as armour, vs `LLM Shield 5R`, both seats | siphon `raw` **0** across 555 and 1,533 hit rows, `shieldPowerAfter` -12/tick per beam; L **46.0** with siphon vs **27.8** for the armour control, attacker seat, both lost | 2+2 | closed as a **negative**: a siphon ship is a support, never a champion |
| M23 | LAW | a shot must fit in the **store** before it can fire at all - 100 per reactor, 2,000 per `CombatEngine_2x1` | validator `powerStore` vs `energyPerShot` | store 200 against 507/shot: `OneTimeFireEfficiency` Critical, 0 shots; same hull at store 4,200 fires | 3 | frozen → §3.2 |
| M24 | OPEN | ion `PowerDamage` lowers the enemy's fire rate at equal dps | 3 `IonBeamTurret2x2` (6,700) + 3 `LaserTurret` vs the same hull with the ion cells as lasers, vs `b2c5`, both seats, n = 3; read damage ticks per second on both | — | 0 | open. Legal at 1,830 (`Ionic Weaponry` 350, `IonBeam` 55 dps) |
| M25 | OPEN | EMP disables systems but only through armour, never through shields | `EMPTurret2x2` + a kinetic finisher, vs an armour build and against a shield build, both seats | — | 0 | open. Legal at 1,830 (`EMP Cannons` 700); `ShipModule.cs:963` gates on not hitting shields |
| M26 | OPEN | a tractor beam can hold a kiter inside the short band | `TractorBeamTurret2x2` + plasma, `ShortRange`, vs `LLM Broadside LRM`; read samples `distance` | — | 0 | open. Legal at 1,830 (`Tractor Beam` 400) |
| M27 | OPEN | the arena stalls an undecided pair at ~15 s with both ships alive, censoring all later exchange | `LLM Beam Band` (6 `LaserTurretHeavy`) vs `b2c5`, both seats: last hits at 15.0 s and 15.3 s, both ships at 37-40 %, then 44 s of `AwaitingOrders` / `inCombat 0` | 5 and 9 shots fired in 60 s | 2 | open. **Measurement blocker**: read the hit window before quoting any exchange from a long flight |
| M28 | LAW | the era-1 tree is one purchase order, not a wall: 70 module-bearing nodes in ten labels - nine purchasable clusters plus the found relic branch - no purchasable cluster entering above 520, none finishing above 1,500 | `era-human.json` cost walk, grouped by knob | — | — | frozen → the tech clusters |
| M29 | OPEN | one-knob screens do not compose: the best single-knob build loses to a 2-knob grid over the same winners | screens on store, flow, gun and defence, then the 2-knob grid at two levels (4 builds), every step both seats, n = 3; compare the best single-build against the best grid build | — | 0 | open. First grid flown 2026-11-28 (24 flights) and **void**: both heavy low-store builds fired 0 shots (M30). Refly after the fire check |
| M30 | LAW | a design that passes the shipyard can still fire not one shot: 4 `LaserTurretHeavy` with 6,400 store, 1,270 flow and `gunRange 4500` fired **0 shots in 6/6 flights**, while its 9 x `LaserTurret` twin in the same 108 cells fired 42-44 | `LLM S Heavy` vs `LLM S Lamp`, both seats, vs `b2c5` | dealt **0** vs 2,100-2,800 inside an 11-12 s window | 3+3 | frozen → §9.2; the driver is the gun node, not the layout or stance (M33) |
| M31 | LAW | the duel json's `Duration` and `Steps` are the **run's**, not the flight's: 6 armour flights all 43.63284 s, 18 saturation flights across three different designs all 19.733204 s, 24 grid flights all 17.56657 s | all 48 flights of 2026-11-28 13:07 | — | 48 | frozen → §0.2 |
| M32 | MEASURED | armour grade is not a knob at this level: 29 `SteelArmorSmall` → 29 `PlaSteelArmorSmall` (identical cells, identical placements, +29 mass, one module swapped) moves L by +0.04 attacker / -0.03 defender | `LLM Shield 5R` vs `LLM Arm Pla`, both seats, same run, vs `b2c5` | att **0.61 → 0.65**, def **0.74 → 0.71** - both inside the 0.11 floor | 3+3 | **closed, no effect**. The 2.75 / 1.14 first reported for this cell came from the broken attribution and is withdrawn |
| M33 | LAW | a gun fires only inside its own `BaseRange`, and against a fixed opponent the standoff does most of the work: of 543 flight-sides that never closed inside their range, **0 fired**, while 10202 of 10254 that did fired | the whole duel corpus (`duel-*.json`, 10797 single-brand flight-sides), including `LLM S Heavy` / `LLM S Heavy P` / `LLM S Heavy F` vs `b2c5` | silent sides sit at 4,764-10,304 against ranges of 4,000-9,100; the one laser-3x3 flight that closed to 4,236 fired 2 shots | 10797 sides | frozen → §9.2. A 3x3 footprint is **not** the defect: `LaserTurretHeavy`'s 18 silent flights were all outside 4,500, and the 2x2 `LaserTurret` (range 4,000) is silent in the same way whenever the fight stays beyond 4,000 |
| M34 | OPEN | `DisruptorTurret2x2` is the real never-fire: 84 of 112 flight-sides never fired, 48 of them while the fight was **inside** its 6,000 range | `e1a` tag across the corpus; Disruptor hulls vs `b2c5` and kin | closest approach 39-5172 in the silent-inside sides; 28 sides did fire, so the gun is not dead | 112 | frozen → §9.2, open item. Same signature the 3x3 laser first looked to have, but distance does not explain it |
| M35 | LAW | the 1,830 era line is a **weapon** seam, not a tree seam: `DualMassDriver_2x5` (1,830) is the last gun inside it, three modules land in the 640-point gap, and `Shield_10KW` (2,150) is the first combat module above it | `era-human.json` `reach` over every module and hull; `docs/era-explorer/human-eras.md` ("The 1830 → 2470 weapon seam is not empty") | — | — | frozen → the tech clusters |

### What the open cells say in order

1. **M10 first.** It is a build, not an argument: the band's best damage is untested and every chaser
   so far used 87–125 dps.
2. **M21 second**, because the goal is a line per family and this cell decides whether "per family" is a
   real constraint or just range in disguise.
3. **M11 and M18 third.** Survivability is the binding constraint (8.3–8.5 s dead) and the defence split
   is the knob with the most leverage on it; M11's shield result needs n before it is a claim.
4. **M19 and M20 fourth.** They are single-knob, cheap, and they invalidate every dps figure taken while
   the plant was starved or the magazine empty. Read them before trusting any exchange number.
5. **M17 fifth.** Speed is the axis with a closed-form answer and an open budget question.
6. **M9 sixth**, and it needs a different read: count missile rows, not PD rows. Until then PD stays
   unmeasured and is never counted as a defence in a design decision.
7. **M16 last**, because it is a harness change, not a flight.
9. **M29 after the first four screens.** The screens choose knobs; the grid chooses the ship. Until the
   grid has been flown, the best build on file is the best single-knob build, which is not the same thing.
10. **`DisruptorTurret2x2` is silent inside its own range** (M34): 84 of 112 flight-sides, some closing to 39 against
    a 6,000 range. Fly one controlled pair - Disruptor against `LaserTurret` in the same hull - before calling it a bad
    gun. Note also that standoff is a per-opponent constant: the silent sides cluster at 5,000-7,500 against `b2c5`, so
    any gun under 5,000 is untested against it by construction and its range tier must be bought before it can be judged.
8. **M27 before any long flight.** A pair that stalls at 15 s hides 44 s of exchange; check the hit
   window first, or the exchange you quote is a partial one dressed as a whole one.
