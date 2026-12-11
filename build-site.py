#!/usr/bin/env python3
"""Build the ship lab site: index, state, skill, ships, data.

    python3 build-site.py --source /path/to/StarDrive --out /path/to/site

Reads:

    skill/SKILL.md, skill/references/   (this checkout)      -> skill/SKILL.md, skill.html
    combat-data/STATE.html (game checkout, --source)      -> state.html (body reused)
    ships/*.design (this checkout, flat only)              -> ships.html
    scripts/tools/*.py, scripts/specs/ (this checkout)     -> scripts/
    skill/references/mods/stsa/records/{tech-crawl,crawl-ledger}.md,
    crawl/designs/, crawl/specs/ (this checkout)           -> crawl.html, crawl/

The skill-page generation reads the canonical skill from this checkout
(`Path(__file__).parent / "skill"`), not from the game checkout's combat-data
mirror. --source is the StarDrive checkout, used only for STATE.html; it
defaults to $STARDRIVE_ROOT, then /mnt/fire/StarDrive, and the build refuses
to write anything if that file is missing. Ships, scripts and the crawl page
are all read from this checkout (ships/*.design flat, scripts/, and the
STSA records under skill/references/mods/stsa/records/ plus crawl/), so a
default run no longer depends on the game checkout beyond STATE.html or on
the deprecated ~/Code/STSA-Ship. Writes the pages next to this file by
default, and in that in-place case never removes or overwrites a source tree
that is its own destination. Edit templates here.
"""

import argparse
import html
import pathlib
import re
import shutil
import sys

