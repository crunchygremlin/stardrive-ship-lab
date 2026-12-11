# Tech clusters - what to research for which knob

kind: metadata
topic: tech-clusters research walk
scope: general (the ten labelled clusters are vanilla; mod cluster numbers live in references/mods/<mod>/clusters/)
source: extracted verbatim from `../../SKILL.md` on 2026-12-10 (slim-pass); `SKILL.md` is the router and keeps a stub here. Edit this file, not a copy in SKILL.md.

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
  (169 vs 104 a hull) and PD III survival differ. STSA half and its table: `skill/references/mods/stsa/records/` (migrated from deprecated `~/Code/STSA-Ship`)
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
