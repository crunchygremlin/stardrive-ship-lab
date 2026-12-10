# LLM Kestrel CV2 - wings only, near bracket, 5 game minutes

**44 flights**, one carrier held fixed, four wings as the only knob, eleven stock opponents drawn from
the Kestrel's own cost bracket, **300 s** a flight instead of 90 s. Written 2026-11-29 by the
`llm-ship-construction` procedure (§7b, §9). No era cap.

## What was held and what was moved

| element | value |
|---|---|
| carrier (fixed) | `LLM Kestrel CV2` - Terran/LightCarrier, 249 modules / 418 cells, 4 `Raider Bay`, 4 `ArmoredTurret` + 1 `ArmoredMissile` + 12 `MicroTorpedo`, 2 `Shield_10KW`, one `Sensor1x2` (70 k), flow 1,240 / demand 854, **ordMax 490**, `Artillery` |
| the knob | the wing: which `Terran/Shuttle` design the bays launch |
| opponents | 11, see the bracket below |
| clock | `STARDRIVE_COMBAT_SECONDS=300` (18,002 steps), `SECONDS_LIMIT=300` on the chunk driver |

Gate 1 on the carrier: completion 99 %, power 145 % coverage, weapons 20, `LowOrdnance` Minor,
`LowWarpTime` Critical (5,260 warp endurance; the arena never warps).

## The tech bracket

Cost is the bracket. The 28 stock Human carriers fall into three groups with a wide gap between them:

| bracket | cost | carriers |
|---|---|---|
| light | 2,927 - 3,511 | 5 x `Light Carrier mk1-a`/`mk2-a..d`, 5 x `HeavyCarrier mk1-a`/`mk2-a..c`, `HeavyCarrier mk3` |
| heavy | 7,679 - 9,244 | `Sparta-Class carrier` + 16 x `Heavy Carrier mk*` + 3 x `Hydra mk1-*` |
| super | 13,991 | `Perseverence SuperCarrier` |

The Kestrel is **3,153**, so its bracket is the light one: all ten of those opponents are within 12 %
of its cost, and the nearest heavy (`Sparta`, 7,679) is 2.4x it. This run flew the ten light carriers
plus `Sparta` as the bracket-edge control - the previous 28-opponent matrix mixed a 1.0x fight with a
4.4x one and averaged them.

Cluster placement: the carrier is a **shell** build (hull rung `LightCruiser`/`Light Carrier` at
`Cruisers` 1,200 -> reach 1,680; `ArmoredTurret` and `PowerConduit` from the shell entry at 50) with two
parts borrowed from measured clusters - `MicroTorpedo` (**ordnance**, reach 1,240) and `Shield_10KW`
(**defence**, reach 2,150). The design's whole reach is therefore **2,150**, the shield, and nothing in
it is above the shell band edge.

## The four wings (all 12/12 cells on `Terran/Shuttle`)

| tag | design | the one thing that differs | range | ordMax | ammoTime | Gate 1 |
|---|---|---|---|---|---|---|
| `k5-w1` | `LLM Wasp Interceptor` | baseline: 3 x `HVVulcanCannon` (1x2), 2 `Engine`, 1 locker | 3,100 | 25 | 59 s | SlowWarp Major |
| `k5-w1s` | `LLM Wasp Short` | `DefaultCombatState` `AttackRuns` -> `ShortRange`, nothing else | 3,100 | 25 | 59 s | SlowWarp Major |
| `k5-w2` | `LLM Wasp Duo` | 2 guns + 3 lockers instead of 3 guns + 1 (gun count / magazine) | 3,100 | 68 | 242 s | SlowWarp Major |
| `k5-hb` | `LLM Hammer Bomber` | 5 x `RocketLauncher` instead of cannon (gun rung) | 12,000 | 59 | 63 s | SlowWarp Major |

## The ladder, 11 flights a wing, 300 s each

`our wing` / `their wing` split comes from the `Carriers[]` block; the harness pins **both** sides'
hangars to the spec's wing, so every flight contains the same design on both carriers.

| wing | W-L-D | dealt | taken | ratio | our launches | our wing dealt | per launch | their wing dealt | our guns, last hit | their guns, last hit |
|---|---|---|---|---|---|---|---|---|---|---|
| `k5-w2` Duo | 0-0-11 | 1.85 M | 3.29 M | **0.56** | 76 | 0.05 M | 690 | 0.19 M | 118 s | 291 s |
| `k5-w1` Wasp | 0-0-11 | 1.86 M | 3.60 M | 0.52 | 73 | 0.07 M | 960 | 0.36 M | 167 s | 291 s |
| `k5-w1s` Short | 0-0-11 | 1.97 M | 4.40 M | 0.45 | 78 | 0.07 M | 900 | 1.14 M | 69 s | 290 s |
| `k5-hb` Hammer | 0-0-11 | 1.82 M | 4.55 M | 0.40 | 89 | 0.17 M | 1,910 | 1.43 M | 77 s | 290 s |

Median L: Duo 1.64, Wasp 1.79, Short 2.17, Hammer 2.24. One flight in 44 out-traded (Duo vs
`Light Carrier mk1-a`, 1.03).

## What 5 minutes changed

