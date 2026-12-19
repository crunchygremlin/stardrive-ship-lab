#!/usr/bin/env node
// Mosan dashboard: serves a live HTML view of the shiplab Mosan DB.
// Usage: node mcp/dashboard.js [--port 8787] [--db /path/to/mosan.db]
// Opens http://localhost:8787 and refreshes every 5 seconds.

const http = require("http");
const fs = require("fs");
const path = require("path");
const { DatabaseSync } = require("node:sqlite");

const args = process.argv.slice(2);
function arg(name, def) {
  const i = args.indexOf(name);
  return i >= 0 && args[i + 1] ? args[i + 1] : def;
}
const PORT = Number(arg("--port", process.env.MOSAN_DASHBOARD_PORT || "8787"));
const DB_PATH = path.resolve(arg("--db", process.env.MOSAN_DB || path.resolve(__dirname, "..", ".mosan", "mosan.db")));
const PROJECT = arg("--project", process.env.MOSAN_PROJECT || "shiplab");

function openDb() {
  if (!fs.existsSync(DB_PATH)) return null;
  const db = new DatabaseSync(DB_PATH, { readOnly: true });
  db.exec("PRAGMA busy_timeout=2000");
  return db;
}

function safeJson(s) {
  try { return JSON.parse(s); } catch { return s; }
}

function queryData() {
  const db = openDb();
  if (!db) return { ok: false, error: `DB not found: ${DB_PATH}`, dbPath: DB_PATH, project: PROJECT };

  const nodes = db.prepare(
    "SELECT seq,id,project,type,kind,status,model,text,body,created,updated FROM nodes WHERE project=? ORDER BY seq DESC LIMIT 300"
  ).all(PROJECT).map(r => ({
    ...r,
    body: safeJson(r.body),
  }));

  const edges = db.prepare(
    "SELECT rowid as id, project, src, rel, dst FROM edges WHERE project=? ORDER BY rowid DESC LIMIT 500"
  ).all(PROJECT);

  const tags = db.prepare(
    "SELECT node_id, tag FROM tags WHERE project=? ORDER BY node_id, tag"
  ).all(PROJECT);
  const tagsByNode = {};
  for (const t of tags) {
    (tagsByNode[t.node_id] = tagsByNode[t.node_id] || []).push(t.tag);
  }

  const stateRow = db.prepare("SELECT slug, body, updated FROM states WHERE slug=?").get(PROJECT);
  const state = stateRow ? { ...stateRow, body: safeJson(stateRow.body) } : null;

  const projectRow = db.prepare("SELECT * FROM projects WHERE slug=?").get(PROJECT);
  const counts = db.prepare(
    "SELECT type, kind, COUNT(*) as n FROM nodes WHERE project=? GROUP BY type, kind ORDER BY type, kind"
  ).all(PROJECT);
  const edgeCount = db.prepare("SELECT COUNT(*) as n FROM edges WHERE project=?").get(PROJECT).n;

  db.close();
  return {
    ok: true,
    dbPath: DB_PATH,
    project: PROJECT,
    generatedAt: new Date().toISOString(),
    counts,
    edgeCount,
    project: projectRow,
    state,
    nodes: nodes.map(n => ({ ...n, tags: tagsByNode[n.id] || [] })),
    edges,
  };
}

function queryGraph() {
  const db = openDb();
  if (!db) return { ok: false, error: `DB not found: ${DB_PATH}`, dbPath: DB_PATH, project: PROJECT };
  try {
    const nodes = db.prepare(
      "SELECT id,type,kind,status,model,text,created FROM nodes WHERE project=?"
    ).all(PROJECT).map(r => ({
      id: r.id, type: r.type, kind: r.kind || r.type, status: r.status,
      model: r.model || '', text: r.text ? String(r.text).slice(0, 600) : '',
      created: r.created,
    }));
    const tags = db.prepare("SELECT node_id, tag FROM tags WHERE project=?").all(PROJECT);
    const tagsByNode = {};
    for (const t of tags) (tagsByNode[t.node_id] = tagsByNode[t.node_id] || []).push(t.tag);
    for (const n of nodes) n.tags = tagsByNode[n.id] || [];
    const edges = db.prepare(
      "SELECT src, rel, dst FROM edges WHERE project=? AND NOT (rel='file' AND dst LIKE 'file:%')"
    ).all(PROJECT);
    return { ok: true, project: PROJECT, generatedAt: new Date().toISOString(), nodes, edges };
  } finally { db.close(); }
}

