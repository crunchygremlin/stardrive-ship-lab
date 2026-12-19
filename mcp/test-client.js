#!/usr/bin/env node
// test-client.js — black-box smoke test of server.js over stdio.
// Spawns the server as a real child process, speaks MCP JSON-RPC over pipes,
// and proves the Mosan-backed 9-tool contract. Exit 0 = pass, 1 = fail.
// Seeds a temp Mosan DB (MOSAN_ROOT) and a temp game dir; never touches the live DB or skill files.

const { spawn } = require("child_process");
const path = require("path");
const fs = require("fs");
const os = require("os");
const readline = require("readline");

const SENTINEL = "SHIPLAB-MCP-v1";
const tmpRoot = fs.mkdtempSync(path.join(os.tmpdir(), "shiplab-mcp-test-"));
const gameDir = path.join(tmpRoot, "game");
fs.mkdirSync(path.join(gameDir, "Mods", "TestMod"), { recursive: true });
const globalsPath = path.join(gameDir, "Mods", "TestMod", "Globals.yaml");
const writeGlobals = (name) => fs.writeFileSync(globalsPath, [
  "Globals:",
  "  MaxOpponents: 7",
  "  Mod:",
  '    Name: "' + name + '" # test mod',
  "    UseVanillaShips: false",
  "    UseVanillaTechs: false",
  "",
].join("\n"));
writeGlobals("Test Mod");

process.env.MOSAN_ROOT = tmpRoot;
const store = require("./mosan/store.js");
store.ensureProject("shiplab");
const knob = store.appendGenericNode("shiplab", {
  kind: "knob",
  text: "Knob: warp-end-clearance. Unit: cells. Range: 0-6. Default: 2.",
  tags: ["knob"],
  meta: { title: "Knob warp-end-clearance", concept: "concept:knob:warp-end-clearance", edges: [{ rel: "is_a", dst: "concept:knob:warp-end-clearance" }] },
  model: "test",
});
const weapon = store.appendGenericNode("shiplab", {
  kind: "weapon",
  text: "TEST energy_torpedo_mk1 875 dps/cell",
  tags: ["weapon"],
  meta: { title: "Test weapon node", concept: "concept:weapon:energy_torpedo_mk1", path: "references/test-stub.md", edges: [{ rel: "is_a", dst: "concept:weapon:energy_torpedo_mk1" }] },
  model: "test",
});
const hub = store.appendGenericNode("shiplab", {
  kind: "procedure",
  text: "TEST shipbuild process hub.",
  tags: ["shipbuild-process", "shipbuild"],
  meta: { title: "Test shipbuild hub", concept: "concept:process:shipbuild", edges: [{ rel: "is_a", dst: "concept:process:shipbuild" }] },
  model: "test",
});
const stepNode = store.appendGenericNode("shiplab", {
  kind: "procedure",
  text: "TEST power calculation step.",
  tags: ["shipbuild", "step:power-calculation"],
  meta: { title: "Test step power calculation", edges: [{ rel: "part_of", dst: hub.id }, { rel: "is_a", dst: "concept:process:shipbuild" }] },
  model: "test",
});
store.addEdge("shiplab", knob.id, "governs", weapon.id);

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
async function call(child, name, args) {
  const res = await request(child, "tools/call", { name, arguments: args || {} });
  const text = res.content[0].text;
  assert(text.startsWith(SENTINEL), name + " response must start with sentinel: " + text.slice(0, 80));
  return text;
}

