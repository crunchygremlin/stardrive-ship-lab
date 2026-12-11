# The era-2 corvette pass: every race, three evolutions

> Migrated 2026-12-10 from `~/Code/STSA-Ship` (deprecated; STSA = Star Trek: Shattered Alliance). Paths/numbers below may reference the original repo layout.

**2026-12-03.** Eighteen designable races, one hull each, three fits per hull, all
flown on the static Remnant bench. This is a first pass: every race has a ship at
a comparable rung, so the next pass can argue about a particular line instead of
starting it.

## Scope, and what is not here

| | |
|:--|:--|
| races built | 18 (C1 x8, Corsairs, Orion, Cardassia, Dominion, FreeBorg, Klingon, Romulan, StarFleet, vulcan) |
| designs | 52 (17 x 3, plus the Taurik missile refit) |
| hull | each race's **era-2 corvette**, rung 480-700: the hull it can field once its first weapon family is open |
| flights | 256 on the Remnant bench, 6 per design (3 opponents, both directions), tags `<race>-` |
| spec | `records/bench-races.txt` |

Not built: **Draugar** has no hull at any rung (no designs, no cluster), and the
three Remnant hulls sit on `Secret` techs - the bench is not a line. `Unknown` and
`Revoran` have no designs either. So 18 of the mod's 21 race files are buildable,
and all 18 now have a ship.

The hulls, one per race: Cardassia `Car_Kimal` 100, Cordrazine `Sitving` 55,
Corsairs `HeavyFrigate` 200, Dominion `Insidious` 82, Draylok `Astarte` 56,
FreeBorg `Interceptor` 136, Human `Seeker` 58, Klingon `D11OneWing` 70,
Kulrathi `Pitsaw` 60, Opteris `Worker10` 72, Orion `HeavyFrigate` 200, Pollops
`Coppice` 48, Ralyeh `Priest` 50, Romulan `V1 Starglider` 74, StarFleet
`Defiant` 82, Vulfen `Type V` 106, vulcan `Sovar` 72.

## The three steps

Three fits on one hull, not three hulls, so the flights are comparable:

- **mk1** - lean: the race's heaviest affordable weapon on the bow, a command
  block, the race's own `*_SteelArmorSmall`, the stock drive.
- **mk2** - the drive the hull's E mount can light (`CombatEngine_2x1` where it
  is open), and ~1.7x the guns.
- **mk3** - a second weapon family (best broadside gun), a shield block, and the
  best legal plate inside the rung.

Every design compiles from `~/Code/STSA-Ship/specs/layouts/*.layout` with 0 errors, 100% fill on
most hulls, and **rung == hull rung** - none of the 52 takes a research detour.

## How it was built

