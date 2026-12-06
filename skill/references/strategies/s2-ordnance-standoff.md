# S2 - ordnance standoff

strategy: S2
status: measured (E1 flown 2026-12-04) - the best strategy in the E1 field
concept: refuse contact. Buy the longest launcher the tree has and shoot from outside the other ship's envelope.

primary:   ordnance
secondary: defence
tertiary:  power (and the magazine, which is bought with cells, not research)

ratios (frigate, `LLM E1 Standoff`, 108 cells):

| cluster | cells | share |
|---|---:|---:|
| ordnance (6 x `LRMmk1`) | 24 | 22 % |
| magazine (2 x `OrdnanceLockerSmall`) | 2 | 2 % |
| defence (4 x `Shield_1KW` + armour) | 44 | 41 % |
| power (3 x `Fusion Reactor`) | 12 | 11 % |
| engines + command + conduit | 15 | 14 % |

why
- **Range is the one lever that beats tonnage**: the 18,000 launcher beats the 13,000 alpha ship
  (0.53), which beats the 9,100 brawler without being hit. The missile boat lands 100 % of its damage
  from beyond 8,000 in 24 of 25 fights. (ARCHETYPES §2, M5.)
- **The magazine is a cell budget, not research**: `ordMax 72` empties six `LRMmk1` in 22 s, so the
  first E1 change is two lockers (44 ordnance) in place of two armour cells - ammo time 21.8 s ->
  35.2 s on the same hull.
- **Defence is a time purchase**: four shields hold the flank the `BroadsideLeft` stance presents,
  and the ship's own damage is unchanged by them. (ARCHETYPES §11-12.)
- **The launcher hull scales while the gun hull does not**: adding cells to a gun cruiser buys more
  of the same 7,700-9,100 exchange; adding cells to a launcher cruiser buys more salvoes from outside
  every gun envelope.

ships

| rung | design | hull | cells | bill (locked) | status | E1 same-rung L |
|---|---|---|---:|---|---|---|
| frigate | `LLM E1 Standoff` | Terran/Heavy Gunboat | 108 | 2,410 (`MissileTurret` set) | flown | 1.37 (1/4) |
| frigate+ | `LLM Broadside LRM` | Terran/Heavy Gunboat | 108 | 2,410 | measured earlier: 0.92 vs `b3c6` | not in E1 |
| cruiser | `LLM E1 Missile Cruiser` | Terran/LightCruiser | 270 | 1,680 hull + 820 launcher node | flown | **0.00 (4/4)** |

research order (the picker's order, cheapest locked bill first)
1. `SpaceWeapons` 50 -> `RocketLauncher`; `MissileTheory` 380 -> `MissileLauncher1x3`.
2. `OrdnanceDevelopment` 500 + `LargeOrdStorage` 650 -> the launcher's ammo plumbing; `MissileTurret`
   820 -> `LRMmk1` (13,000). Lands `LLM E1 Standoff` at 2,410.
3. `Cruisers` 1,200 -> `Terran/LightCruiser` (reach 1,680). Lands `LLM E1 Missile Cruiser`.
4. `WarheadDevelopment` 800 -> the warhead step; `HeavyShields` 1,500 -> `Shield_10KW` for the next
   hull, not this one (3x3 does not fit the frigate wall).
5. `Fleet Supply` 500 -> the supply bay (logistics, not a combat rung).
6. `MicroTorpedo` 860 -> `MicroTorpedo` (14,000); no ship built yet - the next launcher rung after
   `LRMmk1` and the one that competes with `ArmoredMissile` (18,000).
7. `ArmoredMissile` at reach 2,410, one node up from the launcher set - the same bill, no extra
   research, and the ship E2 installs.

measured (E1 field, tag `e1` / `e1bench`, arena `arena-20261204-071817.json`)
- `LLM E1 Standoff`: same-rung 1.37 median, 1 of 4 won. It beat the brawler 0.00 (killed it before it
  closed) and lost the return 1.73; it beat the gunline 0.68 / 0.78. vs `b2c5` 1.35 L / 0.24 W;
  vs `b3c6` 1.40 L / 0.93 L.
- `LLM E1 Missile Cruiser`: same-rung **0.00 median, 4 of 4 won**, and 0 damage taken in two of them.
  Beat the kinetic cruiser 0.00 / 0.50 and the beam cruiser 0.00 / 0.00. vs `b2c5` 0.00 / 0.00 W;
  vs `b3c6` 0.60 L / 0.54 L.
- Reading: at 108 cells the launcher line is a coin flip - the brawler closed and won the exchange in
  one seat, the launcher killed it before it closed in the other; at 270 cells it is a shutout. The
  frigate's limit is salvoes, not range: 6 launchers and 116 ordnance is 35 s of fire.

evolution
- **Next build is a bigger magazine, not a bigger gun**: the cruiser carries 18 x `LRMmk1` and 1,096
  ordnance; the E2 should trade 4-6 launchers for `OrdnanceLocker` blocks and re-fly the brawler
  pair. The mechanism to beat is the one loss: the brawler that closes.
- **The `ArmoredMissile` rung (18,000, 2,410) has not been flown in E1.** Install it as the third
  ship of the line once the picker would buy it - it is the same cluster and one node up.
- Re-open if `LRMmk1` range, `OrdnanceLocker` capacity or the shields move.
