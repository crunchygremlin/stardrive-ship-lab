#!/usr/bin/env node
// ingest-evolution.js — rebuild the ship-design evolution nodes from the
// archived JSON files. Replaces the old one-node-per-file `evolution-data`
// nodes with one node per fact: one design node per design (recipe + ledger
// rows + field row + production record + techline entry merged), plus nodes
// for generations, archetypes, stances, measured rules, the tonnage curve,
// gauntlet anchors/method, operator lessons, tech lines and the field summary.
//
// Source files live outside the repo after archive commit 76a77f5:
//   /home/danny/archive/shiplab-resources/skill/references/evolution/
// File edges point at the archive path (absolute, resolves on disk).
// meta.source_paths keeps the original repo-relative paths.
//
// Safe to re-run: deletes every node with kind 'evolution-data' or kind
// 'evolution-%' (and their tags/edges), then inserts the rebuilt set.
// The old Markdown resource-section nodes are not touched.
//
//   node mcp/ingest-evolution.js
"use strict";

const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const { DatabaseSync } = require("node:sqlite");
const store = require("./mosan/store");

const PROJECT = "shiplab";
const ARCHIVE_ROOT = "/home/danny/archive/shiplab-resources/skill/references/evolution";
const REPO_PREFIX = "skill/references/evolution";
const ROUND_SERIES = "arena-20261128";

function fail(msg) { console.error("ingest-evolution: " + msg); process.exit(1); }
function load(rel) {
  const p = path.join(ARCHIVE_ROOT, rel);
  if (!fs.existsSync(p)) fail("missing " + p);
  return JSON.parse(fs.readFileSync(p, "utf8"));
}
function sha256(p) {
  return crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex");
}
function archivePath(rel) { return path.join(ARCHIVE_ROOT, rel); }
function relPath(rel) { return path.join(REPO_PREFIX, rel); }
function sourceInfo(rel) {
  const abs = archivePath(rel);
  return { repo_path: relPath(rel), archive_path: abs, sha256: sha256(abs) };
}
function val(v) {
  if (v === null || v === undefined) return "null";
  if (typeof v === "object") return JSON.stringify(v);
  return String(v);
}
function kv(obj, skip) {
  const skipSet = new Set(skip || []);
  return Object.keys(obj || {})
    .filter((k) => !skipSet.has(k))
    .map((k) => `${k}=${val(obj[k])}`)
    .join("; ");
}
function uniq(arr) { return [...new Set(arr)]; }
function cleanHull(h) {
  if (!h) return null;
  const s = String(h).trim();
  const idx = s.lastIndexOf("/");
  return idx >= 0 ? s.slice(idx + 1) : s;
}
function addKV(lines, label, obj, skip) {
  if (!obj) return;
  lines.push(`${label}: ${kv(obj, skip)}.`);
}

// ---- load the archive ----
const archetypes = load("archetypes.json");
const lessons = load("lessons.json");
const gauntlet = load("gauntlet.json");
const production = load("production.json");
const techlines = load("techlines.json");
const ledger = load("ledger.json");
const field = load("field.json");

const recipes = {};
for (const tag of ["b1", "b2", "b3", "b4"]) {
  const dir = archivePath(tag);
  for (const f of fs.readdirSync(dir).sort()) {
    if (!f.endsWith(".json")) continue;
    const d = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
    recipes[d.name] = { data: d, rel: `${tag}/${f}` };
  }
}

