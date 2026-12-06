# Tech strategies - what the evolution logs actually measured about research

kind: tech-strategies
scope: vanilla
sources: `evolution/TECHLINES.md` (360 flights), `evolution/KINETIC-WALK.md` (36 flights),
`evolution/FINDINGS.md` (b1-b5 breeding), `evolution/lessons.json` (operator means),
`evolution/ARCHETYPES.md` §1 (production vs research), `evolution/FIELD.md` (cost columns).

A **ship strategy** (S1-S3) spends cells. A **tech strategy** spends research. The register keeps
them apart because they fail separately: a good fit on the wrong rung loses to a worse fit that
bought the right node.

## The instrument

`tools/techline.py rungs` walks the prerequisite closure of a champion's modules, rebuilds the ship
once per prefix with the best same-class part that budget can buy, and flies the ladder. That is how
"what does one more research band buy" was measured: same hull, same stance, same gun counts, only
the parts the technology changes. `report` writes `evolution/TECHLINES.md` and `techlines.json`.
The second instrument is the breeder's operator table (`lessons.json`), which prices the four moves
an operator can make to a losing design.

## The strategies

### T1 - buy the node, not the branch

**Rule:** pay the union of a design's part technologies once and stop; points above the weapon node
buy a different ship, not a better one.

- "Completion: 810 research is the whole price of this ship - the union of its parts' technologies,
  each paid once" (kinetic; missile 2,410).
- 710 extra research above the weapon node moved the exchange 1.15 -> 1.17: **+0.02** (ARCHETYPES §1).
- Corollary: a design whose bill is far above its gun rung is paying for armour, shields and plant,
  not for reach - price those as cells, not as tech.

### T2 - research arrives as a cliff, so buy the gun that names the rung

**Rule:** the ladder is flat below the weapon node and jumps at it. Spend the next block of research
on the node that changes the band, never on the nodes between.

- Kinetic: 12.90 -> 4.99 -> 1.46 -> 0.50 -> **0.22** across reach 0 / 400 / 530 / 1,400 / 1,830, and
  the top rung out-trades the 9,100 baseline (KINETIC-WALK).
- Missile: 100/360/810 research are all inside one standard error of each other (259 Elo span);
  2,410 research (`ArmoredMissile`, 18,000) is +291 Elo and 40-0 (TECHLINES).
- So the cheapest rung that "still trades like the champion" is the **lowest** rung, and the only
  step worth paying for is the one that crosses a range band. The 1,830 seam is a weapon seam
  (M35), which is why the last kinetic gun is worth more than the hull that follows it.

### T3 - production before research, at fixed tech

**Rule:** when a fit is weak but its band is right, buy tonnage (more of the same) before buying a
tech step.

- At 810 research, +143 production moved the exchange +0.86 (~**+0.5 per 100 production**); 710
  research above the node bought +0.02 (ARCHETYPES §1, tonnage curve 145 -> 288 production).
- The two are not substitutes: production adds cells of the same fight, research adds a band.

### T4 - steal range (the best breeding operator)

**Rule:** when a design stalls, swap its gun for the same-class gun one range band up, holding hull,
cells and counts.

- Mean gain **+0.30 over 3 tries** (0.25, 0.35, 0.30), the largest positive mean of any operator in
  `lessons.json`; every try was positive.
- It is the design-side application of T2: the loss is "outranged/stalemate", the knob is the gun.

### T5 - crossover (borrow the proven part)

**Rule:** when a design loses for no named mechanism, take the part the leader of the field mounts.

- Mean **+0.103 over 5 tries** (0.425, 0.25, -0.018, -0.018, -0.125) - second best, and the only
  other positive operator. Half the tries worked, so treat it as a coin flip with a good mean, not
  a fix.

### T6 - reach (speed) is a geometry repair, not a combat upgrade

**Rule:** add an engine only when the flight says "never closed"; it buys contact time, not
firepower.

