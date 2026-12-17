#!/usr/bin/env node
// test-client.js — black-box smoke test of server.js over stdio.
// It spawns the server as a real child process, speaks MCP JSON-RPC over pipes,
// and proves the key property: editing a resource file is visible WITHOUT
// restarting the server. Exit 0 = pass, 1 = fail.

const { spawn } = require("child_process");
const path = require("path");
const fs = require("fs");
const os = require("os");
const readline = require("readline");

// Seed a temp ship-lab database so node tests never touch the real one.
const tmpRoot = fs.mkdtempSync(path.join(os.tmpdir(), "shiplab-mosan-test-"));
process.env.MOSAN_ROOT = tmpRoot;
const store = require("./mosan/store.js");
store.ensureProject("shiplab");
const knob = store.appendGenericNode("shiplab", {
  kind: "knob",
  text: "Knob: warp-end-clearance. Unit: cells. Range: 0-6. Default: 2.",
  tags: ["knob"],
  meta: { title: "Knob warp-end-clearance", concept: "concept:knob:warp-end-clearance", knob: { unit: "cells", min: 0, max: 6, default: 2 }, edges: [{ rel: "is_a", dst: "concept:knob:warp-end-clearance" }] },
  model: "test",
});
const weapon = store.appendGenericNode("shiplab", {
  kind: "weapon",
  text: "TEST energy_torpedo_mk1 875 dps/cell",
  tags: ["weapon"],
  files: ["skill/references/test-stub.md"],
  meta: { title: "Test weapon node", concept: "concept:weapon:energy_torpedo_mk1", path: "skill/references/test-stub.md", edges: [{ rel: "is_a", dst: "concept:weapon:energy_torpedo_mk1" }] },
  model: "test",
});
store.addEdge("shiplab", knob.id, "governs", weapon.id);
const fileNode = store.appendGenericNode("shiplab", {
  kind: "resource-file-graph",
  text: "test-stub as graph nodes",
  tags: ["graphify"],
  meta: { path: "skill/references/test-stub.md", nodes: [{ id: weapon.id }], edges: [{ rel: "contains", dst: weapon.id }] },
  model: "test",
});
store.addEdge("shiplab", weapon.id, "in_file", fileNode.id);
const stubPath = path.join(__dirname, "..", "skill", "references", "test-stub.md");
fs.writeFileSync(stubPath, "# skill/references/test-stub.md — stored as Mosan graph nodes\n\nThis file is stored as Mosan nodes made by an LLM plan. It is a pointer stub. Read the nodes for the content.\n\n- file node: " + fileNode.id + "\n");

const SERVER = path.join(__dirname, "server.js");
let nextId = 1;
const pending = new Map();

function start() {
  const env = { ...process.env, MOSAN_ROOT: tmpRoot };
  const child = spawn(process.execPath, [SERVER], { stdio: ["pipe", "pipe", "pipe"], env });
  child.stderr.on("data", (d) => process.stderr.write(`[server] ${d}`));
  const rl = readline.createInterface({ input: child.stdout, crlfDelay: Infinity });
  rl.on("line", (line) => {
    const t = line.trim();
    if (!t) return;
    let msg; try { msg = JSON.parse(t); } catch { return; }
    if (msg.id !== undefined && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id);
      pending.delete(msg.id);
      msg.error ? reject(new Error(JSON.stringify(msg.error))) : resolve(msg.result);
    }
  });
  return child;
}

function send(child, msg) { child.stdin.write(JSON.stringify(msg) + "\n"); }
function request(child, method, params) {
  const id = nextId++;
  return new Promise((resolve, reject) => {
    pending.set(id, { resolve, reject });
    send(child, { jsonrpc: "2.0", id, method, params });
    setTimeout(() => { if (pending.has(id)) { pending.delete(id); reject(new Error(`timeout ${method}`)); } }, 8000);
  });
}
function notify(child, method, params) { send(child, { jsonrpc: "2.0", method, params }); }

function assert(cond, msg) { if (!cond) throw new Error("ASSERT: " + msg); }