// ---- concept vocabulary used by these nodes ----
const MODULE_ALIAS = {
  PlasmaThrower: "concept:weapon:Plasma_Thrower",
  Plasma_Thrower: "concept:weapon:Plasma_Thrower",
};
const moduleNames = new Set();
const collectModules = (name) => { if (name) moduleNames.add(String(name)); };
for (const r of Object.values(recipes)) for (const [m] of r.data.pile || []) collectModules(m);
for (const g of ledger.generations) {
  for (const c of g.children || []) {
    for (const part of String(c.placed || "").split(";")) {
      const m = /^(.+?)x\d+$/.exec(part.trim());
      if (m) collectModules(m[1]);
    }
  }
}
for (const d of Object.values(techlines.designs)) for (const [m] of d.deck || []) collectModules(m);
collectModules("LRMmk1");
for (const l of Object.values(techlines.lines)) {
  collectModules(l.next_gun);
}
function moduleConcept(name) {
  if (!name) return null;
  return MODULE_ALIAS[name] || `concept:module:${name}`;
}
function modulesInText(text) {
  const out = [];
  const s = String(text || "");
  for (const m of moduleNames) {
    const re = new RegExp("(?<![A-Za-z0-9_])" + m.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "(?![A-Za-z0-9_])", "i");
    if (re.test(s)) out.push(moduleConcept(m));
  }
  if (/\bplasma\b/i.test(s)) out.push("concept:weapon:Plasma_Thrower");
  return out;
}

// ---- collect all designs ----
const designOrder = [];
const designSeen = new Set();
function addDesign(name) {
  if (!name || designSeen.has(name)) return;
  designSeen.add(name);
  designOrder.push(name);
}
const childRecords = {}; // name -> { gen, child }
const ledgerRows = {}; // name -> [{gen, tag, round, at, data}]
for (const g of ledger.generations) {
  for (const d of g.designs || []) {
    addDesign(d.name);
    (ledgerRows[d.name] = ledgerRows[d.name] || []).push({
      gen: g.gen, tag: g.tag, round: g.round, at: g.at, data: d,
    });
  }
  for (const c of g.children || []) {
    addDesign(c.name);
    childRecords[c.name] = { gen: g.gen, tag: g.tag, round: g.round, data: c };
  }
}
for (const name of Object.keys(field.rows)) addDesign(name);
for (const name of Object.keys(production)) addDesign(name);
for (const name of Object.keys(techlines.designs)) addDesign(name);
for (const name of Object.keys(recipes)) addDesign(name);

const anchorByName = {};
for (const a of gauntlet.anchors) anchorByName[a.name] = a;

// ---- nodes pending insert ----
const NODES = [];
const KEY_TO_NODE = {};
function addNode(key, kind, opts) {
  if (KEY_TO_NODE[key]) fail("duplicate node key " + key);
  const n = {
    key, kind,
    text: String(opts.text || "").trim(),
    tags: uniq((opts.tags || []).filter(Boolean)),
    files: uniq((opts.files || []).filter(Boolean)),
    meta: opts.meta || {},
    conceptEdges: uniq((opts.conceptEdges || []).filter(Boolean)),
    nodeEdges: opts.nodeEdges || [], // [{rel, dstKey}]
  };
  if (n.tags.length > 30) fail(`too many tags on ${key}: ${n.tags.length}`);
  NODES.push(n);
  KEY_TO_NODE[key] = n;
  return n;
}
const BASE_TAGS = ["evolution", "source-json", "scope:vanilla", `arena:${ROUND_SERIES}`];

