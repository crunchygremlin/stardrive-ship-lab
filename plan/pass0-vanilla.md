# Pass 0 — vanilla tech analysis (per-race pricing table)

Date: 2026-12-11. Owner: Danny. Pass: 0 of `race-mod-buildout-plan.md` §2 (vanilla content only).
Status: TABLE WRITTEN + REVIEW SUB-STEP RUN (see §8; corrections C1/C-plan1-
3 + C-shipyard applied in place). Next pass (Pass 1) not started.

Content = pristine vanilla tree at `/mnt/fire/StarDrive/game/Content` (`era-human.json`
`content.mod == ''`, 190 techs / 190 reaches / 125 hulls / 199 modules; `erapool.py list`
run 2026-12-11: Human/Terran only, 154 modules / 7 hulls at full tree). All numbers
below are **recomputed from raw XML** (Technology `*.xml` costs/leads/unlocks, Hulls,
Races, RacialTraits), then verified in Review (§8). `era-human.json` is used only as a
cross-check and as the module/weapon inventory — its `reach` column is Human-only and
was **not** extrapolated to other races.

## 0. Method (read first — definitions the table depends on)

- **Reach (per race)** = cheapest root-closure cost of a tech for that race:
  sum of `<Cost>` over the tech's ancestor closure (via `<LeadsTo>` reversed), where
  root techs (`StarshipConstruction`, `Energy`, …) cost 0, and a tech in
  `UnlockedAtGameStart`/`free_for` for the race's trait set costs 0.
  Secret techs and `hidden_from` techs are unreachable (cost `None`/`—` below).
  *Validation:* this recomputation reproduces `era-human.json:reach` for Human
  **190/190 techs, 0 mismatches** (incl. Militaristic-free Corvettes/KineticWeapons/
  LaserBeamTurrets/ArmorTheory/Energy Cannons/Fighter Shields/Military at 0).
  Only two trait-gates move ship techs: **Militaristic** (7 techs free) and
  **Cybernetic** (hides Aeroponics/SoilEnrichment/XenoFarming/Biospheres-farming/
  Vertical Farming/WeatherManipulation — none carry ship modules; SolarArrays are
  hidden from *Non*Cybernetic, i.e. Cybernetic races keep them). `only_for` is empty
  for every vanilla tech. Per-race differences therefore come from (a) Militaristic
  freebies, (b) hull availability, (c) `BonusUnlocked Type=` race bonuses (§5) —
  *not* from hidden ship techs. There are none.
- **Bill / marginal (cheapest-closure, Pass 0 definition)** — *not* `line-groups.py`
  (that is the Pass 3/4 instrument over flown designs). For each rung:
  `bill =` union-closure cost of {hull-unlock tech} ∪ {signature techs for that rung's
  race doctrine}, free/root techs at 0, each tech paid once.
  `marginal =` cost of techs in this rung's union that were not in the previous rung's
  union (new-techs only; same-reach branch hulls therefore marginal 0).
  Signature techs are charged at the *first* rung even where the weapon cannot
  physically mount yet (e.g. Polaron on a fighter) — flagged `⚠ store-gate` per row:
  the bill is what the *line* has committed, not what the small hull flies. M23
  (store ≥ heaviest single shot) still gates every actual fit in Pass 2.
- **Signature** = weapon family in the race's stock `ShipDesigns/<folder>/` salvage
  ships (largest hulls) + fighter, cross-checked against `ships/RACE-SCHEME.md`.
  Stock signatures (verified by parsing every stock `.design`, counts in §4):
  Terran/Kulrathi/Vulfen kinetic; Cordrazine Polaron+Disruptor; Draylok Photon/Laser;
  Opteris Beam/Fusion/Phasor; Pollops Polaron+LRM; Ralyeh Beam fighter + Magnetic/HV
  kinetics; Remnant drain/exotic; Corsairs Tractor/Siphon/EMP capture; Draugar
  DarkMatter fighters (secret module — see doubtful cells).
- **Auxiliary reaches** quoted as the unlocking tech's reach for that race
  (same closure rule), with the race's hulls named. §7a–§7e build laws (freighter
  ≥50% cargo surface on non-freighter hulls / ≥1% on freighter hulls, ContainerDeck
  2.92 cap/cell at LargeFreighters, station command gates, salvage ≠ §7e slot) are
  from the plan §7 and are *priced here, built in Pass 5* — nothing here builds them.

## 1. Classifications (exit criteria: full / short / bench / out)

