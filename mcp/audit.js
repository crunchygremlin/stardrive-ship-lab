#!/usr/bin/env node
// audit.js — ship-lab Mosan audit (plan/mosan-as-source-design.md §4.2, §5 Phase 4, §6).
// Run: node mcp/audit.js [--append]
//      node mcp/audit.js --skill [doc] [--label L] [--concept C]
// Exit: 0 GREEN/AMBER (or gate PASS), 2 RED (deep-evaluation trigger), 1 gate FAIL.
// Plain audit reads Mosan nodes only. --skill also reads the source doc to prove
// that every heading, table row, command, query, reference and unit is in Mosan.
"use strict";
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const store = require("./mosan/store");
const { DatabaseSync } = require("node:sqlite");

const PROJECT = "shiplab";
const SENTINEL = "SHIPLAB-MCP-v1";
const sha = (s) => crypto.createHash("sha256").update(String(s), "utf8").digest("hex");

function openDb() {
  const dbPath = store.dbPath();
  if (!fs.existsSync(dbPath)) return null;
  const d = new DatabaseSync(dbPath);
  d.exec("PRAGMA busy_timeout = 5000");
  return d;
}
function parseBody(row) {
  try { return JSON.parse(row.body || "{}"); } catch { return {}; }
}

// Pure trigger: results = [{id, pass:"A"|"B", ok}], prevFailing = [ids last run]
// RED if same id failed last run, any B fail, or >=2 A fails. AMBER if exactly 1 A fail.
function verdict(results, prevFailing) {
  const prev = new Set(prevFailing || []);
  const fails = results.filter((r) => !r.ok);
  const aFails = fails.filter((r) => r.pass === "A");
  const bFails = fails.filter((r) => r.pass === "B");
  const repeated = fails.filter((r) => prev.has(r.id));
  let state = "GREEN";
  if (bFails.length || aFails.length >= 2 || repeated.length) state = "RED";
  else if (aFails.length === 1) state = "AMBER";
  return { state, failing: fails.map((r) => r.id),
    aPass: results.filter((r) => r.pass === "A" && r.ok).length,
    aTotal: results.filter((r) => r.pass === "A").length,
    bPass: results.filter((r) => r.pass === "B" && r.ok).length,
    bTotal: results.filter((r) => r.pass === "B").length };
}

