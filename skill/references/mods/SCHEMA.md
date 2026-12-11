# Mod resource schema

`references/mods/` holds **one directory per mod** and nothing else. The skill
(`../../SKILL.md`) is the only entry point to a mod; it cites that mod's `00-index.md` and never a
file below it.

```
references/mods/
  SCHEMA.md
  <mod-slug>/
    00-index.md            # kind: index - flags, divergences, inventory, races, file map
    ladder.md              # kind: ladder - research rungs, prices, cost/hp dials, the built line
    tech-strategies.md     # kind: tech-strategies - the mod's own research strategies and their evidence
    clusters/
      c1-<slug>.md         # kind: cluster - one per tech cluster
      c2-<slug>.md
      ...
    notes.md               # kind: notes - loading, dataset caveats, gaps
    records/               # kind: records (optional) - migrated source evidence/line plans/rig notes
```

## Kinds

| kind | file | holds | does not hold |
|---|---|---|---|
| `index` | `00-index.md` | which vanilla systems the mod replaces or inherits, its divergences, where its working copy and dataset live, the command per table, the counts, the races, and a row for every other file | module numbers, hull tables |
| `ladder` | `ladder.md` | rungs and what each buys, research vs real points, per-race cost/hp dials, plate, the line's built record | how to fly or report a design |
| `tech-strategies` | `tech-strategies.md` | the mod's research strategies, each with the number that proves it and the log that printed it | the vanilla strategy set (`../../strategies/`), a procedure, or a rule about the executable |
| `cluster` | `clusters/<id>-<slug>.md` | one cluster: its races, catalogue, numbers, theme, gaps | anything that applies to another cluster |
| `notes` | `notes.md` | loading rules, dataset caveats, dead content, what is missing | numbers already in a cluster or the ladder |

Split by **cluster**, never by race, rung, system or table. A cluster is the module catalogue a design
is built from, so it is the unit a build branches on; a race is a line inside one. Cluster files are
bounded (this mod has 11) and every one is listed in the index, so routing stays one load plus one
lookup.

No file may hold a rule about the executable, a procedure, or a copy of a vanilla table. Those belong
in the skill. No YAML frontmatter: these files are data, not skills.

## Header block

Every file opens with the same block, so a file read alone says what it belongs to:

```
# <MOD> / <ID> <name> - <kind>
mod: <mod name, exactly as Globals.yaml spells it>
kind: index | ladder | cluster | notes
id: <C1 ... Cn, or ->
scope: <races, systems, or "whole mod">
```

Then one line saying the method is in `SKILL.md` and this file is data.

## Naming

- Directory: the mod slug, lower case, hyphens (`stsa`, `combined-arms`).
- Cluster file: `<cluster id lower>-<label slug>.md` (`c1-cordrazine.md`, `c10-fed.md`).
- A cluster file name never changes once written; a label change is a heading change, not a rename.
- One cluster file per cluster, no matter how many races it holds.

## Required sections

**index**: `## Divergences`, `## Flags`, `## Where the data lives`, `## Inventory`, `## Races`,
`## Files`.
**ladder**: `## Rungs`, `## What a rung buys`, `## Race dials`, `## Plate`, `## The built line`.
**tech-strategies**: `## Strategies`, `## How the lines use them`, `## What the logs do not have`.
**cluster**: `## Numbers`, `## Catalogue`, `## Theme`, `## Gaps`, `## Printed by`.
**notes**: `## Loading`, `## Dataset caveats`, `## Dead content`, `## Missing`.

Every table names the tool or command that printed it, in the section or under the table. A number
without a command is a memory, and memories are what this schema exists to replace.
