---
name: llm-ship-construction
description: Build StarDrive fighting ships by hand (no era cap; a cap is a requested run) - author the .design yourself, validate with the shipyard, fly it in the arena, then record the measured loss. Starts with the goal, the sign-off criteria, how far the net is, the table of knobs (every dial a ship exposes and the instrument that reads it back) and the ten labelled tech clusters (which research buys which knob); the steps are the frozen knowledge; the learning matrix below the footer holds everything not yet earned and is updated at the end of every run; starts every call by checking which mod is loaded, then reads that mod's resource directory (one file per tech cluster) - one skill, never a skill per mod; and the civilian and orbital hulls (freighter, colony, construction, station), whose laws are area budgets and empire defaults rather than exchanges.
---

# LLM ship construction (StarDrive, no script)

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
| the knobs | before §1 | every dial you can set, and the instrument that reads it back |
| the tech clusters | before §1 | the ten labelled clusters - a cluster is a knob-set, not a damage family |
| report and logs | §0 | how to write a result down, and every path the data lands in |
| a mod's data | §10b | one resource directory per mod under `references/mods/<mod>/` (schema in `references/mods/SCHEMA.md`), read after this file routes to its `00-index.md` |
| resource files | §10b (index) | the register of `references/` files with when to reach for each - vanilla strategies, engine movement, fleet sort/move, a mod's numbers; this file stays the entry point, the files carry the detail. Terminology: a loaded *content* (a mod folder, or vanilla as a content) - general resources hold mechanisms, content resources hold that content's module/tech numbers |
| the steps | §1–§10 | **frozen** knowledge. Measured, paid for, no longer under discussion |
| the self-update | §11 | what you change in this file at the end of every run |
| the learning matrix | after the footer | open questions, each with the flight that settles it |

Nothing enters §1–§10 except through the matrix. Nothing leaves the matrix without a loss.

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

## Progress to the net: **45 %** (2026-11-28)

Work-weighted readiness for the net described in `nn/SCHEMA.md` - what is built, what is not. It is not
an instrument reading: it is the honest split between scaffolding and the two things a net cannot do
without, a labelled corpus and training code. Recompute it at the end of every run (§11).

| component | weight | now | points |
|---|---|---|---|
| replayable environment - arena, specs, caps, two seats, 5,335 flights on disk | 15 | done | 15 |
| telemetry and the loss contract - csv/json, median, censoring, seat floor | 10 | done | 10 |
| design -> vector, pool -> action (`nn/SCHEMA.md`, `tools/nnshape.py`) | 10 | shape written, no exported set | 4 |
| labelled corpus - controlled pairs, both seats, n >= 3, all six axes | 25 | 38 rows, 15 open, ~2 reps each | 7 |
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
| 16 | wing (hangar ship) | hangar slot `hangarShipUID`; `STARDRIVE_COMBAT_WING` or the 4th spec field | json `Carriers[].Hangars[].Launched[]` damage/hits | §7b |
| 17 | carrier sensor range | `Sensor1x2` / `Sensor2x2` count | json `AttackerSensor`; launch radius = sensor radius | §7b |
| 18 | station stance | `DefaultCombatState` in the `.design` (station hull has 0 thrust) | json `DefaultCombatState`/`CombatState`; samples `combatState`, `desiredRange` | §7c |
| 19 | troop bay + barracks | `TroopAssaultBay` count; barracks `TroopsSupplied` | snapshot `TroopBays`/`TroopCount`/`MechanicalBoardingDefense`; json `TroopLandings`, `Boardings` | §7c |
| 20 | cargo share | hold modules x cells against the hull's surface | derived `Role` and `CargoSpaceMax` in the spawn snapshot | §7d |
| 21 | orbital slot | station vs platform role; `IsShipyard` hull | colony screen orbital count (27 / 3), `GetMaintenanceCost` | §7d |
| 22 | module placement (damage map) | which cells carry armour vs store/reactor/gun, within slot `Restrictions` | `MODULEDIED` pooled by cell (fleet) or hits-csv by `moduleX/moduleY` (arena); re-probe deaths/hull% | m4, M39, M40 |

Two rules the table encodes:

* **One knob, one instrument.** If you cannot name the column that reads a dial back, you cannot claim
  the dial - you can only describe the fight.
* **Store before flow, flow before guns** (M23). A hull whose store is smaller than one shot has zero
  dps whatever the reactor arithmetic says, and the yard says so before you spend a flight on it.

Knobs 1-10 are cell-for-cell trades: every one is bought by giving up cells of something else, so a
knob is only ever worth its opportunity cost. Knobs 11-15 are the drain family - they spend cells on
denying the enemy rather than damaging him, and 11 is the only one with a measured answer so far.

## Tech clusters - what to research for which knob

The tree is **135 nodes**, and 65 of them carry no ship module at all -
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
* **drain is a support row, not a champion row.** Nine nodes, all of them already in the tree, and the one
  measured member (siphon, M22) is a negative that cannot reach boarding defence at all (M50). Its cells
  belong on a hull that already wins without them.
* **pd is the dearest combat entry (520) and the only cluster with no instrument.** `PickShipTarget`
  returns on `TruePD` and interceptions write no row (M1, M2, M9), so nothing in this cluster can be
  scored until the log grows. Do not buy it to answer a question.
* **ordnance stays out of champion hunting** by standing order - the LRM signature prevents every other
  family - so treat it as measured and frozen rather than a candidate (M20 remains open and off this path).
* **relic cannot be researched at all.** It is found, not bought, so it is not in the purchase order and
  never competes with a research choice. It is also unlearnable either way: a node that lands a missile, a
  shield and a disintegrator at once moves three dials and measures none.

### The walk: the frontier is modules and hulls, not bands

The frontier is the module map, not a band. Every module and hull lands at its own `reach`
(root-cumulative research, `era-human.json`); that number reconstructs a run, it does not gate one.
1,830 is where the Human ladder happens to cut band 1 - a cut made on **weapons** (`MassDriver_dual`
1,830, then 640 points with no new gun) - and the table below keeps each rung's reach so a capped run
can be rebuilt. Nothing here refuses a part:

| reach | what lands | state |
|---|---|---|
| 0 | `NuclearReactorSmall`/`Med`, `BasicFuelCell`, `Engine` 1x1, `Cockpit`, `PowerConduit`, `SteelArmorSmall`, `ArmoredTurret`, `LaserTurret`, `LaserTurretHeavy`, `Railgun` - the Human free opening | in use |
| 480 | Gunboat 70 cells, Heavy Gunboat 94 cells (`FrigateConstruction`) | in use |
| **1,680** | **LightCruiser 310 cells, Light Carrier 420** (`Cruisers` 1,200) | **flown, `LLM KIN R6 Cruiser` L 0.65** |
| 1,830 | `DualMassDriver_2x5` - the last gun before the 640-point gap | flown, R5 L 0.22 |
| 2,150 | `Shield_10KW` (`HeavyShields` 1,500) | unbuilt, 320 past the band edge |
| 2,470 / 2,620 | `EnergyPDRapid`, `Phalanx PD` / `EnergyPDHeavy`, `FlakAA Cannon` | unbuilt |

Two builds follow, and neither needs a new dial:

* **A bigger hull changes the power problem before it changes the fight.** 310 cells against the Heavy
  Gunboat's 94 puts the plant block off the gun line, so the conduit run is part of the design (M37);
  the cruiser rung then flew 0.65 against the frigate's 0.22 because its gun is 2,800 shorter, not
  because the hull was wasted.
* **Buy the dial, not the number.** `Shield_10KW` at 2,150 is nearer than the first PD gun at 2,470, and
  every measured champion's defence is `Shield_1KW`, so the shield upgrade is a substitution inside the
  defence cluster - one dial, one instrument (§4.2), which is what a cell needs.

Counted from `reach`: 113 of 168 non-secret modules sit at or below 1,830, the same 113 `nn/SCHEMA.md`
records for band 1. That is a census, not a gate - the other 55 are flyable today and the nearest are
cheap (2,150 shields, 2,470 PD). Build at each module and hull that turns a dial an instrument already
reads, write the reach beside the design, and cap a run only when it is asked for (M35).

### Design sets and the research walk

The walk runs over *designs*, not only over techs, so the design set is the other half of the tech
tree. With `DisableShipPicker` on, `ShipTechLineFocusing.UseShipTechProgression` re-scores every
researchable design on each pick: it sorts by the remaining locked bill, takes the cheapest
design's researchable techs, and jumps a hull tech when a design has only its hull left. With
`EnableShipTechLineFocusing` on, `ShipPicker` keeps one `BestCombatShip` until it is buildable and
multiplies each candidate's bill by `researchDepth / techsResearched` - a penalty for sharing few
already-known techs.

Measured on vanilla (170 priceable Human designs, cheapest-closure bills): the whole set is bought
out of **68 techs**, and only **22** of them - 16% of the sticker spend - sit off the top ship's
path. That is what line focusing usually gets for free: the set is a corridor, so the cheapest-bill
walk cannot wander. Three properties make a set branchy, and all three are authored:

- **dead ends** - a tech exactly one design needs. It is paid for and never reused; count them,
they are the cheapest thing in a roster to audit.
- **branches per rung** - a rung that opens a weapon family buys cheap techs later rungs reuse; a
rung that opens a *role* (carrier, bomber wing, station) buys a cluster for one hull.
- **bill shape** - off-path share is a ratio, so it falls when the top ship's bill is huge even if
the absolute detour did not shrink. Report off-path in credits beside the share, and per rung.

The focusing switch changes none of those numbers; it picks which ship is chased, never which
techs exist. At game start every design knows the same handful of techs, so the picker's ranking is
the cheapest-bill ranking either way. Treat focusing as a tie-breaker between similar bills, not as
a repair for a branchy set.

Two rules follow for any ladder we write:

- **an off-path budget per rung**, capped at roughly that rung's own bill or the next one's. It is
  600 credits against a 700 bill or 17 000 against a 25 000 bill - the same permission, and it grows
  on its own as the ladder gets expensive.
- **essential roles are scheduled, not drifted into.** A bomber, troop, carrier or station rung
  where the theme fields it; because it opens a role rather than a family it is the largest single
  detour a rung can take, and it wants the late half where the bills can carry it.

### The planetary-defence gate: when a troop ship pays

Invasion is priced by the defender's buildings, not by the attacker's ship. `TotalInvadeInjure` is
the sum of every military building's `InvadeInjurePoints` and it is applied in full to **every**
landing troop (`Troop.TryLandTroop` -> `DamageTroop(planet.TotalInvadeInjure)`), behind a garrison
that fights at full health. So "build troop ships now?" has a tech-score answer: compare the
defence ladder the defender can have reached against the assault techs the attacker holds.

Read **2026-12-01** from `game/Content` - **re-read it after any content change; these numbers are
a reading, not a constant**:

| tech | cost | reach | unlocks | injury added | cumulative | shield |
|---|---:|---:|---|---:|---:|---:|
| `Military` | 150 | 150 | Bunker 110 (Def 40, CS 50), Military Outpost 125 | 0 | 0 | - |
| `PlanetaryDefenseI` | 500 | 650 | Gun Emplacement 75, Colony Shield 150 | 1 | 1 | +300 |
| `PlanetaryDefenseII` | 1 000 | 1 650 | Planetary Shield 250, Heavy Autocannon 200 | 2 | 3 | +600 |
| `PlanetaryDefenseIII` | 2 200 | 3 850 | Planet Fortification 500, System Defence Torpedo 550, Cloud Peak 600 | 2 | 5 | +1 000 |
| `CorvetteSquadron` / `FrigateSquadron` | 550 / 800 | 1 150 / 1 950 | launch pads 350 / 550 | 0 | - | - |

Attacker side, same comparison: `FigateEngines` (220, reach 360) lands `NuclearBombBay2x2`;
`ShipboardAssault` (600, reach 1 100) lands `TroopAssaultBay` and `MarineBarracks2x2`;
`SustainedWarefare` (750, reach 1 850) lands the 6x3 barracks.

The rule of thumb, all else equal:

- defence reach **< 650** (Bunker and Outpost, no injury): plain troop ships are the cheapest route
  and the troop rung belongs to the early half.
- **650-1 650** (one point of injury, a Gun Emplacement): troops still work at two to three times
  the garrison, because a militia is 10 HP and every landing hull pays 1.
- **>= 1 650** (Planetary Shield and Heavy Autocannon, injury 3): budget bombers first. Bomb bays
  gate 1 290 points *earlier* than this, they kill the garrison (measured: 24 militia gone in
  600 s under 4 bombers) and they make the landing cheaper than the defenders.
- **>= 3 850** (Torpedo, Cloud Peak, Fortification, injury 5): the surface needs a wave, not a
  transport. Measured on a full garrison: 30 troops landed 23, injury took 115 of their 300 HP on
  touchdown, and the rest died killing one defender.

Where to read it each time: `<Cost>` in `Technology/Socio-logistics/PlanetaryDefense*.xml` and
`Military.xml`; `<Cost>`, `<InvadeInjurePoints>`, `<PlanetaryShieldStrengthAdded>` and `<Defense>`
in `Buildings/Military/*.xml`; `UnlockedMod` / `TroopsUnlocked` for the assault modules. Recompute
reach from the `<RootNode>` chain before quoting a crossover - repricing one node moves the gate.

### The shield is the tech gate: when a bomber wing stops paying

The same ladder read from the attacker's side. Defensive research buys `PlanetaryShieldStrengthAdded`,
and a bomb is one point of it (`NuclearBomb.BombHardDamage 1`), so each tier sets a bomb bill the
wing must pay inside its magazines - while the colony recharges 1 per 5 s under threat. **A wing
needs `shieldMax + 0.2 × seconds` bombs, against `bays × magazine` carried.** The tech raises the
bill; nothing on the wing side raises the supply except more bays.

Specs `combat-data/arena-tech-t{0..4}.txt` and `arena-tech-t{3,4}-{8,16}.txt` (published as
`scripts/specs/arena-tech-*.txt`): `bare` preset plus
`buildings=` (only what that tech unlocks), `level=4;habitable=28;troops=23;money=0;dock=0`,
`seed=41700`, 600 s, one arm per spec, 4 × `Neutron Bomber Mk2` = 32 bays unless doubled or
quadrupled. `t3` was flown twice and repeated exactly (660 bombs both times). Data `/tmp/tech-vanilla`.

| tech | shield | bays | bombs (shield) | first/last | min shield | outcome |
|---|---:|---:|---:|---|---:|---|
| 0 | 0 | 32 | 362 | 28.9 / 86.7 | - | wiped 56 s |
| 150 | 0 | 32 | 422 | 28.9 / 94.5 | - | wiped 54 s |
| 650 | 300 | 32 | 461 (311) | 28.9 / 98.7 | 0 @ 79 | wiped 97 s, 1 building destroyed |
| 1 650 | 900 | 32 | 660 (660) | 28.9 / 138.4 | 262 @ 139 | nothing on the ground; 0/4 alive |
| 1 650 | 900 | 64 | 1 208 (918) | 28.9 / 131.6 | 0 @ 105 | **wiped 116 s**, 8/8 alive |
| 1 650 | 900 | 128 | 1 091 (910) | 28.9 / 82.2 | 0 @ 76 | **wiped 80 s**, 13/16 alive |
| 3 850 | 1 900 | 32 | 8 | 42.5 / 42.7 | 1 892 @ 43 | 0/4 alive, dead at 17 s |
| 3 850 | 1 900 | 64 | 134 | 42.5 / 79.1 | 1 774 @ 79 | 0/8 alive |
| 3 850 | 1 900 | 128 | 959 | 39.0 / 118.9 | 957 @ 119 | 0/16 alive |

- **The crossover is `PlanetaryDefenseII` (reach 1 650).** A 32-bay wing kills a colony at PD I and
  cannot land one bomb at PD II; 900 shield is 2.2× its 676-bomb magazine. The measured floor, 262,
  is the model's: 900 + 0.2×110 ≈ 922 needed against 660 delivered.
- **Bay count multiplies per tier.** PD II costs ~6 hulls (922/169), PD III ~12 on paper - and the
  128-bay arm still failed because the wing died first: System Defence Torpedo and Cloud Peak kill
  all 16, so at PD III attrition replaces arithmetic as the limit.
- **The stock bomber arrives late.** First bomb at 28.9 s, outside the 25 s `BombingLeadTurns`
  window; the STSA D7 lands at 5.6 s. That is a hull property, not a tech one, and the ladder is
  otherwise identical in the mod (same seven building XMLs, same tech costs): only the magazine
  (169 vs 104 a hull) and PD III survival differ. STSA half and its table: `~/Code/STSA-Ship`
  (`specs/stsa-planet.md`, `specs/stsa-tech-*.txt`).
- **Design rule:** a bomber rung is worth buying while the target's defence reach is under 1 650.
  Above it, bombs are a shield-stripping wave at 128+ bays, never a siege.

### Bombs on a line hull: the vanilla answer

Above 1 650 the limit is surviving bays, and vanilla ships the hull that solves it:
`Alliance-Class Mk Ia Hvy Assault`, a `Terran/Battleship` with `Role=bomber`, **10 × Tactical
Nuclear Bomb Bay** and 23 large + 11 small ordnance lockers - **3 411 ordnance, about 1 700 bombs,
162 a bay** (2 ordnance a bomb; a bomb is 1 point of shield).

| design | hull | role | bays | ordnance | bombs | a bay |
|---|---|---|---:|---:|---:|---:|
| `Alliance-Class Mk Ia Hvy Assault` | Terran/Battleship | bomber | 10 | 3 411 | ~1 700 | 170 |
| `Hiver Invader mk1-a` | Opteris/Hiver | troopShip | 12 | 1 836 | 918 | 77 |
| `Acolyte bomber mk1-a` | Ralyeh/Acolyte | bomber | 8 | 1 786 | 893 | 112 |
| `DevilSpore mk1-c` | Pollops/Corpse Flower | bomber | 14 | 616 | 308 | 22 |