| Race (ShipType) | Hulls on disk | Unlockable combat ladder | Classification | Ceiling / reason |
|---|---|---|---|---|
| Human (Terran) | 13 | fighter→capital, 8 hulls | **full line** | Titans 11,680 (Mil) |
| Kulrathi | 12 | fighter→capital, 7 | **full line** | Titans 11,680 (Mil) |
| Vulfen | 12 | fighter→capital, 7 | **full line** | Titans 11,680 (Mil) |
| Opteris | 11 | fighter→capital, 6 | **full line** ⚠§7e | Titans 11,680 (Mil); no non-salvage support stock (§6) |
| Cordrazine | 11 | fighter→capital, 6 | **full line** | Titans 11,880 |
| Draylok | 11 | fighter→capital, 6 | **full line** | Titans 11,880 |
| Pollops | 11 | fighter→capital, 6 | **full line** | Titans 11,880 |
| Ralyeh | 11 | fighter→capital, 6 | **full line** | Titans 11,880 |
| Remnant | 9 | **1 hull** (Xeno Cruiser @ Cruisers 1,880) | **bench** ⚠dec.4 | 8/9 hulls have no unlocking tech; secret-tech content. Plan §1/ST11 bench doctrine assumed — *doubtful until Danny answers decision 4* (line vs bench) |
| Corsairs (Corsair) | 4 | station only (Asteroid Base @ Corvettes) | **short line (ceiling)** | HeavyFrigate (200c) + CorsairFlagShip (412c) + CorsairStation have **no unlocking tech** — unreachable by research; stock designs fly them, an empire cannot build them. Ceiling = Corvettes. (Plan §1 expected "480 HeavyFrigate" — *wrong on current content, corrected here: 480 is FrigateConstruction reach, but no Corsair hull unlocks there.*) |
| Draugar (Draug) | 5 | **none** | **short line (ceiling) / out** ⚠ | 0/5 hulls have an unlocking tech; no reachable hull at any reach. Classified `out` for research lines, `short (bench-stock)` for flying stock designs. Doubtful: is there a non-tech grant (event/spawn) that makes Draug fighters fieldable? Not in tech XML — *mark `?`, do not plan rungs on it* |
| Revoran | 0 | none | **out** | Race file exists (`Races/Revoran.xml`, ShipType Revoran) but 0 hulls, 0 designs. (Plan said "no race file" — corrected: file exists, content does not.) |
| Unknown | 0 | none | **out** | 0 hulls/designs/modules |

28 hulls mod-wide have no unlocking tech (listed in Review §8.3): all Draugar (5),
Corsair combat hulls (3: FlagShip, Station, HeavyFrigate — Asteroid Base unlocks
at Corvettes), Remnant except Xeno Cruiser (8/9), Meteors platforms (7),
Misc station/speeder stock (3: Misc/Station,
Misc/Misc/Station, Misc/speeder — Misc/Shipyards *does* unlock, see §6 C-shipyard),
and 3 spaced duplicate files
(`Terran/Heavy Gunboat`, `Terran/Light Carrier`, `Terran/Caravan` — the no-space
copies *are* unlockable where they exist; duplicates are dead files, never plan
on them).

## 2. Hull ladders × marginals (cheapest-closure; hull reach alone first)

Shell chain (all races, raw `<Cost>`): StarshipConstruction 50 (root, reach 0) →
Corvettes 200 → FrigateConstruction 480 → Cruisers 1,200 → Battleships 3,500 →
Titans 6,500. Reach = 0 / 200|0(Mil) / 680|480 / 1,880|1,680 / 5,380|5,180 / 11,880|11,680.
FrigateConstruction also unlocks `Bridge`; Cruisers-era modules/CIC etc. are off this chain.

Per race (hull | cells | hull reach | signature techs charged in bill | bill | marginal):
signature kits — Terran [AdvKineticTurrets, MagneticTurrets]; Kulrathi [SpaceWeapons,
AdvKineticTurrets]; Vulfen [SpaceWeapons, MagneticArtillery, SubspaceArtillery];
Cordrazine [Disruptors, Polaron Cannons, MassivePolaronCannons] ⚠store-gate below cruiser; Draylok [Energy Cannons, Photon Cannons]; Opteris [Energy(root),
Fusion Beam, Phasors]; Pollops [MissileTurret, Polaron Cannons] ⚠; Ralyeh [Energy,
MagneticTurrets, HVTurrets]; Remnant [Siphon Beam, EMP Cannons] (researchable-kit
stand-in for secret drain — doubtful, §7); Corsair/Draugar: no ladder (above).
Note: these kits are the *full* signature charged at fighter rung (ladders JSON
receipt); mountable subsets per rung are §4, re-priced in Pass 2.