// ---- design nodes ----
const designKey = (name) => `design:${name}`;
for (const name of designOrder) {
  const recipe = recipes[name];
  const rows = ledgerRows[name] || [];
  const child = childRecords[name];
  const frow = field.rows[name];
  const fverify = field.verify[name];
  const prod = production[name];
  const tech = techlines.designs[name];
  const anchor = anchorByName[name];

  const hulls = uniq([
    recipe && recipe.data.hull,
    frow && frow.hull,
    anchor && anchor.hull,
    prod && cleanHull(prod.hull),
    ...rows.map((r) => cleanHull(r.data.hull)),
  ].filter(Boolean).map(cleanHull));
  const stances = uniq([
    recipe && recipe.data.stance,
    frow && frow.stance,
    anchor && anchor.stance,
    ...rows.map((r) => r.data.stance),
  ].filter(Boolean));
  const hull = hulls[0] || null;
  const stance = stances[0] || null;
  if (hulls.length > 1) console.warn(`WARN hull conflict for ${name}: ${hulls.join(", ")}`);
  if (stances.length > 1) console.warn(`WARN stance conflict for ${name}: ${stances.join(", ")}`);

  const lines = [];
  const headBits = [];
  if (hull) headBits.push(`hull=${hull}`);
  if (stance) headBits.push(`stance=${stance}`);
  if (frow) {
    if (frow.class_) headBits.push(`class=${frow.class_}`);
    if (frow.signature) headBits.push(`signature=${frow.signature}`);
  }
  if (prod) headBits.push(`production=${prod.production}`);
  if (frow && frow.research != null) headBits.push(`research=${frow.research}`);
  else if (tech && tech.research != null) headBits.push(`research=${tech.research}`);
  else if (prod && prod.research != null) headBits.push(`research=${prod.research}`);
  lines.push(`Evolution design ${name}.` + (headBits.length ? " " + headBits.join("; ") + "." : ""));

  if (recipe) {
    addKV(lines, `Recipe (${recipe.rel})`, recipe.data, ["name"]);
  }
  if (child) {
    addKV(lines, `Child created in generation ${child.gen} (${child.tag}, ${child.round})`, child.data, ["name"]);
  }
  for (const r of rows) {
    addKV(lines, `Ledger appearance gen ${r.gen} (${r.tag}, ${r.round})`, r.data, ["name"]);
  }
  if (frow) {
    addKV(lines, `Field row ${field.tag} (${field.round})`, frow);
  }
  if (fverify) {
    addKV(lines, `Field verify (${field.round})`, fverify);
  }
  if (prod) {
    addKV(lines, `Production record (home=${prod.home || "?"})`, prod);
  }
  if (tech) {
    addKV(lines, `Tech line entry (line=${tech.line}, round=${techlines.round})`, tech, ["deck"]);
    lines.push(`Tech line deck: ${JSON.stringify(tech.deck)}.`);
  }
  if (!recipe && !rows.length && !frow && !prod && !tech) {
    lines.push("No recipe, ledger, field, production or techline record found for this design.");
  }

  const sources = [];
  if (recipe) sources.push(sourceInfo(recipe.rel));
  if (rows.length || child) sources.push(sourceInfo("ledger.json"));
  if (frow || fverify) sources.push(sourceInfo("field.json"));
  if (prod) sources.push(sourceInfo("production.json"));
  if (tech) sources.push(sourceInfo("techlines.json"));

  const tags = [
    ...BASE_TAGS,
    `design:${name}`,
    "confidence:measured",
  ];
  if (hull) { tags.push(`hull:${hull}`); tags.push("scope:gunboat"); }
  if (stance) tags.push(`stance:${stance}`);
  if (frow) { tags.push(`tag:${field.tag}`); tags.push(`round:${field.round.replace(/\.json$/, "")}`); tags.push("scope:single-round"); }
  if (tech) { tags.push(`line:${tech.line}`); tags.push(`round:${techlines.round.replace(/\.json$/, "")}`); }
  if (prod && prod.home) tags.push(`home:${prod.home}`);
  if (child) tags.push(`generation:${child.tag}`, child.data.gate === "kept" ? "gate:kept" : "gate:failed");

  const concepts = [];
  if (hull) concepts.push(`concept:hull:${hull}`);
  if (stance) concepts.push(`concept:tactic:${stance}`);
  if (recipe) for (const [m] of recipe.data.pile || []) concepts.push(moduleConcept(m));
  if (child) for (const part of String(child.data.placed || "").split(";")) {
    const m = /^(.+?)x\d+$/.exec(part.trim());
    if (m) concepts.push(moduleConcept(m[1]));
  }
  if (tech) for (const [m] of tech.deck || []) concepts.push(moduleConcept(m));

  const nodeEdges = [];
  for (const r of rows) nodeEdges.push({ rel: "in_generation", dstKey: `gen:${r.gen}` });
  if (child) {
    nodeEdges.push({ rel: "born_in", dstKey: `gen:${child.gen}` });
    if (child.data.parent && designSeen.has(child.data.parent)) {
      nodeEdges.push({ rel: "parent", dstKey: designKey(child.data.parent) });
    }
  }
  if (frow && frow.root && frow.root !== name && designSeen.has(frow.root)) {
    nodeEdges.push({ rel: "root", dstKey: designKey(frow.root) });
  }
  if (frow) for (const cname of frow.children || []) {
    if (designSeen.has(cname)) nodeEdges.push({ rel: "child", dstKey: designKey(cname) });
  }
  if (tech) nodeEdges.push({ rel: "in_techline", dstKey: `techline:${tech.line}` });

  addNode(designKey(name), "evolution-design", {
    text: lines.join("\n"),
    tags,
    files: sources.map((s) => s.archive_path),
    meta: {
      name, hull, stance, sources, archived: true,
      source_paths: sources.map((s) => s.repo_path),
      path: sources[0] ? sources[0].archive_path : null,
      recipe: recipe ? recipe.data : null,
      ledger: rows,
      child: child || null,
      field: frow || null,
      verify: fverify || null,
      production: prod || null,
      techline: tech || null,
    },
    conceptEdges: concepts.map((dst) => ({ rel: "about", dst })),
    nodeEdges,
  });
}
// reverse child edges parent -> child
for (const name of Object.keys(childRecords)) {
  const c = childRecords[name].data;
  if (c.parent && designSeen.has(c.parent)) {
    KEY_TO_NODE[designKey(c.parent)].nodeEdges.push({ rel: "child", dstKey: designKey(name) });
  }
}

