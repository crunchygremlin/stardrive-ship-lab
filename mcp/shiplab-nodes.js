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

// Edges out and in for one node (file: targets skipped). Used by shiplab_query
// to show a node's connections, and by the process step graph.
// Shipbuild process links: nodes tagged step:<slug>, hub lookup, links line (mosan: p_mxueq6ka_5776c0).
function linksFor(d, s, id, cap) {
  const limit = Math.min(Math.max(parseInt(cap || 12, 10) || 12, 1), 50);
  const out = [];
  const inc = [];
  for (const r of d.prepare("SELECT rel, dst FROM edges WHERE project=? AND src=? ORDER BY rel, dst").all(s, id)) {
    if (String(r.dst).indexOf("file:") === 0) continue;
    if (out.length < limit) out.push({ rel: r.rel, dst: r.dst });
  }
  for (const r of d.prepare("SELECT rel, src FROM edges WHERE project=? AND dst=? ORDER BY rel, src").all(s, id)) {
    if (String(r.src).indexOf("file:") === 0) continue;
    if (inc.length < limit) inc.push({ rel: r.rel, src: r.src });
  }
  return { out, in: inc };
}

function nodeLinks(id, cap) {
  const d = openDb();
  if (!d) return { out: [], in: [] };
  try { return linksFor(d, slug(), String(id), cap); } finally { d.close(); }
}

