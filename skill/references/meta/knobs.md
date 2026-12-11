# Knobs - every dial you can set, and the instrument that reads it back

kind: metadata
topic: knobs
scope: general (vanilla mechanisms; a mod adds its own dials in its resource directory)
source: extracted verbatim from `../../SKILL.md` on 2026-12-10 (slim-pass); `SKILL.md` is the router and keeps a stub here. Edit this file, not a copy in SKILL.md.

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
