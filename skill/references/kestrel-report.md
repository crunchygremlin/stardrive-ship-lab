# LLM Kestrel CV - a designed carrier against the stock Human set

Three hand-built generations flown against all **28 stock Human carriers**, four wings each,
**112 flights a generation** (336 total). Written 2026-11-29 by the `llm-ship-construction` procedure
(§7b, §9). No era cap; every part is in the installed tree.

## The designs

| gen | file | hull | modules / cells | bays | guns | flow / demand | stl | cost | Gate 1 |
|---|---|---|---|---|---|---|---|---|---|
| v1 | `LLM Kestrel CV.design` | Terran/LightCarrier | 275 / 420 | 4 `Raider Bay` | 7 `ArmoredTurret` + 1 `ArmoredMissile` | 930 / 818 | 37.8 | 3,076 | LowWarpTime Critical (no campaign warp endurance) |
| v2 | `LLM Kestrel CV2.design` | as v1 | 249 / 418 | 4 | 4 `ArmoredTurret` + 1 `ArmoredMissile` + 12 `MicroTorpedo` | 1,240 / 854 | 36.2 | - | LowWarpTime Critical, LowOrdnance Minor |
| v3 | `LLM Kestrel CV3.design` | as v1 | 230 / 418 | 6 | 4 `ArmoredTurret` + 1 `ArmoredMissile` + 12 `MicroTorpedo` | 1,240 / 876 | 45.0 | - | LowWarpTime Critical, LowOrdnance Minor |

Wings, hand-built on the `Terran/Shuttle` hull (12 cells each, `Role=fighter`):

| design | cells | fit | Gate 1 |
|---|---|---|---|
| `LLM Wasp Interceptor` | 12/12 | 3 x `HVVulcanCannon` (87 dps, 3,100) + reactor, conduit, cockpit, 2 `Engine`, 1 `OrdnanceLockerSmall` | SlowWarp Major only |
| `LLM Hammer Bomber` | 12/12 | 5 x `RocketLauncher` (80 dps, 12,000) + reactor, conduit, cockpit, 2 `Engine`, 2 `OrdnanceLockerSmall` | SlowWarp Major only |

`SlowWarp` is what the yard says about every fighter and about stock `Heavy Carrier mk1` too; it is a
strategic-layer warning with no bearing on an arena flight. `LowWarpTime` on the carrier is the same
kind of warning (5.5 k warp endurance) - the arena never warps.

## The evolution ladder

One knob per generation, same 112-flight matrix each time (28 opponents x 4 wings).

| gen | the knob | W-L-D | dealt | taken | dealt/taken | launches |
|---|---|---|---|---|---|---|
| v1 | baseline (armour in the flank columns) | 0-7-105 | 9.30 M | 16.62 M | 0.56 | 2,608 |
| v2 | 12 flank armour columns -> 12 x 1x3 `MicroTorpedo` | 0-2-110 | **13.68 M** | 16.93 M | **0.81** | 2,496 |
| v3 | 4 -> 6 `Raider Bay` (two turrets traded away) | 0-0-112 | 9.14 M | 16.71 M | 0.55 | 2,295 |

### What the ladder settled

1. **Carrier against carrier is attrition.** 110 of 112 v2 flights ended on the 90 s clock with both
   hulls alive. Damage a flight is 120-220 k against 0.9-1.2 M hulls. Win/loss is nearly empty as a
   signal; the dealt/taken ratio is the measurement.
2. **The flank battery is the damage knob.** `MicroTorpedo` (1x3, 3 power, 100 dps, 14,000) in cells
   that had been 1x1 armour: +47 % dealt and five fewer losses. The same cells with `IonCannon1x3`
   fail Gate 1 - demand 2,438 against 1,240 flow (51 % coverage, `LowWeaponPowerTime` Critical),
   because those 12 guns ask for 1,620 power.
3. **Bay count saturates.** Four bays already fill the sortie queue; six bays cut launches
   2,496 -> 2,295 and dealt 13.68 -> 9.14 M over the same 90 s. The 30 s `HangarTimerConstant`
   gates sorties, not the number of bays.

## v2 per opponent (4 wings pooled, 4 flights each)

