#!/usr/bin/env node
// shiplab-nodes.js — read-only node query helper for the ship-lab MCP.
// This file is ship-lab code. It is not part of the copied Mosan code.
// It opens the ship-lab Mosan database read-only and runs SELECT queries.
// Project is fixed to "shiplab". The database path comes from the copied
// Mosan store (MOSAN_ROOT if set, else <ship-lab repo>/.mosan/mosan.db).

"use strict";

const fs = require("fs");
const store = require("./mosan/store.js");

const PROJECT = "shiplab";
const FILE_KIND = "resource-file-graph";

function slug() { return store.slugOf(PROJECT); }

function openDb() {
  if (!fs.existsSync(store.dbPath())) return null;
  const { DatabaseSync } = require("node:sqlite");
  const d = new DatabaseSync(store.dbPath());
  d.exec("PRAGMA busy_timeout = 5000");
  return d;
}

function parseBody(row) {
  let b = {};
  try { b = JSON.parse(row.body || "{}"); } catch { b = {}; }
  if (row.model && !b.model) b.model = row.model;
  return b;
}

function shape(row) {
  const b = parseBody(row);
  return {
    id: row.id,
    kind: row.kind,
    title: (b.meta && b.meta.title) || null,
    text: row.text || "",
    concept: (b.meta && b.meta.concept) || null,
    tags: Array.isArray(b.tags) ? b.tags : [],
    files: Array.isArray(b.files) ? b.files : [],
    model: row.model || b.model || null,
    meta: b.meta || null,
  };
}

function stats() {
  const d = openDb();
  if (!d) return { db: store.dbPath(), nodes: 0, edges: 0, tags: 0, exists: false };
  try {
    const s = slug();
    const n = d.prepare("SELECT COUNT(*) AS c FROM nodes WHERE project=?").get(s).c;
    const e = d.prepare("SELECT COUNT(*) AS c FROM edges WHERE project=?").get(s).c;
    const t = d.prepare("SELECT COUNT(*) AS c FROM tags WHERE project=?").get(s).c;
    return { db: store.dbPath(), nodes: n, edges: e, tags: t, exists: true };
  } finally { d.close(); }
}

// filters: kind, tag, concept (edges dst), contains (text), file (body meta.path
// or file: edge), id. All reads are SELECT only.
function queryNodes(f) {
  f = f || {};
  const limit = Math.min(Math.max(parseInt(f.limit || 10, 10) || 10, 1), 50);
  const d = openDb();
  if (!d) return { db: store.dbPath(), total: 0, nodes: [] };
  try {
    const s = slug();
    const where = ["n.project=?"];
    const params = [s];
    if (f.id) { where.push("n.id=?"); params.push(String(f.id)); }
    if (f.kind) { where.push("n.kind=?"); params.push(String(f.kind)); }
    if (f.contains) {
      where.push("lower(n.text) LIKE ?");
      params.push("%" + String(f.contains).toLowerCase().replace(/[%_\\]/g, "\\$&") + "%");
    }
    if (f.tag) {
      where.push("EXISTS (SELECT 1 FROM tags t WHERE t.project=n.project AND t.node_id=n.id AND t.tag=?)");
      params.push(String(f.tag));
    }
    if (f.concept) {
      where.push("EXISTS (SELECT 1 FROM edges e WHERE e.project=n.project AND e.src=n.id AND e.dst=?)");
      params.push(String(f.concept));
    }
    if (f.file) {
      const rel = String(f.file).replace(/\\/g, "/");
      where.push("(EXISTS (SELECT 1 FROM edges e2 WHERE e2.project=n.project AND e2.src=n.id AND e2.rel IN ('file','in_file') AND e2.dst=?) OR n.text LIKE ?)");
      params.push("file:" + rel, "%" + rel + "%");
    }
    const sql = "SELECT n.* FROM nodes n WHERE " + where.join(" AND ") + " ORDER BY n.seq DESC LIMIT ?";
    params.push(limit);
    const rows = d.prepare(sql).all(...params);
    return { db: store.dbPath(), total: rows.length, nodes: rows.map(shape) };
  } finally { d.close(); }
}