// ---- generation nodes ----
for (const g of ledger.generations) {
  const lines = [];
  lines.push(`Evolution generation ${g.gen} (tag ${g.tag}), at ${g.at}, round ${g.round}, arena ${g.arena}.`);
  lines.push(`Designs (${(g.designs || []).length}): ${(g.designs || []).map((d) => d.name).join(", ")}.`);
  lines.push(`Findings: ${kv(g.findings)}.`);
  lines.push(`Kept (${(g.kept || []).length}): ${(g.kept || []).join(", ")}.`);
  lines.push(`Children (${(g.children || []).length}):`);
  for (const c of g.children || []) {
    lines.push(`  ${c.name}: ${kv(c, ["name"])}.`);
  }
  const src = sourceInfo("ledger.json");
  const nodeEdges = [];
  for (const d of g.designs || []) if (designSeen.has(d.name)) {
    nodeEdges.push({ rel: "contains", dstKey: designKey(d.name) });
  }
  for (const c of g.children || []) if (designSeen.has(c.name)) {
    nodeEdges.push({ rel: "new_design", dstKey: designKey(c.name) });
  }
  addNode(`gen:${g.gen}`, "evolution-generation", {
    text: lines.join("\n"),
    tags: [
      ...BASE_TAGS, `generation:${g.tag}`, `tag:${g.tag}`,
      `round:${String(g.round).replace(/\.json$/, "")}`,
      "scope:single-round", "confidence:measured",
    ],
    files: [src.archive_path],
    meta: { gen: g.gen, tag: g.tag, archived: true, sources: [src], path: src.archive_path, data: g },
    nodeEdges,
  });
}

// ---- archetype nodes ----
const ARCH_ROUNDS = (archetypes.rounds || []).join(", ");
for (const a of archetypes.archetypes) {
  const lines = [
    `Evolution archetype ${a.name} (hull ${archetypes.hull}, tool ${archetypes.tool}, rounds ${ARCH_ROUNDS}).`,
    `Data: ${kv(a)}.`,
  ];
  const src = sourceInfo("archetypes.json");
  const concepts = ["concept:hull:" + archetypes.hull, ...modulesInText(a.parts)];
  for (const st of archetypes.stances || []) {
    if (new RegExp("(?<![A-Za-z0-9_])" + st.stance + "(?![A-Za-z0-9_])").test(String(a.parts || ""))) {
      concepts.push("concept:tactic:" + st.stance);
    }
  }
  addNode(`archetype:${a.name}`, "evolution-archetype", {
    text: lines.join("\n"),
    tags: [
      ...BASE_TAGS, `archetype:${a.name}`, `hull:${archetypes.hull}`, "scope:gunboat",
      "scope:rangecheck", `tool:${archetypes.tool}`, `rounds:${(archetypes.rounds || []).length}`,
      "confidence:measured",
    ],
    files: [src.archive_path],
    meta: {
      name: a.name, hull: archetypes.hull, archived: true, sources: [src], path: src.archive_path,
      rounds: archetypes.rounds, tool: archetypes.tool, data: a,
    },
    conceptEdges: concepts.map((dst) => ({ rel: "about", dst })),
  });
}

