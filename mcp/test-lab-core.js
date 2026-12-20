#!/usr/bin/env node
// test-lab-core.js — lab-core rules in the ship-lab Mosan DB + MCP server details.
// Reads the live DB only. No skill files are read or written.
"use strict";
const assert = require("assert");
const nodesDb = require("./shiplab-nodes");
const server = require("./server");

function ok(cond, msg) { assert.ok(cond, msg); console.log("ok " + msg); }
const SENTINEL = "SHIPLAB-MCP-v1";

// --- DB and live schema ---
const st = nodesDb.stats();
ok(st.exists && st.nodes > 0 && st.edges > 0 && st.tags > 0, "Mosan DB exists with nodes, edges, tags");
const sc = nodesDb.schema();
for (const k of ["rule", "note", "resource-file-graph", "skill-map", "command", "query", "table-row", "procedure", "design-state", "stance", "goal", "progress-row"]) {
  ok(sc.kinds.includes(k), "schema kind: " + k);
}
ok(sc.tags.length > 0 && sc.concepts.length > 0 && sc.files.length > 0, "schema has tags, concepts and files");
ok(sc.concepts.includes("concept:process:shipbuild"), "schema concept: concept:process:shipbuild");
ok(sc.tags.includes("shipbuild-process"), "schema tag: shipbuild-process");

// --- SKILL.md file node and unit nodes ---
const f = nodesDb.findFileNode(["SKILL.md"]);
ok(f && f.fileNode.kind === "resource-file-graph", "SKILL.md file node exists");
const meta = f.body.meta || {};
ok(meta.path === "SKILL.md" && typeof meta.sha256 === "string" && meta.sha256.length === 64, "SKILL.md file node carries path and sha256");
ok(meta.archived === true && typeof meta.title === "string" && meta.title.length > 0, "SKILL.md file node is archived with a title");
ok(meta.coveragePct >= 95, "SKILL.md coverage >= 95% (got " + meta.coveragePct + "%)");
const kids = nodesDb.fileNodeChildren(f.fileNode.id, f.body);
ok(kids.length === 469, "SKILL.md has 469 unit nodes");
ok(kids.length === (meta.nodes || []).length, "SKILL.md declared unit count matches children");
const counts = {};
for (const k of kids) counts[k.kind] = (counts[k.kind] || 0) + 1;
ok(counts["skill-map"] === 50, "50 heading map nodes");
ok(counts["table-intro"] === 23, "23 table intro nodes");
ok(counts["table-row"] === 97, "97 table rows");
ok(counts["command"] === 20, "20 command nodes");
ok(counts["query"] === 12, "12 query nodes");
ok(counts["goal"] === 6, "6 goal nodes");
ok(counts["progress-row"] === 8, "8 progress rows");
ok(counts["stance"] === 23, "23 stance nodes");
ok(counts["procedure"] === 25 && counts["rule"] === 41, "25 procedure nodes and 41 rule nodes");
ok(kids.every((k) => k.meta && typeof k.meta.textSha256 === "string" && k.meta.textSha256.length === 64 && Array.isArray(k.meta.span) && k.meta.span.length === 2), "every SKILL unit has a text hash and span");
ok(kids.filter((k) => k.kind === "skill-map").every((k) => String((k.meta && k.meta.heading) || k.title || "").trim().length > 0), "every heading map node has a heading");
ok(nodesDb.queryNodes({ kind: "resource-section", limit: 50 }).total === 0, "no resource-section nodes remain");

// --- lab-core anchors kept as nodes (routing, reload, attempt index, chronicle) ---
const allText = kids.map((k) => k.text).join("\n");
for (const needle of [
  "SENTINEL: SHIPLAB-MCP-v1",
  "Reload on compaction",
  "T0: this file",
  "T1: the one section the brief names",
  "T2: a whole large file or register",
  "Append the attempt to the index and the run ledger",
  "Refresh the chronicle if a standing lesson changed",
  "GHOST — unverified in this content",
  "references/meta/attempt-index.md",
  "references/meta/lockbox.md",
  "runs/<date>-<slug>.ledger.md",
]) {
  ok(allText.includes(needle), "SKILL node text keeps: " + needle.slice(0, 46));
}

// --- fleet-design file node ---
const fleetLabel = "skills/fleet-design/SKILL.md";
const fleet = nodesDb.findFileNode([fleetLabel]);
ok(fleet && fleet.body.meta.path === fleetLabel && (fleet.body.meta.coveragePct || 0) >= 95, "fleet-design file node exists with portable label and coverage >= 95%");
ok(fleet && fleet.body.meta.archived === true && typeof fleet.body.meta.title === "string" && fleet.body.meta.title.length > 0, "fleet-design file node is archived with a title");
const fkids = nodesDb.fileNodeChildren(fleet.fileNode.id, fleet.body);
ok(fkids.length === 556 && fkids.filter((k) => k.kind === "skill-map").length === 23, "fleet-design has 556 units and 23 heading maps");

// --- graph queries ---
ok(nodesDb.queryNodes({ concept: "concept:mod:stsa", limit: 50 }).nodes.length > 0, "concept:mod:stsa returns nodes");
ok(nodesDb.queryNodes({ kind: "rule", limit: 50 }).nodes.length > 0, "rule query returns nodes");

