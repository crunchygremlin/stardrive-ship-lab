#!/usr/bin/env node
// catalog.js — build the ship-lab catalog by scanning disk. No copy of content
// is stored here; the server re-reads files on every request, so edits to the
// skill files are visible without restarting the model. Only *server code*
// changes need a client restart (see README.md "Development process").

const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

const SENTINEL = "SHIPLAB-MCP-v1";

// Root of the skill tree. package.json lives in <root>/mcp/, skill/ is a sibling.
function skillRoot() {
  if (process.env.SHIPLAB_SKILL_ROOT) return path.resolve(process.env.SHIPLAB_SKILL_ROOT);
  const here = __dirname; // .../stardrive-ship-lab/mcp
  const parent = path.dirname(here);
  if (fs.existsSync(path.join(parent, "skill", "SKILL.md"))) return path.join(parent, "skill");
  if (fs.existsSync(path.join(here, "..", "skill", "SKILL.md"))) return path.join(here, "..", "skill");
  if (fs.existsSync(path.join(here, "skill", "SKILL.md"))) return path.join(here, "skill");
  return path.join(here, "skill");
}

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else if (e.isFile()) out.push(p);
  }
  return out;
}

// Parse the leading header block of a resource file. Headers are deliberately
// heterogeneous across registers (mechanism:/kind:/file:/strategy:...) — we
// accept all of them and normalize to kind/topic/status.
function parseHeader(text) {
  const meta = { kind: null, topic: null, status: null, mechanism: null, scope: null };
  const lines = text.split(/\r?\n/).slice(0, 40);
  let title = null;
  if (lines[0] && lines[0].startsWith("# ")) title = lines[0].slice(2).trim();
  for (const line of lines) {
    const m = line.match(/^(mechanism|kind|file|strategy|topic|status|scope|concept):\s*(.+)$/i);
    if (!m) continue;
    const k = m[1].toLowerCase(), v = m[2].trim();
    if (k === "mechanism") { meta.mechanism = v; meta.kind = meta.kind || "mechanism"; }
    else if (k === "kind") meta.kind = v;
    else if (k === "file") meta.kind = meta.kind || "register-file";
    else if (k === "strategy") { meta.kind = meta.kind || "strategy"; meta.mechanism = meta.mechanism || v; }
    else if (k === "topic") meta.topic = v;
    else if (k === "status") meta.status = v;
    else if (k === "scope") meta.scope = v;
    else if (k === "concept" && !meta.topic) meta.topic = v;
  }
  // Trigger hints: first heading + topic + mechanism make good search seeds.
  const triggers = [];
  if (meta.mechanism) triggers.push(meta.mechanism);
  if (meta.topic) triggers.push(meta.topic);
  if (title) triggers.push(title);
  return { title, ...meta, triggers };
}

// Retrieval pool (lab-core SPEC §6): T0 orientation, T1 named section/file, T2 whole register.
function poolOf(rel) {
  const p = rel.split(path.sep).join("/");
  if (p === "SKILL.md" || /chronicle\.md$/.test(p)) return "T0";
  if (/references\/meta\/(evidence|attempt-index|lockbox|training-logic)\.md$/.test(p)) return "T1";
  if (/00-index\.md$/.test(p)) return "T1";
  return "T2";
}

// Section offsets (## heading -> 1-based line) for T1 reads. Capped register map.
function sectionsOf(text, cap) {
  const out = [];
  const lines = text.split(/\r?\n/);
  for (let i = 0; i < lines.length && out.length < (cap || 40); i++) {
    const m = lines[i].match(/^##\s+(.+)$/);
    if (m) out.push({ heading: m[1].trim(), line: i + 1 });
  }
  return out;
}

function sectionOf(rel) {
  const parts = rel.split(path.sep);
  if (parts.length === 1) return "skill";
  return parts.slice(0, -1).join("/");
}

function textOf(file) {
  return fs.readFileSync(file, "utf8");
}

// Keywords derived from path segments, for search without a full index.
function keywordsFor(rel, meta) {
  const words = rel.replace(/\\/g, " ").replace(/[-_/.]/g, " ").split(/\s+/).filter(Boolean);
  const extra = [...(meta.triggers || []), meta.kind || "", meta.mechanism || ""];
  return [...new Set([...words, ...extra].map((s) => String(s).toLowerCase()))];
}

/** Build catalog entries by scanning the skill tree. Returns {root, entries, hash, count}. */
function buildCatalog(root = skillRoot()) {
  const files = walk(root).filter((f) => /\.(md|json)$/i.test(f));
  const entries = [];
  const h = crypto.createHash("sha256");
  for (const file of files.sort()) {
    const rel = path.relative(root, file);
    const buf = fs.readFileSync(file);
    h.update(buf);
    const text = buf.toString("utf8");
    const meta = parseHeader(text);
    entries.push({
      path: rel.split(path.sep).join("/"),
      section: sectionOf(rel).split(path.sep).join("/"),
      title: meta.title,
      kind: meta.kind,
      topic: meta.topic,
      status: meta.status,
      mechanism: meta.mechanism,
      scope: meta.scope,
      triggers: meta.triggers,
      keywords: keywordsFor(rel, meta),
      bytes: buf.length,
      lines: text.split("\n").length,
      pool: poolOf(rel),
      sections: sectionsOf(text),
    });
  }
  return { root, entries, hash: h.digest("hex").slice(0, 16), count: entries.length };
}

/** Substring/keyword search over header fields + path. Returns scored hits. */
function searchCatalog(catalog, query, limit = 10) {
  const q = String(query || "").toLowerCase().trim();
  if (!q) return [];
  const terms = q.split(/\s+/).filter(Boolean);
  const hits = [];
  for (const e of catalog.entries) {
    const hay = [e.path, e.title || "", e.topic || "", e.mechanism || "", e.kind || "",
      ...(e.keywords || [])].join(" ").toLowerCase();
    let score = 0;
    for (const t of terms) {
      if (e.path.toLowerCase().includes(t)) score += 3;
      if ((e.title || "").toLowerCase().includes(t)) score += 2;
      if ((e.topic || "").toLowerCase().includes(t)) score += 2;
      if (hay.includes(t)) score += 1;
    }
    if (score > 0) hits.push({ ...e, score });
  }
  hits.sort((a, b) => b.score - a.score || a.path.localeCompare(b.path));
  return hits.slice(0, limit);
}

module.exports = { SENTINEL, skillRoot, buildCatalog, searchCatalog, parseHeader };