The last row is the trap: **bays are launchers, lockers are the magazine**, and a hull can carry
both without matching them. `DevilSpore` throws 14 bays for 22 bombs each - a burst, not a siege.

PD II (900 shield), same planet and seed as the ladder, specs `combat-data/bb-shield-{1,2,4}.txt`:

| arm | hulls | bays | bombs (shield) | first bomb | shield 0 | outcome |
|---|---:|---:|---:|---:|---:|---|
| `vb1` | 1 | 10 | 258 (258) | 90.6 s | never | **destroyed at 191 s**, no ground hits |
| `vb2` | 2 | 20 | 1 102 (953) | 90.1 s | 283 s | **wiped 355 s**, 55 % / 73 % left |
| `vb4` | 4 | 40 | 1 273 (923) | 84.9 s | 182 s | **wiped 198 s**, 4/4 at 100 % |

- **Two battleships wipe the world four bombers cannot touch.** The 32-bay wing got 660 bombs and
  left the floor at 262; 20 battleship bays broke a 900 shield and killed the colony.
- **One hull is a loss, not a cheaper option.** 258 bombs is 29 % of the bill, and the building guns
  end it at 191 s. A lone bombard ship draws every battery.
- **The line hull arrives late.** First bomb 85-91 s against the stock bomber's 28.9 s and the STSA
  D7's 5.6 s: a battleship is clamped to 300 speed on the approach and has to swing into orbit.
- **Fit a flank, never the line.** Same four hulls, same seed, against a 3-ship `M10R Hellstorm`
  fleet on a `bare` planet: orbiting they were 4/4 untouched and killed 3/3 cruisers; on `Bombard`
  they were 4/4 alive but two damaged (89 % / 75 %), killed 1/3, left two at 100 % - and wiped the
  planet at 116 s. The order does not disarm them: they stay in `Combat` and shoot back, but they
  hold the bomb orbit instead of chasing, so they trade two kills for the planet.
- **Two at PD II, three or four at PD III.** That is the whole fit; the rest of the line stays gun.

### Which class carries the bill: gunship, frigate, cruiser, battleship

The class question is one number: **bombs a hull**. Against PD II's ~900 shield plus 0.2 a second,
a wing has to deliver about 950 bombs, so the crossover is `950 / bombs a hull` - plus whatever
attrition adds. In vanilla that number is a **magazine ladder**, because bays are nearly flat while
lockers are not: the small hulls get small lockers (22 ordnance = 11 bombs each) and nothing bigger.

| class (hull) | stock bomb design | bays | bombs a hull | measured crossover |
|---|---|---:|---:|---|
| gunship / corvette (XenoGunship) | `Light Ancient Bomber` | 2 | 26 | **48 hulls** (36 got 827, floor 86) |
| frigate (Terran/HeavyGunboat) | `Hellmaker mk1-a` | 6 | 90 | **18 hulls** (16 broke the shield, 15 did not) |
| cruiser (Terran/LightCruiser) | `Sweeper mk1-a` | 7 | 264 | **5 hulls** (4 got 873, floor 58) |
| battleship (Terran/Battleship) | `Alliance-Class Mk Ia Hvy Assault` | 10 | 1 705 | **2 hulls** (1 destroyed at 191 s) |

Same PD II world, `seed=41700`, 600 s, specs `combat-data/bb-class-*.txt`:

| arm | hulls | bombs | shield floor | outcome | alive |
|---|---:|---:|---:|---|---:|
| `vgs24` / `vgs36` / `vgs48` | 24 / 36 / 48 | 525 / 827 / 1 063 | 388 / 86 / 0 | fail / fail / **wiped 94 s** | 21/24, 20/36, 37/48 |
| `vfr14` / `vfr15` / `vfr16` / `vfr18` | 14 / 15 / 16 / 18 | 818 / 885 / 953 / 1 156 | 97 / 30 / 0 / 0 | fail / fail / shield only, pop 1.80 / **wiped 116 s** | 6/14, 10/15, 11/16, 13/18 |
| `vcr4` / `vcr5` / `vcr6` | 4 / 5 / 6 | 873 / 1 064 / 1 082 | 58 / 0 / 0 | fail / **wiped 174 s** / **wiped 152 s** | 1/4, 5/5, 6/6 |

- **The shift is at cruiser, and it is a magazine shift.** 5 light cruisers carry 1 320 bombs between
  them; 15 frigates carry 1 350 and still miss, because 90 a hull is under a tenth of the bill and
  the hulls are lost faster than they empty. Frigates are not cheaper than cruisers here - they are
  the same price paid eighteen times, with 5 of 18 hulls dead on the way.
- **Gunships are a swarm, not a fit.** 48 hulls (96 bays) wipe at 94 s; 36 leave the shield at 86.
  That is more tonnage than a battleship division for the same world.
- **Battleship is the only class where one hull is a real magazine** (1 705 bombs, 162 a bay). The
  price is the approach: first bomb at 85-91 s against the cruiser's 23 s, and a lone hull is killed
  before it lands half its load.
- **Rule of thumb:** at PD II a class pays if `bombs a hull x 5` clears ~950 without losing half the
  wing - which in vanilla means cruisers and above. Frigates and gunships are shield-stripping
  screens at 1 000+ bays, not siege hulls.

**Is the ladder the hull or the roster?** Both, and only the first half moves. A hand-built
`HeavyGunboat` (10 bays, 26 `OrdnanceLocker`, two `HVVulcanCannon`) carries **3 422 ordnance =
1 711 bombs** where the stock `Hellmaker` carries 90 on the same 108 cells - so the magazine is a
design choice, not a volume limit. Flown at PD II it still crosses at **16 hulls**, not 2: eight
hulls delivered 364 bombs and died, twelve delivered 919 and left the shield at 900, sixteen wiped
at 132.9 s. The surviving constraint is `bays x launch rate x hulls that stay in the fight`, which
is why the stock ladder's crossover barely moves (18 -> 16). Two design facts fall out:

* **A no-weapon hull cannot bomb at all.** `ShipAI.Combat` flees any ship with `Weapons.Count == 0`,
  so a pure locker barge closes and is ordered away. Budget a gun for the approach, not for damage.
* **The custom hull pays in approach time.** First bomb 68-72 s against the stock frigate's 45 s.

**PD III ends the class question.** 1 900 shield plus `System Defence Torpedo` and `Cloud Peak`:
12 cruisers delivered 1 547 bombs (81 % of the shield), 32 frigates 1 109, 4 battleships 98 - every
arm ended with the wing dead and the shield at full. Above PD II bombs are a 128-bay stripping
wave, whatever class carries them, and no magazine size changes that.

### How a knob becomes a flight

The cluster table is a purchase order; the knobs are the work. Every flight in this phase is one of three
kinds, and they run in this order:

1. **Screen - one knob, two builds.** Read the scoreboard first: `L`, dealt, taken, and the time the last
   hit landed - then read the flights behind it at 9.2b, because the scoreboard says which number is
   wrong but not which dial moves it. The named mechanism points at the knob in the table above, the cluster table says
   which research owns it, and the pair is two builds that differ in that one dial and nothing else: same
   hull, same stance, same defence, same cell count, cells swapped 1:1. That is a **cell**, worth n >= 3
   both seats. A build that moves two dials is not a screen, it is a guess with a log attached.
2. **Saturate - the same knob, the next node up.** Stay inside the cluster while the next node can still
   move the reading. That is the stopping rule the cluster table buys: when the best node in a cluster has
   been flown and no other node at that band turns the same dial, the knob is done and the cell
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

### Stations are ordinary designs with zero thrust

`Role=station` in a normal `.design` on a station hull (`Terran/Terran_Station` 50×48,
`Terran_Station_Small` 28×28). Everything is a normal cell decision — armour, shields, guns, sensors,
bays — except propulsion: a station's engines read `Disabled` from spawn, `Thrust` and both speed
stats are **0**, and it cannot warp. Measured on `Terran Patrol Station mk2`: cost 7,018,
3.39 M HP, 94 k shields, sensor 48,000, 51 mounts at 9,303 dps, speed 0.

Consequences for design and for measurement:

* The station never picks its range. The start distance is the whole fight, and the weapons that can
  bear from a standing start are the only ones that matter. `DefaultCombatState` in the design file
  (`Artillery` on the patrol/line stations, `AttackRuns` on the small ones) is the only steering it has.
* Its guns still need arcs. A fixed mount on the wrong face of a 50×48 hull contributes nothing, which
  is the opposite of a ship that can turn its nose.
* HD/armour economy works differently: there is no speed to buy and no retreat, so the trade is
  "survive the first pass" against "kill before the pass ends".
* Hangar stations launch like carriers (`Raider Bay` on Patrol mk1/mk2, `Fighter Bay` on Small Patrol 1)
  and launch on the first tick — no approach needed.

Flown as a 93-flight corpus (`combat-data/arena-stations.txt`, 10 stations × 8 opponents plus defender
slots, station-vs-station and two wings): station-as-A **58 W / 4 L / 25 D** over 87 flights, and
station-as-B won 3 of its 6 flights. All **7** station-vs-station flights timed out — two fixed
emplacements with 930 dps and 3.4 M HP cannot finish each other in 45 s. The wing flights show the same
pattern as carriers: `Rocket Scout` 13–17 k wing damage on Patrol mk1, `Vulcan Scout` 0–8 k, while the
station's own 9.3 k dps decided the flight either way.

### Boarding and capture: what it actually takes

The chain is short and every link is a hard gate (`AssaultShipCombat.cs`, `CarrierBays.cs`,
`ShipModule.cs:1210`, `Ship_Troop.cs`, `Troop.cs`, `LoyaltyChanges.cs`):

1. **A troop bay.** `IsTroopBay` modules only (`TroopAssaultBay`, 2×3, `HangarTimerConstant` 30, one
   shuttle per bay). Fighter/supply/mining bays never board.
2. **Troops aboard at spawn.** Barracks modules carry `TroopsSupplied` (`MarineBarracks6x3` = 6) and
   `TroopCapacity`; troops are created in `Ship_Initialize` (`SpawnTroopsForNewShip`) and filled from the
   empire's unlocked troops. A `Space Marine` is Strength 10, `BoardingStrength` 45.
3. **A live, boardable target.** Hostile, `CanBeBoardedBy` (salvage platforms are pirate-only), and no
   NAP/peace/alliance (`Empire.MayNotBoard`), inside `DesiredCombatRange * 2`, and `SecondsAlive >= 2`.
   A non-faction boarder also refuses any target whose **role sorts at or below `drone`**
   (`Target.ShipData.Role <= RoleName.drone`), and the check sits in `TryBoardShip` *before* the launch, so
   such a target is never even approached. The AI only commits when committed strength beats **half** the
   target's `BoardingDefenseTotal` (`AssaultShipCombat.AssaultTargetShip`). Note that this is the *automatic*
   carrier tactic; a human order (`ShipMoveCommands.AttackSpecificShip`) checks only `CanBeBoardedBy` and
   `MayNotBoard`, so a player can board a support hull that the AI will not touch.
4. **Launch.** `ShipModule.LaunchBoardingParty` spawns the empire's `Assault Shuttle` design and moves
   one troop onto it; the shuttle escorts the carrier, then `ShipAI.DoBoardShip` flies it to
   `target.Radius + 300` and lands. Troops leaving the carrier lower its own boarding defence.
5. **The fight.** A landed troop becomes `HostileTroops` on the target. Each turn the boarders roll
   `BoardingStrength` per Strength point, strip `CurrentMechanicalBoardingDefense` (Bridge 30, CIC 50,
   cockpit modules; damaged by these rolls and by troop-damage effects), then damage defending troops.
6. **Capture.** When `OurTroops.Count == 0 && CurrentMechanicalBoardingDefense <= 0 && HostileTroops > 0`,
   `LoyaltyChangeFromBoarding` queues the switch; next update clears orders, removes the hull from its
   pool and fleet, logs a kill for both empires and hands it to the boarder. A treaty signed mid-board
   sends the boarders home instead (`SendBoardersHome`).

So a boarding hull's real requirements are **troop bays × barracks × shuttle survivability**. It has to
cross the range, the shuttles have to survive PD, and the troops have to out-roll the mechanical defence
before the target kills the parent. That is why it is rare: it is the only win condition that needs three
independent things to go right.

Measured (`combat-data/arena-boarding-pilot.txt`, 60 s): a `Heavy Dropship mk2` (18 troops, 6 bays,
mechanical defence 30) boarded and took a `Ling mk1` (0 troops, mechanical defence 20) twice — capture at
**18 s** in one flight and **37 s** in the mirror — after hostile troops landed at 8.2 s and 10.5 s. It
did **not** take a `Vulcan Scout` (no shuttle survived to land) or a small station (took 150 k damage
while its shuttles failed to land). Boarding works, and it is decisive when the target has no troops.

**Measured: a carrier that boards takes the ship, not the round (2026-11-29).** `LLM Kestrel CV17` = CV16
minus 8 `MicroTorpedo` and 6 `OrdnanceLocker`, plus 4 `TroopAssaultBay` (2x3) and 6 `MarineBarracks2x2`
(2x2, hull caps at 6 marines). Gates clean, 1,532 rounds. 20 fights against the five stock light carriers at
`SECONDS_LIMIT=600`: **0 W / 19 D / 1 L**, with **19 enemy carriers taken** - at least one capture in 19
of 20 fights, two in four of them; the enemy took one of our `FA1` fighters in four fights in return.

`Boardings[]` spells the capture out: `{Side: B, Design: Light Carrier mk1-a, From: <their empire>, To:
<ours>, At: 20.0}`. The hull changes hands twenty seconds in - one Space Marine (`BoardingStrength` 45)
against `BoardingDefenseTotal` 30 - so `Boardings` counts captures, not attempts.

* **The carrier's own tactic never issues the boarding order.** Every gate in
  `AssaultShipCombat.AssaultTargetShip` was printed live and passes: `HasActiveTroopBays`,
  `NumTroopsInShipAndInSpace` 6, `AnyAssaultOpsAvailable` true, target 10.8 km inside
  `DesiredCombatRange*2` 32.4 km, in-space strength 40 > defence/2 15, `AllowBoardShip` true, no friendly
  treaty, `CanBeBoardedBy` true, `RoleName.carrier`. The shuttles still sat in `Escort` for 600 s, because
  the tactic returns one line earlier on `!Owner.Loyalty.IsFaction && Target.ShipData.Role <= RoleName.drone`
  and in `Ship_Game/Ships/RoleName.cs` the order runs `troopShip, support, bomber, carrier, fighter, scout,
  gunboat, drone, corvette, ...`: every carrier, bomber, fighter, scout, gunboat and troop ship is on the
  wrong side of that cut, so a non-faction empire only boards corvettes and up. Against a stock `Neutron Mk1`
  (role `cruiser`) the same CV17 boards and captures in 5 of 6 fights at 39-68 s **with no harness hook at
  all** (`combat-data/arena-board-role.txt`), which is the proof that the role gate is the whole story. Ordered
  directly (`shuttle.AI.OrderTroopToBoardShip(target)`) they board at once, so an absent `Boardings[]`
  measures the missing order, not the design. Env-gated hook: `STARDRIVE_COMBAT_BOARD=1` in
  `DriveBoarding()` (`CombatDataCollectionTests.cs`) scrambles the bays, calls `TryAssaultShipCombat()`,
  then orders each shuttle itself; `=2` also dumps every gate to `board-diag.txt` in the game folder.
* **Six marines cannot clear five carriers, and the bays are paid for out of the guns.** One marine per
  ship, six aboard, refit waves adding one or two: at most two captures a fight, four enemies keep flying,
  the clock runs out on a draw, and the torpedoes that used to kill them are gone. Boarding has to be the
  last blow on a fleet already stripped, not the whole plan.

**Measured: boarding a cruiser at our own tech needs EMP and a minute of survival (2026-11-29).** CV17 is
**10,970** research (CV16 9,870, `FA1` 1,960), so it was flown against three stock cruisers at that level:
`Blockade buster mk3-d` 10,080, `Apollo mk1-b` 10,580, `Blockade buster mk4-a` 11,230. Unaided, **0 captures
in 20 and 13 losses**: those cruisers carry `MechanicalBoardingDefense` **50**, against the **30** of the
`Neutron Mk1` that CV17 took 5 of 6 earlier, and the dice never beat 50. `LLM Kestrel CV19` = CV17 with both
`LRMmk1` (2x2) replaced by `EMPTurret2x2` and the `ArmoredMissile` by `AdvancedCellMed` - an EMP shot draws
**800** and CV17's store was **400**, so the turrets gated `OneTimeFireEfficiency|Critical` until the cell
went in - captures **`mk3-d` 2 of 6, at 55 s and 80 s**, and 0 of 6 against `Apollo` (2 troops aboard) and 0
of 8 against `mk4-a` (which kills CV19 every time). The rule is in `Ship_Troop.cs`: attackers roll
`Strength` x `BoardingStrength`, mechanical defence rolls 50 % per point (**20 % when EMPed**, `EMPBDisabled`),
and the defence damages landed troops first, so a capture needs EMP, no defending troops, and 60-90 s of
survival. Swap routes: `combat-data/arena-cap-cruiser.txt` (unaided), `arena-cap19.txt` (EMP), runs
`sdrun-capcru` and `sdrun-cap19`.

**Measured: practising on the one cruiser that falls stops at ~43 % (2026-11-29).** Best build `CV20` =
CV19 with the 2 `OrdnanceLocker` (2x2) swapped for `MarineBarracks2x2` - **8 marines, 4 bays, FA1 wing, 2
EMP turrets, 11,100 research** - took `mk3-d` **13 of 30** fights, captures at 30-80 s. Nothing else moved it:

