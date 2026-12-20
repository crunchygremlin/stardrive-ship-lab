#!/usr/bin/env node
// live-log.js — live Markdown log of shiplab Mosan tool calls for one session.
// Keeps the last 3 logs: current.md (this session), prev-1.md, prev-2.md.
// On a new server start, current -> prev-1 -> prev-2 and the oldest is dropped.
// The current plan, when the LLM calls shiplab_plan, is always at the bottom.
// Watch with: tail -f .mosan/live/current.md

"use strict";

const fs = require("fs");
const path = require("path");

const LEGEND =
  "q=query, nr=note read (query by id), nw=note write, rw=rule write, lw=link write, " +
  "cw=check log write, sw=state write, st=status, md=mod detect, mi=module info, " +
  "sc=step check, pl=plan";

function rotate(dir) {
  fs.mkdirSync(dir, { recursive: true });
  const cur = path.join(dir, "current.md");
  const p1 = path.join(dir, "prev-1.md");
  const p2 = path.join(dir, "prev-2.md");
  try { if (fs.existsSync(p2)) fs.unlinkSync(p2); } catch { /* keep going */ }
  try { if (fs.existsSync(p1)) fs.renameSync(p1, p2); } catch { /* keep going */ }
  try { if (fs.existsSync(cur)) fs.renameSync(cur, p1); } catch { /* keep going */ }
  return cur;
}

// Typed id prefix for one tool call.
// shiplab_query with an id reads one node (nr); without an id it searches (q).
function prefixFor(tool, args) {
  switch (tool) {
    case "shiplab_status": return "st";
    case "shiplab_mod_detect": return "md";
    case "shiplab_query": return args && args.id ? "nr" : "q";
    case "shiplab_module_info": return "mi";
    case "shiplab_step_check": return "sc";
    case "shiplab_note": return "nw";
    case "shiplab_rule": return "rw";
    case "shiplab_check_log": return "cw";
    case "shiplab_state": return "sw";
    case "shiplab_link": return "lw";
    case "shiplab_plan": return "pl";
    default: return "call";
  }
}

function cleanLine(s, max) {
  const t = String(s == null ? "" : s).replace(/\s+/g, " ").trim();
  return t.length > max ? t.slice(0, max - 3) + "..." : t;
}

function stripHeader(text) {
  const t = String(text || "");
  if (!t.startsWith("SHIPLAB-MCP-v1")) return t;
  const i = t.indexOf("\n");
  return i >= 0 ? t.slice(i + 1) : "";
}

function cleanArgs(tool, args) {
  const a = args && typeof args === "object" ? args : {};
  if (tool === "shiplab_plan") {
    const refs = Array.isArray(a.refs) ? a.refs.map(String) : [];
    return refs.length ? "refs=" + refs.join(",") : "";
  }
  const parts = [];
  for (const k of Object.keys(a)) {
    const v = a[k];
    if (v === undefined || v === null) continue;
    let s = typeof v === "string" ? v : JSON.stringify(v);
    s = String(s).replace(/\s+/g, " ");
    parts.push(k + "=" + cleanLine(s, 80));
  }
  return parts.join(" ");
}

// Small list of what a call read or wrote, so the plan can point at it.
function detailLines(tool, body) {
  const out = [];
  const text = String(body || "");
  const rawLines = text.split(/\r?\n/);
  const CAP = 12;
  const push = (s) => { if (out.length < CAP) out.push(s); };

  const saved = /^(note|rule|check log|design state) saved: (n_[a-z0-9_]+)(?:\s*\(([^)]*)\))?/m.exec(text);
  if (saved) {
    push(saved[1] + " saved: " + saved[2] + (saved[3] ? " (" + cleanLine(saved[3], 80) + ")" : ""));
    const rest = text.slice(saved.index + saved[0].length).trim();
    if (rest) push("text: " + cleanLine(rest, 160));
    return out;
  }
  const edge = /^edge (saved|exists): ([^\n]+)/m.exec(text);
  if (edge) { push("edge " + edge[1] + ": " + cleanLine(edge[2], 160)); return out; }
  if (/^state updated\./m.test(text)) {
    push("state updated");
    const st = /"step":\s*"([^"]*)"/.exec(text);
    const nx = /"next":\s*"([^"]*)"/.exec(text);
    if (st) push("step: " + cleanLine(st[1], 100));
    if (nx) push("next: " + cleanLine(nx[1], 100));
    return out;
  }
  if (tool === "shiplab_status") {
    const db = /nodes=\d+ edges=\d+ tags=\d+/.exec(text);
    if (db) push(db[0]);
    const st = /^state: (.+)$/m.exec(text);
    if (st) push("state: " + cleanLine(st[1], 180));
    const warn = /^open warnings: (.+)$/m.exec(text);
    if (warn) push("open warnings: " + cleanLine(warn[1], 180));
    const lg = /^live log: (.+)$/m.exec(text);
    if (lg) push("live log: " + cleanLine(lg[1], 160));
    return out;
  }
  if (tool === "shiplab_mod_detect") {
    for (const key of ["mod", "ActiveMod", "warning"]) {
      const m = new RegExp("^" + key + ":\\s*(.+)$", "m").exec(text);
      if (m) push(key + ": " + cleanLine(m[1], 120));
    }
    if (out.length) return out;
  }
  if (/^no matching nodes/m.test(text)) {
    const m = /^no matching nodes.*$/m.exec(text);
    push(cleanLine(m[0], 160));
    return out;
  }
  // node blocks from shiplab_query: "[n_id | kind | title] ..."
  for (const line of rawLines) {
    const m = /^\[(n_[a-z0-9_]+) \| ([^|\]]+) \|?([^\]]*)\]\s*(.*)$/.exec(line);
    if (m) push(m[1] + " (" + cleanLine(m[2], 24) + ")" + (m[3].trim() ? ": " + cleanLine(m[3], 100) : ""));
  }
  if (out.length) { if (out.length >= CAP) out.push("[list capped at " + CAP + "]"); return out; }
  // linked-node lists from module_info / step_check: "  [n_id] ..."
  for (const line of rawLines) {
    const m = /^\s+\[(n_[a-z0-9_]+)\]\s+(.+)$/.exec(line);
    if (m) push(m[1] + ": " + cleanLine(m[2], 140));
  }
  if (out.length) { if (out.length >= CAP) out.push("[list capped at " + CAP + "]"); return out; }
  const found = /^FOUND: (.+)$/m.exec(text);
  if (found) { push("FOUND: " + cleanLine(found[1], 120)); return out; }
  const miss = /^MISSING: (.+)$/m.exec(text);
  if (miss) { push("MISSING: " + cleanLine(miss[1], 140)); return out; }
  if (/^No information found/m.test(text)) { push("no information found"); return out; }
  for (const line of rawLines) {
    if (!line.trim()) continue;
    push(cleanLine(line, 160));
    if (out.length >= 2) break;
  }
  return out;
}

