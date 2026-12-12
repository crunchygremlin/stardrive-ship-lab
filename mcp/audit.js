#!/usr/bin/env node
// audit.js — lab-core SPEC §8 instrument for the ship lab.
// Run: node mcp/audit.js [--append]
// Exit: 0 GREEN/AMBER, 2 RED (deep-evaluation trigger).
"use strict";
const fs = require("fs");
const path = require("path");
const catalog = require("./catalog.js");

const ROOT = catalog.skillRoot("");
const META = path.join(ROOT, "references", "meta");
const RUNS = path.join(META, "runs");
const read = (p) => fs.readFileSync(p, "utf8");
const exists = (p) => fs.existsSync(p);

// Pure trigger: results = [{id, pass:"A"|"B", ok}], prevFailing = [ids last run]
// RED if same id failed last run, any B fail, or >=2 A fails. AMBER if exactly 1 A fail.
function verdict(results, prevFailing) {
  const prev = new Set(prevFailing || []);
  const fails = results.filter((r) => !r.ok);
  const aFails = fails.filter((r) => r.pass === "A");
  const bFails = fails.filter((r) => r.pass === "B");
  const repeated = fails.filter((r) => prev.has(r.id));
  let state = "GREEN";
  if (bFails.length || aFails.length >= 2 || repeated.length) state = "RED";
  else if (aFails.length === 1) state = "AMBER";
  return { state, failing: fails.map((r) => r.id),
    aPass: results.filter((r) => r.pass === "A" && r.ok).length,
    aTotal: results.filter((r) => r.pass === "A").length,
    bPass: results.filter((r) => r.pass === "B" && r.ok).length,
    bTotal: results.filter((r) => r.pass === "B").length };
}

function prevFailingFromLog(auditText) {
  const rows = auditText.split("\n").filter((l) => /^\| \d{4}-\d{2}-\d{2} \|/.test(l));
  if (!rows.length) return [];
  const cells = rows[rows.length - 1].split("|").map((s) => s.trim());
  const ids = (cells[5] || "").split(",").map((s) => s.trim()).filter(Boolean);
  return ids.includes("—") ? [] : ids;
}

