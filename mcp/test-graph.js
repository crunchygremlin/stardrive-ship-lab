#!/usr/bin/env node
// test-graph.js — test suite for the shiplab graph system (plan/mosan-graph-test-plan.md). (mosan: p_mxrb6gr4_dbdd8e)
// Copies the live DB into a temp dir, seeds known nodes, runs groups A-I, and
// never writes to the live DB. Exit 0 = all pass, 1 = any failure.

"use strict";

const fs = require("fs");
const os = require("os");
const path = require("path");
const { execFileSync } = require("child_process");

const LIVE_DB = path.resolve(__dirname, "..", ".mosan", "mosan.db");
const tmpRoot = fs.mkdtempSync(path.join(os.tmpdir(), "shiplab-graph-test-"));
for (const suffix of ["", "-wal", "-shm"]) {
  const src = LIVE_DB + suffix;
  if (fs.existsSync(src)) fs.copyFileSync(src, path.join(tmpRoot, "mosan.db" + suffix));
}
process.env.MOSAN_ROOT = tmpRoot;

const { DatabaseSync } = require("node:sqlite");
const store = require("./mosan/store");
const nodesDb = require("./shiplab-nodes");
const server = require("./server");

// ---- temp roots for "no DB" and "empty DB" tests --------------------------
const noDbRoot = fs.mkdtempSync(path.join(os.tmpdir(), "shiplab-graph-nodb-"));
const emptyProjRoot = fs.mkdtempSync(path.join(os.tmpdir(), "shiplab-graph-empty-"));
{
  const d = new DatabaseSync(path.join(emptyProjRoot, "mosan.db"));
  d.exec("CREATE TABLE projects(slug TEXT PRIMARY KEY, name TEXT, root TEXT, description TEXT, created TEXT, updated TEXT)");
  d.exec("CREATE TABLE states(slug TEXT PRIMARY KEY, body TEXT, updated TEXT)");
  d.exec("CREATE TABLE nodes(seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE NOT NULL, project TEXT NOT NULL, type TEXT NOT NULL, kind TEXT, status TEXT, model TEXT, text TEXT, body TEXT, created TEXT, updated TEXT)");
  d.exec("CREATE TABLE edges(project TEXT NOT NULL, src TEXT NOT NULL, rel TEXT NOT NULL, dst TEXT NOT NULL, UNIQUE(project,src,rel,dst))");
  d.exec("CREATE TABLE tags(project TEXT NOT NULL, node_id TEXT NOT NULL, tag TEXT NOT NULL, PRIMARY KEY(project,node_id,tag))");
  d.close();
}

// ---- seed deterministic test nodes in the temp copy -----------------------
store.ensureProject("shiplab");

const seedHullRule = store.appendNote("shiplab", {
  kind: "rule",
  text: "Seeded hull and race tag rule.",
  tags: ["rule", "hull:Type V", "race:Vulfen"],
  meta: { title: "Seeded hull/race rule" },
});

const seedLinkedRule = store.appendNote("shiplab", {
  kind: "rule",
  text: "Seeded PowerConduit linked rule text.",
  tags: ["rule", "module:PowerConduit", "subject:module PowerConduit"],
  meta: { title: "Seeded linked rule", module: "PowerConduit", edges: [{ rel: "about", dst: "concept:module:PowerConduit" }] },
});

const seedFileNote = store.appendNote("shiplab", {
  kind: "note",
  text: "Seeded note with a file reference.",
  files: ["references/movement/m4-damage-map.md"],
  tags: ["note"],
  meta: { title: "Seeded file note" },
});

const seedBackfillRule = store.appendNote("shiplab", {
  kind: "rule",
  text: "Seeded rule for graph-backfill PowerConduit.",
  tags: ["rule", "module:PowerConduit"],
  meta: { title: "Seeded backfill rule" },
});

const seedWeapon = store.appendGenericNode("shiplab", {
  kind: "weapon",
  text: "Seeded weapon outside graph note kinds (PowerConduit).",
  tags: ["weapon", "module:PowerConduit"],
  meta: { title: "Seeded weapon" },
});

