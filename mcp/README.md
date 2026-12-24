# stardrive-ship-lab MCP

A tiny, zero-dependency MCP (Model Context Protocol) server over stdio. It serves
the ship-lab knowledge, procedures and state from the ship-lab Mosan DB
(`.mosan/mosan.db`, project `shiplab`). It reads no skill file and holds no copy
of the content. Every tool call reads the DB live.

## Tools (11)

| tool | purpose |
|---|---|
| `shiplab_status` | First call at session start and after compaction. Sentinel, route, state, live schema, last audit date and days since, newest chronicle, recent notes, open warnings. Read-only. |
| `shiplab_mod_detect` | Call before reading any number. Runs the mod-detection commands on the game dir each call (no cache): Mods folders, `Mod` block name and `UseVanilla*` flags, `ActiveMod`, warnings, raw output. Default game dir `/mnt/fire/StarDrive/game`; pass `game_dir` to change it. |
| `shiplab_query` | The only read/search tool. Filters: `id`, `kind`, `tag`, `concept`, `contains`, `file`, `related_to`, `depth`, `limit`. Returns full node text, id, kind, title, tags, meta and a `links` line (edges out and in). No match returns the unknown filter values and the live schema. Read-only. |
| `shiplab_state` | Write project state, or a `design-state` node when `design` is set. Plan mode: also takes `plan` and `milestones` (`{id, title, done_when, status}`; `done_when` proof required, one active max). Role calls: `playtest` (`{goals, achieved, evidence}`) and `director` (`{decision: advance|hold, reason}`); advance needs achieved=true and moves the current milestone to done with the next open active. `shiplab_status` shows the current milestone, role calls or a plan hint (mosan: p_mxzyjnso_7deb15). |
| `shiplab_note` | Write a note (kind, text, tags, meta, ship fields, `step`, `edges`). `kind=procedure` with tags `['shipbuild','step:<slug>']` adds a process step. |
| `shiplab_check_log` | Write a log node for a yard check or arena result; `step` and `edges` link it to a process step. |
| `shiplab_rule` | Write a rule node (subject + text, auto tags); `step` and `edges` link it to a process step. |
| `shiplab_link` | Add one edge between existing nodes, or a node and a concept (`src`, `rel`, `dst`). A new `concept:family:leaf` in `dst` seeds that concept. |
| `shiplab_module_info` | Rules, decisions, gotchas, lessons, notes, design states and graph nodes for a subject. Decisions show in their own DECISIONS section (mosan: p_mxuaab8y_d8f395). |
| `shiplab_step_check` | Graph-first step lookup: find the node tagged `step:<slug>` and return its text and every linked node; on a miss, add the step under the shipbuild hub or link the missing fact with `step=<slug>`. |
| `shiplab_plan` | Describe the current LLM plan in the live log: `text` (Markdown plan that names the Mosan log IDs and node IDs it used or added) and optional `refs` (live log IDs the plan uses). The plan is written at the bottom of the live log and its refs are marked in the call list. |

**Node rule:** every created node holds one idea, one command, one concept or one query. Split a multi-point rule into separate nodes and link each node to its step or a related node. The node-creation tool descriptions repeat this rule.

**Search first, learn from winging it:** search Mosan before a decision. Tool descriptions and the route are the hard rules; nodes are working suggestions/WIP until confirmed. When you wing a decision because no node covers it, save a node tagged `wip` linked to the step, with what you did and the result, so the next build can improve it.

## Shipbuild process graph

The build process is a node graph, not route text (mosan: p_mxueq6ka_5776c0):

- Concept: `concept:process:shipbuild`.
- Hub: one `procedure` node tagged `shipbuild-process`, with `meta.concept` set to the concept.
- Steps: one `procedure` node per step, tagged `step:<slug>`, with `part_of` -> hub,
  `next` -> next step and `is_a` -> concept. Knowledge nodes link to their step with `part_of`.
- Read: `shiplab_query tag=shipbuild-process`, then `related_to=<hub id> depth=2 limit=50`, or
  `shiplab_step_check step=<slug>`.
- Change: new fact/rule with `step=<slug>` or `edges=[{rel,dst}]`; new edge with
  `shiplab_link`; new step with `shiplab_note kind=procedure` and tags `shipbuild`,
  `step:<slug>`; replace a node with a new node linked `supersedes` -> old id. Nodes are
  append-only, so the old node stays as history.

Resources: `shiplab://schema` (live kinds/tags/concepts/files) and
`shiplab://route` (same text as the server instructions). No file resources.

## Live log

Each running server session writes a Markdown log of every shiplab tool call to
`.mosan/live/current.md` (folded into `MOSAN_ROOT` in tests). It is gitignored.
Watch it live with:

```bash
tail -f .mosan/live/current.md
```

The log keeps the last 3 sessions: `current.md`, `prev-1.md` and `prev-2.md`.
On a new server start, `current.md` moves to `prev-1.md`, `prev-1.md` moves to
`prev-2.md`, and the old `prev-2.md` is overwritten.

Each call gets a typed ID: `q1` query, `nr1` note read (query by id), `nw1` note
write, `rw1` rule write, `lw1` link write, `cw1` check log write, `sw1` state
write, `st1` status, `md1` mod detect, `mi1` module info, `sc1` step check,
`pl1` plan. The current plan (set with `shiplab_plan`) is always at the bottom
of the file and names the log IDs and Mosan node IDs it used or added; entries
it references are marked `(used in plN)`.

**Sentinel:** every tool response starts with `SHIPLAB-MCP-v1`. If the string is
missing from your context, call `shiplab_status` again.

## Install

Local (this repo checked out):

```json
{
  "mcpServers": {
    "stardrive-ship-lab": {
      "command": "node",
      "args": ["/home/danny/Code/stardrive-ship-lab/mcp/server.js"]
    }
  }
}
```

`MOSAN_ROOT` points the server at another Mosan data dir (used by the tests).

## Audit and tests

```bash
node mcp/audit.js              # Mosan-only checks; prints verdict + last audit date
node mcp/audit.js --append     # also writes an audit node to Mosan
node mcp/audit.js --skill      # gate: every part of SKILL.md (archived or live) is a Mosan node
node mcp/test-lab-core.js      # lab-core nodes + server details
node mcp/test-audit.js         # verdict trigger, checks, gate, append (temp DB)
node mcp/test-graph.js         # query, graph, backfill, server integration (temp DB copy)
node mcp/test-client.js        # black-box stdio test of all tools (temp DB)
```

## Layout

```
mcp/
  server.js         # stdio JSON-RPC MCP server (transport only)
  live-log.js       # live Markdown log of tool calls + current plan (last 3 sessions)
  shiplab-nodes.js  # read-only Mosan queries for the ship lab
  audit.js          # Mosan audit + coverage gate + audit node writer
  skill-extract.js  # doc -> small Mosan nodes (used by the rebuild and the gate)
  mosan/            # copied Mosan store (upstream copy, do not edit)
  test-*.js
  package.json
  README.md
```
