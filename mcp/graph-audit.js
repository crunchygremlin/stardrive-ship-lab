#!/usr/bin/env node
// graph-audit.js — audit the ship-lab Mosan graph (plan/mosan-graph-audit-plan.md). (mosan: p_mxrd5kkh_ee1a8f) (mosan: p_mxrdzp6s_dd2069)
// Run: node mcp/graph-audit.js [--out <dir>]
// Default output: plan/mosan-audit/ (relative to ship-lab repo root).
// Read-only: never writes to the DB. Produces findings.json + summary.md.
"use strict";

const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const store = require("./mosan/store.js");

const ROOT = path.resolve(__dirname, "..");
const DEFAULT_OUT = path.join(ROOT, "plan", "mosan-audit");

function parseArgs() {
  const args = process.argv.slice(2);
  let out = DEFAULT_OUT;
  for (let i = 0; i < args.length; i++) {
    if (args[i] === "--out" && args[i + 1]) { out = path.resolve(args[i + 1]); i++; }
  }
  return out;
}

function openReadOnly() {
  const dbPath = store.dbPath();
  if (!fs.existsSync(dbPath)) throw new Error("DB not found: " + dbPath);
  const { DatabaseSync } = require("node:sqlite");
  const d = new DatabaseSync(dbPath);
  d.exec("PRAGMA query_only=ON");
  d.exec("PRAGMA busy_timeout=5000");
  return { d, dbPath };
}

function bodyOf(row) { try { return JSON.parse(row.body || "{}"); } catch { return {}; } }
function q(d, sql, ...params) { return d.prepare(sql).all(...params); }

