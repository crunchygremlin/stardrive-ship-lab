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
    const want = ["shiplab_check_log", "shiplab_link", "shiplab_mod_detect", "shiplab_module_info", "shiplab_note", "shiplab_plan", "shiplab_query", "shiplab_rule", "shiplab_state", "shiplab_status", "shiplab_step_check"];
    assert(JSON.stringify(names) === JSON.stringify(want), "tools must be the 11 Mosan tools: " + names.join(","));
    const qDesc = tools.tools.find((t) => t.name === "shiplab_query").description;
    assert(qDesc.includes("Live schema:") && qDesc.includes("knob"), "dynamic schema in shiplab_query description");
    const sDesc = tools.tools.find((t) => t.name === "shiplab_status").description;
    assert(sDesc.includes(SENTINEL), "sentinel in shiplab_status description");
    console.log("ok tools/list (11 tools, live schema)");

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

    // live log: typed IDs, current plan at the bottom, refs marked
    const planRes = await call(child, "shiplab_plan", { text: "1. Query knobs [q1].\n2. Save a note [nw1] and a rule [rw1].", refs: ["q1", "nw1"] });
    assert(/plan saved: pl1/.test(planRes) && planRes.includes("refs: q1, nw1"), "plan saved with refs: " + planRes.slice(0, 200));
    const liveDir = path.join(tmpRoot, "live");
    const readLive = (f) => fs.readFileSync(path.join(liveDir, f), "utf8");
    const live1 = readLive("current.md");
    assert(live1.startsWith("# Live Mosan log"), "live log has a header");
    assert(live1.includes("### st1 — shiplab_status"), "status call logged as st1");
    assert(live1.includes("### q1 — shiplab_query") && live1.includes("_(used in pl1)_"), "query q1 logged and marked used in pl1");
    assert(live1.includes("### nr1 — shiplab_query id="), "query by id logged as note read nr1");
    assert(live1.includes("### nw1 — shiplab_note") && live1.includes("### rw1 — shiplab_rule") && live1.includes("### lw1 — shiplab_link"), "writes logged as nw1, rw1, lw1");
    assert(live1.includes("## Call log") && live1.includes("## Current plan") && live1.indexOf("## Current plan") > live1.indexOf("## Call log"), "current plan is at the bottom");
    assert(live1.includes("_pl1 | updated ") && live1.includes("refs: q1, nw1") && live1.includes("1. Query knobs [q1]."), "plan section carries pl1, refs and text");
    const planRes2 = await call(child, "shiplab_plan", { text: "2. Check the step graph [sc1].", refs: ["sc1", "zz9"] });
    assert(/plan saved: pl2/.test(planRes2) && planRes2.includes("unknown refs") && planRes2.includes("zz9"), "plan warns on unknown refs: " + planRes2.slice(0, 220));
    const live2 = readLive("current.md");
    assert(live2.includes("_pl2 | updated ") && live2.includes("_(used in pl2)_"), "plan update rewrites the plan and marks its refs");
    assert(!live2.includes("### q1 — shiplab_query") || !live2.includes("### q1 — shiplab_query") || !/### q1 .*_used in pl2_/.test(live2), "old plan refs are not marked in the new plan");
    console.log("ok live log + shiplab_plan");

    // Plan mode: plan + milestones with done_when proof (Mosan 0.23.0): (mosan: p_mxzyjnso_7deb15).
    const planState = await call(child, "shiplab_state", { plan: "Plan mode test", milestones: [{ title: "First", done_when: "test-client passes", status: "active" }, { title: "Second", done_when: "second proof" }] });
    assert(planState.includes("state updated") && planState.includes("Plan mode test"), "shiplab_state saves plan");
    assert(planState.includes("\"id\": \"m1\"") && planState.includes("\"status\": \"open\""), "milestone defaults id and status");
    const planStatus = await call(child, "shiplab_status");
    assert(planStatus.includes("current milestone: m1") && planStatus.includes("test-client passes"), "status shows current milestone");
    let planBad = "";
    try { planBad = await call(child, "shiplab_state", { milestones: [{ title: "No proof" }] }); } catch (e) { planBad = String(e.message || e); }
    assert(/done_when/.test(planBad), "milestone needs done_when, got " + planBad.slice(0, 160));
    console.log("ok plan mode + milestones");

    // Role calls (Mosan 0.24.0): playtest {goals, achieved, evidence} then director {decision, reason}.
    const roleState = await call(child, "shiplab_state", { playtest: { goals: "check passes", achieved: true, evidence: "test-client passes" }, director: { decision: "advance", reason: "first proof passed" } });
    assert(roleState.includes("state updated") && roleState.includes("\"playtest\"") && roleState.includes("\"achieved\": true") && roleState.includes("\"director\"") && roleState.includes("\"decision\": \"advance\""), "playtest and director calls saved");
    assert(roleState.includes("\"id\": \"m1\"") && roleState.includes("\"status\": \"done\"") && roleState.includes("\"id\": \"m2\"") && roleState.includes("\"status\": \"active\""), "director advance moves to next milestone, got " + roleState.slice(0, 400));
    const roleStatus = await call(child, "shiplab_status");
    assert(roleStatus.includes("current milestone: m2") && roleStatus.includes("playtest: achieved=true") && roleStatus.includes("director: advance"), "status shows role calls and m2");
    let roleBad = "";
    try { roleBad = await call(child, "shiplab_state", { playtest: { goals: "m2", achieved: false }, director: { decision: "advance", reason: "try" } }); } catch (e) { roleBad = String(e.message || e); }
    assert(/achieved/i.test(roleBad), "director cannot advance without achieved playtest, got " + roleBad.slice(0, 160));
    console.log("ok role calls: playtester + director");

    // rotation: a new server session moves current -> prev-1 -> prev-2 and keeps 3 logs
    const firstLog = readLive("current.md");
    child.kill();
    await new Promise((r) => setTimeout(r, 120));
    const c2 = start();
    await request(c2, "initialize", { protocolVersion: "2024-11-05", capabilities: {}, clientInfo: { name: "test", version: "0" } });
    assert(readLive("prev-1.md") === firstLog, "new session rotates the old log to prev-1");
    assert(!fs.existsSync(path.join(liveDir, "prev-2.md")), "prev-2 does not exist before a third log");
    assert(readLive("current.md").includes("# Live Mosan log") && !readLive("current.md").includes("### q1 — shiplab_query"), "new session starts a fresh current.md");
    await call(c2, "shiplab_status");
    const secondLog = readLive("current.md");
    assert(secondLog.includes("### st1 — shiplab_status"), "new session log records its own st1");
    c2.kill();
    await new Promise((r) => setTimeout(r, 120));
    const c3 = start();
    await request(c3, "initialize", { protocolVersion: "2024-11-05", capabilities: {}, clientInfo: { name: "test", version: "0" } });
    assert(fs.existsSync(path.join(liveDir, "prev-2.md")) && readLive("prev-2.md") === firstLog, "third session keeps prev-2");
    c3.kill();
    await new Promise((r) => setTimeout(r, 120));
    const c4 = start();
    await request(c4, "initialize", { protocolVersion: "2024-11-05", capabilities: {}, clientInfo: { name: "test", version: "0" } });
    const mdFiles = fs.readdirSync(liveDir).filter((f) => f.endsWith(".md")).sort();
    assert(mdFiles.join(",") === "current.md,prev-1.md,prev-2.md", "live dir keeps exactly 3 logs: " + mdFiles.join(","));
    assert(readLive("prev-2.md") === secondLog, "fourth session overwrites the oldest log");
    console.log("ok live log rotation (last 3 kept)");
    c4.kill();
    await new Promise((r) => setTimeout(r, 80));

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