| Race | Rung hulls (cells) | Bill sequence (fighter→capital) | Marginals |
|---|---|---|---|
| Human (Mil) | Shuttle 12 → Hunter 42 → Gunboat 70 / HeavyGunboat 94 → LightCruiser 310 / LightCarrier 420 → Battleship 780 → Dreadnought 1,378 | 1,400 → 1,400 → 1,880 → 1,880 → 3,080 → 3,080 → 6,580 → 13,080 | 0, 480, 0(branch), 1,200, 0(branch), 3,500, 6,500 |
| Kulrathi (Mil) | Fang 16 → Razor 38 → Talon 130 / Claw 144 → Mauler 320 → Ravager 898 → Yamamoto 1,592 | 400 → 400 → 880 → 880 → 2,080 → 5,580 → 12,080 | 0, 480, 0(branch), 1,200, 3,500, 6,500 |
| Vulfen (Mil) | Type I 12 → Type III 26 → Type V 106 (corvette-role hull on FrigateConstruction) / Type VII 122 (frigate-role, same tech) → Type X 274 → Type XIII 708 → Type XIX 1,196 | 1,830 → 1,830 → 2,310 → 2,310 → 3,510 → 7,010 → 13,510 | 0, 480, 0(branch), 1,200, 3,500, 6,500 |
| Opteris (Mil, Cyb) | Drone 14 → Worker 32 → Soldier 88 → Chitin 370 → Hiver 818 → Queen 1,686 | 1,660 → 1,660 → 2,140 → 3,340 → 6,840 → 13,340 | 0, 480, 1,200, 3,500, 6,500 |
| Cordrazine | Ving 12 → Litving 36 → Metving 84 → Storving 214 → Dodaving 412 → Mordaving 891 | 10,340 → 10,540 → 11,020 → 12,220 → 15,720 → 22,220 | 200, 480, 1,200, 3,500, 6,500 (+10,340 signature committed at fighter ⚠) |
| Draylok | Wisp 12 → Crescent 30 → Scythe 88 → Bird of Prey 388 → Warbird 1,154 → Sentinel 2,534 | 1,840 → 2,040 → 2,520 → 3,720 → 7,220 → 13,720 | 200, 480, 1,200, 3,500, 6,500 |
| Pollops | Thorn 14 → Thicket 22 → Fern 88 → Chrysalis 204 → Corpse Flower 548 → Entangler 1,585 | 6,540 → 6,740 → 7,220 → 8,420 → 11,920 → 18,420 | 200, 480, 1,200, 3,500, 6,500 (+6,540 sig. at fighter ⚠) |
| Ralyeh | Inquisitor 12 → Missionary 18 → Zion 66 → Acolyte 268 → Sceptre 447 → Godcaller 1,182 | 4,560 → 4,760 → 5,240 → 6,440 → 9,940 → 16,440 | 200, 480, 1,200, 3,500, 6,500 |
| Remnant | Xeno Cruiser 368 only (@1,880) | 3,380 (hull+Siphon+EMP) `?` | opening = 1,880 hull reach; signature reach doubtful (§7) |

Reading: the *hull* marginals are identical for every full-line race (200/0, 480,
1,200, 3,500, 6,500) — vanilla hulls are the same purchase order everywhere; what
differs is (a) Militaristic deleting the 200, (b) the signature bill charged on top,
(c) cells per rung (Draylok Sentinel 2,534 vs Cordrazine Mordaving 891 at the same
Titans reach — the widest same-reach spread; Pass 4 helper candidates live there,
not in the hull chain), (d) branch hulls at marginal 0 (Human/Kulrathi/Vulfen
double frigate/cruiser pairs). Dead-end share at this level: signature techs bought
for a rung that cannot mount them ⚠ are the Pass 0-visible "dead" share —
Cordrazine 10,340 of the fighter bill, Pollops 6,540. Pass 2 must not mount Polaron
below store-gate; Pass 4 will re-price with flown designs.

## 3. Cluster pricing per race (the ten labelled clusters)

Entry costs are tech `<Cost>`s (identical for all races); reach differs only by
Militaristic-freebies (§0). Signature-relevant tiers per race (`?` = doubtful):

