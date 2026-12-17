#!/usr/bin/env node
// server.js — stardrive-ship-lab MCP server (zero dependencies, stdio JSON-RPC 2.0).
//
// Design rule that makes development painless: this file is *transport only*.
// It never caches content. Every tools/call re-reads the skill tree from disk
// (catalog.js::buildCatalog), so editing a resource file is picked up live —
// no model restart. A restart is needed only when server.js/catalog.js change.
//
// Logs go to stderr; stdout is the JSON-RPC stream. Do not print to stdout.

const fs = require("fs");
const path = require("path");
const readline = require("readline");
const { SENTINEL, skillRoot, buildCatalog, searchCatalog } = require("./catalog");
const nodesDb = require("./shiplab-nodes");
const store = require("./mosan/store");


const PROTOCOL_VERSION = "2024-11-05";
const SERVER_INFO = { name: "stardrive-ship-lab", version: "0.2.0" };
const ROOT = skillRoot();

function buildTools() {
  // Build tool descriptions live from the DB so new kinds/tags/concepts appear
  // without a code edit. The client may cache tools/list; no-match query
  // results also return the live schema as a fallback.
  let schemaLine = "";
  try {
    const sc = nodesDb.schema();
    schemaLine =
      " Live schema: kinds=[" + sc.kinds.join(", ") + "]" +
      " tags=[" + sc.tags.join(", ") + "]" +
      " concepts=[" + sc.concepts.join(", ") + "].";
  } catch { /* DB may be missing; keep static description */ }
  return [
    {
      name: "shiplab_search",
      description:
        "Returns reference files matching your keywords. Each file holds measured ship-build facts: gun ranges, power draws, stance effects, damage per cell. Reading the right file before placing modules prevents builds that fail Gate 1. Metadata only; use shiplab_read for the full body.",
      inputSchema: {
        type: "object",
        properties: {
          query: { type: "string", description: "Keywords, e.g. 'damage map', 'warp end', 'M4', 'freighter station'" },
          limit: { type: "number", description: "Max hits (default 10)" },
        },
        required: ["query"],
      },
    },
    {
      name: "shiplab_read",
      description:
        "Returns the full text of a ship-lab reference file. Use after shiplab_search finds the file you need. The file contains measured facts about a mechanic, module, or hull. Reading it before building prevents assumptions that fail in the yard.",
      inputSchema: {
        type: "object",
        properties: {
          path: { type: "string" },
          offset: { type: "number", description: "1-based start line, or node number for a stub" },
          limit: { type: "number", description: "Max lines to return, or nodes for a stub" },
        },
        required: ["path"],
      },
    },
    {
      name: "shiplab_query",
      description:
        "Returns rules, gotchas, and patterns saved from previous builds. Each entry records a failure that already happened and how to avoid it. Query by kind (rule, gotcha, decision, lesson), tag (hull:*, race:*, cluster:*, module:*), or contains (text). Read-only. If no nodes match, the result includes the live schema so you can retry with a valid value. Reading these before building prevents repeating failures that cost full build cycles." + schemaLine,
      inputSchema: {
        type: "object",
        properties: {
          kind: { type: "string", description: "Node kind, e.g. 'weapon', 'dial', 'knob'" },
          tag: { type: "string", description: "Tag, e.g. 'knob'" },
          concept: { type: "string", description: "Edge target, e.g. 'concept:race:Terran'" },
          contains: { type: "string", description: "Text search in node text" },
          file: { type: "string", description: "Resource file path, e.g. 'skill/references/mods/stsa/clusters/c1-cordrazine.md'" },
          id: { type: "string", description: "One node id" },
          limit: { type: "number", description: "Max nodes (default 10)" },
        },
      },
    },
    {
      name: "shiplab_status",
      description:
        "Returns the current ship-lab state: what was built last, what is blocked, what rules exist, and what warnings are open. Call this at the start of a session to see what the previous session learned. If the sentinel SHIPLAB-MCP-v1 is missing, you have been compacted — reload the skill.",
      inputSchema: { type: "object", properties: {} },
    },
    {
      name: "shiplab_state",
      description:
        "Saves your current build state so the next session can resume. Without this, the next session starts blind and repeats work. Fields: step, next, last_result, active_files, invariants, open_questions, goal, blocked, meta. Ship fields: hull, race, cluster, design_name, gate. Use design arg for per-design state.",
      inputSchema: {
        type: "object",
        properties: {
          step: { type: "string" },
          next: { type: "string" },
          last_result: { type: "string" },
          active_files: { type: "array", items: { type: "string" } },
          invariants: { type: "array", items: { type: "string" } },
          open_questions: { type: "array", items: { type: "string" } },
          goal: { type: "string" },
          blocked: { type: "object" },
          meta: { type: "object" },
          hull: { type: "string" },
          race: { type: "string" },
          cluster: { type: "string" },
          design_name: { type: "string" },
          gate: { type: "string" },
          design: { type: "string", description: "Design name. If provided, state is stored as a per-design Mosan node instead of the project state row." },
        },
      },
    },
    {
      name: "shiplab_note",
      description:
        "Saves a fact, decision, or gotcha so future builds can read it. A note you do not save is a note you will rediscover. Ship fields: hull, race, cluster, module, scope. Tags are auto-added from ship fields.",
      inputSchema: {
        type: "object",
        properties: {
          kind: { type: "string", description: "note|decision|gotcha|rule|observation" },
          text: { type: "string" },
          files: { type: "array", items: { type: "string" } },
          tags: { type: "array", items: { type: "string" } },
          meta: { type: "object" },
          hull: { type: "string" },
          race: { type: "string" },
          cluster: { type: "string" },
          module: { type: "string" },
          scope: { type: "string" },
        },
        required: ["text"],
      },
    },
    {
      name: "shiplab_check_log",
      description:
        "Saves a yard-check or arena result. The log is the evidence that a design passed or failed. Without it, the next session cannot tell if a design was tested. Ship fields: design, gate, hull, race, cluster. Gate fields: completion, weapons, critical, major, worst_issue, powerStore, recharge, consumed, gunRange, ammoTime, ordMax, command, result_path.",
      inputSchema: {
        type: "object",
        properties: {
          design: { type: "string" },
          gate: { type: "string" },
          hull: { type: "string" },
          race: { type: "string" },
          cluster: { type: "string" },
          completion: { type: "number" },
          weapons: { type: "number" },
          critical: { type: "number" },
          major: { type: "number" },
          worst_issue: { type: "string" },
          powerStore: { type: "number" },
          recharge: { type: "number" },
          consumed: { type: "number" },
          gunRange: { type: "number" },
          ammoTime: { type: "number" },
          ordMax: { type: "number" },
          command: { type: "string" },
          result_path: { type: "string" },
          files: { type: "array", items: { type: "string" } },
        },
        required: ["design", "gate"],
      },
    },
    {
      name: "shiplab_rule",
      description:
        "Saves a rule that prevents a repeat failure. Each rule records a constraint discovered during a build: a UID that must be size-specific, a conduit that must connect, a module that needs adjacent power. Required: subject (module UID, hull name, or trait) and text (the rule). Ship fields: hull, race, cluster, module. Tags are auto-added. The next build that queries this subject will find the rule before making the same mistake.",
      inputSchema: {
        type: "object",
        properties: {
          subject: { type: "string", description: "What the rule is about: module UID, hull name, trait name, or 'global'." },
          text: { type: "string", description: "The rule text." },
          hull: { type: "string" },
          race: { type: "string" },
          cluster: { type: "string" },
          module: { type: "string" },
          scope: { type: "string", description: "hull|race|cluster|module|global" },
          files: { type: "array", items: { type: "string" } },
          tags: { type: "array", items: { type: "string" } },
          meta: { type: "object" },
        },
        required: ["subject", "text"],
      },
    },
    {
      name: "shiplab_module_info",
      description:
        "Returns everything known about a module, hull, or cluster: rules, gotchas, notes, and design states. One call gives you how the module works, how to place it, where to place it, and what has gone wrong before. Use this before placing any module you have not placed before. The name says what you get: information about a module.",
      inputSchema: {
        type: "object",
        properties: {
          subject: { type: "string", description: "Module UID, hull name, cluster name, or race name. E.g. 'PowerConduit', 'WarpEngine_2x2', 'Type V', 'Beam', 'Vulfen'." },
          hull: { type: "string" },
          race: { type: "string" },
          cluster: { type: "string" },
          module: { type: "string" },
          limit: { type: "number", description: "Max results per kind (default 20)" },
        },
        required: ["subject"],
      },
    },
    {
      name: "shiplab_step_check",
      description:
        "Checks if the ship-lab Mosan contains a build step. Returns what Mosan knows about that step: rules, gotchas, notes, and design states. If Mosan has no information, that is a gap. Fill the gap by reading the skill or reference files and saving the result with shiplab_rule or shiplab_note so the next build can find it. Use this to see which build steps are known and which are missing.",
      inputSchema: {
        type: "object",
        properties: {
          step: { type: "string", description: "A build step name. E.g. 'power calculation', 'cell layout', 'module placement', 'yard check', 'warp engine uid', 'conduit chain'." },
          limit: { type: "number", description: "Max results per kind (default 20)" },
        },
        required: ["step"],
      },
    },
  ];
}

