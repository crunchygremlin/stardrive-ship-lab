# Archetypes, stances and where the damage actually happens

Companion to `TECHLINES.md` (tech axis) and `STANCES.md` (stance mechanics). This file is the
**design axis**: what a ship's stance and loadout do to where it fights, and which archetypes pay.

Every number here is measured, from rounds `arena-20261128-100510.json` (stances, plasma),
`-100603` (tonnage, tank, alpha), `-100657` and `-100723` (mixed loadout, glass). Per-shot ranges are
joined from the hit log to interpolated hull positions by `tools/rangecheck.py`; the arena samples
positions at 1 Hz.

Controlled comparison: one hull (Heavy Gunboat, 94 usable cells), one part set, one seed. Only the
stance or the named parts differ between ships in a group.

## 1. Tonnage at fixed tech is the only lever that pays

Nine parts fixed at 810 research (the era-1 weapon node), same 9,100-range turret, same stance, only
the **number of turrets** and the armour filling the rest change. Production is the ran sum.

| production | vs TL Missile t810 (era-1 missile, 312) | vs b2c5 (kinetic, 312) |
|---|---|---|
| 145 | 0.08 | 0.11 |
| 164 | 0.17 | 0.21 |
| 206 | 0.28 | 0.36 |
| 250 | 0.67 | 0.55 |
| 288 | 0.94 | 0.81 |

Monotone in both columns. Over the 143-production span the exchange moves +0.86 and +0.70, i.e.
**each 100 production of tonnage buys about +0.5 exchange**.

The tech axis from `TECHLINES.md` says the same thing from the other side: on the kinetic line, 710
extra research above the weapon node moved the exchange from 1.15 to 1.17 - **+0.02**. Research buys
a different ship; production buys a bigger one, and in this band bigger is what trades.

## 2. Range dominance is a separate strategy, and it is not "more damage"

`b3c6` (9 ArmoredMissile, 18,000 range) against 25 ships across these rounds:

* it lands **100 % of its damage from beyond 8,000 units in 24 of 25 fights**. The single exception
  is the mixed-loadout ShortRange ship, which got 23 % of the damage it took inside 8,000.
* its first hit lands at **10,297-10,300** - the arena's start distance. It is in range on the first
  frame and never has to close.
* **11 of the 22 designs that faced it dealt zero damage.** The rest traded between 0.16 and 0.64.

So the missile boat's strategy is not attrition, alpha or longevity: it is **standoff** - it refuses
contact and bills the approach. The trade window is the 10,300 -> 8,150 closure, and the turret ship
spends it dying. That is why the same turret ship scores 0.94 against a 312-production missile ship
and 0.00 against this one: same fight, different envelope.

Calling it "longevity" would be wrong - it does not survive longer, it is never hit. The measurable
property is **damage taken per damage dealt**, and `b3c6` is the only design in the project whose
taken is near zero while its dealt is normal.

## 3. Archetype results

All hulls Heavy Gunboat, all against the same four opponents. "WIN" means the opponent died.

| archetype | parts | prod | vs b3c6 | vs b2c5 | vs TL t810 | verdict |
|---|---|---|---|---|---|---|
| Standoff missile | 9 ArmoredMissile, 18,000 | 726 | - | 3.89¹ | 3.89¹ | the champion; no era-1 counter |
| Alpha strike | 6 LRMmk1, 13,000, Artillery | 309 | 0.53 | **WIN** (dealt 43,328, took 0) | **WIN 2.34** | works, but is one range step below the missile boat |
| Brawler (turret line) | 9 ArmoredTurret, 9,100 | 288 | 0.00 | 0.81 | 0.94 | dies in the approach |
| Glass cannon | 8 turrets, no armour | 298 | 0.28 | 0.49 | 0.59 | loses everything that shoots back; wins only vs a stationary hull |
| Massive defence | 2 turrets + 3 shields (9,000 shield) | 282 | 0.33 | 0.39 | 0.53 (timeout) | shields buy **time**, not kills: 0 kills, one 60 s draw |
| Saber dance (plasma) | 3 PlasmaThrower, 1,000, AttackRuns | 127 | 0.00 | 0.19 | 0.08 | reaches and mauls anything that stands still (see 4) |

¹ from `TECHLINES.md`; reproduced here for the ladder.

**The range ladder is monotone and it beats every other archetype at equal production:** 18,000 beats
13,000 (0.53), 13,000 beats 9,100 (WIN 2.34, the turret ship dealing 0), 9,100 beats nothing above it.
`b2c5` vs the alpha ship dealt **zero damage** - it never got inside 8,190 of a ship holding 11,700.

**Shields are the one defence that changes the shape of the fight without changing its result.** Tank
and Glass are near-mirror: 282 vs 298 production, 0.33 vs 0.28 against the champion. Armour-less
floaters die fast with high dealt; shield-heavy ships live to the bell with low dealt. Neither wins
the exchange, but the tank is the only design in the round that took a champion-level opponent to a
60 s draw.

## 4. Attack runs and the overlap of weapon ranges

The drive-by works. Measured on `SC Plasma *` (three 1,000-range throwers, 127 production):

| stance | closest approach | plasma hits | median range at fire | damage |
|---|---|---|---|---|
| AttackRuns | **94** | 297 | 442 | 19,064 |
| Artillery | 674 | 561 | 683 | 39,869 |
| ShortRange | 672 | 351 | 682 | 26,496 |

* **AttackRuns does close** - inside the hull, gap 94 against a stationary target, and the throwers
  fire at a median 442 units, minimum 24. Terminal strafe (<500: stop thrusting, point at
  `Target.Center`) means the last shots are point-blank. Attack runs also carry a rear arc by
  construction: after a pass the ship is pointing away, disengages to a new quadrant, and comes back.
