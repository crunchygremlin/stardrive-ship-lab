#!/usr/bin/env node
// content-tree-nodes.js — create/refresh the Mosan directory nodes for the
// content/ tree of the ship lab (project shiplab).
//
// One node per directory level:
//   content/                                  root
//   content/vanilla/, content/stsa/           content folders
//   content/<content>/<race>/                 race folders
//   content/<content>/<race>/<folder>/designs/ships/   design folders (leaf)
//
// Edges: parent -contains-> child. Each node has a file edge to its directory
// (files: [path], meta.path) and tags: directory, structure, shiplab path,
// content:<content>, race:<race>, cluster:<folder>|role:<folder>.
// Re-running updates nodes in place by meta.path (stable ids).
//
// Usage: node scripts/tools/content-tree-nodes.js [--dry-run]

"use strict";

const fs = require("fs");
const path = require("path");
const store = require("../../mcp/mosan/store.js");
const { DatabaseSync } = require("node:sqlite");

const PROJECT = "shiplab";
const ROOT = path.resolve(__dirname, "..", "..");
const CONTENT = path.join(ROOT, "content");
const ROLE_FOLDERS = new Set(["fighter", "corvette", "frigate", "cruiser", "battleship", "capital", "freighter"]);
const RULE_ID = "n_mxvicjtp_ee2a0f";
const OBS_ID = "n_mxvgpgkj_603569";
const DRY = process.argv.includes("--dry-run");

function folderKind(content, race, folder) {
  if (content === "stsa") return "cluster";
  if (race === "human") return "cluster";
  return ROLE_FOLDERS.has(folder) ? "role" : "cluster";
}
function designNames(dir) {
  return fs.readdirSync(dir).filter((f) => f.endsWith(".design")).sort();
}
function listNames(names, cap = 8) {
  const short = names.map((n) => n.replace(/\.design$/, ""));
  return short.length > cap ? short.slice(0, cap).join(", ") + ` +${short.length - cap} more` : short.join(", ");
}

