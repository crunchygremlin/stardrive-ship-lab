# Fleet lab — the knobs that decide a fleet fight

Same instrument as `baseline-v2`: the planet harness, the 4-ship reference group, the
`control` defender pool, 120 s (some rungs 180 s), seed 12345 unless a row says otherwise.
One knob per rung, one line per spec file, one flight per process. Nothing here sets `orders=`.

    ./run.sh                       # every rung, seed 12345
    DURATION=180 RUNGS=comp_lc ./run.sh
    SEEDS='777 9' RUNGS='st_artillery' ./run.sh
    python3 score.py               # one row per flight

`score.py` reads only the per-flight JSON: `refSurvived` (last tick an attacker was alive),
`firstLost` (first *sent* attacker down), `peakAtk` (most attacker ships at once = sent +
launched hangar ships), `ordFloor` (lowest ordnance fraction per design), and the defender
fleet's own sample timeline (`defendersEnd/Start`, `defLost`, hp, and `stanceMix`/`stanceEnd`:
the stance each fleet ship actually flies at the first and last sample). A rung may set its own length
(`seconds=`) and put the attackers into a player fleet (`fleet=clear|glass|assault`).
`designstance=` writes the stance into the defenders' *designs* before their hulls exist; see the
design-stance section below for what the fleet does with it.

## The mechanics, from the source

**A stance is two numbers and a movement tactic**, not a damage modifier.

- `Ship.CalcDesiredDesiredCombatRange` (`Ship_Game/Ships/Ship.cs:1137`) sets the range the ship
  tries to hold: `GuardMode` 0.9x max weapons range, `HoldPosition` max, `ShortRange` 0.9x
  **min** range, `Artillery` 0.9x max, and the default arm — which is where `AttackRuns`,
  `AssaultShip`, `BroadsideLeft/Right` and `OrbitLeft/Right` land — **0.9x average** range.
  So the broadside and orbit stances close to average range even though the enum comment says
  "at max weapons range": they are not in the switch.
- `ShipAI.GetEnterCombatRangeFromCombatState` (`ShipAI.Combat.cs:835`) is the range at which a
  ship joins a fight nobody ordered it into: sensor range for every stance except `GuardMode`
  and `HoldPosition`, which use their short ranges. A ship in one of those two will sit while
  a fleet dies in front of it.
- A player ship on `HoldPosition` never enters combat from an `Aggressive` move order
  (`ShipAI.Combat.cs:811`); the AI's own ships are converted out of `HoldPosition` the moment
  they are in combat.
- `CombatAI` (`AI/ShipAI/CombatAI.cs:44`) maps the stance to a movement plan: Artillery kites,
  Broadsides orbit one side, OrbitLeft/Right orbit, AttackRuns loops in and out, HoldPosition
  does not move, Evade flees. `GuardMode`, `AssaultShip` and `ShortRange` all run the Artillery
  plan — the difference is only the range above.

**A carrier is a timed factory, not a gun.**

- `CarrierBays.DefaultHangarRange = 7500` (`Ships/CarrierBays.cs:41`). A design whose role is
  `carrier` or `support`, or that has no weapons, launches out to **sensor range** instead
  (`IsPrimaryCarrierRoleForLaunchRange`, `:45`), unless its stance is `ShortRange` or
  `AttackRuns` — those two force weapons range (`IsInHangarLaunchRange`, `:779`).
- Bays: `FighterBay` = one ship, 120 s respawn, max hull size 34, roles fighter/corvette.
  `Raider Bay` = 80 s, max size 106, roles frigate/corvette/fighter. A destroyed hangar ship is
  a cooldown, not a loss, so a carrier's damage is `bays x wing dps / cooldown` — it scales with
  **fight length**, and a 2-minute fight buys each bay about one ship.
- Fighters inherit the carrier's sensor and enter-combat range (`ShipAI.Combat.cs:835-842`); a
  fighter whose carrier dies scuttles itself after 60 s (`CarrierBays.ScuttleHangarShips`).

**Support is two separate things, and only one of them works under fire.**

- Repair: `Ship.CanRepair` is false while in combat and for 5 s after the last hit
  (`Ships/Ship_Repair.cs:25-33`); the repair drone heals only hulls under 90 % and only within
  20 000 m (`Ships/ShipResupply.cs:23-25`). In a continuous fight a repair drone does nothing.
- Ordnance: `OrdnanceSupplyBay` launches one shuttle per 60 s carrying **50 ordnance**, to a
  ship under 10 % ordnance in combat (35 % out of combat) — `ShipResupply.cs:14`.
  `OrdnanceSupplyBay.xml`, `hangerTimerConstant 60`. This is the part that pays in a fight.

**Fleet slots carry target weights, and the tactic buttons are mostly inert.**

- Each slot has `DefenderWeight`, `DPSWeight`, `SizeWeight`, `AssistWeight`, `VultureWeight`,
  `ArmoredWeight`, `AttackShieldedWeight`, all defaulting to 0.5, plus `OrdersRadius` 500 000
  (`FleetDesign.cs:21-29`). They decide *which enemy* a ship goes for.
- `Fleet.OffensiveTactic` / `DefensiveTactic` only rewrite a weight that is still exactly 0.5
  (`Fleets/FleetTactics/CombatPreferences.ChangeNodeWeight`). A requisitioned AI fleet has
  already had its own tactics written at formation (`Fleet.SetAIDefaultTactics`), so by the time
  a player would press the button there is nothing left at 0.5 — see the measured proof below.
- Flanks are assigned once, at arrange time (`Fleet.SortIntoFlanks`): non-warships and carriers
  to the **Rear**, tanks (`ArmorMax + ShieldMax >= average`) to the **Screen**, the command ship
  and long-reach ships (`WeaponsMaxRange >= average`) to the **Center**, the rest alternate
  **Left/Right**. So "carrier in the rear, tanks in front, reach in the middle" is the game's
  own default, not a tactic to set.
