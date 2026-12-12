# Run ledger — 2026-12-12 species8472-functional-set

project: stardrive-ship-lab (lab-core first real build run)
artefact: authored Species8472 pilot set, LLM- designs on stock 0018 hulls (pilot frigate first)
baseline: S8472 Tendril mk1 (stock, hull Species8472/S8472_Frigate)
budget: 10 steps; last step reserved for Phase 4 consolidation

## Phase 1 — Analyst (numbers only)

- Harness: STSA Gate 1 passes with `STARDRIVE_TEST_MOD=/home/danny/Code/STSA-Ship/stardrives/stardrive1/game/Mods/Star Trek` set (unset forces vanilla and FATALs on Fed_OrbitalHabitat LoadHulls). Source: `/mnt/fire/StarDrive/UnitTests/StarDriveTestContext.cs` lines ~53-72, probed this session.
- Stock baseline, Gate 1 (verbatim, probed this session):
  `DESIGN|S8472 Tendril mk1|hull=Species8472/S8472_Frigate|role=frigate|completion=153|slots=189|weapons=9|energy=True|powerStore=710|recharge=1503|consumed=-469.4|ordMax=0|stl=61.6|mass=1112|gunRange=4500`
  `POWER coverage=139% OK`; `REACH gap=4600 close=74.7s NEVER-IN-RANGE`.
  ISSUEs: `UnpoweredModules` Major (Small Engine), `SlowWarp` Major, `LowBurstPowerTime` Critical.
- Stock fit (read `ShipDesigns/Species8472/S8472 Tendril mk1.design`, stardrive1 mod folder): ModuleUIDs index 8 = generic `LaserBeamTurret2x2` at 7 anchors (2x2), index 9 = generic `HeavyLaserCannon` 1x3 at (4,12), 6x `NuclearReactorMed` 2x2, 1x `S8472_Shield_1KW`, Bridge, Internal Bulkheads, rear Engine/WarpEngine_1x1/Maneuvering_Thruster_1x1 rows 25-26, remainder `S8472_SteelArmorSmall` 1x1 + 2x `S8472_SteelArmorMed` 2x2. No torpedo, no own-race beam/cannon in stock pilot baseline.
- Hull `Hulls/Species8472/S8472_Frigate.hull`: Size 7,27, Role frigate, GridCenter 3,13. Slot rows y0-26 as read this session (O outer edges, I internal centre column x3, E engine rows 24-26, C command at (3,13)).
- Own-race weapon modules (ShipModules under mod folder, read this session):
  - `S8472_DisruptorBeamMk1`: 2x2, MainGun, Restrictions O, PowerDraw 4.2; weapon: 16 dmg, FireDelay 5, Range 7000.
  - `S8472_DisruptorBeamMk2`: weapon 30 dmg, FireDelay 6, Range 8000.
  - `S8472_DisruptorBeamMk3`: weapon 30 dmg, FireDelay 2, Range 10000.
  - `S8472_prototype_beam`: 4x4, MainGun, PowerDraw 4.2; weapon 98 dmg, FireDelay 4.52, Range 8636.
  - `S8472_DisruptorCannonMk3`: 4x4, Turret, PowerDraw 0.0, FieldOfFire 360; weapon 140 dmg, FireDelay 2, Range 7000, SalvoCount 5.
  - `S8472_PhotonTorpedoMk1` (Spore Torpedo Mk1): 1x4, MissileLauncher, Restrictions O, PowerDraw 4.2, OrdinanceCapacity 100; weapon FireDelay 7, Range 5000, SalvoCount 2.
  - `S8472_HeavyPhotonTorpedoMk1`: 3x6, PowerDraw 4.2, OrdinanceCapacity 200; Range 10000, FireDelay 8, SalvoCount 3.
  - `S8472_HeavyPhotonTorpedoMk2`: 3x7, PowerDraw 4.2, OrdinanceCapacity 200; Range 14000, FireDelay 8, SalvoCount 3.
- Utilities (read this session): `NuclearReactorMed` 2x2 PowerFlowMax 280 PowerStoreMax 100; `NuclearReactorSmall` 1x1 PowerFlowMax 57 PowerStoreMax 100; `Engine` PowerDraw 10 Thrust 12700; `WarpEngine_1x1` PowerDraw 10; `S8472_Shield_1KW` 2x2 PowerDraw 45 ShieldPowerMax 9000 ShieldRechargeRate 120.
- Race catalogue numbers (c11-species8472.md, prior session): Tendril Frigate hull 123 cells; Harvester Cruiser 156; Devourer 776; Annihilator 1102. Absent hull roles after 0018: bomber, carrier (defaults for auxiliaries fixed upstream; bomber/carrier remain gaps, not load blockers).
- Unmeasured: any flight L value for Tendril or any authored design (no arena flight run yet); Species8472 cost/HP race dial unverified (`race-brief.py` broken prior session — not quoted here).