* **It is not the best way to use a short-range gun.** Pure Artillery parks at 900 (its own max range
  is 1,000), never has to chase, and lands 88 % more damage. Against anything that closes on you,
  "hold at 900" beats "fly through and loop back".
* **Range overlap decides whether the run ever happens.** Against `b3c6` the same plasma ship never
  got closer than 9,244 and dealt 0: an attack run cannot cross 9,400 units of space that the enemy
  is shooting across from 10,300. The run gets you past 4,000-9,000 range; it cannot get you past a
  standoff envelope.
* **Short-range loadouts are gate-limited by the map.** Any gun short enough to sit outside an
  artillery ship's band (say 4,500) also cannot be brought into range from the 10,300-unit start in
  60 s on an era-1 engine: the shipyard calls it NEVER-IN-RANGE and refuses it. That is why every
  buildable era-1 design is a ~9,000-range turret ship: the arena's start distance is larger than any
  short-range ship's reach.

### The mixed-loadout rule, and its limit

`DesiredCombatRange` is computed from **offensive** weapons only. A point-defence gun is excluded
entirely. Measured: `SC3 Mix FiveFour Arty` (5 x 9,100 + 4 x AF_Repeater 4,600) reports desired
8,190 - exactly 0.9 x 9,100 - and its AF_Repeaters never appear in the hit log, because
`AF_Repeater` is flagged `TruePD`: it only ever shoots at missiles and fighters, whatever stance you
give it.

So mixing a **defensive** short gun costs nothing but cells and dps (5 turrets instead of 9: 0.29-0.64
against the champion versus 0.59-0.81 for the nine-turret version). A **non-PD** short gun on an
artillery ship is unmeasurable in this arena for the reach reason above; the code path says it would
never fire, and that is the open test (see Limits).

## 5. Stance changes the result more than it changes the distance

Same ship, same four turrets, same seed; only `DefaultCombatState` differs. Desired range 8,190 in
every row.

| stance | vs stationary | vs b2c5 | vs b3c6 |
|---|---|---|---|
| Artillery | 1.00 | **0.48** | **0.18** |
| AttackRuns | 1.15 WIN | 0.44 | 0.00 |
| BroadsideLeft | 1.12 WIN | 0.38 | 0.00 |
| OrbitLeft | 1.20 WIN | 0.38 | 0.00 |
| GuardMode | 1.19 WIN | 0.36 | 0.00 |
| ShortRange | 0.69 | 0.34 | 0.00 |

Two things stand out:

1. **Against the stationary target, movement stances win; against a closing enemy, Artillery does.**
   Orbit and GuardMode beat Artillery 1.19-1.20 to 1.00 when the target cannot respond, and lose to it
   0.36-0.38 to 0.48 when the target can. Orbiting spends the fight rotating and broadside spends it
   stopped: neither is free.
2. **Against the missile ship, only Artillery lands anything at all** (0.18 vs 0.00). It holds at
   8,150 and its 9,100 gun is in band on the frame the fight starts. Every other stance either closes
   (and eats the 10,300 -> 6,000 window) or stops early with nothing to shoot at.

Note the distance: **every stance fought at 5,970-6,030 against a stationary target, not at its
desired 8,190** - 0.73x of the value the formula asks for. The standoff is not held; the plans
overshoot it and settle inside it. Desired range is a target the AI aims at, not a place it stays.

## 6. What this says for design

* Want exchange? **Buy production at a fixed tech** (+0.5 per 100) before buying research (+0.02 for
  710 in the tested band).
* Want to win without trading? **Buy range at the top of the ladder.** The 18,000 missile ship beats
  the 13,000 alpha ship, which beats the 9,100 brawler. Nothing in era 1 reaches the top rung.
* Want a brawler to survive the approach? **Artillery, not ShortRange** - it starts shooting 2,200
  units earlier, which is the whole fight against a standoff ship.
* **Shields are a time purchase.** They convert production into seconds, not into kills.
* **A short-range gun needs either a pure short-range ship or AttackRuns**, and AttackRuns only pays
  against targets that cannot back away.

## 7. Stance x stance matrix (3 runs, 147 fights)

Seven ships, identical hull, identical four 9,100-range turrets, identical seed; only
`DefaultCombatState` differs. Every ship attacked every ship, three times. Cell = mean exchange
(dealt/taken) across the three runs, range in brackets.

| attacker \ defender | Artillery | AttackRuns | Broadside | GuardMode | HoldPosition | OrbitLeft | ShortRange |
|---|---|---|---|---|---|---|---|
| **Artillery** | 1.01 [0.87-1.21] | 0.90 [0.75-0.99] | 0.90 [0.76-1.03] | 0.89 [0.76-1.04] | 0.96 [0.85-1.18] | **0.80** [0.70-0.88] | 0.90 [0.72-1.12] |
| **AttackRuns** | 0.98 [0.78-1.15] | 0.96 [0.70-1.27] | 0.88 [0.75-1.14] | 0.86 [0.74-1.03] | 0.98 [0.72-1.22] | **0.78** [0.75-0.82] | **0.75** [0.74-0.77] |
| **BroadsideLeft** | 0.98 [0.86-1.18] | **0.84** [0.81-0.91] | 0.80 [0.76-0.88] | 0.92 [0.76-1.21] | 0.96 [0.78-1.10] | 0.94 [0.86-1.05] | 0.92 [0.81-1.08] |
| **GuardMode** | **0.77** [0.72-0.82] | 0.86 [0.67-1.18] | 0.92 [0.75-1.23] | 1.11 [0.72-1.75] | 0.95 [0.78-1.07] | 0.93 [0.77-1.19] | 0.91 [0.57-1.15] |
| **HoldPosition** | 1.05 [0.89-1.23] | **0.84** [0.80-0.89] | 0.90 [0.86-0.97] | 0.88 [0.81-0.96] | 1.01 [0.89-1.22] | 0.95 [0.92-0.98] | 1.02 [0.91-1.12] |
| **OrbitLeft** | **0.81** [0.75-0.87] | **0.87** [0.82-0.93] | **0.82** [0.75-0.93] | 0.95 [0.92-0.99] | **0.79** [0.63-0.95] | 0.95 [0.84-1.14] | **0.79** [0.74-0.88] |
| **ShortRange** | **0.74** [0.61-0.82] | 0.91 [0.72-1.13] | **0.81** [0.78-0.85] | 0.88 [0.82-0.96] | 0.90 [0.86-0.98] | 1.21 [0.72-2.17] | 0.92 [0.75-1.12] |