- Rear is every non-warship (`SortIntoFlanks`, `Fleets/Fleet.cs:397`), and **an AI fleet rewrites
the stance of its screen and its centre** at arrange: `SetAIDefaultTactics` (`:591`) gives a screen
ship `Artillery` if it is at least as fast as the fleet average and `ShortRange` if it is slower,
and gives every centre ship `Artillery`. Left, right and rear are left alone, so they keep the
stance their **design** was built with. Any later `ClearOrders` (`:2230`) puts the design stance back
on *every* ship: an AI fleet's slots are never `StanceChosen`, so a cleared order is a full reset to
the design field. A design stance is therefore live in a player's fleet, live on an AI fleet's
flanks, and overwritten on its tanks and its long-reach ships for as long as the fleet keeps its
orders.
- The design stance is a build-time field (`ShipDesign.DefaultCombatState`, written by the design
screen's stance buttons, `DesignStanceButtons.cs:21`) and reaches the AI at spawn
(`Ship_Initialize.cs:620`). A yard cannot change it later; an empire builds the design it drew.

## Measured

Attacker group = the 4 reference ships unless the rung says otherwise; the defender pool is
`control`'s (2 KIN, 2 Hellstorm, 2 LRM, of which the fleet takes 4).

### Stance — same ships, same defenders, three seeds

| stance | alive (seeds 9 / 777 / 12345) | mean | first sent death | defenders lost |
|---|---|---|---|---|
| *(design default)* | 2 / 3 / 2 | 2.33 | 12 / 40 / 8 s | 0 |
| `Artillery` | 3 / 2 / 3 | 2.67 | 8 / 8 / 4 s | 1 / 0 / 1 |
| `ShortRange` | 4 / 2 / 2 | 2.67 | 0 / 8 / 4 s | 1 / 0 / 0 |
| `AttackRuns` | 2 / 2 / 2 | **2.00** | 4 / 4 / 10 s | 1 / 0 / 0 |
| `BroadsideLeft` | 3 / 2 / 2 | 2.33 | 37 / 9 / 4 s | 0 |
| `OrbitLeft` | 4 / 2 / 2 | 2.67 | 0 / 9 / 4 s | 0 |
| `GuardMode` | 3 / 2 / 3 | 2.67 | 8 / 8 / 8 s | 0 / 1 / 1 |
| `HoldPosition` | 3 / 2 / 2 | 2.33 | 41 / 8 / 8 s | 0 |
| `Evade` | 3 / 3 / 3 | **3.00** | 38 / 37 / 39 s | 0 |

`AttackRuns` is the only stance that never reached 3/4 on any seed, and it lost its first ship
earlier than the default. `Evade` is the only stance that is stable across seeds — and it killed
no defenders at all: it survives by never being there. The spread inside one stance (2 to 4 of 4)
is as large as the spread between stances, so **stance is a small knob** at this scale; picking
one is worth less than one more hull.

### Fleet stance and tactic — the defenders' own knobs

| rung | attackers alive | first sent death | defenders end | lost |
|---|---|---|---|---|
| `screen` (6-ship pool with 2 PD) | 3/4 | 91 / 108 s | 4/4, 3/4 | 0 / 1 |
| `screen_off` (`tactic=offensive`) | identical | identical | identical | identical |
| `screen_def` (`tactic=defensive`) | identical | identical | identical | identical |
| `screen_short` (`fleetstance=ShortRange`) | 3/4 | 53 s | 2/4 | 2 |
| `screen_hold` (`fleetstance=HoldPosition`) | 3/4 | 50 s | 4/4 (hp 3.85) | 0 |

The tactic buttons are a **provable no-op here**: the fleet samples show the same weights on the
same slots with `tactic=offensive`, `tactic=defensive` and no tactic (`vult=1,dps=0.5,size=0` on
an Intcept PD slot before any button was pressed), and the three flights are byte-identical in
every result field. Clamping the whole fleet to `ShortRange` made the defender close and lose two
of four ships; `HoldPosition` cost it nothing and let the attackers come to it.

### Design stance in an AI fleet — the fleet restances most of it away (2026-12-03)

`designstance=` writes `ShipDesign.DefaultCombatState` on the defenders' designs before their hulls
exist, which is what a yard building the design with that stance produces; `fleetstance=` is the
same stance forced past the AI's own write. One AI fleet (2 KIN, 2 Hellstorm, 2 Broadside, 2
Intcept, a Light Carrier and a Kwark support, of which the requisition takes 8), one 12-ship
attacker group (15 438), 180 s, seeds 12345 / 777 / 4242. "Flankers lost" is the two Intcept PD
that landed in left and right, over six ships.

| design stance | AI fleet kept (of 8) | flankers lost (of 6) | attackers killed (of 12) | fleet hp |
|---|---|---|---|---|
| the shipped mix (carrier/support Arty, Hellstorm+Intcept Runs, Broadside Broadsides) | 6, 6, 7 | 2 | 5, 6, 3 | 5.60 |
| `Artillery` | 5, 7, 7 | 2 | 3, 6, 2 | 5.97 |
| **`ShortRange`** | **7, 7, 7** | **0** | 5, 8, 5 | **6.25** |
| `OrbitLeft` | 6, 5, 7 | 3 | 4, 4, 5 | 5.46 |
| `AttackRuns` | 6, 6, 7 | 2 | 3, 5, 4 | 5.50 |
| `GuardMode` | 6, 5, 5 | 5 | 5, 5, 5 | 5.20 |
| `Evade` | 6, 5, 5 | 4 | 2, 3, 6 | 5.23 |
| control `fleetstance=Artillery` (all 8) | 7, 7, 6 | 1 | 6, 3, 4 | 6.09 |
| control `fleetstance=ShortRange` (all 8) | 5, 6, 7 | 3 | 5, 6, 7 | 5.64 |

