#!/usr/bin/env python3
"""Build the ship lab site: index, state, skill, ships, viewer, data.

    python3 build-site.py --source /path/to/StarDrive --out /path/to/site

Reads:

    .mosan/mosan.db (this checkout, project shiplab)      -> skill.html counts, crawl.html counts
    combat-data/STATE.html (game checkout, --source)      -> state.html (body reused)
    content/vanilla/*/*/designs/ships/*.design (this checkout) -> ships.html, viewer.html, content/
    content/stsa/*/*/designs/ships/*.design (this checkout)    -> viewer.html, crawl.html, crawl/
    assets/races/*.png (this checkout)                      -> assets/races/ (race banners)
    combat-data/catalog.txt (game checkout, --source, optional) -> viewer.html shipyard stats
    scripts/tools/*.py, scripts/specs/ (this checkout)     -> scripts/
    crawl/specs/ (this checkout)                           -> crawl/

The skill and the STSA crawl records live in the ship-lab Mosan database
(`.mosan/mosan.db`, project `shiplab`) and are served by the ship-lab MCP server;
no skill or reference file is read here. --source is the StarDrive checkout, used
only for STATE.html; it defaults to $STARDRIVE_ROOT, then /mnt/fire/StarDrive, and
the build refuses to write anything if that file is missing. Ships, scripts and
the crawl designs/specs are read from this checkout, so a default run does not
depend on the game checkout beyond STATE.html. The content-tree paths (vanilla
for ships.html, stsa for crawl.html) are recorded in the shiplab Mosan node
n_mxvgpgkj_603569 (mosan: p_mxvgpnkp_370a74). Writes the pages next to this file
by default, and in that in-place case never removes or overwrites a source tree
that is its own destination. Edit templates here.
"""

import argparse
import html
import json
import pathlib
import re
import shutil
import sqlite3
import sys

PAGES = [
    ("index.html", "Index"),
    ("state.html", "State"),
    ("skill.html", "Skill"),
    ("ships.html", "Ships"),
    ("vanilla.html", "Vanilla"),
    ("viewer.html", "Viewer"),
    ("data.html", "Data"),
    ("instrumentation.html", "Instrumentation"),
    ("carriers.html", "Carriers"),
    ("crawl.html", "Crawl"),
    ("fleet.html", "Fleet"),
]

CSS = """
:root{--bg:#14171c;--panel:#1b1f26;--ink:#e6e8ea;--dim:#8b949e;--line:#2b313a;
--gold:#ffd479;--link:#8ecbff;--ok:#8ad06a;--bad:#ff7a5c;--warn:#e0b34a}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 Georgia,serif}
a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}
code{font:12.5px ui-monospace,monospace;color:#c9d1d9;background:#20252d;padding:0 3px;border-radius:3px}
pre{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:12px 14px;
overflow:auto;font:12px/1.5 ui-monospace,monospace;color:#c9d1d9}
pre code{background:none;padding:0}
.bar{position:sticky;top:0;z-index:9;background:rgba(20,23,28,.94);border-bottom:1px solid var(--line)}
.bar .in{max-width:1240px;margin:0 auto;padding:10px 28px;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.btn{display:inline-block;font:12px ui-monospace,monospace;padding:5px 12px;border:1px solid #3a424e;
border-radius:999px;background:var(--panel);color:var(--ink)}
.btn:hover{border-color:var(--link);text-decoration:none}
.btn.on{border-color:#6b5a2b;background:#2a261b;color:var(--gold)}
.head{max-width:1240px;margin:0 auto;padding:34px 28px 6px}
h1{font-size:27px;margin:0 0 8px;line-height:1.25}
p.lede{color:var(--dim);max-width:82ch;margin:0 0 12px}
p{margin:0 0 10px}
.shell{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:40px;max-width:1240px;
margin:0 auto;padding:8px 28px 70px;align-items:start}
.shell.wide{grid-template-columns:minmax(0,1fr)}
@media(max-width:920px){.shell{grid-template-columns:1fr;gap:26px}}
main{min-width:0}
h2{font-size:12.5px;margin:30px 0 10px;color:#c9d1d9;text-transform:uppercase;letter-spacing:1.2px;
font-family:ui-monospace,monospace}
h3{font-size:15px;margin:26px 0 8px}
h4{font-size:13px;margin:20px 0 6px;color:#c9d1d9}
ul,ol{margin:0 0 10px;padding-left:22px}li{margin:0 0 6px}
table{border-collapse:collapse;width:100%;font:12.5px ui-monospace,monospace;margin:4px 0 12px}
th,td{text-align:left;padding:6px 9px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--dim);font-weight:normal}
td.n,.num{text-align:right;white-space:nowrap;color:var(--gold);font-variant-numeric:tabular-nums}
.note,.sub,.kicker{color:var(--dim);font-size:13px}
.facts{display:flex;gap:20px;flex-wrap:wrap;font:12px ui-monospace,monospace;color:#c9d1d9;
background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:9px 13px;margin:14px 0 0}
.facts b{color:var(--gold);font-weight:normal}
aside{position:sticky;top:56px;background:var(--panel);border:1px solid var(--line);border-radius:8px;
padding:4px 16px 14px;max-height:calc(100vh - 80px);overflow:auto;font-size:13px}
@media(max-width:920px){aside{position:static;max-height:none}}
aside h2{margin:14px 0 6px}
aside a{display:block;padding:3px 0;border-bottom:1px solid #232a33;color:#c9d1d9}
aside a:last-child{border-bottom:0}
aside a.l3{padding-left:12px;color:var(--dim)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:10px 0 4px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px;display:block}
.card b{font-size:22px;display:block;margin-bottom:2px;color:var(--gold);font-weight:normal}
.card span{color:var(--dim);font-size:12.5px;display:block;line-height:1.45}
.card:hover{border-color:var(--link);text-decoration:none}
.pbar{background:#232c3a;border-radius:4px;height:6px;margin-top:6px;overflow:hidden}
.pbar i{display:block;height:100%;background:#4ea1ff}
tr.mute td{opacity:.62}
.good{color:var(--ok)}.bad{color:var(--bad)}.warn{color:var(--warn)}
.sig{font:12px/1.5 ui-monospace,monospace;color:#b9c7d6}
details{border-bottom:1px solid var(--line);padding:6px 0}
summary{cursor:pointer;font:12.5px ui-monospace,monospace;color:#c9d1d9}
summary b{color:var(--ink);font-weight:normal}
.legend{font:11.5px/1.6 ui-monospace,monospace;color:var(--dim)}
.meta{font:12px ui-monospace,monospace;color:var(--dim);border-top:1px solid var(--line);
margin-top:34px;padding-top:10px}
blockquote{margin:0 0 12px;padding:2px 0 2px 14px;border-left:2px solid var(--line);color:var(--dim)}
hr{border:0;border-top:1px solid var(--line);margin:26px 0}
/* ship viewer */
.vlayout{display:grid;grid-template-columns:300px minmax(0,1fr);gap:20px;align-items:start;margin-top:12px}
.vlib{position:sticky;top:56px;max-height:calc(100vh - 76px);display:flex;flex-direction:column;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.vlib-top{padding:10px;border-bottom:1px solid var(--line);display:flex;flex-direction:column;gap:8px}
.vlib-top input[type=search]{width:100%;background:#12151a;color:var(--ink);border:1px solid #3a424e;border-radius:6px;padding:6px 8px;font:12.5px ui-monospace,monospace}
.vtoggles{display:flex;flex-wrap:wrap;gap:4px 12px;font:12px ui-monospace,monospace;color:#c9d1d9}
.vtoggles label{display:inline-flex;align-items:center;gap:4px;cursor:pointer}
.vcount{font:11.5px ui-monospace,monospace;color:var(--dim)}
.vlib-tree{overflow:auto;padding:6px 8px 14px;font:12.5px ui-monospace,monospace}
.vgroup{border-bottom:0;padding:0}
.vgroup>summary{list-style:none;cursor:pointer;padding:3px 4px;border-radius:5px;color:#c9d1d9;display:flex;justify-content:space-between;gap:8px}
.vgroup>summary::-webkit-details-marker{display:none}
.vgroup>summary:hover{background:#232a34}
.vgroup>summary .cnt{color:var(--dim);font-size:11px}
.vgroup>summary .ar{display:inline-block;width:10px;color:var(--dim)}
.vgroup>summary .ar::before{content:'▸'}
.vgroup[open]>summary .ar::before{content:'▾'}
.vkids{padding-left:10px}
.vship{display:flex;gap:5px;align-items:center;width:100%;text-align:left;background:none;border:0;color:#c9d1d9;font:inherit;padding:3px 6px;border-radius:5px;cursor:pointer}
.vship:hover{background:#232a34;color:var(--ink)}
.vship.on{background:#2a261b;color:var(--gold)}
.vship .nm{flex:1 1 auto;min-width:0;overflow-wrap:anywhere}
.vbadge{font-size:10px;border:1px solid #3a424e;border-radius:999px;padding:0 5px;color:var(--dim);flex:0 0 auto;line-height:1.5}
.vbadge.champ{color:var(--gold);border-color:#6b5a2b}
.vbadge.pack{color:var(--ok);border-color:#365c2d}
.vbadge.evo{color:#8fd3e6;border-color:#2f5d6b}
.vempty{color:var(--dim);padding:12px 4px}
@media(max-width:920px){.vlayout{grid-template-columns:1fr}.vlib{position:static;max-height:56vh}}
.vcard{background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden;min-width:0}
.vhead{display:flex;gap:12px;align-items:stretch;border-bottom:1px solid var(--line);padding:10px 12px;flex-wrap:wrap}
.vbanner{flex:0 0 132px;min-height:48px;border-radius:6px;overflow:hidden;background:#0e1116;border:1px solid var(--line);display:flex;align-items:center;justify-content:center}
.vbanner img{display:block;width:100%;height:auto}
.emblem{width:100%;height:100%;min-height:48px;display:flex;align-items:center;justify-content:center;font:600 20px ui-monospace,monospace;letter-spacing:2px;color:#fff;background:linear-gradient(135deg,hsl(var(--h) 42% 32%),hsl(var(--h) 48% 18%))}
.vtitle{flex:1 1 260px;min-width:0}
.vtitle h2{margin:0 0 4px;font:16px/1.3 Georgia,serif;letter-spacing:0;text-transform:none;color:var(--ink)}
.chips{display:flex;flex-wrap:wrap;gap:5px}
.chip{font:11px ui-monospace,monospace;border:1px solid #3a424e;border-radius:999px;padding:1px 8px;color:#c9d1d9;background:#171b21}
.chip.fleet{border-color:#6b5a2b;color:var(--gold)}
.chip.role{border-color:#2f5d6b;color:#8fd3e6}
.chip.cluster{border-color:#5b4a7a;color:#c9b3f0}
.chip.pack{border-color:#365c2d;color:var(--ok)}
.chip.champ{border-color:#6b5a2b;color:var(--gold)}
.vmeta{display:grid;grid-template-columns:repeat(auto-fit,minmax(115px,1fr));gap:5px 12px;margin:8px 0 0;font:11px ui-monospace,monospace}
.vmeta div{display:flex;flex-direction:column;min-width:0}
.vmeta span{color:var(--dim);text-transform:uppercase;letter-spacing:.5px;font-size:9.5px}
.vmeta b{color:#d7dee6;font-weight:normal;overflow-wrap:anywhere}
.vmeta b.yes{color:var(--ok)}
.vmeta b.no{color:var(--dim)}
.intent{margin:6px 0 0;font-style:italic;color:#c9d1d9;font-size:13px}
.vbody{display:flex;gap:14px;padding:12px;align-items:flex-start;flex-wrap:wrap}
.vgrid{flex:1 1 320px;min-width:0;max-width:600px;background:#0f1216;border:1px solid var(--line);border-radius:6px;padding:8px}
.vgrid svg{display:block;width:100%;height:auto;shape-rendering:crispEdges}
.vside{flex:1 1 190px;min-width:0;font:11.5px/1.55 ui-monospace,monospace;color:#c9d1d9}
.vside h4{margin:0 0 4px;font:11px ui-monospace,monospace;letter-spacing:1px;text-transform:uppercase;color:var(--dim)}
.vside h4 .sub{text-transform:none;letter-spacing:0;font-size:10px}
.vside .legend{display:flex;flex-wrap:wrap;gap:3px 10px;margin:0 0 8px}
.vside .legend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:4px;vertical-align:-1px}
.modlist{list-style:none;margin:0;padding:0;columns:2;column-gap:12px}
.modlist li{margin:0 0 1px;break-inside:avoid;overflow-wrap:anywhere}
.modlist b{color:var(--gold);font-weight:normal}
.modlist .sub{font-size:10.5px}
.vfoot{border-top:1px solid var(--line);padding:9px 12px 10px;background:#171b21}
.vstats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:6px 14px;font:11px ui-monospace,monospace}
.vstats div{display:flex;flex-direction:column}
.vstats span{color:var(--dim);text-transform:uppercase;letter-spacing:.6px;font-size:10px}
.vstats b{color:#d7dee6;font-weight:normal}
.vpath{margin-top:8px;font:11px ui-monospace,monospace;overflow-wrap:anywhere}
.vnote{color:var(--warn);font:11px ui-monospace,monospace;margin-top:6px}
"""