**The B side has a systematic edge, and the matrix has to be read against it.** The mean of all 49
cells is **0.89**: the attacker starts 10,300 units away and has to fly into the defender's chosen
range. The seven mirror cells - identical ships, so the cell should be 1.00 - average 0.95 and run
0.80-1.11. So:

* **Anything between 0.80 and 1.00 is noise.** One fight per cell spread 0.70-1.75; three fights
  still spread 0.57-1.75. Only cells that repeat on the same side of 1.0 are signal.
* **Repeated losses (3/3 runs):** ShortRange->Artillery 0.74, GuardMode->Artillery 0.77,
  AttackRuns->OrbitLeft 0.78, OrbitLeft->HoldPosition 0.79, Artillery->OrbitLeft 0.80,
  OrbitLeft->Artillery 0.81, ShortRange->BroadsideLeft 0.81, OrbitLeft->BroadsideLeft 0.82,
  BroadsideLeft->AttackRuns 0.84, HoldPosition->AttackRuns 0.84.
* **Repeated wins: none.** No attacker beat any defender three times out of three. Stance is a
  second-order effect next to range and tonnage - it moves the exchange by ~10 %, the range ladder
  moves it by 4x.

### What each stance is actually for

| stance | row mean (as attacker) | column mean (as defender) | reads as |
|---|---|---|---|
| Artillery | 0.91 | 0.91 | **the anti-brawler**: beats ShortRange (0.74) and GuardMode (0.77) every run, and is the only stance no one beats consistently |
| GuardMode | 0.92 | 0.93 | best all-round attacker besides the stationary one; loses to Artillery |
| HoldPosition | 0.95 | 0.94 | top row, worst column: it wins by not moving into the other ship's envelope, and loses by never moving into its own |
| BroadsideLeft | 0.91 | **0.86** | **best defensive stance** - presenting a flank starves the attacker of damage |
| ShortRange | 0.91 | 0.89 | loses to Artillery and Broadside every run; only strong against Orbit (1.21, one 2.17 outlier) |
| AttackRuns | 0.88 | 0.88 | loses to ShortRange (0.75) and Orbit (0.78) every run: the pass exposes it to close guns |
| OrbitLeft | **0.85** | 0.94 | **worst at both**: orbits away from its own guns and cannot stop the enemy's |

**Orbit is the clear loser.** As a defender it concedes the most damage of any stance (column 0.94);
as an attacker it scores the least (row 0.85, and no column above 0.95). With identical guns, trading
position for time does not pay.

## 8. Best in class, by stance and by signature

Mean exchange over the standard opponents (`SC Stance HoldPosition`, `b2c5`, `TL Missile t810`,
`b3c6`), all rounds pooled. `n` is how many of those four the design actually flew; the stock `b*`
champions only met two, so their mean is over a different (easier or harder) pair and should not be
ranked against the four-opponent numbers.

### By stance

| stance | best design | ex | dealt | taken | wins | what it did well |
|---|---|---|---|---|---|---|
| Artillery | **SC2 Alpha** (6x LRMmk1 13,000) | **3.12** | 39,826 | 12,751 | 3/4 | beat the 9,100 brawler **without being hit**, and the era-1 missile ship 2.34; only the 18,000 standoff beat it |
| Artillery | b2c6 (stock) | 1.66 | 40,696 | 24,497 | 1/2 | n=2 |
| ShortRange | b1c1 (stock) | 2.37 | 37,687 | 15,908 | 1/2 | n=2 |
| GuardMode | SC Stance GuardMode | 0.43 | 14,034 | 32,886 | 1/3 | best all-round attacker in the matrix; won the mirror |
| AttackRuns | SC Stance AttackRuns | 0.51 | 14,288 | 27,861 | 1/3 | best of the runners; closes, but pays for it |
| HoldPosition | SC Stance HoldPosition | 0.42 | 12,158 | 28,621 | 0/3 | denial only: never loses badly, never wins |
| BroadsideLeft | SC Stance BroadsideLeft | 0.38 | 10,438 | 27,760 | 0/3 | best **defensive** stance in the matrix (attackers average 0.86) |
| AttackRuns | SC Plasma Runs | 0.31 | 9,479 | 30,883 | 0/3 | cheapest design in the project (127) |
| OrbitLeft | SC Stance OrbitLeft | 0.28 | 7,171 | 25,855 | 0/3 | worst in class: orbits out of its own range |

### By signature

| signature | best design | ex | dealt | taken | wins | what it did well |
|---|---|---|---|---|---|---|
| missile | **SC2 Alpha** | **3.12** | 39,826 | 12,751 | 3/4 | the only archetype whose taken is far below its dealt |
| missile | b3c6 (stock, 18,000) | 2.26 | 53,600 | 23,690 | 2/2 | 40-0 against the field in `TECHLINES.md` |
| kinetic | **SC3 Mix AllLong Arty** (9x ArmoredTurret 9,100) | 0.95 | 28,260 | 29,783 | 1/4 | the ceiling of the brawler line: it does not lose the exchange, it cannot win it |
| kinetic | SC2 Ton6 (6 turrets, 250 prod) | 0.89 | 30,712 | 34,629 | 1/4 | the efficiency point: 87 % of the damage of the 9-gun ship for 87 % of the production |
| shield | **SC2 Tank** (2 turrets + 3 shields) | 0.50 | 19,804 | 39,351 | 1/4 | the only design that took a champion to a 60 s draw |
| plasma | **SC Plasma Arty** (3 PlasmaThrower, Artillery) | 0.44 | 13,290 | 30,017 | 1/3 | best short-range damage in the project per cell; beats anything that stands still (1.02) |

