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

const PROTOCOL_VERSION = "2024-11-05";
const SERVER_INFO = { name: "stardrive-ship-lab", version: "0.1.0" };
const ROOT = skillRoot();

const TOOLS = [
  {
    name: "shiplab_search",
    description:
      "Search the ship-lab skill catalog (SKILL.md + references/). Returns matching files with title/kind/topic/mechanism/triggers — call before building or placing armour. Metadata only; use shiplab_read for bodies.",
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
      "Read a ship-lab file live from disk. path is relative to the skill root, e.g. 'references/movement/m4-damage-map.md'. Optional offset/limit (1-based lines) for large files like BOMBER-SCENARIOS.md.",
    inputSchema: {
      type: "object",
      properties: {
        path: { type: "string" },
        offset: { type: "number", description: "1-based start line" },
        limit: { type: "number", description: "Max lines to return" },
      },
      required: ["path"],
    },
  },
  {
    name: "shiplab_status",
    description:
      "Sentinel + catalog hash + file count. If the sentinel SHIPLAB-MCP-v1 is missing from your context window, you have been compacted — reload the skill and re-read this tool's guidance.",
    inputSchema: { type: "object", properties: {} },
  },
];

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

function handleRead(args) {
  const abs = safeResolve(args.path);
  if (!abs) return textResult("ERROR: path must be relative to the skill root and stay inside it.");
  if (!fs.existsSync(abs) || !fs.statSync(abs).isFile()) {
    return textResult(`ERROR: no such file in skill root: ${args.path} (try shiplab_search first)`);
  }
  const text = fs.readFileSync(abs, "utf8");
  const all = text.split("\n");
  const offset = Math.max(parseInt(args.offset || 1, 10) || 1, 1);
  const limit = args.limit ? Math.max(parseInt(args.limit, 10) || 0, 0) : 0;
  const slice = limit > 0 ? all.slice(offset - 1, offset - 1 + limit) : all.slice(offset - 1);
  const windowNote = limit > 0
    ? `\n[${SENTINEL} lines ${offset}-${offset - 1 + slice.length} of ${all.length}]`
    : "";
  return textResult(slice.join("\n") + windowNote);
}

function handleStatus() {
  const catalog = buildCatalog(ROOT);
  return textResult(
    `${SENTINEL} stardrive-ship-lab MCP\n` +
    `catalog_hash=${catalog.hash} files=${catalog.count}\n` +
    `root=${ROOT}\n` +
    `Reload rule: if ${SENTINEL} is absent from your context, reload the llm-ship-construction skill, then call shiplab_status again.`);
}

// --- resources (listed fresh each time) ------------------------------------
function listResources() {
  const catalog = buildCatalog(ROOT);
  return catalog.entries
    .filter((e) => /\.md$/i.test(e.path))
    .map((e) => ({
      uri: `shiplab://${e.path}`,
      name: e.title || e.path,
      description: [e.kind, e.mechanism, e.topic].filter(Boolean).join(" · "),
      mimeType: "text/markdown",
    }));
}

function readResource(uri) {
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

  if (method === "tools/list") return hasId ? reply(id, { tools: TOOLS }) : undefined;

  if (method === "tools/call") {
    const name = params && params.name;
    const args = (params && params.arguments) || {};
    try {
      if (name === "shiplab_search") return hasId ? reply(id, handleSearch(args)) : undefined;
      if (name === "shiplab_read") return hasId ? reply(id, handleRead(args)) : undefined;
      if (name === "shiplab_status") return hasId ? reply(id, handleStatus()) : undefined;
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
module.exports = { handle, TOOLS, listResources };