def esc(text):
    return html.escape(text, quote=False)


def _same(a, b):
    try:
        return pathlib.Path(a).resolve() == pathlib.Path(b).resolve()
    except OSError:
        return False


def _copy_file(src, dst):
    dst = pathlib.Path(dst)
    if _same(src, dst):
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def _copy_tree(src, dst):
    src, dst = pathlib.Path(src), pathlib.Path(dst)
    if _same(src, dst) or not src.exists():
        return
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))


def _here():
    return pathlib.Path(__file__).resolve().parent


MOSAN_PROJECT = "shiplab"
MOSAN_CRAWL_LEDGER = "references/mods/stsa/records/crawl-ledger.md"


def _mosan_db(here):
    return here / ".mosan" / "mosan.db"


def matrix_rows(here):
    """The evidence-matrix rows, read as Mosan nodes (references/meta/evidence.md)."""
    db = _mosan_db(here)
    if not db.is_file():
        return []
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        texts = [r[0] or "" for r in con.execute(
            "SELECT text FROM nodes WHERE project=? AND kind='matrix-row'", (MOSAN_PROJECT,))]
    finally:
        con.close()
    return [ln for ln in texts if re.match(r"^\| (?:\*\*)?M\d+", ln)]


def crawl_stats(here):
    """Race count and ledger rows, read as Mosan nodes (not the removed references)."""
    db = _mosan_db(here)
    if not db.is_file():
        return 0, []
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        races = con.execute(
            "SELECT COUNT(*) FROM nodes n JOIN edges e ON e.project=n.project AND e.src=n.id "
            "JOIN nodes f ON f.project=n.project AND f.id=e.dst "
            "WHERE n.project=? AND e.rel='in_file' AND n.kind='table-intro' "
            "AND f.kind='resource-file-graph' AND json_extract(f.body,'$.meta.path')=? "
            "AND n.text LIKE '## %'", (MOSAN_PROJECT, MOSAN_CRAWL_LEDGER)).fetchone()[0]
        texts = [r[0] or "" for r in con.execute(
            "SELECT n.text FROM nodes n JOIN edges e ON e.project=n.project AND e.src=n.id "
            "JOIN nodes f ON f.project=n.project AND f.id=e.dst "
            "WHERE n.project=? AND e.rel='in_file' AND n.kind='table-row' "
            "AND f.kind='resource-file-graph' AND json_extract(f.body,'$.meta.path')=?",
            (MOSAN_PROJECT, MOSAN_CRAWL_LEDGER))]
    finally:
        con.close()
    return races, [ln for ln in texts if re.match(r"^\| \d+", ln)]


def inline(text):
    """Escape, then the inline markdown the skill actually uses.

    Code spans are stashed before emphasis runs, so a ``*`` inside a code span can never pair
    with one outside it and unbalance the tags.
    """
    s = esc(text)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)
    codes = []

    def stash(m):
        codes.append(m.group(1))
        return "\x00%d\x01" % (len(codes) - 1)

    s = re.sub(r"`([^`]+)`", stash, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?!\w)", r"<i>\1</i>", s)
    for i, code in enumerate(codes):
        s = s.replace("\x00%d\x01" % i, "<code>%s</code>" % code)
    return s


def slug(text):
    s = re.sub(r"<[^>]+>", "", text)
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s or "section"


def split_row(row):
    """Split a markdown table row on pipes that are not inside code spans."""
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|"):
        row = row[:-1]
    out, buf, code = [], [], False
    for ch in row:
        if ch == "`":
            code = not code
        if ch == "|" and not code:
            out.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    out.append("".join(buf))
    return [c.strip() for c in out]


def markdown(text):
    """A markdown subset: headings, tables, lists, fences, quotes, rules, paragraphs."""
    if text.startswith("---\n"):  # front matter
        end = text.find("\n---", 4)
        if end != -1:
            text = text[end + 4:].lstrip("\n")
    lines = text.splitlines()
    out, toc = [], []
    i = 0
    para = []

    def flush():
        if para:
            out.append("<p>%s</p>" % inline(" ".join(para)))
            para.clear()

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            flush()
            lang = stripped[3:].strip()
            body = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                body.append(lines[i])
                i += 1
            i += 1
            cls = ' class="lang-%s"' % lang if lang else ""
            out.append("<pre><code%s>%s</code></pre>" % (cls, esc("\n".join(body))))
            continue

        if not stripped:
            flush()
            i += 1
            continue

        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            flush()
            level = len(m.group(1))
            raw = m.group(2).strip()
            hid = slug(raw)
            toc.append((level, inline(raw), hid))
            out.append('<h%d id="%s">%s</h%d>' % (level, hid, inline(raw), level))
            i += 1
            continue

        if re.match(r"^(-{3,}|\*{3,})$", stripped):
            flush()
            out.append("<hr>")
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            flush()
            head = split_row(lines[i])
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            buf = ["<table><thead><tr>"]
            buf += ["<th%s>%s</th>" % (' class="num"' if re.search(r"num", h) else "", inline(h)) for h in head]
            buf.append("</tr></thead><tbody>")
            for r in rows:
                buf.append("<tr>")
                for c in r:
                    cls = ""
                    if re.search(r"\bnum\b", c):
                        cls = ' class="num"'
                    buf.append("<td%s>%s</td>" % (cls, inline(c)))
                buf.append("</tr>")
            buf.append("</tbody></table>")
            out.append("".join(buf))
            continue

        if stripped.startswith(">"):
            flush()
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append("<blockquote>%s</blockquote>" % inline(" ".join(buf)))
            continue

        m = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", line)
        if m:
            flush()
            ordered = bool(re.match(r"\d", m.group(2)))
            depth = len(m.group(1)) // 2
            tag = "ol" if ordered else "ul"
            items = []
            while i < len(lines):
                mm = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", lines[i])
                if not mm:
                    break
                body = mm.group(3).strip()
                i += 1
                # continuation lines, indented under the item
                while i < len(lines) and lines[i].strip() and not re.match(
                        r"^(\s*)([-*+]|\d+[.)])\s+", lines[i]) and not lines[i].strip().startswith(("|", "#", "```")):
                    if lines[i].startswith("    ") or lines[i].startswith("\t"):
                        body += " " + lines[i].strip()
                        i += 1
                    else:
                        break
                items.append("<li>%s</li>" % inline(body))
            style = ' style="margin-left:%dpx"' % (depth * 18) if depth else ""
            out.append("<%s%s>%s</%s>" % (tag, style, "".join(items), tag))
            continue

        para.append(stripped)
        i += 1

    flush()
    return "\n".join(out), toc


def shell(title, active, body, lede="", facts="", aside="", wide=False):
    nav = "".join(
        '<a class="btn%s" href="%s">%s</a>' % (" on" if href == active else "", href, label)
        for href, label in PAGES
    )
    nav += ('<a class="btn" href="https://github.com/crunchygremlin/stardrive-ship-lab">'
            "Repository &nearr;</a>")
    head = '<div class="head"><h1>%s</h1>' % esc(title)
    if lede:
        head += '<p class="lede">%s</p>' % lede
    if facts:
        head += '<div class="facts">%s</div>' % facts
    head += "</div>"
    inner = head + '<div class="shell%s"><main>%s</main>%s</div>' % (
        " wide" if wide else "", body, '<aside>%s</aside>' % aside if aside else "")
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            "<title>%s &mdash; StarDrive ship lab</title><style>%s</style></head><body>"
            '<nav class="bar"><div class="in">%s</div></nav>%s</body></html>\n'
            % (esc(title), CSS, nav, inner))


