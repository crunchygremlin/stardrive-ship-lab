# Mosan graph audit — plan for Glyph Cluster (GC) review

Date: 2026-12-17. Owner: Danny. Plan writer: Buffy. Executor after review: GC (audit) + Buffy (apply).
Status: PLAN — GC review needed before any audit step starts. Nothing changed in the DB for this plan.

## 1. Goal and boundary

Audit the ship-lab Mosan database (`~/Code/stardrive-ship-lab/.mosan/mosan.db`, project `shiplab`)
and return a list of fixes. The database is the graph the ship-lab MCP serves:
- skill reference files stored as nodes by `graphify.js` (stub files under `skill/`),
- rules, notes, design states, logs and closeouts (Mosan nodes),
- concept targets (`concept:*`) and edges.

The audit checks the data: structure, concepts, links, duplicates, stale paths, text integrity.
The audit does not rewrite skill content and does not edit `mcp/mosan/` (copy of upstream Mosan).

GC writes findings only. Buffy applies them after GC review and Danny's OK.

## 2. Baseline (measured 2026-12-17 from the live DB)

- 1070 nodes, 4812 edges.
- Nodes by kind: 684 `resource-section`, 86 `resource-file-graph`, 71 `rule`, 29 `inventory`,
  23 `knob`, 20 `result`, 16 `observation`, 15 `theme`, 14 `tool`, 14 `gaps`, 13 `log`,
  12 `cluster-scope`, 8 `design-state`, 8 `cheapest-hull-row`, 7 `weapon`, 7 `lesson`,
  7 `closeout`, 6 `proposal`, 6 `dial`, 6 `decision`, 4 `note`, 3 `review`, 3 `dial-intro`,
  2 `race-counts`, 2 `defence`, 1 `table-intro`, 1 `ship-record`, 1 `resource-file`,
  1 `question`.
- Edges by rel: 1022 `file`, 849 `in_file`, 849 `contains`, 845 `is_a`, 759 `part_of`,
  257 `about`, 80 `mentions`, 64 `defines`, 14 `data_ref`, 12 `uses_method`, 11 `evidence`,
  10 `uses_tool`, 9 `see_also`, 8 `target_file`, 5 `produces`, 5 `notes`, 5 `from_review`,
  3 `placement`, 2 `uses_tactic`, 1 `governs`, 1 `governed_by`, 1 `countered_by`.
- `about` edges cover 55 of 71 rules. 16 rules and 18 other note-like nodes have no `about` edge.
- 176 concept targets across 13 families: file 72, module 25, knob 23, ship 14, race 13,
  cluster 11, weapon 6, defence 2, hull 2, meta 2, placement 2, tactic 2, tool 2.
- 0 nodes have kind `concept`; concept strings are edge endpoints only.
- Text total: 1,297,802 chars; longest node 64,221 chars (`n_mxq4l3fm_4fc7ff`, section of
  `skills/fleet-design/SKILL.md`).

Known issues found while measuring (GC must confirm and decide each):
1. **80 dangling `mentions` edges.** Every `mentions` edge points to a missing id (61 `n_*`,
   19 `p_*`, e.g. `n_log`, `p_armor_`). Source: Mosan regex in `mcp/mosan/store.js:167-176`.
2. **File paths.** 1022 `file` edges point to 115 distinct paths; 10 paths do not resolve from
   the ship-lab repo root (e.g. `skills/fleet-design/SKILL.md`, `SKILL.md`,
   `mosan/mcp/README.md`, `skill-mosan-test/...`, `STSA-Ship/...`). Some are absolute
   `/mnt/fire/...` paths.
3. **Duplicate c1-cordrazine nodes.** Old nodify leftovers (`n_mxoesfjj_dbc3a9` kind
   `resource-file` + 6 `resource-section` nodes) remain beside the newer graphify file node
   `n_mxofstcz_245889` (32 LLM nodes).