* **Bays are not the limit.** CV20 (4 bays) landed 79 troops in 10 fights, CV21 (8 bays, wing traded away)
only 68 for 4 captures in 10. Landing *simultaneity* sounds like the lever and is not; bays reload at
`HangarTimerConstant` 30 and the shuttle pool is what runs dry.
* **EMP is not the lever either.** CV24 = CV20 with `LRMmk1` back in the EMP slots took **5 of 10**, and the
target's `Samples` show no stun gap - `EmpCannon` fires and connects (2-26 shots per fight) but a cruiser's
EMP tolerance absorbs it. EMP only helps if it actually sets `EMPDisabled`, which drops the defence roll to
20 %.
* **Troop count is capped by cells, not by intent.** The `LightCarrier` hull is 20x36 and the design uses
418 of the cells that accept modules; **two free cells remain**, and no 2x3 or 2x2 block of armour filler
accepts a `TroopAssaultBay` or `MarineBarracks2x2` (`mkdesign.fits`), so 8 marines is the ceiling. A player
Space Marine is 10 Strength at 45 dice and the empire's troop is fixed, so the attack pool cannot be
upgraded from the design side.
* **The failures are pool exhaustion, not time.** Every miss was a 600 s timeout with our hull at 0.61-0.63
and their defence still up: all 8 marines were dead, so nothing could strip the defence and nothing could
land. `RepairMechanicalBoardingDefense` only runs `if (!InCombat)`, so defence never comes back during the
fight - the race is purely "strip 50 before the pool dies", which the dice win ~40 % of the time.

Specs `arena-cap2021.txt`, `arena-cap24.txt`, `arena-cap20.txt`; runs `sdrun-cap2021`, `sdrun-cap24`,
`sdrun-cap20`. Do not reopen this as a consistency question without a bigger troop pool or a working stun.

**Boarding defence is a pool of control points, and 50 is a wall of about six marines (2026-11-29).** What
boarding has to strip is not armour, troops or power: it is `CurrentMechanicalBoardingDefense`, summed in
`ShipStats.cs:103` from **`Active` and `Powered` command modules only** - `Bridge` 30 (2x2), `Cockpit` 10
(1x1), `CIC` 50 (4x4), floored at **1** for a hull with no command module (`Ship_Initialize.cs:787`). Two
consequences decide the design:

* **It cannot be switched off from outside.** `Powered` is the conduit graph (`Ship_PowerCalc.cs` 203-220),
  recomputed at spawn and on `OnModuleDeath`, not `PowerCurrent`; draining the enemy's power store leaves
  every point of defence rolling. Only destroying the module removes its points, and
  `RepairMechanicalBoardingDefense` is gated `if (!InCombat)` (`Ship_Repair.cs:98`), so inside a fight the
  pool only goes down. It is a one-way race, and that is what makes extra boarders add up.
* **Each point must be beaten separately.** Every landed troop rolls `Strength` dice at `BoardingStrength` %
  per boarding round; each success takes 1 point off the pool, and points past 0 kill defending troops
  (`Ship_Troop.cs` 408-430). A player `Space Marine` is 10 x 45 % = **4.5 points a round**. The defence
  rolls `50 - attacker level` % per remaining point (**20 % when `EMPDisabled`**), each success taking 1
  `Strength` off a landed troop. Against a pool of 20 or more a landed marine dies in its first defence
  round (0.5 x 20 = its whole 10 `Strength`), so its contribution is the one attack it got in first - the
  pool, not the clock, decides a boarding.

**Measured: the wall sits at six marines per 50 defence (2026-11-29).** `CV26` flew `mk3-d` (defence **50**)
20 times, both seats, landing 4-8 troops a fight. In the player seat, which lands `Space Marine`s, **every
fight that landed 6 or more captured (5 of 5) and every fight that landed 5 or fewer did not (0 of 5)**; the
enemy seat lands `Owlwok Infantry` (7 Strength) and sits at 4 of 10 with overlapping landings. The working
rule is **~8 defence points per marine you want to stop**:

| command fit | cells | defence | marines it holds |
|---|---|---|---|
| none (floor) | 0 | 1 | 0 - the first marine through takes the ship |
| `Cockpit` | 1 | 10 | 1, and only across two rounds |
| `Bridge` | 4 (2x2) | 30 | 3-4 |
| `Bridge` + 2 `Cockpit` (`mk3-d`, `mk4-a`) | 6 | 50 | **5-6 - measured** |
| `CIC` | 16 (4x4) | 50 | same 5-6, in one module |
| `CIC` + `Bridge` | 20 | 80 | 9-10 |

**How many boarding ships, then.** The pool is cumulative and never repairs, so boarders add their landings
rather than compete. One Kestrel (4 bays, 8 `MarineBarracks2x2`) lands 4-8 troops, mean 6.0 over 600 s; at 8
defence points a marine that is one 50-defence cruiser per ~1.3 ships:

| target | defence | ships, arithmetic |
|---|---|---|
| `Apollo mk1-b` | 30 + 2 defending troops | 2 |
| `Blockade buster mk3-d`, `mk4-a` | 50 | 2 |
| any `CIC` fit | 80 | 3 |

That table is arithmetic, not a flight: the arena spawns one hull a side, so 2-v-1 is not flyable today. The
practical cap is that the target also shoots the boarder (`mk4-a` kills CV19 in every flight, so the second
ship has to survive the approach, not merely land).

**Siphon does not help boarding, and the code says why (2026-11-29).** `LLM Kestrel CV26` = CV20 with the two
`EMPTurret2x2` replaced by `SiphonBeamTurret2x2` in the same 2x2 cells - one knob, research **10,400**
against 11,100, gate clean (completion 99, coverage 195 %, 6 weapons) - took `mk3-d` **9 of 20** (5 in the A
seat, 4 in B) against CV20's 13 of 30: the same rate, for 700 fewer points. It has no path to the defence
pool. `CauseSiphonDamage` is called only from `CauseSpecialBeamDamageToShield` (`ShipModule.cs:1085`), the
beam's `DamageAmount` is **0**, and its `PowerDamage` is unset, so a `SiphonBeam` does no module damage,
drains no power store and only moves shield power into ours; the defence pool is `Powered` wiring, not the
store. `IonBeamTurret2x2` (`PowerDamage`) is the one drain that touches the store, and it silences guns, not
boarding. `SiphonBeamTurret2x2` also costs **400/s** of *our* power per turret
(`BeamPowerCostPerSecond`), which is the only thing it changes. Spec `arena-cap26.txt`, run `sdrun-v26`.

**A boarder's own defence is its marines, not its cockpit (2026-11-29).** `CurrentMechanicalBoardingDefense`
is only half of it: `TroopCombatDefenseTurn` also rolls every **troop still aboard** at its
`BoardingStrength` per point of `Strength` (`Ship_Troop.cs` 393-396), so a hull's real defence is
`mechanical + TroopBoardingDefense`. Both numbers are in the arena JSON at spawn - the `CV26` run measures
them:

| ship | mechanical | troops aboard | troop defence | total |
|---|---|---|---|---|
| `LLM Kestrel CV26`, player seat | 10 (one `Cockpit`) | 8 `Space Marine` (10) | 80 | **90** |
| same hull, Cordrazine seat | 10 | 8 `Owlwok Infantry` (7) | 56 | 66 |
| `Blockade buster mk3-d` | 50 (`Bridge` + 2 `Cockpit`) | 0 | 0 | 50 |

So "a `Cockpit` is one marine" is true of an **empty** Kestrel, not of the hull as flown: 8 troops at 45 %
roll about **36** successes in the first defence round, which deletes a single landed marine before it takes
anything. The boarding carrier's real exposure is the reverse side of its job - every marine it launches at
`HangarTimerConstant` 30 is 10 points of its own defence that has left the building, so a hull that has emptied
its bays is back to `Cockpit` 10 and one marine from capture. In the 20 `CV26` flights no Kestrel was ever
taken (all 9 `Boardings[]` records are `mk3-d`), so the empty-hull case is arithmetic, not measured. Design
consequence: a boarding ship cannot also be its own garrison unless it keeps a marine home, and a second
barracks' worth of troops is defence before it is offence.

**EMP is a rate race against a 550-point tolerance, not a shield problem (2026-11-29).** Both gates are in
code:

* **Shields are per module, not a ship-wide pool.** `HitsShields` is an instance test - `ShieldsAreActive =>
  Active && ShieldPower > 1f` on the plate being hit (`ShipModule.cs:254`, `:832`) - so EMP lands on any plate
  whose own shield power is 0 or 1 even while six other shield modules are up, and a shot that meets a live
  plate's shield does **no EMP at all** (`:966`). The tooltip says it plainly: "useful for disabling enemy
  ships, provided their shields are down" (`GameText.yaml` 4583). `ShieldPenChance` is rolled per projectile
  (`Weapon.cs:688`) and is the only way through: `EmpCannon` **45 %**, `DualEmpCannon` 55 %, `EmpTorpedo` **0**.
  So "tear the shields down first" is not a precondition for EMP on a bare plate - it doubles the output on
  the plates that are actually shielded. Beams have no `EmpDamage` path at all.
* **Tolerance and recovery are flat numbers, not percentages.** `EmpTolerance = SurfaceArea +
  BonusEMPProtection` (`Ship.cs:418`), `EMPDisabled = EMPDamage > EmpTolerance` (`:538`), and `EMPDamage`
  decays **60/s** on high alert, 1200/s otherwise (`:421-423`; `OnHighAlert` is 10 s, refreshed every combat
  tick). The protection is carried by the same modules that give boarding defence - `Cockpit` 20, `Bridge`
  200, `CIC` 400 (`ShipStats.cs:92` sums them) - so tolerance = hull area + command protection:

| target | `SurfaceArea` | EMP protection | **tolerance** | combat shield regen |
|---|---|---|---|---|
| `Blockade buster mk3-d` | 310 | 240 (Bridge 200 + 2 Cockpit) | **550** | 160/s |
| `Blockade buster mk4-a` | 310 | 240 | **550** | 155/s |
| `Apollo mk1-b` | 420 | 200 (Bridge) | **620** | 90/s |
| our `LLM Kestrel` | 420 | 20 (Cockpit) | **440** | 0 - no shield module is actually placed |
| any `CIC` fit | 310 | 400 | **710** | - |

* **A stun is a rate race, and two 2x2 turrets cannot enter it.** `EmpCannon` is 100 EMP a shot every 4 s =
  **25 EMP/s** a mount, `DualEmpCannon` 250 / 4 s = 62.5, `EmpTorpedo` 4,500 in one hit. Against **60/s** of
  recovery what counts is `25N - 60`:

| EMP fit | EMP/s | net | time to 550 |
|---|---|---|---|
| 1 x `EMPTurret2x2` | 25 | -35 | never |
| 2 x `EMPTurret2x2` | 50 | **-10** | **never** |
| 3 x `EMPTurret2x2` | 75 | 15 | 37 s |
| 4 x `EMPTurret2x2` | 100 | 40 | 14 s |
| 5 x `EMPTurret2x2` | 125 | 65 | 8.5 s |
| 2 x `EMPTurret3x3` | 125 | 65 | 8.5 s |
| 1 x `EMPTorpedo` | 4,500 a hit | - | instant, and holds (4,500 - 550) / 60 = **66 s** |

  Those times assume every shot lands on a plate whose own shield is flat; with shields up only the
  penetrating share counts (3 x 2x2 is really 33.75/s) and none of them gets there. That is why CV24's
  two-turret EMP fit moved nothing (5/10 against CV20's 13/30) with shots connecting 2-26 a fight: **two
  turrets are below the floor by design, not by luck.**
* **A stun is total, so it is worth chasing with the right count.** `EMPDisabled` stops `Weapons[i].Update`
  (`Ship_Update.cs:1196`), the whole AI update (`UniverseObjectManager.cs:546`), engines
  (`ShipEngines.cs:65`), regeneration (`Ship_Repair.cs:94`), and drops the boarding defence roll to **20 %**
  (`Ship_Troop.cs:388`). A stunned cruiser neither shoots the shuttles nor rolls half its defence.
* **Siphon is 221 shield/s a turret, and only on shielded plates.** A beam ticks at 60 Hz (`Beam.cs:279`,
  `damageModifier = FixedTime * 60`) for `BeamDuration` 2 s every `NetFireDelay` 6.5 s, so `SiphonBeam`'s 12
  is **1,440 a volley = 221.5/s**; `CauseSiphonDamage` runs only in the `damagingShields` branch, per module,
  and the drained power goes to our `PowerCurrent` (we have no shield to feed). `mk3-d` is 25,100 across 7
  bubbles (5 x 4,300 + 2 x 1,800) at **160/s** regen, so `25N - 160`:

| siphons | net shield/s | time to flat |
|---|---|---|
| 1 | 61 | 411 s |
| 2 (CV26) | 283 | 89 s |
| 4 | 726 | 35 s |
| 6 | 1,169 | 21 s |

* **75/25 is the losing ratio, and the wrong way round.** 23 % EMP on an eight-mount fit is two 2x2 turrets
  = 50 EMP/s, under the 60/s floor: it can never stun, no matter what the siphons do. The EMP share has to be
  at least **3 of 8 mounts (37.5 %)** to stun at all and **4 of 8 (50 %)** to stun inside a boarding window
  (14 s). The workable split at this hull is **3 EMP + 5 siphon**: 37 s to 550, and 21-27 s for five siphons
  to flatten 160/s of regen over 25,100, so the stun lands around 35-45 s and then holds while the marines
  land. Cells: 8 x 2x2 = 32 against the 2 mounts CV20 carries - it costs both `FighterBay`s (24 cells) and
  the `MicroTorpedo` row, i.e. the FA1 wing. Power: 5 siphons at 123/s average plus 3 EMP at 200/s is
  **1,215/s against `PowerFlowMax` 1,240**, so it flies only on the siphon refund or another cell of reactor.
* **`EmpCannon`'s `SiphonDamage` 1200 is dead data.** `CauseSiphonDamage` takes a `Beam`
  (`ShipModule.cs:1085`) and is called only from `CauseSpecialBeamDamageToShield`, so a projectile's
  `SiphonDamage` is never applied. CV20's EMP slots siphoned nothing; CV26 against CV20 was EMP alone against
  siphon alone, which is why the two rows agreeing means both are the same nothing.
* Worth a flight rather than a fit: `EMPTorpedo` is **4,500 EMP a hit**, eight times `mk3-d`'s tolerance, in a
  2x5 module - but 4,200 range, speed 400, 15 ordnance a shot and interceptable. One tube stuns where five
  cannons cannot.

**A stun cuts the boarding load from six marines to four, not to one (2026-11-29).** `mechanicalDefenseChance`
is the only term EMP touches (`Ship_Troop.cs:388`): 50 becomes 20, so the pool deals 0.2 damage a point a
round instead of 0.5. Model that faithfully - 10-`Strength` marines, `BoardingStrength` 45, pool 50, level 0,
5 s rounds (`TurnTimer`), 40,000 trials an entry - and the 50 % column must reproduce the measured wall before
the 20 % column is worth anything. It does: 4 marines 32 %, 5 marines 98 %, and 6 or more certain, against the
arena's measured "6 landings capture, 5 or fewer never".

| marines landed together | no EMP (50 %) | **EMPed (20 %)** | capture time, EMPed |
|---|---|---|---|
| 1 | 0 % | **0 %** | - (dies in round 2, having taken 5 of 50) |
| 2 | 0 % | 0.1 % | - |
| 3 | 0 % | **67 %** | 6 rounds = 30 s |
| 4 | 32 % | **99.9 %** | 4 rounds = 20 s |
| 5 | 98 % | 100 % | 3 rounds = 15 s |
| 6 | 100 % | 100 % | 2 rounds = 10 s |

Against other pools at 20 %: 30 defence falls to 2 marines (88 %) and 3 certain; an 80-defence `CIC` fit still
needs 5 (85 %) or 6 (certain). So:

* **One trooper is not a boarding party at any defence.** Its 4.5 attack a round takes 5 points off a 50 pool
  before the defence round deletes it - 10 % of the wall for 100 % of one marine.
* **Four is the number to build for**, because 4 `TroopAssaultBay`s put 4 in the air at once and 99.9 % at
  pool 50 means the stun, not the dice, decides. Three works but is a coin-flip-and-a-bit at 67 %.
* **The stun has to outlast the boarding:** 20-30 s for 3-4 marines. One `EMPTorpedo` hit (<= 66 s of
  `EMPDisabled`) covers it; cannons have to keep firing, because the 60/s decay lifts the stun the moment they
  stop.
* **This is what makes the EMP fit worth its cells:** the load drops from 6-8 marines to 4, so a stun build
  can trade `MarineBarracks2x2` cells for EMP mounts and still board more reliably than CV20 ever did. The
  model does not credit the other half of a stun either - a disabled target stops firing at the shuttles
  (`Ship_Update.cs:1196`), so the real odds are at least these.

**Benchmark: the best vanilla cruiser the budget allows wins nothing (2026-11-29).** `Blockade buster mk4-a`
is the most expensive stock Terran cruiser inside the allowance - `Terran/LightCruiser`, **11,230** of the
11,610 points, gate completion 100, 10 weapons, 310 slots, 2,199 mass, `stl` 185, `gunRange` 13,000, and only
`ordMax` **528** (`ammoTime` 121 s). Against the five stock light carriers, 20 fights at `SECONDS_LIMIT=600`
and both seats: **0 W / 17 D / 3 L**, our hull 0.57 against theirs 0.80, and it **ran dry in 18 of 20 at a
median of 230 s** (`combat-data/arena-bcruiser.txt`, `sdrun-bc4`). It outranges nothing - the carriers reach
18 km - but it closes anyway and the magazine, not the hull, ends the fight. Any custom hull at this budget
has to beat that row to be worth the design time, and the row says the same thing CV13 and CV15 said: rounds
in the locker decide these fights.

**Measured: removing the fighter bays turns the hull into a four-star boarder (2026-11-29).** `LLM Kestrel
TA1` = CV20 with all four `FighterBay` (48 cells) out and eight more `MarineBarracks2x2` plus 16 armour in:
**16 marines, 4 `TroopAssaultBay`**, role `troopShip` (so the 7,500 hangar floor is gone), completion 99,
1,240 flow / 760 demand, gate clean apart from CV20's inherited `SlowWarp`. Against the same three cruisers
at 600 s, both seats: `Blockade buster mk3-d` **40 of 40** (CV20 13/30), `mk4-a` **29 of 30** (CV19 0/8),
`Apollo mk1-b` **0 of 30**. Captures at 50-120 s, one 327 s outlier; median 9-16 landings a fight.

* **Troop count is the lever, not bays.** Swapping four barracks back for two more bays (6 bays, 12 marines)
dropped `mk3-d` to **16 of 20**, and that 12-marine fit landed 23 troops on `Apollo` and still took nothing.
The 16-marine fit wins because a 4-6 marine wave lands at once.
* **Apollo is the wall this hull cannot climb.** Its 2 defending troops add 20 Strength to a 30-point
mechanical pool - 50 points, about 27 defence successes a round - so a 4-marine wave dies before it strips
anything; and the 6-bay fit that did land 10+ troops lost the parent instead (our hull at 32 % and out of
combat by 100 s). Eight simultaneous marines would clear it on paper (36 attack a round against 27), but
shuttle losses in the approach keep the real wave below that.
* **The two `EMPTurret2x2` in this fit never fire.** `EmpCannon` is 5,500 range against an `Artillery` hold
of 12,600, and two turrets are 50 EMP/s against the 60/s decay anyway, so the stun half of the ship is still
dead. `EmpTorpedo` has no ship module in the tree - weapon data only - so there is no instant stun to fit.

**Measured: what the corpus carries, and what TA1 does to it (2026-11-29).** A scan of all 1,315
non-prototype `.design` files (1,965 with prototypes) sums each hull's boarding package from `TroopsSupplied`
and `MechanicalBoardingDefense` (`Cockpit` 10, `Bridge` 30, `CIC` 50, `MeteorPart` 100; every ship floors at
1): **749 carry no troops, 566 carry at least one (43 %)**, of those 261 carry 1-2, 76 carry 3-5, 141 carry 6-8,
59 carry 9-12, 27 carry 13-20 and two carry 48. Apollo's package is 2 troops x 10 + 30 = **50 points, which 574 designs
(44 %) exceed**; 307 exceed 100 and 37 exceed 200. The break-even wave is `troops + mech/10` marines, so Apollo
needs 5, a 6-troop carrier 9, and `Quark Troopship` (20 troops + 50) 25 - past the 16 this hull holds.

Ten opponents, 10 flights each, both seats, 600 s (`combat-data/arena-ta1-survey.txt`, `/mnt/fire/sdrun-ta5`):

| opponent | package | captured | landed | our hull | their hull |
|---|---|---|---|---|---|
| `Venom mk1` (Opteris frigate) | 0 + 10 | **10 / 10** | 10 | 1.00 | 1.00 |
| `Dodaving mk2-a` (Cordrazine battleship) | 2 + 30 | 1 / 10 | 8 | 0.54 | 1.00 |
| `Apollo mk1-b` | 2 + 30 | 0 / 10 | 10 | 0.35 | 1.00 |
| `DeathScythe mk2` (Draylok support) | 0 + 10 | 0 / 10 | **0** | 0.86 | 0.71 |
| `Crimson Night mk2-d` (Draylok bomber) | 6 + 30 | 0 / 10 | 0 | 0.50 | 1.00 |
| `Quark Troopship Mk1` | 20 + 50 | 0 / 10 | 0 | 0.68 | 1.00 |
| `RazorLeaf mk3-d` (Pollops carrier) | 0 + 30 | 0 / 10 | 0 | 0.29 | 1.00 |
| `Ralyeh Salvage Ship Mk3` | 0 + 50 | 0 / 10 | 0 | 0.53 | 1.00 |
| `Opteris Station mk2-a` | 8 + 120 | 0 / 10 | 0 | 0.27 | 1.00 |
| `Yamamoto Colider mk2` (Kulrathi capital) | 18 + 110 | 0 / 10 | 0 | 0.34 | 1.00 |

* **Six of the ten rows were never boardable, and it is a role gate, not a hull trait.** `RoleName` numbers
`station` 4, `troopShip` 10, `support` 11, `bomber` 12, `carrier` 13, then `drone` 17 - and every zero row
sits under it: `DeathScythe` and `Ralyeh Salvage Ship Mk3` (`support`), `Quark Troopship` (`troopShip`),
`Crimson Night` (`bomber`), `RazorLeaf` (`carrier`), `Opteris Station` (`station`). Telemetry agrees exactly:
**0 `TroopAssaultBay` launches in 10 flights against each of them**, while all four targets above the line
launched (`Venom` 27, `Yamamoto` 33, `Dodaving` 89, `Apollo` 112). The salvage ship is not special -
`CanBeBoardedBy` restricts only the design literally named `Salvage Platform` (a pirate-held derelict marker),
while `Ralyeh` is refused because its `Role=support` falls below `drone`, exactly like a carrier or a bomber.
So a boarding hull's target list is **corvette and up**; everything the game files under support, carrier,
bomber, troop ship or station cannot be boarded by the AI at all, however soft its defence.
* **The wall is delivery, not defence.** `Yamamoto Colider mk2` is the one genuine delivery failure above the
role line: 33 shuttle launches, **zero** landings in 10 flights, both hulls alive at 34 % / 100 %. Shuttle
attrition in the approach, not the dice, is what stops a legal target. A soft target that the AI refuses to
engage is boarded no more often than a hard one.
* **Capture happens only where the target cannot shoot back.** 10 of the 11 captures in 100 flights are
`Venom` (median 42 s); the same 50-point package as Apollo took 1 of 10 on `Dodaving` and 0 of 10 on Apollo,
so hull shape and approach matter as much as the dice.
* **TA1 is not a warship.** 65 of 100 flights ended with our hull destroyed (Apollo, Yamamoto and the station
10 of 10 each) and no flight ever destroyed an enemy hull; median hull left was 0.27-0.68 against every armed
opponent.
* **A fleeing target is uncapturable:** 5 of 10 `RazorLeaf` flights ended with it at warp.
* **Nothing boarded us** - 0 `Boardings` rows against our design in 100 flights, so the 16 marines are a
garrison, not a shield.

**Measured: the flak turret is a range anchor, not a damage source (2026-11-29).** Three arms, four
opponents x 20 flights each, both seats, 600 s (`combat-data/arena-ta1-flak.txt`, `/mnt/fire/sdrun-ta1flak`):
`LLM Kestrel TA1` (Artillery, baseline), `LLM Kestrel TA1 SR` (stance `ShortRange`, EMP kept) and
`LLM Kestrel TA1 Flak SR` (same stance, the two `EMPTurret2x2` swapped for two `FlakTurret` in the same
2x2 cells - one knob).

| arm | stance | park | captures / 80 | landings | median L | flak shots |
|---|---|---|---|---|---|---|
| `TA1` | Artillery | 12,600 | 20 (Venom only) | 56 | 4.32 | 0 |
| `TA1 SR` | ShortRange | **12,600** | 20 (Venom only) | 59 | 1.13 | 0 |
| `TA1 Flak SR` | ShortRange | **4,050** | **30 (Venom 20, Apollo 10)** | 114 | 1.34 | 4,321 |

* **The mechanism is `WeaponsMinRange`, and it only counts damage-dealing guns.** `UpdateWeaponRanges`
  (`Ship.cs:1103-1126`) builds its range array from `ActiveWeapons` = `DamageAmount > 0.1 && !TruePD
  && Ordinance >= OrdnancePerShot`, then `CalcDesiredDesiredCombatRange` returns `WeaponsMinRange * 0.9f`
  for `ShortRange` (`Ship.cs:1149`). TA1's `ArmoredTurret` is in `ModuleUIDs` but **has no grid line** (0
  placed), so before the swap the only counted gun is the four `MicroTorpedo` at 14,000: min = max =
  14,000 and `ShortRange` parks at 12,600, identical to `Artillery`. `EmpCannon` is 0 damage, so two EMP
  turrets can never anchor a stance - a `ShortRange` fit without a real short gun is `Artillery` with a
different label.
* **Adding `FlakTurret` (191 damage, 4,500) drops the park to 4,050** and the ship arrives: closest
  approach median 450 units in both SR arms, but only the flak arm lands (5-6 landings, capture at 19 s).
  `Apollo mk1-b` - 0/40 for every earlier TA1 fit - is taken **10 of 20**, all 10 in the player seat
  (0 in the Cordrazine seat, whose troop is weaker); both EMP arms are 0/20. `DeathScythe mk2` and
  `Ralyeh` stay at 0 in all three arms, so the flak did not touch the shuttle-attrition wall.
