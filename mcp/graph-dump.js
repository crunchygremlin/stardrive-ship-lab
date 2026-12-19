#!/usr/bin/env node
// graph-dump.js — read-only dump of the ship-lab Mosan graph for GC audit review. (mosan: p_mxrd5kkh_ee1a8f)
// Run: node mcp/graph-dump.js [--out <dir>]
// Default output: plan/mosan-audit/ (relative to ship-lab repo root).
// Never writes to the DB. Opens it read-only (PRAGMA query_only=ON).
// Produces: index.json, concepts.json, notes.json, edges.json, noise.json,
// and files/<safe-path>.json (one per resource-file-graph node).
"use strict";

const fs = require("fs");
const path = require("path");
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

function safePath(p) {
  return String(p || "").replace(/[^A-Za-z0-9._-]/g, "_");
}

function parseBody(row) {
  let b = {};
  try { b = JSON.parse(row.body || "{}"); } catch { b = {}; }
  if (row.model && !b.model) b.model = row.model;
  return b;
}

function conceptFamily(dst) {
  const s = String(dst || "");
  if (s.indexOf("concept:") !== 0) return null;
  const rest = s.slice(8);
  const idx = rest.indexOf(":");
  return idx === -1 ? rest : rest.slice(0, idx);
}

function main() {
  const outDir = parseArgs();
  fs.mkdirSync(outDir, { recursive: true });
  const filesDir = path.join(outDir, "files");
  fs.mkdirSync(filesDir, { recursive: true });

  const { d, dbPath } = openReadOnly();
  const slug = store.slugOf("shiplab");
  const stat = fs.statSync(dbPath);

  try {
    // ---- nodes ----
    const nodeRows = d.prepare("SELECT * FROM nodes WHERE project=? ORDER BY seq ASC").all(slug);
    const allNodes = nodeRows.map((r) => {
      const b = parseBody(r);
      return { row: r, body: b };
    });

    // ---- tags ----
    const tagRows = d.prepare("SELECT node_id, tag FROM tags WHERE project=? ORDER BY node_id, tag").all(slug);
    const tagsByNode = new Map();
    for (const t of tagRows) {
      if (!tagsByNode.has(t.node_id)) tagsByNode.set(t.node_id, []);
      tagsByNode.get(t.node_id).push(t.tag);
    }

    // ---- edges ----
    const edgeRows = d.prepare("SELECT src, rel, dst FROM edges WHERE project=? ORDER BY src, rel, dst").all(slug);

    // ---- index.json ----
    const kindCounts = {};
    for (const { row } of allNodes) {
      kindCounts[row.kind || "(null)"] = (kindCounts[row.kind || "(null)"] || 0) + 1;
    }
    const relCounts = {};
    for (const e of edgeRows) {
      relCounts[e.rel] = (relCounts[e.rel] || 0) + 1;
    }
    const conceptFamilyCounts = {};
    for (const e of edgeRows) {
      const fam = conceptFamily(e.dst);
      if (fam) conceptFamilyCounts[fam] = (conceptFamilyCounts[fam] || 0) + 1;
    }
    // distinct concept targets
    const conceptTargets = new Set();
    for (const e of edgeRows) {
      if (String(e.dst).indexOf("concept:") === 0) conceptTargets.add(e.dst);
    }
    const index = {
      db_path: dbPath,
      db_mtime: stat.mtime.toISOString(),
      dump_time: new Date().toISOString(),
      project: "shiplab",
      slug,
      totals: {
        nodes: allNodes.length,
        edges: edgeRows.length,
        tags: tagRows.length,
        distinct_concept_targets: conceptTargets.size,
      },
      nodes_by_kind: kindCounts,
      edges_by_rel: relCounts,
      concept_targets_by_family: conceptFamilyCounts,
    };
    fs.writeFileSync(path.join(outDir, "index.json"), JSON.stringify(index, null, 2));

    // ---- concepts.json ----
    // all concept targets with link counts and example source nodes
    const conceptLinks = new Map(); // concept -> { count, exampleSrcs: Set }
    for (const e of edgeRows) {
      if (String(e.dst).indexOf("concept:") !== 0) continue;
      if (!conceptLinks.has(e.dst)) conceptLinks.set(e.dst, { count: 0, srcs: new Set() });
      const c = conceptLinks.get(e.dst);
      c.count++;
      c.srcs.add(e.src);
    }
    // also check incoming edges to concept (src is concept?) - no, concepts are dst only
    const conceptsArr = [...conceptLinks.entries()]
      .map(([concept, info]) => ({
        concept,
        family: conceptFamily(concept),
        link_count: info.count,
        example_sources: [...info.srcs].slice(0, 5),
      }))
      .sort((a, b) => b.link_count - a.link_count || a.concept.localeCompare(b.concept));
    fs.writeFileSync(path.join(outDir, "concepts.json"), JSON.stringify(conceptsArr, null, 2));

    // ---- edges.json (all except mentions) ----
    const keptEdges = edgeRows
      .filter((e) => e.rel !== "mentions")
      .map((e) => ({ src: e.src, rel: e.rel, dst: e.dst }));
    fs.writeFileSync(path.join(outDir, "edges.json"), JSON.stringify(keptEdges, null, 2));

    // ---- noise.json (mentions + any other excluded rows) ----
    const mentionsEdges = edgeRows
      .filter((e) => e.rel === "mentions")
      .map((e) => ({ src: e.src, rel: e.rel, dst: e.dst }));
    // "other excluded rows": edges whose src or dst doesn't exist in nodes
    const nodeIdSet = new Set(allNodes.map((n) => n.row.id));
    const danglingEdges = edgeRows
      .filter((e) => e.rel !== "mentions")
      .filter((e) => !nodeIdSet.has(e.src) || (!nodeIdSet.has(e.dst) && !String(e.dst).startsWith("concept:") && !String(e.dst).startsWith("file:")))
      .map((e) => ({ src: e.src, rel: e.rel, dst: e.dst }));
    const noise = {
      mentions: mentionsEdges,
      mentions_count: mentionsEdges.length,
      dangling_non_mentions: danglingEdges,
      dangling_non_mentions_count: danglingEdges.length,
    };
    fs.writeFileSync(path.join(outDir, "noise.json"), JSON.stringify(noise, null, 2));

    // ---- notes.json (non-resource nodes) ----
    const RESOURCE_KINDS = new Set(["resource-file-graph", "resource-section", "resource-file"]);
    const notesArr = allNodes
      .filter(({ row }) => !RESOURCE_KINDS.has(row.kind))
      .map(({ row, body }) => {
        const tags = tagsByNode.get(row.id) || body.tags || [];
        return {
          id: row.id,
          kind: row.kind,
          title: (body.meta && body.meta.title) || null,
          text: row.text || "",
          tags: Array.isArray(tags) ? tags : [],
          files: Array.isArray(body.files) ? body.files : [],
          model: row.model || body.model || null,
          meta: body.meta || null,
          created: row.created,
          updated: row.updated,
        };
      });
    fs.writeFileSync(path.join(outDir, "notes.json"), JSON.stringify(notesArr, null, 2));

    // ---- files/<path>.json (one per resource-file-graph node) ----
    const fileNodes = allNodes.filter(({ row }) => row.kind === "resource-file-graph");
    // children edges: in_file
    const inEdgesByDst = new Map();
    for (const e of edgeRows) {
      if (e.rel !== "in_file") continue;
      if (!inEdgesByDst.has(e.dst)) inEdgesByDst.set(e.dst, []);
      inEdgesByDst.get(e.dst).push(e.src);
    }
    // all edges grouped by src for section nodes
    const edgesBySrc = new Map();
    for (const e of edgeRows) {
      if (!edgesBySrc.has(e.src)) edgesBySrc.set(e.src, []);
      edgesBySrc.get(e.src).push({ rel: e.rel, dst: e.dst });
    }
    const nodeById = new Map(allNodes.map(({ row, body }) => [row.id, { row, body }]));

    for (const { row: fRow, body: fBody } of fileNodes) {
      const fPath = (fBody.meta && fBody.meta.path) || null;
      const safe = safePath(fPath || fRow.id);
      const childIds = inEdgesByDst.get(fRow.id) || [];
      // order by meta.nodes then seq
      const order = (fBody.meta && Array.isArray(fBody.meta.nodes)) ? fBody.meta.nodes.map((m) => m.id) : [];
      const orderedChildIds = [
        ...order.filter((id) => childIds.includes(id)),
        ...childIds.filter((id) => !order.includes(id)),
      ];
      const children = orderedChildIds
        .map((cid) => {
          const info = nodeById.get(cid);
          if (!info) return null;
          return {
            id: info.row.id,
            kind: info.row.kind,
            title: (info.body.meta && info.body.meta.title) || null,
            text: info.row.text || "",
            meta: info.body.meta || null,
            edges: edgesBySrc.get(cid) || [],
          };
        })
        .filter(Boolean);
      const fileChunk = {
        file_path: fPath,
        file_node: {
          id: fRow.id,
          kind: fRow.kind,
          text: fRow.text || "",
          meta: fBody.meta || null,
          edges: edgesBySrc.get(fRow.id) || [],
        },
        section_count: children.length,
        sections: children,
      };
      fs.writeFileSync(path.join(filesDir, safe + ".json"), JSON.stringify(fileChunk, null, 2));
    }

    // ---- summary to stdout ----
    console.log("graph-dump complete");
    console.log("  output: " + outDir);
    console.log("  nodes: " + allNodes.length);
    console.log("  edges: " + edgeRows.length + " (kept: " + keptEdges.length + ", mentions: " + mentionsEdges.length + ")");
    console.log("  concept targets: " + conceptTargets.size);
    console.log("  file nodes: " + fileNodes.length);
    console.log("  non-resource (notes): " + notesArr.length);
  } finally {
    d.close();
  }
}

main();