4. **Path outside repo.** `skills/fleet-design/SKILL.md` (22 nodes, 100 % coverage) is stored
   with a hub-relative path. The real file is `~/Code/skills/fleet-design/SKILL.md`.
5. **Virtual concepts.** `concept:*` has no node row. Dashboard makes hub nodes from edge
   endpoints. `mosan_links` cannot open a concept id.
6. **File concept names.** 72 `concept:file:*` targets use `__` instead of `/`
   (e.g. `concept:file:skill__references__BOMBER-SCENARIOS.md`), and one uses
   `skills__fleet-design__SKILL.md`.
7. **Kinds outside `GRAPH_NOTE_KINDS`.** `proposal` (6) and `question` (1) get no `about`
   inference. `resource-file` (1) is the old nodify kind.

## 3. Step 0 — audit dump for GC

Before GC reads anything, add a read-only dump script `mcp/graph-dump.js` (ship-lab code, not in
`mcp/mosan/`). It reads `.mosan/mosan.db` read-only and writes `plan/mosan-audit/`:

- `index.json` — counts per node kind, edge rel and concept family; DB path and mtime; dump time.
- `concepts.json` — all concept targets with link counts and example source nodes.
- `notes.json` — every non-resource node: `{id, kind, title, text, tags, files, model, meta}`.
- `edges.json` — all edges `{src, rel, dst}` except `mentions`.
- `files/<path>.json` — one chunk per resource file path: file node, its section nodes, their
  edges, plus the file's `meta` (sha256, coverage, node list).
- `noise.json` — the 80 `mentions` edges and any other excluded rows, so GC sees them.

Dump rules: exclude `mentions` from `edges.json`; keep all other relations. Keep each chunk under
roughly 100 KB of text so GC can review one file at a time. Do not commit the dump unless Danny
asks. GC does not open the SQLite file directly.

## 4. Audit passes

Each check names what GC returns. GC can run its own read-only SQL or read the dump.

### Pass A — structure and integrity
- A1 dangling edges: confirm the 80 `mentions` are the only dangling edges. Propose delete all
  `mentions` edges in this DB (they carry no target) or name which to keep.
- A2 `file:` paths: for each path that does not resolve from the repo root, propose: rewrite to
  repo-relative path, keep as external absolute, or drop. List any path that is a directory
  (e.g. `file:crawl/designs/dominion/`).
- A3 duplicates: check duplicate edges (measured 0), duplicate file-node paths (0), and the
  c1-cordrazine nodify leftovers. Propose delete list for the old set.
- A4 orphans and pairing: sections without `in_file` (0), `contains` vs `in_file` mismatch,
  file nodes without a `file` edge, nodes with no edge at all. List each.
- A5 meta integrity: every resource file node's `meta.nodes` matches its `contains` edges;
  `meta.textSha256` matches node text; `meta.path` is set.

### Pass B — concept vocabulary
- B1 review all 176 concept targets: family correct, leaf name correct, no junk concepts, no
  near-duplicates. Check the known families, the 23 `concept:knob:*` leaves (`-`/`_` rule),
  the 2 `concept:placement:*` targets (not text-matched), the 2 tactic names
  (`Artillery`, `ShortRange`), and possible `module` vs `weapon` overlap.
- B2 decide: keep concepts virtual (edge endpoints only) or create `concept` node rows.
  State the cost for `mosan_links`, `shiplab_query` and `/api/graph`.
- B3 missing concepts: list concepts the DB should have but does not (only 2 hulls
  `Type V`/`Type VII`, 14 ships, 25 modules, 6 weapons, 2 tools). Name them only where a
  note or design-state points at them.
- B4 text-match risk: leaf names are matched case-insensitively with word boundaries
  (`shiplab-nodes.js` `conceptLeaf`). List leaves that are common English words and could
  make false links.

### Pass C — note and design links (`about` edges)
- C1 16 unlinked rules + 18 unlinked note-like nodes (closeout 3, decision 1, lesson 5, log 4,
  note 2, observation 1, review 2): read each, then propose an `about` edge, a new concept
  family (e.g. workflow/tool steps), or mark "leave unlinked" with a reason.