async function main() {
  const child = start();
  try {
    const init = await request(child, "initialize", { protocolVersion: "2024-11-05", capabilities: {}, clientInfo: { name: "test", version: "0" } });
    assert(init.serverInfo && init.serverInfo.name === "stardrive-ship-lab", "server name");
    assert(String(init.instructions).includes("SHIPLAB-MCP-v1"), "sentinel in instructions");
    notify(child, "notifications/initialized", {});
    console.log("ok initialize");

    const tools = await request(child, "tools/list", {});
    const names = tools.tools.map((t) => t.name).sort();
    assert(names.join(",") === "shiplab_query,shiplab_read,shiplab_search,shiplab_status", "tool names: " + names.join(","));
    const qDesc = tools.tools.find((t) => t.name === "shiplab_query").description;
    assert(qDesc.includes("Live schema:"), "dynamic schema in tools/list");
    assert(qDesc.includes("knob"), "live kind in tools/list");
    console.log("ok tools/list (dynamic schema)");

    const status = await request(child, "tools/call", { name: "shiplab_status", arguments: {} });
    const statusText = status.content[0].text;
    assert(statusText.includes("SHIPLAB-MCP-v1"), "sentinel in status");
    assert(/files=\d+/.test(statusText), "file count");
    console.log("ok status: " + statusText.split("\n")[1]);

    const search = await request(child, "tools/call", { name: "shiplab_search", arguments: { query: "damage map armour placement" } });
    const searchText = search.content[0].text;
    assert(searchText.includes("m4-damage-map.md"), "search finds m4: " + searchText.slice(0, 200));
    console.log("ok search -> m4-damage-map.md");

    const read = await request(child, "tools/call", { name: "shiplab_read", arguments: { path: "references/movement/m4-damage-map.md", offset: 1, limit: 5 } });
    const readText = read.content[0].text;
    assert(readText.includes("Damage map"), "read m4 body");
    assert(readText.includes("SHIPLAB-MCP-v1"), "sentinel in read window");
    console.log("ok read m4");

    // LIVE-EDIT PROOF: append a marker to a real resource, read it back over the
    // SAME server process (no restart), then restore the file. This is the core
    // dev-process property the user asked about.
    const target = path.join(__dirname, "..", "skill", "references", "movement", "m4-damage-map.md");
    const original = fs.readFileSync(target, "utf8");
    const marker = "\n<!-- MCP-LIVE-EDIT-PROOF-" + Date.now() + " -->\n";
    try {
      fs.appendFileSync(target, marker);
      const reread = await request(child, "tools/call", { name: "shiplab_read", arguments: { path: "references/movement/m4-damage-map.md", offset: Math.max(1, original.split("\n").length - 2), limit: 10 } });
      const rereadText = reread.content[0].text;
      assert(rereadText.includes("MCP-LIVE-EDIT-PROOF"), "live edit visible without restart");
      console.log("ok LIVE EDIT visible without server restart");
    } finally {
      fs.writeFileSync(target, original); // always restore
    }

    // Negative: traversal rejected
    const bad = await request(child, "tools/call", { name: "shiplab_read", arguments: { path: "../../AGENTS.md" } });
    assert(bad.content[0].text.includes("ERROR"), "traversal rejected");
    console.log("ok traversal rejected");

    // Node query: knob by kind and by concept, weapon by file
    const q1 = await request(child, "tools/call", { name: "shiplab_query", arguments: { kind: "knob" } });
    assert(q1.content[0].text.includes(knob.id), "query knob by kind: " + q1.content[0].text.slice(0, 200));
    assert(q1.content[0].text.includes("warp-end-clearance"), "knob text");
    console.log("ok shiplab_query kind=knob");
    const q2 = await request(child, "tools/call", { name: "shiplab_query", arguments: { concept: "concept:knob:warp-end-clearance" } });
    assert(q2.content[0].text.includes(knob.id), "query knob by concept");
    console.log("ok shiplab_query concept=knob");

    // Stub read: file is a pointer stub, read must return node text
    const stubRead = await request(child, "tools/call", { name: "shiplab_read", arguments: { path: "references/test-stub.md" } });
    assert(stubRead.content[0].text.includes("875 dps/cell"), "stub read returns node text: " + stubRead.content[0].text.slice(0, 200));
    console.log("ok shiplab_read stub follows nodes");
    try { fs.unlinkSync(stubPath); } catch { /* ignore */ }

    // No-match query returns live schema (one-turn fallback).
    const miss = await request(child, "tools/call", { name: "shiplab_query", arguments: { kind: "no_such_kind" } });
    const missText = miss.content[0].text;
    assert(missText.includes("no matching nodes"), "miss says no match");
    assert(missText.includes("Unknown filter value(s): kind=no_such_kind"), "miss names bad filter");
    assert(missText.includes("schema (live"), "miss returns schema");
    assert(missText.includes("knob"), "miss schema has real kind");
    console.log("ok shiplab_query no-match returns schema");

    // No filter returns schema.
    const bare = await request(child, "tools/call", { name: "shiplab_query", arguments: {} });
    assert(bare.content[0].text.includes("schema (live"), "bare query returns schema");
    console.log("ok shiplab_query no-filter returns schema");

    // Live schema resource.
    const resList = await request(child, "resources/list", {});
    const uris = resList.resources.map((r) => r.uri);
    assert(uris.includes("shiplab://schema"), "schema resource listed");
    const resRead = await request(child, "resources/read", { uri: "shiplab://schema" });
    const schemaText = resRead.contents[0].text;
    assert(schemaText.includes("kinds:"), "schema resource has kinds");
    assert(schemaText.includes("knob"), "schema resource has knob");
    console.log("ok shiplab://schema resource live");

    console.log("\nALL PASS");
    child.kill();
    process.exit(0);
  } catch (e) {
    console.error("FAIL:", e.message);
    child.kill();
    process.exit(1);
  }
}
main();