Out-traded 11 of 28; the small and mid carriers lose the exchange, the heavy line and the two
super-carriers win it.

| opponent | dealt / flight | taken / flight | ratio | launches |
|---|---|---|---|---|
| HeavyCarrier mk1-a | 203 k | 85 k | 2.39 | 17 |
| Light Carrier mk1-a | 139 k | 64 k | 2.17 | 17 |
| Light Carrier mk2-d | 163 k | 96 k | 1.70 | 21 |
| Light Carrier mk2-c | 160 k | 101 k | 1.59 | 21 |
| HeavyCarrier mk2-a | 184 k | 122 k | 1.51 | 18 |
| HeavyCarrier mk2-c | 191 k | 127 k | 1.50 | 16 |
| Light Carrier mk2-b | 147 k | 99 k | 1.49 | 19 |
| Light Carrier mk2-a | 147 k | 102 k | 1.44 | 18 |
| Hydra mk1-a | 165 k | 119 k | 1.39 | 27 |
| HeavyCarrier mk3 | 200 k | 152 k | 1.31 | 18 |
| HeavyCarrier mk2-b | 173 k | 138 k | 1.26 | 19 |
| Heavy Carrier mk2 | 133 k | 196 k | 0.68 | 22 |
| Hydra mk1-b | 99 k | 147 k | 0.67 | 27 |
| Heavy Carrier mk4-a | 108 k | 163 k | 0.66 | 23 |
| Heavy Carrier mk5-b | 96 k | 147 k | 0.66 | 24 |
| Heavy Carrier mk4-b | 101 k | 154 k | 0.66 | 25 |
| Heavy Carrier mk4-c2 | 99 k | 155 k | 0.64 | 23 |
| Hydra mk1-c | 91 k | 142 k | 0.64 | 27 |
| Heavy Carrier mk4-b2 | 96 k | 165 k | 0.58 | 22 |
| Heavy Carrier mk4-a2 | 102 k | 178 k | 0.58 | 24 |
| Heavy Carrier mk1 | 105 k | 186 k | 0.56 | 23 |
| Heavy Carrier mk5-a | 91 k | 163 k | 0.56 | 24 |
| Heavy Carrier mk4-c | 92 k | 164 k | 0.56 | 24 |
| Heavy Carrier mk3 | 97 k | 187 k | 0.52 | 21 |
| Heavy Carrier mk4-d2 | 83 k | 170 k | 0.49 | 24 |
| Heavy Carrier mk4-d | 66 k | 174 k | 0.38 | 20 |
| Sparta-Class carrier | 41 k | 148 k | 0.28 | 21 |
| Perseverence SuperCarrier | 48 k | 388 k | 0.12 | 29 |

## Wings, damage per launch (v2 carrier corpus)

| wing | launches | wing damage | per launch | wing damage taken |
|---|---|---|---|---|
| `Rocket Scout` (stock) | 579 | 1.02 M | 1,764 | 0.90 M |
| `LLM Hammer Bomber` | 621 | 1.10 M | 1,771 | 0.95 M |
| `Vulcan Scout` (stock) | 714 | 0.70 M | 973 | 2.09 M |
| `LLM Wasp Interceptor` | 582 | 0.49 M | 840 | 0.99 M |

The designed bomber is level with the stock rocket wing. The designed interceptor loses to the stock
two-gun scout on one more gun, and three things differ at once (third gun, one locker instead of
three, the thruster dropped for that locker) - open, and the next wing experiment changes one of them.

## Artifacts

- specs: `combat-data/arena-kestrel.txt`, `arena-kestrel2.txt`, `arena-kestrel3.txt`
- data: `/mnt/fire/sdrun-kestrel`, `/mnt/fire/sdrun-kestrel2`, `/mnt/fire/sdrun-kestrel3`
  (`inst*/combat-data/arena-<stamp>.json` holds the pair rows, `Carriers[]` in each per-pair json the
  wing split)
- designs: `game/Content/ShipDesigns/Prototypes/LLM Kestrel CV{,2,3}.design`,
  `LLM Wasp Interceptor.design`, `LLM Hammer Bomber.design`