- Mean **+0.049 over 4 tries** (0, 0.071, 0.018, 0.107) - positive but inside the noise floor.
- It also fails the completion gate when paid for with armour (`b1c4`, `b4c0`: six armour cells for
  one engine drops the hull under 75 %), and the chaser measured 0.23 with speed and still died at
  8.5 s (ARCHETYPES §13). Speed closes the gap; it does not win the exchange.

### T7 - more guns is the trap

**Rule:** do not answer a loss with another mount. It is the only operator with a negative mean at
every loss cause.

- Stalemate: **-0.012 over 7 tries**; outgunned: **-0.146 over 2 tries**.
- Mechanism: a mount costs armour or a reactor and does not change the band, so it makes the same
  fight slightly worse (M10's 3x3 vs 2x2 is the same finding at cell level).

### T8 - tech reuse is the corridor, and the off-path budget is the tax

**Rule:** buy rungs whose closures overlap; each rung's marginal should be small. Count the
dead-end nodes rather than the design count.

- The breeder's reuse column is exactly this ratio: the kept missile line reads 1.04-1.12, the
  Gunboat branch 0.61-0.79, and the low-reuse branch is the one that died.
- Measured on vanilla: 170 priceable Human designs are bought out of **68 techs**, and only **22**
  (16 % of the sticker spend) sit off the top ship's path. The set is a corridor, not a tree.
- Budget rule from the core skill: an off-path allowance per rung of about that rung's own bill,
  and essential roles (bomber, carrier, troop, station) scheduled late, because a role-opening rung
  is the largest detour a line can take.

### T9 - a hull rung is not a tech upgrade; buy the gun before the hull

**Rule:** step hulls only when the gun available at that reach is not a step down.

- The 1,680 cruiser (`MagneticTurret_2x2`, 7,700) scored **0.65** where the 1,830 frigate
  (`DualMassDriver_2x5`, 10,500) scored **0.22** - 18 short guns do not buy back 2,800 of range
  (KINETIC-WALK). `Cruisers` 1,200 is real research, but it is a hull, not a band.
- The E1 field repeats it: the 270-cell kinetic cruiser beat the beam cruiser and lost to the
  13,000 launcher cruiser; the hull did not rescue the gun (M42).

### T10 - the installed ship set is the research plan

**Rule:** control the picker by what is in `ShipDesigns`, in bill order.

- `UseShipTechProgression` sorts researchable designs by their **locked** bill and researches the
  cheapest ship's techs; a design two hull techs out is filtered out entirely
  (`Ship_Game/AI/Research/ShipTechProgresion.cs`). The picker's research order is therefore the
  ship list's ascending bill, and one cheap design undercuts the whole plan.
- The picker chooses by cost, not by strength (`PickShipToResearch.FindCheapestShipInList`), so the
  plan has to be cheap as well as ordered: the design the AI fields is the cheapest buildable one, and
  that is what the next research block is spent to reach.

## How the ship strategies use these

| ship strategy | tech strategies it relies on | note |
|---|---|---|
| S1 kinetic wall | T1, T2, T3, T8, T9 | 810 buys the whole fit; the last gun at 1,830 beats the hull at 1,680 |
| S2 ordnance standoff | T1, T2, T4, T8 | 2,410 is the cliff; `ArmoredMissile` is the same bill, one node up |
| S3 beam gunline | T1 (fails T2) | 1,200 buys a 6,300 gun that names no band the fight happens in |

## What the logs do not have

- **Research and production are confounded in the ladders.** Every higher rung also carries better
  parts, so the ladder measures the pair. Separating them needs rungs held at one tech level and
  rebuilt at two gun counts - not flown.
- **No off-path experiment.** The 22-node / 16 % figure is a census of the design set, not a flight
  that bought a detour and measured the delay.
- **No fleet-priced research.** One hull per side means "buy the cheapest rung that trades" is
  measured in duels; the field's own note says two kinetic hulls cost less than one missile ship
  and the arena cannot see it.
- **The operators are 1-7 tries each.** T4 and T5 clear the noise floor; T6 and T7 are signals.