| Cluster (entry) | Human/Kulrathi/Vulfen/Opteris (Mil) | Cordrazine/Draylok/Pollops/Ralyeh/Remnant (non-Mil) |
|---|---|---|
| shell 50 | Corvettes 0, Frigate 480, Cruisers 1,680, Battleships 5,180, Titans 11,680 | 200 / 680 / 1,880 / 5,380 / 11,880 |
| power 50 (Energy root) | Pulse Capacitors 1,000, FusionReactor 450, ExtremeFusionReactor 1,450, Amplifier 1,150 (Mil) / 1,500 (non-Mil: Fighter Shields 350 in chain), CombatReadiness 200 | same except Amplifier 1,500 |
| beam 160 | LaserBeamTurrets **0**, Energy Cannons **0**, Fusion Beam 460, Phasors 1,660, Photon 1,640, Polaron 5,140, MassivePolaron 10,140 | LaserBeam 160, Energy Cannons 200, Fusion 620, Phasors 1,820, Photon 1,840, Polaron 5,340, MassivePolaron 10,340 |
| kinetic 160 | KineticWeapons **0**, AdvKinetic 400, MagneticArty 530, MagneticTurrets 1,400, Subspace 1,830, HVTurrets 4,400 | 160 / 560 / 690 / 1,560 / 1,990 / 4,560 |
| drain 50 (support row) | Disruptors 440, Siphon 800, Tractor 750, EMP 1,500, MassiveDisruptors 1,440 | Disruptors 640, rest same (+200 where Energy Cannons in chain) |
| defence 210 | ArmorTheory **0**, AdvMaterials 450, EnergyShielding 650 (Shield_1KW), HeavyShields 2,150 (Shield_10KW) | 210 / 660 / 1,000 / 2,500 |
| pd 350/520 | FighterShields **0**, PointDefense 520, AntiFighterSystems 1,420, RapidFirePD 2,470, HeavyPD 2,620 | 350 / 520 / 1,420 / 2,470 / 2,620 (FighterShields not free; PointDefense chain via SpaceWeapons root — same 520) |
| ordnance 50 | SpaceWeapons 0(root chain), MissileTheory 380, OrdnanceDevelopment 500, FleetSupply 500, MissileTurret 1,200, MicroTorpedo 1,240 | same except OrdnanceDevelopment 660 (KineticWeapons 160 in chain) |
| engines 220 | ReactionDrive 220, FigateEngines 360 (era id spelling), CruiserEngines 960, CapitalEngines 2,960 | same |
| relic | found-only (secret techs: RemnantTechs 400, AncientShield 750, etc.) — **not purchasable, never in a bill** | same |

Militaristic races are exactly Human, Kulrathi, Vulfen, Opteris (TraitOptions in
their `Races/*.xml`). No other race has a ship-tech trait gate. Cybernetic (Opteris
only) changes no ship reach (its hidden techs are farming; it *keeps* SolarArrays).

## 4. Signature tier per rung (stock-verified)

Fighter tier (all races, StarshipConstruction hulls, reach 0): Terran Shuttle =
HVVulcanCannon/RocketLauncher (SpaceWeapons/MissileTheory 380); Kulrathi Fang =
HVVulcan; Vulfen Type I = HVVulcan; Cordrazine Ving = BlueLaser1x2 (Energy root);
Draylok Wisp = BlueLaser1x2; Opteris Drone = Beam1x2 (Energy root); Pollops Thorn =
BlueLaser1x2; Ralyeh Inquisitor = Beam1x2; Remnant Xeno Fighter = DarkMatterCannon_1x2
(**secret only** — `Black matter weaponry`, reach None `?`); Draugar fighters =
DarkMatter + rockets (secret `?`).

Mid/big tiers (stock salvage ships are the largest-hull flavour source):
- **Terran**: AdvKineticTurret (400) → MagneticTurret_3x3 (1,400) → HVTurret_3x3 (4,400).
- **Kulrathi**: HVVulcan (SpaceWeapons) → missiles/LRM on Mauler salvage; kinetic line as Terran. Consistent (RACE-SCHEME `keep`).
- **Vulfen**: HVVulcan → MassDriver2x4 (MagneticArtillery 530) → DualMassDriver_2x5 (SubspaceArtillery 1,830) on Type XIII salvage.
- **Cordrazine**: DisruptorTurret3x3 (Disruptors 440 Mil / 640 non-Mil) on Storving → PolaronTurret2x2 (5,340 non-Mil) + PolaronTurret4x4 (MassivePolaronCannons 10,340) on Dodaving. ⚠ M23: Polaron 1,049 power/shot-class — big hulls/store only; fighter/corvette Polaron is a dead mount (Shuttle proof, RACE-SCHEME).
- **Draylok**: LaserTurret/LaserTurretHeavy (Energy Cannons) → PhotonTurret3x3 (Photon Cannons 1,640/1,840) on Bird of Prey.
- **Opteris**: Beam1x2 → FusionTurret2x2 (Fusion Beam) on Chitin Mk2 → PhasorTurret2x2 (Phasors) on Chitin Mk3. Beam-close `AttackRuns` offsets Blind −20% targeting.
- **Pollops**: MissileLauncher1x3 (MissileTheory 380) on Fern → PolaronTurret2x2 + LRMmk1 (MissileTurret 1,200) on Corpse Flower. ⚠ store-gate as Cordrazine.
- **Ralyeh**: Beam1x2 fighter → MagneticTurret_3x3 on Acolyte → HVTurret_3x3 on Sceptre.
- **Remnant**: researchable stand-ins only in bill (Siphon Beam 800 reach, EMP Cannons 1,500); actual stock guns (REDisintegrator, RemnantNuker, DarkMatter, REAegis…) are secret-tech modules — **every Remnant signature tier is `?` for a researching empire** and must stay a bench probe (M22/M25 OPEN), never a priced line rung.
- **Corsairs/Draugar**: stock signatures exist (Corsair capture kit Tractor/Siphon/EMP +
  Clyde-class guns; Draug DarkMatter) but **no reachable hull** — tiers are flight-stock only `?`, not research tiers.