- **The design stance reaches 4 of the 8 ships, and the fleet sample says so.** With `designstance=`
on the whole pool the formation reads `center:Artillery=2, screen:Artillery=2, left:ShortRange=1,
right:ShortRange=1, rear:ShortRange=2` - the two Broadsides (design `BroadsideLeft`) and the two
Hellstorms (design `AttackRuns`) fly the fleet's `Artillery` from the first tick to the 180th, on all
three seeds, and never once take the stance the design was built with. Only left, right and the
carrier/support rear keep it. So a stance on a tank or a long-reach design is dead weight in an AI
fleet; the fleet's own write wins for the whole fight unless the fleet clears its orders.
- **What decides whether the flankers live is the stance they kept.** `ShortRange` lost none of the
six flank-ship flights; `Artillery` and `AttackRuns` lost 2, `OrbitLeft` 3, `Evade` 4, `GuardMode` 5.
The samples show why: on `AttackRuns` the two Intcept orbit out to 24 km and one is caught alone
(dead at 81 and 72 s); on `ShortRange` both hold at 9-11 km with the fleet and keep firing
(`tgt=LLM KIN R6 Dual` at 150 s, hp 0.61 and 0.79 at 180 s); on `Evade` one dies at 19-26 s and the
other parks at 30.1 km on `AwaitingOrders` with a target and never fires again.
- **The screen tank dies in 27 of 27 mixed-fleet flights, by 12-42 s, whatever stance any design
flies.** It is a Hellstorm in the screen, the front row, and the fleet restances it to `Artillery`
anyway. Nothing in this table changes that; the arm differences are all in the other four ships.
- **Forcing the winning stance past the fleet's own write is worse than leaving the fleet alone.**
`dsf_short` and `dsf_art` restance all 8 including the two Broadsides; `dsf_short` keeps 5, 6, 7 and
ends at 5.64 hp where the design-stance arm that left the Broadsides on `Artillery` keeps 7, 7, 7 at
6.25. The AI's habit of holding its missile boats at `Artillery` is worth more than the stance it
throws away, so the fix is to build the *flankers* for the stance, not to fight the fleet.
- **`Evade` is a duel result that does not transfer to a fleet.** In the duel table `Evade` was the
only stance stable across seeds, because its ship was never in the fight. In a fleet it is the worst
arm on ships kept (5, 5, 6): the ship that leaves is out of the fight and the one that stays is
caught on the way out at 19-26 s.
- **A homogeneous fleet has no design stance at all.** 8 identical Hellstorms: every hull is the
fleet average, so `ScreenShip` is true for all of them, all land in the screen, and `SetAIDefaultTactics`
writes `Artillery` on every one. The samples read `screen:Artillery=3` whether the design says
`ShortRange` or not - 0 of 3 ships kept it - so building a one-hull fleet makes the stance field
inert, and the stance only exists for hulls the flank sort does not classify.
- **One hull is the whole-fleet size of this effect at 3 seeds.** `ShortRange` is the best arm on
all three columns (7.00 ships kept, 6.0 attackers killed, 6.25 hp) against the shipped mix's 6.33 /
4.7 / 5.60, and the seed spread inside every arm is 2 ships. The flanker counts (0 of 6 against 2 of
6) are the part that repeats; the fleet totals are one hull.

### Flank target range: the stance *is* the range, and only GuardMode pays (2026-12-03)

`DesiredCombatRange` is not a field anyone sets. It falls out of the stance on the ship's own weapon
ranges (`Ships/Ship.cs:1153`): `ShortRange` = min x 0.9, `AttackRuns` = avg x 0.9, `Artillery` and
`GuardMode` = max x 0.9, `HoldPosition` = max, `Evade` = the unarmed range. So "give the flanks a
different target range" is "give the flanks a different stance", and on the `LLM Intcept PD` that
lands in the flanks of most of these fleets the four options are 0.9, 3.1, 4.1 and 4.1 km.

`flankstance=` sets `AI.CombatState` on the fleet's left and right ships after the arrange has run,
and re-applies it when a cleared order puts the design's stance back. That is the result a change in
`Fleet.SetAIDefaultTactics` would have, without touching game code. 6 defender fleets x 5 stances x
3 seeds = 90 flights, 0 fail, the same 15 438 attacker group, 180 s, plus 16 more on the two pools
GuardMode won in. Every cell is the mean of 3 seeds of ships the fleet kept out of what the
requisition gave it.

| defender fleet (requisition kept) | shipped | ShortRange | AttackRuns | Artillery | GuardMode |
|---|---|---|---|---|---|
| mix: 2 Hellstorm, 2 Broadside, 2 Intcept, carrier, support (8 of 10) | 6.3 | 6.3 | 6.3 | 6.7 | 6.3 |
| PD wall: 3 Hellstorm, 4 Intcept, 2 Broadside (9 of 12) | 6.7 | 7.3 | 6.7 | 5.0 | **9.0 of 9** |
| swarm: 8 Intcept, 2 Hellstorm, carrier (9 of 11) | 1.7 | 1.3 | 3.3 | **0.0** | **4.7** |
| 4-tank pool: 4 KIN, 2 Hellstorm, 2 Broadside, 2 Intcept (6 of 10 kept, no KIN) | 2.0 | 3.7 | 2.0 | **0.0** | 2.0 |
| heavy: carrier, 2 Hellstorm, Broadside (4 of 6 kept, no KIN) | 3.0 | 3.0 | 3.0 | 3.0 | 3.7 |
| LRM-only: 6 Broadside + carrier (7 of 9) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |

Attackers the fleet killed at the end of 180 s, same order of columns: mix 4.7 / 5.3 / 4.7 / 4.7 /
4.0; PD wall 6.3 / 7.0 / 6.3 / 6.3 / 6.3; swarm 3.3 / 3.7 / 3.3 / 3.7 / 3.7; 4-tank 3.7 / 7.0 / 4.7 /
4.0 / 4.7; heavy 3.3 / 4.0 / 3.3 / 4.0 / 3.3; LRM-only 0.7 / 0.7 / 0.3 / 0.7 / 0.3.

- **GuardMode on the flanks is the only arm that never loses, and the only one that wins twice.**
  +2.3 hulls in the PD wall (all four flankers alive, 8.20 fleet hp against 5.79) and +3.0 in the
  swarm (3.0 of 6 flankers lost against 5.3); +0.7 in the heavy fleet; unchanged in the mix, the
  4-tank and the LRM-only. It costs kills once, in the mix (4.0 against 4.7), and nowhere else.
  Everything else on the flanks is either flat or worse: `ShortRange` helps the 4-tank (+1.7, the
  one arm where it also takes 2 attackers off), `AttackRuns` helps the swarm, `Artillery` loses.
- **Confirmed on 7 seeds in the two pools GuardMode won in** (the 3 above plus 1111 / 2222 / 3333 /
  4444). PD wall, ships kept: 79 % on average under the shipped stance, with two seeds at 56 %,
  against **95 %** under flank `GuardMode`, whose worst seed is 89 %; it costs about one attacker
  kill (6.4 -> 5.6 killed). Swarm: **14 % against 43 %** (five seeds wiped against three) and
  slightly more attackers killed (3.1 -> 3.7 of 12). So on a fleet of PD hulls the flank stance buys
  hulls for a kill; on a fleet too light to trade, it turns a wipe into a fight about half the time.