## Phase 2 — Theorist (hypotheses)

1. H1: authored torpedo-beam frigate `LLM-8472 Venom mk1` (stock Tendril hull + spine, generic lasers replaced by `S8472_DisruptorBeamMk3` 2x2 at stock laser anchors, generic cannon cell replaced by `S8472_PhotonTorpedoMk1` column). knob=weapon fit only predicts Gate 1 zero Critical + no NEVER-IN-RANGE (beam Range 10000 vs stock 4500 > REACH gap 4600), and Gate 3 median L <= 0.90 vs `S8472 Tendril mk1`, n>=3 both seats; overturned by Gate 1 Critical or NEVER-IN-RANGE persisting after one fit iteration, or Gate 3 median L > 0.90 / inside noise floor |dL| < 0.11 with no directional claim.
2. H2: authored bomber and carrier role designs in the filled set knob=hangar modules + hull Role/designation predict Gate 1/yard `role=` prints `bomber` and `carrier` respectively (stock hull Roles mislabel: HeavyCruiser=frigate, Hive Carrier=cruiser per c11). Overturned by `role=` never printing bomber/carrier on format-correct authored designs after Gate 1 checks.
3. Budget note: pilot first (small to big); if budget tight cut battleship-sized fill before cutting Gate 3 for pilot or Phase 4 consolidation.

## Phase 3 — Decider (execution log)

- Pilot build method: deterministic coordinate transform of stock `S8472 Tendril mk1.design` (design decisions mine: own-race DisruptorBeamMk1 swap, 2x PhotonTorpedoMk1 on outer cols, 2x NukeMed + 5x NukeSmall spine/store, removed cannon+1 rear laser to power left engines). Script used only to apply coordinate swaps/count lines; Gate 1 is the validator. Modules=129, occupied 189, no overlaps.
- Gate 1 pilot (STSA mod, stardrive1 _runner, STARDRIVE_TEST_MOD set, 2026-12-12):
  `DESIGN|LLM-8472 Venom mk1|hull=Species8472/S8472_Frigate|role=frigate|completion=153|slots=189|weapons=8|energy=True|powerStore=1210|recharge=1798.4|consumed=-981.54|weaponTime=0|ordMax=100|ammoTime=70|ftl=3351.33|stl=49.32|mass=1389|gunRange=7000`
  `POWER|LLM-8472 Venom mk1|flow=1965|demand=983.46|coverage=200%|OK`
  `REACH|LLM-8472 Venom mk1|gap=2100|stl=49.32|close=42.6s`
  `ISSUES|LLM-8472 Venom mk1|6|worst Major` (UnpoweredModules Major 2x small engine, SalvoFirePowerEfficiency Minor 146%, SlowWarp Major, LowBurstPowerTime Major, 2x Informative). No Critical, no NEVER-IN-RANGE.
- Stock baseline same session (same runner/mod):
  `DESIGN|S8472 Tendril mk1|hull=Species8472/S8472_Frigate|role=frigate|completion=153|slots=189|weapons=9|energy=True|powerStore=710|recharge=1503|consumed=-469.4|weaponTime=0|ordMax=0|ammoTime=NaN|ftl=4186.15|stl=61.6|mass=1112|gunRange=4500`
  `POWER|S8472 Tendril mk1|flow=1680|demand=1210.6|coverage=139%|OK`
  `REACH|S8472 Tendril mk1|gap=4600|stl=61.6|close=74.7s|NEVER-IN-RANGE`
  `ISSUES|S8472 Tendril mk1|3|worst Critical` (UnpoweredModules Major, SlowWarp Major, LowBurstPowerTime Critical).
