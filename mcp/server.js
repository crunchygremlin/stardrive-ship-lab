#!/usr/bin/env node
// server.js — stardrive-ship-lab MCP server (zero dependencies, stdio JSON-RPC 2.0).
//
// Transport only. Every read and write goes to the ship-lab Mosan DB through
// shiplab-nodes.js and mosan/store.js. No skill file is read. Every tools/list
// is rebuilt live from the DB, so new kinds/tags/concepts appear without a
// server restart. Server-code edits need a client restart.
//
// Logs go to stderr; stdout is the JSON-RPC stream. Do not print to stdout.

"use strict";

const fs = require("fs");
const os = require("os");
const path = require("path");
const readline = require("readline");
const nodesDb = require("./shiplab-nodes");
const store = require("./mosan/store");
const liveLog = require("./live-log");

// Live log instance for the running stdio server; null when required as a module.
let live = null;

const PROTOCOL_VERSION = "2024-11-05";
const SERVER_INFO = { name: "stardrive-ship-lab", version: "0.5.0" };
const SENTINEL = "SHIPLAB-MCP-v1";
const DEFAULT_GAME_DIR = "/mnt/fire/StarDrive/game";

// Decision history is part of the route: read kind=decision before a build and save one decision note per build choice (mosan: p_mxua7k9g_c22ff1).
// The shipbuild process lives in the hub node (tag shipbuild-process) and its step nodes, not in this route (mosan: p_mxueq6ka_5776c0).
const ROUTE = [
  "1. Call shiplab_status first.",
  "2. Call shiplab_mod_detect before reading any number.",
  "3. Read the shipbuild process: shiplab_query tag=shipbuild-process (the hub), then shiplab_query related_to=<hub id> depth=2 limit=50. Follow the steps in order; the process is nodes, not this text.",
  "4. Search Mosan first before you wing a decision: query the hull, cluster or module you work on and read kind=rule, kind=gotcha and kind=decision, or call shiplab_step_check step=<slug>. Tool descriptions are the hard rules; nodes are working suggestions/WIP. If no node covers the case and you wing it, save a node tagged wip with what you did and the result, linked to the step.",
  "5. Save each discovery and build decision with shiplab_rule, shiplab_note (kind=decision: the choice, why, the rejected option), shiplab_check_log or shiplab_state as soon as it is kept, during the work; NODE RULE: one idea, one command, one concept or one query per node - split a multi-point rule into separate nodes; attach each node to a step with step=<slug> or edges=[{rel,dst}]. Keep the live plan current with shiplab_plan at the start and whenever the plan changes: write the plan steps and name the Mosan information used or added (live log IDs like q1, nr1 or nw1, and node IDs n_...), and pass refs=[...] so the log marks those entries. Every shiplab call is recorded in the live log (.mosan/live/current.md; watch with tail -f; last 3 logs kept). Plan mode: for a multi-step build or idea, write plan and milestones (done_when proof, status) in shiplab_state before work; work the current milestone and mark it done only when its done_when proof passes. Role calls: the final state with a current milestone includes playtest {goals, achieved, evidence} then director {decision: advance|hold, reason}. ",
  "6. Change the process by adding nodes and edges: new step = shiplab_note kind=procedure with tag step:<slug> and a part_of edge to the hub; connect existing nodes with shiplab_link; replace a node with a new node that supersedes it.",
  "7. End with the lab closeout and review notes.",
].join(" ");

const RELOAD_RULE =
  "Reload rule: if " + SENTINEL + " is absent from your context, the context was compacted. " +
  "Call shiplab_status again to get the sentinel, route, state and live schema.";

const NODE_RULE =
  "Node rule: save one idea, one command, one concept or one query per node; split a multi-point rule into separate nodes and link each new node to its step or related nodes (edges=[{rel,dst}] or step=<slug>). Save each node during the work as soon as the fact or decision is kept; do not wait for closeout or review. Search Mosan first; if you wing a decision (no node covers it), save a node tagged wip with what you did and the result so the next build can improve it. Tool descriptions are the hard rules; nodes are working suggestions/WIP. The shipbuild process is nodes: read the hub with shiplab_query tag=shipbuild-process, and change it by adding nodes and edges, not by editing the server.";

const EDGE_SCHEMA = {
  type: "array",
  items: {
    type: "object",
    properties: { rel: { type: "string" }, dst: { type: "string" } },
    required: ["rel", "dst"],
  },
  description: "Edges to add: [{rel, dst}]. dst is a node id or concept:* (e.g. part_of a step node id, about concept:process:shipbuild). A new concept:family:leaf in dst seeds that concept.",
};
const STEP_SCHEMA = {
  type: "string",
  description: "Step slug or name (e.g. 'power calculation'); adds a part_of edge to the node tagged step:<slug>.",
};

const INSTRUCTIONS = [
  SENTINEL + " Ship-lab MCP server.",
  "Route: " + ROUTE,
  RELOAD_RULE,
  NODE_RULE,
  "Tool shape: one line per tool in the tools/list descriptions; the live schema is in shiplab_query and shiplab://schema.",
].join("\n");