function findFileNode(relPaths) {
  const d = openDb();
  if (!d) return null;
  try {
    const s = slug();
    const rows = d.prepare("SELECT * FROM nodes WHERE project=? AND type='node' AND kind=? ORDER BY seq DESC")
      .all(s, FILE_KIND);
    for (const r of rows) {
      const b = parseBody(r);
      const p = b.meta && b.meta.path;
      if (p && relPaths.includes(p)) return { fileNode: shape(r), body: b };
    }
    return null;
  } finally { d.close(); }
}

// Child nodes of a file node: edges dst = file node id with rel 'in_file'.
// Order: by the order in meta.nodes of the file node, then by seq.
function fileNodeChildren(fileNodeId, fileBody) {
  const d = openDb();
  if (!d) return [];
  try {
    const s = slug();
    const rows = d.prepare(
      "SELECT n.* FROM nodes n JOIN edges e ON e.project=n.project AND e.src=n.id " +
      "WHERE e.project=? AND e.dst=? AND e.rel='in_file' ORDER BY n.seq ASC"
    ).all(s, fileNodeId);
    const byId = new Map(rows.map((r) => [r.id, shape(r)]));
    const out = [];
    const order = (fileBody && fileBody.meta && Array.isArray(fileBody.meta.nodes)) ? fileBody.meta.nodes : [];
    for (const m of order) { if (byId.has(m.id)) { out.push(byId.get(m.id)); byId.delete(m.id); } }
    for (const v of byId.values()) out.push(v);
    return out;
  } finally { d.close(); }
}

// Live schema for tool descriptions and no-match help. SELECT only.
function schema() {
  const d = openDb();
  const empty = { db: store.dbPath(), kinds: [], tags: [], concepts: [], files: [] };
  if (!d) return empty;
  try {
    const s = slug();
    const kinds = d.prepare("SELECT DISTINCT kind FROM nodes WHERE project=? AND kind IS NOT NULL AND kind!='' ORDER BY kind").all(s).map(r => r.kind);
    const tags = d.prepare("SELECT DISTINCT tag FROM tags WHERE project=? ORDER BY tag").all(s).map(r => r.tag);
    const concepts = d.prepare("SELECT DISTINCT dst FROM edges WHERE project=? AND dst LIKE 'concept:%' ORDER BY dst").all(s).map(r => r.dst);
    const files = d.prepare("SELECT DISTINCT json_extract(body,'$.meta.path') AS p FROM nodes WHERE project=? AND type='node' AND kind=? AND json_extract(body,'$.meta.path') IS NOT NULL ORDER BY p").all(s, FILE_KIND).map(r => r.p).filter(Boolean);
    return { db: store.dbPath(), kinds, tags, concepts, files };
  } finally { d.close(); }
}

function schemaText() {
  const sc = schema();
  const lines = [
    "schema (live, from ship-lab DB):",
    "kinds: " + (sc.kinds.length ? sc.kinds.join(", ") : "(none)"),
    "tags: " + (sc.tags.length ? sc.tags.join(", ") : "(none)"),
    "concepts: " + (sc.concepts.length ? sc.concepts.join(", ") : "(none)"),
    "files: " + sc.files.length + " resource node file(s)",
  ];
  return lines.join("\n");
}

// Report filter values that do not exist in the DB (for no-match help).
function missingFilters(f) {
  f = f || {};
  const sc = schema();
  const miss = [];
  if (f.kind && !sc.kinds.includes(String(f.kind))) miss.push(`kind=${f.kind}`);
  if (f.tag && !sc.tags.includes(String(f.tag))) miss.push(`tag=${f.tag}`);
  if (f.concept && !sc.concepts.includes(String(f.concept))) miss.push(`concept=${f.concept}`);
  if (f.file) {
    const rel = String(f.file).replace(/\\/g, "/");
    const known = sc.files.includes(rel) || sc.files.includes("skill/" + rel) || sc.files.includes(rel.replace(/^skill\//, ""));
    if (!known) miss.push(`file=${f.file}`);
  }
  return miss;
}

module.exports = { PROJECT, FILE_KIND, stats, queryNodes, findFileNode, fileNodeChildren, schema, schemaText, missingFilters };