- **`Artillery` on the flanks is the one arm that reliably loses.** It wiped the 4-tank and the
  swarm fleets outright and cost the PD wall 1.7 hulls: a flanker aiming at max x 0.9 while still
  holding its slot is a flanker that shoots at nothing for a while, and the hulls it gives up are
  the ones that were screening.
- **Composition beats stance by an order of magnitude.** On the fleet's own stance the six fleets
  keep between 0 % and 79 % of what they field; the stance knobs move that by at most 3 hulls. The
  PD wall (Hellstorm PD4 in numbers) keeps 6.7 of 9 and kills 6.3 of 12; the LRM-only fleet is wiped
  in every arm and kills 0.3-0.7. Cheapest hull wins only if it is a PD hull with friends.
- **The requisition refused every `LLM KIN R6 Dual` in all 75 flights whose pool had one** - all
  four in the 4-tank pool, both in the mix, the heavy and the LRM-only - while it took `LLM M10R Hellstorm PD4`
  (also a cruiser) and `LLM Broadside LRM` in the same pools, and dropped one Hellstorm and two
  Intcept in the PD wall instead. A hull the requisition will not take is a hull that never fights,
  whatever it costs or carries; that is the first thing to check about a role, before any stance.
- **Where the flankers' range actually went.** Sampled `DesiredCombatRange` on the flank ships, the
  median over the flight: 3.1 km on `AttackRuns`, 4.1 km on `GuardMode`, 4.1 km on `Artillery`, and
  0.9 km on `ShortRange` (the Intcept's own minimum, x 0.9). The gap they held to the ship they were
  shooting at: 2.1-2.2 km on `AttackRuns`, 3.9 km on `GuardMode`. So GuardMode is *further out*
  than the shipped stance, and the hulls it saves are saved by holding the slot, not by closing.
- **This corrects the section above: the design-stance `ShortRange` win was not the flankers'.**
  `fw_mix_base` reproduces `ds_base` exactly (7, 6, 6 kept; 5.685, 5.561, 5.567 hp on the same seeds),
  so the two campaigns are comparable; but moving only the flanks to `ShortRange` keeps 7, 7, 5 at
  5.82 hp where `ds_short` kept 7, 7, 7 at 6.25. The difference is the rear: `designstance=` also put
  the carrier and the support on `ShortRange`, and this one leaves them on `Artillery`. Treat 7, 7, 7
  as that arm's upper edge, not as a flanker result: the flanker count moved from 0 of 6 lost to 1 of
  6 lost once the rear was left alone.
- **No military task chooses a stance, so a runtime flank stance needs game code.** Every write of
  `AI.CombatState` in the tree: the arrange (`Fleets/Fleet.cs:591` and `:610`, screen and centre
  only), `ClearOrders` (`:2230`, slot stance or design default), `InvadeTactics` (`:2666`, resets
  every ship to its design default), the order handlers (`ShipAI.OrderAction.cs:108` `HoldPosition`,
  `:114` `GuardMode`, `:155` design default), the combat reactions (`ShipAI.Combat.cs:956` GuardMode
  for an AI caught in HoldPosition, `:985` Evade for a civilian, `ShipAI.DoAction.cs:134` Evade for
  an unarmed ship), spawn (`Ships/Ship_Initialize.cs:620`) and the player UI. `FleetTactics/
  CombatPreferences.cs` - what `OffensiveTactic`/`DefensiveTactic` call - changes target weights and
  `OrdersRadius`, never stance. Setting the flanks from the fleet side is a small change at
  `SetAIDefaultTactics`; doing it from a task is a change in the task.
- **Three parallel flights race on the wine config.** 1 of the 90 flights died on
  `ConfigurationErrorsException: The configuration file has been changed by another program`
  (`StarDrive.user.config`) and reflew clean alone; 3 shards of 30 is otherwise stable and roughly
  4 times faster than serial.

### Composition — carriers and support at cost parity

| group | production | alive | launched | defenders lost |
|---|---|---|---|---|
| head group (ref) | 5 146 | 2/4 | 0 | 0 |
| head group + 1 PD | 5 388 | **4/5** | 0 | 1 (2 at 180 s) |
| Light Carrier + KIN + Hellstorm + PD | 7 613 (+48 %) | 2/4 | **8** | 0 |
| Heavy Carrier + KIN + PD | 10 770 (+109 %) | 2/3 | **12** | 0 |
| Heavy Carrier, wing pinned to `Spearhead mk1-a` (frigate) | 10 770 | 2/3 | 12 | 0 |
| ref + `Kwark support mk1` (repair + supply) | 7 927 | **5/5, 5/5** | 4 | 1 |
| gun group at the same cost: 2 KIN + Hellstorm + LRM | 7 265 | 2/4, 2/4 | 0 | 0 |
| ref + KIN + PD (same cost, 2 hulls) | 7 749 | 5/6, 4/6 | 0 | 0 / 2 |
| 4x `Broadside LRM` | 1 840 | 2/4 | 0 | 0 |
| 4x LRM + Kwark support | 4 621 | 4/5 | 4 | 0 |

- **Carriers did not pay at 120-180 s.** The light carrier group cost 48 % more than the head
  group and did no better; the heavy carrier group cost twice as much and kept 2 of 3. The
  cheaper gun groups killed defenders; no carrier group did. Bays are confirmed working (peak
  attackers = sent + 8 or + 12), so this is the deck's cooldown and the wing's own weakness, not
  a broken launch. A fight long enough to buy three or four respawns per bay is a different
  question and is not measured here.
- **One more hull is the biggest single lever measured.** Any 2.6-2.8k hull added to the head
  group lifted survival from 2/4 to 4-5 of 5-6, carried the attackers past 180 s with nobody
  lost, and cost the defender a ship.
- **The support hull is the best of those hulls, not because of its repair bay.** It reached
  5/5 on both seeds (the only arm that did) and no sent attacker died in 180 s — but the lab
  cannot separate its repair/supply payload from the plain fact of a 2 781-production hull
  soaking a share of the alpha, and in-combat repair is switched off by `CanRepair` anyway.
  What *is* attributable is the resupply: the missile boat's ordnance ran
  `1.00 -> 0.08` and **back to 1.00 at 60 s**, only in the flights with a supply bay. Without
  one it never recovers (below).
- **A missile boat is a magazine with a hull.** `LLM Broadside LRM` carries 72 ordnance, empties
  in 15-40 s, and stays empty: the `lrm` rung ended with all four boats at 0.08 and the defender
  fleet at 4/4, untouched. Four LRM boats (1 840 production) bought the same 2/4 survival as the
  5 146-production head group and killed nothing.

### Support and carriers: what the picker's two slots actually buy (2026-12-03)

The AI picker asks for **1-2 support hulls and 3-5 carriers** at the cruiser tier
(`FleetBuildRatios.yaml`), and the support slot is a *count*: `Ceiling(buildBudget /
PerUnitMaintenanceMax)` where `buildBudget = PerUnitMaintenanceMax x capacity/totalFleetMaintenance x
MinSupport`, so the design's own cost cancels out. A cheaper support hull does **not** buy more
support slots; it only lowers that role's contribution to `TotalFleetMaintenanceMin`, the denominator
every other role's build capacity divides by. In the picker a cheap support hull is a hull that leaves
more maintenance for warships - which is only worth it if the hull survives.

Role is inferred from module area (`RoleData.GetDesignRole`), and **bomber is checked before
support**: >5 % bomb area becomes a bomber, then >10 % hangar a carrier, then >10 % supply/troop
hangar or >10 % special (supply bay, repair drone, warp inhibitor, transporter) a support. On the
94-slot Heavy Gunboat hull one 2x2 bomb bay is 4.26 % (still support), a second is 8.5 % (becomes a
bomber).

`LLM Support Frigate L1` was built to that line: Heavy Gunboat, 94/94 slots, 2 `OrdnanceSupplyBay`,
1 `RepairDrone`, 1 `NuclearBombBay2x2`, 1 `LRMmk1`, 1 `EnergyPDRapid`, 1 `Shield_1KW`, 280
production, 170 % power, 354 ordnance, `gunRange` 13 000 against the stock `Hellmaker mk1-a`'s 3 100.

| arm (180 s) | production | alive | ref survived | first sent loss | defenders | hp |
|---|---|---|---|---|---|---|
| ref group (4 ships) | 5 146 | 2/4 | 180 | 40 s | 4/4 | 4.00 |
| ref + support frigate | 5 426 | 4/5, 4/5 | 180, 180 | 10, 4 s | 3/4 | 3.00 |
| ref + 2 support frigates | 5 706 | 5/6, 4/6 | 180, 180 | 123, 11 s | 3/4, 4/4 | 3.00, 3.73 |
| ref + `Kwark support mk1` | 7 927 | 5/5, 5/5 | 180, 180 | 0, 0 s | 3/4 | 3.00 |
| cost-matched gun group | 7 265 | 2/4, 2/4 | 180, 180 | 6 s | 4/4 | 4.00 |

- **A 280-production hull does what the 2 781-production hull does.** 4/5 against 5/5, both survive
the full 180 s and both cost the defender a ship. In this window the support slot buys a hull that
soaks alpha, not a support system - the same conclusion the Kwark arm reached, now at 10 % of the
price.
- **The resupply lands, once or twice, late.** The end-of-flight ordnance was the wrong measure: the
per-sample series shows the missile boat 72 -> 6 by 45 s and back to **72** at 93 s (seed 12345), and
6 -> 60 at 56 s (seed 777). What caps it is tempo, not the amount of ammunition - see the three-deck
arm below.
- **Bombs on a support hull are cargo.** `FleetShips.BombSecsAvailable`, `GetBombers` and
`Fleet.ReadyBombSecs` all gate on `DesignRole == bomber`, so one bay never counts toward a fleet's
bomb budget; the assault task is only created if role-bombers supply the bomb seconds, and the
support hull can only add bombs to a fleet that already qualified that way.

### Carriers vs fight length - the deck survives, the wing does nothing (2026-12-03)

Same deck at 120, 300 and 600 s (each rung carries its own `seconds=`), against the cost-matched gun
group at the same length, two seeds. `air` is every ship of ours in the system at the end and at its
peak: the sent hulls plus everything the bays had launched.

| length | deck 7 613: sent alive | deck: air end/peak | deck: defenders | deck: hp | guns 5 388: sent alive | guns: defenders | guns: hp |
|---|---|---|---|---|---|---|---|
| 120 s | 2/4, 3/4 | 10/12, 11/12 | 4/6, 4/6 | 4.00, 4.00 | 4/5, 3/5 | 3/6, 3/6 | 2.38, 3.00 |
| 300 s | 1/4, 1/4 | 9/12, 9/12 | 4/6, 4/6 | 4.00, 3.98 | 3/5, 3/5 | 2/6, 3/6 | 2.00, 3.00 |
| 600 s | 1/4, 1/4 | 7/12, 9/12 | 4/6, 4/6 | 4.00, 4.00 | 2/5, 1/5 | 1/6, 3/6 | 1.00, 3.00 |

- **The launched ships are real and they are not damage.** The bay refills at every length: 8 wing
  ships are in the air at 120, 300 and 600 s, and at 600 s the deck is the only sent hull of four
  still alive with 7-9 ships around it. The defender fleet was at **full hp in all six flights** and
  lost no hull in any of them: the wing never lands a shot.
- **That is not the wing's fault.** Pinning a real fighter wing (`comp_lc_wasp`, `lc300_wasp`,
  `lc600_wasp`, `wing=LLM Wasp Interceptor`) is the same result - air 9-11 of 12, defenders 4/6 at
  full hp - so what the bay launches is not what the fight needs. Against a gun fleet the deck buys
  ships that survive, and nothing else.
