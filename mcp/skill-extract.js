#!/usr/bin/env node
// skill-extract.js — extract a SKILL.md doc into small Mosan nodes (plan/mosan-as-source-design.md §5).
//
// Fence-aware splitter. One node per heading map, table row, command, query, list item and idea.
// Every node gets edges: is_a file concept, part_of heading map, in_file file node, about concepts,
// see_also references. Dry run by default; --apply writes nodes and edges to the ship-lab Mosan DB.
//
// Usage:
//   node mcp/skill-extract.js --doc <file> --label <meta.path> [--concept concept:file:X]
//        [--old-path P ...] [--out plan.json] [--dry-run | --apply | --remove-old | --verify]
//
// Defaults: --doc SKILL.md (live skill/SKILL.md, else newest archive/SKILL.md.*) --label SKILL.md
//           --concept concept:file:SKILL.md --old-path SKILL.md
"use strict";

const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const store = require("./mosan/store.js");

const REPO = path.resolve(__dirname, "..");
const PROJECT = "shiplab";
const MODEL = process.env.MOSAN_MODEL || "Buffy (Freebuff, skill-extract)";
const LIMIT_CHARS = 900;

function args() {
  const a = process.argv.slice(2);
  const o = { oldPaths: [] };
  for (let i = 0; i < a.length; i++) {
    if (!a[i].startsWith("--")) continue;
    const k = a[i].slice(2);
    if (k === "dry-run" || k === "apply" || k === "remove-old" || k === "verify") { o[k] = true; continue; }
    if (k === "old-path") { o.oldPaths.push(String(a[++i])); continue; }
    o[k] = a[++i];
  }
  if (!o.doc) {
    const live = path.join(REPO, "skill", "SKILL.md");
    if (fs.existsSync(live)) o.doc = live;
    else {
      const archiveDir = path.join(REPO, "archive");
      const archived = fs.existsSync(archiveDir)
        ? fs.readdirSync(archiveDir).filter((n) => /^SKILL\.md\./.test(n)).sort() : [];
      o.doc = archived.length ? path.join(archiveDir, archived[archived.length - 1]) : live;
    }
  }
  if (!o.label) o.label = "SKILL.md";
  if (!o.concept) o.concept = o.label === "SKILL.md" ? "concept:file:SKILL.md" : "concept:file:" + o.label.replace(/[^A-Za-z0-9]+/g, "__").replace(/^__|__$/g, "");
  if (!o.oldPaths.length) o.oldPaths.push(o.label);
  return o;
}

