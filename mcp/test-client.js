#!/usr/bin/env node
// test-client.js — black-box smoke test of server.js over stdio.
// It spawns the server as a real child process, speaks MCP JSON-RPC over pipes,
// and proves the key property: editing a resource file is visible WITHOUT
// restarting the server. Exit 0 = pass, 1 = fail.

const { spawn } = require("child_process");
const path = require("path");
const fs = require("fs");
const readline = require("readline");

const SERVER = path.join(__dirname, "server.js");
let nextId = 1;
const pending = new Map();

function start() {
  const child = spawn(process.execPath, [SERVER], { stdio: ["pipe", "pipe", "pipe"] });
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
    assert(names.join(",") === "shiplab_read,shiplab_search,shiplab_status", "tool names: " + names.join(","));
    console.log("ok tools/list");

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