async function main() {
  const child = start();
  try {
    const init = await request(child, "initialize", { protocolVersion: "2024-11-05", capabilities: {}, clientInfo: { name: "test", version: "0" } });
    assert(init.serverInfo && init.serverInfo.name === "stardrive-ship-lab", "server name");
    const ins = String(init.instructions);
    assert(ins.startsWith(SENTINEL), "sentinel in instructions");
    for (const part of ["shiplab_status", "shiplab_mod_detect", "shiplab_query", "Reload rule", "compacted", "one idea"]) {
      assert(ins.includes(part), "instructions missing: " + part);
    }
    notify(child, "notifications/initialized", {});
    console.log("ok initialize");

    const tools = await request(child, "tools/list", {});
    const names = tools.tools.map((t) => t.name).sort();
    const want = ["shiplab_check_log", "shiplab_link", "shiplab_mod_detect", "shiplab_module_info", "shiplab_note", "shiplab_query", "shiplab_rule", "shiplab_state", "shiplab_status", "shiplab_step_check"];
    assert(JSON.stringify(names) === JSON.stringify(want), "tools must be the 10 Mosan tools: " + names.join(","));
    const qDesc = tools.tools.find((t) => t.name === "shiplab_query").description;
    assert(qDesc.includes("Live schema:") && qDesc.includes("knob"), "dynamic schema in shiplab_query description");
    const sDesc = tools.tools.find((t) => t.name === "shiplab_status").description;
    assert(sDesc.includes(SENTINEL), "sentinel in shiplab_status description");
    console.log("ok tools/list (10 tools, live schema)");

    const statusText = await call(child, "shiplab_status");
    assert(/nodes=\d+ edges=\d+ tags=\d+/.test(statusText), "status returns DB counts");
    assert(/last audit: /i.test(statusText) && statusText.includes("schema (live"), "status has last audit and live schema");
    assert(!/catalog hash/i.test(statusText), "status has no catalog hash");
    console.log("ok status");

    const q1 = await call(child, "shiplab_query", { kind: "knob" });
    assert(q1.includes(knob.id) && q1.includes("warp-end-clearance"), "query by kind returns the knob");
    console.log("ok shiplab_query kind=knob");
    const q2 = await call(child, "shiplab_query", { concept: "concept:knob:warp-end-clearance" });
    assert(q2.includes(knob.id), "query by concept returns the knob");
    console.log("ok shiplab_query concept=knob");
    const q3 = await call(child, "shiplab_query", { related_to: "concept:knob:warp-end-clearance", limit: 5 });
    assert(q3.includes(weapon.id) || q3.includes(knob.id), "related_to returns linked nodes");
    console.log("ok shiplab_query related_to");

    const miss = await call(child, "shiplab_query", { kind: "no_such_kind" });
    assert(miss.includes("no matching nodes"), "miss says no match");
    assert(miss.includes("Unknown filter value(s): kind=no_such_kind"), "miss names bad filter");
    assert(miss.includes("schema (live") && miss.includes("knob"), "miss returns live schema");
    console.log("ok shiplab_query no-match returns schema");
    const bare = await call(child, "shiplab_query", {});
    assert(bare.includes("schema (live"), "bare query returns schema");
    console.log("ok shiplab_query no-filter returns schema");

    // write tool: note saved into the temp DB and readable back
    const note = await call(child, "shiplab_note", { kind: "note", text: "MCP test note about armor cells.", tags: ["test"] });
    assert(/note saved: n_/.test(note), "note saved id: " + note.slice(0, 120));
    const noteId = /note saved: (n_[a-z0-9_]+)/.exec(note)[1];
    const readBack = await call(child, "shiplab_query", { id: noteId });
    assert(readBack.includes("MCP test note about armor cells."), "saved note is queryable");
    console.log("ok shiplab_note write + query");

    // mod detect runs every call (no cache): edit Globals.yaml between two calls
    const detect1 = await call(child, "shiplab_mod_detect", { game_dir: gameDir });
    assert(detect1.includes("game dir: " + gameDir), "mod_detect returns game dir");
    assert(detect1.includes("TestMod") && detect1.includes("Test Mod"), "mod_detect finds folder and Mod Name");
    assert(detect1.includes("UseVanillaShips: false") && detect1.includes("UseVanillaTechs: false"), "mod_detect parses flags");
    assert(detect1.includes("ActiveMod:") && detect1.includes("raw output:"), "mod_detect returns ActiveMod and raw output");
    writeGlobals("Test Mod Two");
    const detect2 = await call(child, "shiplab_mod_detect", { game_dir: gameDir });
    assert(detect2.includes("Test Mod Two"), "mod_detect is not cached (second call sees the edit)");
    console.log("ok shiplab_mod_detect (no cache)");

    const rule = await call(child, "shiplab_rule", { subject: "power calculation", text: "TEST power rule linked to the step.", step: "power calculation" });
    assert(/rule saved: n_/.test(rule), "rule saved id: " + rule.slice(0, 120));
    const ruleId = /rule saved: (n_[a-z0-9_]+)/.exec(rule)[1];
    const stepRes = await call(child, "shiplab_step_check", { step: "power calculation" });
    assert(stepRes.includes("FOUND:") && stepRes.includes(stepNode.id) && stepRes.includes(ruleId), "step_check returns the step node and its linked rule: " + stepRes.slice(0, 200));
    console.log("ok shiplab_step_check (step graph)");
    const missingStep = await call(child, "shiplab_step_check", { step: "no-such-step-xyz" });
    assert(missingStep.includes("MISSING:"), "missing step says MISSING");
    console.log("ok shiplab_step_check missing");
    const stepLinks = await call(child, "shiplab_query", { id: ruleId });
    assert(stepLinks.includes("links:") && stepLinks.includes(stepNode.id), "query shows the links line and the step edge");
    console.log("ok shiplab_query links line");
    const linkRes = await call(child, "shiplab_link", { src: ruleId, rel: "see_also", dst: knob.id });
    assert(linkRes.includes("edge saved:") && linkRes.includes(knob.id), "shiplab_link saves an edge: " + linkRes.slice(0, 160));
    console.log("ok shiplab_link");

    // resources
    const resList = await request(child, "resources/list", {});
    const uris = resList.resources.map((r) => r.uri).sort();
    assert(JSON.stringify(uris) === JSON.stringify(["shiplab://route", "shiplab://schema"]), "only route and schema resources: " + uris.join(","));
    const resRead = await request(child, "resources/read", { uri: "shiplab://schema" });
    const schemaText = resRead.contents[0].text;
    assert(schemaText.includes("kinds:") && schemaText.includes("knob"), "schema resource has live kinds");
    const routeRead = await request(child, "resources/read", { uri: "shiplab://route" });
    assert(routeRead.contents[0].text.includes(SENTINEL) && routeRead.contents[0].text.includes("shiplab_mod_detect"), "route resource has the route");
    console.log("ok shiplab://schema and shiplab://route");

    console.log("\nALL PASS");
    child.kill();
    try { fs.rmSync(tmpRoot, { recursive: true, force: true }); } catch { /* ignore */ }
    process.exit(0);
  } catch (e) {
    console.error("FAIL:", e.message);
    child.kill();
    try { fs.rmSync(tmpRoot, { recursive: true, force: true }); } catch { /* ignore */ }
    process.exit(1);
  }
}
main();