// ---- stance nodes ----
for (const s of archetypes.stances) {
  const lines = [
    `Evolution stance ${s.stance} (hull ${archetypes.hull}, tool ${archetypes.tool}, rounds ${ARCH_ROUNDS}).`,
    `Data: ${kv(s, ["stance"])}.`,
  ];
  const src = sourceInfo("archetypes.json");
  addNode(`stance:${s.stance}`, "evolution-stance", {
    text: lines.join("\n"),
    tags: [
      ...BASE_TAGS, `stance:${s.stance}`, `hull:${archetypes.hull}`, "scope:gunboat",
      "scope:rangecheck", `tool:${archetypes.tool}`,
      `rounds:${(archetypes.rounds || []).length}`, "confidence:measured",
    ],
    files: [src.archive_path],
    meta: {
      stance: s.stance, hull: archetypes.hull, archived: true, sources: [src], path: src.archive_path,
      rounds: archetypes.rounds, tool: archetypes.tool, data: s,
    },
    conceptEdges: [
      { rel: "about", dst: `concept:tactic:${s.stance}` },
      { rel: "about", dst: `concept:hull:${archetypes.hull}` },
    ],
  });
}

// ---- measured rule nodes ----
(archetypes.rules_measured || []).forEach((rule, i) => {
  const src = sourceInfo("archetypes.json");
  const concepts = [
    `concept:hull:${archetypes.hull}`,
    ...modulesInText(rule),
    ...(archetypes.stances || [])
      .filter((s) => new RegExp("(?<![A-Za-z0-9_])" + s.stance + "(?![A-Za-z0-9_])", "i").test(rule))
      .map((s) => `concept:tactic:${s.stance}`),
  ];
  addNode(`rule:${i}`, "evolution-rule", {
    text: `Evolution measured rule ${i + 1} (archetypes rangecheck, tool ${archetypes.tool}, hull ${archetypes.hull}, rounds ${ARCH_ROUNDS}): ${rule}.`,
    tags: [
      ...BASE_TAGS, `rule-index:${i + 1}`, `hull:${archetypes.hull}`, "scope:gunboat",
      "scope:rangecheck", `tool:${archetypes.tool}`, "confidence:measured",
    ],
    files: [src.archive_path],
    meta: {
      index: i + 1, rule, hull: archetypes.hull, archived: true, sources: [src], path: src.archive_path,
      rounds: archetypes.rounds, tool: archetypes.tool,
    },
    conceptEdges: concepts.map((dst) => ({ rel: "about", dst })),
  });
});

// ---- tonnage curve ----
{
  const tc = archetypes.tonnage_curve_fixed_tech;
  const lines = [
    `Evolution tonnage curve (fixed tech; hull ${archetypes.hull}; tool ${archetypes.tool}; rounds ${ARCH_ROUNDS}).`,
    `Context: research=${tc.research}; gun=${tc.gun}; stance=${tc.stance}; per_100_production=${tc.per_100_production}.`,
  ];
  for (const r of tc.rows || []) lines.push(`  Row: ${kv(r)}.`);
  const src = sourceInfo("archetypes.json");
  addNode("tonnage-curve", "evolution-tonnage-curve", {
    text: lines.join("\n"),
    tags: [
      ...BASE_TAGS, "scope:tonnage-curve", `hull:${archetypes.hull}`, "scope:gunboat",
      "scope:rangecheck", `tool:${archetypes.tool}`, "confidence:measured",
    ],
    files: [src.archive_path],
    meta: {
      hull: archetypes.hull, research: tc.research, gun: tc.gun, stance: tc.stance,
      per_100_production: tc.per_100_production, rows: tc.rows,
      archived: true, sources: [src], path: src.archive_path,
      rounds: archetypes.rounds, tool: archetypes.tool,
    },
    conceptEdges: [
      { rel: "about", dst: `concept:hull:${archetypes.hull}` },
      { rel: "about", dst: `concept:tactic:${tc.stance}` },
      ...modulesInText(tc.gun).map((dst) => ({ rel: "about", dst })),
    ],
  });
}