Stance-by-tier: per `ships/RACE-SCHEME.md` (unchanged by this pass; Broadside
0.9×-average-range law and M23 override flavour where they conflict).

## 5. Trait / bonus column (only what changes a `.design`)

Ship-affecting traits present per race (RacialTraits.xml values verified):
Terran — none ship-stat (Militaristic freebies only). Kulrathi — Skilled Engineers
ModHp +0.20, Savage GroundCombat +0.30 (troop only), Naval Tradition ShipCost −0.20.
Vulfen — Haphazard ModHp −0.20, Naval −0.20 cost, Ponderous Dodge −0.25, Eagle Eyed
Targeting +0.20, Dumb Research −0.10 (economy, noted not built). Cordrazine —
Skilled +0.20 HP, Ponderous −0.25 dodge, Timid −30% ground. Draylok — none ship-stat
(Smart +20% research is economy). Opteris — Cybernetic RepairMod +1 (self-repair),
Blind Targeting −0.20, Timid. Pollops — Reflexes Dodge +0.25, Manifest Destiny
PassengerBonus +2 (troop), Timid. Ralyeh — Skilled +0.20 HP, Manifest Destiny +2.
Remnant/Corsairs/Draugar — no trait set (faction content).

`BonusUnlocked Type=` race bonuses on shell techs (raw XML, §8.2): **Cordrazine** —
Mass Reduction −0.03, Fuel Cell Upgrade +0.15, Power Flow Bonus on every shell tech
(+0.07 at Battleships/Titans-era files, +0.10 at Corvettes — per-tech value varies,
read per file in Pass 2); **Pollops** — Fuel Cell Upgrade +0.15, Power Flow Bonus
+0.08 on Corvettes/FrigateConstruction/Cruisers/Battleships/Titans, plus Smart
Missiles flag (no Bonus value, BonusIndex 18074) at Battleships only
(`Battleships.xml:42-53`, `Corvettes.xml:42-48`);
**Ralyeh** — Hull Strengthening +0.20 at Cruisers only (`Cruisers.xml:52`). These are
design inputs (store/flow headroom), not research gates — Pass 2 fits must use them,
Pass 0 only records them. No other race has Type-keyed bonuses.

## 6. Auxiliary reaches (priced on the same walk; §7a–§7e laws apply in Pass 5)

All races share these tech reaches except Militaristic deltas noted (most aux chains
hang off `StarshipConstruction`/`Spaceport` roots, so Mil/non-Mil are identical
unless stated). `?` = doubtful/empty cell named, not filled.