// --- MCP details are the entry point and the rules ---
const tools = server.buildTools();
const names = tools.map((t) => t.name).sort();
const want = ["shiplab_check_log", "shiplab_link", "shiplab_mod_detect", "shiplab_module_info", "shiplab_note", "shiplab_plan", "shiplab_query", "shiplab_rule", "shiplab_state", "shiplab_status", "shiplab_step_check"];
ok(JSON.stringify(names) === JSON.stringify(want), "exactly 11 tools, no shiplab_search or shiplab_read");
ok(tools.every((t) => t.description && t.description.length > 20), "every tool has a description");
ok(["shiplab_note", "shiplab_rule", "shiplab_check_log", "shiplab_state"].every((n) => /one idea/i.test(tools.find((t) => t.name === n).description)), "node creation tools carry the node rule");
const statusTool = tools.find((t) => t.name === "shiplab_status");
ok(statusTool.description.includes(SENTINEL), "shiplab_status description pins the sentinel");
const qTool = tools.find((t) => t.name === "shiplab_query");
ok(qTool.description.includes("Live schema:") && qTool.description.includes("knob"), "shiplab_query description carries the live schema");
ok(server.INSTRUCTIONS.includes(SENTINEL), "initialize instructions carry the sentinel");
ok(server.INSTRUCTIONS.includes("shiplab_status") && server.INSTRUCTIONS.includes("shiplab_mod_detect") && server.INSTRUCTIONS.includes("shiplab_query"), "initialize instructions carry the route tools");
ok(server.INSTRUCTIONS.includes("shipbuild-process"), "initialize instructions point at the shipbuild hub node");
ok(/Reload rule/i.test(server.INSTRUCTIONS) && /compacted/i.test(server.INSTRUCTIONS), "initialize instructions carry the reload rule");
ok(/one idea/i.test(server.INSTRUCTIONS), "initialize instructions carry the node rule");
ok(/one idea/i.test(server.handleStatus().content[0].text), "shiplab_status route repeats the node rule");
ok(/during the work/i.test(server.handleStatus().content[0].text), "shiplab_status route says to save nodes during the work");
ok(/wing it/i.test(server.handleStatus().content[0].text) && /wip/i.test(server.handleStatus().content[0].text), "shiplab_status route carries search-first and wing-it wip rule");
ok(/wing it/i.test(tools.find((t) => t.name === "shiplab_note").description) && /wip/i.test(tools.find((t) => t.name === "shiplab_note").description), "shiplab_note carries the wing-it wip rule");
const planTool = tools.find((t) => t.name === "shiplab_plan");
ok(planTool.description.includes("live Mosan log") && planTool.description.includes("q=query") && planTool.description.includes("last 3 logs"), "shiplab_plan describes the live log, IDs and 3-log keep");
ok(server.INSTRUCTIONS.includes("shiplab_plan") && server.INSTRUCTIONS.includes("live log"), "initialize instructions carry shiplab_plan and the live log");

const uris = server.listResources().map((r) => r.uri).sort();
ok(JSON.stringify(uris) === JSON.stringify(["shiplab://route", "shiplab://schema"]), "resources are shiplab://route and shiplab://schema only");
const routeText = server.readResource("shiplab://route").contents[0].text;
ok(routeText.includes(SENTINEL) && routeText.includes("shiplab_mod_detect"), "shiplab://route returns the route");
ok(routeText.includes("shipbuild-process"), "shiplab://route names the shipbuild hub node");
const schemaText = server.readResource("shiplab://schema").contents[0].text;
ok(schemaText.includes("kinds:") && schemaText.includes("knob"), "shiplab://schema returns the live schema");

// --- server handlers (read-only) ---
const statusText = server.handleStatus().content[0].text;
ok(statusText.startsWith(SENTINEL), "status response starts with the sentinel");
ok(statusText.includes("live log:") && statusText.includes("current.md"), "status names the live log path");
ok(/nodes=\d+ edges=\d+ tags=\d+/.test(statusText), "status reports DB counts");
ok(/last audit/i.test(statusText) && statusText.includes("schema (live"), "status returns the last audit line and the live schema");
const qtext = server.handleQuery({ kind: "rule", limit: 3 }).content[0].text;
ok(qtext.startsWith(SENTINEL) && qtext.includes("node(s)"), "query response starts with the sentinel and returns nodes");
ok(server.handleQuery({}).content[0].text.includes("schema (live"), "no-filter query returns the live schema");
const missText = server.handleQuery({ kind: "no_such_kind" }).content[0].text;
ok(missText.includes("Unknown filter value(s): kind=no_such_kind") && missText.includes("schema (live"), "no-match query names the bad filter and returns the schema");
const hubText = server.handleQuery({ tag: "shipbuild-process", limit: 5 }).content[0].text;
ok(hubText.includes("Shipbuild process") && hubText.includes("concept:process:shipbuild"), "query tag=shipbuild-process returns the hub node");
const stepText = server.handleStepCheck({ step: "power calculation" }).content[0].text;
ok(stepText.includes("FOUND:") && stepText.includes("n_mxq2r9nf_b1cbc6"), "step_check follows the step graph and returns the power budget rule");

console.log("\nALL PASS (469 SKILL units, " + fkids.length + " fleet-design units)");
