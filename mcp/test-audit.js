#!/usr/bin/env node
// test-audit.js — pins the lab-core trigger logic, the Mosan audit checks,
// the --skill gate and the --append audit node write (on a temp DB copy only).
"use strict";
const assert = require("assert");
const fs = require("fs");
const os = require("os");
const path = require("path");
const { spawnSync } = require("child_process");
const { DatabaseSync } = require("node:sqlite");
const a = require("./audit.js");

const ok = (c, m) => { assert.ok(c, m); console.log("ok " + m); };
const R = (id, pass, okv) => ({ id, pass, ok: okv });

// --- verdict(): pure trigger logic (lab-core SPEC §8) ---
let v = a.verdict([R("A1", "A", true), R("B1", "B", true)], []);
ok(v.state === "GREEN", "all pass => GREEN");
v = a.verdict([R("A1", "A", false)], []);
ok(v.state === "AMBER" && v.failing.join() === "A1", "one A fail, first time => AMBER");
v = a.verdict([R("A1", "A", false)], ["A1"]);
ok(v.state === "RED", "same A fail 2nd consecutive => RED (deep eval)");
v = a.verdict([R("A1", "A", false), R("A2", "A", false)], []);
ok(v.state === "RED", "two A fails in one audit => RED");
v = a.verdict([R("B1", "B", false)], []);
ok(v.state === "RED", "any B (process) fail => RED immediately");
v = a.verdict([R("A1", "A", true)], ["A1"]);
ok(v.state === "GREEN", "cleared check returns GREEN");

// --- integration: live Mosan DB ---
const res = a.checks();
const byId = Object.fromEntries(res.map((r) => [r.id, r]));
for (const id of ["A1", "A2", "A3", "A4", "A5", "A6", "B1", "B2", "B3", "B4"]) {
  ok(byId[id] !== undefined, "check exists: " + id);
  ok(byId[id].ok === true, "live DB passes " + id + " (" + (byId[id] && byId[id].detail) + ")");
}
const lv = a.verdict(res, []);
ok(lv.state === "GREEN", "live DB verdict GREEN");
ok(lv.aPass === 6 && lv.bPass === 4, "live DB counts A:6/6 B:4/4");
const la = a.lastAudit();
ok(la === null || (typeof la.id === "string" && typeof la.date === "string" && Number.isInteger(la.days)), "lastAudit returns null or {id,date,days,...}");

// --- --skill gate (reads SKILL.md live or archived and proves every part is in Mosan) ---
const gate = spawnSync(process.execPath, [path.join(__dirname, "audit.js"), "--skill"], { encoding: "utf8" });
const gateOut = (gate.stdout || "") + (gate.stderr || "");
ok(gate.status === 0, "--skill gate exits 0: " + gateOut.slice(-300));
ok(gateOut.includes("GATE PASS"), "gate prints GATE PASS");
ok(gateOut.includes("50/50"), "gate reports 50/50 headings");
ok(gateOut.includes("23 headers, 134 rows"), "gate reports 23 tables / 134 rows");
ok(gateOut.includes("20 commands (DB 20)"), "gate reports 20 commands");
ok(gateOut.includes("12 queries (DB 12)"), "gate reports 12 queries");
ok(gateOut.includes("14/14"), "gate reports 14/14 reference paths");
ok(gateOut.includes("469/469"), "gate reports 469/469 units");

// --- --append on a temp DB copy only ---
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "shiplab-audit-test-"));
try {
  const live = path.resolve(__dirname, "..", ".mosan", "mosan.db");
  for (const suffix of ["", "-wal", "-shm"]) {
    const src = live + suffix;
    if (fs.existsSync(src)) fs.copyFileSync(src, path.join(tmp, "mosan.db" + suffix));
  }
  const countAudit = (dbPath) => {
    const d = new DatabaseSync(dbPath);
    try { return d.prepare("SELECT COUNT(*) c FROM nodes WHERE project='shiplab' AND kind='audit'").get().c; }
    finally { d.close(); }
  };
  const env = { ...process.env, MOSAN_ROOT: tmp };
  const liveBefore = countAudit(live);
  const tempBefore = countAudit(path.join(tmp, "mosan.db"));
  const run = spawnSync(process.execPath, [path.join(__dirname, "audit.js"), "--append"], { encoding: "utf8", env });
  const runOut = (run.stdout || "") + (run.stderr || "");
  ok(run.status === 0, "--append exits 0: " + runOut.slice(-300));
  ok(runOut.includes("VERDICT GREEN"), "append run verdict GREEN");
  ok(/Last audit: (none yet|\d{4}-\d{2}-\d{2})/.test(runOut), "append run prints a last audit line");
  ok(/appended audit node: n_/.test(runOut), "append writes an audit node");
  const tempAfter = countAudit(path.join(tmp, "mosan.db"));
  ok(tempAfter === tempBefore + 1, "temp DB audit node count goes up by 1");
  const d2 = new DatabaseSync(path.join(tmp, "mosan.db"));
  const row = d2.prepare("SELECT id, kind, body FROM nodes WHERE project='shiplab' AND kind='audit' ORDER BY seq DESC LIMIT 1").get();
  d2.close();
  const meta = JSON.parse(row.body).meta || {};
  ok(meta.verdict === "GREEN" && meta.aPass === 6 && meta.bPass === 4 && Array.isArray(meta.failing) && meta.failing.length === 0, "audit node meta records verdict and counts");
  const run2 = spawnSync(process.execPath, [path.join(__dirname, "audit.js")], { encoding: "utf8", env });
  const run2Out = (run2.stdout || "") + (run2.stderr || "");
  ok(run2.status === 0 && /Last audit: \d{4}-\d{2}-\d{2} \(0 days ago\)/.test(run2Out), "second run prints last audit date with 0 days");
  const liveAfter = countAudit(live);
  ok(liveAfter === liveBefore, "live DB untouched by the test");
} finally {
  fs.rmSync(tmp, { recursive: true, force: true });
}

console.log("\nALL PASS");
