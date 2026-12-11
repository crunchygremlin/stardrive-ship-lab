# The support slot (§7e) - the picker counts hulls, not production

kind: body
topic: support slot picker
scope: general
source: extracted verbatim from `../../SKILL.md` on 2026-12-10 (slim-pass); `SKILL.md` is the router and keeps a stub here. Edit this file, not a copy in SKILL.md.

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