const HTML = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mosan Dashboard - shiplab</title>
<style>
  :root {
    --bg: #0f1115; --panel: #171a21; --panel2: #1d2230; --line: #2a3142;
    --text: #e6e8ee; --muted: #9aa3b2; --accent: #7cc7ff; --good: #7ee787;
    --warn: #f2cc60; --bad: #ff7b72; --purple: #d2a8ff;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font: 14px/1.4 ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif; background: var(--bg); color: var(--text); }
  header { padding: 16px 20px; border-bottom: 1px solid var(--line); background: #12151b; position: sticky; top: 0; z-index: 5; }
  h1 { margin: 0; font-size: 18px; font-weight: 600; }
  .sub { color: var(--muted); font-size: 12px; margin-top: 4px; }
  .row { display: flex; gap: 12px; flex-wrap: wrap; align-items: center; }
  .pill { display: inline-block; padding: 2px 8px; border-radius: 999px; background: #22283a; color: var(--muted); font-size: 12px; border: 1px solid var(--line); }
  .pill.good { color: var(--good); border-color: #2f5a3a; }
  .pill.warn { color: var(--warn); border-color: #5a4a2a; }
  main { padding: 16px 20px; display: grid; grid-template-columns: 340px 1fr; gap: 16px; }
  @media (max-width: 1000px) { main { grid-template-columns: 1fr; } }
  .card { background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 14px; }
  .card h2 { margin: 0 0 10px 0; font-size: 13px; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: .04em; }
  .statgrid { display: grid; grid-template-columns: repeat(2, minmax(0,1fr)); gap: 8px; }
  .stat { background: var(--panel2); border: 1px solid var(--line); border-radius: 8px; padding: 10px; }
  .stat .n { font-size: 22px; font-weight: 700; color: var(--accent); }
  .stat .label { font-size: 11px; color: var(--muted); margin-top: 2px; }
  .statebox { font-size: 12px; color: var(--muted); white-space: pre-wrap; word-break: break-word; background: #11141b; padding: 10px; border-radius: 8px; border: 1px solid var(--line); max-height: 260px; overflow: auto; }
  .timeline { display: flex; flex-direction: column; gap: 10px; }
  .event { background: var(--panel2); border: 1px solid var(--line); border-radius: 10px; overflow: hidden; }
  .event.new { box-shadow: 0 0 0 1px #3a6a9a inset; }
  .event-head { padding: 10px 12px; cursor: pointer; display: flex; gap: 10px; align-items: flex-start; }
  .event-head:hover { background: #23293a; }
  .badge { font-size: 10px; font-weight: 700; padding: 2px 6px; border-radius: 5px; text-transform: uppercase; letter-spacing: .03em; white-space: nowrap; margin-top: 2px; }
  .b-note { background: #1f3a5a; color: #9cd1ff; }
  .b-proposal { background: #4a2f5a; color: #e0b3ff; }
  .b-node { background: #1f4a3a; color: #9ce0c0; }
  .b-log { background: #4a3f1f; color: #f2d68a; }
  .b-rule { background: #2f4a2f; color: #b7e3a0; }
  .b-gotcha { background: #5a2f2f; color: #ffb3ae; }
  .b-decision { background: #2f3f5a; color: #b3ccff; }
  .b-design-state { background: #2a4a4a; color: #9ee0e0; }
  .event-title { flex: 1; min-width: 0; }
  .event-text { font-size: 13px; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .event-meta { font-size: 11px; color: var(--muted); margin-top: 3px; display: flex; gap: 8px; flex-wrap: wrap; }
  .event-body { display: none; padding: 0 12px 12px 12px; border-top: 1px solid var(--line); background: #141821; }
  .event.open .event-body { display: block; }
  .kv { margin-top: 8px; font-size: 12px; }
  .kv .k { color: var(--muted); margin-right: 6px; }
  pre { margin: 8px 0 0 0; padding: 10px; background: #0d1016; border: 1px solid var(--line); border-radius: 6px; overflow: auto; font-size: 11px; color: #cfd6e4; white-space: pre-wrap; word-break: break-word; }
  .edges { margin-top: 10px; }
  .edge { font-size: 11px; color: var(--muted); padding: 6px 0; border-bottom: 1px solid #232836; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
  .edge:last-child { border-bottom: none; }
  .edge .rel { color: var(--purple); }
  .edge .nid { color: var(--accent); }
  .empty { color: var(--muted); font-size: 13px; padding: 20px; text-align: center; }
  .toolbar { display: flex; gap: 8px; align-items: center; margin-bottom: 10px; flex-wrap: wrap; }
  select, input[type="text"] { background: #11141b; color: var(--text); border: 1px solid var(--line); border-radius: 6px; padding: 6px 8px; font-size: 12px; }
  .small { font-size: 11px; color: var(--muted); }
  a { color: var(--accent); }
  .pill.on { color: var(--good); border-color: #2f5a3a; }
  .pill.click { cursor: pointer; }
  #graphView { display: none; padding: 12px 20px 20px; }
  #graphToolbar { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin-bottom: 8px; }
  #graphCanvasWrap { position: relative; border: 1px solid var(--line); border-radius: 10px; background: #0b0e13; overflow: hidden; }
  #graphCanvas { display: block; width: 100%; height: calc(100vh - 230px); min-height: 460px; cursor: grab; }
  #graphTip { position: absolute; pointer-events: none; display: none; max-width: 360px; background: #11141b; border: 1px solid #3a6a9a; border-radius: 6px; padding: 6px 8px; font-size: 11px; color: var(--text); z-index: 4; white-space: pre-wrap; }
  #graphInfo { position: absolute; right: 10px; bottom: 10px; width: 340px; max-height: 55%; overflow: auto; background: rgba(17,20,27,.94); border: 1px solid var(--line); border-radius: 8px; padding: 10px 12px; font-size: 12px; display: none; z-index: 3; }
  #graphInfo h3 { margin: 0 0 6px 0; font-size: 12px; color: var(--accent); word-break: break-all; }
  #graphInfo pre { margin: 6px 0 0 0; max-height: 220px; }
  .glegend { font-size: 11px; color: var(--muted); }
</style>
</head>
<body>
<header>
  <div class="row" style="justify-content: space-between;">
    <div>
      <h1>Mosan Dashboard <span class="small" id="projectName"></span></h1>
      <div class="sub" id="statusLine">Loading...</div>
    </div>
    <div class="row">
      <span class="pill click on" id="tabDash" title="Timeline view">Dashboard</span>
      <span class="pill click" id="tabGraph" title="Node graph view">Graph</span>
      <span class="pill" id="livePill">LIVE</span>
      <span class="pill" id="refreshPill">refresh: 5s</span>
      <label class="small"><input type="checkbox" id="autoRefresh" checked> auto-refresh</label>
    </div>
  </div>
</header>
<main id="dashView">
  <div class="left">
    <div class="card">
      <h2>Summary</h2>
      <div class="statgrid">
        <div class="stat"><div class="n" id="statNodes">-</div><div class="label">Nodes total</div></div>
        <div class="stat"><div class="n" id="statEdges">-</div><div class="label">Edges total</div></div>
        <div class="stat"><div class="n" id="statNotes">-</div><div class="label">Notes / logs</div></div>
        <div class="stat"><div class="n" id="statRules">-</div><div class="label">Rules</div></div>
      </div>
    </div>
    <div class="card" style="margin-top:16px;">
      <h2>Current state</h2>
      <div class="statebox" id="stateBox">-</div>
    </div>
    <div class="card" style="margin-top:16px;">
      <h2>Recent edges</h2>
      <div class="edges" id="edgesBox"><div class="empty">No edges</div></div>
    </div>
  </div>
  <div class="right">
    <div class="card">
      <h2>Timeline (newest first)</h2>
      <div class="toolbar">
        <select id="filterKind">
          <option value="">All kinds</option>
          <option value="note">note</option>
          <option value="log">log</option>
          <option value="rule">rule</option>
          <option value="gotcha">gotcha</option>
          <option value="decision">decision</option>
          <option value="proposal">proposal</option>
          <option value="design-state">design-state</option>
        </select>
        <input type="text" id="filterText" placeholder="Filter text/tag/id..." size="24">
        <span class="small" id="shownCount"></span>
      </div>
      <div class="timeline" id="timeline"><div class="empty">Loading...</div></div>
    </div>
  </div>
</main>

<section id="graphView">
  <div id="graphToolbar">
    <select id="gKind"><option value="">All kinds</option></select>
    <input type="text" id="gSearch" placeholder="Filter text / id / tag..." size="24">
    <button class="btn" id="gReset">Fit view</button>
    <button class="btn" id="gReload">Reload</button>
    <span class="small" id="graphStatus">-</span>
    <span class="small">wheel: zoom &middot; canvas drag: pan &middot; node drag: move &middot; click node: details</span>
  </div>
  <div id="graphCanvasWrap">
    <canvas id="graphCanvas"></canvas>
    <div id="graphTip"></div>
    <div id="graphInfo"></div>
  </div>
</section>

<script>
let lastData = null;
let knownIds = new Set();
let firstLoad = true;

function esc(s) {
  return String(s == null ? '' : s)
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
function shortTime(ts) {
  if (!ts) return '';
  try { const d = new Date(ts); return d.toLocaleString(); } catch { return ts; }
}
function badgeClass(kind, type) {
  if (kind === 'rule') return 'b-rule';
  if (kind === 'gotcha') return 'b-gotcha';
  if (kind === 'decision') return 'b-decision';
  if (kind === 'log') return 'b-log';
  if (kind === 'design-state') return 'b-design-state';
  if (type === 'proposal') return 'b-proposal';
  if (type === 'node') return 'b-node';
  return 'b-note';
}
function kindLabel(n) {
  if (n.kind) return n.kind;
  return n.type || 'node';
}

function render(data) {
  lastData = data;
  document.getElementById('projectName').textContent = '(' + (data.project?.name || data.project || 'shiplab') + ')';
  const now = new Date().toLocaleTimeString();
  document.getElementById('statusLine').textContent =
    'DB: ' + data.dbPath + ' | updated: ' + now + ' | nodes: ' + data.nodes.length + ' | edges: ' + data.edgeCount;

  const counts = data.counts || [];
  const total = counts.reduce((a,c) => a + c.n, 0);
  const notes = counts.filter(c => c.type === 'note').reduce((a,c)=>a+c.n,0);
  const rules = counts.filter(c => c.kind === 'rule').reduce((a,c)=>a+c.n,0);
  document.getElementById('statNodes').textContent = total;
  document.getElementById('statEdges').textContent = data.edgeCount;
  document.getElementById('statNotes').textContent = notes;
  document.getElementById('statRules').textContent = rules;

  // state
  const st = data.state && data.state.body ? data.state.body : null;
  if (st) {
    const lines = [];
    if (st.step) lines.push('step: ' + st.step);
    if (st.next) lines.push('next: ' + st.next);
    if (st.last_result) lines.push('last_result: ' + st.last_result);
    if (st.goal) lines.push('goal: ' + st.goal);
    if (st.blocked) lines.push('blocked: ' + JSON.stringify(st.blocked));
    if (st.meta) lines.push('meta: ' + JSON.stringify(st.meta));
    if (Array.isArray(st.open_questions) && st.open_questions.length) lines.push('open_questions: ' + st.open_questions.join(' | '));
    document.getElementById('stateBox').textContent = lines.join('\\n') || JSON.stringify(st, null, 2);
  } else {
    document.getElementById('stateBox').textContent = '(no state)';
  }

  // edges
  const edgesBox = document.getElementById('edgesBox');
  const edges = (data.edges || []).slice(0, 30);
  if (!edges.length) {
    edgesBox.innerHTML = '<div class="empty">No edges yet</div>';
  } else {
    edgesBox.innerHTML = edges.map(e =>
      '<div class="edge"><span class="nid">' + esc(e.src) + '</span> <span class="rel">' + esc(e.rel) + '</span> <span class="nid">' + esc(e.dst) + '</span></div>'
    ).join('');
  }

  renderTimeline(data);
}

function renderTimeline(data) {
  const filterKind = document.getElementById('filterKind').value;
  const filterText = document.getElementById('filterText').value.toLowerCase().trim();
  let nodes = (data.nodes || []).slice();
  if (filterKind) nodes = nodes.filter(n => (n.kind || n.type) === filterKind);
  if (filterText) {
    nodes = nodes.filter(n => {
      const hay = [n.id, n.type, n.kind, n.text, n.model, ...(n.tags||[]), JSON.stringify(n.body||{})].join(' ').toLowerCase();
      return hay.includes(filterText);
    });
  }
  document.getElementById('shownCount').textContent = nodes.length + ' shown';

  const tl = document.getElementById('timeline');
  if (!nodes.length) { tl.innerHTML = '<div class="empty">No matching nodes</div>'; return; }

  const newIds = new Set();
  for (const n of nodes) {
    if (!firstLoad && !knownIds.has(n.id)) newIds.add(n.id);
    knownIds.add(n.id);
  }

  tl.innerHTML = nodes.map(n => {
    const isNew = newIds.has(n.id);
    const tags = (n.tags || []).map(t => '<span class="pill">' + esc(t) + '</span>').join(' ');
    const metaLine = [shortTime(n.created), n.id, n.model ? ('model=' + n.model) : ''].filter(Boolean).join(' · ');
    const bodyObj = n.body && typeof n.body === 'object' ? n.body : null;
    const detail = bodyObj ? JSON.stringify(bodyObj, null, 2) : String(n.text || '');
    const files = (bodyObj && Array.isArray(bodyObj.files) && bodyObj.files.length) ? bodyObj.files : [];
    const dataRef = (bodyObj && bodyObj.data_ref) ? bodyObj.data_ref : null;
    return '<div class="event ' + (isNew ? 'new' : '') + '" data-id="' + esc(n.id) + '">' +
      '<div class="event-head" onclick="toggleEvent(this)">' +
        '<span class="badge ' + badgeClass(n.kind, n.type) + '">' + esc(kindLabel(n)) + '</span>' +
        '<div class="event-title">' +
          '<div class="event-text">' + esc(n.text || '(no text)') + '</div>' +
          '<div class="event-meta"><span>' + esc(metaLine) + '</span>' + (tags ? '<span>' + tags + '</span>' : '') + '</div>' +
        '</div>' +
        '<span class="small">▸</span>' +
      '</div>' +
      '<div class="event-body">' +
        (files.length ? '<div class="kv"><span class="k">files:</span>' + esc(files.join(', ')) + '</div>' : '') +
        (dataRef ? '<div class="kv"><span class="k">data_ref:</span><pre>' + esc(JSON.stringify(dataRef, null, 2)) + '</pre></div>' : '') +
        '<div class="kv"><span class="k">detail:</span></div>' +
        '<pre>' + esc(detail) + '</pre>' +
      '</div>' +
    '</div>';
  }).join('');
  firstLoad = false;
}

function toggleEvent(head) {
  const ev = head.parentElement;
  ev.classList.toggle('open');
  const arrow = head.querySelector('.small');
  if (arrow) arrow.textContent = ev.classList.contains('open') ? '▾' : '▸';
}

async function refresh() {
  const pill = document.getElementById('livePill');
  try {
    const r = await fetch('/api/data?t=' + Date.now());
    const data = await r.json();
    if (!data.ok) {
      document.getElementById('statusLine').textContent = 'Error: ' + data.error;
      pill.textContent = 'ERROR';
      pill.className = 'pill warn';
      return;
    }
    pill.textContent = 'LIVE';
    pill.className = 'pill good';
    // preserve open state
    const openIds = new Set([...document.querySelectorAll('.event.open')].map(e => e.dataset.id));
    render(data);
    for (const id of openIds) {
      const el = document.querySelector('.event[data-id="' + CSS.escape(id) + '"]');
      if (el) { el.classList.add('open'); const a = el.querySelector('.event-head .small'); if (a) a.textContent = '▾'; }
    }
  } catch (e) {
    document.getElementById('statusLine').textContent = 'Fetch error: ' + e.message;
    pill.textContent = 'OFFLINE';
    pill.className = 'pill warn';
  }
}

document.getElementById('filterKind').addEventListener('change', () => { if (lastData) renderTimeline(lastData); });
document.getElementById('filterText').addEventListener('input', () => { if (lastData) renderTimeline(lastData); });

// ---------------------------------------------------------------- graph view
let graph = null;
let graphLoaded = false;
let graphAlpha = 1;
let graphRaf = 0;
let graphSelected = null;
let graphNeighbors = new Set();
let graphKind = '';
let graphQuery = '';
let graphView = { k: 1, tx: 0, ty: 0 };
let graphDrag = null;
let graphPan = null;
let graphHover = null;
let graphCtx = null;
let graphSize = { w: 0, h: 0, dpr: 1 };
const GRAPH_COLORS = {
  'resource-file-graph': '#ffd479', 'resource-section': '#7cc7ff', concept: '#d2a8ff',
  rule: '#7ee787', 'design-state': '#9ee0e0', result: '#ffb86c', knob: '#ff9ad5',
  weapon: '#ff8a65', defence: '#81c784', inventory: '#4dd0e1', theme: '#f48fb1',
  tool: '#b39ddb', gaps: '#ef9a9a', 'cluster-scope': '#a5d6a7', observation: '#90caf9',
  log: '#ffcc80', note: '#cfd8dc', closeout: '#b0bec5', lesson: '#c5e1a5', proposal: '#ce93d8',
  matrix: '#ffab91', 'matrix-row': '#ffab91', 'table-row': '#ffe082', 'table-intro': '#d7ccc8',
  'skill-map': '#80cbc4', 'progress-row': '#c5e1a5', goal: '#a5d6a7', procedure: '#90caf9',
  command: '#bcaaa4', query: '#80deea', stance: '#f0b67f', audit: '#9fa8da', chronicle: '#a1887f'
};
const GRAPH_PALETTE = ['#4fc3f7','#ba68c8','#aed581','#ffd54f','#4db6ac','#e57373','#90a4ae','#f06292'];

function graphColor(kind) {
  if (GRAPH_COLORS[kind]) return GRAPH_COLORS[kind];
  let h = 0; const s = String(kind || 'node');
  for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0;
  return GRAPH_PALETTE[h % GRAPH_PALETTE.length];
}

function showView(name) {
  const isGraph = name === 'graph';
  document.getElementById('dashView').style.display = isGraph ? 'none' : '';
  document.getElementById('graphView').style.display = isGraph ? 'block' : 'none';
  document.getElementById('tabDash').classList.toggle('on', !isGraph);
  document.getElementById('tabGraph').classList.toggle('on', isGraph);
  if (isGraph) {
    if (!graphLoaded) loadGraph(); else scheduleGraph();
  }
}

async function loadGraph() {
  const status = document.getElementById('graphStatus');
  status.textContent = 'loading graph...';
  try {
    const r = await fetch('/api/graph?t=' + Date.now());
    const data = await r.json();
    if (!data.ok) { status.textContent = 'Error: ' + data.error; return; }
    graphLoaded = true;
    buildGraph(data);
    status.textContent = graph.nodes.length + ' nodes, ' + graph.edges.length + ' edges';
  } catch (e) {
    status.textContent = 'Fetch error: ' + e.message;
  }
}

function buildGraph(data) {
  const byId = new Map();
  const nodes = [];
  function addNode(n) { byId.set(n.id, n); nodes.push(n); return n; }
  for (const raw of data.nodes) {
    addNode({
      id: raw.id, kind: raw.kind || raw.type || 'node', type: raw.type, status: raw.status,
      text: raw.text || '', tags: raw.tags || [], model: raw.model || '',
      deg: 0, x: 0, y: 0, vx: 0, vy: 0, fx: 0, fy: 0, r: 3
    });
  }
  // concept:* targets are edge endpoints, not node rows: make small hub nodes for them
  for (const e of data.edges) {
    for (const side of [e.src, e.dst]) {
      if (!byId.has(side) && side.indexOf('concept:') === 0) {
        const label = side.slice(8);
        addNode({
          id: side, kind: 'concept', type: 'concept', label: label, text: label,
          tags: [], model: '', deg: 0, x: 0, y: 0, vx: 0, vy: 0, fx: 0, fy: 0, r: 4
        });
      }
    }
  }
  const edges = [];
  for (const e of data.edges) {
    const a = byId.get(e.src), b = byId.get(e.dst);
    if (!a || !b) continue;
    edges.push({ s: a, t: b, rel: e.rel });
    a.deg++; b.deg++;
  }
  const n = nodes.length;
  for (let i = 0; i < n; i++) {
    const nd = nodes[i];
    const ang = i * 2.399963229728653;
    const rad = Math.sqrt(i + 1) * 14;
    nd.x = Math.cos(ang) * rad;
    nd.y = Math.sin(ang) * rad;
    nd.r = nd.kind === 'resource-file-graph' ? 5 : nd.kind === 'concept' ? 4
      : 2.5 + Math.min(3, Math.sqrt(nd.deg) * 0.5);
  }
  graph = { nodes, edges, byId };
  graphSelected = null;
  graphNeighbors = new Set();
  graphAlpha = 1;
  graphKind = '';
  graphQuery = '';
  document.getElementById('gSearch').value = '';
  document.getElementById('graphInfo').style.display = 'none';
  const counts = {};
  for (const nd of nodes) counts[nd.kind] = (counts[nd.kind] || 0) + 1;
  const sel = document.getElementById('gKind');
  sel.innerHTML = '<option value="">All kinds (' + nodes.length + ')</option>' +
    Object.keys(counts).sort().map(k => '<option value="' + esc(k) + '">' + esc(k) + ' (' + counts[k] + ')</option>').join('');
  graphView = { k: 1, tx: 0, ty: 0 };
  // run a short warm-up so Fit view frames a settled layout
  for (let i = 0; i < 120; i++) { graphTick(nodes, edges, 0.6); }
  resetGraphView();
  scheduleGraph();
}

function graphTick(nodes, edges, alpha) {
  const n = nodes.length;
  const repK = 700;
  for (let i = 0; i < n; i++) {
    const a = nodes[i];
    a.fx = 0; a.fy = 0;
    for (let j = i + 1; j < n; j++) {
      const b = nodes[j];
      let dx = b.x - a.x, dy = b.y - a.y;
      let d2 = dx * dx + dy * dy;
      if (d2 < 1) { d2 = 1; dx = Math.random() - 0.5; dy = Math.random() - 0.5; }
      if (d2 > 90000) continue;
      const f = repK / d2;
      const fx = dx * f, fy = dy * f;
      a.fx -= fx; a.fy -= fy;
      b.fx += fx; b.fy += fy;
    }
  }
  for (const e of edges) {
    const a = e.s, b = e.t;
    const dx = b.x - a.x, dy = b.y - a.y;
    const d = Math.sqrt(dx * dx + dy * dy) || 1;
    const target = (e.rel === 'in_file' || e.rel === 'contains') ? 42 : 66;
    const f = (d - target) * 0.035;
    const fx = dx / d * f, fy = dy / d * f;
    a.fx += fx; a.fy += fy;
    b.fx -= fx; b.fy -= fy;
  }
  for (const a of nodes) {
    if (a.drag) continue;
    a.fx -= a.x * 0.014;
    a.fy -= a.y * 0.014;
    a.vx = (a.vx + a.fx * alpha) * 0.82;
    a.vy = (a.vy + a.fy * alpha) * 0.82;
    const sp = Math.sqrt(a.vx * a.vx + a.vy * a.vy);
    if (sp > 45) { a.vx *= 45 / sp; a.vy *= 45 / sp; }
    a.x += a.vx;
    a.y += a.vy;
  }
}

function graphMatch(nd) {
  if (graphKind && nd.kind !== graphKind) return false;
  if (graphQuery) {
    const hay = (nd.id + ' ' + nd.kind + ' ' + (nd.label || '') + ' ' + nd.text + ' ' + nd.tags.join(' ')).toLowerCase();
    if (hay.indexOf(graphQuery) < 0) return false;
  }
  return true;
}

function graphLabel(nd) {
  if (nd.label) return nd.label;
  const first = String(nd.text || '').split('\\n').find(l => l.trim() && !l.startsWith('#')) || nd.text || nd.id;
  const clean = first.replace(/^#+\s*/, '').trim();
  return clean.length > 34 ? clean.slice(0, 33) + '\u2026' : clean;
}

function drawGraph() {
  const canvas = document.getElementById('graphCanvas');
  if (!graph || !canvas) return;
  const wrap = document.getElementById('graphCanvasWrap');
  const dpr = window.devicePixelRatio || 1;
  const w = wrap.clientWidth, h = wrap.clientHeight;
  if (w < 10 || h < 10) return;
  if (graphSize.w !== w || graphSize.h !== h || graphSize.dpr !== dpr) {
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    graphSize = { w, h, dpr };
  }
  if (!graphCtx) graphCtx = canvas.getContext('2d');
  const ctx = graphCtx;
  const t = graphView;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.setTransform(dpr * t.k, 0, 0, dpr * t.k, dpr * t.tx, dpr * t.ty);
  const sel = graphSelected;
  const matchSet = new Set();
  for (const nd of graph.nodes) if (graphMatch(nd)) matchSet.add(nd);

  // edges: all dim, then incident to selection bright
  ctx.lineWidth = 1 / t.k;
  ctx.strokeStyle = 'rgba(120,140,170,0.12)';
  ctx.beginPath();
  for (const e of graph.edges) {
    if (sel && (e.s === sel || e.t === sel)) continue;
    ctx.moveTo(e.s.x, e.s.y);
    ctx.lineTo(e.t.x, e.t.y);
  }
  ctx.stroke();
  if (sel) {
    ctx.strokeStyle = 'rgba(124,199,255,0.75)';
    ctx.lineWidth = 1.4 / t.k;
    ctx.beginPath();
    for (const e of graph.edges) {
      if (e.s !== sel && e.t !== sel) continue;
      ctx.moveTo(e.s.x, e.s.y);
      ctx.lineTo(e.t.x, e.t.y);
    }
    ctx.stroke();
  }

  // nodes
  for (const nd of graph.nodes) {
    let a = 1;
    if (sel) a = (nd === sel || graphNeighbors.has(nd.id)) ? 1 : 0.14;
    else if (graphKind || graphQuery) a = matchSet.has(nd) ? 1 : 0.12;
    ctx.globalAlpha = a;
    ctx.fillStyle = graphColor(nd.kind);
    ctx.beginPath();
    ctx.arc(nd.x, nd.y, nd.r, 0, Math.PI * 2);
    ctx.fill();
    if (nd === graphHover || nd === sel) {
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 1.5 / t.k;
      ctx.stroke();
    }
  }
  ctx.globalAlpha = 1;

  // labels: selected, its neighbors, and top-degree nodes when zoomed in
  const labels = new Set();
  if (sel) {
    labels.add(sel);
    for (const nd of graph.nodes) if (graphNeighbors.has(nd.id)) labels.add(nd);
  }
  const byDeg = graph.nodes.slice().sort((a, b) => b.deg - a.deg);
  for (const nd of byDeg) {
    if (labels.size >= 90) break;
    if (nd.kind === 'resource-file-graph' || nd.kind === 'concept') labels.add(nd);
  }
  if (t.k > 1.4) {
    for (const nd of byDeg) {
      if (labels.size >= 220) break;
      if (matchSet.has(nd)) labels.add(nd);
    }
  }
  ctx.font = (10 / t.k) + 'px ui-monospace, monospace';
  ctx.textBaseline = 'middle';
  for (const nd of labels) {
    let a = 1;
    if (sel) a = (nd === sel || graphNeighbors.has(nd.id)) ? 1 : 0.15;
    else if (graphKind || graphQuery) a = matchSet.has(nd) ? 1 : 0.12;
    ctx.globalAlpha = a;
    ctx.fillStyle = '#c9d1d9';
    ctx.fillText(graphLabel(nd), nd.x + nd.r + 3 / t.k, nd.y);
  }
  ctx.globalAlpha = 1;
}

function scheduleGraph() {
  if (!graphRaf) graphRaf = requestAnimationFrame(graphFrame);
}

function graphFrame() {
  graphRaf = 0;
  if (document.getElementById('graphView').style.display === 'none') return;
  if (!graph) return;
  if (graphAlpha > 0.006) {
    graphTick(graph.nodes, graph.edges, graphAlpha);
    graphAlpha *= 0.985;
  }
  drawGraph();
  if (graphAlpha > 0.006 || graphDrag || graphPan) scheduleGraph();
}

function resetGraphView() {
  if (!graph) return;
  const wrap = document.getElementById('graphCanvasWrap');
  const w = wrap.clientWidth || 800, h = wrap.clientHeight || 500;
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  for (const nd of graph.nodes) {
    if (nd.x < minX) minX = nd.x; if (nd.x > maxX) maxX = nd.x;
    if (nd.y < minY) minY = nd.y; if (nd.y > maxY) maxY = nd.y;
  }
  const bw = Math.max(40, maxX - minX), bh = Math.max(40, maxY - minY);
  const k = Math.max(0.1, Math.min(4, Math.min(w / (bw + 120), h / (bh + 120))));
  graphView = { k: k, tx: w / 2 - (minX + maxX) / 2 * k, ty: h / 2 - (minY + maxY) / 2 * k };
  scheduleGraph();
}

function graphScreenToWorld(mx, my) {
  return { x: (mx - graphView.tx) / graphView.k, y: (my - graphView.ty) / graphView.k };
}

function graphHitNode(mx, my) {
  if (!graph) return null;
  const p = graphScreenToWorld(mx, my);
  const hitR = 7 / graphView.k;
  for (let i = graph.nodes.length - 1; i >= 0; i--) {
    const nd = graph.nodes[i];
    const rr = Math.max(nd.r + 2, hitR);
    const dx = nd.x - p.x, dy = nd.y - p.y;
    if (dx * dx + dy * dy <= rr * rr) return nd;
  }
  return null;
}

function selectGraphNode(nd) {
  graphSelected = nd;
  graphNeighbors = new Set();
  const info = document.getElementById('graphInfo');
  if (!nd) { info.style.display = 'none'; scheduleGraph(); return; }
  const rels = {};
  for (const e of graph.edges) {
    if (e.s === nd) { graphNeighbors.add(e.t.id); const k = e.rel + ' \u2192'; (rels[k] = rels[k] || []).push(graphLabel(e.t)); }
    if (e.t === nd) { graphNeighbors.add(e.s.id); const k = '\u2190 ' + e.rel; (rels[k] = rels[k] || []).push(graphLabel(e.s)); }
  }
  const relLines = Object.keys(rels).map(k => {
    const arr = rels[k];
    return k + ' (' + arr.length + '): ' + arr.slice(0, 6).join('; ') + (arr.length > 6 ? ' ...' : '');
  });
  const tags = (nd.tags || []).map(t => '<span class="pill">' + esc(t) + '</span>').join(' ');
  info.innerHTML = '<h3>' + esc(graphLabel(nd)) + '</h3>' +
    '<div class="small">id: ' + esc(nd.id) + ' &middot; kind: ' + esc(nd.kind) + (nd.model ? ' &middot; model: ' + esc(nd.model) : '') + '</div>' +
    (tags ? '<div style="margin-top:6px;">' + tags + '</div>' : '') +
    '<pre>' + esc(nd.text || '') + '</pre>' +
    '<div class="small" style="margin-top:6px;">' + relLines.map(esc).join('<br>') + '</div>';
  info.style.display = 'block';
  graphAlpha = Math.max(graphAlpha, 0.25);
  scheduleGraph();
}

function wireGraph() {
  const canvas = document.getElementById('graphCanvas');
  const wrap = document.getElementById('graphCanvasWrap');
  const tip = document.getElementById('graphTip');
  function localXY(ev) {
    const r = canvas.getBoundingClientRect();
    return { x: ev.clientX - r.left, y: ev.clientY - r.top };
  }
  canvas.addEventListener('mousedown', (ev) => {
    if (!graph) return;
    const p = localXY(ev);
    const nd = graphHitNode(p.x, p.y);
    if (nd) {
      graphDrag = { node: nd, startX: nd.x, startY: nd.y, mx: p.x, my: p.y };
      nd.drag = true;
      graphAlpha = Math.max(graphAlpha, 0.35);
    } else {
      graphPan = { tx: graphView.tx, ty: graphView.ty, mx: p.x, my: p.y };
    }
    canvas.style.cursor = 'grabbing';
    scheduleGraph();
    ev.preventDefault();
  });
  window.addEventListener('mousemove', (ev) => {
    if (document.getElementById('graphView').style.display === 'none' || !graph) return;
    const p = localXY(ev);
    if (graphDrag) {
      const w = graphScreenToWorld(p.x, p.y);
      graphDrag.node.x = w.x;
      graphDrag.node.y = w.y;
      graphDrag.node.vx = 0; graphDrag.node.vy = 0;
      graphDrag = { node: graphDrag.node, mx: p.x, my: p.y };
      tip.style.display = 'none';
      scheduleGraph();
      return;
    }
    if (graphPan) {
      graphView.tx = graphPan.tx + (p.x - graphPan.mx);
      graphView.ty = graphPan.ty + (p.y - graphPan.my);
      scheduleGraph();
      return;
    }
    const nd = graphHitNode(p.x, p.y);
    if (nd !== graphHover) { graphHover = nd; scheduleGraph(); }
    if (nd) {
      tip.style.display = 'block';
      tip.style.left = Math.min(p.x + 14, wrap.clientWidth - 300) + 'px';
      tip.style.top = (p.y + 14) + 'px';
      tip.textContent = nd.kind + ' \u00b7 ' + graphLabel(nd) + '\\n' + nd.id + '\\n' + String(nd.text || '').slice(0, 160);
      canvas.style.cursor = 'pointer';
    } else {
      tip.style.display = 'none';
      canvas.style.cursor = graphPan ? 'grabbing' : 'grab';
    }
  });
  window.addEventListener('mouseup', () => {
    if (graphDrag) {
      graphDrag.node.drag = false;
      graphDrag = null;
      scheduleGraph();
    }
    if (graphPan) {
      graphPan = null;
      const canvasEl = document.getElementById('graphCanvas');
      if (canvasEl) canvasEl.style.cursor = 'grab';
    }
  });
  canvas.addEventListener('click', (ev) => {
    if (!graph) return;
    const p = localXY(ev);
    const nd = graphHitNode(p.x, p.y);
    selectGraphNode(nd);
  });
  canvas.addEventListener('wheel', (ev) => {
    if (!graph) return;
    ev.preventDefault();
    const p = localXY(ev);
    const factor = Math.exp(-ev.deltaY * 0.0012);
    const k2 = Math.max(0.08, Math.min(10, graphView.k * factor));
    const before = graphScreenToWorld(p.x, p.y);
    graphView.k = k2;
    graphView.tx = p.x - before.x * k2;
    graphView.ty = p.y - before.y * k2;
    scheduleGraph();
  }, { passive: false });
  window.addEventListener('resize', () => { if (document.getElementById('graphView').style.display !== 'none') scheduleGraph(); });

  document.getElementById('tabDash').addEventListener('click', () => showView('dash'));
  document.getElementById('tabGraph').addEventListener('click', () => showView('graph'));
  document.getElementById('gKind').addEventListener('change', (ev) => { graphKind = ev.target.value; scheduleGraph(); });
  document.getElementById('gSearch').addEventListener('input', (ev) => { graphQuery = ev.target.value.toLowerCase().trim(); scheduleGraph(); });
  document.getElementById('gReset').addEventListener('click', resetGraphView);
  document.getElementById('gReload').addEventListener('click', () => { graphLoaded = false; graph = null; loadGraph(); });
}
wireGraph();

refresh();
setInterval(() => {
  if (document.getElementById('autoRefresh').checked) refresh();
}, 5000);
</script>
</body>
</html>`;

const server = http.createServer((req, res) => {
  const url = new URL(req.url, `http://${req.headers.host || "localhost"}`);
  if (url.pathname === "/api/data") {
    try {
      const data = queryData();
      const body = JSON.stringify(data);
      res.writeHead(200, {
        "content-type": "application/json; charset=utf-8",
        "cache-control": "no-store",
        "access-control-allow-origin": "*",
      });
      res.end(body);
    } catch (e) {
      res.writeHead(500, { "content-type": "application/json" });
      res.end(JSON.stringify({ ok: false, error: e.message, stack: e.stack }));
    }
    return;
  }
  if (url.pathname === "/api/graph") {
    try {
      const body = JSON.stringify(queryGraph());
      res.writeHead(200, {
        "content-type": "application/json; charset=utf-8",
        "cache-control": "no-store",
        "access-control-allow-origin": "*",
      });
      res.end(body);
    } catch (e) {
      res.writeHead(500, { "content-type": "application/json" });
      res.end(JSON.stringify({ ok: false, error: e.message, stack: e.stack }));
    }
    return;
  }
  if (url.pathname === "/" || url.pathname === "/index.html") {
    res.writeHead(200, { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" });
    res.end(HTML);
    return;
  }
  res.writeHead(404, { "content-type": "text/plain" });
  res.end("not found");
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`Mosan dashboard running at http://127.0.0.1:${PORT}`);
  console.log(`DB: ${DB_PATH}`);
  console.log(`Project: ${PROJECT}`);
  console.log(`Refresh: 5s (browser)`);
});