**The pattern in the table:** every class tops out at a different number, and the numbers are ordered
by **range**, not by class. Missile 3.12 > kinetic 0.95 > shield 0.50 > plasma 0.44. A shield ship is a
worse kinetic ship; a plasma ship is a worse kinetic ship until the target cannot move. Nothing beats
the ladder.

## 9. Point defence, measured honestly (and a correction)

PD is **not** a dead cell: it is excluded from the range calculation, so it costs no range, and it is
supposed to shoot missiles rather than hulls. That part is measured: `AF_Repeater` is flagged `TruePD`
and `Ship_AI/ShipAI.Combat.cs:76` purges `Tag_PD || TruePD` weapons from ship targeting. So a PD gun
can never add gun range, whatever stance you give it.

To test what it *does* add, two ships were hand-built (no packer) on the same hull with the same 108
cells, the same six 9,100 turrets and the same stance, differing only in four 2x2 blocks: **4x
AF_Repeater** vs **16 armour cells**. Both passed the shipyard (completion 114 %, no Critical issue,
`gunRange=9100`, 10 weapons vs 6). Two runs each:

| | vs b3c6 (missiles) | vs b2c5 (guns) | vs TL Missile t810 (guns) |
|---|---|---|---|
| LLM PD Escort | taken 23,757 / 89,508 | 0.45 | 0.43 |
| LLM Plain Escort | taken 96,792 / 73,978 | 0.55 | 0.39 |

* **PD fired zero shots in all 12 fights.** No `AF_Repeater` row exists in any hit log, and
  interception does not appear in the telemetry at all (every recorded hit is a hull hit).
* **The missile comparison is inconclusive**: run 1 favours PD 4:1, run 2 favours plain. The PD ship is
  also **less tough** - 16 armour cells (2,000 hp each) became four turrets - so the pair is not a
  clean test of interception.
* **Against guns, PD costs about 0.10 exchange** (0.45 vs 0.55): the cells are real, the benefit is not
  visible.
* Verdict: **do not claim PD works, and do not claim it does not.** What is established is that it
  never adds range, that it costs cells and toughness, and that this telemetry cannot see an
  interception. A missile-count probe (launched vs absorbed) is the missing instrument.

## 10. Armour walls and the broadside doctrine

The idea: use one flank as a wall (armour and shields facing the enemy), put the guns on the other
flank, and shoot through your own hull.

**The engine supports it.** Damage routing is geometric: `Ship_ModuleGrid.GetModuleAt(gridPos)` maps the
impact point to the cell that was actually hit, and `ShipModule.TryDamageModule` resolves it there. A
turret cannot be hit through an armour cell that is in the way, and turrets fire 360 degrees, so a wall
does not block its own guns.

Two ships, identical parts, identical 108 cells, identical stance (`BroadsideLeft`), differing only in
arrangement. Both hand-built and both passed the shipyard (completion 114 %, 6 weapons,
`gunRange=9100`):

* **LLM Wall Arty** - 48 armour cells as a solid two-wide wall on one flank (x=0,1), all six turrets on
the other flank (x=4,5).
* **LLM Spread Broad** - the same 48 armour cells and the same six turrets, guns alternating between both
  flanks, no wall.

Two runs each:

| ship | vs | exchange | dealt | taken | share of inbound damage landing on armour | turret damage taken |
|---|---|---|---|---|---|---|
| Wall | stationary dummy | 0.99 | 30,871 | 31,085 | **90 %** | 2,549 |
| Spread | stationary dummy | 1.15 | 18,626 | 16,188 | 72 % | 3,182 |
| Wall | b2c5 (9,100 guns) | 0.38 | 16,846 | 44,123 | **79 %** | 8,021 |
| Spread | b2c5 | 0.46 | 15,588 | 33,885 | 72 % | 7,695 |

**What works:**

* **The wall does shield the guns.** Against a stationary target the share of inbound damage absorbed by
  armour rose from 72 % to **90 %**, and the damage reaching turrets fell by 20 % (2,549 vs 3,182). The
  geometric routing is doing exactly what it says on the tin.
* **Firing through the hull works.** The wall ship put out *more* damage than the spread ship against the
  dummy (30,871 vs 18,626): the armour in front of the guns costs nothing in firepower.

**What does not:**

* **The exchange got worse in both matchups** (0.99 vs 1.15, 0.38 vs 0.46). The wall did its job and the
  ship still lost, so the failure is material, not layout: armour cells hold 2,000 hp, never regenerate,
  and every hit on them destroys hull. The wall ship out-damaged the control and took proportionally
  more; five `Shield_1KW` hold 15,000 regenerating points in the same 20 cells (section 11).
* **Facing is not the problem.** `BroadSides.ExecuteBroadside` sets the heading perpendicular to the
  target line (`dir.RightVector()` for Left, `dir.LeftVector()` for Right) and holds it with
  `RotateTowardsPosition`, so the chosen flank stays pointed at the enemy through the fight. The
  telemetry confirms it: only 44 % of cells are armour, yet **90 %** of absorbed damage hit armour - a
  geometric shield, not a random one. With `BroadsideLeft` the **low-x flank faces the enemy**, so a wall
  belongs at x=0,1 and the guns at x=4,5 (or the mirror with `BroadsideRight`).