| Auxiliary | Tech (reach Mil / non-Mil) | Hulls per race | §7e / role note |
|---|---|---|---|
| Freighter S | StarshipConstruction 0 — Terran: Misc Hauler* (no Terran-style freighter hulls on disk); other full races own S/M/L hulls (Cordrazine Owl1/2/3, Draylok Tx S/M/Lg, Kulrathi Kuma Sukoshi/Naka/Oki, Opteris Creeper/Crawler/Trawler, Pollops Seeder/Sower/Grower, Ralyeh Vessel S/M/L, Vulfen Type WI/WII/WIII) | ContainerDeck needs LargeFreighters (870) — below that, Basic/Medium/LargeCargoHold only (stock freighters carry holds, no ContainerDeck). Holds >~400 buy nothing (§7a). |
| Freighter M | MediumFreighters 420 / 420 | as above | |
| Freighter L + ContainerDeck | LargeFreighters 870 / 870 (`ContainerDeck` 3×4, cap 35) | as above; no Terran own-name L hull (Misc/CargoLong) | |
| Colony default | Colonization 0 (root) → `ColonyModule` | stock: HaulerSmall/Owl1/Tx Small/Kuma Sukoshi/Type WI/Creeper/Seeder/Vessel S — one per race, present | empire default present for every full race; Corsairs/Draugar/Remnant: **empty `?`** (no colony stock on reachable hulls) |
| Construction default | Logistics 0 (root) → `ConstructionArray` | stock constructor per full race present (Terran Constructor etc.) | same empty cells as colony for Corsair/Draug/Remnant `?` |
| Station S | SmallStations 1,600 / 1,600 (`ResearchArray`=Spaceport 200, `ProcessingUnit`=SmallStations) | own small station 356c every full race (Terran_Station_Small etc.) | cheapest-station-becomes-default law (§7c): one priced default per content (decision 5 `?`) |
| Station line | Battle_Stations 3,600 / 3,600 | own line station 776–1,401c per full race; Corsair Asteroid Base 289c @Corvettes 200/0 `?` (station-role hull on a hull tech — reachable, but is it empire-buildable as a station? doubtful, flag for Pass 5) | |
| Shipyard | Shipyards 600 (all races) → SmallStations; tech unlocks `Misc/Shipyards` hull (301c, IsShipyard=true) — raw XML `Shipyards.xml:25` (era `hulls` field omits no-ShipType entries — C-shipyard, §8.3) | shared/default content, not per-race | `IsShipyard` is a hull property (§7c); one shared shipyard hull for every race. No per-race shipyard hull exists — Pass 5 prices one default per content (decision 5 `?`). |
| Platform | Platform Base 30c @StarshipConstruction 0 (shared) | Platforms/Platform Base | **Meteors A–G: no unlock tech `?`** — reachable platform = Platform Base only mod-wide; meteors are stock/defaults only. |
| Fighter hangar | FighterTheory 960(Mil) / 1,160 → `FighterBay` | any hull ≥ bay share; carrier role >10% area (§7b) | Terran LightCarrier 420c @Cruisers is the stock carrier hull |
| Raider hangar | BattleRaiders 3,210(Mil) / 3,410 → `Raider Bay` (15c) | | |
| Troop hangar | ShipboardAssault 1,100 → `TroopAssaultBay` (+SustainedWarefare 1,850 barracks 6×3) | Pollops/Ralyeh PassengerBonus +2 | PD-gate ladder in tech-clusters.md (650/1,650/3,850) unchanged |
| Supply (§7e slot) | Fleet Supply 500 → `OrdnanceSupplyBay` + `RepairDrone` | **non-salvage support stock in vanilla folders: none for any full race** — 35 stock `Role=support` designs (excl. Prototypes): 32 carry `SalvageUnit` (all full races), 2 are Corsair/Draug fighters on foreign/nounlock hulls (no supply modules), 1 `Remnant/Support Drone` carries `RepairDrone` on nounlock XenoGunship (bench only); `*-Supply` designs (Role=supply) carry `OrdnanceLocker(LockerSmall)` only, no supply bay/drone. | **Empty cell for every full race `?`**: the §7e slot must be *built* (Pass 5), priced here at Fleet Supply 500 (Mil & non-Mil alike; SalvageShips 880/1,080 is the salvage path and never fills the slot). Opteris is not special here — the plan's "Opteris has none" is true but universal in vanilla stock. Remnant Support Drone proves the module-on-support pattern exists in stock but on an unreachable hull `?`. |
| Salvage (not §7e) | SalvageShips 880(Mil) / 1,080 → `SalvageUnit` | stock salvage ships per race (Mk1–Mk3) | salvager ⇒ `support` role derivation but `CanBuildSupportShips` excludes it — price separately, never as the slot |

Decision-5 assumption (`?`): auxiliaries priced per-race above because hulls are
per-race; whether Pass 5 builds one default per class per content or per race is
Danny's decision 5 — Pass 0 does not choose it. Decision-4 assumption (`?`): Remnant
classified `bench` per plan §1; if Danny rules "line", Remnant Pass 0 must be redone
with secret-tech pricing (currently `None` reaches).

## 7. Doubtful / empty cells (named, not filled)

1. Remnant signature tiers + bills — secret modules only; researchable stand-in bill
   3,380 is a placeholder `?`. 8/9 Remnant hulls unreachable.
2. Corsairs combat ceiling — plan's "480 HeavyFrigate" corrected: HeavyFrigate/
   CorsairFlagShip/CorsairStation have no unlock tech; reachable Corsair content =
   Asteroid Base station @Corvettes only. Stock designs on Misc/speeder + Terran/
   Kulrathi hulls are foreign-hull stock `?`.
3. Draugar — 0 reachable hulls; DarkMatterCannon_1x2 reach None (secret
   `Black matter weaponry`); spawn/event grant unproven `?`. Classification
   out-vs-short needs Danny's ruling if Draugar flights are wanted (stock-only).