PAGES = [
    ("index.html", "Index"),
    ("state.html", "State"),
    ("skill.html", "Skill"),
    ("ships.html", "Ships"),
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


def matrix_rows(here):
    ev = (here / "skill" / "references" / "meta" / "evidence.md").read_text(encoding="utf-8")
    return [ln for ln in ev.splitlines() if re.match(r"^\| (?:\*\*)?M\d+", ln)]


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


def shell(title, active, body, lede="", facts="", aside=""):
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
    inner = head + '<div class="shell"><main>%s</main>%s</div>' % (
        body, '<aside>%s</aside>' % aside if aside else "")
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
    # Flat ships/*.design in this checkout only (100 tracked); the game
    # checkout's Prototypes glob also matches STSA-crawl designs (171) and
    # would silently widen the page. Packs under ships/packs/ are not flat.
    designs = sorted((_here() / "ships").glob("*.design"))
    if not _same(out / "ships", _here() / "ships"):
        shutil.rmtree(out / "ships", ignore_errors=True)
    (out / "ships").mkdir(parents=True, exist_ok=True)
    rows, details = [], []
    for path in designs:
        kv, uids, mods = parse_design(path)
        name = kv.get("Name", path.stem)
        hull = kv.get("Hull", "?")
        stance = kv.get("DefaultCombatState", "?")
        size = kv.get("Size", "?")
        used = sum(w * h for _, _, _, w, h in mods)
        sig, _ = signature(uids, mods)
        _copy_file(path, out / "ships" / path.name)
        rows.append(
            '<tr><td><a href="ships/%s">%s</a></td><td class="sub">%s</td><td class="sub">%s</td>'
            '<td class="num">%d / %s</td><td class="sig">%s</td></tr>'
            % (esc(path.name.replace(" ", "%20")), esc(name), esc(hull.split("/")[-1]),
               esc(stance), used, esc(size), sig))
        art, legend = grid(uids, mods, "Size=" + size)
        details.append(
            '<details><summary><b>%s</b> &middot; %s &middot; %s &middot; %d cells</summary>'
            '<pre>%s</pre><p class="legend">%s</p><p class="legend">%s</p></details>'
            % (esc(name), esc(hull.split("/")[-1]), esc(stance), used, art, legend,
               " ".join("<code>%s</code>" % esc(u) for u in uids)))
    body = ("<h2>The %d hand-built designs</h2>"
            '<p class="note">Every one is a <code>.design</code> authored by hand, not generated. '
            "The signature is modules &times; cells, read from the placement lines; the hull column is "
            "the hull family, so <code>Heavy Gunboat</code> is 6&times;18 and 94 usable cells.</p>"
            "<table><thead><tr><th>design</th><th>hull</th><th>stance</th><th>cells</th>"
            "<th>module signature</th></tr></thead><tbody>%s</tbody></table>"
            % (len(designs), "".join(rows)))
    body += "<h2>Layouts</h2><p class=note>One cell per character, the left edge is the bow; the letter " \
            "key is under each grid.</p>" + "".join(details)
    return shell("Ships", "ships.html", body,
                 lede="%d hand-authored hulls, with the one thing that matters: what is bolted on, and "
                      "how many cells it costs. The champion subset is on the state page; this is the "
                      "whole workshop." % len(designs),
                 facts="<span>designs: <b>%d</b></span><span>hull: <b>Heavy Gunboat 6&times;18</b></span>"
                       "<span>era: <b>1,830</b></span><span>authored: <b>hand, no script</b></span>" % len(designs))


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

def index_page(ships_count, rows_count, open_count, crawl_races=17, crawl_ships=99):
    body = f"""
<div class="grid">
 <a class="card" href="state.html"><b>State</b><span>Readiness, the champions by module signature, and
 the frontier the era line really falls on.</span></a>
 <a class="card" href="skill.html"><b>The skill</b><span>The whole construction procedure: knobs, tech
 clusters, the ten steps, and the matrix of what is still unearned.</span></a>
 <a class="card" href="ships.html"><b>{ships_count} ships</b><span>Every hand-authored design, its
 signature and its cell layout.</span></a>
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
    # Canonical skill lives in this checkout (skill/), not in the game checkout.
    # `src` is kept for signature compatibility; it is no longer read here.
    skill_root = _here() / "skill"
    text = (skill_root / "SKILL.md").read_text(encoding="utf-8")
    (out / "skill").mkdir(parents=True, exist_ok=True)
    if not _same(out / "skill/SKILL.md", skill_root / "SKILL.md"):
        (out / "skill/SKILL.md").write_text(text, encoding="utf-8")
    # Every register travels with the skill: the mods, strategies, movement and fleet
    # directories are read from the same package, so a site copy without them routes to nothing.
    refs = skill_root / "references"
    dest = out / "skill/references"
    _copy_tree(refs, dest)
    indexes = sorted((dest / "mods").glob("*/00-index.md"))
    sheet_links = ", ".join('<a href="skill/references/mods/%s/00-index.md">%s</a>'
                            % (i.parent.name, i.parent.name) for i in indexes) or "none"
    body, toc = markdown(text)
    # the h1 becomes the page header, so drop the duplicate from the body
    body = re.sub(r"^<h1[^>]*>.*?</h1>\s*", "", body, count=1, flags=re.S)
    entries = [e for e in toc if e[0] in (2, 3)][1:]
    aside = "<h2>On this page</h2>" + "".join(
        '<a class="l%d" href="#%s">%s</a>' % (lvl, hid, label) for lvl, label, hid in entries)
    rows = len(matrix_rows(_here()))
    return shell("The skill", "skill.html", body,
                 lede="The construction procedure itself: the knobs and the instrument that reads each "
                      "one, the ten tech clusters, the frozen steps, and the learning matrix below them.",
                 facts="<span>sections: <b>&sect;0&ndash;&sect;11</b></span><span>matrix: <b>%d rows</b></span>"
                       "<span>era: <b>1,830</b></span><span>updated: <b>every run</b></span>"
                       '<span>raw: <b><a href="skill/SKILL.md">SKILL.md</a></b></span>'
                       '<span>mod resources: <b>%s</b></span>' % (rows, sheet_links),
                 aside=aside)


# --------------------------------------------------------------------------- instrumentation

def crawl_page(out):
    """The tech crawl, from this checkout only.

    Canonical docs are skill/references/mods/stsa/records/{tech-crawl,
    crawl-ledger}.md (crawl/specs/*.md are pointer stubs to them); designs,
    specs and tech-crawl.py are the local crawl/ copies, verified identical
    to the deprecated STSA-Ship originals. No path outside this repo is read.
    """
    here = _here()
    records = here / "skill" / "references" / "mods" / "stsa" / "records"
    doc = (records / "tech-crawl.md").read_text(encoding="utf-8")
    ledger = (records / "crawl-ledger.md").read_text(encoding="utf-8")
    designs = here / "crawl" / "designs"
    n_ships = len(list(designs.glob("*/*.design")))
    n_races = len(re.findall(r"^## (.+)$", ledger, re.M))
    rows = [ln for ln in ledger.splitlines() if re.match(r"^\| \d+", ln)]
    passes = sum(1 for ln in rows if ln.rstrip().endswith("| ok |"))

    dest = out / "crawl"
    _copy_tree(designs, dest / "designs")
    (dest / "specs").mkdir(parents=True, exist_ok=True)
    # In-place, dest/specs/*.md ARE the tracked pointer stubs in crawl/specs/;
    # publishing the canonical records there would overwrite the stubs.
    if not _same(dest / "specs" / "tech-crawl.md", here / "crawl" / "specs" / "tech-crawl.md"):
        _copy_file(records / "tech-crawl.md", dest / "specs/tech-crawl.md")
    if not _same(dest / "specs" / "crawl-ledger.md", here / "crawl" / "specs" / "crawl-ledger.md"):
        _copy_file(records / "crawl-ledger.md", dest / "specs/crawl-ledger.md")
    _copy_file(here / "crawl" / "specs" / "crawl-all.txt", dest / "specs/crawl-all.txt")
    _copy_tree(here / "crawl" / "specs" / "crawl", dest / "specs/crawl")
    _copy_file(here / "crawl" / "tech-crawl.py", dest / "tech-crawl.py")

    body, toc = markdown(doc)
    body = re.sub(r"^<h1[^>]*>.*?</h1>\s*", "", body, count=1, flags=re.S)
    lbody, _ = markdown(ledger)
    lbody = re.sub(r"^<h1[^>]*>.*?</h1>\s*", "", lbody, count=1, flags=re.S)
    body = (body + '<h2 id="ledger">The ledger</h2>\n<p class="note">Six flights per design, '
            'both seats, 60 s. Verdicts compare each rung with the one below it.</p>\n' + lbody)
    entries = [(2, "The ledger", "ledger")] + [e for e in toc if e[0] == 2]
    aside = "<h2>On this page</h2>" + "".join(
        '<a class="l%d" href="#%s">%s</a>' % (lvl, hid, label) for lvl, label, hid in entries)
    aside += ('<h2>Raw</h2><a href="crawl/specs/crawl-ledger.md">ledger (md)</a>'
              '<a href="crawl/specs/tech-crawl.md">campaign notes</a>'
              '<a href="crawl/specs/crawl-all.txt">594-flight spec</a>'
              '<a href="crawl/tech-crawl.py">tech-crawl.py</a>')
    return shell("Tech crawl", "crawl.html", body,
                 lede="Every researchable race, one design per hull rung, up to the end of its tech "
                      "tree and flown against the same Remnant bench. The curve is the point: each "
                      "rung should deal no less damage and lose no more of its hull than the one below.",
                 facts="<span>races: <b>%d</b></span><span>designs: <b>%d</b></span>"
                       "<span>flights: <b>%d</b></span><span>transitions passing: <b>%d / %d</b></span>"
                       "<span>window: <b>60 s</b></span>"
                       % (n_races, n_ships, len(rows) * 6, passes, len(rows) - n_races),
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

    ships_count = len(list((here / "ships").glob("*.design")))
    # Count every matrix row, including the bold ones (`| **M41** |`) the old pattern skipped, and
    # read the open count off the status column instead of hard-coding it in the prose.
    _mr = matrix_rows(here)
    matrix_rows_list = _mr
    rows = len(matrix_rows_list)
    open_count = sum(1 for ln in matrix_rows_list
                     if ln.strip().strip("|").split("|")[-1].strip().lower().startswith("open"))

    ledger_text = (here / "skill" / "references" / "mods" / "stsa" / "records" / "crawl-ledger.md").read_text(encoding="utf-8")
    crawl_races = len(re.findall(r"^## (.+)$", ledger_text, re.M))
    crawl_ships = len(list((here / "crawl" / "designs").glob("*/*.design")))

    (out / "index.html").write_text(index_page(ships_count, rows, open_count,
                                                crawl_races, crawl_ships), encoding="utf-8")
    (out / "state.html").write_text(state_page(src, out), encoding="utf-8")
    (out / "skill.html").write_text(skill_page(src, out), encoding="utf-8")
    (out / "ships.html").write_text(ships_page(src, out), encoding="utf-8")
    (out / "data.html").write_text(data_page(out), encoding="utf-8")
    (out / "instrumentation.html").write_text(instrumentation_page(out), encoding="utf-8")
    (out / "crawl.html").write_text(crawl_page(out), encoding="utf-8")
    n_tools, n_specs = copy_scripts(src, out)
    print("wrote index, state, skill, ships, data: %d designs, %d tools, %d specs, %d matrix rows"
          % (ships_count, n_tools, n_specs, rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