// Latest audit node in Mosan: { id, date, days, verdict, failing } or null.
function lastAudit(now) {
  const d = openDb();
  if (!d) return null;
  try {
    const r = d.prepare("SELECT id, body, created, text FROM nodes WHERE project=? AND kind='audit' ORDER BY seq DESC LIMIT 1").get(store.slugOf(PROJECT));
    if (!r) return null;
    const meta = parseBody(r).meta || {};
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

function checks() {
  const out = [];
  const push = (id, pass, ok, detail) => out.push({ id, pass, ok: !!ok, detail: detail || "" });
  const d = openDb();
  if (!d) {
    for (const [id, pass] of [["A1", "A"], ["A2", "A"], ["A3", "A"], ["A4", "A"], ["A5", "A"], ["A6", "A"], ["B1", "B"], ["B2", "B"], ["B3", "B"], ["B4", "B"]]) {
      push(id, pass, false, "no DB at " + store.dbPath());
    }
    return out;
  }
  try {
    const slug = store.slugOf(PROJECT);
    const one = (sql, ...a) => d.prepare(sql).get(...a);
    const all = (sql, ...a) => d.prepare(sql).all(...a);
    const nodes = one("SELECT COUNT(*) c FROM nodes WHERE project=?", slug).c;
    const edges = one("SELECT COUNT(*) c FROM edges WHERE project=?", slug).c;
    const tags = one("SELECT COUNT(DISTINCT tag) c FROM tags WHERE project=?", slug).c;
    const kinds = all("SELECT DISTINCT kind k FROM nodes WHERE project=? AND kind IS NOT NULL AND kind!=''", slug).map((r) => r.k);
    const concepts = one("SELECT COUNT(DISTINCT dst) c FROM edges WHERE project=? AND dst LIKE 'concept:%'", slug).c;

    // A1 schema present
    const needKinds = ["rule", "note", "resource-file-graph", "skill-map", "command", "query", "table-row", "procedure", "design-state"];
    const missKinds = needKinds.filter((k) => !kinds.includes(k));
    push("A1", "A", nodes > 0 && edges > 0 && tags > 0 && concepts > 0 && !missKinds.length,
      `nodes=${nodes} edges=${edges} tags=${tags} concepts=${concepts}` + (missKinds.length ? " missing kinds=" + missKinds.join(",") : ""));

    const docs = all("SELECT id, body FROM nodes WHERE project=? AND kind='resource-file-graph' AND json_extract(body,'$.meta.path') IS NOT NULL", slug)
      .map((r) => { const b = parseBody(r); return { id: r.id, path: b.meta.path, meta: b.meta || {} }; });
    const skillDoc = docs.find((x) => x.path === "SKILL.md");
    const fleetDoc = docs.find((x) => String(x.path).endsWith("fleet-design/SKILL.md"));
    const fnPaths = new Set(docs.map((x) => x.path));

    // A2 file nodes present with coverage
    let a2ok = !!skillDoc && !!fleetDoc;
    const a2 = [];
    for (const doc of [skillDoc, fleetDoc]) {
      if (!doc) continue;
      const kids = one("SELECT COUNT(*) c FROM nodes n JOIN edges e ON e.project=n.project AND e.src=n.id WHERE e.project=? AND e.dst=? AND e.rel='in_file'", slug, doc.id).c;
      const declared = Array.isArray(doc.meta.nodes) ? doc.meta.nodes.length : 0;
      const ok = (doc.meta.coveragePct || 0) >= 95 && !!doc.meta.sha256 && kids > 0 && kids === declared;
      if (!ok) a2ok = false;
      a2.push(`${doc.path === "SKILL.md" ? "SKILL.md" : "fleet-design/SKILL.md"}:${kids}/${declared} units ${doc.meta.coveragePct}%`);
    }
    push("A2", "A", a2ok, a2.join("; ") || "no file nodes");

    // A3 rules and notes linked (each topic node has at least one edge)
    const topicKinds = ["rule", "gotcha", "lesson", "note", "decision", "observation", "procedure", "design-state"];
    const ph = topicKinds.map(() => "?").join(",");
    const topicTotal = one(`SELECT COUNT(*) c FROM nodes WHERE project=? AND kind IN (${ph})`, slug, ...topicKinds).c;
    const unlinkedTopics = one(`SELECT COUNT(*) c FROM nodes n WHERE n.project=? AND n.kind IN (${ph}) AND NOT EXISTS (SELECT 1 FROM edges e WHERE e.project=n.project AND (e.src=n.id OR e.dst=n.id))`, slug, ...topicKinds).c;
    push("A3", "A", topicTotal > 0 && unlinkedTopics === 0, `${topicTotal} topic nodes, ${unlinkedTopics} unlinked`);

    // A4 no missing references: see_also file:<rel> must match a file node path
    const seeFile = all("SELECT DISTINCT dst FROM edges WHERE project=? AND rel='see_also' AND dst LIKE 'file:%'", slug).map((r) => r.dst);
    const badRefs = seeFile.filter((dst) => !fnPaths.has(dst.slice(5)));
    push("A4", "A", badRefs.length === 0, `${seeFile.length} reference targets, ${badRefs.length} missing` + (badRefs.length ? " (" + badRefs.slice(0, 3).join(",") + ")" : ""));

    // A5 mod concept edges: every node with path references/mods/<slug>/... links to concept:mod:<slug>
    const modPaths = all("SELECT n.id, json_extract(n.body,'$.meta.path') p FROM nodes n WHERE n.project=? AND json_extract(n.body,'$.meta.path') LIKE 'references/mods/%/%'", slug);
    const missingMod = [];
    for (const r of modPaths) {
      const m = /^references\/mods\/([^/]+)\//.exec(r.p);
      if (!m) continue;
      if (!one("SELECT 1 x FROM edges WHERE project=? AND src=? AND dst=?", slug, r.id, "concept:mod:" + m[1])) missingMod.push(r.id);
    }
    const modEdges = one("SELECT COUNT(*) c FROM edges WHERE project=? AND dst LIKE 'concept:mod:%'", slug).c;
    push("A5", "A", modEdges > 0 && missingMod.length === 0, `${modPaths.length} mod-path nodes, ${missingMod.length} missing mod edge, ${modEdges} concept:mod edges`);

    // A6 coverage after transfer: every declared unit exists with a text hash and a span
    let a6ok = true;
    const a6 = [];
    for (const doc of [skillDoc, fleetDoc]) {
      if (!doc) { a6ok = false; continue; }
      const kids = all("SELECT n.id, n.body FROM nodes n JOIN edges e ON e.project=n.project AND e.src=n.id WHERE e.project=? AND e.dst=? AND e.rel='in_file'", slug, doc.id);
      const byId = new Map(kids.map((k) => [k.id, k]));
      const declared = Array.isArray(doc.meta.nodes) ? doc.meta.nodes : [];
      let bad = 0;
      for (const mnode of declared) {
        const k = byId.get(mnode.id);
        if (!k) { bad++; continue; }
        const km = parseBody(k).meta || {};
        if (!km.textSha256 || !Array.isArray(km.span) || km.span.length !== 2) bad++;
      }
      if (bad || kids.length !== declared.length) a6ok = false;
      a6.push(`${doc.path === "SKILL.md" ? "SKILL.md" : "fleet-design/SKILL.md"}:${kids.length}/${declared.length} units, ${bad} bad`);
    }
    push("A6", "A", a6ok, a6.join("; "));

    // B1 every node has an edge
    const allNoEdge = one("SELECT COUNT(*) c FROM nodes n WHERE n.project=? AND NOT EXISTS (SELECT 1 FROM edges e WHERE e.project=n.project AND (e.src=n.id OR e.dst=n.id))", slug).c;
    push("B1", "B", allNoEdge === 0, `${allNoEdge} nodes without edges`);

    // B2 no section-sized nodes
    const rs = one("SELECT COUNT(*) c FROM nodes WHERE project=? AND kind='resource-section'", slug).c;
    const maxRow = one("SELECT kind, LENGTH(text) l FROM nodes WHERE project=? ORDER BY l DESC LIMIT 1", slug);
    const maxLen = maxRow ? maxRow.l : 0;
    push("B2", "B", rs === 0 && maxLen <= 10000, `${rs} resource-section nodes; max text ${maxLen} chars (${maxRow ? maxRow.kind : "-"})`);

    // B3 compaction anchor kept in SKILL.md nodes
    const anchor = one("SELECT COUNT(*) c FROM nodes WHERE project=? AND json_extract(body,'$.meta.path')='SKILL.md' AND text LIKE '%SHIPLAB-MCP-v1%'", slug).c;
    const reload = one("SELECT COUNT(*) c FROM nodes WHERE project=? AND json_extract(body,'$.meta.path')='SKILL.md' AND text LIKE '%Reload on compaction%'", slug).c;
    push("B3", "B", anchor > 0 && reload > 0, `${anchor} sentinel nodes, ${reload} reload nodes`);

    // B4 load tiers kept in SKILL.md nodes
    const tiers = ["T0: this file", "T1: the one section", "T2: a whole large file"].map((n) =>
      one("SELECT COUNT(*) c FROM nodes WHERE project=? AND json_extract(body,'$.meta.path')='SKILL.md' AND text LIKE ?", slug, "%" + n + "%").c);
    push("B4", "B", tiers.every((c) => c > 0), `T0=${tiers[0]} T1=${tiers[1]} T2=${tiers[2]}`);
    return out;
  } finally { d.close(); }
}

// --skill gate: every part of the source doc is a Mosan node (Phase 4 step 1).
function skillGate(opts) {
  opts = opts || {};
  let chosenDoc = opts.doc;
  if (!chosenDoc) {
    chosenDoc = path.join(__dirname, "..", "skill", "SKILL.md");
    if (!fs.existsSync(chosenDoc)) {
      const archiveDir = path.join(__dirname, "..", "archive");
      if (fs.existsSync(archiveDir)) {
        const archived = fs.readdirSync(archiveDir).filter((n) => /^SKILL\.md\./.test(n)).sort();
        if (archived.length) chosenDoc = path.join(archiveDir, archived[archived.length - 1]);
      }
    }
  }
  const docPath = path.resolve(chosenDoc);
  const label = opts.label || "SKILL.md";
  const concept = opts.concept || (label === "SKILL.md" ? "concept:file:SKILL.md" : "concept:file:" + label.replace(/[^A-Za-z0-9]+/g, "__").replace(/^__|__$/g, ""));
  const lines = [];
  let ok = true;
  const add = (name, pass, detail) => { if (!pass) ok = false; lines.push((pass ? "ok   " : "FAIL ") + name + ": " + detail); };
  if (!fs.existsSync(docPath)) return { ok: false, counts: {}, lines: ["FAIL doc: not found at " + docPath] };
  const doc = fs.readFileSync(docPath, "utf8");
  const { buildPlan } = require("./skill-extract.js");
  const plan = buildPlan(doc, { doc: docPath, label, concept });
  const d = openDb();
  if (!d) return { ok: false, counts: {}, lines: ["FAIL db: not found at " + store.dbPath()] };
  try {
    const slug = store.slugOf(PROJECT);
    const frow = d.prepare("SELECT id, body FROM nodes WHERE project=? AND kind='resource-file-graph' AND json_extract(body,'$.meta.path')=? ORDER BY seq DESC LIMIT 1").get(slug, label);
    const fmeta = frow ? (parseBody(frow).meta || {}) : {};
    const kids = frow ? d.prepare("SELECT n.id, n.kind, n.text, n.body FROM nodes n JOIN edges e ON e.project=n.project AND e.src=n.id WHERE e.project=? AND e.dst=? AND e.rel='in_file'").all(slug, frow.id) : [];
    const byKey = new Map();
    for (const k of kids) { const m = parseBody(k).meta || {}; if (m.key) byKey.set(m.key, { k, m }); }
    const kidKind = (kind) => kids.filter((k) => k.kind === kind).length;
    const rowKinds = ["table-row", "progress-row", "goal", "stance", "matrix-row"];
    const rowCount = kids.filter((k) => rowKinds.includes(k.kind)).length;
    const fnPaths = new Set(d.prepare("SELECT json_extract(body,'$.meta.path') p FROM nodes WHERE project=? AND kind='resource-file-graph' AND json_extract(body,'$.meta.path') IS NOT NULL").all(slug).map((r) => r.p));
    const uniqueRefs = [...new Set(plan.units.flatMap((u) => u.refs || []))];
    const refsMissingDb = uniqueRefs.filter((p) => !fnPaths.has(p));
    const oldLeft = d.prepare("SELECT COUNT(*) c FROM nodes WHERE project=? AND (kind='resource-section' OR (kind='resource-file-graph' AND id<>?)) AND json_extract(body,'$.meta.path')=?").get(slug, frow ? frow.id : "", label).c;
    const noEdge = kids.filter((k) => !d.prepare("SELECT 1 x FROM edges WHERE project=? AND (src=? OR dst=?) LIMIT 1").get(slug, k.id, k.id)).length;
    let keyMiss = 0, shaBad = 0, kindBad = 0;
    for (const u of plan.units) {
      const hit = byKey.get(u.key);
      if (!hit) { keyMiss++; continue; }
      if (hit.m.textSha256 !== sha(u.text)) shaBad++;
      if (hit.k.kind !== u.kind) kindBad++;
    }
    const maxKidLen = kids.reduce((mx, k) => Math.max(mx, String(k.text || "").length), 0);
    add("doc sha", !!frow && fmeta.sha256 === plan.sha256, frow ? (fmeta.sha256 === plan.sha256 ? "file node matches " + plan.sha256.slice(0, 12) : "file node sha differs") : "no file node for " + label);
    add("headings", plan.headings.doc === plan.headings.mapped && plan.headings.missing.length === 0 && kidKind("skill-map") === plan.headings.doc, `${plan.headings.mapped}/${plan.headings.doc} mapped, DB skill-map ${kidKind("skill-map")}`);
    add("tables", kidKind("table-intro") === plan.tables.headers && rowCount === plan.tables.rows, `${plan.tables.headers} headers, ${plan.tables.rows} rows (DB: ${kidKind("table-intro")} intros, ${rowCount} rows)`);
    add("commands", kidKind("command") === plan.commands, `${plan.commands} commands (DB ${kidKind("command")})`);
    add("queries", kidKind("query") === plan.queries, `${plan.queries} queries (DB ${kidKind("query")})`);
    add("references", plan.refs.unique === plan.refs.mapped && plan.refs.missing.length === 0 && refsMissingDb.length === 0, `${plan.refs.mapped}/${plan.refs.unique} mapped` + (plan.refs.missing.length ? " missing " + plan.refs.missing.join(",") : "") + (refsMissingDb.length ? " no file node " + refsMissingDb.join(",") : ""));
    add("units", kids.length === plan.units.length && keyMiss === 0 && shaBad === 0 && kindBad === 0 && plan.verbatimBad === 0, `${kids.length}/${plan.units.length} units, key miss ${keyMiss}, sha bad ${shaBad}, kind bad ${kindBad}`);
    add("coverage", (fmeta.coveragePct || 0) >= 95, `${fmeta.coveragePct}%`);
    add("graph", noEdge === 0 && oldLeft === 0, `units without edges=${noEdge}, old section nodes left=${oldLeft}, max unit ${maxKidLen} chars`);
    return { ok, lines, fileNode: frow ? frow.id : null,
      counts: { units: kids.length, expected: plan.units.length, headings: plan.headings.doc, mapped: plan.headings.mapped, tables: plan.tables.headers, rows: plan.tables.rows, commands: plan.commands, queries: plan.queries, refs: plan.refs.unique, coveragePct: fmeta.coveragePct, oldLeft, noEdge } };
  } finally { d.close(); }
}

function args() {
  const a = process.argv.slice(2);
  const o = {};
  for (let i = 0; i < a.length; i++) {
    const k = a[i];
    if (k === "--append") { o.append = true; continue; }
    if (k === "--skill") { o.skill = true; if (a[i + 1] && !a[i + 1].startsWith("--")) o.doc = a[++i]; continue; }
    if (k === "--doc") { o.doc = a[++i]; continue; }
    if (k === "--label") { o.label = a[++i]; continue; }
    if (k === "--concept") { o.concept = a[++i]; continue; }
  }
  return o;
}

function main() {
  const o = args();
  if (o.skill) {
    const g = skillGate(o);
    for (const l of g.lines) console.log(l);
    console.log(g.ok ? "GATE PASS" : "GATE FAIL");
    process.exit(g.ok ? 0 : 1);
  }
  const prev = lastAudit();
  const results = checks();
  const v = verdict(results, prev ? prev.failing : []);
  for (const r of results) console.log(`${r.ok ? "ok" : "FAIL"} ${r.id} [${r.pass}] ${r.detail}`);
  console.log(`VERDICT ${v.state} A:${v.aPass}/${v.aTotal} B:${v.bPass}/${v.bTotal} failing=${v.failing.join(",") || "none"}`);
  const la = lastAudit();
  console.log(la ? `Last audit: ${la.date} (${la.days} days ago) ${la.verdict || ""}`.trim() : "Last audit: none yet");
  if (o.append || process.argv.includes("--append")) {
    const date = new Date().toISOString().slice(0, 10);
    const edges = [{ rel: "about", dst: "concept:file:SKILL.md" }];
    if (la && la.id) edges.push({ rel: "follows", dst: la.id });
    const rec = store.appendGenericNode(PROJECT, {
      kind: "audit",
      text: `Audit ${date}: ${v.state} A:${v.aPass}/${v.aTotal} B:${v.bPass}/${v.bTotal} failing=${v.failing.join(",") || "none"}`,
      tags: ["audit"],
      meta: { date, verdict: v.state, aPass: v.aPass, aTotal: v.aTotal, bPass: v.bPass, bTotal: v.bTotal, failing: v.failing, checks: results.map((r) => ({ id: r.id, ok: r.ok, detail: r.detail })), edges },
      model: process.env.MOSAN_MODEL || "audit.js",
    });
    console.log("appended audit node: " + rec.id);
  }
  process.exit(v.state === "RED" ? 2 : 0);
}

if (require.main === module) main();
module.exports = { verdict, checks, lastAudit, skillGate };