**1. The carrier's magazine, not the wing, is what the clock exposes.** `LLM Kestrel CV2` carries
490 ordnance; the stock light carriers carry 1,210 and finish a 300 s flight with 770 - 900 unspent.
The Kestrel is at 0.4 - 4.5 at the bell, and in three of the four arms it crossed into an empty
magazine at a median of **48 - 50 s**. The stock carrier's guns land their last hit at **290 - 291 s**;
the Kestrel's at 69 - 167 s. So two thirds of the flight is a hull that cannot shoot being worked
over - the same fight that reads 0.81 at 90 s reads 0.52 at 300 s because at 90 s the magazine nearly
covers the flight. `LowOrdnance` was already Minor on Gate 1; this is what Minor costs.

**2. The bay module out-sorties the bay count 15x.** Four `Raider Bay` launch 6.6 - 8.1 ships in 300 s
(1.6 - 2.0 per bay). One stock `FighterBay` launches 14 - 32 ships in the same flight, on the same
clock and the same pinned wing. Four designed bays against one stock bay lose the sortie count by 3 - 4x
overall and 8 - 16x per bay, which is the opposite of what bay count suggests and puts a floor under
what any wing can contribute from our side.

**3. Under this harness the wing is mostly a defensive knob.** Our wing is 3 - 10 % of our dealt
(0.05 - 0.17 M of 1.82 - 1.97 M) because we only ever get ~7 ships into the air. The identical design
on the stock carrier's `FighterBay` is 5 - 31 % of what we take, and it is the difference between the
best and worst arm: 0.19 M (Duo) against 1.43 M (Hammer). The wing choice moves our scoreboard mainly
by how much the enemy's copy of it hurts us.

**4. Still no kills.** 44 of 44 flights ended on the clock with both carriers alive, at 300 s as at
90 s. Carrier-versus-carrier remains an attrition measurement (M43).

**5. Wing verdicts.** The deep magazine wins: 2 guns + 3 lockers (Duo, 242 s of fire) beats 3 guns +
1 locker by 0.04 in ratio and deals 30 % less to the enemy's wing. `ShortRange` on the wing is the only
clean one-knob ablation in the set and it is a loss (0.52 -> 0.45, damage per launch 960 -> 900, our
guns dry at 50 s instead of 167 s): an interceptor's stance belongs on `AttackRuns`. The rocket bomber
is the worst arm despite the best wing damage per launch (1,910), because the same rockets on their
side out-damage everything 3.2x - 12,000 range is a gift to the carrier that launches 4x more often.

## Per opponent (dealt / taken, 300 s, one flight each)

| opponent | cost | Duo | Wasp | Short | Hammer |
|---|---:|---:|---:|---:|---:|
| Light Carrier mk1-a | 2,927 | **1.03** | 0.83 | 0.69 | 0.59 |
| HeavyCarrier mk1-a | 3,058 | 0.77 | 0.66 | 0.66 | 0.50 |
| HeavyCarrier mk2-a | 3,106 | 0.70 | 0.54 | 0.46 | 0.45 |
| Light Carrier mk2-a | 2,961 | 0.50 | 0.68 | 0.44 | 0.43 |
| HeavyCarrier mk2-c | 3,170 | 0.62 | 0.56 | 0.41 | 0.59 |
| Light Carrier mk2-d | 3,511 | 0.61 | 0.59 | 0.47 | 0.40 |
| Light Carrier mk2-b | 2,971 | 0.64 | 0.47 | 0.46 | 0.45 |
| Light Carrier mk2-c | 3,415 | 0.58 | 0.68 | 0.54 | 0.45 |
| HeavyCarrier mk2-b | 3,143 | 0.50 | 0.48 | 0.36 | 0.35 |
| HeavyCarrier mk3 | 3,285 | 0.48 | 0.44 | 0.42 | 0.36 |
| *Sparta-Class carrier* (edge) | 7,679 | 0.19 | 0.18 | 0.20 | 0.07 |

The bracket edge is a cliff, not a slope: every light carrier is a 0.35 - 1.03 exchange, and the one
carrier 2.4x the Kestrel's cost is 0.07 - 0.20 whatever the wing.

## Artifacts

```
spec      combat-data/arena-kestrel5.txt        (44 lines: carrier|opponent|tag|wing)
run       ROOT=/mnt/fire/sdrun-kestrel5 SECONDS_LIMIT=300 \
          bash /home/danny/Code/stardrive-ship-lab/scripts/tools/fly-chunks.sh combat-data/arena-kestrel5.txt 12 4
output    /mnt/fire/sdrun-kestrel5/inst{1..4}/combat-data/{arena,duel}-20261129-065052*.json
cost      wall 22.7 s for 4 chunks of 12 flights at 18,002 steps (sim 10.1 - 14.6 s a chunk)
designs   game/Content/ShipDesigns/Prototypes/LLM Wasp Short.design, LLM Wasp Duo.design
          (plus the existing LLM Wasp Interceptor, LLM Hammer Bomber, LLM Kestrel CV2)
```

For comparison, the 90 s generation was 5,400 steps and 16.3 - 17.9 s of sim per 28-flight chunk:
112 flights took ~19 s wall with four installs, 44 at 300 s took 22.7 s, because the chunk was cut
from 28 flights to 12. A 300 s corpus at the old chunk size is 3.3x the sim time per chunk.

## Next cell

The magazine is now the measured bottleneck on this carrier and it is one knob (knob 10, ordnance
depth): `LLM Kestrel CV2` carries 490 against the stock 1,210. Either more `OrdnanceLocker`-equivalent
cells or a gun that does not spend ordnance per shot - the `MicroTorpedo` flank battery is 10.5 a shot,
which is most of the drain. That is the flight that would make the 5-minute clock readable.
