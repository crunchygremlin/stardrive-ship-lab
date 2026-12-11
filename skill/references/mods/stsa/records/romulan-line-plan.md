# Romulan line - plan (C9)

> Migrated 2026-12-10 from `~/Code/STSA-Ship` (deprecated; STSA = Star Trek: Shattered Alliance). Paths/numbers below may reference the original repo layout.

Romulan is the first race built with `scripts/stsa/race-brief.py` instead of by hand, and
the first measured against the static bench ladder (`records/benchmark-ladder.md`)
rather than against the mod's own ships.

## Theme - the ambush that arrives with too many tubes

Romulan is Militaristic **and** Eagle Eyed (aim 0.2 better than a Klingon's), has no
build-cost modifier, and its two cheap weapon families are already in the tree at
150 and 560: `romulan_disrupter_cannon` (2x2, 180°, 288 dps, 72/cell) and `torpedo`
(2x3, 45°, 3,322 dps, **554/cell** — the best value on its whole ladder until
`torpedo_bomb_mk1` at 4,480). So the line is a torpedo boat that arrives early and
refits often:

- **Tubes first**, six to eight of them, on a hull that is cheap enough to lose.
- **Disruptor cannons second**, 180°, as the flank answer; the 15° `disrupter_beam`
  is a bow lance only and is not the line's gun.
- **Free steel, free fighter shields.** `Rom_SteelArmorSmall` (1,476 hp) and
  `Rom_Fighter_Shield` (2,000 shield, 1 cell, 20 draw) are both unlocked at 0, and the
  1x1 shield is the best shield-per-cell the race has until the 10,450 canopy. Tile
  them before anything else.
- **Plasma is the knife-fight family** (`PlasmaThrower` 530, 1,120 dps at 800 range;
  Red at 1,280; Purple at 4,780). It arrives *after* the first tubes and is a
  short-range finisher, not the plan.
- Stance `ShortRange` while the battery is 45° tubes; `Artillery` from the 4,780
  `torpedo_bomb_mk1` (30°) and the heavier disruptor beams.

## The hull ladder

`python3 scripts/stsa/race-brief.py --race Romulan` (15 combat hulls, top 23,781):

| rung | hull | cells | role | note |
|--:|:--|--:|:--|:--|
| 0 | `Rom_V6GallantWing` | 44 | corvette | free, Militaristic; 8 E cells on two 1-wide rails |
| 150 | (refit) | | | `romulan_disrupter_cannon` — the first gun that bears off-axis |
| 380 | `Rom_Veles` | 184 | frigate | the first real hull; long thin nose, wide body |
| 560 | (refit) | | | `torpedo` 2x3 — the line's damage step |
| 600 | `V1 Starglider` | 74 | corvette | cheap torpedo boat; 2 tubes in the bow band |
| 1,280 | `Rom_Griffin` | 496 | battleship | the first big hull; Hveik (458) is the sister |
| 2,600 | `Rom_V32Killerhawk` | 256 | frigate | `torpedo_mk2` 2x4, 7,356 dps |
| 4,780 | `Rom_Noraxan` | 666 | capital | `torpedo_bomb_mk1` 2x5, 11,250 dps |
| 6,600 | `Rom_Dverix` | 514 | cruiser | second 6,600 hull |
| 11,280 | `Rom_Venator` | 1,328 | capital | |
| 14,781 | `Rom_ShadowWing` | 654 | battleship | Melak (560) is the sister |
| 23,781 | `Rom_DDeridex` | 1,924 | battleship | the top |

Two traps the brief prints for this race:

- **`Hull:` is `Romulan/V1 Starglider` — with a space.** The path form compiles and
  then fails at spawn, the same way `Cardassian/Car_Kimal` does.
- **Free fighters' shields are 1x1 and IO**, so they tile anywhere; there is no
  reason to run a Romulan hull at 0 with bare plate.

## Built and flown

Two ships, both in `designs/rom/` (the root of `designs/` stays the Klingon line), with
their layouts in `~/Code/STSA-Ship/specs/layouts/`. The Veles has been flown four times against the
ladder. The refits are the point: the first flight said "keep the hull, buy a grid",
not "the hull is wrong"; the fourth said "the grid was a magazine".

| step | design | rung | cells | build | record vs ladder |
|:--|:--|--:|--:|--:|:--|
| R0 | `LLM-V6 GallantWing mk1` | 400 | 44/44 | 218 | 0W 2D 2L — draws `Support Drone` twice (99.9/100), loses to `Captured Gunship` (33/100) |
| R1 | `LLM-Veles Talon mk1` | 560 | 184/184 | 1,053 | see below |

The V6's rung is **400, not 0**, and that is not a design choice: its only E cells
are two 1-wide rails at the hull edge, so the compiler has to relay power into them
and `BosonTransmiter` is a 400-reach node. A detached engine rail *is* a research
cost on any race — check `--fits` before assuming a free hull is a free rung.

### The Veles, four rounds

| round | change | record | what the log said |
|:--|:--|:--|:--|
| 1 | 4 tubes, 2x1 `CombatEngine_2x1`, 2 shields | 0W 0D 4L | `EngStatus Disabled` at t=10 s, 61% health held |
| 2 | 6 tubes, 14 `Rom_Fighter_Shield`, 2x2 `FrigateEngine` | 1W 1D 2L | health held 79-85%, but `Power` 2,110 -> 0 at t=10 s and the tubes fell silent after 9 volleys |
| 3 | two 2x2 `Fusion Reactor` blocks in the inner ring | 1W 0D 3L | same collapse: `Power` 0 by t=10 s, 66% health held |
| 4 | **bulkhead core**, 4 tubes, 2 plants apart, 2 Bridges, medium plate | 0W 0D 4L | fires (204k dmg vs the bomber) and lives 90 s (52% hull vs the frigate) — but loses modules, not hull |

Round 4's first flight measured the *old* ship: the arena loads designs from each
install's own `ShipDesigns` folder, and nothing links it to `designs/`. `bench.py
--spec` now copies the candidate into every install before it writes the spec
(`install_designs`), because "the refit got worse" is the worst possible false
reading.

Rounds 1-3 lost the ship to its own filler, not to drain. In round 3 (r1d--04) the
whole ship is dead by t=13.1 s: 12 armour tiles, 16 power plants, 5 tubes and the
Bridge all detonate in one tick, last modules `Command`, `BosonTransmiter` and a
`Fusion Reactor` at exactly 13.13 s. The inner filler was `NuclearReactorSmall` —
**200 hp, and a destroyed reactor explodes for 2,500 in radius 16**. Twenty-six of
them packed into a 4x9 core is a magazine; the ion cannon's 1,600-damage hit only
delivered the spark. Round 3's two `Fusion Reactor` blocks (1,400 hp, 4,500-damage
explosion, radius 48) sat inside that magazine as well.

Round 4 replaces the whole core with `Internal Bulkhead` (900 hp, no explosion),
moves the two Fusion plants to opposite ends, adds a second Bridge and thins the
battery to four tubes. Measured, tag `r1f-`:

- **The cascade is gone.** Zero filler-reactor deaths against the bomber in both
directions (rounds 1-3 lost 12-16 plants in one tick); three of the four remaining
plumbing `NuclearReactorSmall` die against the frigate's ion cannon.
- **The battery fires.** Vs the Medium Ancient Bomber: 22 torpedo shots, 16
  connected, 200,861 modified damage, plus 20 cannon shots at 3,024. Ordnance 400
  -> 90. Our hull ends at 62.4% (shield 85%) against its 93.8%. Timeout at 90 s:
  the bomber carries 587k hp + 509k armour + 341k shield, and a 560-rung frigate
  cannot chew through 1.4M in 90 s.
- **Hull % is not life.** The ship is declared destroyed at 97.8% hull in r1f--02,
after losing one Bridge, both cannons, both Fusion reactors and both relays: the
  ion cannon and the heavy disruptor kill *modules*, and enough modules is a
  mission kill at any hull percentage. Same in r1f--01 (62.4% hull, one Bridge,
  both cannons, three tubes and a Fusion gone).
- **The ion cannon is still a hard counter.** Vs the Ancient Frigate: 78 ion shots,
  61 connected, 140,233 damage; power 1,020 -> 0 from t=34 s to the end; **zero
  torpedoes launched** (400 ordnance untouched, one 8-shot cannon burst at t=3.8 s);
  both Bridges, all 12 engines and 21 plates destroyed; hull 52.4% at 90 s.
  Round 3 was dead at 13.13 s, so this is survival, not victory.

Why EMP cannot be answered at this rung: `EMPDamage` 1,250 per ion hit against 820
flow and 1,020 storage, and `EMPProtection` only exists on warp cores — 400 on the
2x2, whose tech (`warpcore_3x3`) is 12,150 research. A 560-rung hull has no answer
beyond not being where the ion cannon is pointing. With six ion shots a second and
1,250 power damage each, the tubes' `PowerRequiredToFire` 800 is unreachable for
the whole fight.

The ladder result is honest, not good: 0W 0D 4L on round 4. Do not read that against
round 2's 1W 1D 2L — the spec changed with it (three graded opponents then, this pair
now), so the W-D-L columns of different rounds are not the same question. The flight
logs are what to compare, and what changed is the kind of loss. Rounds 1-3 lost the ship to its
own filler in 13 seconds without firing on the frigate; round 4 holds the field for
90 s, spends 310 of 400 torpedoes and lands 204k damage on a 4,450-point bomber.
That is a working 560-rung frigate that is simply outclassed by the two ships the
band heuristic can find for it — not a broken one.

## Next steps

1. **Retire the Ancient Frigate as this rung's opponent.** It is a 4,570-rung event
   frigate whose ion cannon zeroes a 1,020-power grid, so both directions say the
   same thing about every 560 design. The Medium Ancient Bomber is still 8x the
   ship's pool; the honest ladder for this rung does not exist yet below it.
2. **Split the Bridges** if the rung is flown again: both died to the same ion
   cannon in r1f--03/04 while they sat side by side at x10-13. That is a two-line
   layout change and the only structural fault round 4 left.
3. **R2: the 150 refit** `LLM-V6 GallantWing Talon mk1` — two 2x2 cannons on the same
   44-cell hull (rung 150), the line's first off-axis battery.
4. **R3: the 600 Starglider** — two tubes in the bow band; check the 12x10 grid
   against `--fits` first, the bow is only two rows deep in places.
5. **R4: the 1,280 Griffin** — a 496-cell battleship at a frigate's research, the
   first hull that can carry the tubes *and* the 6,600 disruptor beam step later.

## Commands used

```bash
python3 scripts/stsa/race-brief.py --race Romulan                 # the brief this plan is built from
python3 scripts/stsa/shiplayout.py --new Romulan/Rom_Veles ~/Code/STSA-Ship/specs/layouts/LLM-Veles.layout
python3 scripts/stsa/shiplayout.py "~/Code/STSA-Ship/specs/layouts/LLM-Veles Talon mk1.layout" \
    --out "designs/rom/LLM-Veles Talon mk1.design"          # installs are private copies
python3 scripts/stsa/design-bill.py "designs/rom/LLM-Veles Talon mk1.design" --race Romulan
python3 scripts/stsa/build-bill.py "designs/rom/LLM-Veles Talon mk1.design" --race Romulan
python3 scripts/stsa/bench.py --spec "designs/rom/LLM-Veles Talon mk1.design" \
    --race Romulan --tag r1f- --out records/bench-rom.txt    # copies the design into all 4 installs
bash scripts/stsa/arena-parallel.sh records/bench-rom.txt 4 90 4
python3 scripts/stsa/aar.py --race Romulan --tag r1f-
```