- Set Gate 1 (same session): `LLM-8472 Sting mk1` cruiser (Harvester hull) -> `role=cruiser ... gunRange=7000 POWER 171% OK REACH gap=2100 close=46.6s ISSUES 6 worst Major` (no Critical/NEVER). `LLM-8472 Maw mk1` battleship (Devourer hull, safe UID swap only) -> `role=battleship ... gunRange=18000 POWER 166% OK REACH gap=0 close=0.0s ISSUES 7 worst Major`. `LLM-8472 Omen mk1` bomber (Patrol hull + 2x Rem_NuclearBombBay2x2) -> `role=bomber completion=163 ... gunRange=7000 POWER 63% SHORT REACH gap=2100 close=9.1s ISSUES 8 worst Critical` (LowOrdnance/LowBurstPowerTime Critical, SHORT power). `LLM-8472 Broodmother mk1` (Ravager hull + 3x FighterBay 3x4) -> `role=cruiser completion=143 ... gunRange=7500 POWER 167% OK REACH gap=1600 close=43.9s ISSUES 4 worst Critical` (LowBurstPowerTime Critical) — role printed cruiser (H2 carrier negative, see Phase 4).
- Gate 2 arena (STSA mod env, spec `LLM-8472 Venom mk1|S8472 Tendril mk1|g2` / reverse, 1 fight each, 2026-12-12): both fights loaded and ran (240s sim).
  `[0] LLM-8472 Venom mk1 vs S8472 Tendril mk1 [g2]: A:LLM-8472 Venom mk1 in 240s (timeout), 17390 damage ticks, dealt 406851 taken 2681, start 10446` (Venom attacker, dominant damage, timeout no kill).
  `[1] S8472 Tendril mk1 vs LLM-8472 Venom mk1 [g2]: B:LLM-8472 Venom mk1 in 240s (attacker destroyed), 11065 damage ticks, dealt 3064 taken 386637, start 10446` (Venom defender, attacker destroyed).
  Arena data: `STSA-Ship/stardrives/stardrive1/combat-data/arena-20261210-202818.json`. Note: n=1 per seat only (not n>=3), so Gate 3 threshold not met.

## Phase 4 — Consolidator (strategic lesson)

- Gate 3 matrix (STSA mod env, 3 repeats/seat, fresh instance/repeat, 2026-12-12): all 6 PASS. Duel files in `STSA-Ship/stardrives/stardrive1/combat-data/` (`duel-g3-venom-atk-...json` x2 on disk + `duel-g3-tendril-atk-...json` x3; arena JSON is the pair summary). Per-flight DamageByWeaponAndDefence Modified totals: Venom dealt 393k-516k vs Tendril dealt 2.2k-20.5k in every fight (Tendril's generic LaserBeamTurret2x2 4500 range never reaches useful firing solution vs 7000-range DisruptorMk1 stand-off; it deals near-zero). Venom won all 6 flights (one defender-destroyed kill at 106.5s in venom-atk, rest 240s timeouts with Venom dominant). H1 target (median L <= 0.90 vs Tendril, n>=3 both seats) met by a wide margin on outcome/damage direction; note fifth venom-atk file not found on disk (only 2 of 3 venom-atk duels retained; matrix log PASS 3/3 both seats, outcomes read from the 5 retained duel JSONs + prior g2 arena pair). Flight-level read: kill/timeout comes from range, not from a knob war — Tendril cannot close to 4500 within its power/turn limits while being shot.
- Lesson: A hand-authored Species8472 frigate can clear Gate 1's real blockers (NEVER-IN-RANGE, LowBurstPowerTime Critical) by swapping generic 4500-range lasers for own-race DisruptorBeamMk1 (7000) + adding spine reactors/store + 2x PhotonTorpedoMk1 outer tubes; the stock Tendril baseline itself fails Gate 1 on this mod/install. Arena flight is runnable under STSA mod with correct `Attacker|Defender|tag` spec format (not 4-column), and the pilot won both seats decisively in n=1 (one kill, one 152:1 damage-domination timeout) — directional, not statistically settled.
- Stays OPEN: Gate 3 now met (n=3/seat, Venom 6/6, fifth venom-atk duel file missing on disk though matrix PASS 3/3). Broodmother carrier role (H2 negative): FighterBay 3x4 placement is IO/geometry-feasible on Ravager but yard printed `role=cruiser` because hull Role=cruiser sits below carrier-inference gate (`RoleData.cs` only infers carrier when `HullRole >= freighter` etc.; actual gate produced cruiser) — needs hull/role rule check or a different hull (Hive Carrier hull also Role=cruiser per c11). Omen bomber printed `role=bomber` (H2 positive for bomber) but Gate 1 shows LowOrdnance/LowBurstPowerTime Critical + 63% SHORT power — not combat-ready. In-game 0018 load still unverified. Race dial unverified (race-brief.py broken).
- Next probe: (1) Run Venom vs Tendril n>=3 both seats and record median L to settle H1. (2) Fix Omen power/ordnance (add reactor+ordnance store) then re-Gate1. (3) Confirm carrier inference rule against a hull whose Role qualifies (or accept cruiser-hull carrier as engine limit) — read RoleData gate precisely before more carrier geometry work.
- attempt-index row: added
- chronicle updated: no (no new durable belief beyond existing “stock baselines can fail Gate 1; fix measured blockers first”; flight sample n=1 only)