4. Revoran — race file exists, zero content. Out until hulls exist.
5. Shipyard cell — **resolved**: `Misc/Shipyards` unlocks at Shipyards (600)
   (`Shipyards.xml:25`); era JSON omits it (no `<ShipType>`). Platform Base
   (30c) unlocks at StarshipConstruction (`StarshipConstruction.xml:144`);
   Meteors A–G stay nounlock/empty `?` (defaults may grant them, tech XML does not).
6. §7e support stock — empty for every race (all stock support = salvage or cargo);
   Pass 5 builds it at Fleet Supply 500. (Plan singled out Opteris; stock parse
   shows the gap is universal.)
7. Human Fusion Beam reach 460 (Mil) / 620 (non-Mil) — **resolved in Review §8.4**
   (closure {Energy, LaserBeamTurrets, Fusion Beam}; LaserBeamTurrets free for
   Militaristic) — no longer `?`.
8. Cordrazine/Pollops fighter bills include unaffordable-yet signature techs
   (store-gate ⚠) — Pass 2 must re-price per-rung mountable subsets; Pass 0 bill is
   a line-commitment number, not a mountable number.
9. Same-reach cell spreads (Draylok Sentinel 2,534c vs Cordrazine Mordaving 891c at
   Titans) are hull-file facts; whether they need Pass 4 helpers is unpriced until
   Pass 3 flights — do not pre-judge.

## 8. Review sub-step (inside Pass 0 — run 2026-12-11 before Pass 1)

### 8.1 Reach reproduction
Recomputed per-race reaches from raw XML (closure over `<LeadsTo>`, roots/freebies 0,
secret/hidden → None) and diffed against `era-human.json:reach` for Human:
**190/190 exact, 0 mismatches.** Non-Militaristic deltas are exactly the freebie
techs in each chain (e.g. Photon Cannons 1,640→1,840 = +200 Energy Cannons;
Polaron 5,140→5,340; shell +200 at every rung). No other race-specific reach
differences exist (verified: only Militaristic/Cybernetic gates touch ship techs).

### 8.2 Hand re-price (2 rungs/race, from raw XML `<Cost>`+leads, independent of script)
Shell chain hand-summed from XML: StarshipConstruction 50(root→0) + Corvettes 200 +
FrigateConstruction 480 + Cruisers 1,200 + Battleships 3,500 + Titans 6,500 =
0/200/680/1,880/5,380/11,880 (non-Mil) and 0/0/480/1,680/5,180/11,680 (Mil).
Signature samples hand-summed: Photon Cannons chain Energy50(root0)+Energy Cannons
200+Disruptors 440+Photon Cannons 1,200 = 1,640 Mil / 1,840 non-Mil ✓ matches table.
Polaron Cannons = Photon chain + Polaron 3,500 = 5,140 / 5,340 ✓. MassivePolaron =
+5,000 = 10,140 / 10,340 ✓. Fusion Beam resolved in §8.4 (closure
{Energy, LaserBeamTurrets, Fusion Beam 460}: Mil 460 because LaserBeamTurrets is
Militaristic-free; non-Mil 620 = 160+460) ✓.
HVTurrets: MagneticTurrets 1,000 ← AdvKinetic 400 ← KineticWeapons 160(free Mil) +
MagneticArtillery branch… Human reach 4,400 = 400+1,000+3,000 ✓.
Every race's cheap sample = fighter/corvette rung (hull reach 0/200/0) and ceiling
sample = Titans rung (11,680/11,880 hull reach) — both re-derived above from the
same XML chain; per-race signature samples: Cordrazine ceiling MassivePolaron
10,340 ✓ (table), Pollops LRMmk1 = MissileTurret chain 380+820 = 1,200 ✓,
Opteris Phasors = Fusion Beam 460+Phasors 1,200 = 1,660 ✓, Vulfen Subspace =
530+1,300 = 1,830 ✓. **No table cell changed by hand-pricing except the §8.4
resolution (Fusion Beam parent corrected from assumed Energy Cannons to
LaserBeamTurrets) and the C-plan corrections in §8.3.**

### 8.3 Corrections to plan/prior readings (logged, table already reflects them)
- C-plan1: Corsairs ceiling is *not* "480 HeavyFrigate" — no Corsair combat hull
  unlocks at any tech; ceiling = Corvettes (Asteroid Base station). HeavyFrigate/
  CorsairFlagShip/CorsairStation are dead-by-research (flyable stock only).