const TOOLS = buildTools();

// --- helpers ---------------------------------------------------------------
function send(obj) { process.stdout.write(JSON.stringify(obj) + "\n"); }
function reply(id, result) { send({ jsonrpc: "2.0", id, result }); }
function replyError(id, code, message) { send({ jsonrpc: "2.0", id, error: { code, message } }); }
function log(...a) { console.error("[shiplab-mcp]", ...a); }

function textResult(text) {
  return { content: [{ type: "text", text }] };
}

// Reject absolute paths and traversal outside the skill root.
function safeResolve(rel) {
  if (!rel || typeof rel !== "string") return null;
  const clean = rel.replace(/^\/+/, "");
  const abs = path.resolve(ROOT, clean);
  const rootWithSep = ROOT.endsWith(path.sep) ? ROOT : ROOT + path.sep;
  if (abs !== ROOT && !abs.startsWith(rootWithSep)) return null;
  return abs;
}

// --- tool handlers (each re-scans live) ------------------------------------
function handleSearch(args) {
  const limit = Math.min(Math.max(parseInt(args.limit || 10, 10) || 10, 1), 50);
  const catalog = buildCatalog(ROOT);
  const hits = searchCatalog(catalog, args.query, limit);
  const lines = hits.map((h) =>
    `- ${h.path}  (${h.kind || "?"}, ${h.mechanism || ""} ${h.topic || ""}) score=${h.score}\n  ${h.title || ""}`);
  return textResult(
    `${SENTINEL} catalog=${catalog.hash} files=${catalog.count}\n` +
    (hits.length ? lines.join("\n") : "(no matching resources — check SKILL.md §10b index)"));
}