- **The sent hull count is the wrong column for a carrier.** Read alone, `1/4` says the deck died; the
  timeline says the deck lived and its three escorts died. A carrier arm has to be scored in ships in
  the air, or a survivor reads as a loss.
- **The gun group pays in kills at every length and dies doing it.** 5 388 production cost the
  defender 3, 3-4 and 3-5 ships at 120, 300 and 600 s, and was down to 1-2 of 5 hulls at 600 s. The
  deck at 41 % more production killed none, at any length.

### Which support hull: a third deck, or no guns at all (2026-12-03)

The L1 brief asked for bombs and long-range weapons on the hull. Two variants on the same hull answer
whether those 8 two-cell recesses are well spent: **L2** is L1 with the bomb bay and LRM replaced by a
third supply bay, **L3** is L1 with them replaced by lockers. Each pair differs in exactly one thing,
so L1 vs L3 is the armament and L2 vs L3 is the bay count. All three keep `Role=support` (12.8 % /
17.0 % supply+drone area), pass the yard check at 100 % completion and 172-176 % power, and fly the
same 4-ship core against the same defender pool on seeds 12345 and 777.

| hull | hull cost | components (all + drone + shield + PD) | ordnance | loads | deliveries | missile-boat mean ammo | fleet hp | support hp |
|---|---|---|---|---|---|---|---|---|
| L1 | 280 | 2 supply bays, bomb bay, LRM | 354 | 1, 2 | 1, 2 | 0.36, 0.37 | 3.683, 3.716 | 0.704, 0.743 |
| L2 | 277 | 3 supply bays, 2 lockers | 698 | 5, 5 | 3, 3 | 0.42, 0.44 | 3.948, 3.950 | 1.00, 1.00 |
| L3 | 255 | 2 supply bays, 3 lockers | 728 | 3, 4 | 2, 2 | 0.39, 0.40 | 3.948, 3.947 | 1.00, 1.00 |