- C-plan2: Revoran *has* a race file; it has no hulls/designs. Out either way.
- C-plan3: "Opteris has no §7e support" understates it — *no* full race has
  non-salvage support stock (35 stock support designs: 32 salvage, 2 Corsair/Draug
  fighters, 1 Remnant Support Drone with RepairDrone on unreachable XenoGunship;
  all `*-Supply` = OrdnanceLocker only).
- C-tool: `erapool.py`/`techline.py` are Human-only; per-race reaches here are
  recomputed, not read from `era-human.json` (which would have silently given every
  race Militaristic-free Corvettes at 0).
- C-hull: 28 hulls unreachable by research (§1) incl. spaced duplicates
  `Terran/Heavy Gunboat`/`Light Carrier`/`Caravan` (no-space copies unlock;
  duplicates dead).
- C-shipyard: era `techs[].hulls` omits `Misc/Shipyards` (no `<ShipType>` in
  `Shipyards.xml:25`) — raw XML unlocks it at Shipyards 600. §6 corrected;
  platform cell (Platform Base, Meteors) stays nounlock/empty.

### 8.4 Hand-check discrepancy resolved
- C1 (Fusion Beam): initial hand-sum assumed parent Energy Cannons (660 ≠ table 620
  non-Mil). Re-walk of era `leads` + raw XML (`LaserBeamTurrets.xml:11` lists
  Fusion Beam as a lead): closure(Fusion Beam) = {Energy(root), LaserBeamTurrets,
  Fusion Beam}. Mil: LaserBeamTurrets free → 460. Non-Mil: 160+460 = 620. Table
  values stand; the assumed parent was wrong, not the formula. *Residual `?`:
  none — formula reproduced shipped Human reach 460/620 exactly (190/190).*

### 8.5 One rung flown-for-real (§10b step 4 — gate check, not a duel)
Harness reachable: `_runner run.sh check` (NOBUILD=1) judged two shipped vanilla
rung designs in `Prototypes/`:
- `LLM KIN R6 Cruiser` (Terran/LightCruiser @Cruisers 1,680): completion 87,
  power coverage 865% OK, REACH close 11.8 s (in-range), worst issue Major
  (SlowWarp only). No Critical.
- `LLM Support Frigate L1` (Terran/HeavyGunboat @FrigateConstruction 480,
  role=support): completion 100, coverage 170% OK, REACH gap 0, worst Major
  (SlowWarp). No Critical.
Both emit `CHECK-ERR … TotalHangarArea MissingFieldException` (SecondaryCarrier/
DedicatedCarrier probes) — harness/reflection drift on the fire tree's dirty
checkout, **not** a design verdict; logged, not counted. A duel flight was **not**
run in this pass (Pass 0 is no-flights by plan; the gate check is the §10b
"fly one rung for real" evidence that table rungs correspond to judgeable designs).
Pass 3 owns duel evidence.

### 8.6 Verdict
Table reproduces shipped Human reaches exactly; per-race deltas are Militaristic-
only and hand-verified at signature ceilings. Doubtful cells (§7) stay doubtful.
Pass 0 exit criteria met for vanilla *except* decisions 4/5 (Remnant bench/line,
aux scope) which are Danny's — tables carry both readings flagged, neither chosen
silently. Ready for Pass 1 (skeleton audit) on Danny's go; Pass 2 builds must
re-price mountable subsets per rung (⚠ store-gate) and must not quote Pass 0 bills
as mountable bills.

## Sources (file:line-ish anchors)
- Tech costs/leads/unlocks: `game/Content/Technology/**/*.xml` (e.g.
  `Ship construction/Corvettes.xml` hulls+Militaristic UAGS, `FrigateConstruction.xml`
  Bridge + Cordrazine/Pollops bonuses, `Cruisers.xml` Ralyeh bonus).
- Races/traits: `game/Content/Races/*.xml` TraitOptions; `RacialTraits/RacialTraits.xml`
  (ModHp/Targeting/Dodge/Repair/Cybernetic/ShipCost/Ground/Passenger values §5).
- Hulls/cells: `era-human.json:hulls` (from `game/Content/Hulls/**`), cross-checked
  `combat-data/catalog.txt` HULL rows (125 hulls).
- Modules/techs: `era-human.json:module_layer` + `techs` (Human inventory; reaches
  recomputed per race, §0/§8.1).
- Stock signatures: parsed `game/Content/ShipDesigns/<Human|Kulrathi|Vulfar|Cordazine|
  Draylock|Opteris|Pollops|Ralyeh|Remnant|Corsair|Draug|Mandatory|Shared>/*.design`
  (Hull= + ModuleUIDs= counts); scheme cross-check `ships/RACE-SCHEME.md`.
- Clusters/laws: `skill/references/meta/tech-clusters.md`, plan §7 (§7a–§7e).