function buildTools() {
  // Tool descriptions are rebuilt live from the DB so new kinds/tags/concepts
  // appear without a code edit. The client may cache tools/list; no-match query
  // results also return the live schema as a fallback.
  let schemaLine = "";
  try {
    const sc = nodesDb.schema();
    schemaLine =
      " Live schema: kinds=[" + sc.kinds.join(", ") + "]" +
      " tags=[" + sc.tags.join(", ") + "]" +
      " concepts=[" + sc.concepts.join(", ") + "].";
  } catch { /* DB may be missing; keep static description */ }
  const tools = [
    {
      name: "shiplab_status",
      description:
        "Call first at session start and after compaction. Returns " + SENTINEL + ", the start route, project state, live schema, last audit date and days since, newest chronicle, recent notes and open warnings. Read-only. If the sentinel " + SENTINEL + " is missing from your context, call shiplab_status again.",
      inputSchema: { type: "object", properties: {} },
    },
    {
      name: "shiplab_mod_detect",
      description:
        "Call at the start of every call before reading any number. Runs the mod-detection commands on the game dir each call: no cache and no stored node. Arguments: game_dir (optional, default " + DEFAULT_GAME_DIR + "). Returns game dir, Mods folders, mod name, UseVanillaShips/UseVanillaTechs, ActiveMod, a warning when ActiveMod names a different folder, and raw output. ExampleMod only or empty ActiveMod = vanilla.",
      inputSchema: {
        type: "object",
        properties: {
          game_dir: { type: "string", description: "StarDrive game folder that holds Mods/ (default " + DEFAULT_GAME_DIR + ")" },
        },
      },
    },
    {
      name: "shiplab_query",
      description:
        "Search Mosan first before you wing a decision. The only read/search tool. Filters: id, kind, tag, concept, contains (node text), file, related_to, depth, limit. Returns full node text, id, kind, title, tags, meta and a links line (edges out and in). On no match it returns the unknown filter values and the live schema. Read-only. No score promise." + schemaLine,
      inputSchema: {
        type: "object",
        properties: {
          kind: { type: "string", description: "Node kind, e.g. 'weapon', 'dial', 'knob', 'rule', 'command'" },
          tag: { type: "string", description: "Tag, e.g. 'knob', 'hull:Type V'" },
          concept: { type: "string", description: "Edge target, e.g. 'concept:race:Terran'" },
          contains: { type: "string", description: "Text search in node text" },
          file: { type: "string", description: "File label from the file filter live schema, e.g. 'references/mods/stsa/tech-strategies.md'" },
          id: { type: "string", description: "One node id" },
          related_to: { type: "string", description: "Node id or concept:* target, e.g. 'concept:module:PowerConduit'. Returns nodes linked to it by graph edges." },
          depth: { type: "number", description: "Hop count for related_to: 1 (default) or 2" },
          limit: { type: "number", description: "Max nodes (default 10, max 50)" },
        },
      },
    },
    {
      name: "shiplab_state",
      description:
        "Saves your current build state so the next session can resume. Without this, the next session starts blind and repeats work. NODE RULE: one idea, one command, one concept or one query per node; a design-state node holds one design's state only, so keep rules and notes in their own nodes. Fields: step, next, last_result, active_files, invariants, open_questions, goal, blocked, meta, plan, milestones, playtest, director. Plan mode: plan is a short plan; milestones is an ordered list of {id, title, done_when, status} where status is open, active, done or dropped and done_when is the proof or check; only one can be active (id defaults m1.., status defaults open). Work the current milestone (active or first open) and mark it done only when its proof passes; do not call the goal done while milestones are open. Role calls: playtest {goals, achieved, evidence} says whether this run achieved its playtest goals; director {decision: advance|hold, reason} decides whether the plan moves to the next step; advance needs achieved=true and moves the current milestone to done with the next open active. Ship fields: hull, race, cluster, design_name, gate. Use design arg for per-design state.",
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
          plan: { type: "string", description: "Plan mode: short plan for the project or idea." },
          milestones: {
            type: "array",
            description: "Plan mode: ordered milestones. Each needs title and done_when (the proof or check); status defaults to open and id to m1, m2.",
            items: {
              type: "object",
              properties: {
                id: { type: "string" },
                title: { type: "string" },
                done_when: { type: "string", description: "The proof or check that shows the milestone is done." },
                status: { type: "string", enum: ["open", "active", "done", "dropped"] },
              },
              required: ["title", "done_when"],
            },
          },
          playtest: {
            type: "object",
            description: "Playtester call: says whether this run achieved its playtest goals.",
            properties: {
              goals: { anyOf: [{ type: "string" }, { type: "array", items: { type: "string" } }], description: "The playtest goal(s) for this run." },
              achieved: { type: "boolean", description: "True when the run achieved the playtest goals." },
              evidence: { type: "string", description: "Short proof or result from the run." },
            },
            required: ["goals", "achieved"],
          },
          director: {
            type: "object",
            description: "Director call: decides whether the plan moves to the next step.",
            properties: {
              decision: { type: "string", enum: ["advance", "hold"] },
              reason: { type: "string" },
            },
            required: ["decision", "reason"],
          },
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
        "NODE RULE: one idea, one command, one concept or one query per node; split a multi-point note into separate nodes and link them with edges. Save the node during the work as soon as the fact or decision is kept; do not wait for closeout or review. If you wing it (no node or tool rule covers the case), add tag 'wip' and what you learned so the next build can improve it. Saves a fact, decision, or gotcha so future builds can read it. A note you do not save is a note you will rediscover. Ship fields: hull, race, cluster, module, scope. Tags are auto-added from ship fields and a concept edge is inferred when the text names a known concept. Use step=<slug> or edges=[{rel,dst}] to link the node to the shipbuild process. kind=procedure with tags ['shipbuild','step:<slug>'] adds a process step.",
      inputSchema: {
        type: "object",
        properties: {
          kind: { type: "string", description: "note|decision|gotcha|rule|observation|procedure..." },
          text: { type: "string", description: "Node text: one idea, one command, one concept or one query." },
          files: { type: "array", items: { type: "string" } },
          tags: { type: "array", items: { type: "string" } },
          meta: { type: "object" },
          step: STEP_SCHEMA,
          edges: EDGE_SCHEMA,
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
        "NODE RULE: one idea, one command, one concept or one query per node; a check log holds one check result (one design, one gate). Saves a yard-check or arena result. The log is the evidence that a design passed or failed. Without it, the next session cannot tell if a design was tested. Ship fields: design, gate, hull, race, cluster, step, edges. Gate fields: completion, weapons, critical, major, worst_issue, powerStore, recharge, consumed, gunRange, ammoTime, ordMax, command, result_path.",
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
          step: STEP_SCHEMA,
          edges: EDGE_SCHEMA,
        },
        required: ["design", "gate"],
      },
    },
    {
      name: "shiplab_rule",
      description:
        "NODE RULE: one rule (one idea) per node; split a multi-point rule into separate rule nodes and link them to its step. Save the node during the work as soon as the rule is confirmed; do not wait for closeout or review. For a first guess, save a note tagged wip instead until the rule is confirmed. Saves a rule that prevents a repeat failure. Each rule records a constraint discovered during a build: a UID that must be size-specific, a conduit that must connect, a module that needs adjacent power. Required: subject (module UID, hull name, or trait) and text (the rule). Ship fields: hull, race, cluster, module. Tags are auto-added. Use step=<slug> or edges=[{rel,dst}] to link the rule to the shipbuild process; the next build that queries this subject or step will find the rule before making the same mistake.",
      inputSchema: {
        type: "object",
        properties: {
          subject: { type: "string", description: "What the rule is about: module UID, hull name, trait name, or 'global'." },
          text: { type: "string", description: "The rule text: one idea only." },
          hull: { type: "string" },
          race: { type: "string" },
          cluster: { type: "string" },
          module: { type: "string" },
          scope: { type: "string", description: "hull|race|cluster|module|global" },
          files: { type: "array", items: { type: "string" } },
          tags: { type: "array", items: { type: "string" } },
          meta: { type: "object" },
          step: STEP_SCHEMA,
          edges: EDGE_SCHEMA,
        },
        required: ["subject", "text"],
      },
    },
    {
      name: "shiplab_link",
      description:
        "Adds one graph edge between two existing nodes, or from a node to a concept. Use it to connect a rule or note to a step node, chain steps (next), or supersede an old node (rel='supersedes'). Args: src (node id), rel (e.g. 'part_of', 'next', 'see_also', 'supersedes'), dst (node id or concept:*; a new concept:family:leaf seeds that concept). Writes the edge only; nodes are not edited.",
      inputSchema: {
        type: "object",
        properties: {
          src: { type: "string", description: "Source node id (n_...)" },
          rel: { type: "string", description: "Edge relation, e.g. 'part_of', 'next', 'see_also', 'supersedes'" },
          dst: { type: "string", description: "Target node id (n_...) or concept:*" },
        },
        required: ["src", "rel", "dst"],
      },
    },
    {
      name: "shiplab_module_info",
      description:
        "Returns everything known about a module, hull, or cluster: rules, gotchas, lessons, decisions, notes, design states and graph-linked nodes. One call gives you how the module works, how to place it, where to place it, and what has gone wrong before. Use this before placing any module you have not placed before. The name says what you get: information about a module.",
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
        "Follows the shipbuild process step graph. Finds the step node tagged step:<slug> for the step name (e.g. 'power calculation' -> step:power-calculation) and returns the step text plus every node linked to it (rules, procedures, commands, notes, other steps). On a miss: query the hub with shiplab_query tag=shipbuild-process, then add the step node under the hub with shiplab_note kind=procedure tag step:<slug> and edges part_of -> hub id. Use it before and during a build step.",
      inputSchema: {
        type: "object",
        properties: {
          step: { type: "string", description: "A build step slug or name. E.g. 'start', 'cell layout', 'power calculation', 'module placement', 'yard check', 'conduit chain'." },
          limit: { type: "number", description: "Max results per kind (default 20)" },
        },
        required: ["step"],
      },
    },
    {
      name: "shiplab_plan",
      description:
        "Describe the current LLM plan in the live Mosan log so a watcher can follow the process live. Call it at the start and whenever the plan changes, during the work. Writes the plan at the bottom of the live log (.mosan/live/current.md; watch with tail -f; the last 3 logs are kept and the oldest is overwritten). In the plan text, reference the Mosan information you used or added: the live log IDs (q=query, nr=note read, nw=note write, rw=rule write, lw=link write, cw=check log write, sw=state write, st=status, md=mod detect, mi=module info, sc=step check, pl=plan) and the Mosan node IDs (n_...). Pass refs=[...] so the log marks the entries the plan uses. Every shiplab tool call is recorded in the live log with a typed ID.",
      inputSchema: {
        type: "object",
        properties: {
          text: { type: "string", description: "The current plan in Markdown. One step per line; name the log IDs and Mosan node IDs each step used or added." },
          refs: { type: "array", items: { type: "string" }, description: "Live log entry IDs the plan uses, e.g. ['q1','nr2','nw1']. The log marks each entry as used in this plan." },
        },
        required: ["text"],
      },
    },
  ];
  return tools;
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
function headed(next, body) {
  return textResult(`${SENTINEL} next: ${next}\n${body}`);
}

// Add inferred concept edges to a note/design-state meta before it is saved.
function attachGraphEdges(meta, rec) {
  const m = meta && typeof meta === "object" ? meta : {};
  let inferred = [];
  try { inferred = nodesDb.inferConceptEdges(rec); } catch { inferred = []; }
  if (!inferred.length) return m;
  const cur = Array.isArray(m.edges) ? m.edges.slice() : [];
  const seen = new Set(cur.map((e) => (e && e.rel) + "|" + (e && e.dst)));
  for (const e of inferred) {
    const k = e.rel + "|" + e.dst;
    if (!seen.has(k)) { seen.add(k); cur.push(e); }
  }
  return { ...m, edges: cur };
}

// Merge explicit edges and a step=<slug> link into meta.edges before save.
function resolveLinks(a, meta) {
  const m = { ...(meta && typeof meta === "object" ? meta : {}) };
  const edges = Array.isArray(m.edges) ? m.edges.slice() : [];
  if (Array.isArray(a.edges)) {
    for (const e of a.edges) {
      if (e && e.rel && e.dst) edges.push({ rel: String(e.rel), dst: String(e.dst) });
    }
  }
  if (a.step && String(a.step).trim()) {
    const st = nodesDb.findStepNode(a.step);
    if (!st) {
      const slug = nodesDb.stepSlug(a.step);
      throw new Error("unknown step '" + a.step + "': no node tagged step:" + slug + ". Query tag=shipbuild-process for the steps, or add the step node first.");
    }
    edges.push({ rel: "part_of", dst: st.id });
  }
  if (edges.length) m.edges = edges;
  return m;
}

// --- tool handlers ---------------------------------------------------------
function handleQuery(args) {
  const a = args || {};
  const hasFilter = ["id", "kind", "tag", "concept", "contains", "file", "related_to"].some((k) => a[k] !== undefined && a[k] !== null && String(a[k]).trim() !== "");
  if (!hasFilter) {
    return headed("give one filter (kind, tag, concept, contains, file, id or related_to).",
      "no filter given. Use kind, tag, concept, contains, file, id, or related_to.\n" + nodesDb.schemaText());
  }
  const res = nodesDb.queryNodes(a);
  if (!res.nodes.length) {
    const miss = nodesDb.missingFilters(a);
    const missLine = miss.length ? `\nUnknown filter value(s): ${miss.join(", ")}` : "";
    return headed("use one of the live schema values and call shiplab_query again.",
      `no matching nodes (db=${res.db})${missLine}\n${nodesDb.schemaText()}`);
  }
  const blocks = res.nodes.map((n) => {
    const head = `[${n.id} | ${n.kind} | ${n.title || ""}]` +
      (n.concept ? ` concept=${n.concept}` : "") +
      (n.tags.length ? ` tags=${n.tags.join(",")}` : "");
    const out = ((n.links && n.links.out) || []).map((e) => e.rel + "\u2192" + e.dst);
    const inc = ((n.links && n.links.in) || []).map((e) => e.rel + "\u2190" + e.src);
    const links = out.concat(inc);
    return head + (links.length ? `\nlinks: ${links.join(", ")}` : "") + "\n" + n.text;
  });
  return headed("follow the node procedure or query a related node (related_to=<id>).",
    blocks.join("\n\n") + `\n[${SENTINEL} ${res.nodes.length} node(s); db=${res.db}]`);
}

function handleStatus() {
  const st = nodesDb.stats();
  const state = store.getState("shiplab") || {};
  const audit = nodesDb.auditInfo();
  const chronicle = nodesDb.chronicleNode();
  const recent = nodesDb.recentNodes(5);
  const warnings = [];
  if (state.blocked) warnings.push("blocked: " + (typeof state.blocked === "string" ? state.blocked : JSON.stringify(state.blocked)));
  if (Array.isArray(state.open_questions)) for (const q of state.open_questions) warnings.push("open question: " + q);
  const last = audit ? `${audit.date} (${audit.days} days ago) ${audit.verdict || ""}`.trim() : "none yet";
  const chron = chronicle ? `[${chronicle.id}] ${String(chronicle.text || "").replace(/\s+/g, " ").slice(0, 240)}` : "none";
  const notes = recent.length
    ? recent.map((n) => `[${n.id} | ${n.kind}] ${String(n.text || "").replace(/\s+/g, " ").slice(0, 100)}`).join("; ")
    : "none";
  const lines = [
    `${SENTINEL} next: call shiplab_mod_detect before reading any number.`,
    `status: stardrive-ship-lab MCP`,
    `mosan_db=${st.db} nodes=${st.nodes} edges=${st.edges} tags=${st.tags}`,
    `live log: ${path.join(store.dataRoot(), "live", "current.md")} (watch: tail -f; last 3 logs kept)`,
    `route: ${ROUTE}`,
  ];
  if (state.goal) lines.push(`goal: ${state.goal}`);
  if (state.plan) lines.push(`plan: ${state.plan}`);
  const cur = currentMilestone(state);
  if (cur) lines.push(`current milestone: ${cur.id} — ${cur.title} (done_when: ${cur.done_when})`);
  else if ((state.goal || state.plan) && !(Array.isArray(state.milestones) && state.milestones.length)) lines.push(`plan hint: ${PLAN_HINT}`);
  if (state.playtest) lines.push(`playtest: achieved=${state.playtest.achieved}; goals=${Array.isArray(state.playtest.goals) ? state.playtest.goals.join("; ") : state.playtest.goals}${state.playtest.evidence ? "; evidence=" + state.playtest.evidence : ""}`);
  if (state.director) lines.push(`director: ${state.director.decision} — ${state.director.reason}`);
  lines.push(
    `state: step=${state.step || "none"}; next=${state.next || "none"}; last_result=${state.last_result || "none"}`,
    `last audit: ${last}`,
    `chronicle: ${chron}`,
    `recent notes: ${notes}`,
    `open warnings: ${warnings.length ? warnings.join("; ") : "none"}`,
    nodesDb.schemaText()
  );
  return textResult(lines.join("\n"));
}

// Parse the Mod: block of a Globals.yaml file.
function parseGlobalsMod(text) {
  const out = { name: null, useVanillaShips: null, useVanillaTechs: null, raw: "" };
  const lines = String(text || "").split(/\r?\n/);
  const block = [];
  let modIndent = -1;
  for (const ln of lines) {
    if (modIndent < 0) {
      if (/^\s*Mod:\s*(#.*)?$/.test(ln)) {
        modIndent = (ln.match(/^\s*/) || [""])[0].length;
        block.push(ln);
      }
      continue;
    }
    if (ln.trim() === "") { if (block.length > 1) break; continue; }
    const indent = (ln.match(/^\s*/) || [""])[0].length;
    if (indent <= modIndent) break;
    block.push(ln);
    if (block.length >= 20) break;
  }
  out.raw = block.join("\n");
  const grab = (key) => {
    const m = new RegExp("^\\s+" + key + ":\\s*(.*)$", "m").exec(out.raw);
    if (!m) return null;
    return m[1].replace(/\s+#.*$/, "").trim().replace(/^["']|["']$/g, "");
  };
  out.name = grab("Name");
  out.useVanillaShips = grab("UseVanillaShips");
  out.useVanillaTechs = grab("UseVanillaTechs");
  return out;
}

function handleModDetect(args) {
  const a = args || {};
  const gameDir = String(a.game_dir || process.env.SHIPLAB_GAME_DIR || DEFAULT_GAME_DIR);
  const raw = [];
  const warnings = [];
  let folders = [];
  const modsDir = path.join(gameDir, "Mods");
  try {
    folders = fs.readdirSync(modsDir, { withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => e.name).sort();
    raw.push("ls " + modsDir + ": " + (folders.length ? folders.join(", ") : "(empty)"));
  } catch (e) {
    raw.push("ERROR list " + modsDir + ": " + e.message);
    warnings.push("Mods dir not readable: " + e.message);
  }
  const mods = [];
  for (const folder of folders) {
    const gpath = path.join(modsDir, folder, "Globals.yaml");
    raw.push("-- " + folder);
    try {
      const mod = parseGlobalsMod(fs.readFileSync(gpath, "utf8"));
      mod.folder = folder;
      if (mod.raw) raw.push(mod.raw);
      else raw.push("(no Mod: block in " + gpath + ")");
      mods.push(mod);
    } catch (e) {
      raw.push("ERROR read " + gpath + ": " + e.message);
      mods.push({ folder, name: null, useVanillaShips: null, useVanillaTechs: null, raw: "", error: e.message });
    }
  }
  let activeRaw = "";
  const cfg = path.join(os.homedir(), ".config", "StarDrive", "StarDrive.user.config");
  try {
    const text = fs.readFileSync(cfg, "utf8");
    const m = /^\s*ActiveMod\s*[:=]\s*(.*)$/im.exec(text);
    activeRaw = m ? m[1].replace(/\s+#.*$/, "").trim() : "";
    raw.push("ActiveMod: " + (activeRaw || "(empty)"));
  } catch (e) {
    raw.push("ActiveMod: (no config " + cfg + ": " + e.message + ")");
  }
  let activeFolder = activeRaw.replace(/^Mods[\\/]/i, "").replace(/[\\/]+$/, "").trim();
  if (!activeFolder || activeFolder.toLowerCase() === "examplemod") activeFolder = "";
  let activeMod = null;
  if (activeFolder) {
    activeMod = mods.find((m) => m.folder.toLowerCase() === activeFolder.toLowerCase()) || null;
    if (!activeMod) warnings.push("ActiveMod names a folder that is not in Mods: " + activeFolder);
  }
  const chosen = activeMod || { folder: null, name: null, useVanillaShips: null, useVanillaTechs: null };
  const isVanilla = !activeFolder;
  const show = (v) => (v == null ? "(n/a)" : v);
  const lines = [
    `${SENTINEL} next: call shiplab_query kind=rule.`,
    `game dir: ${gameDir}`,
    `Mods folders: ${folders.length ? folders.join(", ") : "(none)"}`,
    `mod: ${isVanilla ? "vanilla" : (chosen.name || activeFolder)}` + (activeFolder ? ` (folder ${activeFolder})` : ""),
    `mod name: ${chosen.name || "(none)"}`,
    `UseVanillaShips: ${show(chosen.useVanillaShips)}`,
    `UseVanillaTechs: ${show(chosen.useVanillaTechs)}`,
    `ActiveMod: ${activeRaw || "(empty)"}`,
    `warning: ${warnings.length ? warnings.join("; ") : "none"}`,
    "mods:",
    ...mods.map((m) => `  ${m.folder}: Name=${m.name == null ? "(none)" : m.name} UseVanillaShips=${m.useVanillaShips == null ? "(none)" : m.useVanillaShips} UseVanillaTechs=${m.useVanillaTechs == null ? "(none)" : m.useVanillaTechs}`),
    "raw output:",
    ...raw,
  ];
  return textResult(lines.join("\n"));
}

const PLAN_HINT = "Plan mode: a goal or plan is set but state has no milestones. Write plan and milestones (id, title, done_when, status: open|active|done|dropped) in shiplab_state before the next work step.";
const MILESTONE_STATUSES = ["open", "active", "done", "dropped"];
function normalizeMilestones(v) {
  if (!Array.isArray(v)) return { error: "milestones must be an array of {id, title, done_when, status}" };
  const out = [];
  const seen = new Set();
  let active = 0;
  for (let i = 0; i < v.length; i++) {
    const m = v[i];
    if (!m || typeof m !== "object" || Array.isArray(m)) return { error: "milestone " + (i + 1) + " must be an object {id, title, done_when, status}" };
    const id = String(m.id == null ? "" : m.id).trim() || ("m" + (i + 1));
    const title = String(m.title == null ? "" : m.title).trim();
    const doneWhen = String(m.done_when == null ? "" : m.done_when).trim();
    const status = String(m.status == null ? "" : m.status).trim().toLowerCase() || "open";
    if (!title) return { error: "milestone " + id + " needs a title" };
    if (!doneWhen) return { error: "milestone " + id + " needs done_when: the proof or check that shows it is done" };
    if (!MILESTONE_STATUSES.includes(status)) return { error: "milestone " + id + " status must be one of open, active, done, dropped" };
    if (seen.has(id)) return { error: "duplicate milestone id: " + id };
    seen.add(id);
    if (status === "active") active++;
    out.push({ id, title, done_when: doneWhen, status });
  }
  if (active > 1) return { error: "only one milestone can be active" };
  return { milestones: out };
}
function currentMilestone(state) {
  const list = state && Array.isArray(state.milestones) ? state.milestones : [];
  return list.find((m) => m.status === "active") || list.find((m) => m.status === "open") || null;
}

// Role calls (v0.24.0): playtester and director calls in state.
function normalizePlaytest(v) {
  if (!v || typeof v !== "object" || Array.isArray(v)) return { error: "playtest must be an object {goals, achieved, evidence}" };
  let goals = v.goals;
  if (typeof goals === "string") goals = [goals];
  if (!Array.isArray(goals)) return { error: "playtest needs goals: a string or a non-empty array of strings" };
  const cleanGoals = goals.map((g) => String(g == null ? "" : g).trim()).filter(Boolean);
  if (!cleanGoals.length) return { error: "playtest needs goals: a string or a non-empty array of strings" };
  let achieved = v.achieved;
  if (achieved === "true") achieved = true; else if (achieved === "false") achieved = false;
  if (typeof achieved !== "boolean") return { error: "playtest needs achieved: true or false" };
  const evidence = v.evidence == null ? "" : String(v.evidence).trim();
  return { playtest: { goals: cleanGoals, achieved, evidence } };
}
function normalizeDirector(v) {
  if (!v || typeof v !== "object" || Array.isArray(v)) return { error: "director must be an object {decision: advance|hold, reason}" };
  const decision = String(v.decision == null ? "" : v.decision).trim().toLowerCase();
  if (decision !== "advance" && decision !== "hold") return { error: "director decision must be advance or hold" };
  const reason = String(v.reason == null ? "" : v.reason).trim();
  if (!reason) return { error: "director needs a reason" };
  return { director: { decision, reason } };
}
function advanceMilestones(milestones) {
  const out = milestones.map((m) => ({ ...m }));
  const cur = out.find((m) => m.status === "active") || out.find((m) => m.status === "open");
  if (!cur) return out;
  cur.status = "done";
  const next = out.find((m) => m.status === "open");
  if (next) next.status = "active";
  return out;
}

// Plan mode: plan + milestones with done_when proof, current milestone in status: (mosan: p_mxzyjnso_7deb15).
function handleState(args) {
  const a = args || {};
  const patch = {};
  const oldState = store.getState("shiplab") || {};
  if (a.step) patch.step = String(a.step);
  if (a.next) patch.next = String(a.next);
  if (a.last_result) patch.last_result = String(a.last_result);
  if (Array.isArray(a.active_files)) patch.active_files = a.active_files.map(String);
  if (Array.isArray(a.invariants)) patch.invariants = a.invariants.map(String);
  if (Array.isArray(a.open_questions)) patch.open_questions = a.open_questions.map(String);
  if (a.goal) patch.goal = String(a.goal);
  if (a.plan !== undefined) patch.plan = String(a.plan);
  if (a.milestones !== undefined) {
    const nm = normalizeMilestones(a.milestones);
    if (nm.error) throw new Error(nm.error);
    patch.milestones = nm.milestones;
  }
  if (a.playtest !== undefined) {
    const np = normalizePlaytest(a.playtest);
    if (np.error) throw new Error(np.error);
    patch.playtest = np.playtest;
  }
  if (a.director !== undefined) {
    const nd = normalizeDirector(a.director);
    if (nd.error) throw new Error(nd.error);
    patch.director = nd.director;
    const pt = patch.playtest || oldState.playtest;
    if (!pt || typeof pt !== "object" || Array.isArray(pt)) throw new Error("director call needs a playtest call first: set playtest {goals, achieved, evidence}");
    if (patch.director.decision === "advance") {
      if (pt.achieved !== true) throw new Error("director cannot advance when playtest.achieved is false; use decision hold");
      if (patch.milestones !== undefined) {
        const prevCur = currentMilestone(oldState);
        if (prevCur) {
          const hit = patch.milestones.find((m) => m.id === prevCur.id);
          if (hit && (hit.status === "open" || hit.status === "active")) throw new Error("director advance needs the current milestone " + prevCur.id + " marked done or dropped (or omit milestones so the server advances it)");
        }
      } else if (Array.isArray(oldState.milestones) && oldState.milestones.length) {
        const nm = normalizeMilestones(advanceMilestones(oldState.milestones));
        if (nm.error) throw new Error(nm.error);
        patch.milestones = nm.milestones;
      }
    }
  }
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
    const tags = ["design-state", `design:${a.design}`];
    if (a.hull) tags.push(`hull:${a.hull}`);
    if (a.race) tags.push(`race:${a.race}`);
    if (a.cluster) tags.push(`cluster:${a.cluster}`);
    const node = {
      kind: "design-state",
      text: JSON.stringify(patch),
      tags,
      meta: { ...meta, design: String(a.design), ...patch },
    };
    node.meta = attachGraphEdges(node.meta, node);
    const rec = store.appendGenericNode("shiplab", node);
    return headed("call shiplab_query id=<id> to read the saved design state.",
      `design state saved: ${rec.id} (design=${a.design})\n${JSON.stringify(patch, null, 2)}`);
  }

  const cur = store.patchState("shiplab", patch);
  return headed("call shiplab_status to see the saved state.",
    "state updated.\n" + JSON.stringify(cur, null, 2));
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
  const meta = resolveLinks(a, { ...note.meta });
  if (a.hull) meta.hull = String(a.hull);
  if (a.race) meta.race = String(a.race);
  if (a.cluster) meta.cluster = String(a.cluster);
  if (a.module) meta.module = String(a.module);
  if (a.scope) meta.scope = String(a.scope);
  note.meta = attachGraphEdges(meta, { text: note.text, tags: note.tags, meta });
  const rec = store.appendNote("shiplab", note);
  return headed("call shiplab_query id=" + rec.id + " to read the saved node.",
    `note saved: ${rec.id}\n${rec.text}`);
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
  note.meta = resolveLinks(a, note.meta);
  note.meta = attachGraphEdges(note.meta, note);
  const rec = store.appendNote("shiplab", note);
  return headed("call shiplab_query id=" + rec.id + " to read the saved check log.",
    `check log saved: ${rec.id}\n${rec.text}`);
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
  const linked = resolveLinks(a, meta);
  const note = {
    kind: "rule",
    text: String(a.text || ""),
    files: Array.isArray(a.files) ? a.files.map(String) : [],
    tags: [...new Set(tags)],
    meta: linked,
  };
  note.meta = attachGraphEdges(linked, { text: note.text, tags: note.tags, meta: linked });
  const rec = store.appendNote("shiplab", note);
  return headed("call shiplab_query id=" + rec.id + " to read the saved rule.",
    `rule saved: ${rec.id} (subject=${subject})\n${rec.text}`);
}

// Decisions have their own bucket so shiplab_module_info shows the build-decision history (mosan: p_mxuaab8y_d8f395).
function bucketOf(n) {
  return Object.prototype.hasOwnProperty.call({ rule: 1, gotcha: 1, lesson: 1, decision: 1, note: 1, "design-state": 1 }, n.kind) ? n.kind : "note";
}
function compact(n) { return String(n.text || "").replace(/\s+/g, " ").slice(0, 400); }

function handleModuleInfo(args) {
  const a = args || {};
  const subject = String(a.subject || "").trim();
  const lim = Math.min(Math.max(parseInt(a.limit || 20, 10) || 20, 1), 50);
  const terms = [...new Set([subject, a.module, a.hull, a.race, a.cluster].filter(Boolean).map((x) => String(x).trim()).filter(Boolean))];
  const seen = new Set();
  const buckets = { rule: [], gotcha: [], lesson: [], decision: [], note: [], "design-state": [] };
  const addNode = (bucket, n) => { if (seen.has(n.id)) return; seen.add(n.id); buckets[bucket].push(n); };
  for (const term of terms) {
    for (const tag of [`subject:${term}`, `module:${term}`, `hull:${term}`, `race:${term}`, `cluster:${term}`]) {
      for (const n of nodesDb.queryNodes({ tag, limit: lim }).nodes) addNode(bucketOf(n), n);
    }
    for (const kind of ["rule", "gotcha", "lesson", "decision", "note", "design-state"]) {
      for (const n of nodesDb.queryNodes({ kind, contains: term, limit: lim }).nodes) addNode(kind, n);
    }
  }
  const sections = [];
  const pushList = (label, arr) => {
    if (!arr.length) return;
    sections.push(label + " (" + arr.length + "):");
    for (const n of arr) sections.push("  [" + n.id + "] " + compact(n));
  };
  pushList("RULES", buckets.rule);
  pushList("DECISIONS", buckets.decision);
  pushList("GOTCHAS", buckets.gotcha);
  pushList("LESSONS", buckets.lesson);
  pushList("NOTES", buckets.note);
  pushList("DESIGN STATES", buckets["design-state"]);

  try {
    const targets = nodesDb.conceptsForSubject(subject, { hull: a.hull, race: a.race, module: a.module });
    const linked = [];
    const seen2 = new Set();
    for (const t of targets) {
      const res = nodesDb.relatedNodes({ to: t, depth: 1, limit: lim });
      for (const n of res.nodes) {
        if (seen2.has(n.id)) continue;
        seen2.add(n.id);
        linked.push({ concept: t, node: n });
      }
    }
    if (linked.length) {
      sections.push("GRAPH (" + linked.length + " nodes linked to " + targets.join(", ") + "):");
      for (const l of linked.slice(0, lim)) {
        const first = String(l.node.text || "").split("\n").find((x) => x.trim() && x.indexOf("#") !== 0) || l.node.text || "";
        sections.push("  [" + l.node.id + "] " + l.node.kind + " (" + l.concept + "): " + first.trim().slice(0, 180));
      }
    }
  } catch { /* graph unavailable */ }

  if (!sections.length) {
    sections.push("No information found for: " + subject);
    sections.push("This means no previous build recorded rules or gotchas for this subject.");
    sections.push("If you discover a constraint during this build, save it with shiplab_rule.");
  }
  return headed("query a linked node with shiplab_query id=<id>, or save a rule with shiplab_rule.",
    `module info: ${subject}\n\n` + sections.join("\n"));
}

// Graph-first: a step is a node tagged step:<slug>; its knowledge is linked by edges.
function handleStepCheck(args) {
  const a = args || {};
  const step = String(a.step || "").trim();
  const lim = Math.min(Math.max(parseInt(a.limit || 20, 10) || 20, 1), 50);
  if (!step) {
    return headed("pass step=<slug or name>.",
      "step check: (no step given)\n\nMISSING: pass a step slug or name, e.g. step='power calculation'.");
  }
  const stepNode = nodesDb.findStepNode(step);
  if (!stepNode) {
    const slug = nodesDb.stepSlug(step);
    return headed("add the step node under the shipbuild hub, or query the schema.",
      "step check: " + step + "\n\nMISSING: no step node tagged step:" + slug + ".\n" +
      "Hub: shiplab_query tag=shipbuild-process.\n" +
      "Add the step: shiplab_note kind=procedure tags=['shipbuild','step:" + slug + "'] text=... edges=[{rel:'part_of',dst:'<hub id>'},{rel:'next',dst:'<next step id>'},{rel:'is_a',dst:'concept:process:shipbuild'}].\n" +
      "Link a fact to an existing step with shiplab_note/shiplab_rule step='" + slug + "'.");
  }
  const rel = nodesDb.relatedNodes({ to: stepNode.id, depth: 1, limit: 50 });
  const linked = rel.nodes.filter((n) => n.id !== stepNode.id);
  const order = ["procedure", "rule", "gotcha", "lesson", "decision", "query", "command", "note", "design-state"];
  const groups = new Map();
  for (const n of linked) {
    const key = order.includes(n.kind) ? n.kind : "other";
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(n);
  }
  const sections = [];
  sections.push("step [" + stepNode.id + " | " + stepNode.kind + "]" + (stepNode.title ? " " + stepNode.title : ""));
  sections.push(stepNode.text);
  sections.push("");
  for (const k of [...order, "other"]) {
    const arr = groups.get(k);
    if (!arr || !arr.length) continue;
    sections.push(k.toUpperCase() + " (" + arr.length + "):");
    for (const n of arr.slice(0, lim)) sections.push("  [" + n.id + "] " + compact(n));
  }
  sections.push("");
  sections.push("FOUND: step node " + stepNode.id + " with " + linked.length + " linked node(s).");
  return headed("read a linked node with shiplab_query id=<id>, or save a new fact with step='" + nodesDb.stepSlug(step) + "'.",
    `step check: ${step}\n\n` + sections.join("\n"));
}

// Write the current LLM plan at the bottom of the live log.
function handlePlan(args) {
  const a = args || {};
  const text = String(a.text || "").trim();
  if (!text) {
    if (live) live.record("shiplab_plan", a, "", "text is required");
    return headed("pass text=<current plan>.", "plan not saved: text is required.");
  }
  if (!live) {
    return headed("call shiplab_plan from the running server.", "plan not saved: live log is not active in this process.");
  }
  const res = live.setPlan({ text, refs: a.refs });
  const lines = [`plan saved: ${res.id} (written at the bottom of the live log)`];
  if (res.refs.length) lines.push("refs: " + res.refs.join(", "));
  if (res.unknown.length) lines.push("unknown refs (not in the live log yet): " + res.unknown.join(", "));
  lines.push("live log: " + live.file);
  return headed("continue the work; call shiplab_plan again when the plan changes.", lines.join("\n"));
}

// Add one edge between existing nodes, or to a concept.
function handleLink(args) {
  const a = args || {};
  const src = String(a.src || "").trim();
  const rel = String(a.rel || "").trim();
  const dst = String(a.dst || "").trim();
  if (!src || !rel || !dst) throw new Error("shiplab_link needs src, rel and dst");
  if (!nodesDb.queryNodes({ id: src, limit: 1 }).nodes.length) {
    throw new Error("shiplab_link: unknown src node " + src);
  }
  if (!dst.startsWith("concept:") && !dst.startsWith("file:")) {
    if (!nodesDb.queryNodes({ id: dst, limit: 1 }).nodes.length) {
      throw new Error("shiplab_link: unknown dst node " + dst + " (use a node id or concept:*)");
    }
  }
  const res = store.addEdge("shiplab", src, rel, dst);
  return headed("call shiplab_query id=" + src + " to see the link.",
    "edge " + (res.created ? "saved" : "exists") + ": " + src + " " + rel + " " + dst);
}

// --- resources (listed fresh each time) ------------------------------------
function listResources() {
  return [
    {
      uri: "shiplab://schema",
      name: "Ship-lab node schema (live)",
      description: "Live kinds, tags, concepts and files from the ship-lab Mosan DB",
      mimeType: "text/plain",
    },
    {
      uri: "shiplab://route",
      name: "Ship-lab start route",
      description: "Server instructions: sentinel, route, reload rule and node rule",
      mimeType: "text/plain",
    },
  ];
}

function readResource(uri) {
  if (uri === "shiplab://schema") {
    return { contents: [{ uri, mimeType: "text/plain", text: nodesDb.schemaText() }] };
  }
  if (uri === "shiplab://route") {
    return { contents: [{ uri, mimeType: "text/plain", text: INSTRUCTIONS }] };
  }
  throw new Error(`no such resource: ${uri}`);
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
      instructions: INSTRUCTIONS,
    }) : undefined;
  }
  if (method === "notifications/initialized") return undefined;
  if (method === "notifications/cancelled") return undefined;

  if (method === "ping") return hasId ? reply(id, {}) : undefined;

  if (method === "tools/list") return hasId ? reply(id, { tools: buildTools() }) : undefined;

  if (method === "tools/call") {
    const name = params && params.name;
    const args = (params && params.arguments) || {};
    let result = null;
    try {
      if (name === "shiplab_status") result = handleStatus();
      else if (name === "shiplab_mod_detect") result = handleModDetect(args);
      else if (name === "shiplab_query") result = handleQuery(args);
      else if (name === "shiplab_state") result = handleState(args);
      else if (name === "shiplab_note") result = handleNote(args);
      else if (name === "shiplab_check_log") result = handleCheckLog(args);
      else if (name === "shiplab_rule") result = handleRule(args);
      else if (name === "shiplab_link") result = handleLink(args);
      else if (name === "shiplab_module_info") result = handleModuleInfo(args);
      else if (name === "shiplab_step_check") result = handleStepCheck(args);
      else if (name === "shiplab_plan") result = handlePlan(args); // records its own entry
      else {
        if (live) live.record(name, args, "", "unknown tool: " + name);
        return hasId ? replyError(id, -32602, `unknown tool: ${name}`) : undefined;
      }
      if (live && name !== "shiplab_plan") {
        const t = result && result.content && result.content[0] ? result.content[0].text : "";
        live.record(name, args, t, null);
      }
      return hasId ? reply(id, result) : undefined;
    } catch (e) {
      log("tool error", name, e.message);
      if (live && name !== "shiplab_plan") live.record(name, args, "", e.message);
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
  try {
    live = liveLog.createLiveLog({
      dir: path.join(store.dataRoot(), "live"),
      server: `${SERVER_INFO.name} ${SERVER_INFO.version}`,
      db: store.dbPath(),
    });
    log(`live log: ${live.file}`);
  } catch (e) {
    log("live log disabled:", e.message);
    live = null;
  }
  log(`starting; sentinel=${SENTINEL}`);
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
module.exports = {
  handle, TOOLS, buildTools, listResources, readResource, INSTRUCTIONS, SENTINEL,
  handleQuery, handleModuleInfo, handleStatus, handleModDetect, handleStepCheck,
  handleState, handleNote, handleCheckLog, handleRule, handleLink, handlePlan,
};