* **What it does not buy: the exchange.** Median L is 1.34 for flak against 1.13 for the same hull
  without it (Artillery 4.32). The flak's 812 k absorbed over 80 flights is real (§9.4: 191 per hit at
  4,500) but it is a 2,500-4,500 band gun; a brawler still wants `ArmoredTurret` (185 dps in the same 4
  cells for 700 mass against flak's 91 dps for 24). Its 2,400 hp and 6 cost are the other half of the
  trade.
* **The 3x3 `FlakTurret3x3` is not a live option at all.** Its `<UnlockedMod>` block is **commented out**
  in `Technology/Ballistics/KineticWeapons.xml`, so no empire can research it (the earlier rare-tech
  census read the commented lines as an unlock - corrected here), and the LightCarrier hull has **zero**
  free 3x3 blocks of `O`/`IO` cells once TA1 is packed. `DualFlak` is also `Tag_Intercept=false` (not PD)
  and its 16-unit `ExplosionRadius` only just reaches the lateral-splash branch (`>= 16f`,
  `Ship_ModuleGrid.cs:630`, `LateralSplashFraction` 0.5).

### Reading it back

| what | hook | arena json |
|---|---|---|
| a hull taken by boarding | `CombatTelemetry.OnShipBoarded(ship, from, to)` | `Boardings[] { Side, Design, From, To, At }`, index `captures` |
| a troop landed on a hull | `CombatTelemetry.OnTroopLanded(troop, ship, null)` | `TroopLandings[] { Hull, HullSide, Hostile, Troop, Strength, At }`, index `troopLandings` / `hostileLandings` |
| a troop landed on a planet | `CombatTelemetry.OnTroopLanded(troop, null, planet)` | n/a in the arena (no planets) |
| a colony taken by invasion | `CombatTelemetry.OnPlanetCaptured(planet, from, to)` | n/a in the arena |

The landing hook fires only when a troop moves between hulls or lands from one — the spawn load and a
re-landing on its own hull are not landings. `Hostile` in the row is the one flag to filter on: `true` is
a boarding landing, `false` is a friendly rebase or a recovered shuttle. The spawn snapshot also carries
`TroopCount`, `TroopCapacity`, `MechanicalBoardingDefense`, `TroopBoardingDefense` and `TroopBays`, so a
flight can be read without guessing what the hull brought.

## 7d. Civilian and orbital hulls: freighter, colony, construction, station

Four roles share one property: a duel cannot score them. The arena reads `dealt` against `taken`, and
these hulls carry cargo, research, refining or a shipyard flag instead. Their build laws are still laws -
they are read out of `RoleData`, `ShipDesignIssues` and the colony build code, and confirmed from the
spawn snapshot rather than from a loss.

### The role is derived from module **area**, not from the header

`Role=` is a claim; `RoleData.GetDesignRole` (`RoleData.cs:30-99`) overwrites it from the modules:

| if the design has | the role becomes |
|---|---|
| a `Colony` module | `colony` |
| a salvage bay | `support` - a salvage ship is never a freighter or a warship |
| `Role=freighter` + `Civilian` + cargo cells >= **50 %** of the hull surface | `freighter` |
| a `Construction` module, on a hull at or above freighter | `construction` |
| on a **freighter hull**, cargo cells >= **1 %** | `freighter`, and `ShipCategory` is set to `Civilian` |
| on a freighter hull, no cargo module at all | reverted to `Unclassified`, with a log warning |

So a freighter is a **cell budget**: cargo cells against the hull's own surface. Guns, armour, reactors
and engines all count against that share. A freighter hull with a full gun deck can push the share down
far enough that the ship stops being a freighter - it still spawns, still flies, and never trades.
`IsFreighter` (`ShipDesign_Stats.cs:193`) is the conjunction that has to hold (`Role==freighter &&
ShipCategory==Civilian && !IsSalvageShip`), and it is what `IsCandidateForTradingBuild` reads.

Two header facts worth knowing because they are the exception: `Role=station` and `Role=platform` are
taken at face value (`RoleData.cs:37-38`), and `IsShipyard` is copied from the **hull**
(`ShipDesign.cs:105`), not from the `.design` header. A shipyard is a hull choice, not a flag you set.

### Freighters: the hold is the ship

`CargoSpaceMax` is the plain sum of every mounted module's `CargoCapacity` (`ShipStats.cs:91`), and the
loading rate is a shuttle count: `ShuttlesFor(cargo) = cargo / 20`, clamped to 1-20
(`CargoShuttles.cs:23`, `:146`). **Past 400 cargo the loading time stops improving** - the shuttles cap
before the hold does. That is asserted, not inferred (`UnitTests/Ships/CargoShuttleTests.cs:106-112`).

Cargo per cell and per credit, vanilla read 2026-12-01 (`ShipModules/**`); re-read for any other content
root before quoting:

| module | cells | capacity | cap/cell | cap/credit | cost |
|---|---:|---:|---:|---:|---:|
| `ContainerDeck` (3x4) | 12 | 35 | **2.92** | **1.46** | 24 |
| `LargeCargoHold` (3x3) | 9 | 25 | 2.78 | 0.69 | 36 |
| `ExoticStorage` (1x1) | 1 | 2 | 2.00 | 1.00 | 2 |
| `MediumCargoHold` (2x2) | 4 | 6 | 1.50 | 0.75 | 8 |
| `BasicCargoHold` (1x1) | 1 | 1 | 1.00 | 0.50 | 2 |
| `SalvageUnit` (4x4) | 16 | 65 | 4.06 | 1.30 | 50 |

`ContainerDeck` is the buy - three times the density of the 2x2 hold and twice its capacity per credit.
The salvage pods are denser still and are the wrong module: a salvage bay turns the hull into `support`,
and trade never takes a salvage ship (`ShipDesign_Stats.cs:193`).

The flag defaults to **true** (`ShipModuleFlyweight.cs:252`), so a hold is offered on a freighter unless
the module says `<FreighterModule>false</FreighterModule>`. Twenty-three vanilla modules say so - the
heavy guns (`ArmoredTurret`, `DualMassDriver_2x5`, `PhasorTurret4x4`, `DisruptorTurret4x4`,
`FusionTurret3x3`, the two `DarkMatterCannon`s, `ArmoredMissile`, `ClusterMissile`, `Hellstorm`, `LRMmk3`,
`Light Torpedo`), the research and processing units, the repair drones, the warp inhibitor and the
salvage pods. Everything else is offered. A hand-authored freighter that mounts one of those guns is a
ship a player cannot rebuild in the yard, whatever the game does with the file.

What the stock freighters look like, same read - 24 designs, all cargo, no doctrine:

| design | hull cells | cargo cells | share | capacity | cost | guns |
|---|---:|---:|---:|---:|---:|---:|
| Draylok Transporter L | 256 | 178 | 69.5 % | 444 | 587 | 0 |
| Trawler Transport L | 144 | 97 | 67.4 % | 281 | 291 | 0 |
| Large Freighter | 216 | 128 | 59.3 % | 326 | 407 | 0 |
| Ralyeh Transport L | 224 | 104 | 46.4 % | 269 | 326 | 0 |
| Medium Freighter | 126 | 45 | 35.7 % | 97 | 233 | 0 |
| Small Transport | 40 | 14 | 35.0 % | 18 | 79 | 0 |

The band is **32-70 % cargo cells**, capacity 11-444, cost 69-587, and 22 of the 24 carry no gun at all.
Two carry two. That is the whole genre: a design that needs a gun to be worth flying is not a freighter.

### Stations and orbitals: what the empire will actually buy

A station is an orbital a **planet** builds, not a shipyard product, and the numbers that decide it are
slots and upkeep, not dps:

- **27 orbitals a planet** (`ShipBuilder.OrbitalsLimit`), of which **3 can be shipyards**
  (`ShipYardsLimit`), enforced per planet at `Planet_BuildDefenses.cs:370-378`.
- **The governor builds them and picks by cost.** `BuildOrScrapStations` asks
  `Owner.BestStationWeCanBuild` / `BestPlatformWeCanBuild` (`:272-273`), which is
  `BestShipWeCanBuild(role)`. So a second, cheaper station design does not sit beside the first - it
  becomes what every colony in the empire builds. Price a station as the empire's default, not as a
  private toy.
- **The wanted count rises with colony rank** (`:532-566`): nothing at ranks 1-2; 3 platforms / 1 station
  at rank 3; 5 / 2 / 2 (platforms / stations / shipyards) at rank 5; 9 / 6 / 3 at ranks 14-15. Platforms
  and stations are **halved when the empire is not at war**, and a research colony wants no shipyard.
- **Upkeep is the cheapest in the game.** A station or platform pays x0.35 of cost-based upkeep (x0.7 of
  hull-based), then the civilian modifier and half again under Privatization
  (`ShipMaintenance.cs:56-73`). A 3.4 M-HP station costs a fraction of a capital's upkeep.

The build gate differs from a ship's in four places (`ShipDesignIssues.cs`):

| check | ships | stations | platforms |
|---|---|---|---|
| no command module | Critical | **Critical** | exempt (`:112`) |
| 1 command module and >= 500 cells | Major | **Major** (`:118`) - past 500 cells, carry two | Major |
| hangars + `HoldPosition` | - | **Critical** (`:126`) | Critical |
| short ammo time | `LowOrdnance` | `LowOrdnance` | **skipped** (`:188`) |

`IsStation` is `Role==station && !IsShipyard` (`ShipDesign_Stats.cs:184`), so declaring a hull a shipyard
changes what the design *is*, not just its label - and a weapon with `ExcludesStations` cannot target a
station at all (`Weapon.cs:784-785`), so read the enemy's fit before assuming a station's dps will be
answered.

The stock stations sort into three classes, same 2026-12-01 read:

| class | hull | cost | guns | example |
|---|---|---:|---:|---|
| small | 784 cells (28x28) | 1,640-3,548 | 20-36 | `Terran Small Station mk1-a` |
| line | 2,300-2,842 cells | 4,900-16,500 | 31-131 | `Terran-Station mk2`, 6,365 / 70 |
| economy | 1,768-2,500 cells | 4,300-11,300 | 32-82, plus 5-10 % cargo cells | `T-Research Station mk2`, 6,792 / 45 |

The economy class is flagged by its modules, not by its name: `IsResearchStation` needs
`BaseResearchPerTurn > 0` and `IsMiningStation` needs `BaseRefiningPerTurn > 0`
(`ShipDesign_Stats.cs:194-195`), and only `ResearchArray` / `ResearchLab` / `ProcessingUnit` add either.
A "research station" with no array is a gun platform with a misleading name.

### Freighters also supply stations - and that is a second target type

A freighter's trade plan has two shapes, not one. `Plan.PickupGoodsForStation` /
`DropOffGoodsForStation` (`ShipAI.cs:641`) carry a `TargetStation` ship instead of a `Planet`
(`ShipAI.Goals.cs:498-521`), and the load is sized against the **station's own cargo hold**:

- **Who asks for it.** `SupplyGoodsToStation` (`Commands/Goals/SupplyGoodsToStation.cs`) is added by
  `MiningOps.cs:233` for a mining station (food on a non-cybernetic empire, production on a cybernetic
  one) and by `ProcessResearchStation.cs:207` for a research station (production). The empire picks the
  exporter and the ship itself, through `Empire.TryDispatchGoodsSupplyToStation`.
- **How much loads.** `Planet_Trade.ExportableFood(exportPlanet, Ship targetStation, eta)`
  (`:374-386`) starts from `targetStation.CargoSpaceMax` - or `MiningStationCargoSpaceMax`, which is
  **half** of it (`Ship_Cargo.cs:36`) - and subtracts the food the station will burn on the way
  (`TotalRefining x MiningStationFoodPerOneRefining`, a quarter of a food per refining point in the
  shipped content at `game/Content/Globals.yaml:46`; the code default at `GamePlayGlobals.cs:46` is 1,
  so read the content value before quoting a burn - over the trip's ETA). Only `ExportFood` is gated; a station has no
  `ImportFood` state, so the station's economy does not refuse a delivery.
- **No inbound reservation.** Unlike the planet version, the station overload never reads a station-side
  `IncomingFood`, so several freighters can be aimed at one station and the later ones unload into a
  full hold. That is the asymmetry against the planet rule ("one inbound ship per store").
- **How much unloads.** `UnloadGoodsForStation` (`ShipAI_Trade.cs:105-137`) gives a mining station at
  most `MaxSupplyForMiningStation = MiningStationCargoSpaceMax - GetFood()` (`Ship_Cargo.cs:37`), so
  half the hold is kept as the station's own refining buffer; a non-mining station takes
  `CargoSpaceFree`. Gates: `CanSupplyStation` wants the same loyalty for exporter and station, an
  unquarantined exporter and a station that is not dismantling; `CanDeliverToStation` adds an active
  station and no `InTradeBlockade`.
- **The station teaches the empire how to build freighters.** After every unload the empire records
  `UpdateAverageFreightFTL` / `UpdateAverageFreightCargoCap` and calls
  `IncreaseFastVsBigFreighterRatio(fullBeforeUnload && CargoSpaceUsed < 1 ? UnloadedAllCargo :
  ExcessCargoLeft)`, then may refit the ship (`CheckForRefitFreighter(ship, 10)`). So a hold bigger
  than the station's `CargoSpaceMax` is logged as wasted cargo and pushes the empire's own build ratio
  toward smaller, faster hulls - the same conclusion the planet table reaches, from the other side.

Station supply has now been flown. `_runner station` (`Program.cs`) and
`UnitTests/Ships/FreighterStationSupplyTests.cs` are the scenario behind it:
`design | freighters | turns | tag | overrides` (`stationcargo=` scales the station's hold, below),
one surplus colony and a cluster of five
`Basic Mining Station`s 250,000 away on a ring, 100 turns. A station refines 4 points and the content
burns 0.25 food per point, so one station eats 1 food a turn: the cluster wants 5/turn and holds 800
in total, 160 a station (vanilla read 2026-12-02, `combat-data/station-scenarios.txt`; the run was
flown twice, seeds 12345 and 777; the two runs agree within 3 % and in the same order):

| design (hold) | 2 ships | 4 ships | 8 ships | stocked by turn (2 / 4 / 8) | food left in holds at 8 |
|---|---:|---:|---:|---|---:|
| `Owlwok Freighter S` (11) | 198 | 396 | 770 | never / never / 9 | 22 |
| `Owlwok Freighter L` (174) | 1,077 | 1,151 | 1,181 | 35 / 22 / 10 | 1,014 |
| `LLM Owl Freighter` (153) | 1,102 | 1,188 | 1,204 | 39 / 25 / 11 | 800 |
| `LLM Kuma Station Runner` (161) | 1,054 | 1,154 | 1,200 | 44 / 27 / 13 | 686 |

Four rules come out of it:

- **A cluster is cheap to run, and ship size buys cluster count.** A pair of Ls carries 10.8/turn
  against the cluster's 5, and stocks it by turn 35; eight S ships carry 7.7/turn and only just cover
  the same five stations (stocked by turn 9 here, 19 on the other seed - the small-ship row is the one
  that moves with the run). Hold per ship, not fleet tonnage, sets how many stations one fleet can
  feed.
- **Delivered plateaus at burn + buffer.** 100 turns want 500 food, but the L rows deliver 1,077-1,181
  because they also fill the cluster's 800-unit buffer. Past the fill the marginal ship adds nothing:
  eight Ls leave 1,014 food in their own holds that no station had room for.
- **Stock-up is the only hungry period.** The stations start empty, so the 100-136 food short in the
  table is the fill; after the "stocked by" turn no station runs dry again in a 100-turn run. Size the
  fleet by how fast the buffer fills, not by steady-state tonnage.
- **Station supply has no inbound reservation.** The game's plan never reads a station-side
  `IncomingFood` (above), so a run has to count the ships already bound for each station - this test
  does, summing their holds - or several ships race one station and the later ones unload for nothing.

Appending the station runner made the spec 13 lines, and the scenario seed is the line index, so the
rows above are the 13-line run - the 10-line numbers they replaced differed by under 3 % and in no
case changed the order. Regenerate the whole spec and quote one run; never splice a row into an old
count.

### A dedicated station freighter has nothing left to buy

`LLM Kuma Station Runner` (`game/Content/ShipDesigns/Prototypes/`): Kulrathi `Kuma Oki` (156 cells,
four 2x2 engine mounts - the most of any small freighter hull), 3 `ContainerDeck` + 2
`LargeCargoHold` + 1 `MediumCargoHold` = **161** cargo, the closest legal fit to the 160 a mining
station takes; two `WarpEngine_2x2` and two `FrigateEngine`, three reactors, 71 conduits as filler.
Gate 1: role freighter, completion 100, 0 issues, mass 405, `stl` 315, `ftl` 82,444, 306 credits -
against the stock L's 587.

The engine split was the second try. The route is warp-bound, so the two-warp-core fit above is the
one that stayed; the same hull with one warp core and three frigates reads `stl` 467 / `ftl` 42,884
and delivered 1,040 / 1,162 / 1,169 - worse at two ships, no better at eight. Both were flown; only
the two-core fit is in the table.

It does not beat the freighter it was meant to replace, and that is the finding:

- **The station, not the freighter, sizes the load.** The 161 hold averages 84.6 a trip against the
  Owl's 78.7, and eight ships deliver the same food (1,169-1,200 against 1,204-1,211). A hold above
  ~160 has nowhere to put the difference, so it can never show up in the delivered column.
- **What the bigger hull does spend is the trip.** `ftl` 82,444 against 57,969 buys no extra load
  (13-14 against 14), and the mass that paid for the second warp core (405 against 288) delays the
  first full buffer at every fleet size: stocked turn 44 / 27 / 13 against 39 / 25 / 11.
- **So the station freighter is the planet freighter.** The 153-hold `LLM Owl Freighter` delivers
  within 1 % of the biggest stock design at a third of its mass and stocks the cluster first at two
  and four ships. The lever left is the route and the station's own hold, not the ship - and the
  next section flies the hold.

### More station storage buys load, not supply

The obvious next lever is the station's 160: bolt on cargo and the freighter has somewhere to put
the 161 it already carries. It works, and it is still the wrong lever.

`stationcargo=` on the `station` runner multiplies the station's `CargoSpaceMax` after spawn, which
is exactly what a storage mod does to it - `MiningStationCargoSpaceMax` is half of it. Same seed
(9092), two ships, five stations burning 5/turn, spec `combat-data/station-buffer-scenarios.txt`:

| station hold | Kuma pickup / arrived | Owl pickup / arrived | stocked by (Kuma / Owl) | short (Kuma / Owl) |
|---|---|---|---|---|
| 160 (vanilla) | 83.3 / 1,050 | 78.1 / 1,093 | 44 / 38 | 125 / 106 |
| 320 (2x storage) | 146.6 / 1,760 | 133.1 / 1,863 | 44 / 39 | 126 / 109 |
| 640 (4x storage) | 161.0 / 1,932 | 153.0 / 2,142 | 42 / 38 | 120 / 108 |

- **The load grows; the hunger does not move.** Doubling the hold nearly doubles the average pickup
  (83 to 147 on the Kuma) and lifts the run from 1,050 to 1,760 delivered, yet the shortfall stays at
  ~125 and the cluster is stocked on the same turn. The 125 is the queue for a first delivery - five
  stations, two ships, one load each per ~15 turns - not the cap, so no amount of storage removes it.
- **At 4x the ship becomes the limit, and the slow ship still loses.** The Kuma loads exactly its
  161 every trip and leaves 161 in its hold, while the 153-hold Owl delivers 10 % more (2,142 against
  1,932) because it makes 14 trips to the Kuma's 13. Trips beat tons at this distance; a bigger
  station makes a bigger hull no more worth building.
- **The mod is 120 cells, and the empire pays it everywhere.** The vanilla `Basic Mining Station`
  occupies 356 of its 784 cells, so +320 cargo is ten `ContainerDeck`s (3x4, 35 cap each): +240
  credits, +180 mass - and `BestStationWeCanBuild` picks one station design for the whole empire, so
  every colony's orbital is rebuilt heavier, not just the one being supplied.
- **Same verdict at four and eight ships.** At 2x storage, 4 ships deliver 1,954 (Kuma) / 1,987
  (Owl) and 8 ships 1,996 / 1,994 - a flat ~20/turn that is the 1,600 buffer filling, after which the
  extra ships sit on 732 / 726 units no station had room for. The Owl still stocks the cluster first
  at every size (39 / 25 / 12 against 44 / 28 / 13).

### One ship per station is the whole lever

The storage run says the shortfall is a queue for a first delivery. The fleet sets that queue, and
the answer is one hull per station, not a bigger fleet. Same seed (9092), same five stations burning
5/turn, 100 turns, `combat-data/station-pairs-scenarios.txt` - an 8-line spec, so the grid differs
from the 11-line storage run and the two-ship shortfall reads 124 against its 125:

| ships | Kuma delivered / short / fed from | Owl delivered / short / fed from | food still aboard (Kuma / Owl) |
|---|---:|---:|---:|
| 2 | 1,054 / 124 / turn 42 | 1,100 / 110 / turn 39 | 45 / 0 |
| 5 | 1,183 / 62 / turn 13 | 1,188 / 52 / turn 12 | 117 / 238 |
| 10 | 1,169 / 63 / turn 13 | 1,200 / 52 / turn 11 | 1,106 / 985 |
| 20 | 1,219 / 58 / turn 12 | 1,209 / 50 / turn 10 | 2,627 / 2,567 |

- **One ship per station halves the shortfall; the second one per station buys nothing.** Two ships
  already arrive 10.5/turn against a 5/turn burn, so tonnage was never the limit. Five ships - one
  per station - take the shortfall from 124 to 62 and move the cluster from starved until turn 42 to
  fed from turn 13. Ten and twenty ships deliver the same 1,169-1,219: the fleet is a queue for the
  cluster, and past one ship per station the queue is empty.
- **The residual ~60 is flight time, not capacity.** Five stations times roughly twelve turns of the
  first round trip is the whole number, and it barely moves across the fleet (62 / 63 / 58), so no
  count of hulls removes it. Only a shorter route does.
- **Per-ship delivery collapses 527 -> 237 -> 117 -> 61** on the Kuma (550 -> 238 -> 120 -> 60 on the
  Owl), and every hull past the fifth comes home loaded - 1,106 and 2,627 food no station had room
  for. Past that point the run is no longer short of food, it is short of nothing: the extra ships
  only fill each other's holds.
- **The light hull wins the only period that matters.** The Owl stocks the cluster first at all four
  sizes (39 / 12 / 11 / 10 against 42 / 13 / 13 / 12), because the hungry phase is the first
  delivery, not the steady state.

**A friendly colony rearms, recharges and heals an orbiting ship, but never feeds it.** Once a turn
`Planet.UpdateOwnedPlanet` calls `GeodeticManager.AffectNearbyShips` (`Planet.cs:885`,
`GeodeticManager.cs:181-236`) for every ship in the system that is the owner's or an ally's and is
within 7,000 units, orbiting the planet or tethered to it. Those ships get ordnance and power scaled
by colony level (`Level x 5` with a space port, `x 2` without, `x 0.1` in space combat, at least 0.1;
power is ten times that), a platform gets its full magazine, shields are charged when the ship has not
been in combat this turn, and troops are healed - plus, for the owner only and out of space combat,
troops are loaded from the garrison. Nothing in that path touches `Cargo.Food` or `Cargo.Production`.
So an orbital on a colony's doorstep is armed and repaired for free forever, and still needs a
freighter for every unit of food it refines.

### What can be checked, and what has to be flown

- **A station** flies in the arena like any other design (§7c), so it gets Gate 1 and a corpus.
- **Gate 1 still applies to all of them.** `check` reports the derived role and any Critical issue, which
  is how a freighter that no longer derives as a freighter, or a 600-cell station with one cockpit, is
  caught before it reaches a save.

### Freighter throughput: the `cargo` verb

`_runner` has a `cargo` verb (`Program.cs:44-47`), and `UnitTests/Ships/FreighterCargoTests.cs` is the
scenario behind it: `design | systems | colonies | freighters | turns | tag | overrides`. It builds two
or three solar systems 250,000 units apart, one colony or two in each, makes the first a surplus farm
world and the rest importers that work no farms, then runs the empire's own hand-out rule every turn -
an idle freighter goes to the importer with the least food on the way - and counts every pickup and
unload rather than the colonies' stores.

Freighters, three systems x two colonies (five importers), 100 turns of 5 s, a 150-food store
each, the farm making 40 a turn, colonies of 1 B (vanilla read 2026-12-02,
`combat-data/cargo-scenarios.txt`). The last row is the LLM build,
`Prototypes/LLM Owl Freighter.design` - the same hull with a 153-food `ContainerDeck` hold sized to
the store, 288 mass against the stock L's 328 and `stl` 247 against 217:

| design (hold) | ships | food delivered | fed from turn | stores at cap |
|---|---:|---:|---:|---:|
| `Owlwok Freighter S` (11) | 4 / 8 / 12 | 374 / 748 / 1085 | never / 35 / 9 | 0 / 0 / 2 |
| `Owlwok Freighter M` (39) | 4 / 8 / 12 | 909 / 1153 / 1158 | 90 / 12 / 11 | 1 / 2 / 3 |
| `Owlwok Freighter L` (174) | 2 / 4 / 8 | 855 / 1125 / 1161 | never / 24 / 11 | 1 / 2 / 5 |
| `LLM Owl Freighter` (153) | 2 / 4 / 8 | 849 / 1130 / 1160 | never / 24 / 13 | 2 / 2 / 3 |

Four rules come out of it, and only the first is about the hold:

- **The trip, not the hold, is the unit of throughput.** A three-system round trip is roughly 11-20
  turns for these hulls, so a design delivers its hold about once a cycle whatever the hold is.
- **Delivered food saturates at what the stores and the colonists take** - five 150-food stores plus
  1 B of people each is about 1,250 units in 100 turns. Past that a twelfth M-ship adds 5 units in 100
  turns (1,158 against 1,153); extra ships buy *how soon the stores fill*, not volume.
- **A store takes only what it has room for.** A 174-hold L loading for a 150-food store leaves with 41
  on average (4 ships) and cycles the rest - hold past the importer's store is wasted cargo.
- **One freighter per store at a time.** An inbound ship reserves its whole hold as `IncomingFood`
  (`Planet_Trade.cs:75-101`), closing that store until it lands, so ships beyond the number of open
  importers idle. That is why 4 L-ships reach 96 % of an 8-ship fleet's food.

Read a freighter as `hold x importers / cycle`: size the hold to the store, and the fleet to the number
of importing colonies, not to the tonnage you want to move.

**The hold is a floor, not a rate.** The LLM build cuts the hold from 174 to 153 and the hull from 328
to 288 mass (`ContainerDeck` at 0.51 mass per unit of cargo against `MediumCargoHold` at 1.0, plus no
`BasicCargoHold`), so it is 12 % lighter and its `stl` is 14 % higher. It delivers 849 / 1,130 / 1,160
against the stock ship's 855 / 1,125 / 1,161, and its average pickup is 41.4 against 41.0: **the
lighter, faster, smaller-hold ship moves the same food.** The pickup is capped by the store's free room
and the drop by the colonists' appetite, so buy a hold at least the store's size and spend nothing more
on it - the cells past that are worth nothing at any hull speed.

Before quoting the table, know that the seed is the line's index in the spec (`DefaultSeed + index`), so
appending a design re-rolls every earlier row. Regenerate the whole file and quote one run; never splice
rows from two runs.

## 7c. The support slot: the picker counts hulls, not production

Before designing a support ship, read the picker. `FleetBuildRatios.yaml` asks for **Support [1,2] at
every tier**, Carriers [3,5] from the cruiser tier, Bombers [1,3]; `FleetRatios` takes the **Min**
unless `EnableRandomizedAIFleetSizes` is on, so a cruiser-tier AI fleet wants 1 support, 3 carriers
and 1 bomber before it leaves the yard. `FleetShips.GetCoreFleet` only adds carrier and support once
a core hull exists, and `IsCombatShip` counts both, so a support hull joins the fleet and
`Fleet.SortIntoFlanks` puts it in the **Rear**.

**The slot count is cost-blind; the cost is not free.** `RoleCounts.CalculateDesiredShips` is
`Ceiling(buildBudget / PerUnitMaintenanceMax)` with `buildBudget = PerUnitMaintenanceMax x
capacity/totalFleetMaintenance x wantedMin`, so the design's own cost cancels. A cheaper support hull
does **not** buy more support slots. What it does buy is the role's contribution to
`TotalFleetMaintenanceMin` (`PerUnitMaintenanceMax x MinSupport`), the denominator every role's build
capacity divides by - an expensive support hull shrinks the rest of the fleet.

**Role is inferred from module area, and bomber is tested first** (`RoleData.GetDesignRole`): >5 % Bomb
-> `bomber`, then >10 % hangar -> `carrier`, then >10 % supply/troop hangar or >10 % special (supply
bay, repair drone, warp inhibitor, transporter) -> `support`. A 2x2 bomb bay on a 94-slot hull is
4.26 %, so **one bay is the most a hull that size can carry and stay a support ship**; a second makes
it a bomber. Two supply bays plus one repair drone = 12.8 % -> support.

**Bombs on a support hull are cargo, not a bomb package.** `FleetShips.BombSecsAvailable`,
`GetBombers` and `Fleet.ReadyBombSecs` all gate on `DesignRole == bomber`, so the bay never counts
toward the fleet's bomb budget: the assault task only exists if role-bombers supply the bomb seconds,
and the support hull can add bombs only to a fleet that already qualified. Salvage ships are
`Role=support` but the military planner skips them (`IsSalvageShip` guard), so they never fill the
slot.

**A race with no non-salvage `Role=support` design has no support slot at all.** The flag the picker
reads is `Empire.CanBuildSupportShips`, set by `MarkShipRolesUsableForEmpire` only for
`Role=support && !IsSalvageShip`; the role is the `.design` header, because `RoleData` is recomputed
only in the shipyard or with `--fix-roles`. Without the flag `FleetRatios` forces `MinSupport = 0`, so
`GetCoreFleet` and `GetSupplementalFleet` add nothing, `ShipsPerFullFleet` is one hull smaller, and
nothing is substituted - `ShipBuilder` also filters salvage ships out of every role pick, so the
salvage ship cannot stand in. In vanilla that race is **Opteris**, whose only support-role files are
salvage ships. The opposite failure is more common: Corsair, Draug, Kulrathi, Ralyeh and Vulfar
declare `Role=support` on hulls with no supply bay and no repair drone (12-106 cells, up to 12
weapons), so the flag is true and the slot is filled by a ship that resupplies nothing. Only
Cordazine (`Kwark support`), Human (`IronMaiden mk2`), Draylock (`Vulture`), Pollops
(`SunFlower`/`RaptorLake`) and Remnant (`Support Drone`) carry a bay or a drone. The picker checks
the label, never the modules.

**Measured (2026-12-03, fleet lab, 180 s, seeds 12345/777).** `LLM Support Frigate L1`: Heavy Gunboat,
94/94 slots, 2 `OrdnanceSupplyBay` + 1 `RepairDrone` + 1 `NuclearBombBay2x2` + `LRMmk1` + `EnergyPDRapid`
+ `Shield_1KW`, 280 production, 170 % power, 354 ordnance, `gunRange` 13 000 against the stock
`Hellmaker mk1-a`'s 3 100.

| arm | prod | alive | ref survived | 1st loss | defenders | hp |
|---|---|---|---|---|---|---|
| ref group (4 ships) | 5 146 | 2/4 | 180 | 40 s | 4/4 | 4.00 |
| ref + support frigate | 5 426 | 4/5, 4/5 | 180, 180 | 10, 4 s | 3/4 | 3.00 |
| ref + 2 support frigates | 5 706 | 5/6, 4/6 | 180, 180 | 123, 11 s | 3/4, 4/4 | 3.00, 3.73 |
| ref + `Kwark support mk1` | 7 927 | 5/5, 5/5 | 180, 180 | 0, 0 s | 3/4 | 3.00 |
| cost-matched gun group | 7 265 | 2/4 | 180 | 6 s | 4/4 | 4.00 |

- **A 280-production hull bought what the 2 781-production one bought**: 4/5 against 5/5, both alive
at 180 s, both costing the defender a ship. In this window the slot buys a hull that soaks alpha, not
a support system.
- **The resupply lands, and tempo is the cap - not the pool.** The end-of-flight figure was the wrong
measure: per-sample ordnance shows the missile boat 72 -> 6 by 45 s and back to **72** at 93 s. One
shuttle carries **~141** ordnance (clean mothership steps of 141 in the unarmed variants - the module
text's "50" is wrong), twice a 72-round boat's load, so what runs out is one launch per bay per
`hangerTimerConstant` (60 s).
- **Measured on one hull, one variable at a time (2026-12-03, 180 s, seeds 12345/777).** `L1` (2 bays +
  bomb + LRM, 280 production, 354 ordnance) delivered 1-2 times and its arm ended 3.68-3.72 hp with the
  support hull itself at 0.70-0.74. `L3` - the same hull with the bomb and LRM swapped for 3 lockers,
  255 - delivered twice and ended 3.95 with the support hull **untouched**. `L2` - a third bay instead
  of them, 277 - delivered three times and ended 3.95. Defender kills: identical in all six flights.
- **A gun on the support hull is paid for twice**: it spends the reserve it is meant to ferry, and it
  is the only ship in the arm that takes damage - all 26-30 % at 9 700 range, before it closes, while
  the unarmed variants fly to 400-3 000 m untouched. Spend the 8 two-cell recesses on bays and
  lockers, and treat the reserve as funding for the next shuttle rather than a magazine.
- **The bay is the lever only while the pool outlasts it (600 s, seeds 12345/777/4242).** The lone
  Broadside in the reference arm is destroyed at 37-40 s on every seed, before a second magazine, so
  the unsupported arm never tests resupply - all four attackers and all four defenders are gone by
  600 s. A supplier in the slot keeps the boat to 430-600 s, and the arm wins 3/3 (L2), 2/3 (L3),
  1/3 (L1). L2's three bays refilled 16 times to L3's 14: 698 and 728 ordnance fund about five
  141-round shuttles each, so past ~5 loads in 600 s the pool, not the bay count, is the limit. The
  180 s "third bay = one extra delivery" holds only while `pool / 141 > bays x window / 60`.
- **The carrier slots are the worst deal in the picker.** At 600 s the Light Carrier group (7 613)
kept 1/4, launched 8 hangar ships and killed **no** defender; the cost-matched gun group (5 388) kept
2/5, killed 3 and held its first loss to 264 s. `bays x wing / cooldown` is paid in minutes, and at
600 s the wing still has not out-earned three gun hulls.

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
Shattered Alliance, 11 cluster files, rebuilt from `~/Code/STSA-Ship` and flown there. The counts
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
re-routing anyone. Nothing is moved yet. The rules that make the split safe already exist and do not
change: this file is loaded first and is the only entry point; a resource file carries no procedure
and no executable law, only numbers, gates, code lines or a measured record; a file is never loaded
on its own - this file (or its register `SCHEMA.md`) names it.

| register | read it when | holds (shape) |
|---|---|---|
| `references/mods/<mod>/` | §10b checked a real mod folder - every build in that mod | the mod's own numbers only: `00-index.md` (flags, divergences, inventory, file map - the only entry point), `ladder.md`, `clusters/<id>-<slug>.md` (one per tech cluster), `tech-strategies.md`, `notes.md`; schema `SCHEMA.md`. Vanilla numbers a mod inherits are **not** copied here - the index names the flag |
| `references/strategies/` | authoring a vanilla line, or pricing a research order | one design strategy per file (`s<N>-<slug>.md`): primary/secondary/tertiary cluster, cell-ratio bands, ships, the bought-in research order; plus `E1.md` (field record) and `tech-strategies.md` (T1-T10); schema `SCHEMA.md` |
| `references/movement/` | a hull has to arrive, warp, sit out a well, or hold a stance range | one engine mechanism per file (`m<N>-<slug>.md`): `engine`/`trigger`/`design`/`evidence` (file:line) /`open`; schema `SCHEMA.md` |
| `references/fleet/` | designing for a flank, a screen, the command ship, or a fleet fight | one grouping mechanism per file (`f<N>-<slug>.md`): sort, place, stamp, move - quoted with lines and flights; schema `SCHEMA.md` |
| `references/evolution/` | running or reading a breeding/era sweep, or pricing a tech line by research order | archetypes, field, findings, kinetic walk, stances, techlines (one walk per axis) + their JSON ledgers (`archetypes.json`, `techlines.json`, `ledger.json`, `lessons.json`, `production.json`, `gauntlet.json`, `field.json`, `b1-b4/*.json`); no schema file yet - the `.md` files carry their own tables |
| `references/nn/` | fitting or querying the design-duel graph (one node per prototype, edges per ordered matchup) | `RESEARCH-PLAN.md` (what the graph is for, flight budget) and `SCHEMA.md` (per-design/pool/lineage JSON shape - the contract for anything written there) |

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

**Preparing the move (nothing moved yet).** When a table or result in §1-§10 becomes a resource file,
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

The tool is the mod's own: `tools/line-groups.py` (the table) and `tools/aar.py` (the same groups for
the flown subset, plus per-opponent detail) in `~/Code/STSA-Ship`. Keep the labels stable - they are
what lets a review say "G13 costs 10,480" and be understood next month.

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

## The matrix, as it stands (2026-12-04)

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
| M9 | MEASURED | PD **does** kill incoming missiles, and it is now counted: `CombatTelemetry.OnMissileIntercepted` fires where a PD round drops a missile, the arena writes `-pd.csv` (pair,time,pdShip,pdWeapon,missileVictim,missileWeapon,damage) and every pair reports `pdKills` with per-weapon `missileKills` | `LLM PD Probe` (36 x `VulcanCannon` on the LightCruiser) vs `b3c6` (`ArmoredMissile`), both seats, n=3 | **34 intercepts of 81 missile shots (42 %)** in 6 flights; PD dealt 0 ship damage (M1 restated) and the probe still died at 18.2-24.4 s | 6 | measured, and the exchange still loses: the next cell is a PD fit, not a read. `TL Missile t810` presents no missile - it fires `ArmoredTurret` - so its 4 flights are a 0-intercept control, and `LLM Intcept PD` carries no PD module despite the name |
| M10 | MEASURED | `LaserTurretHeavy` is **not** the chaser's gun - at equal gun cells the 2x2 `AF_Repeater` out-trades it, and neither reaches the 9,100 brawler. dps per cell beats barrel size at this band: 235 dps in 9 cells = 26 per cell against 125 in 4 = 31 per cell | `LLM M10 Heavy` (4 x 3x3 = 36 cells, 4,500) vs `LLM M10 Repeater` (9 x 2x2 = 36 cells, 4,600), same LightCruiser skeleton, 7 plants, both seats, n=3; each also vs `b2c5` | head-to-head median L 1.25 heavy vs 0.80 repeater over 6 flights, no kill in any of them (censored at the 60 s cap); vs `b2c5` heavy 7.32 (0 of 6 won) and repeater 2.68 (5 of 6 won) | 18 | closed as a **negative**. The recorded probe was unbuildable as written: four 3x3 turrets on the 6x18 Heavy Gunboat span the full width, wall the hull into slabs, and no plant can reach the slabs across the wall (M37). Gate 1 on both arms: weapons=4 and weapons=9, zero unpowered, power 165 % / 114 % |
| M11 | OPEN | the chaser dies because of defence, not guns: armour vs shields on the speed hull | `LLM Intcept NoPD` (0.23) ± 2 `Shield_1KW` (`LLM Intcept Shield`, 0.08) | 0.23 vs 0.08 | 4 | open. Shields cost 97 `stl` and doubled damage taken — but n is 2, so this is a signal |
| M12 | OPEN | a 4,500-range offensive gun in the battery stalls `AttackRuns` short of its own plasma | aim 3,060 vs 900 on the same hull; closest 5,705 vs 788 | dealt 0–8,111 | 10 | open. Confounded with the PD fit — re-run the ablation with stance held |
| M13 | OPEN | plasma works at 1,000 if the stance is `ShortRange` and nothing longer is aboard | plasma-only hull, `ShortRange`, vs `b2c5` | closest 788 | 2 | open |
| M14 | MEASURED | the seat is worth ~0.11 of exchange; attacker side averages 0.89 | whole stance matrix, both seats | — | 716 | frozen as the noise floor (§0.1) |
| M15 | MEASURED | one era of tech = one hull class | frigates 0/9 vs cruisers; cruisers 0/12 vs battleships | — | 21 | frozen → §10 |
| M16 | OPEN | 1v1 cannot see formation effects; two brawlers cost less than one missile ship and the arena cannot fly them | needs 2v2, which the harness has no mode for | — | 0 | blocked. Not a ship question until the harness grows |
| M17 | OPEN | speed is a budget, not a stat: at constant total cells, 8 cells of thrust beat 8 cells of armour on the intcep hull | `LLM Intcept NoPD` (20 `CombatEngine_2x1`) vs the same hull at 16 engines + 8 `SteelArmorSmall`; read closest approach and last tick | 0.23, dead 8.5 s | 2 | open. `stl = Σthrust/mass` is closed-form (§4.4); whether the cells pay is not |
| M18 | OPEN | the shield/armour **split** decides the exchange, not the total defence cells | `LLM Shield 5R` (20 `Shield_1KW` + 29 armour) vs a twin at 10 shields + 33 armour, same hull, guns, reactors, stance, vs `b2c5` | endpoints 0.76 vs 0.36 (§4.2) | 2+2 | open. Both endpoints are measured; the middle of the curve is the build question |
| M19 | OPEN | the plant must cover simultaneous fire, and `LowWeaponPowerTime` is dps the matrix has never counted | `LLM Shield 5R` at 20 `Fusion Reactor` vs 18 + 8 armour cells; read `LowWeaponPowerTime` and dealt on both | — | 0 | open. §3.2 has every per-shot number; no flight has ever read the stall back |
| M20 | OPEN | ordnance depth, not launcher count, caps a missile line at ~22 s | same six `LRMmk1`, +2 `OrdnanceLockerSmall` in place of the armour cells that fill that space, vs `b2c5`; read `LowOrdnance` and hit rows after 22 s | 0.92 baseline | 2 | open. `ordMax 72` ÷ 6 launchers = 12 salvos is arithmetic; the locker's worth is not. Hellstorm's 1 ordnance per shot reached 257 s of fire in 42 lockers (M38), so the 22 s cap belongs to the 5-per-shot missiles, not to the family |
| M21 | OPEN | family is second-order to band: at equal cells and the same range rung, a kinetic and an energy fit are inside the seat floor | the closest same-band cross-family pair at equal gun cells on the §7 skeleton, both seats, n = 3, no reach cap. A legal pair exists: `AdvancedKineticTurret_3x3` 6,600 kinetic 321 dps (reach 400), `DualDisruptor` 6,500 energy 300 dps (reach 440), `HeavyPhasorTurret` 6,300 beam 520 dps (reach 1,660) | — | 0 | open, **unblocked**. The recorded blocker (9,100 kinetic vs 4,500 energy, a rung apart) took the wrong kinetic rung; these are 100-300 apart and all flyable |
| M22 | MEASURED | siphon strips **shield power** into the firer's own store and deals no hull damage (`ShipModule.cs:1081-1088`) | 4 `SiphonBeamTurret2x2` (16 cells) + 3 `LaserTurret` vs the identical hull with those same cells as armour, vs `LLM Shield 5R`, both seats | siphon `raw` **0** across 555 and 1,533 hit rows, `shieldPowerAfter` -12/tick per beam; L **46.0** with siphon vs **27.8** for the armour control, attacker seat, both lost | 2+2 | closed as a **negative**: a siphon ship is a support, never a champion |
| M23 | LAW | a shot must fit in the **store** before it can fire at all - 100 per reactor, 2,000 per `CombatEngine_2x1` | validator `powerStore` vs `energyPerShot` | store 200 against 507/shot: `OneTimeFireEfficiency` Critical, 0 shots; same hull at store 4,200 fires | 3 | frozen → §3.2 |
| M24 | OPEN | ion `PowerDamage` lowers the enemy's fire rate at equal dps | 3 `IonBeamTurret2x2` (6,700) + 3 `LaserTurret` vs the same hull with the ion cells as lasers, vs `b2c5`, both seats, n = 3; read damage ticks per second on both | — | 0 | open. Reach 350 (`Ionic Weaponry`), `IonBeam` 55 dps |
| M25 | OPEN | EMP disables systems but only through armour, never through shields | `EMPTurret2x2` + a kinetic finisher, vs an armour build and against a shield build, both seats | — | 0 | open. Reach 700 (`EMP Cannons`); `ShipModule.cs:963` gates on not hitting shields |
| M26 | OPEN | a tractor beam can hold a kiter inside the short band | `TractorBeamTurret2x2` + plasma, `ShortRange`, vs `LLM Broadside LRM`; read samples `distance` | — | 0 | open. Reach 400 (`Tractor Beam`) |
| M27 | OPEN | the arena stalls an undecided pair at ~15 s with both ships alive, censoring all later exchange | `LLM Beam Band` (6 `LaserTurretHeavy`) vs `b2c5`, both seats: last hits at 15.0 s and 15.3 s, both ships at 37-40 %, then 44 s of `AwaitingOrders` / `inCombat 0` | 5 and 9 shots fired in 60 s | 2 | open. **Measurement blocker**: read the hit window before quoting any exchange from a long flight |
| M28 | LAW | the era-1 tree is one purchase order, not a wall: 70 module-bearing nodes in ten labels - nine purchasable clusters plus the found relic branch - no purchasable cluster entering above 520, none finishing above 1,500 | `era-human.json` cost walk, grouped by knob | — | — | frozen → the tech clusters |
| M29 | OPEN | one-knob screens do not compose: the best single-knob build loses to a 2-knob grid over the same winners | screens on store, flow, gun and defence, then the 2-knob grid at two levels (4 builds), every step both seats, n = 3; compare the best single-build against the best grid build | — | 0 | open. First grid flown 2026-11-28 (24 flights) and **void**: both heavy low-store builds fired 0 shots (M30). Refly after the fire check |
| M30 | LAW | a design that passes the shipyard can still fire not one shot: 4 `LaserTurretHeavy` with 6,400 store, 1,270 flow and `gunRange 4500` fired **0 shots in 6/6 flights**, while its 9 x `LaserTurret` twin in the same 108 cells fired 42-44 | `LLM S Heavy` vs `LLM S Lamp`, both seats, vs `b2c5` | dealt **0** vs 2,100-2,800 inside an 11-12 s window | 3+3 | frozen → §9.2; the driver is the gun node, not the layout or stance (M33) |
| M31 | LAW | the duel json's `Duration` and `Steps` are the **run's**, not the flight's: 6 armour flights all 43.63284 s, 18 saturation flights across three different designs all 19.733204 s, 24 grid flights all 17.56657 s | all 48 flights of 2026-11-28 13:07 | — | 48 | frozen → §0.2 |
| M32 | MEASURED | armour grade is not a knob at this level: 29 `SteelArmorSmall` → 29 `PlaSteelArmorSmall` (identical cells, identical placements, +29 mass, one module swapped) moves L by +0.04 attacker / -0.03 defender | `LLM Shield 5R` vs `LLM Arm Pla`, both seats, same run, vs `b2c5` | att **0.61 → 0.65**, def **0.74 → 0.71** - both inside the 0.11 floor | 3+3 | **closed, no effect**. The 2.75 / 1.14 first reported for this cell came from the broken attribution and is withdrawn |
| M33 | LAW | a gun fires only inside its own `BaseRange`, and against a fixed opponent the standoff does most of the work: of 543 flight-sides that never closed inside their range, **0 fired**, while 10202 of 10254 that did fired | the whole duel corpus (`duel-*.json`, 10797 single-brand flight-sides), including `LLM S Heavy` / `LLM S Heavy P` / `LLM S Heavy F` vs `b2c5` | silent sides sit at 4,764-10,304 against ranges of 4,000-9,100; the one laser-3x3 flight that closed to 4,236 fired 2 shots | 10797 sides | frozen → §9.2. A 3x3 footprint is **not** the defect: `LaserTurretHeavy`'s 18 silent flights were all outside 4,500, and the 2x2 `LaserTurret` (range 4,000) is silent in the same way whenever the fight stays beyond 4,000 |
| M34 | OPEN | `DisruptorTurret2x2` is the real never-fire: 84 of 112 flight-sides never fired, 48 of them while the fight was **inside** its 6,000 range | `e1a` tag across the corpus; Disruptor hulls vs `b2c5` and kin | closest approach 39-5172 in the silent-inside sides; 28 sides did fire, so the gun is not dead | 112 | frozen → §9.2, open item. Same signature the 3x3 laser first looked to have, but distance does not explain it |
| M36 | MEASURED | kinetic is a **line**, and the top of it is the era's own seam: at equal hull and cells median L falls 12.90 -> 4.99 -> 1.46 -> 0.50 -> 0.22 as the gun climbs, and `DualMassDriver_2x5` (10,500) out-trades the 9,100 brawler | six builds at reach 0 / 400 / 530 / 1400 / 1830 on the Heavy Gunboat skeleton vs `b2c5`, both seats, n=3, 60 s; `/home/danny/Code/stardrive-ship-lab/skill/references/evolution/KINETIC-WALK.md` | R1 12.90, R2 4.99, R3 1.46, R4 0.50, R5 **0.22** (5/6 won, 3 shutouts) | 3+3 each | frozen → §3.1 |
| M37 | MEASURED | power is reachability, not budget: `Fusion Reactor` is `PowerRadius` 1, a touched cell lights a module's whole footprint, and only a plant seeds a conduit - so a gun 4 cells off the plant block and off any conduit is dark no matter what the flow budget says. The first cruiser left 12 of 18 guns and the cockpit dark (13 `UnpoweredModules`, 0 damage); a conduit trunk per flank, seeded off the plants, lit all 18 | `LLM KIN R6 Cruiser` at reach 1,680, Gate 1 + 6 flights vs `b2c5`, before and after the reroute | 18 of 18 guns lit, 0 unpowered, median L 0.65 (0.77 A, 0.63 D, 5 of 6 won + 1 draw) | 6 | closed. Still loses to the 5-rung frigate (L 0.22): 18 x 7,700 does not beat 6 x 10,500. Generator rule: seed conduits from the N/S/W/E bands of the plant only - `GetNeighbouringConduits` ignores diagonals, and a diagonally seeded chain lights nothing (M10 had 2 dark guns per arm until the router seeded orthogonally) |
| M35 | LAW | the 1,830 era line is a **weapon** seam, not a tree seam: `DualMassDriver_2x5` (1,830) is the last gun inside it, three modules land in the 640-point gap, and `Shield_10KW` (2,150) is the first combat module above it | `era-human.json` `reach` over every module and hull; `docs/era-explorer/human-eras.md` ("The 1830 → 2470 weapon seam is not empty") | — | — | frozen → the tech clusters |
| M38 | MEASURED | the chaser's gun is a **rocket**, and the 2x2 `Hellstorm` is the one to buy: 9 launchers at 9,000 outrange the 9,100 brawler's approach, carry 1 ordnance per shot so 42 lockers give ordMax 1,104 and 257 s of fire, and win 6 of 6. The 1x1 `Rocket` (36 launchers, 12,000, 3 ordnance per shot) is the weaker buy: same cells, half the dps per cell, and 0 wins | `LLM M10R Hellstorm` (9 x 2x2 = 36 cells) and `LLM M10R Rocket` (36 x 1x1 = 36 cells) on the M10 LightCruiser skeleton, 7 plants, 42 lockers, both seats, n=3 vs `b2c5`; Gate 1 both clean, weapons=9 and weapons=36 | Hellstorm median L 0.48 [0.43-0.68], 6 of 6 killed; Rocket median L 2.38 [1.93-2.89], 0 of 6; head-to-head vs the gun arm median L 0.20 over 6 flights (2 kills) | 6 + 6 | closed. **Splash is not a double count.** One blast's hit rows at a single tick are distinct plates with distinct post-hit health (2131.2, 2280.2, 2280.3, ...) and distinct absorbed amounts; the 148,887 absorbed equals 47 % of the target's 317,160 module HP, which the health trace confirms (1.00 to 0.62). A splash weapon deposits more than its nominal dps into one hull because `LateralSplashFraction` gives every splashed external plate 0.5 x the blast on top of the penetration column, so `dealt` is damage applied and not damage per shot - weapon rows now carry `absorbedPerShot` (ArmoredTurret 659.8 per shot) to make the amplification visible. PD on the chaser is a loss: 8 `Hellstorm` + 4 `VulcanCannon` wins 2 of 9 against `b3c6` (6 lost, 1 draw, L median 1.42, 6 flights lost with **zero damage dealt**) and 7 + 8 wins 3 of 9 (5 lost, 1 draw, L median 1.57), where the plain 9-launcher chaser wins 5 of 6 (0 lost, 1 draw, L median 1.48). The PD guns stopped 13 missiles in 18 flights, and 9 of 18 flights dealt no rocket damage because they never came inside 9,000: their closest approach was 10298-10312 (median 10308) against the launcher's 9,000 range, while the flights that fired closed to 7068-7958, and b3c6 shoots from 18,000. It is not top speed - the hybrids are the faster hulls (72.3 and 77.1 against the plain arm's 68.3). What splits them is the warp-in: in the 9 silent flights the ship never left STL (peak 72-77) and closed 119-133 of the ~1,427 units it needed, while every firing flight hit 1,649-1,665 within the first ticks and closed 1,893-4,459 (the plain arm warped in all 6 of its flights), so the rockets only trade when the approach warp fires at all. The warp is a ~4 s spool, not a speed threshold: every flight that warped crossed at exactly 3.98 s (24 of 33 flights across both arms), so the hull's speed does not shift the warp time, and the arena spawns both ships facing each other, so the 9 silent runs are not misalignment either - they simply never start the spool, which with the 19 s cap and ~1,427 units to close means zero damage. Raw traces put the split downstream of the warp code entirely. The spool starts at ~1 s in every flight (WarpStatus ReadyToWarp, power 700/700, no inhibition, warp range good, both ships spawned facing each other), and the per-tick AI change log shows the silent runs have exactly one transition for the whole flight - none - so no stand-down and no lost target; the spool event trail stops after START with no ABORT, GO or EXIT. The cause is that the ship goes Active=false at ~2.5-2.7 s with 85-90 % of its hull left: one ArmoredMissile volley at t~2.1 s destroys 47 modules including 5 of its 7 reactors and 20 of its 44 conduits in the silent runs, while the flight that lived lost 9 conduits and no reactor. The damage routine explains it: an explosive hit spends itself module by module, each module soaking up to its remaining HP and passing the remainder on, so the 200-HP conduits that run the length of the hull barely slow it - one ArmoredMissile (2,800 raw) damaged 44 modules and reached the reactor row for it. On a 20x28 grid with 94 armour cells (16.8 %) the seven reactors sit in the centre columns x=8 and x=10, and the five front ones sit 3-8 cells from the nearest armour while the rear pair sits 2, so the centre lane x=7..12 carries only 22 armour cells in all, at y=13-19 behind the reactor stack. The reactors are 2x2 and the front four touch on every shared edge, so a detonation reaches the next at point-blank rather than splash range. The cockpit at 9,15 is 1x1 with a 2-cell armour gap and survived, so the ship dies of a severed power network, not of a bridge kill. An inactive ship gets no Ship.Update, so the half-open spool, the missing thrust, the missing AI transitions and the arena's 'attacker destroyed' verdict are all one symptom of that mission kill. It is not mass: 8 identical flights (PD4, seat A, 2,540 t in all) split 3 warped / 5 silent. Consequence for the design: the PD4/PD8 losses are a 2,100-2,800-per-hit missile alpha reaching a clustered reactor stack in the first two seconds, so spreading or armouring the power plants matters more than the PD guns, and the earlier 'warp spool / AI stand-down' reading should not be carried forward. It is not ordnance: the pool is one float per ship and `Weapon` charges `OrdnancePerShot` to it, but `VulcanCannon` costs 0.02 a shot against `Hellstorm`'s 1, so the PD fire in a silent flight took the pool from 1,092 to 1,091.44 (28 shots) and left the launchers fully loaded: on a 9,000-range chaser PD costs launcher cells and buys nothing, and half the flights never fire a rocket at all. Against the kinetic `b2c5` the PD4 arm still wins 2 of 2 (L median 0.53) and the PD8 arm 1 of 2 (L median 0.54), so the loss is against missiles, not weight |
| M39 | MEASURED | **death is module loss, not hull loss**: `OnModuleDeath` calls `Die` only when hull <= 0 or `InternalSlotsHealthPercent < ShipDestroyThreshold` (`Ship_Events.cs:40`), and a **bridge kill is a mission kill, not a death** - `HasCommand` false sets `CombatDisabled` (`Ship.cs:717`) and stops combat, engines and resupply while the ship stays active. The `MODULEDIED` stream is therefore the damage map: one line per module with its grid cell, footprint, type, max HP, `critical=bridge|power|none` and the weapon that last landed | two flights of `LLM M10R Hellstorm PD4` vs `b3c6` in the arena, `STARDRIVE_LOG_FILE` set; `grep -c MODULEDIED` per flight | 57-82 death lines a flight, ~15 KB against 700-800 hit rows from the harness CSV; the PD4 lost 6 of 7 reactors inside 7 ms at 88.1 % hull, and `b3c6` lost its 600-HP cockpit to one Hellstorm at 85.9 % hull then flew on to die at 73.5 % | 4 | measured. Weapon blame is only in the line because the module stamps it at hit time - the projectile's reference is gone when the module dies, and `Weapon.Name` is null where the identifier is `Weapon.UID` (this also repaired `SHIPDIED`'s `lastWeapon`). Bulk cleanup at ship removal is deliberately not logged. Only deaths are logged, so the map joins with the design file, not with a per-hit trace |
| M40 | MEASURED | **armour placement is a defence, and on this hull it is the cheapest one**: the chaser's 94 `SteelArmorSmall` sat amidships and aft (y12-24) while the bow face y0-4 carried lockers, guns and conduits and no armour, so the first `ArmoredMissile` volley reached the 4x4 reactor block without crossing armour. Moving the *same* 94 cells to a 2-deep bow wall plus a shell round the plant block - module count 203, cells 257 and cost 2083 unchanged - turns a 0-damage death into a kill | `LLM M10R Hellstorm PD4` (control) and `LLM M10R Hellstorm PD4 AF` vs `b3c6`, arena, 60 s, both seats, 4 control + 5 AF per seat | control dealt **0** in 4 of 4 and died at 87-92 % hull; AF dealt 26-41 k and killed `b3c6` 4 of 5, then 4 of 5 with the seats reversed | 18 | measured. Reactor losses did not stop (AF still lost 9 and 9 a run): the bow wall eats the first volley at 99 % hull instead of the plants eating it at 88 %, which buys the ~20 s needed to empty the magazines. 2 `Shield_1KW` in the armour's place (2083 -> 2114) did not hurt - 9/10 wins - but that is inside the seat floor at n=10, and both shields sat on the aft plant |
| **M41** | packer seed | `mkdesign.py` with `seed` over 0-29 on `LLM M10R Hellstorm PD4 G` | `WARN unreachable` appears in 29 of 30 seeds (6-20 modules dark: engines and Hellstorms boxed in by armour); seed 12 places 191 modules, 31 conduits, 1,075 dps, no warning | layout | a build enters a corpus only from a seed that reports no dark module | open |
| M42 | MEASURED | **the launcher line is the only one that improves with the hull**: at equal research rung the same-rung median L goes 1.37 (frigate) -> **0.00** (cruiser) for ordnance, against 0.27 -> 0.30 for the kinetic wall and 2.27 -> 6.07 for the beam gunline. The frigate rung is a coin flip - the brawler kills the launcher once before it closes, the launcher kills the brawler once from outside - and the cruiser rung is a shutout | six E1 designs, three strategies x two rungs, every ordered pair once (both seats), 60 s, plus `b2c5`/`b3c6` each way; `combat-data/e1-field.txt`, arena `arena-20261204-071817.json`, record `strategies/E1.md` | missile cruiser 4/4, L 0.00, zero damage taken in 2 of 4; kinetic cruiser 2/4 at 0.30; beam cruiser 0/4 at 6.07 and **0 damage** vs the missile cruiser at a closest approach of 10,532 (never inside its own 6,300); missile cruiser 0.00 W both seats vs `b2c5` | 4 per rung + 4 bench | measured, open on the next build: the frigate's loss is salvoes (6 launchers, 116 ordnance, 35 s), so the E2 trades launchers for lockers before it buys a longer missile. The beam line is dropped as a line; its 6,300 gun must close to 5,670 and cannot trade with 9,100-13,000 batteries |
| **M42** | spec addressing | `arena.sh` on a spec of absolute `.design` paths against one of ship names | paths fail in 92-117 ms with `FileNotFoundException: Could not find ship '<path>.design.design'`; names fly 9 pairs in 1,938 ms | harness | spec entries are ship names, never paths; the same bug killed the 900-pair night pass | closed |
| M43 | MEASURED | **carrier against carrier is attrition at this hull scale**: 110-112 of 112 flights a generation hit the clock with both hulls alive | `LLM Kestrel CV` v1-v3 vs all 28 stock Human carriers, 4 wings each; `/mnt/fire/sdrun-kestrel*` | 0 wins in 336 flights; dealt 120-220 k a flight against 0.9-1.2 M hulls | 336 | closed. W-L is not the carrier signal; read dealt/taken |
| M44 | MEASURED | **the flank battery is the carrier's damage knob**: 12 x 1x3 `MicroTorpedo` in the former armour columns lift dealt 9.30 -> 13.68 M and losses 7 -> 2 on the same matrix | `LLM Kestrel CV` (v1) vs `LLM Kestrel CV2`, one knob, 112 flights each | ratio 0.56 -> 0.81. The same cells with `IonCannon1x3` fail Gate 1 (demand 2,438 against 1,240 flow, 51 % coverage) | 224 | closed |
| M45 | MEASURED | **bay count saturates**: 4 -> 6 `Raider Bay` cut launches 2,496 -> 2,295 and dealt 13.68 -> 9.14 M over the same 90 s | `LLM Kestrel CV2` vs `LLM Kestrel CV3`, one knob | the 30 s `HangarTimerConstant` gates sorties, not the number of bays | 224 | closed |
| M46 | OPEN | **a designed wing is not automatically better**: `LLM Hammer Bomber` 1,771 and `LLM Wasp Interceptor` 840 damage per launch against stock `Rocket Scout` 1,764 and `Vulcan Scout` 973 | wing tags of the v2 carrier corpus, 28 flights each | the 3-gun Wasp loses to the 2-gun Vulcan Scout | 112 | open: the Wasp's third gun, its single ordnance locker and the thruster dropped for that locker are confounded - one knob at a time before the wing is judged. **2026-11-29, 300 s:** the 2-gun/3-locker arm (0.56) beat the 3-gun/1-locker arm (0.52) on the same carrier, so the magazine was part of the confound - the stock `Vulcan Scout` comparison is still unflown |
| M47 | MEASURED | **the carrier magazine is the 5-minute clock**: ordMax 490 is empty at 48 - 50 s while the stock carrier's 1,210 ends at 770 - 900, so the Kestrel's guns stop at 69 - 167 s and the stock's at 290 - 291 s | samples `A.Ordnance` over 44 flights at 300 s, `LLM Kestrel CV2` x 4 wings x 11 opponents; hits csv last-hit time per attacker class | same fight reads 0.81 at 90 s and 0.52 at 300 s; `LLM Kestrel CV2` Gate 1 already said `LowOrdnance` Minor | 44 | closed -> §7b |
| M48 | MEASURED | **a bay's sortie size outranks the bay count**: 4 `Raider Bay` launch 4 - 11 ships a flight, one stock `FighterBay` 9 - 42 (mean 24.5), on the same 30 s timer and the same pinned wing | `Carriers[] -> Hangars[] -> Launched[]` over 44 flights | per bay 1.0 - 2.8 against 9 - 42; M45's launch saturation is this fact seen from the carrier side | 44 | closed -> §7b |
| M49 | MEASURED | **pinned on both sides, the wing is a defensive knob**: our wing is 3 - 10 % of dealt, the same design on the stock bay is 5 - 31 % of taken (0.19 - 1.43 M) | same corpus, `Carriers[]` split by side | Duo 0.56 > Wasp 0.52 > `ShortRange` 0.45 > rockets 0.40; `ShortRange` on a wing is a loss | 44 | closed -> §7b |
| M56 | skill | **one skill, one resource directory per mod**: this file holds the code laws (§1, §3.2, §5, §6), the procedure (§9), the routing (§10b) and the vanilla line; a mod adds only its own numbers, gates and flags, in files this one routes to by cluster | `references/mods/stsa/` is the first directory (index, ladder, 13 clusters (0017; per-cluster files still carry 0014 numbering, renumber pending), notes); the old second skill and the single sheet are retired | — | — | open. Files are written by scanning the mod and flying one rung, never by cloning this file |
| M50 | MEASURED | **siphon has no path to boarding defence**: `SiphonBeam` does no module damage (`DamageAmount` 0), drains no power store (`PowerDamage` unset) and only siphons shields; the defence pool is `Powered` wiring, not `PowerCurrent` | `LLM Kestrel CV26` = CV20 with 2 `EMPTurret2x2` -> 2 `SiphonBeamTurret2x2`, one knob, 10,400 research, vs `mk3-d` both seats, 20 flights | **9 captures in 20 (5 A / 4 B)** against CV20's 13 of 30 - the same rate, 700 points cheaper, no gain | 20 | closed -> §7c. Positive side: the siphon fit is a legal, cheaper, equally good boarder |
| M51 | LAW | **boarding defence is a control-module pool, and ~8 points stop one marine**: `Bridge` 30 / `Cockpit` 10 / `CIC` 50, `Powered`-only, floor 1, no in-combat repair; the attacker rolls `Strength` x `BoardingStrength` (Space Marine 4.5) against it, the defence rolls 50 % - level (20 % EMPed) per point | `CV26` vs `mk3-d` (defence 50), 20 flights, landing counts per flight from `TroopLandings[]` | in the `Space Marine` seat **6+ landings captured 5 of 5, 5 or fewer 0 of 5**; ~1.3 ships per 50-defence cruiser by arithmetic (2-v-1 not flyable) | 20 | frozen -> §7c |
| M52 | LAW | **EMP is a rate race against hull area + command protection, not a shield problem**: `EmpDamage` is skipped only on the plate whose own shield is live (`ShieldsAreActive` = `Active && ShieldPower > 1f`), except `ShieldPenChance` per projectile; `EmpTolerance` = `SurfaceArea` + `EMPProtection` (`Cockpit` 20 / `Bridge` 200 / `CIC` 400) and `EMPDamage` decays 60/s on high alert | code `ShipModule.cs:254/832/966`, `Ship.cs:418/421-423/538`; spawn JSON per design: `mk3-d` 310+240=**550**, `mk4-a` **550**, `Apollo` 420+200=**620**, `CV26` 420+20=**440**; `EmpCannon` 100 per 4 s = 25 EMP/s, floor 60/s | **two `EMPTurret2x2` are 50 EMP/s and can never stun anything**; 3 stun 550 in 37 s, 4 in 14 s, 5 in 8.5 s; one `EMPTorpedo` (4,500) stuns instantly for 66 s. CV24's two-turret EMP fit stayed at 5/10 against CV20's 13/30 for this reason. **A 75 % siphon / 23 % EMP split is below the floor by construction** - the minimum is 3 EMP of 8 mounts | 0 (code + spawn stats) | frozen -> §7c |
| M53 | MEASURED | **a boarding carrier's defence is its cockpit plus its own troops**: `TroopCombatDefenseTurn` rolls every troop aboard at `BoardingStrength` per `Strength`, so `TroopBoardingDefense` adds to `MechanicalBoardingDefense` | `CV26` run JSON `ShipA`/`ShipB`: player Kestrel mechanical 10 + troop 80 = 90; Cordrazine Kestrel 10 + 56 (8 x `Owlwok Infantry` 7); `mk3-d` 50 + 0 | one marine takes an **empty** Kestrel (10, ~3 rounds) and is deleted by a loaded one (~36 defence successes in round one); no Kestrel was captured in 20 flights | 20 | frozen -> §7c |
| M55 | MEASURED | **the flak turret's value is that it is the shortest damage-dealing gun aboard**: `WeaponsMinRange` is built from `DamageAmount > 0.1` weapons only, so `ShortRange` = min x 0.9 is set by the flak and never by a zero-damage EMP mount | `LLM Kestrel TA1 Flak SR` = `TA1 SR` with 2 `EMPTurret2x2` -> 2 `FlakTurret` in the same cells, 4 opponents x 20 flights, both seats, 600 s, one knob | flak 4,321 shots / 812 k absorbed; park 4,050 against 12,600 for the EMP fit; `Apollo` **10/20 captured** (10/10 player seat) against **0/20** in both EMP arms, landings 114 vs 59/56; median L 1.34 vs 1.13, so captures not exchange | 240 | closed -> §7c |
| M54 | LAW | **a stun cuts the boarding load to four marines, not one**: EMP only changes `mechanicalDefenseChance` (50 -> 20 per pool point), so the pool deals 0.2 damage a point a round instead of 0.5, against 4.5 attack a marine | dice model (10-`Strength` marine, 45 dice, 5 s `TurnTimer` rounds, pool 50, level 0, 40k trials) validated against the CV26 wall: at 50 % it gives 4 marines 32 %, 5 98 %, 6 100 %, which is the measured "6 landings capture, 5 or fewer never" | at 20 %: 1 marine **0 %**, 2 0.1 %, 3 **67 %**, 4 **99.9 %**, 5 100 %; 4 capture in 20 s and 3 in 30 s, so the stun must outlast 20-30 s; pool 30 falls to 2, an 80-defence `CIC` still needs 5-6 | 0 (model) | frozen -> §7c |
| M57 | LAW | **a freighter is defined by cargo area, not by its header**: `GetDesignRole` re-derives the role and wants cargo cells >= 50 % of the hull surface on a non-freighter hull, >= 1 % on a freighter hull, and reverts a cargo-less freighter hull to `Unclassified` | code `RoleData.cs:30-99`; `IsFreighter` at `ShipDesign_Stats.cs:193` | - | - | frozen -> §7d |
| M58 | ANSWERED | **freighter throughput is a cycle, not a hold**: the `cargo` verb drives `FreighterCargoTests` - two or three systems, one farm world, the rest importing, one design and fleet size per line | three systems x two colonies, five 150-food stores, 100 turns of 5 s: 4 `Owlwok Freighter L` (174 hold) deliver 1,120 and keep every store fed from turn 25; 8 deliver 1,165 with all five stores at cap; 12 `Owlwok Freighter M` (39 hold) deliver 1,164 against the 8-ship 1,153 | 4 L = 96 % of 8 L | 0 | measured 2026-12-02, `combat-data/cargo-scenarios.txt`. The trip (roughly 11-20 turns a cycle), the store the goods land in (a 174 hold on a 150 store leaves with 42) and one inbound ship per store (`IncomingFood` closes it) set the rate; the hold only sets the load |
| M59 | LAW | **the governor picks orbitals by cost, so a station design is an empire default**: `BuildOrScrapStations` builds `BestStationWeCanBuild`, 27 orbitals a planet with 3 shipyards, wanted counts by colony rank and halved without a war | code `Planet_BuildDefenses.cs:272-273, 370-378, 532-566`; `ShipBuilder.cs:13-14` | - | - | frozen -> §7d |
| M60 | LAW | **a station's validator is a ship's plus three**: no-command Critical, a second command module Major past 500 cells, hangars with `HoldPosition` Critical - and a platform is exempt from no-command and from `LowOrdnance` | code `ShipDesignIssues.cs:112, 118, 126, 188`; `IsStation` at `ShipDesign_Stats.cs:184`; `ExcludesStations` at `Weapon.cs:784` | - | - | frozen -> §7d |
| M61 | MEASURED (N=1) | **module-placement knob (damage-map driven): swapping 4 exposed `O` lockers for `Crystal Armor Small` on the kill-chain edge removed fighter module deaths on a 1-seed probe, at an ordnance price** - pooled `MODULEDIED` map (16 deaths, 2 x 1-seed CV probes) showed the chain front-locker -> central reactors -> cockpit/conduit, all `Hellstorm` from `LLM M10R Hellstorm PD4`; reactors/spine are `I`/`E` (Crystal is `O`-only) so the one lever was edge `O` cells (0,3)(0,4)(7,3),(7,4). `FB Worker MicroTorpedo` (4x 1x3 max pack, ord 342) -> `Mk2` (same torps/spine/big locker, 4 edge Crystal, ord 254, mass 314->338) under identical spec/seed (`wmt_probe2`/`wmt2_probe`, seed 12345, CV arm, 180 s, wing confirmed). Baseline: 6 fighter MODULEDIED + 1 SHIPDIED (40% hull, last Hellstorm, attacker owner-tagged) and 54 fighter-credited MicroTorpedo kills; Mk2: **0** fighter MODULEDIED / **0** SHIPDIED and 62 credited. Fleet kills moved opposite on this seed (defenders 24/36 left baseline vs 28/36 Mk2) - read as variance/ammo trade, not a damage verdict | `fleet-lab/data/wmt_probe/12345`, `wmt_probe2/12345`, `wmt2_probe/12345`; designs `FB Worker MicroTorpedo`, `FB Worker MicroTorpedo Mk2`; general procedure/record in `references/movement/m4-damage-map.md` (knob 22); module numbers are content data (see content-resource note there) | 1 seed, 1 arm, 1 knob step | measured N=1. **Open:** n>=3 seeds (both arms) before promotion; defender-kill delta unresolved (ammo 342->254). Next lever if front lane matters: (3,0)/(4,0) O-row Crystal for big-locker (ord -> 168) - unflown. `owner=` MODULEDIED tag (projectile.Owner / source ship) is the attribution instrument; rebuild required. |

### What the open cells say in order

1. **M10 is closed, as a negative, and M38 gives the chaser its gun.** `LaserTurretHeavy` is not it: at
   equal 36 cells the 2x2 `AF_Repeater` out-trades it 1.25 to 0.80, and both lose to `b2c5` (7.32 / 2.68).
   The rocket boat does win - `Hellstorm` 0.48, 6 of 6 - so **M11 next**: put the defence question on a
   ship that already wins.
2. **M21 next**, because the goal is a line per family and this cell decides whether "per family" is a
   real constraint or just range in disguise - and it is now unblocked (a same-band pair exists).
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

## 12. Training logic - how a flight becomes a lesson

The matrix (§ The learning matrix) says which knob is unknown. This says what a corpus must contain,
what a row must record, and what disqualifies it, in the order the evidence has to be gathered.

### 12.1 The corpus is human designs only

* Every node in a training corpus is authored by a human: stock `game/Content/ShipDesigns/**` with
  `Prototypes/` excluded. LLM-built and evolved designs are *subjects*, never inputs - a corpus of our
  own output teaches our own mistakes as if they were the world.
* Vet every node before it flies: no station or orbital defence, a real `Size`, and at least one weapon
  that can reach another ship. Of 1,326 stock designs, 1,041 survive that filter (`pool-human.json`).
* Coverage is counted in (hull, weapon family, defence kind) triples, not in designs: two ships on one
  hull with one weapon family teach one lesson between them.

### 12.2 One tech cluster, 20 % outside it

* A corpus is one cluster (see *Tech clusters*) with at most **20 %** of its nodes drawn from outside.
  One cluster keeps rows comparable - the same dials move - and the 20 % stops the corpus from
  memorising a single race's module map.
* Measured 2026-11-28: Cordrazine 160 + 32 from 10 other styles = **192 designs, 16.7 % outside,
  36,672 ordered pairs** (`pool-terran.json`, `spec-human.txt`).
* Ordered pairs, both seats: `a|b` and `b|a` are two rows. A corpus flown one way measures the map
  and the seat, not the ship.

### 12.3 Curriculum order

1. **Hull band** - one design per hull class per band, same weapons, so the hull is the only variable.
2. **Weapon cluster** - the beam and kinetic families inside one band (§ §3.1, M5, M21).
3. **Defence split** - shields against armour at equal cost, the cell M18 keeps failing to close.
4. **Support** - drain, PD, engines, only on a hull that already wins without them.
5. **Relic** - never as a training input; it is found, not bought, and moves three dials at once.

A rung only flies designs that cleared the rung below it; a corpus that mixes rungs cannot attribute.

### 12.4 The row a flight must write

A pair row without `attacker.hull`, `defender.hull`, `start range`, `first hit time`, `last hit time`,
`damage by weapon family` and a death/timeout outcome is a row that cannot teach: with a null weapon a
hit teaches nothing, and with no first-hit time the exchange has no shape. Damage rows join the flight
row on (flight id, time); an unjoined row is a lost lesson, not partial credit.

### 12.5 Budget: the harness decides, not the night

| mode | what it flies | measured cost |
|---|---|---|
| `arena` | up to 400 pairs on one map, one install | 46 s sim + 13 s write per 400 (6.7 pairs/s, 2026-11-28) |
| `arena`, 8 installs (`fly-chunks.sh`) | 3,200 pairs per batch | **99.3 /s and 83.0 /s** (25,600 flights in 258 s) |
| `matrix` (`shard-run.sh`) | one duel per process | ~30 s/pair, **2 /min** at 6 processes |

Corpus work goes through `fly-chunks.sh`; a single controlled pair goes through matrix. Plan capacity
from a rate measured the same day - the 36,672-pair corpus above is ~6 min at 100 /s, and the same
corpus in matrix mode is ~10 days.

**Instance width.** Six reflink installs is the widest clean configuration on this
machine (12 cores, 15 GB). Six instances hold ~11 GB and every chunk passes; eight push
~13 GB and every instance dies in empire setup with `NullReferenceException` at
`Empire.GetAssaultShuttleName`, which reads like a bad design but is memory pressure.
The 2026-11-26 ramp found the same ceiling from the other side: throughput flat at
~15.5/s from 1 to 6 instances, then 11.4/s at 8. Do not raise the width past 6 to go
faster; raise it only after `free -g` shows headroom during a full batch.

### 12.6 Acceptance: when a corpus is finished

* every ordered pair exactly once (`shard.py check`), no pair twice;
* every design appears at least twice as attacker and twice as defender;
* timeouts counted separately from deaths, and any pair with no damage re-flown before it is dropped;
* the artifacts travel with the run and telemetry is never hand-edited (§ 0.2).

### 12.7 What disqualifies a row

* a shared `blackbox.log` (two processes, one log) - the flight is dropped, not retried silently;
* `WARN unreachable` from the packer - the ship that flew is not the ship that was described, so the
  build is re-planned with another seed before it may enter a corpus (a 30-seed search found one clean
  layout at seed 12; see M41);
* a `NEVER-IN-RANGE` or Critical shipyard issue - the row measures the pre-combat check, not combat.