// ---- gauntlet anchors/method ----
{
  const src = sourceInfo("gauntlet.json");
  addNode("gauntlet-method", "evolution-gauntlet-method", {
    text:
      `Evolution gauntlet method (tag ${gauntlet.tag}, round ${gauntlet.round}, hulls Gunboat/Heavy Gunboat).\n` +
      `Parameters: duration=${gauntlet.duration}; spacing=${gauntlet.spacing}; seat_elo=${gauntlet.seat_elo}; flights_per_side=${gauntlet.flights_per_side}.\n` +
      `How: ${String(gauntlet.how).replace(/\.+$/, "")}.\n` +
      `Anchors (${gauntlet.anchors.length}): ${gauntlet.anchors.map((a) => a.name).join(", ")}.`,
    tags: [
      ...BASE_TAGS, "scope:gunboat", `tag:${gauntlet.tag}`,
      `round:${String(gauntlet.round).replace(/\.json$/, "")}`,
      `flights-per-side:${gauntlet.flights_per_side}`, `seat-elo:${gauntlet.seat_elo}`,
      `spacing:${gauntlet.spacing}`, `duration:${gauntlet.duration}`,
      "scope:single-round", "confidence:measured",
    ],
    files: [src.archive_path],
    meta: {
      archived: true, sources: [src], path: src.archive_path,
      round: gauntlet.round, tag: gauntlet.tag, duration: gauntlet.duration,
      spacing: gauntlet.spacing, seat_elo: gauntlet.seat_elo,
      flights_per_side: gauntlet.flights_per_side, how: gauntlet.how,
      anchors: gauntlet.anchors.map((a) => a.name),
    },
    nodeEdges: gauntlet.anchors.map((a) => ({ rel: "has_anchor", dstKey: `anchor:${a.name}` })),
  });
  for (const a of gauntlet.anchors) {
    const lines = [
      `Evolution gauntlet anchor ${a.name} (tag ${gauntlet.tag}, round ${gauntlet.round}, flights_per_side=${gauntlet.flights_per_side}, seat_elo=${gauntlet.seat_elo}).`,
      `Data: ${kv(a, ["name"])}.`,
    ];
    const concepts = [];
    if (a.hull) concepts.push(`concept:hull:${cleanHull(a.hull)}`);
    if (a.stance) concepts.push(`concept:tactic:${a.stance}`);
    addNode(`anchor:${a.name}`, "evolution-gauntlet-anchor", {
      text: lines.join("\n"),
      tags: [
        ...BASE_TAGS, `anchor:${a.name}`, `tag:${gauntlet.tag}`,
        `round:${String(gauntlet.round).replace(/\.json$/, "")}`,
        `role:${a.role || "?"}`, "scope:gunboat", "scope:single-round", "confidence:measured",
        ...(a.hull ? [`hull:${cleanHull(a.hull)}`] : []),
        ...(a.stance ? [`stance:${a.stance}`] : []),
      ],
      files: [src.archive_path],
      meta: {
        name: a.name, archived: true, sources: [src], path: src.archive_path,
        round: gauntlet.round, tag: gauntlet.tag, data: a,
      },
      conceptEdges: concepts.map((dst) => ({ rel: "about", dst })),
      nodeEdges: designSeen.has(a.name) ? [{ rel: "anchor_design", dstKey: designKey(a.name) }] : [],
    });
  }
}