function isStub(text) {
  return text.includes("stored as Mosan graph nodes") || text.includes("pointer stub");
}

function handleRead(args) {
  const abs = safeResolve(args.path);
  if (!abs) return textResult("ERROR: path must be relative to the skill root and stay inside it.");
  if (!fs.existsSync(abs) || !fs.statSync(abs).isFile()) {
    return textResult(`ERROR: no such file in skill root: ${args.path} (try shiplab_search first)`);
  }
  const text = fs.readFileSync(abs, "utf8");
  const offset = Math.max(parseInt(args.offset || 1, 10) || 1, 1);
  const limit = args.limit ? Math.max(parseInt(args.limit, 10) || 0, 0) : 0;
  if (isStub(text)) {
    const rel = String(args.path).replace(/\\/g, "/");
    const candidates = [rel, "skill/" + rel, rel.replace(/^skill\//, "")];
    const found = nodesDb.findFileNode([...new Set(candidates)]);
    const st = nodesDb.stats();
    if (!found) {
      return textResult(text + `\n[${SENTINEL} stub: no nodes in ship-lab database ${st.db} (nodes=${st.nodes}). Copy or rebuild the nodes first.]`);
    }
    const children = nodesDb.fileNodeChildren(found.fileNode.id, found.body);
    const slice = limit > 0 ? children.slice(offset - 1, offset - 1 + limit) : children.slice(offset - 1);
    const blocks = slice.map((n) => `[${n.id} | ${n.kind} | ${n.title || ""}]\n${n.text}`);
    const note = `\n[${SENTINEL} nodes ${offset}-${offset - 1 + slice.length} of ${children.length} from file node ${found.fileNode.id}; db=${st.db}]`;
    return textResult(blocks.join("\n\n") + note);
  }
  const all = text.split("\n");
  const slice = limit > 0 ? all.slice(offset - 1, offset - 1 + limit) : all.slice(offset - 1);
  const windowNote = limit > 0
    ? `\n[${SENTINEL} lines ${offset}-${offset - 1 + slice.length} of ${all.length}]`
    : "";
  return textResult(slice.join("\n") + windowNote);
}

function handleQuery(args) {
  const a = args || {};
  const hasFilter = ["id", "kind", "tag", "concept", "contains", "file"].some((k) => a[k] !== undefined && a[k] !== null && String(a[k]).trim() !== "");
  if (!hasFilter) {
    // No filter: return the live schema so the model can pick a valid query.
    return textResult(`${SENTINEL} no filter given. Use kind, tag, concept, contains, file, or id.\n${nodesDb.schemaText()}`);
  }
  const res = nodesDb.queryNodes(a);
  if (!res.nodes.length) {
    const miss = nodesDb.missingFilters(a);
    const missLine = miss.length ? `\nUnknown filter value(s): ${miss.join(", ")}` : "";
    return textResult(`${SENTINEL} no matching nodes (db=${res.db})${missLine}\n${nodesDb.schemaText()}`);
  }
  const blocks = res.nodes.map((n) => {
    const head = `[${n.id} | ${n.kind} | ${n.title || ""}]` +
      (n.concept ? ` concept=${n.concept}` : "") +
      (n.tags.length ? ` tags=${n.tags.join(",")}` : "");
    return head + "\n" + n.text;
  });
  return textResult(blocks.join("\n\n") + `\n[${SENTINEL} ${res.nodes.length} node(s); db=${res.db}]`);
}

function handleStatus() {
  const catalog = buildCatalog(ROOT);
  const st = nodesDb.stats();
  return textResult(
    `${SENTINEL} stardrive-ship-lab MCP\n` +
    `catalog_hash=${catalog.hash} files=${catalog.count}\n` +
    `root=${ROOT}\n` +
    `mosan_db=${st.db} nodes=${st.nodes} edges=${st.edges} tags=${st.tags}\n` +
    `Reload rule: if ${SENTINEL} is absent from your context, reload the llm-ship-construction skill, then call shiplab_status again.`);
}

function handleState(args) {
  const a = args || {};
  const patch = {};
  if (a.step) patch.step = String(a.step);
  if (a.next) patch.next = String(a.next);
  if (a.last_result) patch.last_result = String(a.last_result);
  if (Array.isArray(a.active_files)) patch.active_files = a.active_files.map(String);
  if (Array.isArray(a.invariants)) patch.invariants = a.invariants.map(String);
  if (Array.isArray(a.open_questions)) patch.open_questions = a.open_questions.map(String);
  if (a.goal) patch.goal = String(a.goal);
  if (a.blocked) patch.blocked = a.blocked;
  if (a.meta && typeof a.meta === "object") patch.meta = a.meta;
  const meta = { ...(patch.meta || {}) };
  if (a.hull) meta.hull = String(a.hull);
  if (a.race) meta.race = String(a.race);
  if (a.cluster) meta.cluster = String(a.cluster);
  if (a.design_name) meta.design_name = String(a.design_name);
  if (a.gate) meta.gate = String(a.gate);
  if (Object.keys(meta).length) patch.meta = meta;

  if (a.design) {
    // Per-design state: store as a Mosan node (kind=design-state)
    const tags = ["design-state", `design:${a.design}`];
    if (a.hull) tags.push(`hull:${a.hull}`);
    if (a.race) tags.push(`race:${a.race}`);
    if (a.cluster) tags.push(`cluster:${a.cluster}`);
    const node = {
      kind: "design-state",
      text: JSON.stringify(patch),
      tags: tags,
      meta: { ...meta, design: String(a.design), ...patch },
    };
    const rec = store.appendGenericNode("shiplab", node);
    return textResult(`${SENTINEL} design state saved: ${rec.id} (design=${a.design})\n${JSON.stringify(patch, null, 2)}`);
  }

  const cur = store.patchState("shiplab", patch);
  return textResult(`${SENTINEL} state updated.\n${JSON.stringify(cur, null, 2)}`);
}

function handleNote(args) {
  const a = args || {};
  const note = {
    kind: String(a.kind || "note"),
    text: String(a.text || ""),
    files: Array.isArray(a.files) ? a.files.map(String) : [],
    tags: Array.isArray(a.tags) ? a.tags.map(String) : [],
    meta: (a.meta && typeof a.meta === "object") ? a.meta : {},
  };
  const tags = [...note.tags];
  if (a.hull) tags.push(`hull:${a.hull}`);
  if (a.race) tags.push(`race:${a.race}`);
  if (a.cluster) tags.push(`cluster:${a.cluster}`);
  if (a.module) tags.push(`module:${a.module}`);
  if (a.scope) tags.push(`scope:${a.scope}`);
  note.tags = [...new Set(tags)];
  const meta = { ...note.meta };
  if (a.hull) meta.hull = String(a.hull);
  if (a.race) meta.race = String(a.race);
  if (a.cluster) meta.cluster = String(a.cluster);
  if (a.module) meta.module = String(a.module);
  if (a.scope) meta.scope = String(a.scope);
  note.meta = meta;
  const rec = store.appendNote("shiplab", note);
  return textResult(`${SENTINEL} note saved: ${rec.id}\n${rec.text}`);
}

function handleCheckLog(args) {
  const a = args || {};
  const meta = {
    design: a.design,
    gate: a.gate,
    completion: a.completion,
    weapons: a.weapons,
    critical: a.critical,
    major: a.major,
    worst_issue: a.worst_issue,
    powerStore: a.powerStore,
    recharge: a.recharge,
    consumed: a.consumed,
    gunRange: a.gunRange,
    ammoTime: a.ammoTime,
    ordMax: a.ordMax,
    command: a.command,
    result_path: a.result_path,
  };
  for (const k in meta) { if (meta[k] === undefined) delete meta[k]; }
  const note = {
    kind: "log",
    text: a.result || `Gate ${a.gate || "?"} check for ${a.design || "unknown"}`,
    files: Array.isArray(a.files) ? a.files.map(String) : [],
    tags: ["check-log", `gate:${a.gate || "?"}`],
    data_ref: a.data_ref && typeof a.data_ref === "object" ? a.data_ref : null,
    meta,
  };
  const tags = [...note.tags];
  if (a.hull) tags.push(`hull:${a.hull}`);
  if (a.race) tags.push(`race:${a.race}`);
  if (a.cluster) tags.push(`cluster:${a.cluster}`);
  note.tags = [...new Set(tags)];
  const rec = store.appendNote("shiplab", note);
  return textResult(`${SENTINEL} check log saved: ${rec.id}\n${rec.text}`);
}

function handleRule(args) {
  const a = args || {};
  const subject = String(a.subject || "global");
  const tags = ["rule", `subject:${subject}`];
  if (a.hull) tags.push(`hull:${a.hull}`);
  if (a.race) tags.push(`race:${a.race}`);
  if (a.cluster) tags.push(`cluster:${a.cluster}`);
  if (a.module) tags.push(`module:${a.module}`);
  if (a.scope) tags.push(`scope:${a.scope}`);
  if (Array.isArray(a.tags)) tags.push(...a.tags.map(String));
  const meta = (a.meta && typeof a.meta === "object") ? { ...a.meta } : {};
  if (a.hull) meta.hull = String(a.hull);
  if (a.race) meta.race = String(a.race);
  if (a.cluster) meta.cluster = String(a.cluster);
  if (a.module) meta.module = String(a.module);
  if (a.scope) meta.scope = String(a.scope);
  meta.subject = subject;
  const note = {
    kind: "rule",
    text: String(a.text || ""),
    files: Array.isArray(a.files) ? a.files.map(String) : [],
    tags: [...new Set(tags)],
    meta,
  };
  const rec = store.appendNote("shiplab", note);
  return textResult(`${SENTINEL} rule saved: ${rec.id} (subject=${subject})\n${rec.text}`);
}

function handleModuleInfo(args) {
  const a = args || {};
  const subject = String(a.subject || "");
  const lim = Number(a.limit) || 20;
  const tags = [`subject:${subject}`];
  if (a.hull) tags.push(`hull:${a.hull}`);
  if (a.race) tags.push(`race:${a.race}`);
  if (a.cluster) tags.push(`cluster:${a.cluster}`);
  if (a.module) tags.push(`module:${a.module}`);
  // Also search by contains text
  const searchTerms = [subject, a.module, a.hull, a.race, a.cluster].filter(Boolean).map(String);

  const sections = [];
  // Rules
  const rules = store.readNotes("shiplab", { kind: "rule", limit: lim });
  const matchingRules = (rules.notes || []).filter(n => {
    const hay = [n.text, ...(n.tags || []), JSON.stringify(n.meta || {})].join(" ").toLowerCase();
    return searchTerms.some(t => hay.includes(t.toLowerCase()));
  });
  if (matchingRules.length) {
    sections.push("RULES (" + matchingRules.length + "):");
    for (const r of matchingRules) sections.push("  [" + r.id + "] " + r.text);
  }

  // Gotchas
  const gotchas = store.readNotes("shiplab", { kind: "gotcha", limit: lim });
  const matchingGotchas = (gotchas.notes || []).filter(n => {
    const hay = [n.text, ...(n.tags || []), JSON.stringify(n.meta || {})].join(" ").toLowerCase();
    return searchTerms.some(t => hay.includes(t.toLowerCase()));
  });
  if (matchingGotchas.length) {
    sections.push("GOTCHAS (" + matchingGotchas.length + "):");
    for (const g of matchingGotchas) sections.push("  [" + g.id + "] " + g.text);
  }

  // Lessons
  const lessons = store.readNotes("shiplab", { kind: "lesson", limit: lim });
  const matchingLessons = (lessons.notes || []).filter(n => {
    const hay = [n.text, ...(n.tags || []), JSON.stringify(n.meta || {})].join(" ").toLowerCase();
    return searchTerms.some(t => hay.includes(t.toLowerCase()));
  });
  if (matchingLessons.length) {
    sections.push("LESSONS (" + matchingLessons.length + "):");
    for (const l of matchingLessons) sections.push("  [" + l.id + "] " + l.text);
  }

  // Design states
  // Read nodes via store.readNotes with kind design-state won't work (it's a node, not note)
  // Use the shiplab-nodes query module
  try {
    const q = require("./shiplab-nodes");
    const ds = q.queryNodes({ kind: "design-state", limit: lim });
    const matchingDS = (ds.nodes || []).filter(n => {
      const hay = [n.text, ...(n.tags || []), JSON.stringify(n.meta || {})].join(" ").toLowerCase();
      return searchTerms.some(t => hay.includes(t.toLowerCase()));
    });
    if (matchingDS.length) {
      sections.push("DESIGN STATES (" + matchingDS.length + "):");
      for (const d of matchingDS) {
        sections.push("  [" + d.id + "] " + (d.meta && d.meta.design ? d.meta.design : d.text));
        if (d.meta && d.meta.step) sections.push("    step: " + d.meta.step);
        if (d.meta && d.meta.completion) sections.push("    completion: " + d.meta.completion);
        if (d.meta && d.meta.issues) sections.push("    issues: " + d.meta.issues);
      }
    }
  } catch (e) { /* shiplab-nodes not available */ }

  // Also check for exact subject tag match
  const byTag = store.readNotes("shiplab", { tag: `subject:${subject}`, limit: lim });
  if (byTag.notes && byTag.notes.length && !matchingRules.length) {
    sections.push("RULES BY TAG (" + byTag.notes.length + "):");
    for (const r of byTag.notes) sections.push("  [" + r.id + "] " + r.text);
  }

  if (!sections.length) {
    sections.push("No information found for: " + subject);
    sections.push("This means no previous build recorded rules or gotchas for this subject.");
    sections.push("If you discover a constraint during this build, save it with shiplab_rule.");
  }

  return textResult(`${SENTINEL} module info: ${subject}\n\n` + sections.join("\n"));
}

function handleStepCheck(args) {
  const a = args || {};
  const step = String(a.step || "").trim();
  const lim = Number(a.limit) || 20;
  const stepLower = step.toLowerCase();
  const words = stepLower.split(/\s+/).filter(Boolean);
  // Match: full phrase appears, OR (for multi-word steps) at least 2 words appear
  function matches(hay) {
    if (hay.includes(stepLower)) return true;
    if (words.length >= 2) {
      let hits = 0;
      for (const w of words) { if (hay.includes(w)) hits++; }
      return hits >= Math.min(2, words.length) && hits >= Math.ceil(words.length * 0.6);
    }
    return hay.includes(stepLower);
  }

  const sections = [];
  let found = false;

  const rules = store.readNotes("shiplab", { kind: "rule", limit: lim });
  const matchingRules = (rules.notes || []).filter(n => {
    const hay = [n.text, ...(n.tags || []), JSON.stringify(n.meta || {})].join(" ").toLowerCase();
    return matches(hay);
  });
  if (matchingRules.length) {
    found = true;
    sections.push("RULES (" + matchingRules.length + "):");
    for (const r of matchingRules) sections.push("  [" + r.id + "] " + r.text);
  }

  const gotchas = store.readNotes("shiplab", { kind: "gotcha", limit: lim });
  const matchingGotchas = (gotchas.notes || []).filter(n => {
    const hay = [n.text, ...(n.tags || []), JSON.stringify(n.meta || {})].join(" ").toLowerCase();
    return matches(hay);
  });
  if (matchingGotchas.length) {
    found = true;
    sections.push("GOTCHAS (" + matchingGotchas.length + "):");
    for (const g of matchingGotchas) sections.push("  [" + g.id + "] " + g.text);
  }

  const lessons = store.readNotes("shiplab", { kind: "lesson", limit: lim });
  const matchingLessons = (lessons.notes || []).filter(n => {
    const hay = [n.text, ...(n.tags || []), JSON.stringify(n.meta || {})].join(" ").toLowerCase();
    return matches(hay);
  });
  if (matchingLessons.length) {
    found = true;
    sections.push("LESSONS (" + matchingLessons.length + "):");
    for (const l of matchingLessons) sections.push("  [" + l.id + "] " + l.text);
  }

  const notes = store.readNotes("shiplab", { limit: lim });
  const matchingNotes = (notes.notes || []).filter(n => {
    const hay = [n.text, ...(n.tags || []), JSON.stringify(n.meta || {})].join(" ").toLowerCase();
    return matches(hay) && !matchingRules.includes(n) && !matchingGotchas.includes(n) && !matchingLessons.includes(n);
  });
  if (matchingNotes.length) {
    found = true;
    sections.push("NOTES (" + matchingNotes.length + "):");
    for (const n of matchingNotes) sections.push("  [" + n.id + "] " + n.text);
  }

  try {
    const q = require("./shiplab-nodes");
    const ds = q.queryNodes({ kind: "design-state", limit: lim });
    const matchingDS = (ds.nodes || []).filter(n => {
      const hay = [n.text, ...(n.tags || []), JSON.stringify(n.meta || {})].join(" ").toLowerCase();
      return matches(hay);
    });
    if (matchingDS.length) {
      found = true;
      sections.push("DESIGN STATES (" + matchingDS.length + "):");
      for (const d of matchingDS) {
        sections.push("  [" + d.id + "] " + (d.meta && d.meta.design ? d.meta.design : d.text));
        if (d.meta && d.meta.step) sections.push("    step: " + d.meta.step);
      }
    }
  } catch (e) { /* shiplab-nodes not available */ }

  if (!found) {
    sections.push("MISSING: Mosan has no information about step '" + step + "'.");
    sections.push("This is a gap. Find the step in the skill or reference files, then save it:");
    sections.push("  - Save a rule: shiplab_rule (subject + text)");
    sections.push("  - Save a note: shiplab_note (fact or decision)");
  } else {
    sections.push("");
    sections.push("FOUND: Mosan has information about step '" + step + "'.");
  }

  return textResult(`${SENTINEL} step check: ${step}\n\n` + sections.join("\n"));
}


// --- resources (listed fresh each time) ------------------------------------
function listResources() {
  const catalog = buildCatalog(ROOT);
  const files = catalog.entries
    .filter((e) => /\.md$/i.test(e.path))
    .map((e) => ({
      uri: `shiplab://${e.path}`,
      name: e.title || e.path,
      description: [e.kind, e.mechanism, e.topic].filter(Boolean).join(" · "),
      mimeType: "text/markdown",
    }));
  // Virtual live schema resource (DB-backed, no restart).
  files.unshift({
    uri: "shiplab://schema",
    name: "Ship-lab node schema (live)",
    description: "Live kinds/tags/concepts from the ship-lab Mosan DB",
    mimeType: "text/plain",
  });
  return files;
}

function readResource(uri) {
  if (uri === "shiplab://schema") {
    return { contents: [{ uri, mimeType: "text/plain", text: nodesDb.schemaText() }] };
  }
  const rel = String(uri).replace(/^shiplab:\/\//, "");
  const abs = safeResolve(rel);
  if (!abs || !fs.existsSync(abs)) throw new Error(`no such resource: ${uri}`);
  const text = fs.readFileSync(abs, "utf8");
  return { contents: [{ uri, mimeType: "text/markdown", text }] };
}

// --- JSON-RPC dispatch ------------------------------------------------------
function handle(msg) {
  const { id, method, params } = msg;
  const hasId = id !== undefined && id !== null;

  if (method === "initialize") {
    return hasId ? reply(id, {
      protocolVersion: PROTOCOL_VERSION,
      capabilities: { tools: {}, resources: {} },
      serverInfo: SERVER_INFO,
      instructions:
        `${SENTINEL} Ship-lab skill server. Search before building (shiplab_search), ` +
        `read bodies with shiplab_read. If you no longer see ${SENTINEL} in context, ` +
        `you were compacted — reload the llm-ship-construction skill.`,
    }) : undefined;
  }
  if (method === "notifications/initialized") return undefined;
  if (method === "notifications/cancelled") return undefined;

  if (method === "ping") return hasId ? reply(id, {}) : undefined;

  if (method === "tools/list") return hasId ? reply(id, { tools: buildTools() }) : undefined;

  if (method === "tools/call") {
    const name = params && params.name;
    const args = (params && params.arguments) || {};
    try {
      if (name === "shiplab_search") return hasId ? reply(id, handleSearch(args)) : undefined;
      if (name === "shiplab_read") return hasId ? reply(id, handleRead(args)) : undefined;
      if (name === "shiplab_query") return hasId ? reply(id, handleQuery(args)) : undefined;
      if (name === "shiplab_status") return hasId ? reply(id, handleStatus()) : undefined;
      if (name === "shiplab_state") return hasId ? reply(id, handleState(args)) : undefined;
      if (name === "shiplab_note") return hasId ? reply(id, handleNote(args)) : undefined;
      if (name === "shiplab_check_log") return hasId ? reply(id, handleCheckLog(args)) : undefined;
      if (name === "shiplab_rule") return hasId ? reply(id, handleRule(args)) : undefined;
      if (name === "shiplab_module_info") return hasId ? reply(id, handleModuleInfo(args)) : undefined;
      if (name === "shiplab_step_check") return hasId ? reply(id, handleStepCheck(args)) : undefined;
      return hasId ? replyError(id, -32602, `unknown tool: ${name}`) : undefined;
    } catch (e) {
      log("tool error", name, e.message);
      return hasId ? replyError(id, -32603, e.message) : undefined;
    }
  }

  if (method === "resources/list") {
    return hasId ? reply(id, { resources: listResources() }) : undefined;
  }
  if (method === "resources/read") {
    try { return hasId ? reply(id, readResource(params && params.uri)) : undefined; }
    catch (e) { return hasId ? replyError(id, -32602, e.message) : undefined; }
  }
  if (method === "prompts/list") return hasId ? reply(id, { prompts: [] }) : undefined;

  if (hasId) replyError(id, -32601, `method not found: ${method}`);
}

function main() {
  log(`starting; sentinel=${SENTINEL} root=${ROOT}`);
  const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
  rl.on("line", (line) => {
    const t = line.trim();
    if (!t) return;
    let msg;
    try { msg = JSON.parse(t); } catch (e) { log("bad json:", e.message); return; }
    try { handle(msg); } catch (e) { log("handler error:", e.stack || e.message); }
  });
  rl.on("close", () => process.exit(0));
}

if (require.main === module) main();
module.exports = { handle, TOOLS, buildTools, listResources };
