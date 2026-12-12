const fs = require("fs");
const path = require("path");
const assert = require("assert");
const c = require("./catalog.js");

const skillRoot = path.join(__dirname, "..", "skill");
const meta = path.join(skillRoot, "references", "meta");

function ok(cond, msg) { assert.ok(cond, msg); console.log("ok " + msg); }

const cat = c.buildCatalog();
ok(cat.count > 0, "catalog builds");

// every entry has pool + sections with valid shape
for (const e of cat.entries) {
  ok(["T0", "T1", "T2"].includes(e.pool), `pool valid: ${e.path}=${e.pool}`);
  ok(Array.isArray(e.sections), `sections array: ${e.path}`);
  for (const s of e.sections) {
    ok(typeof s.heading === "string" && s.heading.length > 0, `section heading: ${e.path}`);
    ok(Number.isInteger(s.line) && s.line >= 1, `section line: ${e.path}:${s.line}`);
  }
}
ok(true, "all entries have valid pool+sections");

// pool rules (lab-core SPEC §6 / catalog.js)
const byPath = Object.fromEntries(cat.entries.map(e => [e.path.replace(/\\/g, "/"), e]));
ok(byPath["SKILL.md"].pool === "T0", "SKILL.md is T0");
ok(byPath["references/meta/chronicle.md"].pool === "T0", "chronicle is T0");
ok(byPath["references/meta/evidence.md"].pool === "T1", "evidence is T1");
ok(byPath["references/meta/attempt-index.md"].pool === "T1", "attempt-index is T1");
ok(byPath["references/meta/lockbox.md"].pool === "T1", "lockbox is T1");
ok(byPath["references/meta/training-logic.md"].pool === "T1", "training-logic is T1");
const indexEntry = cat.entries.find(e => e.path.endsWith("00-index.md"));
ok(indexEntry && indexEntry.pool === "T1", "mod 00-index is T1");
const m4 = byPath["references/movement/m4-damage-map.md"];
ok(m4 && m4.pool === "T2", "movement file is T2");

// section offsets point to real ## headings
function checkSections(rel) {
  const e = byPath[rel];
  const lines = fs.readFileSync(path.join(skillRoot, rel), "utf8").split(/\r?\n/);
  for (const s of e.sections) {
    const actual = lines[s.line - 1] || "";
    ok(actual.startsWith("## "), `section points to heading: ${rel}@${s.line} got ${JSON.stringify(actual.slice(0, 40))}`);
    ok(actual.slice(3).trim() === s.heading, `section heading matches: ${rel}@${s.line}`);
  }
  if (rel !== "references/meta/attempt-index.md") ok(e.sections.length > 0, `has sections: ${rel}`);
  else ok(e.sections.length === 0, `attempt-index is a table file: no ## sections expected`);
}
checkSections("SKILL.md");
checkSections("references/meta/chronicle.md");
checkSections("references/meta/evidence.md");
checkSections("references/meta/attempt-index.md");

// required files exist
for (const rel of [
  "references/meta/chronicle.md",
  "references/meta/attempt-index.md",
  "references/meta/lockbox.md",
  "references/meta/runs/2026-12-12-species8472-adoption.ledger.md",
  "references/meta/runs/2026-12-12-lab-core-redesign.ledger.md",
]) {
  ok(fs.existsSync(path.join(skillRoot, rel)), `exists: ${rel}`);
}

// chronicle word count <= 320
const chronicle = fs.readFileSync(path.join(meta, "chronicle.md"), "utf8");
const words = chronicle.trim().split(/\s+/).filter(Boolean).length;
ok(words <= 320, `chronicle <= 320 words (got ${words})`);

// attempt index has required columns and no reconstructed-number smell is enforced by rule text
const idx = fs.readFileSync(path.join(meta, "attempt-index.md"), "utf8");
for (const col of ["baseline → variant", "the one knob", "hypothesis", "n / seats", "result", "verdict", "evidence"]) {
  ok(idx.includes(col), `attempt-index has column: ${col}`);
}
ok(idx.includes("unrecorded") || idx.includes("OPEN"), "attempt-index uses honest markers");

// SKILL.md wiring (T0/T1/T2 + ledger steps + references)
const skill = fs.readFileSync(path.join(skillRoot, "SKILL.md"), "utf8");
for (const needle of [
  "T0: this file's routing + `references/meta/chronicle.md`",
  "T1: the one section the brief names",
  "T2: a whole large file or register",
  "Append the attempt to the index and the run ledger",
  "Refresh the chronicle if a standing lesson changed",
  "GHOST — unverified in this content",
  "references/meta/attempt-index.md",
  "references/meta/lockbox.md",
  "references/meta/runs/<date>-<slug>.ledger.md",
  "SENTINEL: SHIPLAB-MCP-v1",
  "## Reload on compaction",
]) {
  ok(skill.includes(needle), `SKILL.md wires: ${needle.slice(0, 50)}`);
}

// ledgers have 4 phases
for (const name of ["2026-12-12-species8472-adoption.ledger.md", "2026-12-12-lab-core-redesign.ledger.md"]) {
  const body = fs.readFileSync(path.join(meta, "runs", name), "utf8");
  for (const phase of ["Phase 1", "Phase 2", "Phase 3", "Phase 4"]) {
    ok(body.includes(phase), `${name} has ${phase}`);
  }
}

// search regression
const hits = c.searchCatalog(cat, "damage map", 5);
ok(hits.length > 0 && hits[0].path.includes("m4-damage-map"), "search finds m4 damage map");

console.log("\nALL PASS (" + words + " chronicle words, " + cat.count + " catalog files)");