function createLiveLog(opts) {
  const o = opts || {};
  const dir = o.dir;
  const file = rotate(dir);
  const session = {
    started: new Date().toISOString(),
    pid: process.pid,
    server: o.server || "stardrive-ship-lab",
    db: o.db || "",
  };
  const entries = [];
  const counts = new Map();
  let plan = null;
  let writeWarned = false;
  const created = Date.now();

  function nextId(prefix) {
    const n = (counts.get(prefix) || 0) + 1;
    counts.set(prefix, n);
    return prefix + n;
  }

  function render() {
    const lines = [];
    const planRefs = plan ? new Set(plan.refs) : new Set();
    lines.push("# Live Mosan log");
    lines.push("");
    lines.push("- session: " + session.started + " (pid " + session.pid + ")");
    lines.push("- server: " + session.server + " (SHIPLAB-MCP-v1)");
    if (session.db) lines.push("- db: " + session.db);
    lines.push("- watch: tail -f " + file);
    lines.push("- keep: current.md (this session) + prev-1.md + prev-2.md; oldest is overwritten on a new session");
    lines.push("- ids: " + LEGEND);
    lines.push("");
    lines.push("## Call log");
    lines.push("");
    if (!entries.length) lines.push("_No Mosan calls yet._");
    for (const e of entries) {
      const used = plan && planRefs.has(e.id) ? " _(used in " + plan.id + ")_" : "";
      const args = cleanArgs(e.tool, e.args);
      lines.push("### " + e.id + " — " + e.tool + (args ? " " + args : "") + used);
      lines.push("- at: " + e.ts);
      for (const d of e.details) lines.push("- " + d);
      if (e.error) lines.push("- error: " + cleanLine(e.error, 300));
      lines.push("");
    }
    lines.push("## Current plan");
    lines.push("");
    if (!plan) {
      lines.push("_none yet — call shiplab_plan to write the current plan here._");
    } else {
      lines.push(
        "_" + plan.id + " | updated " + plan.ts +
        (plan.refs.length ? " | refs: " + plan.refs.join(", ") : "") + "_"
      );
      lines.push("");
      lines.push(String(plan.text || "").trim());
    }
    lines.push("");
    return lines.join("\n");
  }

  function flush() {
    try { fs.writeFileSync(file, render(), "utf8"); }
    catch (e) {
      if (!writeWarned) {
        writeWarned = true;
        console.error("[shiplab-mcp] live log write failed:", e.message);
      }
    }
  }

  function record(tool, args, resultText, error) {
    let id = null;
    try {
      const name = String(tool || "call");
      id = nextId(prefixFor(name, args));
      const body = stripHeader(resultText);
      const details = error
        ? []
        : (name === "shiplab_plan" ? ["plan set; see Current plan at the bottom"] : detailLines(name, body));
      entries.push({
        id,
        ts: new Date().toISOString(),
        tool: name,
        args: args && typeof args === "object" ? args : {},
        details,
        error: error ? String(error) : null,
      });
      flush();
    } catch (e) {
      console.error("[shiplab-mcp] live log record failed:", e.message);
    }
    return id;
  }

  function setPlan(args) {
    const a = args || {};
    const text = String(a.text || "").trim();
    const given = Array.isArray(a.refs) ? a.refs.map(String) : [];
    const known = new Map(entries.map((e) => [e.id, e]));
    const refs = [];
    const unknown = [];
    for (const r of given) {
      if (known.has(r)) { if (!refs.includes(r)) refs.push(r); }
      else if (!unknown.includes(r)) unknown.push(r);
    }
    for (const m of text.match(/\b(?:st|md|q|nr|mi|sc|nw|rw|cw|sw|lw|pl)\d+\b/g) || []) {
      if (known.has(m) && !refs.includes(m)) refs.push(m);
    }
    const id = record("shiplab_plan", { refs: given }, "");
    plan = { id, ts: new Date().toISOString(), text, refs };
    flush();
    return { id, refs, unknown };
  }

  flush();
  return {
    dir,
    file,
    session,
    created,
    record,
    setPlan,
    entries: () => entries.slice(),
    currentPlan: () => plan,
  };
}

module.exports = { createLiveLog, prefixFor, LEGEND, rotate };
