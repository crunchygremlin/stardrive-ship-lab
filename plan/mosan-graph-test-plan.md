# Shiplab graph test plan

Date: 2026-12-17. Owner: Danny. Plan writer: Buffy.

Status: IMPLEMENTED — `mcp/test-graph.js` written and passing (73/73). Tests run against a temp database seeded from the real one, never the live DB.

Choices on open questions: seed from a copy of the live DB; use the real concept vocabulary; create temp stub files under `skill/references/` and delete them after the run; assert counts > 0, not exact totals. `conceptLeaf` is now exported from `mcp/shiplab-nodes.js`; graph handlers are exported from `mcp/server.js` for direct testing. `test-client.js` tool-name assertion updated to check the four core tools (the server now exposes 10).

## 1. Goal

Test the shiplab graph system: concept inference, edge storage, graph traversal, stub-file redirection, backfill, schema, and error handling. Every test must be runnable with `node` and zero npm dependencies.

## 2. Scope

In scope:
- `mcp/shiplab-nodes.js` (all exported functions)
- `mcp/server.js` graph-related handlers: `handleQuery`, `handleRead` (stub path), `handleModuleInfo`, `handleStatus`
- `mcp/graph-backfill.js` (dry-run and write modes)

Out of scope:
- `mcp/mosan/*` (upstream copy, do not edit)
- Content correctness of individual nodes (covered by the audit plan)
- `graphify.js` (covered by its own verify mode)

## 3. Test environment

- Copy the live DB from `~/Code/stardrive-ship-lab/.mosan/mosan.db` to a temp dir.
- Set `MOSAN_ROOT` to the temp dir so all code reads/writes the copy.
- Seed extra test nodes (rules, notes, design-states) with known tags/meta/text to make assertions deterministic.
- Clean up the temp dir after each test run.
- Never write to the live DB during testing.

## 4. Test cases

### Group A — stats and schema

A1. `stats()` returns `{exists: true, nodes: N, edges: M, tags: T}` with N>0 on a seeded DB.
A2. `stats()` returns `{exists: false}` when the DB file does not exist.
A3. `schema()` returns non-empty `kinds`, `tags`, `concepts`, `files` arrays.
A4. `schema()` kinds include at least: `rule`, `resource-file-graph`, `design-state`.
A5. `schemaText()` output contains lines for kinds, tags, concepts, files.
A6. `missingFilters()` returns empty array when all filters are valid.
A7. `missingFilters()` returns `["kind=bad_kind"]` for an unknown kind.

### Group B — queryNodes

B1. Query by `kind: "rule"` returns only nodes with kind `rule`.
B2. Query by `tag: "hull:Type V"` returns only nodes tagged `hull:Type V`.
B3. Query by `concept: "concept:module:PowerConduit"` returns nodes with an `about` edge to that concept.
B4. Query by `contains: "PowerConduit"` returns nodes whose text contains "PowerConduit".
B5. Query by `id: "<known_id>"` returns exactly that node.
B6. Query by `file: "skill/references/movement/m4-damage-map.md"` returns nodes linked to that file path.
B7. Query with `related_to: "concept:module:PowerConduit"` and `depth: 1` returns nodes 1 hop away.
B8. Query with `related_to` and `depth: 2` returns more nodes than depth 1.
B9. Query with no matching nodes returns `{total: 0, nodes: []}`.
B10. Query with `limit: 3` returns at most 3 nodes.
B11. Query by `kind: "no_such_kind"` returns empty; `missingFilters` reports the bad kind.

### Group C — concept inference

C1. `inferConceptEdges` on a rule with tag `hull:Type V` returns an edge `{rel: "about", dst: "concept:hull:Type V"}`.
C2. `inferConceptEdges` on a rule with tag `module:PowerConduit` returns `{rel: "about", dst: "concept:module:PowerConduit"}`.
C3. `inferConceptEdges` on a rule with meta `{hull: "Type V", race: "Vulfen"}` returns both hull and race concept edges.
C4. `inferConceptEdges` on a rule with meta `{design_name: "LLM Vulfen Corvette Shell mk1"}` returns a `concept:ship:` edge.
C5. `inferConceptEdges` on a rule whose text mentions "PowerConduit" returns a `concept:module:PowerConduit` edge (text match).
C6. `inferConceptEdges` on a rule with tag `subject:module PowerConduit` returns a module concept edge (CamelCase guard passes).
C7. `inferConceptEdges` on a rule with tag `subject:module placement` returns NO module concept edge (CamelCase guard rejects junk).
C8. `inferConceptEdges` on a rule with no tags/meta/text returns an empty array.
C9. `inferConceptEdges` does not create duplicate edges when the same concept appears in both tags and text.
C10. `inferConceptEdges` returns edges for all 9 kinds in `GRAPH_NOTE_KINDS`.