function buildTree() {
  const nodes = [];
  const edges = [];
  const root = {
    path: "content/",
    parent: null,
    text: "",
    tags: ["directory", "structure", "shiplab path", "directory:root"],
    meta: { path: "content/", kind: "directory", level: "root" },
    files: ["content/"],
  };
  nodes.push(root);
  let totalDesigns = 0;
  let totalLeaves = 0;
  const contentCounts = {};

  for (const content of ["vanilla", "stsa"]) {
    const cdir = path.join(CONTENT, content);
    if (!fs.existsSync(cdir)) continue;
    const races = fs.readdirSync(cdir, { withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => e.name).sort();
    const cpath = `content/${content}/`;
    const cnode = {
      path: cpath,
      parent: "content/",
      text: "",
      tags: ["directory", "structure", "shiplab path", `content:${content}`],
      meta: { path: cpath, kind: "directory", level: "content", content },
      files: [cpath],
    };
    nodes.push(cnode);
    edges.push(["content/", cpath]);
    let cDesigns = 0;
    let cLeaves = 0;
    const cRaces = [];
    for (const race of races) {
      const rdir = path.join(cdir, race);
      const folders = fs.readdirSync(rdir, { withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => e.name).sort();
      const rpath = `content/${content}/${race}/`;
      const leaves = [];
      let rDesigns = 0;
      for (const folder of folders) {
        const shipsDir = path.join(rdir, folder, "designs", "ships");
        if (!fs.existsSync(shipsDir)) continue;
        const names = designNames(shipsDir);
        const kind = folderKind(content, race, folder);
        const lpath = `content/${content}/${race}/${folder}/designs/ships/`;
        rDesigns += names.length;
        cDesigns += names.length;
        totalDesigns += names.length;
        const leaf = {
          path: lpath,
          parent: rpath,
          text: `Design folder ${lpath}: ${names.length} design${names.length === 1 ? "" : "s"} (${listNames(names)}).`,
          tags: ["directory", "structure", "shiplab path", `content:${content}`, `race:${race}`, `${kind}:${folder}`],
          meta: {
            path: lpath,
            folder_path: `content/${content}/${race}/${folder}/`,
            kind: "directory",
            level: "designs",
            content,
            race,
            folder,
            folder_kind: kind,
            designs: names.length,
          },
          files: [lpath],
        };
        nodes.push(leaf);
        leaves.push({ folder, kind, count: names.length, path: lpath });
        edges.push([rpath, lpath]);
        cLeaves += 1;
        totalLeaves += 1;
      }
      const clusters = leaves.filter((l) => l.kind === "cluster").map((l) => `${l.folder} (${l.count})`);
      const roles = leaves.filter((l) => l.kind === "role").map((l) => `${l.folder} (${l.count})`);
      const parts = [];
      if (clusters.length) parts.push(`cluster folders: ${clusters.join(", ")}`);
      if (roles.length) parts.push(`generic role folders: ${roles.join(", ")}`);
      const raceNode = {
        path: rpath,
        parent: cpath,
        text: `Directory ${rpath}: ${rDesigns} design${rDesigns === 1 ? "" : "s"} in ${leaves.length} folder${leaves.length === 1 ? "" : "s"}${parts.length ? " (" + parts.join("; ") + ")" : ""}.`,
        tags: ["directory", "structure", "shiplab path", `content:${content}`, `race:${race}`],
        meta: {
          path: rpath,
          kind: "directory",
          level: "race",
          content,
          race,
          designs: rDesigns,
          folders: leaves.map((l) => ({ name: l.folder, kind: l.kind, designs: l.count })),
        },
        files: [rpath],
      };
      nodes.push(raceNode);
      edges.push([cpath, rpath]);
      cRaces.push(`${race} (${rDesigns})`);
    }
    cnode.text = content === "vanilla"
      ? `Directory ${cpath}: ${cDesigns} vanilla designs in ${cRaces.length} races and ${cLeaves} design folders. Human uses tech-cluster folders; the other races use recorded clusters (vulfen, opteris) and generic hull role folders for race lines that have no tech cluster (the cordrazine/freighter pattern: role/<role>).`
      : `Directory ${cpath}: ${cDesigns} STSA (Star Trek mod) designs in ${cRaces.length} race folders, one cluster folder per crawl step (c1..c11).`;
    cnode.meta.designs = cDesigns;
    cnode.meta.races = cRaces.length;
    cnode.meta.folders = cLeaves;
    cnode.meta.race_list = cRaces;
    contentCounts[content] = { designs: cDesigns, races: cRaces.length, folders: cLeaves };
  }

  root.meta.designs = totalDesigns;
  root.meta.folders = totalLeaves;
  root.meta.contents = contentCounts;
  root.meta.edges = [
    { rel: "see_also", dst: RULE_ID },
    { rel: "see_also", dst: OBS_ID },
    { rel: "about", dst: "concept:process:shipbuild" },
  ];
  root.text = `Shiplab content directory: content/ is the canonical ship-design tree of the ship lab. Layout: content/<content>/<race>/<cluster|role>/designs/ships/<design>.design. <content> is vanilla or stsa; <cluster|role> is a tech cluster (vanilla cluster name or STSA c1..c11) or, for a vanilla race line with no tech cluster, a generic hull role folder named after the design Role= in lower case (fighter, corvette, frigate, cruiser, battleship, capital, freighter). ${totalDesigns} designs in ${totalLeaves} design folders: ${contentCounts.vanilla ? contentCounts.vanilla.designs + " in content/vanilla/" : ""}${contentCounts.stsa ? " and " + contentCounts.stsa.designs + " in content/stsa/" : ""}. Directory rule: ${RULE_ID}; tools record: ${OBS_ID}.`;
  return { nodes, edges };
}

function existingDirectoryNodes() {
  if (!fs.existsSync(store.dbPath())) return new Map();
  const db = new DatabaseSync(store.dbPath());
  db.exec("PRAGMA busy_timeout=5000");
  const rows = db.prepare(
    "SELECT n.id, n.body FROM nodes n JOIN tags t ON t.project=n.project AND t.node_id=n.id " +
    "WHERE n.project=? AND t.tag='directory' ORDER BY n.seq DESC"
  ).all(PROJECT);
  db.close();
  const out = new Map();
  for (const r of rows) {
    let b = {};
    try { b = JSON.parse(r.body || "{}"); } catch { b = {}; }
    const p = b.meta && b.meta.path;
    if (p && !out.has(p)) out.set(p, r.id);
  }
  return out;
}

function updateExisting(id, node) {
  const db = new DatabaseSync(store.dbPath());
  db.exec("PRAGMA busy_timeout=5000");
  const row = db.prepare("SELECT body, created FROM nodes WHERE project=? AND id=?").get(PROJECT, id);
  let body = {};
  try { body = JSON.parse((row && row.body) || "{}"); } catch { body = {}; }
  const ts = new Date().toISOString();
  Object.assign(body, { text: node.text, files: node.files, tags: node.tags, meta: node.meta, updated: ts });
  db.exec("BEGIN IMMEDIATE");
  try {
    db.prepare("UPDATE nodes SET text=?, body=?, updated=? WHERE project=? AND id=?").run(node.text, JSON.stringify(body), ts, PROJECT, id);
    db.prepare("DELETE FROM tags WHERE project=? AND node_id=?").run(PROJECT, id);
    const insTag = db.prepare("INSERT OR IGNORE INTO tags(project,node_id,tag) VALUES (?,?,?)");
    for (const t of node.tags) insTag.run(PROJECT, id, t);
    db.prepare("DELETE FROM edges WHERE project=? AND src=? AND rel='contains'").run(PROJECT, id);
    db.exec("COMMIT");
  } catch (e) {
    try { db.exec("ROLLBACK"); } catch { /* none */ }
    db.close();
    throw e;
  }
  db.close();
}

function main() {
  const { nodes, edges } = buildTree();
  const existing = existingDirectoryNodes();
  const idByPath = new Map();
  let created = 0;
  let updated = 0;
  if (DRY) {
    for (const n of nodes) console.log(`${n.meta.level.padEnd(8)} ${n.meta.path}  ${n.text}`);
    return 0;
  }
  for (const node of nodes) {
    const p = node.meta.path;
    if (existing.has(p)) {
      const id = existing.get(p);
      updateExisting(id, node);
      idByPath.set(p, id);
      updated += 1;
    } else {
      const rec = store.appendNote(PROJECT, {
        kind: "note",
        text: node.text,
        files: node.files,
        tags: node.tags,
        meta: node.meta,
      });
      idByPath.set(p, rec.id);
      created += 1;
    }
  }
  let edgeCount = 0;
  for (const [parent, child] of edges) {
    const src = idByPath.get(parent);
    const dst = idByPath.get(child);
    if (!src || !dst) continue;
    const r = store.addEdge(PROJECT, src, "contains", dst);
    if (r.created) edgeCount += 1;
  }
  const rootId = idByPath.get("content/");
  if (rootId) store.addEdge(PROJECT, RULE_ID, "has_directory", rootId);
  const nowPaths = new Set(nodes.map((n) => n.meta.path));
  const stale = [...existing.keys()].filter((p) => !nowPaths.has(p));
  console.log(JSON.stringify({
    project: PROJECT,
    nodes: nodes.length,
    created,
    updated,
    contains_edges_added: edgeCount,
    root_id: rootId,
    root_path: "content/",
    stale_directory_nodes: stale,
  }, null, 2));
  return 0;
}

process.exitCode = main();
