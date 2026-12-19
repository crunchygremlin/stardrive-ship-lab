#!/usr/bin/env node
// graph-backfill.js — link existing notes and design-states into the graph.
// Adds a `about concept:*` edge for every concept the note names in its tags,
// meta fields, or text. Safe to re-run: existing edges are kept.
//   node mcp/graph-backfill.js --dry-run   (report only)
//   node mcp/graph-backfill.js             (write edges)
"use strict";

const fs = require("fs");
const { DatabaseSync } = require("node:sqlite");
const nodesDb = require("./shiplab-nodes");
const store = require("./mosan/store");

const DRY = process.argv.includes("--dry-run");
const dbPath = store.dbPath();
if (!fs.existsSync(dbPath)) {
  console.error("no DB at " + dbPath);
  process.exit(1);
}
const d = new DatabaseSync(dbPath);
d.exec("PRAGMA busy_timeout = 5000");
const slug = store.slugOf("shiplab");
const kinds = nodesDb.GRAPH_NOTE_KINDS;
const rows = d.prepare(
  "SELECT id, kind, text, body FROM nodes WHERE project=? AND kind IN (" + kinds.map(() => "?").join(",") + ") ORDER BY seq"
).all(slug, ...kinds);

let added = 0, touched = 0;
const perKind = {};
const matchers = nodesDb.conceptMatchers(d);
if (!DRY) d.exec("BEGIN");
try {
  for (const r of rows) {
    let b = {};
    try { b = JSON.parse(r.body || "{}"); } catch { b = {}; }
    const edges = nodesDb.inferConceptEdges({
      text: r.text || "",
      tags: Array.isArray(b.tags) ? b.tags : [],
      meta: b.meta || {},
    }, matchers);
    let n = 0;
    for (const e of edges) {
      const ex = d.prepare("SELECT COUNT(*) AS c FROM edges WHERE project=? AND src=? AND rel=? AND dst=?")
        .get(slug, r.id, e.rel, e.dst).c;
      if (ex) continue;
      if (!DRY) d.prepare("INSERT OR IGNORE INTO edges(project,src,rel,dst) VALUES (?,?,?,?)").run(slug, r.id, e.rel, e.dst);
      n++;
      added++;
    }
    if (n) { touched++; perKind[r.kind] = (perKind[r.kind] || 0) + n; }
  }
  if (!DRY) d.exec("COMMIT");
} catch (err) {
  if (!DRY) { try { d.exec("ROLLBACK"); } catch { /* ignore */ } }
  d.close();
  console.error("backfill failed: " + err.message);
  process.exit(1);
}
console.log((DRY ? "DRY RUN " : "") + "db=" + dbPath);
console.log("nodes scanned=" + rows.length + " nodes touched=" + touched + " edges added=" + added);
console.log("edges by kind: " + JSON.stringify(perKind));
d.close();