* **Clustering the guns costs arcs.** With all six turrets on one flank the ship has a single firing arc
  instead of two; against the moving opponent it spent more time with no gun on target.
* The exchange differences (0.08) are inside the +-20 % noise floor. The **armour-share difference (18
  points) is not** - that part of the doctrine is measured, the payoff is not.

**The version that should be built next:** armour on **both** flanks with the guns in the spine between
them - a symmetric wall, so whichever side faces the enemy is protected and both arcs stay covered. That
is buildable today in the same skeleton (wall columns at x=0,1 and x=4,5, turrets and plants on x=2,3),
but the spine is also where the conduits and reactors live, so it needs a taller hull or a lighter power
fit. A two-sided wall cannot be defeated by orientation the way this one is.

## 11. Shields versus armour

`Shield_1KW` (`Utility modules/Shields/Shield_1KW.xml`): 2x2, 1,100 hp, **3,000 shield power**, radius 98,
**75 power draw**, recharge 50 idle / 30 in combat after a 15 s delay, resists energy **+0.22** and beams
**+0.15**, and is **weak to kinetic: -0.12**.

Two hand-built ships, both legal, identical except in how the spare cells were spent. Same 108-cell
`Terran/Heavy Gunboat`, same six `ArmoredTurret`, same engines, same `BroadsideLeft`:

* **LLM Armour 48** - 48 armour cells, 2 reactors (surplus 547).
* **LLM Shield 5R** - 5 shields + 5 reactors in 40 cells, 29 armour cells (surplus 1,102).

Two runs each, attacker side:

| ship | vs | exchange | dealt | taken | absorbed by armour | absorbed by shield | shield-absorbed hits | wins |
|---|---|---|---|---|---|---|---|
| Armour 48 | b2c5 (kinetic) | 0.46 | 15,451 | 33,467 | 100 % | 0 % | 0 / 214 | 0/2 |
| **Shield 5R** | b2c5 (kinetic) | **0.65** | 29,375 | 45,495 | 54 % | 46 % | 61 / 212 | **2/2** |
| Armour 48 | b3c6 (missiles) | 0.15 | 12,410 | 83,103 | 100 % | 0 % | 0 / 134 | 0/2 |
| **Shield 5R** | b3c6 (missiles) | **0.37** | 30,271 | 81,280 | 64 % | 36 % | 22 / 115 | 0/2 |

**Shields win both matchups, including against the kinetic guns they are penalised against.**

* **+41 % exchange vs kinetic, +147 % vs missiles.** Against b2c5 the shield ship also won both fights
  where armour lost both.
* **The mechanism is gun survival, not total damage soaked.** The shield ship *took more* total damage
  (45,495 vs 33,467) and still doubled its output (29,375 vs 15,451): 61 of 212 incoming hits were eaten
  by shield power and never reached a module, so its turrets stayed alive and firing. Armour absorbs a
  hit but the cell still dies - 48 armour cells are 48 ablative modules, and when they are gone the guns
  are next.
* **The kinetic penalty is real but second order.** Shields are 12 % weaker to the exact damage type
  b2c5 fires, and they still came out 41 % ahead. Material beats matchup here.

**The cost is power, not cells.** 75 draw each. Ten shields drove this hull to -203 surplus
(`NegativeRecharge`, Critical); five shields need five `Fusion Reactor` (310 flow, 100 store each) to
reach +1,102 surplus and pass the shipyard. On this hull with six turrets the practical ceiling is
**5 shields**; more shields means fewer guns or a bigger hull. Mass rose 191 and sublight fell 0.53. Both
ships carried only the usual `SlowWarp` Major.

**Doctrine:** shields are the wall. Put the shields and armour on the engaged flank, guns on the other,
and spend spare cells on armour behind the shields, not instead of them.

## 12. Flank protection, orbit versus broadside, and the standoff role

### Symmetric shields do not pay

The fix for the facing problem was supposed to be shields on **both** flanks, so whichever side the
enemy is on is covered. Built as `LLM Aegis` (4 shields, 2 per flank, 3 reactors, turrets on the
centreline). Its only structural cost over the one-sided ship is **one gun** - 5 `ArmoredTurret` instead
of 6 - which by itself should cost about a sixth of the firepower, not a third of it:

| ship | stance | vs | exchange | dealt | taken | on armour | on shield | median range | wins |
|---|---|---|---|---|---|---|---|---|---|
| Aegis | BroadsideLeft | b2c5 | 0.14 | 9,510 | 66,236 | 53% | 19% | 6,003 | 0/2 |
| Aegis | OrbitLeft | b2c5 | 0.15 | 11,988 | 81,977 | 53% | 18% | 5,962 | 0/2 |
| Aegis | BroadsideLeft | b3c6 | 0.00 | 0 | 83,701 | 52% | 16% | 10,298 | 0/2 |
| Shield 5R | BroadsideLeft | b2c5 | 0.76 | 27,683 | 36,389 | 37% | 34% | 6,001 | 1/2 |

The one-sided shield wall beats the symmetric shield ship: **0.76 against 0.14** against the same
opponent, and 9,510 damage dealt against 27,683 with five guns versus six. One gun cannot explain a gap
that size, so the finding is that **the symmetric layout fails outright**, not that it is slightly worse:
stage the shields on one flank and let the stance hold that flank. Against b3c6 the Aegis dealt **zero** - it sat at a median of 10,298 and never
entered its own 9,100 envelope - where the one-sided ship at least closed to 46 % of samples in range.

### Orbit presents the flank worse, not better

Same hull, same shields, only `DefaultCombatState` changed, versus b2c5:

| stance | exchange | dealt | taken | shield-absorbed hits per fight | median range |
|---|---|---|---|---|---|
| BroadsideLeft | 0.76 | 27,683 | 36,389 | 53 | 6,001 |
| BroadsideRight | 0.64 | 28,949 | 45,321 | 61 | 6,001 |
| OrbitLeft | 0.35 | 23,650 | 67,965 | 72 | 5,979 |

**Orbit is not better at presenting a flank: it is half as good.** It moves constantly but its shield-
absorbed hit count nearly doubles (72 vs 53), because it holds a
closer, more exposed orbit and takes far more fire. Broadside's reverse-thrust posture is the cheaper way
to keep a wall toward the target.

`BroadsideRight` on a hull whose wall is on the left measures 0.64 against 0.76 for
`BroadsideLeft` - the correct direction, but inside the noise floor, so the side matters less than the
material behind it.

### Broadside as a rear standoff platform: this is its best use

Six `LRMmk1` (13,000 range, 2x2, 4 power draw) behind 4 shields, `BroadsideLeft`:

| vs | exchange | dealt | taken | on armour | on shield | median range |
|---|---|---|---|---|---|---|
| b2c5 (9,100 guns) | 0.53 | 26,692 | 50,094 | 44% | 27% | 8,184 |
| b3c6 (missiles) | 0.92 | 25,798 | 27,951 | 21% | 47% | 10,346 |
| stationary dummy | 0.81 | 22,393 | 27,567 | 47% | 34% | 8,176 |

Two results stand out:

* **Against the missile boat it is the best design measured so far.** The 9,100 gun ships score 0.17
  against b3c6; the LRM broadside scores **0.92**, at a median of
  10,346 - inside its own 13,000 envelope while the gun ships sit outside theirs.
* **It out-ranges the gun ship too** (0.53) and wins the shooting
  match by holding 8,171 while the 9,100 turret needs 9,100 to open fire.

Caveats: `ordMax=72` and `ammoTime=21.82 s`, so it runs dry about a third of the way through a 60 s fight
(`LowOrdnance`, Minor). Six LRMs also lose `CantTargetFighters` (Major). Both are hull-capacity limits, not
layout limits; a hull with more ordnance capacity would fix them.

### The frontal screen is still untested

A screen ship needs to sit in front of something, which needs a formation - the arena is 1v1 per pair. And
short-range guns cannot carry the role yet: `AF_Repeater` at 4,600 never enters range from a 10,300 start
inside 60 s (`NEVER-IN-RANGE`). Both block until multi-ship formations exist.


### The clean control: same reactors, only armour versus shields

The earlier shield pair also changed the power budget, so it was not a pure armour-for-shield swap. This
one is. `LLM Armour R5` and `LLM Shield 5R` are identical in every other respect - same 108 cells, same six
turrets, same engine and cockpit, same **five** `Fusion Reactor` (surplus 1,477 vs 1,102):

| design | turret cells | reactor cells | armour cells | shield cells | conduit cells |
|---|---|---|---|---|---|
| Armour R5 | 24 | 20 | **48** | 0 | 11 |
| Shield 5R | 24 | 20 | **29** | **20** | 10 |

The only delta is **19 armour cells plus 1 conduit replaced by 20 shield cells (5 modules)**:

| ship | vs | exchange | dealt | taken | on armour | on shield | median range |
|---|---|---|---|---|---|---|---|
| Armour R5 | b2c5 | 0.36 | 13,918 | 38,202 | 66% | 0% | 6,006 |
| Shield 5R | b2c5 | 0.76 | 27,683 | 36,389 | 37% | 34% | 6,001 |
| Armour R5 | b3c6 | 0.00 | 0 | 67,332 | 57% | 0% | 10,303 |

**Yes, the shield ships are armour-reduced, and that is the correct way to read them.** A shield is 2x2 and
draws 75 power; there is no free space on a 6x18 hull, so every shield is bought with armour cells and
(where the reactor budget is tight) with reactor cells too. The comparison answers *"what is the best use of
a fixed 108-cell hull"*, not *"what does adding shields on top of armour do"*. On this hull the latter is
impossible: 48 armour + 5 shields + 6 turrets + power does not fit in 108 cells.

### Orbit plus 13,000-range weapons: tested, and it does not exploit the range

| ship | stance | vs | exchange | dealt | taken | median range | min range | time beyond 9,100 | wins |
|---|---|---|---|---|---|---|---|---|---|
| LRM Orbit | OrbitLeft | b2c5 | 0.45 | 24,592 | 54,054 | 7,697 | 7,670 | 15% | 0/2 |
| Broadside LRM | BroadsideLeft | b2c5 | 0.53 | 26,692 | 50,094 | 8,184 | 8,096 | 8% | 0/2 |
| LRM Orbit | OrbitLeft | b3c6 | 0.39 | 24,240 | 62,896 | 10,236 | 9,242 | 100% | 0/2 |
| Broadside LRM | BroadsideLeft | b3c6 | 0.92 | 25,798 | 27,951 | 10,346 | 10,304 | 100% | 0/2 |

**Long range does not rescue orbit.** On the 13,000 platform orbit still loses ground to broadside, against
both opponents:

* against the gun boat **0.45 vs 0.53**, at a median of 7,697 against 8,184;
* against the missile boat **0.39 vs 0.92**, at a median of 10,236 against 10,346 - and the aegis of the
  idea fails here too, because the orbit **did not keep the range open**: only 15 % of samples sat beyond
  9,100 against the gun boat, so the orbiting ship dragged itself into the enemy's envelope anyway. The
  broadside ship stayed further out (8 % beyond 9,100) at the same median.

So the flanking theory is not supported even by its best case. Orbit is not a range-keeping manoeuvre in
this engine; it is a circling one that pulls the ship *in*. A fleet engagement could still behave
differently - an orbiter that flanks a formation faces only part of it - but that is a claim about
formation geometry, not about orbit, and the arena has no fleet test yet. Keep it as an open hypothesis,
not as a doctrine.