const seedEmptyFile = store.appendGenericNode("shiplab", {
  kind: "resource-file-graph",
  text: "empty file node for test",
  tags: ["graphify"],
  meta: { path: "references/test-graph-empty.md", nodes: [] },
});

const seedSection = store.appendGenericNode("shiplab", {
  kind: "resource-section",
  text: "STUB SECTION CONTENT 12345",
  tags: ["graphify"],
  meta: { title: "Stub section" },
});
const stubRel = "references/test-graph-stub.md";
const seedStubFile = store.appendGenericNode("shiplab", {
  kind: "resource-file-graph",
  text: "test-graph-stub as graph nodes",
  tags: ["graphify"],
  meta: { path: stubRel, nodes: [{ id: seedSection.id }] },
});
store.addEdge("shiplab", seedSection.id, "in_file", seedStubFile.id);

const bigText = "a".repeat(64 * 1024) + "END-MARKER";
const seedBig = store.appendNote("shiplab", {
  kind: "note",
  text: bigText,
  tags: ["note"],
  meta: { title: "Seeded big text note" },
});


// ---- harness ---------------------------------------------------------------
let passCount = 0, failCount = 0;
function test(name, fn) {
  try { fn(); passCount++; console.log("ok   " + name); }
  catch (e) { failCount++; console.log("FAIL " + name + ": " + e.message); }
}
function assert(cond, msg) { if (!cond) throw new Error(msg || "assertion failed"); }
function withRoot(dir, fn) {
  const old = process.env.MOSAN_ROOT;
  process.env.MOSAN_ROOT = dir;
  try { return fn(); } finally { process.env.MOSAN_ROOT = old; }
}
function withDb(fn) {
  const d = new DatabaseSync(store.dbPath());
  try { return fn(d); } finally { d.close(); }
}
const KIND_RANK = { rule: 0, lesson: 1, gotcha: 2, decision: 3, note: 4, "design-state": 5, log: 6, observation: 7, closeout: 8, review: 9 };
function rank(kind) { return KIND_RANK[kind] == null ? 50 : KIND_RANK[kind]; }
function backfill(args) {
  return execFileSync(process.execPath, [path.join(__dirname, "graph-backfill.js"), ...args], {
    env: { ...process.env, MOSAN_ROOT: tmpRoot },
    encoding: "utf8",
  });
}