function checks() {
  const out = [];
  const push = (id, pass, ok, detail) => out.push({ id, pass, ok: !!ok, detail: detail || "" });
  const chron = path.join(META, "chronicle.md");
  // A1 chronicle budget
  if (exists(chron)) {
    const w = read(chron).trim().split(/\s+/).filter(Boolean).length;
    push("A1", "A", w <= 320, w + " words");
  } else push("A1", "A", false, "missing");
  // A2 artefacts
  push("A2", "A", exists(path.join(META, "attempt-index.md")) && exists(path.join(META, "lockbox.md")) && exists(RUNS),
    "attempt-index/lockbox/runs");
  // ledgers + rows
  const ledgers = exists(RUNS) ? fs.readdirSync(RUNS).filter((f) => f.endsWith(".ledger.md")) : [];
  const idxPath = path.join(META, "attempt-index.md");
  const idx = exists(idxPath) ? read(idxPath) : "";
  const rows = idx.split("\n").filter((l) => /^\| \d{4}-\d{2}-\d{2} \|/.test(l));
  // A3 phases
  const phasesOk = ledgers.length > 0 && ledgers.every((f) =>
    ["Phase 1", "Phase 2", "Phase 3", "Phase 4"].every((p) => read(path.join(RUNS, f)).includes(p)));
  push("A3", "A", phasesOk, ledgers.length + " ledgers");
  // A4 evidence paths in rows resolve (relative to meta/, or skill root)
  let a4ok = rows.length > 0;
  for (const row of rows) {
    const cells = row.split("|").map((s) => s.trim());
    for (const m of (cells[8] || "").matchAll(/`([^`]+)`/g)) {
      const rel = m[1].split(/\s/)[0];
      if (/^(keeps|drops|OPEN|superseded)/.test(rel)) continue;
      const cands = [path.join(META, rel), path.join(ROOT, rel), path.join(ROOT, "references", rel)];
      if (!rel.includes("/") || rel.startsWith("runs/") || rel.startsWith("references/")) {
        if (!cands.some(exists)) { a4ok = false; }
      }
    }
  }
  push("A4", "A", a4ok, rows.length + " rows");
  // A5 SKILL.md meta citations resolve
  const skill = read(path.join(ROOT, "SKILL.md"));
  const cites = [...skill.matchAll(/references\/meta\/([\w./*-]+)/g)].map((m) => m[1]);
  const a5ok = cites.every((c) => c.includes("*") || exists(path.join(META, c)));
  push("A5", "A", a5ok, [...new Set(cites)].join(";"));
  // A6 catalog pool/sections
  const cat = catalog.buildCatalog(ROOT);
  const a6ok = cat.entries.every((e) => ["T0", "T1", "T2"].includes(e.pool) && Array.isArray(e.sections));
  push("A6", "A", a6ok, cat.count + " entries");
  // B1 every row pairs with a ledger (named in evidence cell) or a source in SKILL/evidence/cluster
  const b1ok = rows.length > 0 && rows.every((r) => /runs\/[\w.-]+\.ledger\.md|SKILL\.md|evidence\.md|c11-|cluster/.test(r));
  push("B1", "B", b1ok, rows.length + " rows");
  // B2 every row has a verdict word (keeps/drops/OPEN/superseded)
  push("B2", "B", rows.length > 0 && rows.every((r) => /keeps|drops|OPEN|superseded/.test(r)), "verdicts present");
  // B3 lockbox queries only at sign-off: no tuning query rows with dates in log section is fragile;
  // proxy: lockbox file exists and sign-off table header present, and no ledger mentions scoring lockbox for tuning.
  const lock = exists(path.join(META, "lockbox.md")) ? read(path.join(META, "lockbox.md")) : "";
  const tuningHit = ledgers.some((f) => /lockbox/i.test(read(path.join(RUNS, f))) && /tuning.*scored|scored.*lockbox.*tun/i.test(read(path.join(RUNS, f))));
  push("B3", "B", lock.includes("Sign-off queries") && !tuningHit, "sign-off table present");
  // B4 compaction reload path (lab-core SPEC §9): sentinel + reload section in SKILL.md,
  // and the sentinel string pinned in the test so the pair cannot drift apart silently.
  const hasSentinel = skill.includes("SENTINEL: SHIPLAB-MCP-v1") && skill.includes("Reload on compaction");
  const testPath = path.join(__dirname, "test-lab-core.js");
  const testPins = exists(testPath) && read(testPath).includes("SHIPLAB-MCP-v1");
  push("B4", "B", hasSentinel && testPins, "sentinel+reload in SKILL.md, pinned in test-lab-core.js");
  return out;
}

function main() {
  const append = process.argv.includes("--append");
  const auditPath = path.join(META, "audit.md");
  const auditText = exists(auditPath) ? read(auditPath) : "";
  const results = checks();
  const v = verdict(results, prevFailingFromLog(auditText));
  const date = new Date().toISOString().slice(0, 10);
  const line = `| ${date} | ${v.state} | ${v.aPass}/${v.aTotal} | ${v.bPass}/${v.bTotal} | ${v.failing.length ? v.failing.join(",") : "—"} | ${append ? "audit.js" : "dry run"} |`;
  for (const r of results) console.log(`${r.ok ? "ok" : "FAIL"} ${r.id} [${r.pass}] ${r.detail}`);
  console.log(`VERDICT ${v.state} A:${v.aPass}/${v.aTotal} B:${v.bPass}/${v.bTotal} failing=${v.failing.join(",") || "none"}`);
  if (append) {
    if (!auditText.includes("## Log")) { console.error("no ## Log section in audit.md"); process.exit(1); }
    fs.appendFileSync(auditPath, line + "\n");
    console.log("appended: " + line);
  }
  process.exit(v.state === "RED" ? 2 : 0);
}

if (require.main === module) main();
module.exports = { verdict, checks, prevFailingFromLog };
