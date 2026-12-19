#!/usr/bin/env node
// graph-audit-apply.js — apply safe audit fixes to the ship-lab Mosan graph. (mosan: p_mxrdl1mq_757c0c)
// Run: node mcp/graph-audit-apply.js [--dry-run]
// Safe fixes applied:
//   F1: delete all 'mentions' edges (regex artifacts, no target).
//   F3: delete old nodify leftovers (1 resource-file + cordrazine resource-sections).
// Other findings (F2, F4, F5, F7, F8, F9) require manual review and are NOT auto-applied.
// Never edits skill files or mcp/mosan/. Backs up DB first (caller's responsibility).
"use strict";

const fs = require("fs");
const path = require("path");
const store = require("./mosan/store.js");

const ROOT = path.resolve(__dirname, "..");
const DRY_RUN = process.argv.includes("--dry-run");

function openDb() {
  const dbPath = store.dbPath();
  if (!fs.existsSync(dbPath)) throw new Error("DB not found: " + dbPath);
  const { DatabaseSync } = require("node:sqlite");
  const d = new DatabaseSync(dbPath);
  d.exec("PRAGMA busy_timeout=5000");
  return { d, dbPath };
}

function main() {
  const { d, dbPath } = openDb();
  const slug = store.slugOf("shiplab");
  const report = { dry_run: DRY_RUN, db: dbPath, applied: [], skipped: [] };

  try {
    // ---- F1: delete all mentions edges ----
    const mentionsCount = d.prepare("SELECT COUNT(*) c FROM edges WHERE project=? AND rel='mentions'").get(slug).c;
    report.mentions_before = mentionsCount;

    // ---- F3: old nodify leftovers ----
    const OLD_NODIFY_IDS = ["n_mxoesfjj_dbc3a9", "n_mxoesfjb_2af694", "n_mxoesfjd_b642b2", "n_mxoesfje_be5e6b", "n_mxoesfjf_f4e9d2", "n_mxoesfjg_e2b782", "n_mxoesfjh_e8e5f9"];
    const oldNodeIds = [];
    for (const id of OLD_NODIFY_IDS) {
      const exists = d.prepare("SELECT id FROM nodes WHERE project=? AND id=?").get(slug, id);
      if (exists) oldNodeIds.push(id);
    }
    report.old_nodify_nodes = oldNodeIds.length;

    if (DRY_RUN) {
      console.log(JSON.stringify(report, null, 2));
      console.log("DRY RUN: no changes made.");
      return;
    }

    // Apply in one transaction
    d.exec("BEGIN IMMEDIATE");
    try {
      // F1
      const mDel = d.prepare("DELETE FROM edges WHERE project=? AND rel='mentions'").run(slug);
      report.applied.push({ fix: "F1", action: "delete mentions edges", count: mDel.changes });

      // F3: delete edges, tags, then nodes for old nodify leftovers
      let edgesDeleted = 0, tagsDeleted = 0, nodesDeleted = 0;
      for (const id of oldNodeIds) {
        const e = d.prepare("DELETE FROM edges WHERE project=? AND (src=? OR dst=?)").run(slug, id, id);
        edgesDeleted += e.changes;
        const t = d.prepare("DELETE FROM tags WHERE project=? AND node_id=?").run(slug, id);
        tagsDeleted += t.changes;
        const n = d.prepare("DELETE FROM nodes WHERE project=? AND id=?").run(slug, id);
        nodesDeleted += n.changes;
      }
      report.applied.push({ fix: "F3", action: "delete old nodify nodes", nodes: nodesDeleted, edges: edgesDeleted, tags: tagsDeleted });

      // Verify newer graphify node still exists
      const newer = d.prepare("SELECT id FROM nodes WHERE project=? AND type='node' AND kind='resource-file-graph' AND json_extract(body,'$.meta.path')='skill/references/mods/stsa/clusters/c1-cordrazine.md'").get(slug);
      if (!newer) throw new Error("Newer graphify node for c1-cordrazine.md not found; aborting F3");
      report.newer_node_verified = newer.id;

      d.exec("COMMIT");
    } catch (e) {
      d.exec("ROLLBACK");
      throw e;
    }

    // Verify
    const mentionsAfter = d.prepare("SELECT COUNT(*) c FROM edges WHERE project=? AND rel='mentions'").get(slug).c;
    const nodesAfter = d.prepare("SELECT COUNT(*) c FROM nodes WHERE project=?").get(slug).c;
    report.mentions_after = mentionsAfter;
    report.nodes_after = nodesAfter;
    report.skipped = ["F2 (path retarget)", "F4 (add edges to no-edge nodes)", "F5 (re-run graphify)", "F7 (unlinked rules)", "F8 (unlinked note-like)", "F9 (proposals/questions)"];

    // Write receipt
    const receiptPath = path.join(ROOT, "plan", "mosan-audit", "applied-" + new Date().toISOString().slice(0, 10) + ".json");
    fs.writeFileSync(receiptPath, JSON.stringify(report, null, 2));
    console.log(JSON.stringify(report, null, 2));
    console.log("Receipt written: " + receiptPath);
  } finally {
    d.close();
  }
}

main();
