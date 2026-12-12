#!/usr/bin/env node
// test-audit.js — pins lab-core SPEC §8 trigger + shiplab audit checks.
"use strict";
const assert = require("assert");
const a = require("./audit.js");
const ok = (c, m) => { assert.ok(c, m); console.log("ok " + m); };
const R = (id, pass, okv) => ({ id, pass, ok: okv });

// --- verdict(): pure trigger logic ---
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
ok(v.state === "GREEN", "cleared check returns GREEN (fresh pass required, and it passed)");

// --- prevFailingFromLog ---
ok(a.prevFailingFromLog("| 2026-01-01 | AMBER | 5/6 | 3/3 | A1 | note |").join() === "A1", "prev failing parsed from last log row");
ok(a.prevFailingFromLog("| 2026-01-01 | GREEN | 6/6 | 3/3 | — | note |").length === 0, "GREEN last row => no prev failing");

// --- integration: live tree ---
const res = a.checks();
const byId = Object.fromEntries(res.map((r) => [r.id, r]));
for (const id of ["A1", "A2", "A3", "A4", "A5", "A6", "B1", "B2", "B3", "B4"]) {
  ok(byId[id] !== undefined, "check exists: " + id);
  ok(byId[id].ok === true, "live tree passes " + id + " (" + (byId[id] && byId[id].detail) + ")");
}
const lv = a.verdict(res, []);
ok(lv.state === "GREEN", "live tree verdict GREEN");

console.log("\nALL PASS");