# --------------------------------------------------------------------------- designs

MODULE_SHORT = {}


def parse_design(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    kv, mods = {}, []
    i = 0
    while i < len(lines):
        line = lines[i]
        if "=" in line and not line.startswith(" ") and not re.match(r"^\d", line):
            key, value = line.split("=", 1)
            kv[key.strip()] = value.strip()
            i += 1
            if key.strip() == "Modules":
                for _ in range(int(value)):
                    while i < len(lines) and (not lines[i].strip() or lines[i].lstrip().startswith("#")):
                        i += 1
                    if i >= len(lines):
                        break
                    parts = lines[i].split(";")
                    if len(parts) < 2:
                        i += 1
                        continue
                    xy = parts[0].split(",")
                    uid = int(parts[1])
                    w = h = 1
                    if len(parts) > 2 and "," in parts[2]:
                        wh = parts[2].split(",")
                        w, h = int(wh[0]), int(wh[1])
                    mods.append((int(xy[0]), int(xy[1]), uid, w, h))
                    i += 1
            continue
        i += 1
    uids = [u for u in kv.get("ModuleUIDs", "").split(";") if u]
    return kv, uids, mods


def signature(uids, mods):
    """modules x cells, heaviest first, exactly the shape the state page uses."""
    total = {}
    for x, y, uid, w, h in mods:
        name = uids[uid] if uid < len(uids) else "uid%d" % uid
        count, cells = total.get(name, (0, 0))
        total[name] = (count + 1, cells + w * h)
    ordered = sorted(total.items(), key=lambda kv: (-kv[1][1], kv[0]))
    parts = []
    for name, (count, cells) in ordered:
        cells_txt = "%d&times;%dc" % (count, cells) if count > 1 else "%d&times;%dc" % (1, cells)
        parts.append("<code>%s</code> %s" % (esc(name), cells_txt))
    return " &middot; ".join(parts), total


def grid(uids, mods, hull):
    size = hull.split("Size=")[-1] if "Size=" in hull else ""
    m = re.search(r"(\d+),(\d+)", size)
    wide, tall = (int(m.group(1)), int(m.group(2))) if m else (6, 18)
    cells = [[" "] * wide for _ in range(tall)]
    letter = {}
    for x, y, uid, w, h in mods:
        name = uids[uid] if uid < len(uids) else "uid%d" % uid
        if name not in letter:
            letter[name] = "0123456789abcdefghijklmnopqrstuvwxyz"[len(letter) % 36]
        for dx in range(w):
            for dy in range(h):
                if 0 <= y + dy < tall and 0 <= x + dx < wide:
                    cells[y + dy][x + dx] = letter[name]
    art = "\n".join("".join(row) for row in cells)
    legend = " &nbsp; ".join("<b>%s</b> %s" % (esc(v), esc(k)) for k, v in letter.items())
    return art, legend


def ships_page(src, out):
    # The vanilla content tree only: content/vanilla/<race>/<cluster>/designs/ships/.
    # The STSA crawl designs are on crawl.html.
    root = _here()
    designs = sorted((root / "content" / "vanilla").glob("*/*/designs/ships/*.design"))
    rows, details = [], []
    for path in designs:
        kv, uids, mods = parse_design(path)
        name = kv.get("Name", path.stem)
        hull = kv.get("Hull", "?")
        stance = kv.get("DefaultCombatState", "?")
        size = kv.get("Size", "?")
        used = sum(w * h for _, _, _, w, h in mods)
        sig, _ = signature(uids, mods)
        rel = path.relative_to(root)
        _copy_file(path, out / rel)
        rows.append(
            '<tr><td><a href="%s">%s</a></td><td class="sub">%s</td><td class="sub">%s</td>'
            '<td class="num">%d / %s</td><td class="sig">%s</td></tr>'
            % (esc(rel.as_posix().replace(" ", "%20")), esc(name), esc(hull.split("/")[-1]),
               esc(stance), used, esc(size), sig))
        art, legend = grid(uids, mods, "Size=" + size)
        details.append(
            '<details><summary><b>%s</b> &middot; %s &middot; %s &middot; %d cells</summary>'
            '<pre>%s</pre><p class="legend">%s</p><p class="legend">%s</p></details>'
            % (esc(name), esc(hull.split("/")[-1]), esc(stance), used, art, legend,
               " ".join("<code>%s</code>" % esc(u) for u in uids)))
    body = ("<h2>The %d vanilla designs</h2>"
            '<p class="note">Every one is a <code>.design</code> file under '
            "<code>content/vanilla/&lt;race&gt;/&lt;cluster|role&gt;/designs/ships/</code>. "
            "The drawn layouts, race banners and shipyard stats are on <a href=\"viewer.html\">the viewer</a>. "
            "The signature is modules &times; cells, read from the placement lines; the hull column is "
            "the hull family, so <code>Heavy Gunboat</code> is 6&times;18 and 94 usable cells.</p>"
            "<table><thead><tr><th>design</th><th>hull</th><th>stance</th><th>cells</th>"
            "<th>module signature</th></tr></thead><tbody>%s</tbody></table>"
            % (len(designs), "".join(rows)))
    body += "<h2>Layouts</h2><p class=note>One cell per character, the left edge is the bow; the letter " \
            "key is under each grid.</p>" + "".join(details)
    return shell("Ships", "ships.html", body,
                 lede="%d vanilla designs, with the one thing that matters: what is bolted on, and "
                      "how many cells it costs. The champion subset is on the state page; this is the "
                      "whole content tree." % len(designs),
                 facts="<span>designs: <b>%d</b></span><span>hull: <b>Heavy Gunboat 6&times;18</b></span>"
                       "<span>era: <b>1,830</b></span><span>tree: <b>content/vanilla</b></span>" % len(designs))


# --------------------------------------------------------------------------- viewer

VIEWER_ROLE_FOLDERS = {"fighter", "corvette", "frigate", "cruiser", "battleship", "capital", "freighter"}
VIEWER_TYPE_CLASS = {
    "PowerPlant": "power", "FuelCell": "power", "PowerConduit": "conduit",
    "Engine": "engine", "Turret": "weapon", "MainGun": "weapon",
    "MissileLauncher": "weapon", "Weapon": "weapon", "Bomb": "weapon",
    "Armor": "armor", "Command": "command", "Shield": "shield",
    "Storage": "storage", "Hangar": "hangar", "Drone": "hangar",
    "Troop": "hangar", "Sensors": "special", "Special": "special",
}
VIEWER_RACE_LABELS = {"human": "Human / Terran", "species8472": "Species 8472",
                      "orion-syndicate": "Orion Syndicate", "freeborg": "FreeBorg"}


def read_catalog(src):
    """Read MODULE and HULL rows from the game's combat-data/catalog.txt (optional)."""
    mods, hulls = {}, {}
    path = pathlib.Path(src) / "combat-data" / "catalog.txt"
    if not path.is_file():
        return mods, hulls
    for line in path.open(encoding="utf-8", errors="replace"):
        p = line.rstrip("\r\n").split("|")
        try:
            if p[0] == "MODULE" and len(p) >= 30:
                mods[p[1]] = {
                    "type": p[2], "cost": float(p[5]), "mass": float(p[6]),
                    "hp": float(p[7]), "power": float(p[8]), "flow": float(p[10]),
                    "store": float(p[11]), "shield": float(p[12]), "dps": float(p[24]),
                    "range": float(p[25]), "ordfire": float(p[28]),
                }
            elif p[0] == "HULL" and len(p) >= 7:
                hulls[p[1]] = {"name": p[2], "role": p[3], "race": p[4],
                               "size": p[5], "slots": int(p[6])}
        except (ValueError, IndexError):
            continue
    return mods, hulls


def module_class(uid, catalog):
    m = catalog.get(uid)
    if m:
        return VIEWER_TYPE_CLASS.get(m["type"], "special")
    u = uid.lower()
    if "conduit" in u:
        return "conduit"
    if any(k in u for k in ("armor", "armour", "alloy", "plasteel", "bulkhead")):
        return "armor"
    if "shield" in u or "sheald" in u:
        return "shield"
    if "engine" in u or "warp" in u or "thruster" in u:
        return "engine"
    if any(k in u for k in ("reactor", "warpcore", "core", "battery", "cell", "amplifier")):
        return "power"
    if any(k in u for k in ("turret", "turet", "cannon", "beam", "laser", "phasor", "disruptor",
                            "railgun", "missile", "torpedo", "lrm", "srm", "rocket", "plasma",
                            "pulse", "flak", "weapon")):
        return "weapon"
    if "cockpit" in u or "bridge" in u or "command" in u:
        return "command"
    if any(k in u for k in ("bay", "hangar", "fighter", "drone")):
        return "hangar"
    if any(k in u for k in ("locker", "cargo", "hold", "deck", "container", "fabricator",
                            "supply", "storage", "tank")):
        return "storage"
    return "special"


def _round_stat(v):
    return int(round(v)) if abs(v - round(v)) < 0.05 else round(v, 1)


def viewer_data(here, src):
    catalog, hulls = read_catalog(src)
    races = {}
    designs = []
    for content in ("vanilla", "stsa"):
        base = here / "content" / content
        if not base.is_dir():
            continue
        for race_dir in sorted(p for p in base.iterdir() if p.is_dir()):
            race = race_dir.name
            if race not in races:
                banner = here / "assets" / "races" / (race + ".png")
                label = VIEWER_RACE_LABELS.get(race, race.replace("-", " ").title())
                races[race] = {"label": label,
                               "banner": ("assets/races/%s.png" % race) if banner.is_file() else None}
        for path in sorted(base.glob("*/*/designs/ships/*.design")):
            rel = path.relative_to(base).parts
            race, folder = rel[0], rel[1]
            if content == "stsa":
                folder_kind = "cluster"
            elif race == "human":
                folder_kind = "cluster"
            else:
                folder_kind = "role" if folder in VIEWER_ROLE_FOLDERS else "cluster"
            kv, uids, mods = parse_design(path)
            name = kv.get("Name", path.stem)
            hull = kv.get("Hull", "?")
            m = re.search(r"(\d+)\s*,\s*(\d+)", kv.get("Size", ""))
            wide, tall = (int(m.group(1)), int(m.group(2))) if m else (6, 18)
            counts = {}
            for x, y, uid, w, h in mods:
                uname = uids[uid] if uid < len(uids) else "uid%d" % uid
                c = counts.get(uname)
                counts[uname] = (c[0] + 1, c[1] + w * h) if c else (1, w * h)
            cells = sum(w * h for _, _, _, w, h in mods)
            classes = {str(i): module_class(u, catalog) for i, u in enumerate(uids) if u in counts}
            hp = shield = store = flow = draw = dps = ordnance = cost = mass = 0.0
            weapons = 0
            max_range = 0.0
            missing = 0
            for uname, (cnt, _c) in counts.items():
                md = catalog.get(uname)
                if not md:
                    missing += 1
                    continue
                hp += md["hp"] * cnt
                shield += md["shield"] * cnt
                store += md["store"] * cnt
                flow += md["flow"] * cnt
                draw += md["power"] * cnt
                cost += md["cost"] * cnt
                mass += md["mass"] * cnt
                if md["dps"] > 0:
                    weapons += cnt
                    dps += md["dps"] * cnt
                    ordnance += md["ordfire"] * cnt
                    max_range = max(max_range, md["range"])
            hinfo = hulls.get(hull)
            slots = hinfo["slots"] if hinfo else None
            completion = round(100.0 * cells / slots) if slots else None
            have = bool(catalog) and missing == 0 and bool(mods)
            stats = {
                "cells": cells, "slots": slots, "completion": completion,
                "modules": len(mods), "distinct": len(counts), "catalog": have,
                "hp": _round_stat(hp) if have else None,
                "shield": _round_stat(shield) if have else None,
                "store": _round_stat(store) if have else None,
                "flow": _round_stat(flow) if have else None,
                "draw": _round_stat(draw) if have else None,
                "weapons": weapons if have else None,
                "dps": _round_stat(dps) if have else None,
                "max_range": _round_stat(max_range) if have else None,
                "ordnance": _round_stat(ordnance) if have else None,
                "cost": _round_stat(cost) if have else None,
                "mass": _round_stat(mass) if have else None,
            }
            rinfo = races[race]
            try:
                evolutions = int(kv.get("Evolutions", "0"))
            except ValueError:
                evolutions = 0
            designs.append({
                "name": name, "path": path.relative_to(here).as_posix(),
                "content": content, "race": race, "race_label": rinfo["label"],
                "banner": rinfo["banner"], "folder": folder, "folder_kind": folder_kind,
                "cluster": kv.get("Cluster", folder),
                "champion": kv.get("ClassChampion", "False").strip().lower() == "true",
                "pack_ready": kv.get("ShipPackReady", "False").strip().lower() == "true",
                "evolutions": evolutions,
                "role": kv.get("Role", ""), "stance": kv.get("DefaultCombatState", ""),
                "fleet": kv.get("FleetPosition", ""), "intent": kv.get("Intention", ""),
                "category": kv.get("ShipCategory", ""), "hull": hull,
                "size": [wide, tall], "uids": uids,
                "mods": [[x, y, uid, w, h] for x, y, uid, w, h in mods],
                "counts": [[u, c[0], c[1]] for u, c in sorted(
                    counts.items(), key=lambda it: (-it[1][1], it[0]))],
                "classes": classes, "stats": stats,
            })
    return {"designs": designs, "races": races}


VIEWER_JS = r"""
const D = __DATA__;
const COLOURS = {power:'#c08a12',conduit:'#4a4f57',engine:'#2f6fb3',weapon:'#b3402f',armor:'#7b8794',shield:'#1f8fa8',command:'#2f8f5b',storage:'#7a4fa3',hangar:'#9b6b2f',special:'#6b7280'};
const CLASS_LABELS = {power:'power',conduit:'conduit',engine:'engine',weapon:'weapon',armor:'armour',shield:'shield',command:'command',storage:'storage',hangar:'hangar',special:'other'};
const CLASS_ORDER = ['power','conduit','engine','weapon','armor','shield','command','storage','hangar','special'];
const CONTENT_LABELS = {vanilla:'Vanilla', stsa:'STSA'};
const $ = id => document.getElementById(id);
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function fmt(v){ if (v == null) return '—'; const a = Math.abs(v); if (a >= 1000000) return (v/1000000).toFixed(2)+'M'; if (a >= 10000) return (v/1000).toFixed(1)+'k'; return Number.isInteger(v) ? String(v) : String(+v.toFixed(1)); }
function hue(s){ let h = 0; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 360; return h; }
let selected = null;
function byPath(path){
  for (const d of D.designs) if (d.path === path) return d;
  return null;
}
function badgeHTML(d){
  let b = '';
  if (d.champion) b += '<span class="vbadge champ" title="ClassChampion=True">★</span>';
  if (d.pack_ready) b += '<span class="vbadge pack" title="ShipPackReady=True">pack</span>';
  if (d.evolutions) b += '<span class="vbadge evo" title="Evolutions">e' + d.evolutions + '</span>';
  return b;
}
function treeHTML(list, expandAll){
  const sel = byPath(selected);
  const out = [];
  for (const c of ['vanilla', 'stsa']){
    const cds = list.filter(d => d.content === c);
    if (!cds.length) continue;
    const races = [...new Set(cds.map(d => d.race))].sort((a, b) => D.races[a].label.localeCompare(D.races[b].label));
    out.push('<details class="vgroup" open><summary><span><span class="ar"></span>' + esc(CONTENT_LABELS[c] || c) + '</span><span class="cnt">' + cds.length + '</span></summary><div class="vkids">');
    for (const r of races){
      const rds = cds.filter(d => d.race === r);
      const folders = [...new Set(rds.map(d => d.folder))].sort((a, b) => a.localeCompare(b));
      const openRace = expandAll || (sel && sel.content === c && sel.race === r);
      out.push('<details class="vgroup"' + (openRace ? ' open' : '') + '><summary><span><span class="ar"></span>' + esc(D.races[r].label) + '</span><span class="cnt">' + rds.length + '</span></summary><div class="vkids">');
      for (const f of folders){
        const fds = rds.filter(d => d.folder === f).sort((a, b) => a.name.localeCompare(b.name));
        const kind = fds[0].folder_kind;
        const openFolder = expandAll || (sel && sel.content === c && sel.race === r && sel.folder === f);
        out.push('<details class="vgroup"' + (openFolder ? ' open' : '') + '><summary><span><span class="ar"></span>' + esc(f) + ' <span class="cnt">' + esc(kind) + '</span></span><span class="cnt">' + fds.length + '</span></summary><div class="vkids">');
        for (const d of fds){
          out.push('<button type="button" class="vship' + (selected === d.path ? ' on' : '') + '" data-path="' + esc(d.path) + '"><span class="nm">' + esc(d.name) + '</span>' + badgeHTML(d) + '</button>');
        }
        out.push('</div></details>');
      }
      out.push('</div></details>');
    }
    out.push('</div></details>');
  }
  return out.join('') || '<div class="vempty">No designs match.</div>';
}
function selectDesign(path){
  const d = byPath(path);
  if (!d) return;
  selected = path;
  document.querySelectorAll('#vlib .vship').forEach(b => {
    const on = b.dataset.path === path;
    b.classList.toggle('on', on);
    if (on){
      let el = b.parentElement;
      while (el && el.id !== 'vlib'){
        if (el.tagName === 'DETAILS') el.open = true;
        el = el.parentElement;
      }
    }
  });
  $('vdetail').innerHTML = card(d);
  try { history.replaceState(null, '', '#' + encodeURIComponent(d.name)); } catch (e) {}
}
function card(d){
  const W = d.size[0], H = d.size[1];
  let rects = '';
  for (const m of d.mods){
    const x = m[0], y = m[1], uid = m[2], w = m[3], h = m[4];
    const name = d.uids[uid] || ('uid' + uid);
    const cls = d.classes[String(uid)] || 'special';
    rects += '<rect x="' + (x + 0.07) + '" y="' + (y + 0.07) + '" width="' + Math.max(0.08, w - 0.14) + '" height="' + Math.max(0.08, h - 0.14) + '" fill="' + (COLOURS[cls] || COLOURS.special) + '"><title>' + esc(name) + ' @ ' + x + ',' + y + ' (' + w + '×' + h + ')</title></rect>';
  }
  const seen = [...new Set(d.mods.map(m => d.classes[String(m[2])] || 'special'))];
  seen.sort((a, b) => CLASS_ORDER.indexOf(a) - CLASS_ORDER.indexOf(b));
  const legend = seen.map(c => '<span><i style="background:' + (COLOURS[c] || COLOURS.special) + '"></i>' + (CLASS_LABELS[c] || c) + '</span>').join('');
  const mods = d.counts.map(c => '<li><b>' + c[1] + '×</b> ' + esc(c[0]) + ' <span class="sub">' + c[2] + 'c</span></li>').join('');
  let chips = '<span class="chip">' + esc(d.content) + '</span><span class="chip">' + esc(d.race_label) + '</span>';
  chips += '<span class="chip ' + d.folder_kind + '">' + d.folder_kind + ' ' + esc(d.folder) + '</span>';
  if (d.role && !(d.folder_kind === 'role' && d.folder === d.role)) chips += '<span class="chip">' + esc(d.role) + '</span>';
  if (d.stance) chips += '<span class="chip">' + esc(d.stance) + '</span>';
  if (d.fleet) chips += '<span class="chip fleet">fleet ' + esc(d.fleet) + '</span>';
  if (d.champion) chips += '<span class="chip champ">★ class champion</span>';
  if (d.pack_ready) chips += '<span class="chip pack">ship pack ready</span>';
  const meta = '<div class="vmeta">'
    + '<div><span>Cluster</span><b>' + esc(d.cluster || '—') + '</b></div>'
    + '<div><span>Class champion</span><b class="' + (d.champion ? 'yes' : 'no') + '">' + (d.champion ? 'True' : 'False') + '</b></div>'
    + '<div><span>Ship pack ready</span><b class="' + (d.pack_ready ? 'yes' : 'no') + '">' + (d.pack_ready ? 'True' : 'False') + '</b></div>'
    + '<div><span>Evolutions</span><b>' + d.evolutions + '</b></div>'
    + '<div><span>Fleet position</span><b>' + esc(d.fleet || '—') + '</b></div>'
    + '</div>';
  const s = d.stats;
  const cellsVal = s.slots ? (s.cells + ' / ' + s.slots + ' (' + s.completion + '%)') : (s.cells + ' cells');
  let st = '<div><span>cells used</span><b>' + esc(cellsVal) + '</b></div><div><span>modules</span><b>' + s.modules + ' placed · ' + s.distinct + ' types</b></div>';
  if (s.catalog){
    st += '<div><span>power</span><b>store ' + fmt(s.store) + ' · flow ' + fmt(s.flow) + ' · draw ' + fmt(s.draw) + '</b></div>';
    st += '<div><span>weapons</span><b>' + s.weapons + ' mounts · ' + fmt(s.dps) + ' dps · ' + fmt(s.max_range) + ' range</b></div>';
    st += '<div><span>ordnance</span><b>' + fmt(s.ordnance) + ' / shot</b></div>';
    st += '<div><span>defence</span><b>hull ' + fmt(s.hp) + ' · shield ' + fmt(s.shield) + '</b></div>';
    st += '<div><span>cost / mass</span><b>' + fmt(s.cost) + ' / ' + fmt(s.mass) + '</b></div>';
  }
  const note = s.catalog ? '' : '<div class="vnote">No game catalog entry for some modules here, so power, weapon and defence totals are not shown.</div>';
  const initials = d.race_label.replace(/[^A-Za-z0-9]+/g, ' ').trim().split(/\s+/).map(x => x[0]).join('').slice(0, 3).toUpperCase();
  const banner = d.banner ? '<img src="' + esc(d.banner) + '" alt="' + esc(d.race_label) + ' banner" loading="lazy">' : '<div class="emblem" style="--h:' + hue(d.race) + '">' + esc(initials) + '</div>';
  const href = d.path.split('/').map(encodeURIComponent).join('/');
  return '<article class="vcard">'
    + '<header class="vhead"><div class="vbanner">' + banner + '</div><div class="vtitle"><h2>' + esc(d.name) + '</h2><div class="chips">' + chips + '</div>' + meta
    + (d.intent ? '<p class="intent">' + esc(d.intent) + '</p>' : '') + '</div></header>'
    + '<div class="vbody"><div class="vgrid"><svg viewBox="0 0 ' + W + ' ' + H + '" xmlns="http://www.w3.org/2000/svg" aria-label="' + esc(d.name) + ' module layout">' + rects + '</svg></div>'
    + '<div class="vside"><h4>layout <span class="sub">left edge = bow · ' + W + '×' + H + '</span></h4><div class="legend">' + legend + '</div><h4>modules</h4><ul class="modlist">' + mods + '</ul></div></div>'
    + '<footer class="vfoot"><div class="vstats">' + st + '</div>' + note + '<div class="vpath"><a href="' + esc(href) + '">' + esc(d.path) + '</a></div></footer>'
    + '</article>';
}
function render(){
  const q = $('f-q').value.trim().toLowerCase();
  const ch = $('f-champ').checked;
  const pk = $('f-pack').checked;
  const out = D.designs.filter(d => {
    if (ch && !d.champion) return false;
    if (pk && !d.pack_ready) return false;
    if (q){
      const hay = [d.name, d.hull, d.race_label, d.race, d.content, d.folder, d.folder_kind, d.cluster, d.role, d.stance, d.fleet, d.intent, d.path, d.uids.join(' ')].join(' ').toLowerCase();
      if (!q.split(/\s+/).every(t => hay.includes(t))) return false;
    }
    return true;
  });
  $('vcount').textContent = out.length + ' of ' + D.designs.length + ' designs';
  if (!out.length){
    selected = null;
    $('vlib').innerHTML = '<div class="vempty">No designs match.</div>';
    $('vdetail').innerHTML = '<div class="vempty">No design selected.</div>';
    return;
  }
  if (!selected || !out.some(d => d.path === selected)) selected = out[0].path;
  const filtered = !!(q || ch || pk);
  $('vlib').innerHTML = treeHTML(out, filtered);
  const d = byPath(selected);
  $('vdetail').innerHTML = card(d);
  try { history.replaceState(null, '', '#' + encodeURIComponent(d.name)); } catch (e) {}
}
(function(){
  $('vlib').addEventListener('click', ev => {
    const b = ev.target.closest('.vship');
    if (b) selectDesign(b.dataset.path);
  });
  let t;
  $('f-q').addEventListener('input', () => { clearTimeout(t); t = setTimeout(render, 120); });
  $('f-champ').addEventListener('change', render);
  $('f-pack').addEventListener('change', render);
  const h = (() => { try { return decodeURIComponent(location.hash.slice(1)); } catch (e) { return ''; } })();
  const initial = D.designs.find(d => d.name === h);
  if (initial) selected = initial.path;
  render();
})();
"""


def viewer_page(here, src):
    data = viewer_data(here, src)
    js = VIEWER_JS.replace("__DATA__", json.dumps(data, separators=(",", ":")).replace("</", "<\\/"))
    banners = sum(1 for r in data["races"].values() if r["banner"])
    n = len(data["designs"])
    champions = sum(1 for d in data["designs"] if d["champion"])
    pack_ready = sum(1 for d in data["designs"] if d["pack_ready"])
    body = (
        '<div class="vlayout">'
        '<aside class="vlib">'
        '<div class="vlib-top">'
        '<input id="f-q" type="search" placeholder="Search designs...">'
        '<div class="vtoggles">'
        '<label><input type="checkbox" id="f-champ"> <span>Class champions</span></label>'
        '<label><input type="checkbox" id="f-pack"> <span>Ship pack ready</span></label>'
        '</div>'
        '<div id="vcount" class="vcount"></div>'
        '</div>'
        '<div id="vlib" class="vlib-tree"></div>'
        '</aside>'
        '<section id="vdetail" class="vdetail"></section>'
        '</div>'
        '<script>' + js + '</script>'
    )
    return shell("Ship viewer", "viewer.html", body,
                 lede="Left: a library tree built from the content directories and each design's header "
                      "(Cluster, ClassChampion, ShipPackReady, Evolutions). Right: the selected ship's layout "
                      "(one square per cell, left edge is the bow, colour is the module class), module list, "
                      "shipyard totals and a link to the .design file. Hover a cell for the module UID.",
                 facts="<span>designs: <b>%d</b></span><span>ship pack ready: <b>%d</b></span>"
                       "<span>class champions: <b>%d</b></span><span>race banners: <b>%d</b></span>"
                       "<span>source: <b>content/</b></span>"
                       % (n, pack_ready, champions, banners), wide=True)


# --------------------------------------------------------------------------- vanilla

VANILLA_GATE1_TAGS = {"gate:Gate 1", "gate:gate 1", "gate:gate1", "gate:1", "gate1"}


def _shiplab_state(here):
    """The shiplab plan state row (goal, plan, milestones, step, next)."""
    db = _mosan_db(here)
    if not db.is_file():
        return {}
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        row = con.execute("SELECT body, updated FROM states WHERE slug=?", (MOSAN_PROJECT,)).fetchone()
    finally:
        con.close()
    if not row:
        return {}
    try:
        state = json.loads(row[0] or "{}")
    except Exception:
        return {}
    state["_updated"] = row[1]
    return state


def _gate_of(tags):
    """1 for a Gate 1 check log, 2 for a Gate 2 or class flight log, 0 otherwise."""
    if tags & VANILLA_GATE1_TAGS:
        return 1
    for t in tags:
        if t.startswith("gate:") and t not in ("gate:failed", "gate:kept") and ("2" in t or "3" in t):
            return 2
    return 0


def vanilla_status(here):
    """Per race: designs in content/vanilla, and Gate 1 / Gate 2 check-log coverage from Mosan."""
    designs = sorted((here / "content" / "vanilla").glob("*/*/designs/ships/*.design"))
    g1, g2 = {}, {}
    db = _mosan_db(here)
    if db.is_file():
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        try:
            rows = con.execute(
                "SELECT n.id, n.text, GROUP_CONCAT(t.tag) FROM nodes n "
                "JOIN tags t ON t.project=n.project AND t.node_id=n.id "
                "WHERE n.project=? AND n.kind='log' GROUP BY n.id", (MOSAN_PROJECT,)).fetchall()
        finally:
            con.close()
        for node_id, text, tags in rows:
            m = re.search(r"check for (.+)$", (text or "").strip())
            if not m:
                continue
            name = m.group(1).strip()
            gate = _gate_of(set((tags or "").split(",")))
            if gate == 1:
                g1[name] = node_id
            elif gate == 2:
                g2[name] = node_id
    races = {}
    for p in designs:
        race = p.relative_to(here / "content" / "vanilla").parts[0]
        r = races.setdefault(race, {"designs": [], "gate1": [], "gate2": [], "open": []})
        name = p.stem
        r["designs"].append(name)
        if name in g1:
            r["gate1"].append(name)
        if name in g2:
            r["gate2"].append(name)
        if name not in g1 or name not in g2:
            r["open"].append(name)
    return races


def vanilla_summary(here):
    """A short plan + progress block for the index page, from the same data as vanilla.html."""
    state = _shiplab_state(here)
    races = vanilla_status(here)
    if not state and not races:
        return ""
    total = sum(len(r["designs"]) for r in races.values())
    g1 = sum(len(r["gate1"]) for r in races.values())
    g2 = sum(len(r["gate2"]) for r in races.values())
    done = sum(1 for r in races.values() for n in r["designs"] if n in r["gate1"] and n in r["gate2"])
    milestones = state.get("milestones") or []
    current = next((m for m in milestones if m.get("status") == "active"), None) \
        or next((m for m in milestones if m.get("status") == "open"), None)
    cur = ("%s &mdash; %s" % (esc(current.get("id") or ""), esc(current.get("title") or ""))
           if current else "no current milestone")
    lines = ""
    if state.get("step"):
        lines += "<p><b>Step:</b> %s</p>" % esc(state.get("step"))
    if state.get("next"):
        lines += "<p><b>Next:</b> %s</p>" % esc(state.get("next"))
    return ("<h2>Vanilla plan</h2>"
            "<p><b>Current milestone:</b> %s</p>%s"
            "<p class=\"facts\"><span>designs: <b>%d</b></span>"
            "<span>Gate 1 logged: <b>%d</b></span><span>Gate 2 logged: <b>%d</b></span>"
            "<span>both logged: <b>%d</b></span></p>"
            "<p class=\"note\">Per-race table and the full milestone list: "
            "<a href=\"vanilla.html\">vanilla plan and status</a>.</p>"
            % (cur, lines, total, g1, g2, done))


def vanilla_page(here):
    state = _shiplab_state(here)
    races = vanilla_status(here)
    total = sum(len(r["designs"]) for r in races.values())
    done = sum(1 for r in races.values() for n in r["designs"] if n in r["gate1"] and n in r["gate2"])

    # plan
    goal = esc(state.get("goal") or "")
    plan = esc(state.get("plan") or "")
    milestones = state.get("milestones") or []
    mrows = ""
    for m in milestones:
        st = (m.get("status") or "open")
        cls = ' class="good"' if st == "done" else (' class="warn"' if st == "active" else '')
        mrows += ('<tr><td><code>%s</code></td><td>%s</td><td%s>%s</td><td class="sub">%s</td></tr>'
                  % (esc(m.get("id") or ""), esc(m.get("title") or ""), cls, esc(st),
                     esc(m.get("done_when") or "")))
    current = next((m for m in milestones if m.get("status") == "active"), None) \
        or next((m for m in milestones if m.get("status") == "open"), None)
    cur = ("%s &mdash; %s" % (esc(current.get("id") or ""), esc(current.get("title") or ""))
           if current else "no current milestone")
    step = esc(state.get("step") or "")
    nxt = esc(state.get("next") or "")
    updated = esc(state.get("_updated") or "")

    # status table
    srows = ""
    for race in sorted(races, key=lambda k: (-len(races[k]["designs"]), k)):
        r = races[race]
        n, a, b = len(r["designs"]), len(r["gate1"]), len(r["gate2"])
        op = r["open"]
        if op:
            shown = ", ".join(op[:4]) + (" (+%d more)" % (len(op) - 4) if len(op) > 4 else "")
            open_cell = '<span class="sub">%s</span>' % esc(shown)
        else:
            open_cell = '<span class="good">all logged</span>'
        srows += ('<tr><td><b>%s</b></td><td class="num">%d</td><td class="num">%d</td><td class="num">%d</td>'
                  '<td>%s</td></tr>' % (esc(race), n, a, b, open_cell))

    body = f"""
<h2>The plan</h2>
<p>{goal}</p>
<p class="note">{plan}</p>
<table><thead><tr><th>id</th><th>milestone</th><th>status</th><th>done when</th></tr></thead>
<tbody>{mrows}</tbody></table>
<p><b>Current milestone:</b> {cur}</p>
<p><b>Step:</b> {step}</p>
<p><b>Next:</b> {nxt}</p>
<p class="note">State read from the ship-lab Mosan database, updated {updated}.</p>

<h2>Vanilla ship status</h2>
<p>Gate 1 is the yard check: the ship loads, completes, has no Major or Critical issue, and its guns
reach. Gate 2 is one arena flight against <code>b2c5</code>: the ship spawns, fires and hits in range.
A design counts as done when the ship-lab Mosan DB holds a Gate 1 check log and a Gate 2 (or class)
flight record that names it.</p>
<p class="facts"><span>designs: <b>{total}</b></span><span>Gate 1 logged: <b>{sum(len(r['gate1']) for r in races.values())}</b></span>
<span>Gate 2 logged: <b>{sum(len(r['gate2']) for r in races.values())}</b></span><span>both logged: <b>{done}</b></span></p>
<table><thead><tr><th>race</th><th>designs</th><th>Gate 1 log</th><th>Gate 2 log</th><th>still open</th></tr></thead>
<tbody>{srows}</tbody></table>
<p class="note">All designs live under <code>content/vanilla/&lt;race&gt;/&lt;role&gt;/designs/ships/</code>; the
layout and stats for each are on the <a href="ships.html">ships page</a> and the
<a href="viewer.html">viewer</a>.</p>
"""
    return shell("Vanilla plan and status", "vanilla.html", body, wide=True,
                 lede="The ship-build plan, its milestones, and how far the vanilla race lines are through "
                      "Gate 1 and Gate 2.",
                 facts="<span>designs: <b>%d</b></span><span>both gates logged: <b>%d</b></span>"
                       "<span>current: <b>%s</b></span>"
                       % (total, done, esc(current.get("id") or "") if current else "none"))


# --------------------------------------------------------------------------- state

def state_page(src, out):
    raw = (src / "combat-data/STATE.html").read_text(encoding="utf-8")
    body = raw.split("<body>", 1)[1].split("</body>", 1)[0]
    body = re.sub(r"<h1>.*?</h1>", "", body, count=1, flags=re.S)
    body = re.sub(r'<div class=sub>era 1 .*?</div>', "", body, count=1, flags=re.S)
    body = body.replace('class=bar', 'class=pbar')
    return shell("State", "state.html", body,
                 lede="Where the programme stands today: readiness for the net, the champions by module "
                      "signature, the frontier the era line really falls on, and what is still open.")


# --------------------------------------------------------------------------- data

def data_page(out):
    stats = [
        ("duel json", "1.2 GB", "5,425", "one file per flight, full telemetry"),
        ("hits csv", "312 MB", "5,425", "one row per hit: attacker, weapon, defence, raw"),
        ("samples csv", "78 MB", "5,425", "one row per tick: time, distance, hull, shield"),
        ("text logs and specs", "60 MB", "—", "the arena spec and its stdout per run"),
        ("arena summary json", "3.6 MB", "52", "per-run totals, the replayable index"),
        ("designs", "2.6 MB", "590", "38 of them are this workshop's"),
        ("distilled edge table", "212 KB", "5,425", "40 B per flight — what a net actually trains on"),
    ]
    rows = "".join(
        '<tr><td>%s</td><td class="num">%s</td><td class="num">%s</td><td class="sub">%s</td></tr>'
        % (esc(a), esc(b), esc(c), esc(d)) for a, b, c, d in stats)
    limits = [
        ("a file in a normal commit", "50 MiB warns, 100 MiB is blocked"),
        ("a repository", "under 1 GB ideal, under 5 GB strongly recommended, 10 GB of .git is the guidance"),
        ("one push", "2 GB"),
        ("Git LFS, free", "10 GiB stored and 10 GiB downloaded a month, 2 GB per file"),
        ("a release asset", "2 GiB per file, no total and no bandwidth cap"),
        ("a Pages site", "1 GB published, 100 GB of traffic a month, soft"),
    ]
    lrows = "".join('<tr><td>%s</td><td class="sub">%s</td></tr>' % (esc(a), esc(b)) for a, b in limits)
    body = f"""
<h2>What is measured, and what is kept</h2>
<p>The flights are the evidence: every claim on the state page names a <code>duel-*</code> or
<code>arena-*</code> file, and all of them are replayable because the arena takes a spec, not a
recording. That is why the corpus stays local and only its shape is published here.</p>
<table><thead><tr><th>form</th><th>size</th><th>files</th><th>what it is</th></tr></thead>
<tbody>{rows}</tbody></table>
<p class="note">Measured 2026-11-28. The full telemetry is 1.2 GB; packed with <code>zstd -1</code> it is
about 18 MB, so a public copy belongs on the Releases tab, not in commits.</p>

<h2>How much of it GitHub will take</h2>
<table><thead><tr><th>place</th><th>limit</th></tr></thead><tbody>{lrows}</tbody></table>
<p class="note">So: the designs, the specs, the scripts and a distilled edge table (212 KB) all fit in a
repository with three orders of magnitude to spare. The json and the csv do not belong in git — every
run adds another 200 MB that git keeps forever.</p>

<h2>Flying one</h2>
<p>A spec is one line per flight, <code>design|opponent|tag</code>; the file name is the log name. Both
seats are flown; a cell is a result at n &ge; 3 with |&Delta;L| &ge; 0.11.</p>
<pre><code># gate 1, no flight: does it load, and what does the shipyard say?
NOBUILD=1 bash scripts/run.sh check spec.txt

# gate 3, the experiment: three flights a seat, 60 s cap
NOBUILD=1 STARDRIVE_COMBAT_SECONDS=60 bash scripts/run.sh arena spec.txt</code></pre>
<p>The runner is <code>TestRunner.dll</code> from <code>UnitTests</code> in the game repository, under
Wine on Linux; <code>scripts/run.sh</code> is the wrapper this site ships.</p>

<h2>The scripts</h2>
<p><code>scripts/tools/</code> holds the design and analysis toolkit — <code>mkdesign.py</code>,
<code>signature.py</code>, <code>analyze.py</code>, <code>grid.py</code>, <code>field.py</code>,
<code>erapool.py</code>, <code>nnshape.py</code> and the rest. The skill forbids using them to answer a
question during a hand-built run; they exist to check a reading, not to invent a ship.</p>
<p><code>scripts/specs/</code> is the experimental record: the arena specification for every run.</p>

<h2>How to read a result</h2>
<p>L is damage taken / damage dealt, summed over the attacker's weapons only, median over the flights.
Lower is better, 1.00 is break-even, and the two seats differ by about 0.11, which is the floor.</p>
<p class="note">The arena stops at the kill, so a ship that dies at 8.5 s reports an eight-second
exchange. That is a fact about the measurement, not about the ship, and the page says so wherever it
matters.</p>
"""
    return shell("Data", "data.html", body,
                 lede="What a flight costs on disk, what a net can be trained on, and where each piece is "
                      "kept — measured, with the GitHub ceilings beside it.")


# --------------------------------------------------------------------------- index

def index_page(ships_count, rows_count, open_count, crawl_races=18, crawl_ships=111, vanilla_summary=""):
    body = f"""
<div class="grid">
 <a class="card" href="state.html"><b>State</b><span>Readiness, the champions by module signature, and
 the frontier the era line really falls on.</span></a>
 <a class="card" href="skill.html"><b>The skill</b><span>The construction procedure now lives in
 the ship-lab Mosan graph and MCP server; this page gives the route.</span></a>
 <a class="card" href="ships.html"><b>{ships_count} ships</b><span>Every hand-authored design, its
 signature and its cell layout.</span></a>
 <a class="card" href="viewer.html"><b>Ship viewer</b><span>Every design drawn cell by cell: race
 banner, module colours, intention and shipyard stats.</span></a>
 <a class="card" href="vanilla.html"><b>Vanilla plan</b><span>The ship-build plan and milestones,
 and how far each vanilla race line is through Gate 1 and Gate 2.</span></a>
 <a class="card" href="data.html"><b>Data</b><span>What 5,425 flights weigh, and what fits on
 GitHub.</span></a>
 <a class="card" href="instrumentation.html"><b>Instrumentation</b><span>The three damage hooks and
 the harness that reads them — the code that makes a loss attributable.</span></a>
 <a class="card" href="carriers.html"><b>Carriers</b><span>The Kestrel line, tuned knob by knob on
 the Light Carrier hull, against the stock carriers.</span></a>
 <a class="card" href="crawl.html"><b>{crawl_races} races, {crawl_ships} ships</b><span>The tech
 crawl: every researchable race to the end of its tree, one design per hull rung, flown against
 the Remnant.</span></a>
 <a class="card" href="fleet.html"><b>Fleet</b><span>The six billets flown as a fleet: scrub the
 fight, see where the sort put each hull, and which flank bled first.</span></a>
</div>

{vanilla_summary}

<h2>What this is</h2>
<p>StarDrive's era 1 is 1,830 points of root-cumulative research: the hulls and modules a Human can own
before the first real gap. This project builds fighting ships inside that budget <em>by hand</em> — no
generator, no search — flies them in an instrumented arena, and keeps only what the numbers earned.</p>
<p>The loop is deliberately dull. Author a <code>.design</code>. Let the shipyard reject it before it
flies. Have one question per flight. Fly both seats, three times. Take the median exchange, and if the
difference is under 0.11, call it open rather than true.</p>

<h2>What it found so far</h2>
<ul>
<li><b>A missile boat is the era-1 champion.</b> Six <code>LRMmk1</code> on a Heavy Gunboat out-trade
everything else at this budget; the best gun build reaches 0.92 against it and the wall build reaches
0.17 against 18,000 missiles.</li>
<li><b>The era line is a weapon seam.</b> 1,830 is where the last Human gun lands, not where the tree
stops — <code>Shield_10KW</code> is 320 points past it and a <b>LightCruiser is legal at 1,680 and has
never been flown</b>.</li>
<li><b>A legal design can still fire nothing.</b> Four <code>LaserTurretHeavy</code> fired zero shots
in six of six flights inside its own range, because the stance's aim is the shortest gun aboard.</li>
<li><b>Shields beat equal-cell armour in a gun duel</b> (0.65 vs 1.00), and one wall on the held flank
beats a symmetric wall.</li>
</ul>

<h2>What is open</h2>
<p>{open_count} of {rows_count} matrix rows are unearned. The order to close them is on the state page:
the heavy laser as a chaser's gun, the shield/armour split, plant coverage under simultaneous fire,
ordnance depth, and the one genuine never-fire — <code>DisruptorTurret2x2</code>, silent inside its own
range in 48 of 112 flight-sides.</p>

<h2>Provenance</h2>
<p>Every claim here is traceable to a flight file on the machine that ran it, and the skill says which
one. The long-form records — archetypes, stances, findings, the dataset schema — stay in the working
tree, because they are evidence, not a website.</p>
<p class="note">StarDrive is open source; the game repository is
<a href="https://github.com/TeamStarDrive/StarDrive">TeamStarDrive/StarDrive</a>. This site is research
about building ships in it, published from
<a href="https://github.com/crunchygremlin/stardrive-ship-lab">stardrive-ship-lab</a>.</p>
"""
    return shell("StarDrive ship lab", "index.html", body,
                 lede="Era-1 warships built by hand, flown in an instrumented arena, and reported as "
                      "exchanges rather than opinions. One budget, {rows} questions, {won} answers so far."
                      .format(rows=rows_count, won=rows_count - open_count),
                 facts="<span>race: <b>Human / Terran</b></span><span>era: <b>1,830</b></span>"
                       "<span>flights: <b>5,425</b></span><span>designs: <b>%d</b></span>"
                       "<span>matrix: <b>%d rows</b></span><span>checked: <b>2026-12-11</b></span>"
                       % (ships_count, rows_count))


# --------------------------------------------------------------------------- skill

def skill_page(src, out):
    # The skill is in Mosan now; no skill file is read or copied.
    del src, out
    rows = len(matrix_rows(_here()))
    body = """
<h2>The skill is in Mosan</h2>
<p>The construction procedure, the reference files and the fleet-design guide now live as linked
nodes in the ship-lab Mosan database (<code>.mosan/mosan.db</code>, project <code>shiplab</code>).
The <code>stardrive-ship-lab</code> MCP server serves them live through <code>shiplab_status</code>
and <code>shiplab_query</code>.</p>
<p>The old skill file is archived at <code>archive/SKILL.md.2026-12-18</code>. No reference file remains
in the working tree. Start a build with <code>shiplab_status</code>, call
<code>shiplab_mod_detect</code> before reading any number, then query rules, gotchas and the hull,
cluster or module you are building.</p>
"""
    aside = ('<h2>Route</h2><p class="note">shiplab_status &rarr; shiplab_mod_detect &rarr; '
             'shiplab_query</p>')
    return shell("The skill", "skill.html", body,
                 lede="The construction procedure is now read from the ship-lab Mosan graph by the MCP server.",
                 facts="<span>matrix: <b>%d rows</b></span><span>source: <b>shiplab Mosan</b></span>"
                       "<span>archive: <b>archive/SKILL.md.2026-12-18</b></span>" % rows,
                 aside=aside)


# --------------------------------------------------------------------------- instrumentation

def crawl_page(out):
    """The tech crawl: designs from content/stsa/, specs from crawl/; the crawl records live in Mosan."""
    here = _here()
    designs = here / "content" / "stsa"
    n_ships = len(list(designs.glob("*/*/designs/ships/*.design")))
    n_races, rows = crawl_stats(here)
    passes = sum(1 for ln in rows if ln.rstrip().endswith("| ok |"))

    dest = out / "crawl"
    _copy_tree(designs, out / "content" / "stsa")
    (dest / "specs").mkdir(parents=True, exist_ok=True)
    for name in ("tech-crawl.md", "crawl-ledger.md"):
        src = here / "crawl" / "specs" / name
        if src.is_file() and not _same(dest / "specs" / name, src):
            _copy_file(src, dest / "specs" / name)
    _copy_file(here / "crawl" / "specs" / "crawl-all.txt", dest / "specs/crawl-all.txt")
    _copy_tree(here / "crawl" / "specs" / "crawl", dest / "specs/crawl")
    _copy_file(here / "crawl" / "tech-crawl.py", dest / "tech-crawl.py")

    body = """
<h2>Crawl records moved to Mosan</h2>
<p>The tech-crawl notes and the damage ledger now live in the ship-lab Mosan database. Query them
with the <code>stardrive-ship-lab</code> MCP server under
<code>file=references/mods/stsa/records/tech-crawl.md</code> and
<code>file=references/mods/stsa/records/crawl-ledger.md</code>.</p>
<p>The designs and specs on this page are copied from <code>content/stsa/</code> and <code>crawl/</code> in the ship-lab repository.</p>
"""
    aside = ('<h2>Raw files</h2><a href="crawl/specs/crawl-all.txt">crawl-all.txt</a>'
             '<a href="crawl/tech-crawl.py">tech-crawl.py</a>')
    return shell("Tech crawl", "crawl.html", body,
                 lede="Every researchable race, one design per hull rung, up to the end of its tech "
                      "tree and flown against the same Remnant bench. The records are in Mosan; the "
                      "designs and specs are here.",
                 facts="<span>races: <b>%d</b></span><span>designs: <b>%d</b></span>"
                       "<span>flights: <b>%d</b></span><span>transitions passing: <b>%d / %d</b></span>"
                       "<span>window: <b>60 s</b></span>"
                       % (n_races, n_ships, len(rows) * 6, passes, max(len(rows) - n_races, 0)),
                 aside=aside)


def instrumentation_page(out):
    body = """
<h2>Why the game needed hooks at all</h2>
<p>The arena can already report that a ship lost 8,000 hull in nine seconds. It cannot report
<em>what</em> did it: hull is the sum over every hit, and the sum is all the arena sees. So the damage
path got three null-gated hooks and the harness subscribes to them.</p>
<p>Nothing in normal play sets them, so every call site is <code>?.Invoke</code> on a null delegate:
no allocation, no branch a player can notice, and vanilla combat unchanged.</p>

<h2>Three hooks, four call sites</h2>
<table><thead><tr><th>hook</th><th>fires in</th><th>what it carries</th></tr></thead><tbody>
<tr><td><code>OnDamage</code></td>
<td><code>ShipModule.DamageResistance</code> — once on the deflection path, once after the remainder
is computed</td>
<td>attacker, victim, victim module, the weapon and the projectile, raw / modified / absorbed /
remainder, <code>hitShields</code>, <code>deflected</code>, <code>moduleExplosion</code>, and the
module's health and shield power after</td></tr>
<tr><td><code>OnProjectileSpawned</code></td>
<td><code>Weapon.FireProjectile</code> and the beam path, after creation</td>
<td>the weapon and the projectile — what lets a hit be traced back to a mount even after the
projectile is gone</td></tr>
<tr><td><code>OnModuleDestroyed</code></td>
<td><code>ShipModule.Die</code>, guarded by <code>wasActive</code> so re-entrance does not
double-count</td>
<td>the module, the source, and <code>cleanupOnly</code></td></tr>
</tbody></table>
<p>One subtlety the hooks exposed: <code>HitsShields</code> had to be computed <em>before</em> the
modifier block, because the deflection branch returns early and the event is emitted on both paths.</p>

<h2>What the files contain</h2>
<p>A pair writes a summary json, a hit csv and a sample csv. The summary is the headline; the two csv
are the evidence.</p>
<table><thead><tr><th>hits csv — one row per resolved damage tick</th>
<th>samples csv — one row per simulated step</th></tr></thead><tbody><tr>
<td class="sig">pair, time, attacker, weapon, <b>weaponTags</b>, victim, module, <b>moduleType</b>,
<b>defense</b>, <b>damageType</b>, raw, modified, absorbed, remainder, modifier, deflected, hitShields,
moduleExplosion, moduleHealthAfter, shieldPowerAfter, projectileId, projectileKind</td>
<td class="sig">time, distance, and fifteen fields per ship: x, y, speed, healthPercent,
shieldPercent, shieldPower, power, ordnance, aiState, combatState, desiredRange, maxSTL, maxFTL,
inCombat, active</td>
</tr></tbody></table>
<p><code>defense</code> is the column the whole project rests on: it is what the shot met
(<code>shield</code>, <code>armour</code>, <code>system</code>), so damage taken is attributable
rather than merely totalled. <code>weaponTags</code> is what makes a family question answerable, and
<code>damageType</code> is what the unit tests assert on.</p>

<h2>Driving a run</h2>
<p>Everything is environment, so a design can be tried without a rebuild.</p>
<table><thead><tr><th>variable</th><th>what it sets</th></tr></thead><tbody>
<tr><td><code>STARDRIVE_COMBAT_A</code> / <code>_B</code></td><td>the two designs (default
<code>Ling mk1</code> / <code>Metving mk1-a</code>)</td></tr>
<tr><td><code>STARDRIVE_COMBAT_SECONDS</code></td><td>the cap, default 240</td></tr>
<tr><td><code>STARDRIVE_COMBAT_TAG</code></td><td>the prefix of every file the run writes</td></tr>
<tr><td><code>STARDRIVE_COMBAT_ARENA</code></td><td>the spec: one <code>attacker|defender|tag</code>
line per flight</td></tr>
<tr><td><code>STARDRIVE_COMBAT_SPACING</code></td><td>distance between pairs, default 200,000</td></tr>
<tr><td><code>STARDRIVE_COMBAT_LITE</code></td><td><code>1</code> keeps the index only — no per-hit rows,
no samples, no per-pair files</td></tr>
<tr><td><code>STARDRIVE_COMBAT_DATA</code></td><td>the output directory</td></tr>
<tr><td><code>STARDRIVE_LOG_FILE</code></td><td>one log per process, so parallel instances stop
truncating each other's <code>blackbox.log</code></td></tr>
</tbody></table>

<h2>What the harness had to work around</h2>
<ul>
<li><b>The spatial quadtree cannot be resized.</b> It is built from the universe radius once, and
anything outside that box degenerates into a corner leaf, so the arena sizes the universe from its own
spec before the universe is created: a square grid of pairs, radius covering the corners plus one
spacing of slack.</li>
<li><b>Start range is a measurement, not a default.</b> Pairs start 10,000 units apart hull-edge to
hull-edge, which is the band long mounts live in, instead of the old maximum sensor range where two
capitals spent 270 s of empty sky closing.</li>
<li><b>Lite mode exists because the filesystem was the bottleneck.</b> A full pair writes about 390 KB;
a few thousand fights makes that a disk problem rather than a simulation one.</li>
<li><b>Isolation is asserted, not assumed.</b> The run fails if the nearest ships of two pairs are
within 1.2× the widest start range, which is what proves the fights cannot see each other.</li>
</ul>

<h2>Download the changes</h2>
<ul>
<li><a href="instrumentation/telemetry-hooks.patch">telemetry-hooks.patch</a> — the committed hook
commit <code>f02509bcf</code>: <code>CombatTelemetry.cs</code>, the two <code>Weapon.cs</code> call
sites, the four <code>ShipModule.cs</code> ones, and the project-file entries.</li>
<li><a href="instrumentation/harness.patch">harness.patch</a> — the test harness as it stands in the
working tree: the arena, the two csv writers, lite mode and the per-process log. Not yet committed, so
it is a diff against the last commit rather than a revision.</li>
<li><a href="instrumentation/CombatTelemetry.cs">CombatTelemetry.cs</a> — the hook file on its own, 57
lines, no dependencies beyond the game types.</li>
</ul>
<pre><code># regenerate both patches from the checkout
cd /path/to/StarDrive
git diff f02509bcf^ f02509bcf -- Ship_Game/Ships/CombatTelemetry.cs \
    Ship_Game/Gameplay/Weapon.cs Ship_Game/Ships/ShipModule.cs \
    StarDrive.csproj UnitTests/SDUnitTests.csproj \
    &gt; instrumentation/telemetry-hooks.patch
git diff -- UnitTests/Ships/CombatDataCollectionTests.cs Ship_Game/Utils/Log.cs \
    &gt; instrumentation/harness.patch</code></pre>
<p class="note">The hooks cost one null check per call site when nothing subscribes. A duel run
flips them on by subscribing in the test; the game itself never does.</p>
"""
    return shell("Instrumentation", "instrumentation.html", body,
                 lede="The code that turns a hull total into an attributable loss: three hooks on the "
                      "damage path, and the harness that records what they hand it.",
                 facts="<span>hooks: <b>3</b></span><span>csv: <b>22 + 32 columns</b></span>"
                       "<span>cost when idle: <b>one null check</b></span>"
                       "<span>commit: <b>f02509bcf</b></span>")


# --------------------------------------------------------------------------- main

def copy_scripts(src, out):
    # Local scripts/ is canonical (env-var STARDRIVE_* roots); never copy the
    # game checkout's combat-data/tools/*.py over it. In-place this is a no-op.
    here = _here()
    tools = out / "scripts/tools"
    specs = out / "scripts/specs"
    src_tools = here / "scripts" / "tools"
    src_specs = here / "scripts" / "specs"
    for d in (tools, specs):
        d.mkdir(parents=True, exist_ok=True)
    if not _same(tools, src_tools):
        shutil.rmtree(tools, ignore_errors=True)
        tools.mkdir(parents=True, exist_ok=True)
    n_tools = 0
    for p in sorted(src_tools.glob("*.py")):
        _copy_file(p, tools / p.name)
        n_tools += 1
    if not _same(specs, src_specs):
        # out-of-place build: publish the tracked specs (960K, all under caps)
        shutil.rmtree(specs, ignore_errors=True)
        specs.mkdir(parents=True, exist_ok=True)
    n_specs, budget = 0, 0
    for p in sorted(src_specs.glob("*.txt")):
        if p.stat().st_size > 200_000 or budget + p.stat().st_size > 2_000_000:
            continue
        _copy_file(p, specs / p.name)
        budget += p.stat().st_size
        n_specs += 1
    _copy_file(here / "scripts" / "run.sh", out / "scripts/run.sh")
    if not _same(out / "scripts/README.md", here / "scripts" / "README.md"):
        (out / "scripts/README.md").write_text(
        "# Scripts\n\n"
        "- `run.sh` — the arena wrapper: builds the test runner, then runs `check` or `arena` under Wine.\n"
        "- `tools/` — the design and analysis toolkit. The skill forbids using it to answer a question\n"
        "  during a hand-built run; it checks a reading, it does not invent a ship.\n"
        "- `specs/` — the arena specification for every run: one `design|opponent|tag` line per flight,\n"
        "  and the file name is the log name.\n\n"
        "The game repository is https://github.com/TeamStarDrive/StarDrive; the runner it drives lives\n"
        "in `UnitTests` there and is not part of this repository.\n\n"
        "Telemetry is local-only. Arena JSON, per-flight `duel-*-hits.csv` / `*-samples.csv` /\n"
        "`*-pd.csv`, and `blackbox.log` are produced by the local StarDrive blackbox harness and are\n"
        "not shipped here. The scripts and specs in this repo are the portable part; running them\n"
        "requires a local StarDrive checkout + UnitTests runner (wine on Linux).\n",
        encoding="utf-8")
    return n_tools, n_specs


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=None,
                    help="the StarDrive checkout for combat-data/STATE.html "
                         "(default: $STARDRIVE_ROOT, then /mnt/fire/StarDrive)")
    ap.add_argument("--out", default=str(pathlib.Path(__file__).resolve().parent))
    ap.add_argument("--crawl", default=None, help="(deprecated, ignored: the crawl page now reads this checkout)")
    args = ap.parse_args(argv)
    here = pathlib.Path(__file__).resolve().parent
    import os
    _env_root = os.environ.get("STARDRIVE_ROOT")
    src = pathlib.Path(args.source).resolve() if args.source else pathlib.Path(_env_root).resolve() if _env_root else pathlib.Path("/mnt/fire/StarDrive")
    state_html = src / "combat-data" / "STATE.html"
    if not state_html.is_file():
        ap.error("--source checkout has no combat-data/STATE.html at %s "
                 "(tried --source, $STARDRIVE_ROOT=%r, /mnt/fire/StarDrive); "
                 "pass --source /path/to/StarDrive" % (state_html, _env_root))
    out = pathlib.Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    ships_count = len(list((here / "content" / "vanilla").glob("*/*/designs/ships/*.design")))
    # Count every matrix row, including the bold ones (`| **M41** |`) the old pattern skipped, and
    # read the open count off the status column instead of hard-coding it in the prose.
    _mr = matrix_rows(here)
    matrix_rows_list = _mr
    rows = len(matrix_rows_list)
    open_count = sum(1 for ln in matrix_rows_list
                     if ln.strip().strip("|").split("|")[-1].strip().lower().startswith("open"))

    crawl_races, _ = crawl_stats(here)
    crawl_ships = len(list((here / "content" / "stsa").glob("*/*/designs/ships/*.design")))

    (out / "index.html").write_text(index_page(ships_count, rows, open_count,
                                                crawl_races, crawl_ships,
                                                vanilla_summary(here)), encoding="utf-8")
    (out / "state.html").write_text(state_page(src, out), encoding="utf-8")
    (out / "skill.html").write_text(skill_page(src, out), encoding="utf-8")
    (out / "ships.html").write_text(ships_page(src, out), encoding="utf-8")
    (out / "vanilla.html").write_text(vanilla_page(here), encoding="utf-8")
    _copy_tree(here / "assets", out / "assets")
    (out / "viewer.html").write_text(viewer_page(here, src), encoding="utf-8")
    (out / "data.html").write_text(data_page(out), encoding="utf-8")
    (out / "instrumentation.html").write_text(instrumentation_page(out), encoding="utf-8")
    (out / "crawl.html").write_text(crawl_page(out), encoding="utf-8")
    n_tools, n_specs = copy_scripts(src, out)
    print("wrote index, state, skill, ships, viewer, data: %d designs, %d tools, %d specs, %d matrix rows"
          % (ships_count, n_tools, n_specs, rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
