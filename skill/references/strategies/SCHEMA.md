# Design strategies - register and schema

kind: schema
scope: vanilla (every mod inherits the method, not these numbers)

A **strategy** is one way of spending a hull's cells and one way of spending the research that
unlocks them. It is a resource file, not a law: the method is
`/home/danny/Code/stardrive-ship-lab/skill/SKILL.md`, and a strategy only says which clusters a line
buys, in what proportion, and why.

This directory is the living register. Add a file when a new strategy is found; update the existing
file when a flight moves its numbers. Do not delete a failed strategy - mark it `status: dropped`
and keep the loss that dropped it.

## File shape

One file per strategy, `s<N>-<slug>.md`:

```
strategy: S1                    # stable label, never renumbered
status: measured | open | dropped
concept: one sentence, the idea the line is built on

primary:   <cluster>            # the purchase that defines the line
secondary: <cluster>            # the purchase that makes the primary survive
tertiary:  <cluster>            # the purchase that keeps the other two fed

ratios:                         # share of the hull's cells, as a band not a point
  guns      20-30 %
  defence   40-45 %
  power     20-25 %
  mobility   0-10 %

why:        the mechanism, with the matrix id or the flight that proves it
ships:      one row per design: role, hull, reach, bill, file, status, measured L
research:   the order the nodes are bought in, and the ship each node lands
evolution:  what the next build changes, and the observation that asks for it
```

The five clusters a strategy names come from the core skill's ten (shell, power, beam, kinetic,
drain, defence, pd, ordnance, engines, relic). A strategy names three at most: a ship that buys four
is two experiments wearing one hull.

## Ratios are bands, not recipes

A ratio is what the finished design spent, read off the `.design` file by module footprint:

```
cells = sum over placements of (W x H)          # hull cells are Size W,H
share = cluster cells / hull cells
```

Quote the band and the one design that sits at its edge. A ratio that needs two decimals is not a
strategy, it is a build.

## The research plan is the ship set

The picker does the research, so the ships are the plan. `ShipTechLineFocusing.UseShipTechProgression`
(`Ship_Game/AI/Research/ShipTechProgresion.cs`) takes every researchable design,
sorts it by `ExtractTechCost` - the sum of its **locked** techs - and researches the cheapest ship's
techs first; when a design is one hull tech away it buys that hull and moves on. So:

* **install the ships, and the ascending bill is the research order.** A design whose bill is
  undercut by a later rung gets researched first, whatever the file says.
* **one hull step per design.** A design two hull techs out is filtered out of the picker entirely
  (`TryExtractNeedTechs` returns false), so it neither researches nor gets built.
* **a rung is a row in the plan**: design, hull, locked bill, and the node that lands it. Keep the
  rows in the order the picker will take them.

The plan is therefore testable without a flight: install the set, start a game, and watch which
design the picker builds first. `python3 tools/techline.py` prints the tree the bills are made of.

## Current register

| id | strategy | primary | status |
|---|---|---|---|
| S1 | kinetic wall | kinetic | measured, E1 flown |
| S2 | ordnance standoff | ordnance | measured, E1 flown, **best** |
| S3 | beam gunline | beam | measured, E1 flown, **loses** |
| - | PD screen | pd | open, no legal E1 build (see S3 note) |

Field record: `E1.md` - 54 flights, tag `e1` / `e1bench`, arena `arena-20261204-071817.json`.

**Tech strategies** are the research half and live in `tech-strategies.md` (T1-T10: buy the node;
the cliff; production before research; steal range; crossover; reach; more guns; tech reuse;
hull-vs-gun; the installed set is the plan). Each ship strategy cites the ones it relies on.

A mod's tech strategies go in that mod's directory instead, same idea, its own numbers - first one is
`../mods/stsa/tech-strategies.md` (ST1-ST11), because STSA's hulls are cheap and its module tiers are
the whole tree.
