# Role is the axis, success is the adjacency

Owner reframe (2026-11-27), in three parts:

> use role instead of hull, and use the role assignment logic in the game, not the shipyard.
> normally role includes hull.
> we don't need adjacency any more — maybe the adjacency is not physical distance to a battle but
> adjacency to the success of all the designs: a group of successful designs by module sig without
> role, looking at which module combinations tend to win, and those are adjacent.

So: a node is a **role + a pile + a stance**; the hull is implied by the role; the role is what the
game computes from the pile; and the edge that matters is **co-occurrence among winners**, not a
map. Design proposals are authored, not evolved and not exhaustively crossed.

## 1. Already enforced

- **Unlockable only.** `erapool.legal()` refuses modules no technology unlocks; 17 have no path, 2
  were flying. Pool: 162 nodes, 6 failed, `check` all zero.
- **Cost from the root.** `tech_parents()` inverts `leads`; `design_research()` charges each
  prerequisite tech once. Pool median 21,550, max 35,480, cheapest 6,210.
- **Attackers too.** `arena-spec.unlockable()` + `find_hull()` resolve spaced duplicates to their
  gated twins: 244 of 244 Terran AI designs pass.

## 2. Nodes: role, not hull

`ShipDesign.Role` is not the hull's role. `ShipDesign_Stats.InitializeCommonStats` sets it to
`HullRole`, then overwrites it with `new RoleData(this, modules).DesignRole`, which is a function of
the pile: surface-area shares of colony (any), troop bays + landing (>10%), bombs (>5%), fighter
hangars (>10%), supply/troop hangars (>10%), support modules (>10%), then a `fixRole` clamp onto the
hull role (gunboat/corvette → corvette, carrier → battleship, destroyer/frigate → frigate).

`tools/roleof.py` is that method, in Python, reading `enum RoleName` from source so the ordering is
never hardcoded:

```
python3 tools/roleof.py check     # the port against the Role= of every stock design
python3 tools/roleof.py pool      # hull role vs derived role across the pool
```

Measured: **1,778 of 1,807 stock designs (98.4%)** agree with their declared `Role=`; the 29
differences are the shipyard being wrong, e.g. Corsair/Draug slavers declared `troopShip` while
carrying fighter hangars, and the Ling line declared `frigate` while over 10% support modules.

**The honest caveat:** in the current 162-design pool every pile derives the same role as its hull,
because no pile carries a hangar, bomb, troop or colony module. So swapping the key from hull to
role changes nothing until authored designs include role modules. That is the point of doing it now,
while the key is cheap to change.

Role includes hull: a `capital` design is built on a capital hull, a carrier is a hull with hangars.
So `signature.py` now has `module_signature()` (pile only, no hull, no role) and
`role_signature()` (role + pile), and `signature()` stays hull-first only for older tools.

## 3. Edges: fights are a schedule, success is the structure

The duel graph has **no starting adjacency**. A design pair is adjacent because a spec put them on a
map, which is a statement about the schedule. `SCHEMA.md` already carries the fight graph (one
directed edge per flight); what was missing is the relation the net should actually learn.

`tools/success.py` measures it:

```
python3 tools/success.py --edges set.edges.csv --pool pool-full.json --win 0.6 --min-flights 3
```

Every winner is projected onto its pile with role stripped, then module pairs are ranked by

    lift = P(a and b in a winner) / (P(a) P(b))

support = number of winning designs holding both. Lift > 1 means the modules win together; lift < 1
means they are alternatives (a kinetic battery *or* a beam battery). Verified against a planted rule
on 810 synthetic flights: 44 designs cleared 60%, and the top pairs were the armour + kinetic gun
combination the rule rewarded (lift 2.3-2.8 against 1.0 for chance), while ubiquitous pairs
(Armour × Engine × Plant) sat at exactly 1.00.

This is what replaces geometric adjacency. A design never has to meet a design for its modules to be
adjacent to it.

**Stance is part of the key, not a footnote.** `signature.py` now parses `DefaultCombatState` and
exposes `stance_signature()` (`stance|module xN;...`) and `role_signature()` (`role|stance|pile`).
Winners are grouped by stance before the pairs are counted, because the same pile brawling at 600 and
kiting at 11,000 are different ships and mixing them would average the reason away. `success.py`
also reports the lift of each module *within* a stance, which is the direct measurement of "the stance
is why this signature works". On the planted-rule test the 44 winners split 15/15/14 across the three
stances and the per-stance tables already differ (BigCannon x Crystal Armor is 1.88 in Artillery,
1.75 in AttackRuns).

**Pairing fallback.** `arena-spec.py --match sig` walks `same pile + stance` -> `same pile, any
stance` -> `any design with the same role`. Measured on the current sets (244 AI attackers, 162 FULL
defenders): **244 matched at the role rung, 0 at either signature rung**, because the AI's piles and
the pool's piles never coincide. So today the chain is effectively "same role"; the signature rungs
start working the moment attackers and defenders come from one design space.

## 4. How many designs: authored, with enumeration as the floor

| what you enumerate | count |
|---|---|
| exact pile over the 21 types in use | 6.8 × 10^34 |
| one module free per axis at full budget | 55,036,800 per hull |
| stratified templates (family × count × plate × plant × engine × stance) | 589,680 over 7 hulls |
| flyable cut (plants/engines collapsed to classes, 4 gun counts) | ~3,000 signatures |

None of those is what we want to fly. The design space is written down instead - a proposal is a
role, a pile and a stance - and the builder and `erapool.py check` decide whether it is legal,
powered and fed. The stratified grid stays as the **floor**: if authored coverage leaves a hole (no
guided escort at 8k research, say), the grid fills it mechanically.

## 5. Cost-matched opponent

Pairing is by research points, not by outcome: K nearest defenders at hull rung ±1 (1,952 pairs for
244 attackers at K=8). When there is no signature to match on, fall back to any design with the same
role (`--match sig`), which is the widest useful set before cost is even considered. Equal budget leaves efficiency as the only edge, so the label is the exchange
ratio normalised by research cost rather than "who won". Measured asymmetry to absorb: attackers
median 7,120 points, defenders median 21,550, no defender below 6,210 while a third of attackers sit
under it - so the rule is *nearest*, not a hard band (bands leave 69 attackers unmatched).

## 6. Arrangement is still the mutation axis

A pile no longer determines the ship once placement is free. Two mechanisms, measured:

- **Seeded scatter** (`seed`/`slack` in `mkdesign`): complete ships are rare - Dreadnought 0/24
  seeds, Battleship 4/24, LightCruiser 2/24, Gunboat 6/24 - because scattering strands a 4×4 mount.
  Dead end for large hulls.
- **Mirror** (`mirror: true`): an isometry, so packed-and-powered stays packed-and-powered and only
  facing changes. Valid on 7/7 hulls (identity + mirror-x), 153/162 pool nodes directly; refusals are
  re-packed, not dropped. Arrangement is therefore ×2 per signature at no cost.

Combat effect of arrangement is **unmeasured**: identity vs mirror on the same pile has to be flown
before it is multiplied into the dataset.

## 7. Order of work

1. `roleof.py` at every build and export, so every node carries the game's role rather than the
   hull's.
2. Author signature proposals (role + pile + stance), builder-validated; keep the stratified grid as
   the coverage floor.
3. Fly; export; run `success.py` for the success adjacency alongside the fight graph.
4. Export `research_points`, role and arrangement id as node features - `nnshape.py` does not emit
   them yet, and a matched run is not trainable without them.
5. `evolve.py` and `grid.py` stop generating data; they stay for debugging one lineage.