Loads are the mothership's clean pool drops (>60 in one sample), deliveries are the missile boat's
jumps back to full. Fleet arm cost = 5 146 + hull cost. Defender kills: **one in all six flights**.

- **A shuttle carries ~141 ordnance, not the 50 the module text claims.** With no ammo weapon of its
own the mothership's pool falls in clean steps of 141 (688 -> 547, 577 -> 436, 728 -> 587), so one
shuttle can top up a 72-round missile boat twice over. Quantity was never the limit - 354 was enough
for two loads, and the armed L1 is the only hull that struggled to fund them.
- **The limit is one launch per bay per `hangerTimerConstant` (60 s).** Two bays delivered twice in
180 s and three bays three times: the third deck is worth exactly one extra refill inside three
minutes, visible as +0.05 mean ammo on the missile boat. Removing the guns buys part of what a deck
buys: L3 delivered twice to L2's three, but for 22 less production and without taking a scratch.
- **The support hull's own gun is paid for twice.** L1 cost 25 more than L3 and ended at 0.70-0.74 hp:
it is the only ship in the arm that takes damage, and it takes all 26-30 % at 9 700 range before it
closes, while the unarmed variants fly to 400-3 000 m untouched. Its LRM also spends the reserve it
is meant to ferry.
- **None of it changed the fight.** Six flights, one defender lost in each, every sent ship still
alive. What moved was ammo headroom and the support hull's own health, not kills. Do not quote a kill
count as a resupply result at this scale.

### 600 s: a supplier buys survival, and past five loads the pool runs the bays (2026-12-03)

180 s never empties a magazine twice, so the same three hulls flew the reference four-ship arm for
600 s on seeds 12345, 777 and 4242. Only the fifth slot changes: the core alone, or the core plus
L1/L2/L3. One seed is a coin toss; three is the smallest read the difference survives.

| arm (600 s) | prods | missile-boat death | refills | attackers left | defenders left | defender hp |
|---|---|---|---|---|---|---|
| core (4 ships) | 5 146 | 38, 40, 37 s | 0, 0, 0 | 0/4, 0/4, 0/4 | 0/4, 0/4, 0/4 | 0.00, 0.00, 0.00 |
| + L1 | 5 426 | 488, 470, - | 1, 2, 2 | 0/5, 0/5, 2/5 | 0/4, 0/4, 3/4 | 0.00, 0.00, 3.00 |
| + L2 | 5 423 | 430, -, - | 5, 4, 7 | 1/5, 4/5, 4/5 | 3/4, 2/4, 1/4 | 3.00, 2.00, 1.00 |
| + L3 | 5 401 | 463, 435, - | 4, 5, 5 | 2/5, 0/5, 2/5 | 3/4, 0/4, 3/4 | 3.00, 0.00, 2.98 |

Seeds 12345, 777, 4242 in that order; `-` is a ship still alive at 600 s. Refills are the missile
boat's ammo jumps above 20 in its own sample series - only one Broadside is in the arm, so the
series is clean.

- **The unsupported arm does not run dry, it dies at 39 s.** The Broadside is destroyed at 37-40 s on
  every seed after spending about half its magazine (mean ammo 0.28-0.29), and the three survivors
  then trade themselves for the four defenders: every flight ends with both sides empty. A 600 s
  window does not measure resupply without a hull that survives the opening.
- **What the supplier buys is the boat's life, and the fight with it.** L2 keeps the Broadside to
  430-600 s and refills it 4-7 times, keeps 9 of 15 ships and wins all three seeds (an attacker alive
  at 600 s). L3 refills 4-5 times, keeps 4 of 15 and wins two. L1 is dead at 174-211 s - before the
  boat it is meant to supply - and wins one.
- **Past about five loads the pool, not the bay count, is the limit.** L2 has three bays to L3's two,
  yet over 600 s they refill 16 and 14 times: 698 and 728 ordnance fund roughly five 141-round
  shuttles each, so the third bay idles once the lockers are empty. The 180 s result - a third bay
  equals one extra delivery - is the bay-limited regime; 600 s is the pool-limited one. A bay is
  worth its 25 production only while `pool / 141 > bays x window / 60`.
- **L1 vs L3 still isolates the guns, and the guns lose.** Same two bays and drone: L3's extra
  lockers and missing LRM give it 14 refills to L1's 5, 4 surviving ships to 2, and a hull that never
  dies (L1 dies at 174-211 s). L3 also holds more ammo in the boat on two of the three seeds.
- **A missile-heavy arm is a slot fight, not a resupply test.** Four missile boats against three plus
  a supplier, at the same cost: seed 12345 gave the supplier arm 3 defender kills to 2 and 4 survivors
  to 6; seed 777 gave the four-boat arm all four defenders and the supplier arm none. That is why the
  clean arm above exists - a supplier that takes a missile boat's slot cannot be read as an addition.

### Your own side as a fleet - `fleet=` (2026-12-03)

`fleet=clear|glass|assault` puts the attackers into a real `Fleet` of the player's: on the task the
defender's own fleet has (`clear`, `ClearAreaOfEnemies`), on the AI's Doom Fleet task (`glass`,
`GlassPlanet`), or on an invasion (`assault`). `tactic=` and `orders=` then act on **your** fleet and
`stance=` on your ships after the fleet has arranged them.