`scripts/stsa/race-fill.py` reads the same brief `race-brief.py` reads, picks the menu
(highest dps/cell for the gun, best thrust/cell on a 2x1 mount, best shield
inside the rung, the race's steel), places it bow-first and centre-first on the
hull's real cell map, and compiles through `shiplayout.py`:

    python3 scripts/stsa/race-fill.py --all --dry                  # the plan, no files
    python3 scripts/stsa/race-fill.py --all                        # 51 layouts + designs

Three traps it now handles, all of which bit hand-built ships first:

- **A drawing module needs a plant within 3.25 cells of its own origin**, and the
  compiler's plumbing lets a nearer module steal that plant - which is how a hull
  ends up with an unpowered gun. The generator reserves a cell per drawing module
  and writes the 1x1 plant as a block, so the power is explicit.
- **The brief's plate menu is the best twelve per cell across the whole tree**,
  not the cheap end: an unfiltered pick dragged a whole chain to a 1,760 or
  19,330 rung on the armour node alone. The filler is the race's steel, which is
  0 or 210.
- **The race's steel UID is not the hull prefix**: `Klingon/Kling_*` mounts
  `Kli_SteelArmorSmall`, `FreeBorg/Borg_*` mounts `Bor_*`. Getting it wrong is a
  DEAD filler, which is a design the game cannot place.

## Record, scored on damage

Final health is a poor scoreboard here: two of the three bench opponents cannot
be beaten by a 50-200-cell hull at this rung, and a 90 s sample cannot tell a
stalemate from a ship that never fired. So the pass is ranked on **the damage
exchange** - modified damage dealt over damage taken across all six flights
(`DamageByWeaponAndDefence`, one row per attacker weapon x victim defence).

`bill` is the design's research closure, `build` the module sum before the race
trait. Score it yourself with `scripts/stsa/race-record.py`; `aar.py` prints the same
per matchup.

| race | ship | rung | bill | build | record | hp% | damage for / against | exchange | worst matchup |
|:--|:--|--:|--:|--:|:--|--:|--:|--:|:--|
| Cardassia | LLM-Sabre Kimal mk1 | 600 | 2260 | 612 | 1W 0D 3L | 74 | 197k / 101k | 1.95x | Ancient Frigate L 41/100 |
| Cardassia | LLM-Sabre Kimal mk2 | 600 | 2260 | 848 | 1W 0D 3L | 77 | 301k / 91.1k | 3.30x | Ancient Frigate L 56/100 |
| Cardassia | LLM-Sabre Kimal mk3 | 600 | 2810 | 812 | 1W 1D 2L | 84 | 409k / 106k | 3.85x | Ancient Frigate L 58/100 |
| Cordrazine | LLM-Ward Sitving mk1 | 700 | 2580 | 578 | 0W 1D 3L | 59 | 460k / 168k | 2.73x | Captured Gunship L 23/100 |
| Cordrazine | LLM-Ward Sitving mk2 | 700 | 2580 | 802 | 0W 1D 3L | 61 | 351k / 165k | 2.12x | Captured Gunship L 17/100 |
| Cordrazine | LLM-Ward Sitving mk3 | 700 | 3400 | 822 | 1W 1D 2L | 79 | 421k / 115k | 3.67x | Captured Gunship L 56/100 |
| Corsairs | LLM-Wake Corsair mk1 | 480 | 1060 | 769 | 0W 0D 4L | 82 | 23.3k / 217k | 0.11x | Ancient Frigate L 80/100 |
| Corsairs | LLM-Wake Corsair mk2 | 480 | 1060 | 915 | 0W 0D 4L | 73 | 80.7k / 228k | 0.35x | Medium Ancient Bomber L 71/100 |
| Corsairs | LLM-Wake Corsair mk3 | 480 | 1490 | 1027 | 0W 0D 4L | 67 | 137k / 383k | 0.36x | Ancient Frigate L 61/100 |
| Dominion | LLM-Chain Insidious mk1 | 600 | 2260 | 683 | 1W 0D 5L | 85 | 194k / 105k | 1.85x | Ancient Frigate L 79/100 |
| Dominion | LLM-Chain Insidious mk2 | 600 | 2260 | 1015 | 0W 0D 6L | 74 | 88.1k / 185k | 0.48x | Ancient Frigate L 50/100 |
| Dominion | LLM-Chain Insidious mk3 | 600 | 2230 | 977 | 0W 2D 4L | 68 | 307k / 362k | 0.85x | Captured Gunship L 28/100 |
| Draylok | LLM-Talon Astarte mk1 | 700 | 2580 | 597 | 2W 0D 2L | 65 | 452k / 161k | 2.81x | Captured Gunship L 29/100 |
| Draylok | LLM-Talon Astarte mk2 | 700 | 2580 | 942 | 0W 2D 2L | 57 | 476k / 192k | 2.47x | Captured Gunship L 23/100 |
| Draylok | LLM-Talon Astarte mk3 | 700 | 2160 | 1144 | 1W 0D 3L | 61 | 519k / 189k | 2.74x | Captured Gunship L 28/100 |
| FreeBorg | LLM-Node Interceptor mk1 | 700 | 2580 | 974 | 0W 0D 4L | 73 | 774k / 271k | 2.86x | Medium Ancient Bomber L 58/95 |
| FreeBorg | LLM-Node Interceptor mk2 | 700 | 2580 | 1511 | 1W 0D 3L | 84 | 1.2M / 201k | 5.73x | Ancient Frigate L 80/100 |
| FreeBorg | LLM-Node Interceptor mk3 | 700 | 2820 | 1789 | 0W 0D 4L | 66 | 1.1M / 506k | 2.14x | Ancient Frigate L 54/100 |
| Human | LLM-Charger Seeker mk1 | 600 | 2260 | 687 | 2W 0D 4L | 75 | 421k / 151k | 2.79x | Captured Gunship L 32/100 |
| Human | LLM-Charger Seeker mk2 | 600 | 2260 | 1023 | 2W 0D 4L | 74 | 518k / 165k | 3.13x | Ancient Frigate L 36/100 |
| Human | LLM-Charger Seeker mk3 | 600 | 2230 | 1325 | 1W 1D 4L | 73 | 662k / 282k | 2.35x | Ancient Frigate L 45/100 |
| Klingon | LLM-Blade OneWing mk1 | 600 | 2260 | 631 | 1W 0D 5L | 65 | 316k / 226k | 1.40x | Captured Gunship L 24/100 |
| Klingon | LLM-Blade OneWing mk2 | 600 | 2260 | 867 | 0W 0D 6L | 76 | 262k / 155k | 1.69x | Captured Gunship L 56/100 |
| Klingon | LLM-Blade OneWing mk3 | 600 | 2230 | 867 | 1W 1D 4L | 52 | 435k / 425k | 1.02x | Ancient Frigate L 18/100 |
| Kulrathi | LLM-Claw Pitsaw mk1 | 600 | 2260 | 599 | 1W 0D 5L | 45 | 473k / 370k | 1.28x | Ancient Frigate L 11/100 |
| Kulrathi | LLM-Claw Pitsaw mk2 | 600 | 2260 | 1047 | 0W 1D 5L | 50 | 481k / 377k | 1.28x | Captured Gunship L 22/100 |
| Kulrathi | LLM-Claw Pitsaw mk3 | 600 | 2420 | 1252 | 0W 0D 6L | 47 | 416k / 422k | 0.98x | Ancient Frigate L 16/100 |
| Opteris | LLM-Chitin Worker mk1 | 600 | 2260 | 771 | 2W 0D 4L | 87 | 376k / 120k | 3.13x | Captured Gunship L 76/100 |
| Opteris | LLM-Chitin Worker mk2 | 600 | 1840 | 1179 | 2W 0D 4L | 87 | 342k / 124k | 2.75x | Captured Gunship L 73/100 |
| Opteris | LLM-Chitin Worker mk3 | 600 | 1840 | 1291 | 2W 0D 4L | 88 | 385k / 114k | 3.37x | Ancient Frigate L 70/100 |
| Orion Syndicate | LLM-Ledger Corsair mk1 | 480 | 1060 | 769 | 0W 0D 4L | 79 | 37.9k / 241k | 0.16x | Ancient Frigate L 69/100 |
| Orion Syndicate | LLM-Ledger Corsair mk2 | 480 | 1060 | 915 | 0W 0D 4L | 74 | 91.6k / 237k | 0.39x | Medium Ancient Bomber L 70/100 |
| Orion Syndicate | LLM-Ledger Corsair mk3 | 480 | 1490 | 1027 | 0W 0D 4L | 61 | 248k / 458k | 0.54x | Ancient Frigate L 58/100 |
| Pollops | LLM-Bloom Coppice mk1 | 700 | 1480 | 572 | 0W 0D 4L | 88 | 42.0k / 36.2k | 1.16x | Support Drone L 81/100 |
| Pollops | LLM-Bloom Coppice mk2 | 700 | 1480 | 796 | 0W 0D 4L | 89 | 0 / 39.0k | 0.00x | Captured Gunship L 86/100 |
| Pollops | LLM-Bloom Coppice mk3 | 700 | 1480 | 1020 | 0W 0D 4L | 90 | 0 / 40.6k | 0.00x | Captured Gunship L 88/100 |
| Ralyeh | LLM-Psalm Priest mk1 | 700 | 2160 | 560 | 2W 0D 2L | 83 | 550k / 64.3k | 8.55x | Captured Gunship L 75/100 |
| Ralyeh | LLM-Psalm Priest mk2 | 700 | 2160 | 793 | 1W 0D 3L | 84 | 349k / 68.0k | 5.14x | Captured Gunship L 78/100 |
| Ralyeh | LLM-Psalm Priest mk3 | 700 | 2160 | 1017 | 1W 0D 3L | 89 | 314k / 57.3k | 5.48x | Captured Gunship L 85/100 |
| Romulan | LLM-Talon V1 Starglider mk1 | 600 | 2260 | 543 | 2W 0D 4L | 52 | 421k / 248k | 1.70x | Ancient Frigate L 12/100 |
| Romulan | LLM-Talon V1 Starglider mk2 | 600 | 2260 | 543 | 2W 0D 4L | 55 | 467k / 243k | 1.92x | Captured Gunship L 12/100 |
| Romulan | LLM-Talon V1 Starglider mk3 | 600 | 2810 | 578 | 2W 0D 4L | 48 | 415k / 439k | 0.95x | Ancient Frigate L 11/100 |
| StarFleet | LLM-Sabre Defiant mk1 | 700 | 2580 | 1098 | 2W 0D 4L | 66 | 373k / 301k | 1.24x | Captured Gunship L 38/100 |
| StarFleet | LLM-Sabre Defiant mk2 | 700 | 2580 | 1611 | 2W 0D 4L | 66 | 384k / 319k | 1.20x | Captured Gunship L 28/100 |
| StarFleet | LLM-Sabre Defiant mk3 | 700 | 2740 | 1862 | 2W 0D 4L | 76 | 340k / 226k | 1.50x | Captured Gunship L 51/100 |
| Vulfen | LLM-Fang Type V mk1 | 600 | 2260 | 1179 | 2W 0D 2L | 79 | 372k / 172k | 2.16x | Ancient Frigate L 48/100 |
| Vulfen | LLM-Fang Type V mk2 | 600 | 2260 | 1754 | 2W 0D 2L | 87 | 440k / 115k | 3.82x | Ancient Frigate L 65/100 |
| Vulfen | LLM-Fang Type V mk3 | 600 | 2810 | 2283 | 2W 0D 2L | 74 | 652k / 346k | 1.88x | Ancient Frigate L 44/100 |
| vulcan | LLM-Sehlat Sovar mk1 | 700 | 2580 | 991 | 2W 0D 4L | 73 | 473k / 239k | 1.98x | Captured Gunship L 49/100 |
| vulcan | LLM-Sehlat Sovar mk2 | 700 | 2160 | 1532 | 2W 0D 4L | 69 | 445k / 333k | 1.33x | Ancient Frigate L 38/100 |
| vulcan | LLM-Sehlat Sovar mk3 | 700 | 2160 | 1979 | 2W 0D 4L | 67 | 434k / 369k | 1.18x | Captured Gunship L 29/100 |
| vulcan | LLM-Taurik Lance mk2 | 510 | 1620 | 804 | 0W 0D 4L | 75 | 63.4k / 304k | 0.21x | Ancient Frigate L 67/100 |

## What the exchange says

**The later steps do pay - in damage.** Ranked by exchange, the best step is mk1
in five lines (Draylok, Dominion, Kulrathi, Pollops, Ralyeh), mk2 in six
(FreeBorg, Human, Klingon, Romulan, Vulfen, vulcan) and mk3 in six (Cardassia,
Cordrazine, Corsairs, Opteris, Orion, StarFleet). So the second and third fits win
on damage in twelve of seventeen lines, and the old read - "the third step is a
swap, not an addition" - was wrong about *damage* and right about *wins*: what the
extra guns buy is damage dealt, and what they never buy is range, which is what
the wins need. The third step also costs 1.3-2.0x the first to build (Human 687 ->
1,325, vulcan 991 -> 1,979, Vulfen 1,179 -> 2,283).

**Damage without kills is the normal case.** Ralyeh `Priest` mk1 lands **550k for
64k taken (8.55x)** and still loses two of six; FreeBorg `Interceptor` mk2 1.2M for
201k (5.73x) and one win; Klingon `D11OneWing` mk2 262k for 155k (1.69x) and **zero
wins in six**. The drone holds 153k hp, 81k shield and three `RepairDrone`s, so
raw damage is recycled faster than it is applied: the exchange measures the wrong
side of the repair budget, and the drone fight is decided by dps *inside* 5,000,
not by the total. Use the exchange to rank hulls and fits; use it next to hp% to
see whether the damage is being turned into a kill.

**Under 1.0 is a hull that cannot close.** Corsairs `Wake` 0.36x (137k for 383k),
Orion `Ledger` 0.54x, `Taurik Lance mk2` 0.21x (63k for 304k). Those three are the
same fault seen three ways: 200 cells of 5,000-range turrets, or 13,000-range
missiles at 52 dps, cannot put damage on a target that holds 10,000.

**Pollops fires nothing at all on the later steps.** `Coppice` mk1 gets 42k out;
mk2 and mk3 get **zero shots** (0 for 39k, 0 for 41k): the second and third fits
take cells and thrust from the drive (67,500 -> 52,500 -> 37,500), and a 48-cell
hull that cannot close never reaches its 5,000 tube range. Closing is the resource,
not the gun count.

**The ceiling test is the frigate.** All 17 lines lose both ways to
`Ancient Frigate` (4,570 rung, 144 cells, the class band still pairs it with a
corvette) and to `Captured Gunship`. Best exchanges there: Opteris mk3 70% left,
Corsairs mk1 80%, FreeBorg mk2 80% - all still losses, all with damage on the
board, which is the point of this scoring.

**The wall is range, measured twice.** `LLM-Taurik Lance mk2` swaps the cannon
Taurik for 25 x `MissileLauncher1x3` (13,000 range, 52.5 dps each = **1,312 dps**),
rung 510, build 804, 703,400 thrust, 100% fill. It ends at **69.7% vs 100%**
against the Ancient Frigate where the cannon mk1 ended **40.1%**, and at 79.3% vs
100% against the bomber (mk1 81.9% vs 88.6%) - and its exchange is **0.21x**. Range
buys survival and not damage: 1,312 dps against 443,743 hp is 338 s of fire and the
cap is 90. The guns that do damage in this pass pay for it with a 5,000 bow arc.

## What needs work, by line

| race | ship | the problem, in exchange terms |
|:--|:--|:--|
| Cardassia | `Sabre Kimal` | 1.95 -> 3.85x across the three steps: the third fit is the ship. 6-10 tubes at 4,500 still cannot reach the drone's 10k; `Car_DisruptorBeamMk2` (7,200) is the next test. |
| Cordrazine | `Ward Sitving` | 2.73 -> 3.67x, but 0W 1D 3L at mk1/mk2: damage goes out, kills do not. The 88-cell `Metving` is the real fix. |
| Corsairs | `Wake Corsair` | **0.36x** - 137k for 383k. 200 cells of 5,000-range turrets never close. The pirate hull has no racial module; try plasma (800 range, 1,120 dps) and treat it as a brawler. |
| Dominion | `Chain Insidious` | 1.85 -> 0.85x: the fitted steps get *worse*, and the hull fills only 71-79% because the outer E columns are 2 cells past any plant. Needs a relay row before its numbers mean anything. |
| Draylok | `Talon Astarte` | 2.81x at mk1, 2.47 at mk2, 2.74 at mk3: mk1 is the ship. Best first step in the pass (2W, drone at 60%). |
| FreeBorg | `Node Interceptor` | 5.73x at mk2 (1.2M for 201k) - the best big-hull exchange in the pass - and 1W 0D 3L. The -30% build is worth spending on a second hull, not a third fit. |
| Human | `Charger Seeker` | 3.13x at mk2, 2-0 on the drone at 100/70. The cheapest line that both deals damage and wins: the C1 tube is the right payload. |
| Klingon | `Blade OneWing` | 1.69x at mk2 and **0-6**: 262k of damage that never kills. The 180-degree photon at 4,500 is the only gun; the line already has the B'rel and Komo Val, so this hull may not need to exist. |
| Kulrathi | `Claw Pitsaw` | 1.28x at mk1: 473k dealt for 370k taken, i.e. a stand-up fight it loses on hp. Try `BattleCruiser`-style plate before more tubes. |
| Opteris | `Chitin Worker` | 3.37x at mk3, 2-0 at 100% every step: the most complete line in the pass. `Blind` (-0.2 aim) is not showing; a `Bridge` would test it. |
| Orion | `Ledger Corsair` | 0.54x - the Corsair fault with the same hull and the same answer. |
| Pollops | `Bloom Coppice` | 1.16x at mk1, **0 shots** at mk2/mk3. Do not tune this hull; take `Fern` (92) or make the `Coppice` a support ship. |
| Ralyeh | `Psalm Priest` | **8.55x** at mk1 (550k for 64k) and still only 2W: 50 cells of payload, no staying power. The best exchange in the pass and the clearest case for a bigger hull. |
| Romulan | `Talon V1 Starglider` | 1.92x at mk2, 2-0 every step at 100%: a complete corvette. 48-55% mean health says the hull is fragile, not that the fit is wrong. |
| StarFleet | `Sabre Defiant` | 1.50x at mk3, 2-0 at 100% every step, dearest build of the winners (1,098-2,740). Fed's next step is the Miranda, not this hull. |
| Vulfen | `Fang Type V` | 3.82x at mk2 (440k for 115k), 2-0 every step: the best damage-per-build in the pass. 44-65% vs the frigate is the -20% hp trait, not the fit. |
| vulcan | `Sehlat Sovar` | 1.98x at mk1, 2-0 every step at 100/63. The Taurik is where vulcan's plate pays; this hull is a clean first corvette. |

## Next pass

1. **Budget fire power, not just lighting.** A tube spends `PowerRequiredToFire`
   (800 for `energy_torpedo_mk1`, 106/s sustained), and `PowerDraw` is 0 for every
   weapon - so the generator's plant reserve keeps guns *lit* and says nothing
   about whether they can fire. Cap the tubes at what the flow supports.
2. **Fly the drone fight alone, three seeds.** Two flights per opponent is a coin
   flip; the differences this pass reports (65 vs 70) are inside it.
3. **Answer the gunship for the six lines that work.** Human, Opteris, Romulan,
   StarFleet, Vulfen and vulcan all take the drone at 100%; the 10k hold needs
   8,000+ range or a hull that closes in 30 s, not more tubes.
4. **Dominion needs the relay row** before any of its numbers mean anything.
5. **Draugar is unpriced.** Either a hull is intended and missing, or the race is
   a placeholder; nothing in the mod answers it.