function main() {
  // ---- Group A — stats and schema ---------------------------------------
  test("A1 stats returns exists true with counts > 0", () => {
    const s = nodesDb.stats();
    assert(s.exists === true, "exists");
    assert(s.nodes > 0 && s.edges > 0 && s.tags > 0, "counts: " + JSON.stringify(s));
  });
  test("A2 stats returns exists false when DB is missing", () => {
    withRoot(noDbRoot, () => {
      const s = nodesDb.stats();
      assert(s.exists === false, "exists false: " + JSON.stringify(s));
    });
  });
  test("A3 schema returns non-empty kinds, tags, concepts, files", () => {
    const sc = nodesDb.schema();
    assert(sc.kinds.length > 0 && sc.tags.length > 0 && sc.concepts.length > 0 && sc.files.length > 0, "empty array in schema");
  });
  test("A4 schema kinds include rule, resource-file-graph, design-state", () => {
    const sc = nodesDb.schema();
    for (const k of ["rule", "resource-file-graph", "design-state"]) assert(sc.kinds.includes(k), "missing kind " + k);
  });
  test("A5 schemaText has lines for kinds, tags, concepts, files", () => {
    const t = nodesDb.schemaText();
    for (const k of ["kinds:", "tags:", "concepts:", "files:"]) assert(t.includes(k), "missing " + k);
  });
  test("A6 missingFilters is empty for valid filters", () => {
    const miss = nodesDb.missingFilters({ kind: "rule", tag: "rule" });
    assert(miss.length === 0, "unexpected missing: " + miss.join(","));
  });
  test("A7 missingFilters reports unknown kind", () => {
    const miss = nodesDb.missingFilters({ kind: "bad_kind" });
    assert(miss.length === 1 && miss[0] === "kind=bad_kind", "got: " + JSON.stringify(miss));
  });

  // ---- Group B — queryNodes ----------------------------------------------
  test("B1 query by kind rule returns only rules", () => {
    const res = nodesDb.queryNodes({ kind: "rule", limit: 50 });
    assert(res.nodes.length > 0, "no rules");
    assert(res.nodes.every((n) => n.kind === "rule"), "non-rule returned");
    assert(res.nodes.some((n) => n.id === seedLinkedRule.id), "seeded rule missing");
  });
  test("B2 query by tag hull:Type V returns only tagged nodes", () => {
    const res = nodesDb.queryNodes({ tag: "hull:Type V", limit: 50 });
    assert(res.nodes.length > 0, "no tagged nodes");
    assert(res.nodes.every((n) => n.tags.includes("hull:Type V")), "untagged node returned");
    assert(res.nodes.some((n) => n.id === seedHullRule.id), "seeded rule missing");
  });
  test("B3 query by concept returns linked nodes", () => {
    const res = nodesDb.queryNodes({ concept: "concept:module:PowerConduit", limit: 50 });
    assert(res.nodes.some((n) => n.id === seedLinkedRule.id), "seeded linked rule missing");
  });
  test("B4 query by contains returns matching text", () => {
    const res = nodesDb.queryNodes({ contains: "PowerConduit", limit: 50 });
    assert(res.nodes.length > 0, "no matches");
    assert(res.nodes.every((n) => n.text.toLowerCase().includes("powerconduit")), "text mismatch");
    assert(res.nodes.some((n) => n.id === seedLinkedRule.id), "seeded rule missing");
  });
  test("B5 query by id returns exactly that node", () => {
    const res = nodesDb.queryNodes({ id: seedHullRule.id });
    assert(res.total === 1 && res.nodes.length === 1 && res.nodes[0].id === seedHullRule.id, "got " + res.total);
  });
  test("B6 query by file returns file-linked nodes", () => {
    const res = nodesDb.queryNodes({ file: "references/movement/m4-damage-map.md", limit: 50 });
    assert(res.nodes.some((n) => n.id === seedFileNote.id), "seeded file note missing");
  });
  test("B7 query related_to depth 1 returns linked nodes", () => {
    const res = nodesDb.queryNodes({ related_to: "concept:module:PowerConduit", depth: 1, limit: 50 });
    assert(res.total > 0, "total 0");
    assert(res.nodes.some((n) => n.id === seedLinkedRule.id), "seeded linked rule missing");
  });
  test("B8 query related_to depth 2 returns more nodes than depth 1", () => {
    const r1 = nodesDb.queryNodes({ related_to: "concept:hull:Type V", depth: 1, limit: 50 });
    const r2 = nodesDb.queryNodes({ related_to: "concept:hull:Type V", depth: 2, limit: 50 });
    assert(r2.total > r1.total, `depth2=${r2.total} depth1=${r1.total}`);
  });
  test("B9 no matching nodes returns total 0 and empty list", () => {
    const res = nodesDb.queryNodes({ kind: "rule", contains: "zzzz_no_such_text_zzzz" });
    assert(res.total === 0 && res.nodes.length === 0, "got " + res.total);
  });
  test("B10 limit 3 returns at most 3 nodes", () => {
    const res = nodesDb.queryNodes({ kind: "rule", limit: 3 });
    assert(res.nodes.length > 0 && res.nodes.length <= 3, "len=" + res.nodes.length);
  });
  test("B11 unknown kind returns empty and missingFilters reports it", () => {
    const res = nodesDb.queryNodes({ kind: "no_such_kind" });
    assert(res.total === 0 && res.nodes.length === 0, "got " + res.total);
    assert(nodesDb.missingFilters({ kind: "no_such_kind" }).includes("kind=no_such_kind"), "missingFilters");
  });

  // ---- Group C — concept inference ---------------------------------------
  const hasEdge = (edges, dst) => edges.some((e) => e.rel === "about" && e.dst === dst);
  test("C1 hull tag yields hull concept edge", () => {
    const edges = nodesDb.inferConceptEdges({ text: "", tags: ["hull:Type V"], meta: {} });
    assert(hasEdge(edges, "concept:hull:Type V"), JSON.stringify(edges));
  });
  test("C2 module tag yields module concept edge", () => {
    const edges = nodesDb.inferConceptEdges({ text: "", tags: ["module:PowerConduit"], meta: {} });
    assert(hasEdge(edges, "concept:module:PowerConduit"), JSON.stringify(edges));
  });
  test("C3 meta hull and race yield both concept edges", () => {
    const edges = nodesDb.inferConceptEdges({ text: "", tags: [], meta: { hull: "Type V", race: "Vulfen" } });
    assert(hasEdge(edges, "concept:hull:Type V"), "hull missing");
    assert(hasEdge(edges, "concept:race:Vulfen"), "race missing");
  });
  test("C4 meta design_name yields ship concept edge", () => {
    const edges = nodesDb.inferConceptEdges({ text: "", tags: [], meta: { design_name: "LLM Vulfen Corvette Shell mk1" } });
    assert(edges.some((e) => e.dst.startsWith("concept:ship:")), JSON.stringify(edges));
  });
  test("C5 text mention yields module concept edge", () => {
    const edges = nodesDb.inferConceptEdges({ text: "PowerConduit", tags: [], meta: {} });
    assert(hasEdge(edges, "concept:module:PowerConduit"), JSON.stringify(edges));
  });
  test("C6 subject tag passes CamelCase guard", () => {
    const edges = nodesDb.inferConceptEdges({ text: "", tags: ["subject:module PowerConduit"], meta: {} });
    assert(hasEdge(edges, "concept:module:PowerConduit"), JSON.stringify(edges));
  });
  test("C7 subject tag junk leaf rejected by guard", () => {
    const edges = nodesDb.inferConceptEdges({ text: "", tags: ["subject:module placement"], meta: {} });
    assert(!edges.some((e) => e.dst === "concept:module:placement"), JSON.stringify(edges));
  });
  test("C8 no tags/meta/text yields empty array", () => {
    const edges = nodesDb.inferConceptEdges({ text: "", tags: [], meta: {} });
    assert(Array.isArray(edges) && edges.length === 0, JSON.stringify(edges));
  });
  test("C9 same concept in tags and text yields no duplicate", () => {
    const edges = nodesDb.inferConceptEdges({ text: "PowerConduit", tags: ["module:PowerConduit"], meta: {} });
    const n = edges.filter((e) => e.dst === "concept:module:PowerConduit").length;
    assert(n === 1, "count=" + n);
  });
  test("C10 inference returns edges for every GRAPH_NOTE_KINDS kind", () => {
    assert(nodesDb.GRAPH_NOTE_KINDS.length >= 9, "kinds=" + nodesDb.GRAPH_NOTE_KINDS.length);
    for (const kind of nodesDb.GRAPH_NOTE_KINDS) {
      const edges = nodesDb.inferConceptEdges({ kind, text: "", tags: ["hull:Type V"], meta: {} });
      assert(hasEdge(edges, "concept:hull:Type V"), "no edge for kind " + kind);
    }
  });

  // ---- Group D — concept vocabulary and leaf -----------------------------
  test("D1 conceptVocabulary includes hull Type V and race Vulfen", () => {
    withDb((d) => {
      const set = new Set(nodesDb.conceptVocabulary(d));
      assert(set.has("concept:hull:Type V"), "hull missing");
      assert(set.has("concept:race:Vulfen"), "race missing");
    });
  });
  test("D2 conceptLeaf hull", () => {
    assert(nodesDb.conceptLeaf("concept:hull:Type V") === "Type V", "got " + nodesDb.conceptLeaf("concept:hull:Type V"));
  });
  test("D3 conceptLeaf cluster C1", () => {
    assert(nodesDb.conceptLeaf("concept:cluster:C1") === "C1", "got " + nodesDb.conceptLeaf("concept:cluster:C1"));
  });
  test("D4 conceptLeaf invalid cluster returns null", () => {
    assert(nodesDb.conceptLeaf("concept:cluster:Foo") === null, "got " + nodesDb.conceptLeaf("concept:cluster:Foo"));
  });
  test("D5 conceptLeaf placement returns null", () => {
    assert(nodesDb.conceptLeaf("concept:placement:bow") === null, "got " + nodesDb.conceptLeaf("concept:placement:bow"));
  });
  test("D6 conceptLeaf knob with dash", () => {
    assert(nodesDb.conceptLeaf("concept:knob:warp-end-clearance") === "warp-end-clearance", "got " + nodesDb.conceptLeaf("concept:knob:warp-end-clearance"));
  });
  test("D7 conceptLeaf knob without dash/underscore returns null", () => {
    assert(nodesDb.conceptLeaf("concept:knob:warp") === null, "got " + nodesDb.conceptLeaf("concept:knob:warp"));
  });
  test("D8 conceptLeaf file returns null", () => {
    assert(nodesDb.conceptLeaf("concept:file:foo") === null, "got " + nodesDb.conceptLeaf("concept:file:foo"));
  });
  test("D9 conceptsForSubject PowerConduit", () => {
    const r = nodesDb.conceptsForSubject("PowerConduit");
    assert(r.length === 1 && r[0] === "concept:module:PowerConduit", "got " + JSON.stringify(r));
  });
  test("D10 conceptsForSubject passes through a concept id", () => {
    const r = nodesDb.conceptsForSubject("concept:module:PowerConduit");
    assert(r.length === 1 && r[0] === "concept:module:PowerConduit", "got " + JSON.stringify(r));
  });

  // ---- Group E — graph traversal -----------------------------------------
  test("E1 relatedNodes depth 1 returns dist 1 nodes", () => {
    const r = nodesDb.relatedNodes({ to: "concept:module:PowerConduit", depth: 1, limit: 50 });
    assert(r.nodes.length > 0, "no nodes");
    assert(r.nodes.every((n) => n.dist === 1), "non dist 1 node");
  });
  test("E2 relatedNodes nodes have rels array", () => {
    const r = nodesDb.relatedNodes({ to: "concept:module:PowerConduit", depth: 1, limit: 50 });
    assert(r.nodes.every((n) => Array.isArray(n.rels) && n.rels.length > 0), "missing rels");
  });
  test("E3 relatedNodes skips file: destinations", () => {
    const r = nodesDb.relatedNodes({ to: "concept:module:PowerConduit", depth: 2, limit: 50 });
    assert(r.nodes.every((n) => !n.id.startsWith("file:")), "file: node returned");
  });
  test("E4 relatedNodes depth 2 includes nodes not in depth 1", () => {
    const r1 = nodesDb.relatedNodes({ to: "concept:hull:Type V", depth: 1, limit: 50 });
    const r2 = nodesDb.relatedNodes({ to: "concept:hull:Type V", depth: 2, limit: 50 });
    const ids1 = new Set(r1.nodes.map((n) => n.id));
    assert(r2.nodes.some((n) => n.dist === 2 && !ids1.has(n.id)), "no new dist 2 node");
  });
  test("E5 relatedNodes unknown target returns empty", () => {
    const r = nodesDb.relatedNodes({ to: "concept:module:NoSuchConceptZzz" });
    assert(r.nodes.length === 0 && r.total === 0, "got " + r.total);
  });
  test("E6 relatedNodes empty target returns empty", () => {
    const r = nodesDb.relatedNodes({ to: "" });
    assert(r.nodes.length === 0 && r.total === 0, "got " + r.total);
  });
  test("E7 relatedNodes sorted by dist then kind rank", () => {
    const r = nodesDb.relatedNodes({ to: "concept:race:Vulfen", depth: 2, limit: 50 });
    for (let i = 1; i < r.nodes.length; i++) {
      const a = r.nodes[i - 1], b = r.nodes[i];
      assert(a.dist < b.dist || (a.dist === b.dist && rank(a.kind) <= rank(b.kind)),
        `order at ${i}: ${a.dist}/${a.kind} then ${b.dist}/${b.kind}`);
    }
  });
  test("E8 relatedNodes limits output", () => {
    const r = nodesDb.relatedNodes({ to: "concept:module:PowerConduit", depth: 2, limit: 3 });
    assert(r.nodes.length <= 3 && r.nodes.length > 0, "len=" + r.nodes.length);
  });

  // ---- Group F — file nodes and stubs ------------------------------------
  const knownPath = (nodesDb.schema().files.find((p) => p.includes("m4-damage-map")) || nodesDb.schema().files[0]);
  test("F1 findFileNode known path returns file node and body", () => {
    const f = nodesDb.findFileNode([knownPath]);
    assert(f && f.fileNode.kind === "resource-file-graph" && f.body.meta.path === knownPath, "got " + JSON.stringify(f && f.fileNode && f.fileNode.id));
  });
  test("F2 findFileNode unknown path returns null", () => {
    assert(nodesDb.findFileNode(["references/no-such-file-zzz.md"]) === null, "not null");
  });
  test("F3 fileNodeChildren ordered by meta.nodes then seq", () => {
    let found = null, children = null;
    for (const p of nodesDb.schema().files) {
      const f = nodesDb.findFileNode([p]);
      if (!f) continue;
      const ch = nodesDb.fileNodeChildren(f.fileNode.id, f.body);
      if (ch.length >= 2) { found = f; children = ch; break; }
    }
    assert(found, "no file node with 2+ children");
    const orderIds = (found.body.meta && Array.isArray(found.body.meta.nodes)) ? found.body.meta.nodes.map((m) => m.id) : [];
    const seqChildren = withDb((d) => d.prepare(
      "SELECT n.id FROM nodes n JOIN edges e ON e.project=n.project AND e.src=n.id " +
      "WHERE e.project=? AND e.dst=? AND e.rel='in_file' ORDER BY n.seq ASC"
    ).all("shiplab", found.fileNode.id).map((r) => r.id));
    const expected = [
      ...orderIds.filter((id) => seqChildren.includes(id)),
      ...seqChildren.filter((id) => !orderIds.includes(id)),
    ];
    assert(JSON.stringify(children.map((c) => c.id)) === JSON.stringify(expected), "child order differs from meta.nodes order");
  });
  test("F4 fileNodeChildren empty for file node without children", () => {
    const ch = nodesDb.fileNodeChildren(seedEmptyFile.id, { meta: { nodes: [] } });
    assert(Array.isArray(ch) && ch.length === 0, "len=" + ch.length);
  });
  test("F5 fileNodeChildren returns SKILL.md units with kind, text and meta", () => {
    const f = nodesDb.findFileNode(["SKILL.md"]);
    assert(f && f.body.meta.path === "SKILL.md", "SKILL.md file node missing");
    const ch = nodesDb.fileNodeChildren(f.fileNode.id, f.body);
    assert(ch.length === 469, "children=" + ch.length);
    assert(ch.some((c) => c.kind === "command" && /run\.sh|NOBUILD=|printf|awk/.test(c.text)), "command unit missing");
    assert(ch.every((c) => c.text && c.meta && c.meta.textSha256), "unit meta missing");
  });
  test("F6 missingFilters accepts a known file path and reports an unknown one", () => {
    assert(nodesDb.missingFilters({ file: knownPath }).length === 0, "known path flagged");
    assert(nodesDb.missingFilters({ file: "references/no-such-file-zzz.md" }).includes("file=references/no-such-file-zzz.md"), "unknown path not flagged");
  });
  test("F7 fileNodeChildren returns the seed stub child", () => {
    const f = nodesDb.findFileNode([stubRel]);
    assert(f, "stub file node missing");
    const ch = nodesDb.fileNodeChildren(f.fileNode.id, f.body);
    assert(ch.length === 1 && ch[0].text.includes("STUB SECTION CONTENT 12345"), "child mismatch");
  });

  // ---- Group G — backfill ------------------------------------------------
  test("G1 backfill --dry-run reports counts without writing", () => {
    const before = withDb((d) => d.prepare("SELECT COUNT(*) AS c FROM edges WHERE project=?").get("shiplab").c);
    const out = backfill(["--dry-run"]);
    assert(out.includes("DRY RUN"), out);
    assert(out.includes(tmpRoot), "not using temp DB: " + out);
    const after = withDb((d) => d.prepare("SELECT COUNT(*) AS c FROM edges WHERE project=?").get("shiplab").c);
    assert(before === after, `edges changed ${before} -> ${after}`);
  });

  const snapshotNodes = () => withDb((d) => ({
    nodes: JSON.stringify(d.prepare("SELECT id, text FROM nodes WHERE project=? ORDER BY id").all("shiplab")),
    tags: JSON.stringify(d.prepare("SELECT node_id, tag FROM tags WHERE project=? ORDER BY node_id, tag").all("shiplab")),
  }));
  const beforeG2 = snapshotNodes();
  let g2Out = "";
  test("G2 backfill write mode adds edges for unlinked notes", () => {
    g2Out = backfill([]);
    assert(/edges added=[1-9]/.test(g2Out), g2Out);
    const c = withDb((d) => d.prepare(
      "SELECT COUNT(*) AS c FROM edges WHERE project=? AND src=? AND rel='about' AND dst=?"
    ).get("shiplab", seedBackfillRule.id, "concept:module:PowerConduit").c);
    assert(c === 1, "about edge count=" + c);
  });
  test("G3 backfill is idempotent (second run adds 0 edges)", () => {
    const out = backfill([]);
    assert(out.includes("edges added=0"), out);
  });
  test("G4 backfill does not modify node text or tags", () => {
    const afterG2 = snapshotNodes();
    assert(afterG2.nodes === beforeG2.nodes, "node text changed");
    assert(afterG2.tags === beforeG2.tags, "tags changed");
  });
  test("G5 backfill skips kinds outside GRAPH_NOTE_KINDS", () => {
    assert(!nodesDb.GRAPH_NOTE_KINDS.includes("weapon"), "weapon should not be a graph note kind");
    const c = withDb((d) => d.prepare(
      "SELECT COUNT(*) AS c FROM edges WHERE project=? AND src=? AND rel='about' AND dst=?"
    ).get("shiplab", seedWeapon.id, "concept:module:PowerConduit").c);
    assert(c === 0, "weapon got about edge");
  });

  // ---- Group H — server integration --------------------------------------
  test("H1 handleStatus includes nodes/edges/tags counts", () => {
    const text = server.handleStatus().content[0].text;
    assert(/nodes=\d+ edges=\d+ tags=\d+/.test(text), text);
  });
  test("H2 handleQuery related_to returns linked nodes", () => {
    const text = server.handleQuery({ related_to: "concept:module:PowerConduit", limit: 10 }).content[0].text;
    assert(text.includes(seedBackfillRule.id) || text.includes(seedLinkedRule.id), text.slice(0, 300));
  });
  test("H3 handleModuleInfo includes GRAPH section for known subject", () => {
    const text = server.handleModuleInfo({ subject: "PowerConduit", limit: 20 }).content[0].text;
    assert(text.includes("GRAPH ("), text.slice(0, 500));
  });
  test("H4 handleModuleInfo unknown subject says No information found", () => {
    const text = server.handleModuleInfo({ subject: "zzzz_no_such_subject_zzzz" }).content[0].text;
    assert(text.includes("No information found"), text.slice(0, 500));
  });
  test("H5 handleQuery with no filter returns live schema", () => {
    const text = server.handleQuery({}).content[0].text;
    assert(text.includes("schema (live"), text.slice(0, 200));
  });
  test("H6 shiplab://schema resource returns kinds, tags, concepts", () => {
    const rr = server.readResource("shiplab://schema");
    const text = rr.contents[0].text;
    for (const k of ["kinds:", "tags:", "concepts:"]) assert(text.includes(k), "missing " + k);
  });
  test("H7 tool descriptions include the live schema line", () => {
    const tools = server.buildTools();
    const q = tools.find((t) => t.name === "shiplab_query");
    assert(q && q.description.includes("Live schema:"), "missing live schema line");
  });

  // ---- Group I — error handling and edge cases ---------------------------
  test("I1 limit 0 defaults to 10", () => {
    const res = nodesDb.queryNodes({ kind: "rule", limit: 0 });
    assert(res.nodes.length > 0 && res.nodes.length <= 10, "len=" + res.nodes.length);
  });
  test("I2 limit 100 clamps to 50", () => {
    const res = nodesDb.queryNodes({ kind: "rule", limit: 100 });
    assert(res.nodes.length > 0 && res.nodes.length <= 50, "len=" + res.nodes.length);
  });
  test("I3 functions handle a missing DB", () => {
    withRoot(noDbRoot, () => {
      assert(nodesDb.stats().exists === false, "stats");
      const q = nodesDb.queryNodes({ kind: "rule" });
      assert(q.total === 0 && q.nodes.length === 0, "queryNodes");
      const sc = nodesDb.schema();
      assert(sc.kinds.length === 0 && sc.tags.length === 0 && sc.concepts.length === 0 && sc.files.length === 0, "schema");
      assert(nodesDb.schemaText().includes("(none)"), "schemaText");
      assert(nodesDb.missingFilters({ kind: "rule" }).includes("kind=rule"), "missingFilters");
      assert(nodesDb.findFileNode(["x"]) === null, "findFileNode");
      assert(nodesDb.fileNodeChildren("n_x", {}).length === 0, "fileNodeChildren");
      const r = nodesDb.relatedNodes({ to: "concept:module:PowerConduit" });
      assert(r.nodes.length === 0 && r.total === 0, "relatedNodes");
      assert(nodesDb.inferConceptEdges({ text: "PowerConduit", tags: [], meta: {} }).length === 0, "inferConceptEdges");
      assert(nodesDb.conceptsForSubject("PowerConduit").length === 0, "conceptsForSubject");
    });
  });
  test("I4 conceptVocabulary does not crash on an empty DB", () => {
    withRoot(emptyProjRoot, () => {
      withDb((d) => {
        const v = nodesDb.conceptVocabulary(d);
        assert(Array.isArray(v) && v.length === 0, "got " + JSON.stringify(v));
      });
    });
  });
  test("I5 relatedNodes does not crash on a DB with no edges", () => {
    withRoot(emptyProjRoot, () => {
      const r = nodesDb.relatedNodes({ to: "concept:module:PowerConduit" });
      assert(r.nodes.length === 0 && r.total === 0, "got " + r.total);
    });
  });
  test("I6 inferConceptEdges handles empty concept vocabulary", () => {
    withRoot(emptyProjRoot, () => {
      const a = nodesDb.inferConceptEdges({ text: "PowerConduit", tags: [], meta: {} });
      assert(Array.isArray(a) && a.length === 0, "text-only should be empty: " + JSON.stringify(a));
      const b = nodesDb.inferConceptEdges({ text: "", tags: ["module:PowerConduit"], meta: {} });
      assert(b.some((e) => e.dst === "concept:module:PowerConduit"), "tag edge missing");
    });
  });
  test("I7 64K node text is stored and retrieved whole", () => {
    const res = nodesDb.queryNodes({ id: seedBig.id });
    assert(res.nodes.length === 1, "not found");
    assert(res.nodes[0].text.length === bigText.length, `len=${res.nodes[0].text.length} want=${bigText.length}`);
    assert(res.nodes[0].text.endsWith("END-MARKER"), "tail missing");
  });
  test("I8 backslash paths in file filter are normalised", () => {
    const res = nodesDb.queryNodes({ file: "references\\movement\\m4-damage-map.md", limit: 50 });
    assert(res.nodes.some((n) => n.id === seedFileNote.id), "seeded file note missing");
  });
}

let exitCode = 0;
try {
  main();
  console.log(`\n${passCount} passed, ${failCount} failed`);
  if (failCount > 0) exitCode = 1;
} catch (e) {
  console.error("HARNESS ERROR: " + (e && e.stack || e));
  exitCode = 1;
} finally {
  for (const dir of [tmpRoot, noDbRoot, emptyProjRoot]) {
    try { fs.rmSync(dir, { recursive: true, force: true }); } catch { /* ignore */ }
  }
}
process.exit(exitCode);