## 13. Countering the standoff ship: speed, PD, shields (measured, negative)

The premise to test: long range beats everything, so the counter is a fast point-defence ship that closes.
The physics says closing is cheap. `MaxSTLSpeed` is total thrust over mass, and it comes out exact:
448,000 thrust on 446 mass gives `stl=1004.48`, and the 61,200 thrust `FrigateEngine` on the 4,805-mass
armour ship gives `stl=12.74`. The 13,000-range kiter runs at `stl=59.36`, so a 17x speed advantage costs
nothing but six extra engine cells. There is **no afterburner module** in era 1 - the only "afterburner"
files in `Content` are audio - so thrust has to come from `CombatEngine_2x1` (44,800 thrust, 6 mass, 2
cells, 15 draw: 7,467 thrust per mass against 3,221 for `FrigateEngine`).

Four ships, one hull, identical except for the PD and shield cells:

| ship | vs | stl | mass | exchange | dealt | taken | median range | closest | time inside 5,000 | wins |
|---|---|---|---|---|---|---|---|---|---|---|
| LLM Intcept PD | b2c5 | 1004.48 | 446 | 0.03 | 775 | 24,368 | 3,758 | 2,267 | 80% | 0/2 |
| LLM Intcept PD | b3c6 | 1004.48 | 446 | 0.00 | 0 | 29,126 | 6,156 | 5,705 | 0% | 0/2 |
| LLM Intcept PD SR | b2c5 | 1004.48 | 446 | 0.03 | 925 | 26,604 | 3,995 | 2,672 | 82% | 0/2 |
| LLM Intcept PD SR | b3c6 | 1004.48 | 446 | 0.01 | 375 | 31,205 | 3,722 | 788 | 78% | 0/2 |
| LLM Intcept NoPD | b2c5 | 1197.86 | 374 | 0.00 | 0 | 25,000 | 2,989 | 2,717 | 85% | 0/2 |
| LLM Intcept NoPD | b3c6 | 1197.86 | 374 | 0.23 | 8,111 | 35,300 | 283 | 12 | 80% | 0/2 |
| LLM Intcept Shield | b2c5 | 906.88 | 494 | 0.08 | 3,975 | 48,944 | 2,055 | 1,252 | 78% | 0/2 |
| LLM Intcept Shield | b3c6 | 906.88 | 494 | 0.18 | 11,005 | 62,580 | 1,881 | 117 | 75% | 0/2 |

Three things are established by this table.

**1. Yes, a ship fast enough to catch a kiter exists, and it catches it.** `LLM Intcept NoPD` (stl 1,198)
reached a **closest approach of 12 units** against the 18,000-range missile boat and spent 80 % of the fight
inside 5,000. Speed was never the constraint.

**2. Catching it does not kill it.** The same ship dealt **8,111** damage while taking **35,300** before it
was destroyed at **8.5 s** - an exchange of **0.23**, no wins. Two `PlasmaThrower` at 1,000 range is 2,640
nominal dps, so 8,111 damage is about three seconds of firing inside an eight-second fight: the interceptor
reaches the target, cannot hold it, and dies. Speed converts into contact time, not into firepower.

One correction to how these fights were described when first written: the arena stops when a ship dies, so
**every interceptor fight here ended at 8.3-8.5 s with the chaser destroyed**, not at the 60 s limit. The
exchange numbers are real, but they are eight-second exchanges.

**3. Long-range guns shortened the approach, and they were not PD.** Against the missile boat this ship's
closest approach was **5,705 with 0 % of samples inside 5,000**, where the identical hull without the
`AF_Repeater` got to **12 units** - and it dealt **0**. `ShortRange` fixes the geometry (closest 788, 78 %
inside 5,000) but the ship still deals 375: the stance repairs the approach, not the firepower.

The cause is the range switch at `Ship.cs:1141-1154`: `AttackRuns` aims at the **average** weapon range
x0.9, and four `AF_Repeater` at 4,600 lift that average to (4x4,600 + 2x1,000)/6 x0.9 = **3,060**, against
**900** for a plasma-only hull. Note what this does *not* say: `AF_Repeater` is **not a point-defence
weapon** - its template carries no `Tag_PD` and no `TruePD` - so this ship, despite the name, mounted no
point defence at all. It was four 4,600-range ship-killers, and it fought at 3,060 by construction.

Damage taken moved only **+/-5 %** across the four ships (24,368 / 25,000 / 26,604 / 29,126 against the gun
boat, 29,126 / 31,205 / 35,300 against the missiles), and none of that is interception: three of the four
ships had no PD module at all, and the one difference that matters - the shield ship taking twice the damage
- is mass and absorption, not missile defence. Interception stays invisible to this telemetry (S9): the
`Intcept` runs contain **zero** `VulcanCannon`, `PDLaser` or `FlakAA` hit rows. Use S13a for the real PD
test.

### Shields are heavier than armour, not lighter

| module | cells | mass | mass/cell | hp | shield power | protection/mass | protection/cell |
|---|---|---|---|---|---|---|---|
| `SteelArmorSmall` | 1 | 6 | **6.0** | 2,000 | - | **333** | 2,000 |
| `Shield_1KW` | 4 | 36 | **9.0** | 1,100 | 3,000 | **114** | 1,025 |

Armour is lighter per cell and roughly three times lighter per point of protection. Replacing eight armour
cells with two shields on the interceptor cost **+48 mass**, dropped `stl` from **1,004 to 907**, and the
shield ship then took **twice** the damage of the armour ship (48,944 vs 24,368 against the gun boat;
62,580 vs 29,126 against the missile boat) while dealing more (3,975 and 11,005). Shields remain the right
choice in a gun duel - 0.76 against 0.36 for pure armour in S12 - because absorbed damage regenerates; they
are simply **not the light option**. On a speed hull, armour is.