| arm (4 hulls, 5 146) | sent alive | defenders | defender hp | task after 20 s |
|---|---|---|---|---|
| `ref` loose | 2/4, 3/4 | 4/6, 4/6 | 4.00, 3.93 | - |
| `af_clear` | 2/4, 3/4 | 4/6, 4/6 | 4.00, 3.96 | none |
| `af_clear_off`, `af_clear_def` | 2/4, 3/4 | 4/6, 4/6 | 4.00, 3.96 | none |
| `af_clear_short` | **3/4, 3/4** | 4/6, **3/6** | 3.95, 3.00 | none |

| arm (8 hulls, 10 482) | sent alive | defenders | defender hp |
|---|---|---|---|
| `af_glass` | 8/8, 7/8 | 4/6, 4/6 | 3.95, 3.45 |
| `af_glass_off`, `af_glass_def` | 8/8, 7/8 | 4/6, 4/6 | 3.95, 3.45 |
| `af_glass_short` | **8/8, 8/8** | **1/6, 3/6** | 1.00, 2.89 |

- **A player's slots are untouched, so the tactic knob is finally applied - and it still does
  nothing.** `OffensiveTactic()` writes `def=1,dps=0.25,assist=0,vult=0,arm=0,shield=0` on the slots
  (`Fleet.SetAIDefaultTactics` returns at once for a player's fleet), and `af_clear`,
  `af_clear_off` and `af_clear_def` are identical in every column. Rewriting the target weights by
  hand does not change a fight either.
- **Your fleet fights like your loose ships.** `ref` and `af_clear` end identically on both seeds; the
  task ends inside the first 20 s and the ships carry on with their own fight.
- **A gun fleet cannot hold a planet task at all.** `af_glass` and `af_bomber` (four `LLM Hammer
  Bomber` hulls) both lose their task on the first update: `DoGlassPlanet` ends itself when no ship of
  the fleet is good for bombing for 60 s (`bombOk`), and the ref group has no bombs. A Doom Fleet is a
  fleet of bombers or it is nothing.
- **A bomber fleet keeps the task and still drops nothing.** `af_bomber_fleet` holds `GlassPlanet` at
  step 4 with the wing split 4/0/0/0/0 - every hull a bomber, all of them in the screen - and no bomb
  reaches the planet in 120 s, the same as `af_bomber` loose.
- **`stance=` after the fleet arranged is a real knob, on your side.** `af_clear_short` keeps 3/4 on
  **both** seeds where the loose group keeps 2/4 on one, and costs the defender a hull on one seed. On
  the 8-hull arm it is larger: `af_glass_short` ends 8/8, 8/8 with the defender fleet down to 1/6 and
  3/6 at hp 1.00 and 2.89, where `af_glass` ends 8/8, 7/8 and the defenders at 4/6 at hp 3.95 and
  3.45. Same ships, same defenders, same seed - the stance your ships fly after the fleet formed is
  the only knob that bites.

### Support vs guns at 2x and 3x head cost (2026-12-03)

The 1x arms said the 2 781-production support hull was the best thing to add. The same question at 2x
and 3x the head group's 5 146, at 120 s and two seeds - the gun arms are 2 and 3 of each head-group
weapon, the support arms the head group plus 2 and 4 support hulls:

| arm | production | sent alive | defenders end | defender hp | own hp |
|---|---|---|---|---|---|
| 1x guns (`ref`) | 5 146 | 2/4, 3/4 | 4/6, 4/6 | 4.00, 3.93 | 1.98, 2.42 |
| 1x support (ref + 1 Kwark) | 7 927 (+54 %) | **5/5, 5/5** | 3/6, 3/6 | 3.00, 3.00 | 4.66, 4.64 |
| 1x guns at that cost (2 KIN + Hellstorm + LRM) | 7 265 (+41 %) | 2/4, 2/4 | 4/6, 4/6 | 4.00, 4.00 | 2.00, 1.99 |
| 2x guns (2 of each) | 10 482 | 7/8, 6/8 | 3/6, 3/6 | 3.00, 3.00 | 6.61, 5.97 |
| 2x support (ref + 2 Kwark) | 10 708 (+4 %) | 5/6, 5/6 | 3/6, 3/6 | 2.56, 2.25 | 5.00, 4.99 |
| 3x guns (3 of each) | 15 438 | 11/12, 10/12 | **1/6, 1/6** | 1.00, 1.00 | 10.49, 9.53 |
| 3x support (ref + 4 Kwark) | 16 270 (+5 %) | **8/8, 8/8** | 2/6, 1/6 | 1.56, 0.59 | 7.88, 7.86 |

- **The support hull is a 1x purchase.** At 1x it is the only arm that keeps every hull (5/5) and the
  only one that costs the defender a ship (3/6, where both gun arms leave it at 4/6). Cost-matched
  guns at 1.4x cost do nothing at all.
- **At 2x it is level.** 10 482 of guns keep 81 % of the fleet and kill the same 3 defender ships as
  10 708 of support, which keeps 83 %; the support arm leaves the defender on less hp (2.4 against
  3.0), and its own ships at 5.0 of 6 against 6.3 of 8.
- **At 3x the two arms do different jobs.** 15 438 of guns nearly wipe the defender fleet (1/6 left,
  hp 1.00) and lose 1-2 of 12 doing it; 16 270 of support keep **all 8 hulls** and leave 1-2 defender
  ships at hp 0.6-1.6. Guns kill, support survives: once the fight is 10k a side the support hull is
  no longer the thing that wins it.

## What this says about building ships for a fleet

1. **Count hulls that can take a hit before you optimize anything else.** Every arm that added a
   ~2.7k hull beat every arm that added reach, stance or a deck.
2. **A missile hull needs its supply bay in the same fleet**, or it is a single alpha strike. One
   shuttle carries ~141 ordnance and a bay launches one per 60 s; a 72-round boat is topped to full
   by the first delivery and starved until the next. Build the supplier unarmed - a gun on it spends
   the reserve and draws the fire.
3. **A carrier's decks are paid for in ships, not in damage.** `bays x wing / (80 or 120 s)`: the
   deck is the last sent hull standing at 120-600 s and keeps 7-11 ships in the air, but its wing cost
   the defender fleet nothing at any length. Pin the wing; a Dynamic bay in a test or low-tech empire
   launches nothing.
4. **Stance is the fine knob, not the coarse one.** Artillery is the safe default; ShortRange and
   the orbit/broadside stances close to average range whether you meant it or not; Evade keeps
   ships alive and kills nothing; Guard/Hold shorten the range at which a ship joins a fight and
   can park a ship through the whole battle. **In an AI fleet the design stance only reaches the
   flankers**: the fleet rewrites screen and centre, so build `ShortRange` into the mid-line
   skirmishers (the ships that are neither your tankiest nor your longest-reach) and stop there -
   that arm cost the AI no flanker in six flights, where AttackRuns and Artillery each cost two.
   A stance on a tank, a long-reach or a one-design fleet is written and then overwritten.
5. **Do not bother with the fleet tactic buttons, on either side.** An AI fleet has written its
   weights at formation, and a player fleet's untouched slots take the rewritten weights
   (`def=1,dps=0.25,assist=0,...`) without changing a result. What does move a player's fleet is the
   stance its ships fly after the fleet has arranged them.
6. **Build the support hull as small as the slot allows, and leave the guns off.** The slot is a
   count, so production spent on it is production not spent on warships; 280 production bought the
   same survival as 2 781 in the measured fight. Refills come from bays, not from lockers: reserve
   only has to fund the next shuttle. A third bay buys one more refill per three minutes **while the
   pool holds more loads than the bays can launch** - over 600 s two and three bays both delivered
   about five loads of a 698-728 pool, and the pool was the limit.
7. **Spend carrier slots last.** At 120, 300 and 600 s a 7 613 deck killed no defender ship and lost
   its three escorts, where 5 388 of guns killed 3-5 defender ships. Score a carrier in ships in the
   air, not in sent hulls: the deck does survive.
8. **Buy support once, not twice.** A 2 781 support hull added to a 5 146 group is the best single
   purchase measured (5/5 kept, a defender ship gone); the same money in guns at 2x and 3x is level
   and then better at killing. Support is a 1x lever, and above that it is the arm that keeps its
   hulls rather than the arm that wins.

## Hazards and limits

- `designstance=` (writing `ShipDesign.DefaultCombatState` on the defenders' designs before spawn)
  is new in the untracked `UnitTests/Planets/PlanetScenarioTests.cs` (2026-12-03). An AI fleet's
  requisition takes only part of the pool it is given and its ratios cap how many hulls of one role
  it wants: a pool of 8 identical cruisers became a 3-ship fleet, so read `ships=` in the log before
  quoting a "fleet" arm.
- A stance on a *carrier* is not only a movement choice: `IsInHangarLaunchRange`
  (`Ships/CarrierBays.cs:779`) launches at weapons range instead of sensor range for `ShortRange`
  and `AttackRuns`, so the `rear` ships in the arms above had both their own movement and their
  bays' launch range changed at once. The wing here was the test empire's useless PD drone, so the
  launch-range half is not measured.
- `stanceMix`/`stanceEnd` in `score.py` are the fleet's first and last sample, so they prove which
  stance each ship *flew*; they cannot prove why a ship died. The flanker mechanism above (orbit
  out and get caught, hold and keep firing) is read from `distance`, `state`, `target` and `speed`
  per ship, on seed 12345 only.
- Attackers are loose ships (`escort=`), not a `Fleet`: every attacker knob is per-ship
  (`stance=`), and only the defender has flanks, slots and a task. A fleet-vs-fleet stance test
  needs the attacker side to be a fleet, which the harness does not do yet.
- `seconds=` (a rung's own length) and `fleet=clear|glass|assault` (the attackers as a player fleet)
  are new in the untracked `UnitTests/Planets/PlanetScenarioTests.cs` (2026-12-03). A player fleet
  needs `Player.ShipsReadyForFleet`, which only the player's own turn builds, and `MilitaryTask.Fleet`
  is read-only outside its class, so the harness makes the empty pool and hands the fleet over by
  reflection. A gun fleet also cannot hold a planet task: `DoGlassPlanet` ends itself on `bombOk`.
- No flight in this lab has ever dropped a bomb on the planet at 120 s: the ref group has no bombs,
  and four `LLM Hammer Bomber` hulls, loose or in a fleet, reached none either. Every bomb column
  here is 0 and the planet's shield never moved, so a bombing result needs a different setup.
- `LLM Hammer Bomber` has no measured production (the arena cost run did not run for it), so its
  arms are compared in hulls only.
- `wing=` is new in the untracked `UnitTests/Planets/PlanetScenarioTests.cs` (2026-12-03): it
  unlocks all designs for both sides and pins every hangar, the way the arena harness pins a
  flight's wing. Without it a Dynamic bay has nothing its empire can build and launches nothing.
- `fleetShipsStart` in the JSON counts every spawned defender (the old `4/6`), which is not the
  fleet. `score.py` counts the fleet's own first sample instead.
- Two or three seeds per rung, one defender pool, one 120-180 s length. Differences of one ship
  are inside the seed noise unless they repeat (the support arm did; the stance arms did not).
- The 600 s carrier arms ran without `wing=`, so the deck flew whatever the test empire could build
  (`Ving Defender` class of thing) - which is what an AI fleet's carrier slot does, but a pinned
  stronger wing is a different, unmeasured arm.
- Repair under fire is untested because the code forbids it; a "repair ship" claim would need a
  fight with lulls, which this scenario does not have.
- The harness reports a design's `ordnanceMax` as 66 for the support frigate's first minute and 354
  after, so an ordnance fraction has to divide by the largest value that design ever reported.
  `score.py` does that now (`ordMean` was added for the same reason: the end-of-flight fraction hid
  every refill).
- A flight carrying two of the same design (`sup_small2`) interleaves their samples, so the per-design
  series reads as noise there. Only the single-hull rungs give clean load and delivery steps.
- The harness spawns escorts on a ring by **list index**, so moving a ship changes where it starts.
  The 600 s arms keep the support in the fifth slot for that reason: a seventh-ship variant put it in
  a different sector, 4 km from the defenders, and it died at 4 s on both seeds. Read a ship's death
  time in an arm whose slot order changed as geometry, not as a design result.
- A 600 s fight against this defender pool is a mutual wipe, not a grind: the unsupported core kills
  all four defenders and loses all four ships on every seed. Kills alone cannot separate the arms;
  read ships left at 600 s as well.