- C2 sample `about` links for false positives and false negatives: highest-count concepts
  (`concept:hull:Type V` 33, `concept:race:Vulfen` 31, `concept:module:PowerConduit` 16,
  `concept:module:SteelArmorSmall` 16) and low-count ones (1-2 links).
- C3 design-state nodes (8 nodes, 46 `about` edges): check each design's links against its
  hull, race and modules in `meta`.
- C4 decide if `proposal` and `question` nodes should get `about` edges (they are not in
  `GRAPH_NOTE_KINDS`).

### Pass D — resource nodes (graphify) and text truth
- D1 duplicate file store: confirm the old c1 nodify node/sections are superseded. Check no
  other file path has two node sets.
- D2 hash and rebuild: verify `meta.textSha256` for all 684 sections, `meta.nodes` lists for all
  86 file nodes, and that the 64,221-char section is stored whole. If backups exist in
  `.nodify-backup/`, name any stub that cannot rebuild to the original.
- D3 content spot-check (sample): pick 10 sections across files and check their numbers or
  claims against the source file or its backup. List only clear errors; note doubtful cases
  as `?`, do not guess.

## 5. Findings GC returns

Write `plan/mosan-audit/findings.json` and `plan/mosan-audit/summary.md`.

Each finding:
```json
{
  "id": "F1",
  "pass": "A|B|C|D",
  "severity": "high|medium|low",
  "action": "remove_edge|add_edge|retarget_edge|delete_node|merge_node|edit_text|rename_concept|add_concept|drop_path|keep",
  "refs": {"nodes": ["n_..."], "edges": [["src", "rel", "dst"]]},
  "evidence": "quote or file:line; say why this is wrong",
  "proposal": "exact change to apply",
  "confidence": 0.0
}
```
`summary.md` holds counts per pass, the open questions below, and the list of findings that
are only questions (no change proposed). GC does not write the DB.

## 6. Apply (after GC review and Danny's OK)

1. Checkpoint WAL (`PRAGMA wal_checkpoint(TRUNCATE)`) and copy the DB to an archive folder
   outside the repo, e.g. `~/Code/archive/mosan-audit-<date>/`.
2. Add `mcp/graph-audit-apply.js` in ship-lab `mcp/`: reads `findings.json`, validates every
   ref against the live DB, runs `--dry-run` first, applies in one transaction, writes a
   receipt (`plan/mosan-audit/applied-<date>.json`). Skip findings whose refs are stale.
3. Re-run `node mcp/graph-backfill.js --dry-run` (must add 0 edges) and run the smoke checks:
   `shiplab_status`, `shiplab_query related_to concept:module:PowerConduit`,
   `shiplab_module_info PowerConduit`, `/api/graph`.
4. Checkpoint WAL again. Do not commit or push unless Danny asks.

## 7. Rules that do not bend

- Do not edit `mcp/mosan/*` (upstream copy, see `mcp/mosan/README.local.md`).
- Do not edit skill files or pointer stubs. A text error is a finding for Danny, not an edit.
- Do not create concepts by hand without the family and leaf rule in `mcp/shiplab-nodes.js`.
- Do not delete a node that a stub file rebuild depends on without naming the file.
- Report partial results with counts. Do not call an unchecked result done.
- No DB write without a backup and a dry run.

## 8. Questions for GC to answer in the review

1. Is this dump format useful? Should notes be split further (by kind or per note) to fit a
   review window?
2. Virtual concept targets vs real `concept` node rows: which do you recommend, and why?
3. Delete all 80 `mentions` edges? Any reason to keep them?
4. File paths: normalise to repo root, keep external paths as-is, or drop?
5. Is the content spot-check (D3) in scope, or structure only?
6. Should this audit be a re-runnable script (`mcp/graph-audit.js`) instead of a one-off dump?
7. Anything missing from passes A-D that you would check first?