const sha = (s) => crypto.createHash("sha256").update(s, "utf8").digest("hex");
const mdClean = (s) => String(s || "")
  .replace(/`+/g, "")
  .replace(/\*\*|__/g, "")
  .replace(/\s+/g, " ")
  .trim();
function snippet(text, n = 56) {
  let first = "";
  for (const ln of String(text || "").split("\n")) {
    if (ln.trim()) { first = ln.trim(); break; }
  }
  first = mdClean(first.replace(/^#{1,6}\s+/, "")) || mdClean(text);
  return first.slice(0, n).replace(/[\s,;:\-.]+$/, "") + (first.length > n ? "…" : "");
}
function cellsOf(row) {
  return row.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => mdClean(c));
}

const LIST_RE = /^(\s{0,3})([-*+]|\d+[.)])\s+/;
const HEAD_RE = /^(#{1,6})\s+(.+?)\s*$/;
const SEP_RE = /^\s*\|?[\s:|-]+\|?\s*$/;
const HR_RE = /^\s*([-*_]\s*){3,}$/;
const SHELL_START = /^(cd\s|printf\s|awk\s|python3\s|NOBUILD=|ROOT=|ls\s|for\s|grep\s|bash\s|\/mnt\/|node\s|git\s|cat\s|echo\s|mkdir\s|cp\s|mv\s)/;
const ASSIGN_RE = /^[a-z_][A-Za-z0-9_]*=/;

function headingKind(h) {
  h = String(h || "").toLowerCase();
  if (/\bgaps?\b/.test(h)) return "gaps";
  if (/\btheme\b/.test(h)) return "theme";
  if (/\bresults?\b|\bcrawl\b|\bmeasured\b|\bfindings?\b/.test(h)) return "result";
  if (/\btools?\b|\bprinted\b/.test(h)) return "tool";
  if (/\bquestions?\b/.test(h)) return "question";
  if (/\brules?\b|\blaws?\b/.test(h)) return "rule";
  if (/\bprocedure\b|\bprotocol\b|\bmethod\b|\bsteps?\b|\bhow to\b|\bself-update\b|\btesting procedure\b|\bgate \d/.test(h)) return "procedure";
  if (/\brisks?\b|\bhazards?\b|\btraps?\b|\blimits?\b|\bcaveats?\b|\bkill a design\b/.test(h)) return "gotcha";
  return "note";
}
function classifyText(text, heading, isItem) {
  const t = String(text || "");
  if (/^Moved to `references\//.test(t)) return "note";
  if (/^\*\*[^*\n]{2,80}\.\*\*/.test(t)) return "rule";
  if (/^Never:/.test(t)) return "rule";
  const toolRe = /\bshiplab_(query|status|read|search|module_info|step_check|mod_detect|rule|note|check_log|state)\b/;
  if (toolRe.test(t) && (isItem || /^Call `shiplab_/.test(t) || t.length <= 260)) return "query";
  if (/\bshiplab_/.test(t)) return "rule";
  return headingKind(heading);
}

function sectionTag(title) {
  const m = String(title || "").match(/^(\d+[a-z]?)(?:\.(\d+[a-z]?))?[.\s]/i);
  if (!m) return null;
  return "section:" + m[1] + (m[2] ? "." + m[2] : "");
}

function conceptVocab() {
  const { DatabaseSync } = require("node:sqlite");
  const d = new DatabaseSync(store.dbPath());
  d.exec("PRAGMA busy_timeout=5000");
  const slug = store.slugOf(PROJECT);
  const out = new Set();
  try {
    for (const r of d.prepare("SELECT DISTINCT dst FROM edges WHERE project=? AND dst LIKE 'concept:%'").all(slug)) out.add(r.dst);
    for (const r of d.prepare("SELECT DISTINCT json_extract(body,'$.meta.concept') AS c FROM nodes WHERE project=?").all(slug)) {
      if (r.c && String(r.c).startsWith("concept:")) out.add(String(r.c));
    }
    for (const r of d.prepare("SELECT DISTINCT tag FROM tags WHERE project=?").all(slug)) {
      const m = /^(hull|race|module|design):(.+)$/.exec(String(r.tag));
      if (m) out.add("concept:" + ({ hull: "hull", race: "race", module: "module", design: "ship" })[m[1]] + ":" + m[2].trim());
    }
    for (const r of d.prepare("SELECT text FROM nodes WHERE project=? AND text LIKE '%Type %'").all(slug)) {
      for (const m of String(r.text || "").match(/\bType\s+[IVXLC]+\b/g) || []) out.add("concept:hull:" + m);
    }
  } finally { d.close(); }
  const leaves = [];
  for (const dst of [...out].sort()) {
    const parts = dst.slice(8).split(":");
    const fam = parts[0];
    const leaf = parts.slice(1).join(":").trim().replace(/\s+/g, " ");
    if (!leaf) continue;
    if (fam === "file" || fam === "meta" || fam === "placement") continue;
    if (fam === "cluster") { if (/^C\d+$/i.test(leaf)) leaves.push([dst, leaf]); continue; }
    if (fam === "knob") { if (/[-_]/.test(leaf)) leaves.push([dst, leaf]); continue; }
    if (leaf.length < 3) continue;
    leaves.push([dst, leaf]);
  }
  return leaves;
}
const reEscape = (s) => String(s).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

function knownFiles() {
  const { DatabaseSync } = require("node:sqlite");
  const d = new DatabaseSync(store.dbPath());
  d.exec("PRAGMA busy_timeout=5000");
  const slug = store.slugOf(PROJECT);
  try {
    const set = new Set();
    for (const r of d.prepare("SELECT DISTINCT json_extract(body,'$.meta.path') AS p FROM nodes WHERE project=? AND kind='resource-file-graph'").all(slug)) {
      if (r.p) set.add(r.p);
    }
    return set;
  } finally { d.close(); }
}

function conceptTargets() {
  const { DatabaseSync } = require("node:sqlite");
  const d = new DatabaseSync(store.dbPath());
  d.exec("PRAGMA busy_timeout=5000");
  const slug = store.slugOf(PROJECT);
  try {
    const set = new Set();
    for (const r of d.prepare("SELECT DISTINCT dst FROM edges WHERE project=? AND dst LIKE 'concept:%'").all(slug)) set.add(r.dst);
    return set;
  } finally { d.close(); }
}

// ---- splitter -------------------------------------------------------------

function splitDoc(doc) {
  const lines = doc.split("\n");
  const offs = [];
  let pos = 0;
  for (const l of lines) { offs.push(pos); pos += l.length + 1; }
  const lineEnd = (i) => offs[i] + lines[i].length;
  const n = lines.length;
  const units = [];
  const stack = []; // heading stack {level, key, title, num}
  let seq = 0;

  function headingOf() { return stack.length ? stack[stack.length - 1] : null; }
  function hdTitle() { const h = headingOf(); return h ? h.title : ""; }
  function addUnit(u) {
    u.key = String(++seq).padStart(4, "0");
    const h = headingOf();
    u.headingKey = h ? h.key : null;
    u.heading = u.heading != null ? u.heading : (h ? h.title : "");
    if (u.start == null) throw new Error("unit without start: " + u.title);
    units.push(u);
    return u;
  }
  function emitText(kind, start, end, opts = {}) {
    const raw = doc.slice(start, end).replace(/\n+$/, "");
    if (!raw.trim()) return null;
    const hd = opts.heading != null ? opts.heading : hdTitle();
    const sn = snippet(raw);
    let title = opts.title;
    if (!title) title = hd && sn && !mdClean(hd).startsWith(sn.replace(/…$/, "")) ? hd + " — " + sn : (hd || sn);
    return addUnit({
      kind, title: String(title).slice(0, 140), text: raw, start, end: start + raw.length,
      lineStart: opts.lineStart, lineEnd: opts.lineEnd,
      tags: opts.tags || [], heading: hd,
    });
  }
  function splitLongSpan(start, end) {
    const text = doc.slice(start, end);
    if (text.length <= LIMIT_CHARS) return [[start, end]];
    const cuts = [];
    const re = /[.!?](?:["')\]]+)?\s+/g;
    let m;
    while ((m = re.exec(text))) {
      const p = m.index + m[0].length;
      const nxt = text.slice(p, p + 3);
      if (nxt.startsWith("\n") || /^[A-Z`*(0-9\["']/.test(nxt)) cuts.push(p);
    }
    if (!cuts.length) return [[start, end]];
    const bounds = [0, ...cuts, text.length];
    const pieces = [];
    let cs = 0, ce = 0;
    for (let i = 0; i < bounds.length - 1; i++) {
      const s = bounds[i], e = bounds[i + 1];
      if (ce === 0) { cs = s; ce = e; }
      else if (e - cs <= 800) ce = e;
      else { pieces.push([cs, ce]); cs = s; ce = e; }
    }
    pieces.push([cs, ce]);
    const out = [];
    for (const [s, e] of pieces) {
      let a = start + s, b = start + e;
      while (a < b && /\s/.test(doc[a])) a++;
      while (b > a && /\s/.test(doc[b - 1])) b--;
      if (a < b) out.push([a, b]);
    }
    return out.length ? out : [[start, end]];
  }
  function emitSplit(kind, start, end, opts = {}) {
    const spans = splitLongSpan(start, end);
    const out = [];
    spans.forEach(([s, e], k) => {
      const o = { ...opts };
      if (!o.title) {
        const raw = doc.slice(s, e).replace(/\n+$/, "");
        const hd = opts.heading != null ? opts.heading : hdTitle();
        const sn = snippet(raw);
        o.title = hd && sn && !mdClean(hd).startsWith(sn.replace(/…$/, "")) ? hd + " — " + sn : (hd || sn);
        if (spans.length > 1) o.title += " (" + (k + 1) + "/" + spans.length + ")";
      }
      const u = emitText(kind, s, e, o);
      if (u) out.push(u);
    });
    return out;
  }

  // front matter
  let i = 0;
  if (lines.length && lines[0].trim() === "---") {
    let j = 1;
    while (j < n && lines[j].trim() !== "---") j++;
    if (j < n) {
      emitText("note", offs[0], lineEnd(j), { title: "Front matter — name and description", tags: ["front-matter"], heading: "", lineStart: 1, lineEnd: j + 1 });
      i = j + 1;
    }
  }

  while (i < n) {
    const ln = lines[i];
    if (!ln.trim()) { i++; continue; }
    if (HR_RE.test(ln)) { i++; continue; }

    // heading
    const hm = HEAD_RE.exec(ln);
    if (hm) {
      const lvl = hm[1].length, title = hm[2].trim();
      while (stack.length && stack[stack.length - 1].level >= lvl) stack.pop();
      const parent = stack.length ? stack[stack.length - 1] : null;
      const u = addUnit({
        kind: "skill-map", title, text: ln, start: offs[i], end: lineEnd(i),
        lineStart: i + 1, lineEnd: i + 1, tags: ["skill-map"], heading: title,
        level: lvl, parentKey: parent ? parent.key : null, headingKey: parent ? parent.key : null,
      });
      u.section = sectionTag(title);
      if (u.section) u.tags.push(u.section);
      stack.push({ level: lvl, key: u.key, title, num: u.section });
      i++;
      continue;
    }

    // fence
    if (ln.trim().startsWith("```")) {
      const lang = ln.trim().replace(/^`+/, "").replace(/`+$/, "").trim();
      let j = i + 1;
      while (j < n && !lines[j].trim().startsWith("```")) j++;
      const close = Math.min(j, n - 1);
      const inner = [];
      for (let k = i + 1; k < close; k++) inner.push({ line: k, text: lines[k] });
      const shell = /^(bash|sh|shell)$/i.test(lang) ||
        inner.some((x) => !x.text.trim().startsWith("#") && x.text.trim() && SHELL_START.test(x.text.trim()));
      const hd = hdTitle();
      if (shell) {
        const groups = [];
        let cur = [];
        let loopDepth = 0;
        let heredoc = null;
        const flush = () => { if (cur.length) { groups.push(cur); cur = []; } };
        for (const x of inner) {
          const t = x.text;
          if (heredoc) {
            cur.push(x);
            if (t.trim() === heredoc) heredoc = null;
            continue;
          }
          if (!t.trim()) { flush(); continue; }
          const trim = t.trim();
          const isComment = trim.startsWith("#");
          const prev = cur.length ? cur[cur.length - 1].text : "";
          const cont = prev.trimEnd().endsWith("\\") || /^\s/.test(t) || loopDepth > 0;
          const isPureAssign = (t) => /^[a-z_][A-Za-z0-9_]*=\S*(\s+#.*)?$/.test(t);
          const hasCmd = cur.some((c) => {
            const t = c.text.trim();
            if (!t || t.startsWith("#")) return false;
            return !isPureAssign(t);
          });
          const curPureAssign = isPureAssign(trim);
          if (hasCmd && !cont && !isComment && !curPureAssign) flush();
          cur.push(x);
          const hdMatch = trim.match(/<<-?\s*['"]?([A-Za-z_][A-Za-z0-9_]*)['"]?/);
          if (hdMatch) heredoc = hdMatch[1];
          if (/^for\b/.test(trim)) loopDepth++;
          if (/^done\b/.test(trim) && loopDepth > 0) loopDepth--;
        }
        flush();
        let prevKey = null;
        for (const g of groups) {
          const s = offs[g[0].line], e = lineEnd(g[g.length - 1].line);
          const txt = doc.slice(s, e);
          const firstCmd = g.map((x) => x.text.trim()).find((t) => t && !t.startsWith("#")) || g[0].text.trim();
          const u = emitText("command", s, e, {
            title: (hd ? hd + " — " : "") + snippet(firstCmd.replace(/\/\/.*$/, "")),
            tags: ["command", "run"], lineStart: g[0].line + 1, lineEnd: g[g.length - 1].line + 1,
          });
          if (u) { if (prevKey) units.find((x) => x.key === prevKey).nextKey = u.key; prevKey = u.key; }
        }
      } else {
        const kind = /report is seven lines/i.test(hd) ? "procedure" : "note";
        const start = offs[i], end = lineEnd(close);
        emitText(kind, start, end, {
          title: (hd ? hd + " — " : "") + (kind === "procedure" ? "report shape template" : snippet(inner[0] ? inner[0].text : ln)),
          tags: ["template", "code"], lineStart: i + 1, lineEnd: close + 1,
        });
      }
      i = close + 1;
      continue;
    }

    // table
    if (ln.trimStart().startsWith("|")) {
      const nxt = i + 1 < n ? lines[i + 1] : "";
      if (SEP_RE.test(nxt) && nxt.includes("-")) {
        // collect the table with optional blank-separated continuation rows
        let j = i + 2;
        const rows = [];
        while (j < n) {
          if (lines[j].trimStart().startsWith("|") && lines[j].trim() !== "") { rows.push(j); j++; continue; }
          if (lines[j].trim() === "" && j + 1 < n && lines[j + 1].trimStart().startsWith("|") && lines[j + 1].trim() !== "") { j++; continue; }
          break;
        }
        const hd = hdTitle();
        const hdr = cellsOf(ln).map((c) => c.toLowerCase());
        let rowKind = "table-row";
        if (hdr.some((c) => c === "weight") && hdr.some((c) => c === "points")) rowKind = "progress-row";
        else if (hdr.includes("criterion")) rowKind = "goal";
        else if (hdr[0] === "stance") rowKind = "stance";
        else if (hdr.includes("tier") && hdr.includes("claim")) rowKind = "matrix-row";
        emitText("table-intro", offs[i], lineEnd(i + 1), {
          title: (hd ? hd + " — " : "") + "table", tags: ["table", "table-intro"],
          lineStart: i + 1, lineEnd: i + 2,
        });
        for (const r of rows) {
          const cl = cellsOf(lines[r]);
          const first = cl.slice(0, 2).filter(Boolean).join(" : ");
          emitText(rowKind, offs[r], lineEnd(r), {
            title: ((hd ? hd + " — " : "") + (first || snippet(lines[r]))).slice(0, 140),
            tags: ["table", rowKind], lineStart: r + 1, lineEnd: r + 1,
          });
        }
        i = j;
        continue;
      }
    }

    // list
    if (LIST_RE.test(ln)) {
      const baseIndent = ln.match(/^\s*/)[0].length;
      const items = [];
      let cur = null, j = i;
      while (j < n) {
        const l = lines[j];
        if (!l.trim()) {
          let k = j + 1;
          while (k < n && !lines[k].trim()) k++;
          if (k >= n) break;
          const nxtL = lines[k];
          const ind = nxtL.match(/^\s*/)[0].length;
          const isItem = LIST_RE.test(nxtL) && ind === baseIndent;
          const isHeading = HEAD_RE.test(nxtL) || nxtL.trim().startsWith("```") || nxtL.trimStart().startsWith("|");
          if (isItem || (!isHeading && ind > baseIndent)) { j = k; continue; }
          break;
        }
        if (HEAD_RE.test(l) || l.trim().startsWith("```") || l.trimStart().startsWith("|")) break;
        const ind = l.match(/^\s*/)[0].length;
        const m = LIST_RE.exec(l);
        if (m && ind === baseIndent) { cur = { start: j, end: j }; items.push(cur); }
        else if (cur) { cur.end = j; }
        else break;
        j++;
      }
      for (const it of items) {
        const s = offs[it.start], e = lineEnd(it.end);
        const txt = doc.slice(s, e);
        const kind = classifyText(txt, hdTitle(), true);
        const opts = {
          tags: kind === "query" ? ["query", "mcp"] : [kind],
          lineStart: it.start + 1, lineEnd: it.end + 1,
        };
        emitSplit(kind, s, e, opts);
      }
      i = j;
      continue;
    }

    // paragraph
    let j = i + 1;
    while (j < n) {
      const l = lines[j];
      if (!l.trim()) break;
      if (HEAD_RE.test(l) || l.trim().startsWith("```") || l.trimStart().startsWith("|") || LIST_RE.test(l)) break;
      j++;
    }
    const s = offs[i], e = lineEnd(j - 1);
    const raw = doc.slice(s, e);
    if (HR_RE.test(raw.trim())) { i = j; continue; }
    const kind = classifyText(raw, hdTitle(), false);
    emitSplit(kind, s, e, { tags: kind === "query" ? ["query", "mcp"] : [kind], lineStart: i + 1, lineEnd: j });
    i = j;
  }

  // compute tags with section + inherited heading section
  for (const u of units) {
    if (u.kind === "skill-map") continue;
    let hk = u.headingKey;
    let sec = null;
    while (hk) {
      const h = units.find((x) => x.key === hk);
      if (!h) break;
      if (!sec && h.section) sec = h.section;
      hk = h.parentKey;
    }
    if (sec && !u.tags.includes(sec)) u.tags.push(sec);
  }
  return { lines, offs, units };
}

function buildPlan(doc, opts) {
  const { units } = splitDoc(doc);
  const leaves = conceptVocab();
  const targets = conceptTargets();
  const files = knownFiles();
  files.add(opts.label);
  const refRe = /(?<![A-Za-z0-9_./-])(references\/[A-Za-z0-9_./-]+\.md|SKILL\.md)/g;
  for (const u of units) {
    u.refs = [];
    const seen = new Set();
    let m;
    refRe.lastIndex = 0;
    while ((m = refRe.exec(u.text))) {
      const p = m[1];
      if (p === opts.label) continue;
      if (!files.has(p)) continue;
      if (seen.has(p)) continue;
      seen.add(p);
      u.refs.push(p);
    }
    const abouts = [];
    let cnt = 0;
    for (const [dst, leaf] of leaves) {
      if (cnt >= 8) break;
      if (dst === opts.concept) continue;
      const re = new RegExp("(?<![A-Za-z0-9_])" + reEscape(leaf) + "(?![A-Za-z0-9_])", "i");
      if (re.test(u.text)) { abouts.push(dst); cnt++; }
    }
    if (/(?:references\/mods\/stsa\/|\bSTSA\b)/i.test(u.text) && !abouts.includes("concept:mod:stsa")) {
      abouts.push("concept:mod:stsa");
    }
    // Path-derived concepts: every unit under a mod path links to its mod;
    // every unit of a cluster doc links to its cluster concept.
    const modM = /^references\/mods\/([^/]+)\//.exec(opts.label);
    if (modM && !abouts.includes("concept:mod:" + modM[1])) abouts.push("concept:mod:" + modM[1]);
    const clM = /\/clusters\/c(\d+)-/i.exec("/" + opts.label);
    if (clM) {
      const c = "concept:cluster:C" + clM[1];
      if (targets.has(c) && !abouts.includes(c)) abouts.push(c);
    }
    // Knob table rows link to the knob concept named in the row.
    if (u.kind === "table-row" && /^knobs?\b/i.test(u.heading || "")) {
      const cl = cellsOf(u.text);
      if (/^\d+$/.test(cl[0] || "") && cl[1]) {
        const slug = cl[1].toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
        if (slug) {
          const dst = "concept:knob:" + slug;
          if (!abouts.includes(dst)) abouts.push(dst);
        }
      }
    }
    u.abouts = abouts;
  }
  // verification metrics
  const totalSpans = units.map((u) => [u.start, u.end]).sort((a, b) => a[0] - b[0]);
  const merged = [];
  for (const [s, e] of totalSpans) {
    const last = merged[merged.length - 1];
    if (last && s <= last[1]) last[1] = Math.max(last[1], e);
    else merged.push([s, e]);
  }
  let covered = 0;
  for (const [s, e] of merged) covered += e - s;
  const gaps = [];
  let cur = 0;
  for (const [s, e] of merged) { if (s > cur) gaps.push([cur, s]); cur = Math.max(cur, e); }
  if (cur < doc.length) gaps.push([cur, doc.length]);
  const headings = [];
  {
    // count headings fence-aware
    let fence = false;
    for (const l of doc.split("\n")) {
      if (l.trim().startsWith("```")) { fence = !fence; continue; }
      if (!fence && HEAD_RE.test(l)) headings.push(l);
    }
  }
  const headingNodes = units.filter((u) => u.kind === "skill-map");
  const introNodes = units.filter((u) => u.kind === "table-intro");
  const rowNodes = units.filter((u) => ["table-row", "progress-row", "goal", "stance", "matrix-row"].includes(u.kind));
  const cmdNodes = units.filter((u) => u.kind === "command");
  const queryNodes = units.filter((u) => u.kind === "query");
  const refs = [...new Set(units.flatMap((u) => u.refs))];
  const missingRefs = [];
  {
    let fence = false;
    const all = new Set();
    for (const l of doc.split("\n")) {
      if (l.trim().startsWith("```")) { fence = !fence; continue; }
      if (fence) continue;
      let mm;
      const re = /(?<![A-Za-z0-9_./-])(references\/[A-Za-z0-9_./-]+\.md)/g;
      while ((mm = re.exec(l))) all.add(mm[1]);
    }
    for (const p of [...all].sort()) if (!files.has(p)) missingRefs.push(p);
  }
  const counts = {};
  for (const u of units) counts[u.kind] = (counts[u.kind] || 0) + 1;
  const badVerbatim = units.filter((u) => doc.slice(u.start, u.end) !== u.text).length;
  const longUnits = units.filter((u) => u.text.length > 1200).map((u) => ({ key: u.key, kind: u.kind, len: u.text.length, title: u.title }));
  return {
    doc: opts.doc, label: opts.label, concept: opts.concept,
    bytes: doc.length, sha256: sha(doc),
    units, counts,
    headings: { doc: headings.length, mapped: headingNodes.length, missing: headings.filter((h) => !headingNodes.some((u) => u.text === h)) },
    tables: { headers: introNodes.length, rows: rowNodes.length },
    commands: cmdNodes.length,
    queries: queryNodes.length,
    refs: { unique: refs.length, mapped: refs.filter((p) => files.has(p)).length, missing: missingRefs },
    verbatimBad: badVerbatim,
    coveragePct: doc.length ? Math.round((covered / doc.length) * 1000) / 10 : 0,
    coveredChars: covered,
    gaps: gaps.map(([a, b]) => ({ from: a, to: b, chars: b - a, preview: doc.slice(a, Math.min(b, a + 50)).replace(/\n/g, "\\n") })),
    longUnits,
  };
}

function openDb() {
  const { DatabaseSync } = require("node:sqlite");
  const d = new DatabaseSync(store.dbPath());
  d.exec("PRAGMA busy_timeout=5000");
  return d;
}

function oldNodeRows(oldPaths) {
  const d = openDb();
  const slug = store.slugOf(PROJECT);
  try {
    const rows = d.prepare("SELECT id, kind, body FROM nodes WHERE project=?").all(slug);
    const out = [];
    for (const r of rows) {
      let b = {};
      try { b = JSON.parse(r.body || "{}"); } catch { b = {}; }
      const p = (b.meta || {}).path;
      if (p && oldPaths.includes(p)) out.push({ id: r.id, kind: r.kind, path: p });
    }
    return out;
  } finally { d.close(); }
}

function applyPlan(plan, opts, doc) {
  const old = oldNodeRows(opts.oldPaths);
  const recById = {};
  const recs = [];
  for (const u of plan.units) {
    const edges = [{ rel: "is_a", dst: opts.concept }];
    for (const a of u.abouts || []) edges.push({ rel: "about", dst: a });
    for (const p of u.refs || []) edges.push({ rel: "see_also", dst: "file:" + p });
    if (u.parentKey) edges.push({ rel: "part_of", dst: "__KEY__" + u.parentKey });
    if (u.nextKey) edges.push({ rel: "next", dst: "__KEY__" + u.nextKey });
    if (u.headingKey) edges.push({ rel: "part_of", dst: "__KEY__" + u.headingKey });
    u._edges = edges;
  }
  // Insert nodes: pass those edges that are plain dst; id edges are added after insertion.
  for (const u of plan.units) {
    u._plainEdges = u._edges.filter((e) => !String(e.dst).startsWith("__KEY__"));
    u._keyEdges = u._edges.filter((e) => String(e.dst).startsWith("__KEY__"));
  }
  // Two passes to resolve part_of pointers (heading keys are earlier units, so one pass works if
  // headings are inserted before their children; we insert in unit order which is doc order).
  for (const u of plan.units) {
    const meta = {
      path: opts.label, source: opts.label, plan: "skill-extract.js",
      key: u.key, title: u.title, concept: opts.concept,
      span: [u.start, u.end], lineSpan: [u.lineStart || 0, u.lineEnd || 0],
      heading: u.heading || "", textSha256: sha(u.text), fileSha256: plan.sha256,
      edges: u._plainEdges,
    };
    const tags = ["graphify", "path:" + opts.label, ...(u.tags || [])];
    const rec = store.appendGenericNode(PROJECT, {
      kind: u.kind, text: u.text, files: [opts.label], tags, meta, model: MODEL,
    });
    recById[u.key] = rec.id;
    recs.push({ id: rec.id, key: u.key, title: u.title, kind: u.kind, textSha256: sha(u.text) });
  }
  // key edges
  let keyEdges = 0;
  for (const u of plan.units) {
    for (const e of u._keyEdges) {
      const dst = recById[String(e.dst).slice(7)];
      if (!dst) continue;
      const r = store.addEdge(PROJECT, recById[u.key], e.rel, dst);
      if (r.created) keyEdges++;
    }
  }
  // file node
  const fileEdges = recs.map((r) => ({ rel: "contains", dst: r.id }));
  const fmod = /^references\/mods\/([^/]+)\//.exec(opts.label);
  if (fmod) fileEdges.push({ rel: "about", dst: "concept:mod:" + fmod[1] });
  const fcl = /\/clusters\/c(\d+)-/i.exec("/" + opts.label);
  if (fcl) fileEdges.push({ rel: "about", dst: "concept:cluster:C" + fcl[1] });
  const fileRec = store.appendGenericNode(PROJECT, {
    kind: "resource-file-graph",
    text: `${opts.label} as graph nodes (${plan.units.length} nodes, coverage ${plan.coveragePct}%).`,
    files: [opts.label],
    tags: ["graphify", "resource-file", "path:" + opts.label],
    meta: {
      path: opts.label, sha256: plan.sha256, source: "llm-plan", plan: "skill-extract.js",
      coveragePct: plan.coveragePct, coveredChars: plan.coveredChars, nodes: recs,
      edges: fileEdges,
    },
    model: MODEL,
  });
  let inFile = 0;
  for (const u of plan.units) {
    const r = store.addEdge(PROJECT, recById[u.key], "in_file", fileRec.id);
    if (r.created) inFile++;
  }
  let removed = null;
  if (opts["remove-old"]) removed = removeOld(old, fileRec.id);
  return { fileNode: fileRec.id, nodes: recs.length, edges: keyEdges + inFile, old: old.length, removed };
}

function removeOld(old, newFileId) {
  if (!old.length) return { nodes: 0, edges: 0, tags: 0, repointed: 0 };
  const d = openDb();
  const slug = store.slugOf(PROJECT);
  const ids = old.map((o) => o.id);
  const q = ids.map(() => "?").join(",");
  const oldFileIds = old.filter((o) => o.kind === "resource-file-graph").map((o) => o.id);
  let repointed = 0, de = 0, dt = 0, dn = 0;
  d.exec("BEGIN IMMEDIATE");
  try {
    // Repoint edges from other nodes that pointed at the old file node to the new file node.
    for (const fid of oldFileIds) {
      const r = d.prepare(`UPDATE edges SET dst=? WHERE project=? AND dst=? AND src NOT IN (${q})`)
        .run(newFileId, slug, fid, ...ids);
      repointed += r.changes || 0;
    }
    de = d.prepare(`DELETE FROM edges WHERE project=? AND (src IN (${q}) OR dst IN (${q}))`).run(slug, ...ids, ...ids).changes || 0;
    dt = d.prepare(`DELETE FROM tags WHERE project=? AND node_id IN (${q})`).run(slug, ...ids).changes || 0;
    dn = d.prepare(`DELETE FROM nodes WHERE project=? AND id IN (${q})`).run(slug, ...ids).changes || 0;
    d.exec("COMMIT");
  } catch (e) {
    try { d.exec("ROLLBACK"); } catch { /* ignore */ }
    d.close();
    throw e;
  }
  d.close();
  return { nodes: dn, edges: de, tags: dt, repointed };
}

function verify(plan, opts) {
  const d = openDb();
  const slug = store.slugOf(PROJECT);
  try {
    const rows = d.prepare("SELECT id, kind, text, body FROM nodes WHERE project=?").all(slug);
    const byPath = [];
    for (const r of rows) {
      let b = {};
      try { b = JSON.parse(r.body || "{}"); } catch { b = {}; }
      if ((b.meta || {}).path === opts.label && r.kind === "resource-file-graph") byPath.push({ r, b });
    }
    const oldLeft = rows.filter((r) => {
      let b = {};
      try { b = JSON.parse(r.body || "{}"); } catch { b = {}; }
      const p = (b.meta || {}).path;
      if (!p || !opts.oldPaths.includes(p)) return false;
      if (r.kind === "resource-section") return true;
      if (r.kind === "resource-file-graph" && r.id !== byPath[0].r.id) return true;
      return false;
    }).length;
    if (!byPath.length) return { ok: false, error: "no file node for " + opts.label };
    const fn = byPath[0];
    const fam = "in_file";
    const kids = d.prepare("SELECT n.id,n.kind,n.text FROM nodes n JOIN edges e ON e.project=n.project AND e.src=n.id WHERE e.project=? AND e.dst=? AND e.rel='in_file'").all(slug, fn.r.id);
    const noEdge = kids.filter((k) => !d.prepare("SELECT 1 FROM edges WHERE project=? AND (src=? OR dst=?) LIMIT 1").get(slug, k.id, k.id)).length;
    const meta = fn.b.meta || {};
    return {
      ok: oldLeft === 0 && kids.length === plan.units.length && noEdge === 0 && (meta.coveragePct || 0) >= 95,
      fileNode: fn.r.id, nodes: kids.length, expected: plan.units.length,
      coveragePct: meta.coveragePct, oldLeft, noEdge,
      fileNodeSha: meta.sha256, docSha: plan.sha256,
    };
  } finally { d.close(); }
}

function main() {
  const o = args();
  const doc = fs.readFileSync(path.resolve(o.doc), "utf8");
  const plan = buildPlan(doc, o);
  const summary = {
    doc: plan.doc, label: plan.label, concept: plan.concept, bytes: plan.bytes, sha256: plan.sha256,
    counts: plan.counts, headings: plan.headings.doc + "/" + plan.headings.mapped,
    headingMissing: plan.headings.missing,
    tables: plan.tables, commands: plan.commands, queries: plan.queries,
    refs: plan.refs, verbatimBad: plan.verbatimBad, coveragePct: plan.coveragePct,
    gaps: plan.gaps.length, longUnits: plan.longUnits,
  };
  if (o.out) {
    fs.mkdirSync(path.dirname(path.resolve(o.out)), { recursive: true });
    const outPlan = {
      label: plan.label, concept: plan.concept, bytes: plan.bytes, sha256: plan.sha256,
      counts: plan.counts, coveragePct: plan.coveragePct,
      units: plan.units.map((u) => ({ key: u.key, kind: u.kind, title: u.title, start: u.start, end: u.end, lineSpan: [u.lineStart, u.lineEnd], heading: u.heading, parentKey: u.parentKey || null, headingKey: u.headingKey || null, nextKey: u.nextKey || null, tags: u.tags, abouts: u.abouts, refs: u.refs })),
    };
    fs.writeFileSync(path.resolve(o.out), JSON.stringify(outPlan, null, 1));
  }
  if (o.apply) {
    const res = applyPlan(plan, o, doc);
    console.log(JSON.stringify({ ...summary, applied: res }, null, 1));
    const v = verify(plan, o);
    console.log("verify " + JSON.stringify(v));
    process.exit(v.ok ? 0 : 1);
  }
  if (o["remove-old"]) {
    const old = oldNodeRows(o.oldPaths);
    const d = openDb();
    const slug = store.slugOf(PROJECT);
    let newFileId = null;
    try {
      const rows = d.prepare("SELECT id, kind, body FROM nodes WHERE project=? AND kind='resource-file-graph' ORDER BY seq DESC").all(slug);
      for (const r of rows) {
        let b = {};
        try { b = JSON.parse(r.body || "{}"); } catch { b = {}; }
        if ((b.meta || {}).path === o.label) { newFileId = r.id; break; }
      }
    } finally { d.close(); }
    const res = removeOld(old, newFileId);
    console.log(JSON.stringify({ removed: res, old: old.length }, null, 1));
    return;
  }
  if (o.verify) {
    const v = verify(plan, o);
    console.log(JSON.stringify(v, null, 1));
    process.exit(v.ok ? 0 : 1);
  }
  console.log(JSON.stringify(summary, null, 1));
}

if (require.main === module) main();
module.exports = { splitDoc, buildPlan, conceptVocab };
