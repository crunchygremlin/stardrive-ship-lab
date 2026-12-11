# Training logic - how a flight becomes a lesson (§12)

kind: procedure
topic: training corpus
scope: general
source: extracted verbatim from `../../SKILL.md` on 2026-12-10 (slim-pass); `SKILL.md` is the router and keeps a stub here. Edit this file, not a copy in SKILL.md.

The matrix (§ The learning matrix) says which knob is unknown. This says what a corpus must contain,
what a row must record, and what disqualifies it, in the order the evidence has to be gathered.

### 12.1 The corpus is human designs only

* Every node in a training corpus is authored by a human: stock `game/Content/ShipDesigns/**` with
  `Prototypes/` excluded. LLM-built and evolved designs are *subjects*, never inputs - a corpus of our
  own output teaches our own mistakes as if they were the world.
* Vet every node before it flies: no station or orbital defence, a real `Size`, and at least one weapon
  that can reach another ship. Of 1,326 stock designs, 1,041 survive that filter (`pool-human.json`).
* Coverage is counted in (hull, weapon family, defence kind) triples, not in designs: two ships on one
  hull with one weapon family teach one lesson between them.

### 12.2 One tech cluster, 20 % outside it

* A corpus is one cluster (see *Tech clusters*) with at most **20 %** of its nodes drawn from outside.
  One cluster keeps rows comparable - the same dials move - and the 20 % stops the corpus from
  memorising a single race's module map.
* Measured 2026-11-28: Cordrazine 160 + 32 from 10 other styles = **192 designs, 16.7 % outside,
  36,672 ordered pairs** (`pool-terran.json`, `spec-human.txt`).
* Ordered pairs, both seats: `a|b` and `b|a` are two rows. A corpus flown one way measures the map
  and the seat, not the ship.

### 12.3 Curriculum order

1. **Hull band** - one design per hull class per band, same weapons, so the hull is the only variable.
2. **Weapon cluster** - the beam and kinetic families inside one band (§ §3.1, M5, M21).
3. **Defence split** - shields against armour at equal cost, the cell M18 keeps failing to close.
4. **Support** - drain, PD, engines, only on a hull that already wins without them.
5. **Relic** - never as a training input; it is found, not bought, and moves three dials at once.

A rung only flies designs that cleared the rung below it; a corpus that mixes rungs cannot attribute.

### 12.4 The row a flight must write

A pair row without `attacker.hull`, `defender.hull`, `start range`, `first hit time`, `last hit time`,
`damage by weapon family` and a death/timeout outcome is a row that cannot teach: with a null weapon a
hit teaches nothing, and with no first-hit time the exchange has no shape. Damage rows join the flight
row on (flight id, time); an unjoined row is a lost lesson, not partial credit.

### 12.5 Budget: the harness decides, not the night

| mode | what it flies | measured cost |
|---|---|---|
| `arena` | up to 400 pairs on one map, one install | 46 s sim + 13 s write per 400 (6.7 pairs/s, 2026-11-28) |
| `arena`, 8 installs (`fly-chunks.sh`) | 3,200 pairs per batch | **99.3 /s and 83.0 /s** (25,600 flights in 258 s) |
| `matrix` (`shard-run.sh`) | one duel per process | ~30 s/pair, **2 /min** at 6 processes |

Corpus work goes through `fly-chunks.sh`; a single controlled pair goes through matrix. Plan capacity
from a rate measured the same day - the 36,672-pair corpus above is ~6 min at 100 /s, and the same
corpus in matrix mode is ~10 days.

**Instance width.** Six reflink installs is the widest clean configuration on this
machine (12 cores, 15 GB). Six instances hold ~11 GB and every chunk passes; eight push
~13 GB and every instance dies in empire setup with `NullReferenceException` at
`Empire.GetAssaultShuttleName`, which reads like a bad design but is memory pressure.
The 2026-11-26 ramp found the same ceiling from the other side: throughput flat at
~15.5/s from 1 to 6 instances, then 11.4/s at 8. Do not raise the width past 6 to go
faster; raise it only after `free -g` shows headroom during a full batch.

### 12.6 Acceptance: when a corpus is finished

* every ordered pair exactly once (`shard.py check`), no pair twice;
* every design appears at least twice as attacker and twice as defender;
* timeouts counted separately from deaths, and any pair with no damage re-flown before it is dropped;
* the artifacts travel with the run and telemetry is never hand-edited (§ 0.2).

### 12.7 What disqualifies a row

* a shared `blackbox.log` (two processes, one log) - the flight is dropped, not retried silently;
* `WARN unreachable` from the packer - the ship that flew is not the ship that was described, so the
  build is re-planned with another seed before it may enter a corpus (a 30-seed search found one clean
  layout at seed 12; see M41);
* a `NEVER-IN-RANGE` or Critical shipyard issue - the row measures the pre-combat check, not combat.