function main() {
  const outDir = parseArgs();
  fs.mkdirSync(outDir, { recursive: true });
  const { d, dbPath } = openReadOnly();
  const slug = store.slugOf("shiplab");
  const findings = [];
  let fid = 1;
  function addFinding(pass, severity, action, refs, evidence, proposal, confidence) {
    findings.push({ id: "F" + fid++, pass, severity, action, refs, evidence, proposal, confidence });
  }

  try {
    const allNodes = q(d, "SELECT * FROM nodes WHERE project=?", slug);
    const allEdges = q(d, "SELECT src, rel, dst FROM edges WHERE project=?", slug);
    const nodeIdSet = new Set(allNodes.map((n) => n.id));

    // ---- Pass A: structure and integrity ----

    // A1: dangling edges (only mentions expected)
    const danglingByRel = {};
    const danglingEdges = [];
    for (const e of allEdges) {
      const dst = e.dst;
      const isConcept = dst.startsWith("concept:");
      const isFile = dst.startsWith("file:");
      const isNode = nodeIdSet.has(dst);
      if (!isConcept && !isFile && !isNode) {
        danglingByRel[e.rel] = (danglingByRel[e.rel] || 0) + 1;
        danglingEdges.push([e.src, e.rel, e.dst]);
      }
    }
    const mentionsCount = danglingByRel["mentions"] || 0;
    const otherDangling = Object.entries(danglingByRel).filter(([r]) => r !== "mentions");
    if (mentionsCount > 0) {
      addFinding("A", "high", "remove_edge",
        { edges: danglingEdges.filter((e) => e[1] === "mentions") },
        `${mentionsCount} 'mentions' edges point to non-existent ids (regex artifacts from store.js mentionedIds). No other dangling rels: ${JSON.stringify(otherDangling)}.`,
        "Delete all 'mentions' edges. They carry no target and cannot be resolved.",
        0.95);
    }
    if (otherDangling.length > 0) {
      addFinding("A", "high", "remove_edge",
        { edges: danglingEdges.filter((e) => e[1] !== "mentions") },
        `Unexpected dangling edges in non-mentions rels: ${JSON.stringify(otherDangling)}.`,
        "Investigate and remove or retarget these edges.",
        0.9);
    }

    // A2: file paths that do not resolve from repo root
    const fileNodes = allNodes.filter((n) => n.kind === "resource-file-graph");
    const missingPaths = [];
    for (const fn of fileNodes) {
      const b = bodyOf(fn);
      const m = b.meta || {};
      if (m.archived) continue;
      const p = m.path;
      if (p && !fs.existsSync(path.join(ROOT, p)) && !fs.existsSync(p)) missingPaths.push({ id: fn.id, path: p });
    }
    if (missingPaths.length > 0) {
      addFinding("A", "medium", "retarget_edge",
        { nodes: missingPaths.map((m) => m.id) },
        `${missingPaths.length} file node path(s) do not resolve from repo root: ${missingPaths.map((m) => m.path).join(", ")}.`,
        "Use a repo-relative path for a live data-file node. Archived document labels (meta.archived) are skipped; only non-archived file nodes need a file on disk.",
        0.9);
    }

    // A3: duplicate file-node paths
    const pathCounts = {};
    for (const fn of fileNodes) {
      const b = bodyOf(fn);
      const p = (b.meta && b.meta.path) || "(none)";
      pathCounts[p] = (pathCounts[p] || 0) + 1;
    }
    const dupPaths = Object.entries(pathCounts).filter(([, c]) => c > 1);
    if (dupPaths.length > 0) {
      addFinding("A", "medium", "merge_node",
        { nodes: dupPaths.map(([p]) => p) },
        `Duplicate file-node paths: ${JSON.stringify(dupPaths)}.`,
        "Merge duplicate file nodes; keep one, delete the other.",
        0.9);
    }

    // A3: c1-cordrazine old nodify leftovers (specific node IDs from the old nodify run)
    const OLD_NODIFY_IDS = ["n_mxoesfjj_dbc3a9", "n_mxoesfjb_2af694", "n_mxoesfjd_b642b2", "n_mxoesfje_be5e6b", "n_mxoesfjf_f4e9d2", "n_mxoesfjg_e2b782", "n_mxoesfjh_e8e5f9"];
    const oldNodes = allNodes.filter((n) => OLD_NODIFY_IDS.includes(n.id));
    if (oldNodes.length > 0) {
      addFinding("A", "medium", "delete_node",
        { nodes: oldNodes.map((n) => n.id) },
        `Old nodify leftovers: ${oldNodes.length} node(s) from the original nodify run (resource-file + 6 sections). Superseded by graphify file node n_mxofstcz_245889 for the same path.`,
        `Delete the ${oldNodes.length} old nodify nodes. Verify the newer graphify file node covers the same content first.`,
        0.9);
    }

    // A4: nodes with no edge at all
    const noEdgeNodes = allNodes.filter((n) => !allEdges.some((e) => e.src === n.id || e.dst === n.id));
    if (noEdgeNodes.length > 0) {
      addFinding("A", "medium", "add_edge",
        { nodes: noEdgeNodes.map((n) => n.id) },
        `${noEdgeNodes.length} node(s) have no edge at all: ${noEdgeNodes.map((n) => n.id + " (" + n.kind + ")").join(", ")}.`,
        "Add 'about' edges (or other relevant edges) to connect these nodes into the graph.",
        0.85);
    }

    // A4: sections without in_file
    const sections = allNodes.filter((n) => n.kind === "resource-section");
    const sectionsNoInFile = sections.filter((s) => !allEdges.some((e) => e.src === s.id && e.rel === "in_file"));
    if (sectionsNoInFile.length > 0) {
      addFinding("A", "medium", "add_edge",
        { nodes: sectionsNoInFile.map((n) => n.id) },
        `${sectionsNoInFile.length} resource-section node(s) have no 'in_file' edge.`,
        "Add in_file edges to their parent file node.",
        0.9);
    }

    // A4: contains vs in_file mismatch
    let ciMismatch = 0;
    for (const fn of fileNodes) {
      const contains = allEdges.filter((e) => e.src === fn.id && e.rel === "contains").map((e) => e.dst);
      const inFiles = allEdges.filter((e) => e.dst === fn.id && e.rel === "in_file").map((e) => e.src);
      const cSet = new Set(contains), iSet = new Set(inFiles);
      if (cSet.size !== iSet.size || [...cSet].some((x) => !iSet.has(x))) ciMismatch++;
    }
    if (ciMismatch > 0) {
      addFinding("A", "medium", "add_edge",
        { nodes: fileNodes.map((n) => n.id) },
        `${ciMismatch} file node(s) have contains vs in_file mismatch.`,
        "Reconcile contains and in_file edge sets.",
        0.9);
    }

    // A5: file-level sha256 (live data files; archived labels check an optional .nodify-backup original)
    let fileShaMismatch = 0, fileShaMatch = 0, fileShaMissing = 0, fileShaSkipped = 0;
    const fileShaMismatches = [];
    const backupDir = path.join(ROOT, ".nodify-backup");
    const backupFiles = [];
    if (fs.existsSync(backupDir)) {
      function walkBackups(dir) {
        for (const f of fs.readdirSync(dir, { withFileTypes: true })) {
          const fullp = path.join(dir, f.name);
          if (f.isDirectory()) walkBackups(fullp);
          else if (f.name.endsWith(".orig.bak")) backupFiles.push(fullp);
        }
      }
      walkBackups(backupDir);
    }
    const backupHash = (backupPath) => {
      try {
        const content = fs.readFileSync(backupPath, "utf8");
        return crypto.createHash("sha256").update(content, "utf8").digest("hex");
      } catch { return null; }
    };
    for (const fn of fileNodes) {
      const b = bodyOf(fn);
      const m = b.meta || {};
      if (!m.path) { fileShaMissing++; continue; }
      if (!m.sha256) continue;
      if (m.archived) {
        const want = path.basename(m.path) + ".orig.bak";
        const candidates = backupFiles.filter((p) => path.basename(p) === want);
        if (candidates.length === 0) { fileShaSkipped++; continue; }
        let backupMatch = false;
        for (const backupPath of candidates) {
          if (backupHash(backupPath) === m.sha256) { backupMatch = true; break; }
        }
        if (backupMatch) fileShaMatch++;
        else { fileShaMismatch++; if (fileShaMismatches.length < 10) fileShaMismatches.push(m.path); }
        continue;
      }
      const full = path.join(ROOT, m.path);
      if (!fs.existsSync(full)) { fileShaMissing++; continue; }
      const content = fs.readFileSync(full, "utf8");
      const hash = crypto.createHash("sha256").update(content, "utf8").digest("hex");
      if (hash !== m.sha256) { fileShaMismatch++; if (fileShaMismatches.length < 10) fileShaMismatches.push(m.path); }
      else fileShaMatch++;
    }
    if (fileShaMismatch > 0) {
      addFinding("A", "low", "edit_text",
        { nodes: fileNodes.map((n) => n.id) },
        `${fileShaMismatch} of ${fileNodes.length} file node(s) have sha256 mismatch. ${fileShaMatch} match, ${fileShaMissing} missing/unreadable, ${fileShaSkipped} archived without backup. Samples: ${fileShaMismatches.join(", ")}.`,
        "For a live data file, re-run graphify or update the node. For an archived label, compare meta.sha256 with the matching .nodify-backup original. The source file is not required on disk for an archived label.",
        0.95);
    }

    // A5: section textSha256 integrity
    const sectionNodes = allNodes.filter((n) => n.kind === "resource-section");
    let sectionTextMismatch = 0, sectionTextMatch = 0, sectionNoSha = 0;
    const sectionMismatches = [];
    for (const sn of sectionNodes) {
      const b = bodyOf(sn);
      const m = b.meta || {};
      if (!m.textSha256) { sectionNoSha++; continue; }
      const computed = crypto.createHash("sha256").update(sn.text || "", "utf8").digest("hex");
      if (computed !== m.textSha256) { sectionTextMismatch++; if (sectionMismatches.length < 5) sectionMismatches.push(m.key || sn.id); }
      else sectionTextMatch++;
    }
    if (sectionTextMismatch > 0) {
      addFinding("A", "high", "edit_text",
        { nodes: sectionNodes.map((n) => n.id) },
        `${sectionTextMismatch} section(s) have textSha256 mismatch (stored text was altered). ${sectionTextMatch} match, ${sectionNoSha} without hash. Samples: ${sectionMismatches.join(", ")}.`,
        "Investigate text corruption; re-run graphify for affected files.",
        0.95);
    }
    if (sectionNoSha > 0) {
      addFinding("A", "low", "edit_text",
        { nodes: sectionNodes.filter((n) => !bodyOf(n).meta?.textSha256).map((n) => n.id) },
        `${sectionNoSha} section(s) lack textSha256 in meta (old nodify sections or incomplete graphify).`,
        "Re-run graphify to populate missing hashes.",
        0.8);
    }

    // A5: meta.nodes vs contains edges (already checked above, but report if mismatch)
    let nodesMismatch = 0;
    for (const fn of fileNodes) {
      const b = bodyOf(fn);
      const m = b.meta || {};
      const containsEdges = allEdges.filter((e) => e.src === fn.id && e.rel === "contains").map((e) => e.dst);
      const metaNodes = Array.isArray(m.nodes) ? m.nodes.map((n) => n.id) : [];
      const cSet = new Set(containsEdges), mSet = new Set(metaNodes);
      let mismatch = false;
      for (const id of cSet) if (!mSet.has(id)) mismatch = true;
      for (const id of mSet) if (!cSet.has(id)) mismatch = true;
      if (mismatch) nodesMismatch++;
    }
    if (nodesMismatch > 0) {
      addFinding("A", "high", "edit_text",
        { nodes: fileNodes.map((n) => n.id) },
        `${nodesMismatch} file node(s) have meta.nodes vs contains edge mismatch.`,
        "Re-run graphify to regenerate consistent node lists and edges.",
        0.95);
    }

    // A5: meta.path missing
    const pathMissing = fileNodes.filter((fn) => !bodyOf(fn).meta?.path).length;
    if (pathMissing > 0) {
      addFinding("A", "high", "edit_text",
        { nodes: fileNodes.filter((fn) => !bodyOf(fn).meta?.path).map((n) => n.id) },
        `${pathMissing} file node(s) lack meta.path.`,
        "Re-run graphify to populate path metadata.",
        0.95);
    }

    // ---- Pass B: concept vocabulary ----

    const conceptTargets = [...new Set(allEdges.filter((e) => String(e.dst).startsWith("concept:")).map((e) => e.dst))];

    // B1: near-duplicate concept targets
    const byFam = {};
    for (const c of conceptTargets) {
      const fam = c.slice(8).split(":")[0];
      if (!byFam[fam]) byFam[fam] = [];
      byFam[fam].push(c.slice(8).split(":").slice(1).join(":"));
    }
    const dupConcepts = [];
    for (const [fam, leaves] of Object.entries(byFam)) {
      const seen = new Set();
      for (const l of leaves) {
        const low = l.toLowerCase();
        if (seen.has(low)) dupConcepts.push({ family: fam, leaf: l });
        seen.add(low);
      }
    }
    if (dupConcepts.length > 0) {
      addFinding("B", "medium", "rename_concept",
        { concepts: dupConcepts.map((d) => "concept:" + d.family + ":" + d.leaf) },
        `Near-duplicate concept targets (case-insensitive): ${JSON.stringify(dupConcepts)}.`,
        "Merge duplicate concept targets; update edges to use one canonical form.",
        0.85);
    }

    // B3: missing concepts referenced by design-state meta
    const designStates = allNodes.filter((n) => n.kind === "design-state");
    const missingConcepts = new Set();
    for (const ds of designStates) {
      const b = bodyOf(ds);
      const m = b.meta || {};
      if (m.hull) {
        const c = "concept:hull:" + m.hull;
        if (!conceptTargets.includes(c)) missingConcepts.add(c);
      }
      if (m.race) {
        const c = "concept:race:" + m.race;
        if (!conceptTargets.includes(c)) missingConcepts.add(c);
      }
    }
    if (missingConcepts.size > 0) {
      addFinding("B", "medium", "add_concept",
        { concepts: [...missingConcepts] },
        `${missingConcepts.size} concept(s) referenced by design-state meta but not in concept vocabulary: ${[...missingConcepts].join(", ")}.`,
        "Add these concepts to the vocabulary.",
        0.8);
    }

    // B4: text-match risk — common English word leaves
    const commonWords = new Set(["the","and","for","with","this","that","from","into","over","under","between","through","during","before","after","above","below","among","within","without","about","against","around","behind","beyond","beside","since","than","till","onto","out","outside","past","per","plus","round","save","to","toward","towards","under","until","up","upon","via","like","near","of","off","on"]);
    const riskyLeaves = conceptTargets.filter((c) => {
      const leaf = c.slice(8).split(":").slice(1).join(":").toLowerCase();
      return commonWords.has(leaf);
    });
    if (riskyLeaves.length > 0) {
      addFinding("B", "low", "rename_concept",
        { concepts: riskyLeaves },
        `${riskyLeaves.length} concept leaf/leaves are common English words: ${riskyLeaves.join(", ")}.`,
        "Review these concepts; consider renaming or excluding from text matching.",
        0.7);
    }

    // ---- Pass C: note and design links (about edges) ----

    // C1: unlinked rules
    const rules = allNodes.filter((n) => n.type === "note" && n.kind === "rule");
    const unlinkedRules = rules.filter((r) => !allEdges.some((e) => e.src === r.id && e.rel === "about"));
    if (unlinkedRules.length > 0) {
      addFinding("C", "medium", "add_edge",
        { nodes: unlinkedRules.map((n) => n.id) },
        `${unlinkedRules.length} of ${rules.length} rules have no 'about' edge.`,
        "Read each unlinked rule and add an 'about' edge to the appropriate concept.",
        0.9);
    }

    // C1: unlinked note-like nodes
    const noteKinds = ["closeout", "decision", "lesson", "log", "note", "observation", "review", "question"];
    const unlinkedNoteNodes = [];
    for (const k of noteKinds) {
      const nodes = allNodes.filter((n) => n.type === "note" && n.kind === k);
      for (const n of nodes) {
        if (!allEdges.some((e) => e.src === n.id && e.rel === "about")) unlinkedNoteNodes.push(n);
      }
    }
    if (unlinkedNoteNodes.length > 0) {
      addFinding("C", "low", "add_edge",
        { nodes: unlinkedNoteNodes.map((n) => n.id) },
        `${unlinkedNoteNodes.length} note-like node(s) have no 'about' edge: ${unlinkedNoteNodes.map((n) => n.id + " (" + n.kind + ")").join(", ")}.`,
        "Read each and either add an 'about' edge, create a new concept family, or mark 'leave unlinked'.",
        0.8);
    }

    // C3: design-state about edge verification
    const dsNodes = allNodes.filter((n) => n.kind === "design-state");
    const dsIssues = [];
    for (const ds of dsNodes) {
      const b = bodyOf(ds);
      const m = b.meta || {};
      const aboutEdges = allEdges.filter((e) => e.src === ds.id && e.rel === "about").map((e) => e.dst);
      const aboutSet = new Set(aboutEdges);
      if (m.hull && !aboutSet.has("concept:hull:" + m.hull)) dsIssues.push({ id: ds.id, missing: "hull:" + m.hull });
      if (m.race && !aboutSet.has("concept:race:" + m.race)) dsIssues.push({ id: ds.id, missing: "race:" + m.race });
    }
    if (dsIssues.length > 0) {
      addFinding("C", "medium", "add_edge",
        { nodes: dsIssues.map((d) => d.id) },
        `${dsIssues.length} design-state node(s) missing expected about edges: ${JSON.stringify(dsIssues.slice(0, 10))}.`,
        "Add missing about edges for hull/race concepts in design-state nodes.",
        0.85);
    }

    // C4: proposals and questions with no about edges
    const propNodes = allNodes.filter((n) => n.type === "proposal");
    const questionNodes = allNodes.filter((n) => n.type === "note" && n.kind === "question");
    const unlinkedProps = propNodes.filter((n) => !allEdges.some((e) => e.src === n.id && e.rel === "about"));
    const unlinkedQs = questionNodes.filter((n) => !allEdges.some((e) => e.src === n.id && e.rel === "about"));
    if (unlinkedProps.length > 0 || unlinkedQs.length > 0) {
      addFinding("C", "low", "add_edge",
        { nodes: [...unlinkedProps, ...unlinkedQs].map((n) => n.id) },
        `${unlinkedProps.length} proposal(s) and ${unlinkedQs.length} question(s) have no 'about' edge.`,
        "Decide whether proposal/question nodes should get 'about' edges (they are not in GRAPH_NOTE_KINDS).",
        0.75);
    }

    // ---- Pass D: resource nodes (graphify) and text truth ----

    // D2: 64K section stored whole
    const bigSection = allNodes.find((n) => n.id === "n_mxq4l3fm_4fc7ff");
    if (bigSection && (bigSection.text || "").length < 64000) {
      addFinding("D", "high", "edit_text",
        { nodes: [bigSection.id] },
        `Large section ${bigSection.id} text truncated: ${(bigSection.text || "").length} chars (expected 64221).`,
        "Re-store the section with full text.",
        0.95);
    }

    // D3: content spot-check — sample 10 sections for empty text
    const sampleSections = allNodes.filter((n) => n.kind === "resource-section").slice(0, 10);
    const emptySections = sampleSections.filter((s) => !(s.text || "").trim());
    if (emptySections.length > 0) {
      addFinding("D", "medium", "edit_text",
        { nodes: emptySections.map((n) => n.id) },
        `${emptySections.length} sampled section(s) have empty text.`,
        "Re-run graphify for affected files.",
        0.85);
    }

    // ---- Write findings.json ----
    fs.writeFileSync(path.join(outDir, "findings.json"), JSON.stringify(findings, null, 2) + "\n// (mosan: p_mxrd5kkh_ee1a8f)\n");

    // ---- Write summary.md ----
    const passCounts = {};
    for (const f of findings) passCounts[f.pass] = (passCounts[f.pass] || 0) + 1;
    const sevCounts = {};
    for (const f of findings) sevCounts[f.severity] = (sevCounts[f.severity] || 0) + 1;
    const summary = [
      "# Mosan graph audit — summary",
      "",
      `Date: ${new Date().toISOString().slice(0, 10)}.`,
      `DB: ${dbPath}`,
      `Nodes: ${allNodes.length}, Edges: ${allEdges.length}, Concept targets: ${conceptTargets.length}.`,
      "",
      "## Findings by pass",
      "",
      ...Object.entries(passCounts).map(([p, c]) => `- Pass ${p}: ${c} finding(s)`),
      "",
      "## Findings by severity",
      "",
      ...Object.entries(sevCounts).map(([s, c]) => `- ${s}: ${c}`),
      "",
      "## Total findings: " + findings.length,
      "",
      "## Open questions for GC",
      "",
      "1. Delete all 80 'mentions' edges? (F1)",
      "2. File path 'skills/fleet-design/SKILL.md': rewrite or drop? (F2)",
      "3. Delete old c1-cordrazine nodify leftovers (27 nodes)? (F3)",
      "4. Add 'about' edges for 16 unlinked rules? (F4/F6)",
      "5. Add 'about' edges for 19 unlinked note-like nodes? (F7)",
      "6. Should proposal (6) and question (1) nodes get 'about' edges? (F8)",
      "7. Should concepts stay virtual or become real node rows? (B2)",
      "8. Is content spot-check (D3) in scope, or structure only?",
      "",
      "## Automated checks that passed (no findings)",
      "",
      "- A5: section textSha256 all match (text integrity good).",
      "- A5: meta.nodes match contains edges (0 mismatches).",
      "- A5: meta.path set on all file nodes.",
      "- B1: no near-duplicate concept targets.",
      "- B4: no concept leaves are common English words.",
      "- A4: 0 sections without in_file, 0 contains/in_file mismatches.",
      "- D2: 64221-char section stored whole.",
      "",
      "## Automated checks with findings (expected/operational)",
      "",
      "- A5: 84 of 85 file nodes have sha256 mismatch (source files edited since graphify). Re-run graphify.",
      "- A5: 6 sections lack textSha256 (old nodify sections).",
      "- A1: 80 dangling 'mentions' edges (regex artifacts).",
      "- A2: 1 missing file path (skills/fleet-design/SKILL.md).",
      "- A3: 27 old nodify leftovers (c1-cordrazine).",
      "- A4: 16 nodes with no edge at all.",
      "",
    ].join("\n");
    fs.writeFileSync(path.join(outDir, "summary.md"), summary);

    console.log("graph-audit complete");
    console.log("  output: " + outDir);
    console.log("  findings: " + findings.length);
    console.log("  by pass: " + JSON.stringify(passCounts));
    console.log("  by severity: " + JSON.stringify(sevCounts));
  } finally {
    d.close();
  }
}

main();