### Group D — concept vocabulary and leaf

D1. `conceptVocabulary` returns a Set containing at least `concept:hull:Type V` and `concept:race:Vulfen`.
D2. `conceptLeaf("concept:hull:Type V")` returns `"Type V"`.
D3. `conceptLeaf("concept:cluster:C1")` returns `"C1"` (valid cluster format).
D4. `conceptLeaf("concept:cluster:Foo")` returns `null` (invalid cluster format).
D5. `conceptLeaf("concept:placement:bow")` returns `null` (placement not text-matched).
D6. `conceptLeaf("concept:knob:warp-end-clearance")` returns `"warp-end-clearance"` (has dash).
D7. `conceptLeaf("concept:knob:warp")` returns `null` (no dash/underscore).
D8. `conceptLeaf("concept:file:foo")` returns `null` (file not text-matched).
D9. `conceptsForSubject("PowerConduit")` returns `["concept:module:PowerConduit"]`.
D10. `conceptsForSubject("concept:module:PowerConduit")` returns `["concept:module:PowerConduit"]` (already a concept).

### Group E — graph traversal

E1. `relatedNodes({to: "concept:module:PowerConduit", depth: 1})` returns nodes with `dist: 1`.
E2. Each returned node has `rels` array listing the relationship types.
E3. `relatedNodes` skips `file:` prefixed destinations.
E4. `relatedNodes` with depth 2 returns nodes with `dist: 2` that are not in depth 1.
E5. `relatedNodes` with an unknown target returns `{nodes: [], total: 0}`.
E6. `relatedNodes` with empty target returns `{nodes: [], total: 0}`.
E7. Results are sorted by dist ascending, then by kind rank.
E8. `relatedNodes` limits output to the requested `limit`.

### Group F — file nodes and stubs

F1. `findFileNode` with a known path returns `{fileNode, body}`.
F2. `findFileNode` with an unknown path returns `null`.
F3. `fileNodeChildren` returns children ordered by `meta.nodes` order, then by seq.
F4. `fileNodeChildren` returns an empty array when the file node has no children.
F5. `handleRead` on a stub file returns node text instead of the stub text.
F6. `handleRead` on a stub file with no matching DB node returns the stub text plus an error note.
F7. `handleRead` on a normal (non-stub) file returns the file text directly.

### Group G — backfill

G1. `graph-backfill.js --dry-run` prints node/edge counts without writing.
G2. `graph-backfill.js` (write mode) adds edges for unlinked notes.
G3. Running backfill twice adds 0 edges on the second run (idempotent).
G4. Backfill does not modify node text or tags.
G5. Backfill only processes kinds in `GRAPH_NOTE_KINDS`.

### Group H — server integration

H1. `shiplab_status` output includes `nodes=N edges=M tags=T`.
H2. `shiplab_query` with `related_to` returns nodes linked to the target.
H3. `shiplab_module_info` for a known subject includes a `GRAPH` section.
H4. `shiplab_module_info` for an unknown subject shows "No information found".
H5. `shiplab_query` with no filter returns the live schema.
H6. `shiplab://schema` resource returns kinds, tags, concepts.
H7. Tool descriptions include the live schema line.

### Group I — error handling and edge cases

I1. `queryNodes` with `limit: 0` defaults to 10 (or clamps to 1).
I2. `queryNodes` with `limit: 100` clamps to 50.
I3. `openDb` returns `null` when DB does not exist; all functions handle null gracefully.
I4. `conceptVocabulary` does not crash on an empty DB.
I5. `relatedNodes` does not crash on a DB with no edges.
I6. `inferConceptEdges` does not crash when `conceptVocabulary` returns an empty array.
I7. Node text with 64K characters is stored and retrieved without truncation.
I8. Backslash paths in `file` filter are normalised to forward slashes.

## 5. Test file layout

Create `mcp/test-graph.js` following the pattern of `test-client.js`:
- Seed a temp DB from the live one.
- Run all groups A-I.
- Print `ok` / `FAIL` per test.
- Exit 0 on all pass, 1 on any failure.
- Clean up temp dir.

## 6. Acceptance criteria

- All test cases in groups A-I pass.
- Test runs in under 30 seconds.
- Test does not modify the live DB.
- Test is added to `package.json` scripts as `test:graph`.
- `test-client.js` still passes (no regression).

## 7. Open questions

1. Should the test seed from the live DB or use a synthetic minimal DB? Synthetic is faster but misses real-world edge cases.
2. Should concept inference tests use the real concept vocabulary (from the live DB) or a controlled subset?
3. Should stub-file tests create a temporary stub in the skill tree or use an existing one?
4. Should the test verify the exact count of nodes/edges, or just that counts are > 0?