// Step slug for a step name: "power calculation" -> "power-calculation".
function stepSlug(name) {
  return String(name == null ? "" : name).trim().toLowerCase()
    .replace(/^step:/, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

// Step node for a step name or node id: node tagged step:<slug>, newest first.
function findStepNode(name) {
  const raw = String(name == null ? "" : name).trim();
  if (!raw) return null;
  const d = openDb();
  if (!d) return null;
  try {
    const s = slug();
    if (raw.indexOf("n_") === 0) {
      const r = d.prepare("SELECT * FROM nodes WHERE project=? AND id=?").get(s, raw);
      return r ? shape(r) : null;
    }
    const tag = "step:" + stepSlug(raw);
    const r = d.prepare(
      "SELECT n.* FROM nodes n JOIN tags t ON t.project=n.project AND t.node_id=n.id " +
      "WHERE n.project=? AND t.tag=? ORDER BY n.seq DESC LIMIT 1"
    ).get(s, tag);
    return r ? shape(r) : null;
  } finally { d.close(); }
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
    if (f.related_to) {
      const rel = relatedNodes({ to: f.related_to, depth: f.depth, limit: 50 });
      if (!rel.nodes.length) return { db: store.dbPath(), total: 0, nodes: [] };
      where.push("n.id IN (" + rel.nodes.map(() => "?").join(",") + ")");
      params.push(...rel.nodes.map((n) => n.id));
    }
    const sql = "SELECT n.* FROM nodes n WHERE " + where.join(" AND ") + " ORDER BY n.seq DESC LIMIT ?";
    params.push(limit);
    const rows = d.prepare(sql).all(...params);
    const nodes = rows.map((row) => {
      const n = shape(row);
      n.links = linksFor(d, s, n.id, 12);
      return n;
    });
    return { db: store.dbPath(), total: rows.length, nodes };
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

// ---- graph: concept inference + traversal --------------------------------
// A note or design-state links into the graph through meta.edges. Those
// concept edges are inferred from the structured ship fields (hull, race,
// module, design) and from concept names the text mentions.

const TAG_CONCEPT_FAMILY = { hull: "hull", race: "race", module: "module", design: "ship" };
const GRAPH_NOTE_KINDS = ["rule", "gotcha", "lesson", "note", "decision", "observation", "design-state", "log", "closeout", "review"];
const KIND_RANK = { rule: 0, lesson: 1, gotcha: 2, decision: 3, note: 4, "design-state": 5, log: 6, observation: 7, closeout: 8, review: 9 };

function cleanName(v) {
  let s = String(v == null ? "" : v).trim().replace(/\s+/g, " ");
  if (/^Type[IVXLC]+$/.test(s)) s = "Type " + s.slice(4);
  return s;
}

function escapeRe(s) { return String(s).replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }

// All concept targets the DB knows: edge targets, node meta.concept, the
// concept targets implied by structured tags, and hull names seen in text.
function conceptVocabulary(d) {
  const s = slug();
  const concepts = new Set();
  for (const r of d.prepare("SELECT DISTINCT dst FROM edges WHERE project=? AND dst LIKE 'concept:%'").all(s)) concepts.add(r.dst);
  for (const r of d.prepare("SELECT DISTINCT json_extract(body,'$.meta.concept') AS c FROM nodes WHERE project=?").all(s)) {
    if (r.c && String(r.c).indexOf("concept:") === 0) concepts.add(String(r.c));
  }
  for (const r of d.prepare("SELECT DISTINCT tag FROM tags WHERE project=?").all(s)) {
    const m = /^(hull|race|module|design):(.+)$/.exec(String(r.tag));
    if (m && cleanName(m[2])) concepts.add("concept:" + TAG_CONCEPT_FAMILY[m[1]] + ":" + cleanName(m[2]));
  }
  for (const r of d.prepare("SELECT text FROM nodes WHERE project=? AND text LIKE '%Type %'").all(s)) {
    for (const m of String(r.text || "").match(/\bType\s+[IVXLC]+\b/g) || []) concepts.add("concept:hull:" + cleanName(m));
  }
  return [...concepts];
}

// Leaf name to look for in text, or null when the concept is not text-matched.
function conceptLeaf(dst) {
  const s = String(dst || "");
  if (s.indexOf("concept:") !== 0) return null;
  const parts = s.slice(8).split(":");
  const family = parts[0];
  const leaf = cleanName(parts.slice(1).join(":"));
  if (!leaf) return null;
  if (family === "file" || family === "meta" || family === "placement") return null;
  if (family === "cluster") return /^C\d+$/i.test(leaf) ? leaf : null;
  if (family === "knob") return /[-_]/.test(leaf) ? leaf : null;
  return leaf.length >= 3 ? leaf : null;
}

// Matchers for the concept vocabulary: [{ dst, re }], built once and reused.
function conceptMatchers(d) {
  const mats = [];
  for (const dst of conceptVocabulary(d)) {
    const leaf = conceptLeaf(dst);
    if (!leaf) continue;
    mats.push({ dst, re: new RegExp("(?<![A-Za-z0-9_])" + escapeRe(leaf) + "(?![A-Za-z0-9_])", "i") });
  }
  return mats;
}

// Concept edges for a note/design-state: [{ rel: "about", dst: "concept:..." }].
// Pass matchers from conceptMatchers(d) to scan many nodes with one vocabulary read.
function inferConceptEdges(rec, matchers) {
  rec = rec || {};
  const text = String(rec.text || "");
  const tags = Array.isArray(rec.tags) ? rec.tags.map(String) : [];
  const meta = rec.meta && typeof rec.meta === "object" ? rec.meta : {};
  let pre = matchers;
  if (!pre) {
    const d = openDb();
    if (!d) return [];
    try { pre = conceptMatchers(d); } finally { d.close(); }
  }
  {
    const found = new Map();
    const add = (family, value) => {
      const v = cleanName(value);
      if (v) found.set("concept:" + family + ":" + v, "about");
    };
    for (const t of tags) {
      const m = /^(hull|race|module|design):(.+)$/.exec(t);
      if (m) add(TAG_CONCEPT_FAMILY[m[1]], m[2]);
      const sm = /^subject:module\s+(.+)$/.exec(t);
      if (sm && /[a-z][A-Z]|[a-z] [A-Z]|[_\d]/.test(sm[1])) add("module", sm[1]);
    }
    if (meta.hull) add("hull", meta.hull);
    if (meta.race) add("race", meta.race);
    if (meta.module) add("module", meta.module);
    if (meta.design_name || meta.design) add("ship", meta.design_name || meta.design);
    const hay = [text, tags.join(" "), JSON.stringify(meta)].join("\n");
    if (hay.trim()) {
      for (const { dst, re } of pre) {
        if (found.has(dst)) continue;
        if (re.test(hay)) found.set(dst, "about");
      }
    }
    return [...found].map(([dst, rel]) => ({ rel, dst }));
  }
}

// Concept targets for a subject name (e.g. "PowerConduit" -> concept:module:PowerConduit).
function conceptsForSubject(subject, extra) {
  const raw = cleanName(subject);
  const out = new Set();
  if (raw.indexOf("concept:") === 0) { out.add(raw); return [...out]; }
  const d = openDb();
  if (d) {
    try {
      const want = raw.toLowerCase();
      if (want) {
        for (const dst of conceptVocabulary(d)) {
          const leaf = conceptLeaf(dst);
          if (leaf && leaf.toLowerCase() === want) out.add(dst);
        }
      }
    } finally { d.close(); }
  }
  const ex = extra || {};
  if (ex.hull) out.add("concept:hull:" + cleanName(ex.hull));
  if (ex.race) out.add("concept:race:" + cleanName(ex.race));
  if (ex.module) out.add("concept:module:" + cleanName(ex.module));
  return [...out].slice(0, 4);
}

// Walk the graph: nodes linked to target (node id or concept:*) in any
// direction. depth=2 also expands the neighbors' other concepts/links.
function relatedNodes(f) {
  f = f || {};
  const target = String(f.to || "").trim();
  const depth = Math.min(Math.max(parseInt(f.depth || 1, 10) || 1, 1), 2);
  const limit = Math.min(Math.max(parseInt(f.limit || 20, 10) || 20, 1), 50);
  const d = openDb();
  if (!d || !target) return { db: store.dbPath(), target, nodes: [], total: 0 };
  try {
    const s = slug();
    const seen = new Set([target]);
    let frontier = [target];
    const found = new Map();
    for (let dist = 1; dist <= depth; dist++) {
      const next = [];
      for (const cur of frontier) {
        const rows = d.prepare("SELECT src, rel, dst FROM edges WHERE project=? AND (src=? OR dst=?)").all(s, cur, cur);
        for (const r of rows) {
          const other = r.src === cur ? r.dst : r.src;
          if (!other || other.indexOf("file:") === 0) continue;
          if (seen.has(other)) continue;
          seen.add(other);
          next.push(other);
          if (other.indexOf("concept:") === 0) continue;
          let rec = found.get(other);
          if (!rec) { rec = { id: other, dist, rels: new Set() }; found.set(other, rec); }
          if (rec.rels.size < 8) rec.rels.add(r.rel);
        }
      }
      frontier = next;
      if (!frontier.length) break;
    }
    const ids = [...found.keys()];
    if (!ids.length) return { db: store.dbPath(), target, nodes: [], total: 0 };
    const rows = d.prepare("SELECT * FROM nodes WHERE project=? AND id IN (" + ids.map(() => "?").join(",") + ")").all(s, ...ids);
    const byId = new Map(rows.map((r) => [r.id, r]));
    const out = [];
    for (const rec of found.values()) {
      const row = byId.get(rec.id);
      if (!row) continue;
      const n = shape(row);
      n.dist = rec.dist;
      n.rels = [...rec.rels];
      out.push(n);
    }
    out.sort((a, b) => a.dist - b.dist || (KIND_RANK[a.kind] == null ? 50 : KIND_RANK[a.kind]) - (KIND_RANK[b.kind] == null ? 50 : KIND_RANK[b.kind]));
    return { db: store.dbPath(), target, nodes: out.slice(0, limit), total: out.length };
  } finally { d.close(); }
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
    const known = sc.files.includes(rel) || sc.files.includes("references/" + rel) || sc.files.includes(rel.replace(/^references\//, ""));
    if (!known) miss.push(`file=${f.file}`);
  }
  return miss;
}

// Latest audit node: { id, date, days, verdict, failing } or null.
function auditInfo(now) {
  const d = openDb();
  if (!d) return null;
  try {
    const s = slug();
    const r = d.prepare("SELECT id, body, created, text FROM nodes WHERE project=? AND kind='audit' ORDER BY seq DESC LIMIT 1").get(s);
    if (!r) return null;
    let b = {};
    try { b = JSON.parse(r.body || "{}"); } catch { b = {}; }
    const meta = b.meta || {};
    const date = meta.date || String(r.created || "").slice(0, 10) || null;
    let days = null;
    if (date) {
      const t = Date.parse(date + "T00:00:00Z");
      if (!Number.isNaN(t)) {
        const cur = now ? new Date(now) : new Date();
        const today = Date.UTC(cur.getUTCFullYear(), cur.getUTCMonth(), cur.getUTCDate());
        days = Math.max(0, Math.floor((today - t) / 86400000));
      }
    }
    return { id: r.id, date, days, verdict: meta.verdict || null, failing: Array.isArray(meta.failing) ? meta.failing : [] };
  } finally { d.close(); }
}

// Newest note-like nodes (for shiplab_status).
function recentNodes(limit) {
  const lim = Math.min(Math.max(parseInt(limit || 5, 10) || 5, 1), 20);
  const d = openDb();
  if (!d) return [];
  try {
    const s = slug();
    const rows = d.prepare("SELECT * FROM nodes WHERE project=? AND kind IN ('note','decision','gotcha','lesson','observation','closeout','review','audit') ORDER BY seq DESC LIMIT ?").all(s, lim);
    return rows.map(shape);
  } finally { d.close(); }
}

// Newest chronicle node, or null.
function chronicleNode() {
  const d = openDb();
  if (!d) return null;
  try {
    const s = slug();
    const r = d.prepare("SELECT * FROM nodes WHERE project=? AND kind='chronicle' ORDER BY seq DESC LIMIT 1").get(s);
    return r ? shape(r) : null;
  } finally { d.close(); }
}

module.exports = {
  PROJECT, FILE_KIND, GRAPH_NOTE_KINDS, stats, queryNodes, findFileNode, fileNodeChildren,
  schema, schemaText, missingFilters, conceptMatchers, inferConceptEdges, conceptsForSubject, relatedNodes,
  conceptVocabulary, conceptLeaf, auditInfo, recentNodes, chronicleNode,
  linksFor, nodeLinks, stepSlug, findStepNode,
};