// ---- lesson nodes ----
for (const reason of Object.keys(lessons)) {
  for (const operator of Object.keys(lessons[reason])) {
    const cell = lessons[reason][operator];
    const tries = Number(cell.tries) || 0;
    const confidence = tries === 0 ? "none" : tries <= 2 ? "low" : tries <= 4 ? "medium" : "high";
    const reasonSlug = reason.replace(/\s+/g, "-");
    const gains = Array.isArray(cell.gains) ? cell.gains : [];
    const lines = [
      `Evolution lesson: when a fight is "${reason}", operator "${operator}" has tries=${tries}, gains=${JSON.stringify(gains)}, mean_gain=${cell.mean_gain}.`,
    ];
    if (tries === 0) lines.push("No flights tested this operator for this reason in the data set; mean_gain=0 is a placeholder, not a measurement.");
    const src = sourceInfo("lessons.json");
    addNode(`lesson:${reasonSlug}:${operator}`, "evolution-lesson", {
      text: lines.join("\n"),
      tags: [
        ...BASE_TAGS, "scope:single-series", `reason:${reasonSlug}`, `operator:${operator}`,
        `tries:${tries}`, `confidence:${confidence}`,
      ],
      files: [src.archive_path],
      meta: { reason, operator, tries, gains, mean_gain: cell.mean_gain, confidence, archived: true, sources: [src], path: src.archive_path },
    });
  }
}

// ---- techline nodes ----
for (const lineName of Object.keys(techlines.lines)) {
  const l = techlines.lines[lineName];
  const src = sourceInfo("techlines.json");
  const lines = [
    `Evolution tech line ${lineName} (round ${techlines.round}, seat_elo ${techlines.seat_elo}).`,
    `Data: ${kv(l)}.`,
  ];
  const nodeEdges = [];
  if (l.champion && designSeen.has(l.champion)) nodeEdges.push({ rel: "champion", dstKey: designKey(l.champion) });
  if (l.first_good && designSeen.has(l.first_good)) nodeEdges.push({ rel: "first_good", dstKey: designKey(l.first_good) });
  if (l.jump_from && designSeen.has(l.jump_from)) nodeEdges.push({ rel: "jump_from", dstKey: designKey(l.jump_from) });
  if (l.jump_to && designSeen.has(l.jump_to)) nodeEdges.push({ rel: "jump_to", dstKey: designKey(l.jump_to) });
  const concepts = l.next_gun ? [moduleConcept(l.next_gun)] : [];
  addNode(`techline:${lineName}`, "evolution-techline", {
    text: lines.join("\n"),
    tags: [
      ...BASE_TAGS, `line:${lineName}`, "scope:gunboat",
      `round:${String(techlines.round).replace(/\.json$/, "")}`, "scope:single-round",
      "confidence:measured",
    ],
    files: [src.archive_path],
    meta: {
      line: lineName, archived: true, sources: [src], path: src.archive_path,
      round: techlines.round, seat_elo: techlines.seat_elo, data: l,
    },
    conceptEdges: concepts.map((dst) => ({ rel: "about", dst })),
    nodeEdges,
  });
}

// ---- field summary ----
{
  const src = sourceInfo("field.json");
  const lines = [
    `Evolution field summary ${field.tag}: round=${field.round}; flights=${field.flights}; designs=${field.designs}; seat_elo=${field.seat_elo}.`,
    `Seats: attacker=${field.seats.attacker}; defender=${field.seats.defender}; double_ko=${field.seats.double_ko}; bell=${field.seats.bell}.`,
    `Totals: ${kv(field.totals)}.`,
    `Verify entries (${Object.keys(field.verify).length}):`,
  ];
  for (const name of Object.keys(field.verify)) {
    lines.push(`  ${name}: ${kv(field.verify[name])}.`);
  }
  const nodeEdges = [];
  for (const name of Object.keys(field.rows)) {
    if (designSeen.has(name)) nodeEdges.push({ rel: "contains", dstKey: designKey(name) });
  }
  for (const name of Object.keys(field.verify)) {
    if (designSeen.has(name)) nodeEdges.push({ rel: "verifies", dstKey: designKey(name) });
  }
  addNode("field-summary", "evolution-field-summary", {
    text: lines.join("\n"),
    tags: [
      ...BASE_TAGS, `tag:${field.tag}`, `round:${String(field.round).replace(/\.json$/, "")}`,
      `seat-elo:${field.seat_elo}`, "scope:gunboat", "scope:single-round", "confidence:measured",
    ],
    files: [src.archive_path],
    meta: {
      archived: true, sources: [src], path: src.archive_path,
      round: field.round, tag: field.tag, flights: field.flights, designs: field.designs,
      seats: field.seats, seat_elo: field.seat_elo, totals: field.totals, verify: field.verify,
    },
    nodeEdges,
  });
}