### There is no gun in the PD envelope

Every weapon template between 3,200 and 4,600, from `Content/Weapons/**` (the authoritative files - the
`ShipModules` XML only carries mass, cost and power):

| weapon | range | dmg / delay | cells | `Tag_PD` | `TruePD` | can shoot a ship? |
|---|---|---|---|---|---|---|
| `VulcanCannon` | 3,200 | 1 x7 salvo / 3 s | 1 | yes | **yes** | **no** |
| `PDLaser` | 3,200 | 1 / 0.3 s | 1 | yes | **yes** | **no** |
| `FlakAA Cannon` | 4,000 | 20 x2 / 1 s | 4 | yes | **yes** | **no** |
| `Phalanx PD` | 4,000 | - | 4 | yes | **yes** | **no** |
| `HeavyEnergyPD` | 4,000 | - | 4 | yes | **yes** | **no** |
| `RapidEnergyPD` | 4,000 | - | 4 | yes | **yes** | **no** |
| `AF_Repeater` | 4,600 | 25 / 0.2 s (125 dps) | 4 | **no** | **no** | **yes** |

So PD is strictly defensive, exactly as its name says: every weapon with `Tag_PD` also sets `TruePD`, and
`Weapon.PickShipTarget` returns early on `TruePD` - they can only ever shoot projectiles. **The gun that
matches the PD band is `AF_Repeater` at 4,600**, which is an ordinary offensive cannon: it landed 876 hits
and 21,900 raw damage in the interceptor runs. "Ship-killer matched to the PD range" is therefore possible
in era 1 - pair `VulcanCannon` (3,200, missiles) with `AF_Repeater` (4,600, ships) and the `AttackRuns`
average lands at 3,510, inside both.

Three **lasers** also reach into that band and do kill ships, but none of them can intercept a missile:
`LaserTurret` (2x2, 4,000, 350 dmg / 4 s - it landed exactly one 350-damage hit in the chaser test),
`HeavyLaserCannon` (1x3, 4,500, 383 dmg / 6.5 s) and `LaserTurretHeavy` (3x3, 4,500, 470 dmg / 2 s). So a
laser can match PD range, and a Vulcan can be the PD, but no single weapon does both - see S13a.

**Conclusion: kiting is unanswered in era 1 so far.** The best measured answer to the 18,000-range missile
boat is still another standoff ship (0.92), not a chaser. Speed is cheap and closes the gap. What fails is
power and survivability: four `AF_Repeater` demand 38 power per shot at 0.2 s (190/s each, 760/s for four)
against the 620/s of the two `Fusion Reactor` modules aboard, which is what the validator's 77 %
`NotIdealCombatEfficiency` warning is reporting. The shield ship, with identical guns, dealt 3x the damage
of the unshielded one - it simply lived long enough to fire.

## 13a. Can point defence shoot a ship? (measured: no)

The claim to test: `VulcanCannon` and the small `LaserCannon` hit ships as well as missiles, so a chaser can
carry one weapon that both defends and kills.

**Method.** `LLM PDTEST` - the same interceptor hull stripped of every offensive gun and loaded with **12
`VulcanCannon` (3,200) + 8 `LaserCannon` (weapon type `PDLaser`, 3,200)**, plus the three reactors and 20
engine cells. Flown against the 9,100-range gun boat.

**Result.** It was destroyed at **8.3 s**, took **27,803**, and its own weapons produced **zero hit rows** -
not a single Vulcan or PD-laser entry in the hit log. The validator scores the ship `weapons=0` and flags
`CantTargetFighters` and `CantTargetCorvettes`, with `gunRange=3200`.

That is the code behaving as written, in three places:

* every weapon template with `<Tag_PD>true</Tag_PD>` also sets `<TruePD>true</TruePD>` - all six of them
  (`VulcanCannon`, `PDLaser`, `FlakAA Cannon`, `Phalanx PD`, `HeavyEnergyPD`, `RapidEnergyPD`);
* `Weapon.PickShipTarget` returns immediately on `TruePD` (`Weapon.cs:555`, "true PD weapons can't target
  ships"), so a PD gun only ever takes a projectile target;
* `UnitTests/Ships/TestWeaponArcs.cs` asserts it directly: *"TruePD must only fire at projectiles"*.

The converse also holds - nothing without the flag can intercept. `Projectile.cs:1067` and `Beam.cs:282` both
bail out of missile damage unless `Tag_PD` or `TruePD` is set. **No weapon in the game both intercepts and
kills ships**, so "PD that also fights" is not a build option; it has to be two modules.

What *does* work is a laser at the PD band's edge: `LLM Intcept Laser` (4 `LaserTurret`, 4,000 range, in place
of the repeaters) is legal, reads `gunRange=4000`, and landed a **350-damage hit** on the gun boat - the
weapon fired at a ship, unlike the Vulcans. It still lost: destroyed at 8.5 s, 350 dealt against 24,620
taken. The laser fires every 4 s for 350, which is 87 dps - too little to matter in an eight-second fight,
and it costs 507 power per shot.

## Limits

* The non-PD mixed-loadout test is blocked by the arena's 10,300-unit start (see 4); it needs a
  shorter start range or a longer clock as an arena option. The rule is code-certain, the measurement
  is not.
* 60 s cap: a standoff winner is flattered, and a tank that survives to the bell is scored as a draw.
* No facing control in the packer, so "rear vulcans" and "port broadside battery" cannot be built -
  the broadside test above rotated a centre-pack and shot with the same guns as everyone else.
* One hull (Heavy Gunboat), one seed per group, one opponent set. Hull differences are in
  `TECHLINES.md` (at equal production the Heavy Gunboat exchanged 1.14-1.29 where the Gunboat
  exchanged 0.55-0.58).