// ---- delete old evolution nodes, then insert ----
const dbPath = store.dbPath();
if (!fs.existsSync(dbPath)) fail("no DB at " + dbPath);
const slug = store.slugOf(PROJECT);

const d = new DatabaseSync(dbPath);
d.exec("PRAGMA busy_timeout = 5000");
let oldCount = 0;
try {
  d.exec("BEGIN IMMEDIATE");
  const old = d.prepare(
    "SELECT id FROM nodes WHERE project=? AND (kind='evolution-data' OR kind LIKE 'evolution-%')"
  ).all(slug).map((r) => r.id);
  oldCount = old.length;
  const delEdge = d.prepare("DELETE FROM edges WHERE project=? AND (src=? OR dst=?)");
  const delTag = d.prepare("DELETE FROM tags WHERE project=? AND node_id=?");
  const delNode = d.prepare("DELETE FROM nodes WHERE project=? AND id=?");
  for (const id of old) {
    delEdge.run(slug, id, id);
    delTag.run(slug, id);
    delNode.run(slug, id);
  }
  d.exec("COMMIT");
} catch (e) {
  try { d.exec("ROLLBACK"); } catch { /* ignore */ }
  d.close();
  fail("delete failed: " + e.message);
}
d.close();

const ids = {};
for (const n of NODES) {
  const meta = { ...n.meta, archived: true };
  if (n.conceptEdges.length) {
    meta.edges = n.conceptEdges.map((e) => ({ rel: e.rel, dst: e.dst }));
  }
  const rec = store.appendGenericNode(PROJECT, {
    kind: n.kind,
    text: n.text,
    files: n.files,
    tags: n.tags,
    meta,
  });
  ids[n.key] = rec.id;
}
let edgeCount = 0;
for (const n of NODES) {
  const srcId = ids[n.key];
  for (const e of n.nodeEdges) {
    const dst = ids[e.dstKey];
    if (!dst) fail(`edge ${n.key} ${e.rel} -> missing node ${e.dstKey}`);
    const r = store.addEdge(PROJECT, srcId, e.rel, dst);
    if (r.created) edgeCount++;
  }
}

// Store's mentionedIds() regex treats key names like top_of, mean_gain,
// jump_to and next_gun_research as node ids, which creates dangling mentions.
// Our nodes do not reference node ids in text, so drop those false mentions.
let mentionsRemoved = 0;
const cdb = new DatabaseSync(dbPath);
cdb.exec("PRAGMA busy_timeout = 5000");
cdb.exec("BEGIN IMMEDIATE");
try {
  const delM = cdb.prepare("DELETE FROM edges WHERE project=? AND rel='mentions' AND src=?");
  for (const id of Object.values(ids)) mentionsRemoved += Number(delM.run(slug, id).changes || 0);
  cdb.exec("COMMIT");
} catch (e) {
  try { cdb.exec("ROLLBACK"); } catch { /* ignore */ }
  cdb.close();
  fail("mentions cleanup failed: " + e.message);
}
cdb.close();

const kindCounts = {};
for (const n of NODES) kindCounts[n.kind] = (kindCounts[n.kind] || 0) + 1;
console.log("deleted old evolution nodes: " + oldCount);
console.log("inserted nodes: " + NODES.length + " " + JSON.stringify(kindCounts));
console.log("inserted relational edges: " + edgeCount);
console.log("false mentions removed: " + mentionsRemoved);
console.log("db=" + dbPath);
