# Ship-lab review findings

Date: 2026-12-10 (review run; files on disk at time of checks below)
Scope: `~/Code/stardrive-ship-lab` — all files **structurally + automated cross-checks + targeted reads**.
This is **not** a line-by-line read of all 87 md / 62 py / 269 design / 177 txt files. Bulk trees
(`crawl/designs/` 99, `scripts/specs/` 159, `ships/*.design` 100, `ships/packs/` 138) were counted and
sample/cross-checked. Every finding cites evidence; confidence is high where a command output is quoted.

## Inventory snapshot

| Measure | Value |
|---|---|
| Total files (excl `.git`) | 717 |
| Tracked / untracked (excl ignored) | 519 / 198 |
| Ignored-present | 0 (`.gitignore` only `__pycache__/`, `*.pyc`) |
| Extensions | design 269, txt 177, json 90, md 87, py 62, sh 12, html 10, js 4, patch 2, tsv 1, cs 1 |
| Total size (wc -c sum) | 12,059,431 bytes (~12 MB); `fleet.html` alone 7,863,994 |
| Branch | `main...origin/main [ahead 3]`, last commit `4abae69` (skill canonical move) |
| Dirty tracked | 10 modified (SKILL, mods SCHEMA, stsa 00-index/ladder/notes/tech-strategies, clusters c6/c8/c9, movement m4) |
| Untracked top-level | `mcp/` (6), `PLACEMENT.md` (1), `scripts/stsa/` (28), `ships/packs/` + README/RACE-SCHEME (~140), `skill/references/meta|operations|mods/stsa/records/` (23) |

Top-level layout: `skill/` (99 ref files + SKILL.md), `scripts/{tools 36, specs 159, fleet-lab 7, stsa 28}`,
`ships/` (100 flat `.design` + `packs/` 12 packs / 70 designs), `crawl/` (99 designs + specs + tech-crawl.py),
`mcp/` (6 JS/md/json), `plan/` (move-plan + manifest), `instrumentation/` (cs + 2 patches), `archive/`,
root HTML site pages (10) + `build-site.py`, `PLACEMENT.md`, `.nojekyll`.

## What checked out clean (verified, not assumed)

1. **Relative links:** 0 broken `[..](..)` links across 87 md files (python link scan, targets resolved
   relative to file dir and repo root).
2. **JSON validity:** 90/90 JSON files parse (`json.loads` sweep incl. evolution ledgers, pack spec.json).
3. **Syntax:** 62/62 Python files compile (`compile()` sweep, 0 errors); all `scripts/**/*.sh` pass `bash -n`;
   all 4 `mcp/*.js` pass `node --check`.
4. **Exact duplicates:** 0 duplicate-content groups (sha256 over all files >0 B). Near-dups are knowingly
   distinct (see F6/F7).
5. **Design names:** 268/269 `.design` files have `Name=` == filename stem. One exception (F9).
6. **Secrets scan:** no obvious `api_key/secret/password/token=` assignments in skill/scripts/mcp/build-site
   (hits were the word "secret" in tech-tree sense — `Secret` nodes — not credentials).
7. **TODO/FIXME/XXX:** none in skill/scripts md+py.
8. **SKILL register vs disk (mostly):** every register dir claimed in the §10b/resource index exists;
   `evolution/` indeed has no SCHEMA.md (SKILL.md says so) and `mods/stsa/` matches SCHEMA shape
   (+ new `records/` — see F5).

## Findings (severity-ranked)

### F1 — HIGH — 198 untracked files; the canonical recent work is not in git
Evidence: `git ls-files --others --exclude-standard | wc -l` = 198. Untracked includes entire live systems:
`mcp/` (server+catalog+README, described as canonical in PLACEMENT.md), `PLACEMENT.md`,
`skill/references/meta/` (knobs/tech-clusters/evidence/training-logic), `skill/references/operations/`,
`skill/references/mods/stsa/records/` (16 migrated records), `scripts/stsa/` (28), `ships/packs/` (70 designs
+ specs + READMEs), `ships/README.md`, `ships/RACE-SCHEME.md`.
Risk: loss on machine failure; another agent/clone sees a 2026-12-06 repo, not the current skill.
Some untracked trees were created by prior sessions (meta/operations/packs/mcp predate the STSA migration),
so this is the single largest hygiene debt. `ahead 3` compounds it (local commits also unpushed).
Fix: commit in topical commits (skill slim-pass / mcp / packs / stsa-migration), then push when Danny agrees.
Do **not** sweep the 10 modified tracked files into the same commit blindly — stage by path (plan Phase D already warns).

### F2 — HIGH — Design counts in docs contradict disk (199 claimed vs 100 tracked flat)
Evidence: `PLACEMENT.md:29` and `:41` and `ships/README.md:6` claim "199 tracked LLM designs" in `ships/`.
Actual: `git ls-files 'ships/*.design'` = **100**; on-disk flat `ships/*.design` = 100.
Total designs on disk = 269 = 100 flat + 70 `ships/packs/` + 99 `crawl/designs/`.
199 may once have included crawl (100+99=199) — i.e. a stale pre-pack-taxonomy number that survived the pack split.
Risk: agents trusting counts for completeness ("all designs present") will be wrong by ~2×.
Fix: correct PLACEMENT/ships README to the three-way split (100 flat tracked + 70 packs untracked + 99 crawl),
and state tracked-vs-on-disk explicitly. Recompute after F1 commits land.

### F3 — MEDIUM — Register table in SKILL.md is malformed (meta row has 4 cells, nn row missing leading pipe)
Evidence: `skill/SKILL.md` resource-index table (~lines 1123-1124): the `references/meta/` row begins
`| | \`references/meta/\` | ...` (empty first cell → 4 columns vs 3-col header) and the `references/nn/` row
begins `\`references/nn/\` | ...` with no leading `|`, breaking the table for renderers/MCP catalog parsers.
MCP `catalog.js`/`parseHeader` explicitly tolerates heterogeneous headers, but markdown tables do not heal.
Fix: rebuild those two rows as normal 3-cell rows. Tiny edit, high visibility (this is the routing index).

### F4 — MEDIUM — §7c heading duplicated; §7b is a 210-line undigested block inside SKILL.md
Evidence: `grep '^## 7' SKILL.md` → line 667 `## 7c. Stations and boarding...`, line 670 `## 7d...`,
line 673 `## 7c. The support slot...` (second 7c should be 7e). §7b (line 458) spans ~210 lines to the next
`## 7c` — the largest single section, contrary to the slim-pass intent stated at line ~1111
("moved knobs/tech-clusters/§7c/§7d bodies... this file keeps a stub").
Risk: §-address references (`§7c support slot`) are ambiguous; §7b bloat inflates every skill load.
Fix: renumber support-slot stub, and split §7b body into `references/` (fleet or operations) leaving a stub,
same pattern as §7c/§7d. Update `operations/` register row if a new file lands there.

### F5 — MEDIUM — `records/` + `scripts/stsa/` are used everywhere but the SKILL register doesn't name them
Evidence: `skill/references/mods/stsa/records/` (16 files) and `scripts/stsa/` (28 files) exist and are cited
by `00-index.md:205`, `tech-strategies.md:8`, clusters c6/c8/c9. But the SKILL resource-index `mods/<mod>/` row
lists only `00-index/ladder/clusters/tech-strategies/notes` (+ schema) — no `records/`. `mods/SCHEMA.md` was
edited this session to add the kind, but SKILL.md's index row was not (verified: row text unchanged).
Also 16 record filenames + movement `m2/m3` + strategies `s1-s3` + evolution `FIELD/KINETIC-WALK/TECHLINES`
are NOT_IN_SKILL by name-scan (expected for clusters — routed via 00-index — but records/m2/m3/s1-s3 have no
named route except register prose).
Risk: a fresh agent following "this file is the only entry point" may never discover `records/` or `scripts/stsa/`.
Fix: add `records/*.md (optional, migrated evidence)` to the mods row + one `scripts/stsa/` mention in the
§10b/tooling prose; name m2/m3 and s1-s3 explicitly in movement/strategies rows.

### F6 — MEDIUM — Duplicate-content risk, knowingly kept: crawl/ vs records/ (same docs, different provenance)
Evidence: `crawl/specs/crawl-ledger.md` (11,049 B) vs `records/crawl-ledger.md` (11,208 B) differ **only** by the
2-line migrated-provenance banner (`diff` shows `2a3,4`); `crawl/specs/tech-crawl.md` (5,074 B) vs
`records/tech-crawl.md` (5,312 B) likewise. `crawl/tech-crawl.py` (19,588 B) is the canonical copy whose hash
matched STSA's `tools/tech-crawl.py` (why the migration skipped it).
Risk: two living copies of the crawl docs will drift; edits to one won't reach the other.
Fix: pick one home (records/ is the routed one) and replace `crawl/specs/*.md` with 1-line pointers, or vice versa.
Keep `crawl/` designs/specs txt (flight inputs) — only the two .md duplicates need collapsing.

### F7 — LOW/MEDIUM — Generated HTML site (8.1 MB tracked) will drift; build-site.py header is stale
Evidence: 10 tracked `.html` incl. `fleet.html` 7.5 MB (`du -h`), `skill.html` 276K, `ships.html` 176K.
`build-site.py:1-16` docstring still describes reading from `combat-data/skills/llm-ship-construction/...`
(the pre-move fire path), while PLACEMENT.md says ship-lab is canonical and plan Phase C says
"site/: decide regenerate-vs-delete; do not hand-edit HTML" — still undecided on disk.
`archive/carriers-2026-11-29.html` (51K) is tracked alongside live `carriers.html` with no index distinction.
Risk: HTML silently diverges from skill/designs; 7.5 MB blob bloats every clone/diff.
Fix: (a) update build-site docstring/defaults to ship-lab sources; (b) decide: generate-and-ignore HTML
(add to .gitignore, keep build) vs pin-and-regenerate-on-change. Until decided, treat HTML as stale output.

### F8 — LOW/MEDIUM — Hardcoded absolute paths in scripts (59 hits, 20+ files)
Evidence: `grep -rn '/home/danny|/mnt/fire' scripts/tools scripts/fleet-lab scripts/stsa` = 59 lines across
20+ files (e.g. confirm.py, mkdesign.py, dashboard.py, shard-run.sh, fly-*.sh, techline.py, grid.py...).
SKILL.md itself embeds them (line 711, 803...). Correct on this machine; breaks on any other checkout/user.
`scripts/stsa/` tools were partially immunised this session (`STSA_SHIP_REPO` env fallback); the older
`scripts/tools/` set was not.
Fix (opportunistic, not big-bang): new edits use env/relative roots (`SHIPLAB_ROOT`, `STARDRIVE_ROOT`);
leave historical command examples. Document required env vars in `scripts/README.md`.

### F9 — LOW — One design name mismatch; monster files strain review/load
Evidence: `ships/LLM Kestrel CV10.design` has `Name=LLM Kestrel CV7` (only mismatch of 269).
Largest text files: `BOMBER-SCENARIOS.md` 120K/1,767 lines, `SKILL.md` 87K/1,209 lines,
`fleet-lab-README.md` 45K/604 lines, `nn/SCHEMA.md` 46K/715 lines, `meta/evidence.md` 43K,
`build_human_billet.py` 76K, `field.py` 42K, `build-site.py` 43K.
Risk: CV10/CV7 mismatch may collide or mislabel in-engine identity (verify by flying/shipyard);
monster files are context-expensive to load whole (MCP `shiplab_read` offset/limit exists for this — use it).
Fix: rename file or fix `Name=` after confirming which identity is intended; consider splitting
BOMBER-SCENARIOS by scenario group behind an index (do not split until routed — same rule as F4).

### F10 — LOW — Staleness markers: progress header frozen 2026-11-28; combat-data refs are intentional but noisy
Evidence: `SKILL.md:53` "Progress to the net: 45% (2026-11-28)" + `:102` "(2026-11-28)" — §11 says recompute
every run; ~2 weeks and a slim-pass/migration later it is unchanged. `grep -c combat-data skill/*.md` = 76 hits —
most are *correct* (combat-data is the log home by PLACEMENT design: arena/duel/catalog paths lines 133-173),
but a minority are stale-home references (e.g. `ANALYSIS-PROMPT.md:21` fire spec path, `BOMBER-SCENARIOS.md:1496`
STSA-Ship specs) that should be annotated "log/output, not canonical" vs "moved".
Risk: mild — an agent may chase fire paths for knowledge that now lives in ship-lab.
Fix: bump progress header at next run-end (§11); annotate the handful of knowledge-path hits, leave log paths.

### F11 — INFO — Old-repo references outside records are now mostly honest annotations
Evidence: 19 `STSA-Ship` hits outside `records/` — after this session's migration edits they are
deprecation annotations (SKILL:1069/1175, tech-clusters:198, 00-index working-copy row, c8-remnant snapshot note)
plus legit archive pointers (00-index:87-88 layouts/matrix left in deprecated repo; :102-110 generated-output
paths; notes.md:55 published site URL; BOMBER-SCENARIOS:1496-1497,1584 STSA scenario specs).
`ABS_PATH_MISSING` scan found 7 hits, all generated/example paths (`tech-walk.json`, `step-001.txt`,
example `c9.layout`/`LLM-Veles.layout`, `crawl-` glob fragment) — not broken routing.
No action beyond F10 annotation. Record filenames in SKILL register: see F5.

### F12 — INFO — Structural notes (no action without Danny's call)
- `plan/move-plan.md` status says EXECUTED 2026-12-09 but checkboxes remain `[ ]` (Phases A-E) — executed-state
  vs checklist disagree; `plan/move-manifest.tsv` exists. Treat plan/ as historical; don't re-execute.
- `mcp/package.json` `files` includes `"skill/**"` but package is unpublished (npm end-state is aspirational
  per README); local `node server.js` path is the live route. Catalog live-reads disk (no stale copy) — good.
- `crawl/designs/` includes races removed in STSA 0017 (draylok/kulrathi/opteris/pollops/ralyeh folders) —
  correct as 0014 crawl archive; label already carried in records/cluster-board banner. Don't delete.
- `engine` header heterogeneity acknowledged by `catalog.js parseHeader` — MCP search tolerates it; human readers
  should expect `kind:/mechanism:/strategy:` variants per register.
- `.gitignore` is minimal (2 lines): consider `*.html` only if F7 decides generate-and-ignore; do not ignore `*.txt`
  specs (they are tracked inputs, 177 files) or `*.design` (products).

## Ordered fix list (smallest first; none applied by this review)

1. F3 — fix the two malformed register rows in SKILL.md (minutes).
2. F9a — resolve CV10/CV7 `Name=` mismatch (one file, verify in shipyard).
3. F5 — add `records/` + `scripts/stsa/` + m2/m3/s1-s3 names to SKILL index rows (one edit).
4. F4a — renumber duplicate `## 7c` → `## 7e` and fix `§7c support slot` references (one edit).
5. F2 — correct 199-design counts in PLACEMENT.md + ships/README.md to 100/70/99 split (one edit each).
6. F6 — collapse crawl/specs .md duplicates to pointers (2 files).
7. F10 — annotate stale knowledge-path combat-data refs; bump progress header at next §11.
8. F7 — decide HTML policy; update build-site.py docstring; optionally gitignore generated HTML.
9. F1 — topical commits for the 198 untracked + push (Danny-gated). Stage by path; never `git add -A` blind.
10. F4b/F9b/F8 — bigger refactors (§7b split, BOMBER split, env-path sweep) only as separate approved passes.

## Method & limitations

Commands run (reproducible): `git status/ls-files`, `find|wc`, md link scan + `~/Code/` abs-path scan,
`json.loads` sweep, sha256 dup scan, `compile()`/`bash -n`/`node --check` syntax sweeps, `Name=` vs stem scan,
`grep` for STSA-Ship/combat-data/hardcoded paths/TODO/secrets, targeted reads of SKILL register (§1105-1150),
mods SCHEMA, PLACEMENT, plan heads, mcp README/package/catalog head, ships README/RACE-SCHEME heads,
build-site header. Not run: arena flights, shipyard design validation, MCP server live client session,
fire-checkout symlink verification, per-line proofread of BOMBER-SCENARIOS/evidence/nn SCHEMA.
Branch was `ahead 3` throughout; no files were modified by the review except this findings file.

## Reviewer addendum (Buffy, 2026-12-11)

My read after re-reading the findings: **severity order is mostly right, fix order is not.**
The findings rank by risk; the fix list ranks by edit size. Risk should win. Here is what I
would actually do, in what order, and where I push back on the findings as written.

### What I would fix, in order

1. **F1 (commits) — do this first, before any content edits.** My fix list buried it at #9 because
   it's the biggest job. That's wrong. Every new edit (F2/F3/F5...) widens the uncommitted diff and
   makes the eventual topical-commit pass harder to untangle. Commit the 198 untracked + 10 modified
   tracked files in topical commits first (mcp / slim-pass meta+operations / stsa records+scripts /
   packs / PLACEMENT+findings), *then* make small fixes on a clean tree where each fix is its own
   one-commit diff. Push stays Danny-gated, but local commits should not wait.
2. **F2 (counts) — fix in the same pass as F1's commit messages.** Cheap, and the commit pass is
   already touching PLACEMENT/ships README context. Also downgrade my own F2 severity slightly:
   see pushback P2. Still fix it — wrong counts in the canonical placement doc mislead every future agent.
3. **F3 + F5 together (one SKILL.md edit session).** Both are the same table: rebuild the meta/nn rows
   (F3) while adding `records/` + `scripts/stsa/` + m2/m3/s1–s3 names (F5). Doing them separately means
   editing the same lines twice. Also fix F4a (duplicate §7c → §7e) in the same sitting — it's a
   one-line heading change plus reference sweep, and §-addresses are this file's addressing scheme.
   *[Status at addendum time (verified 2026-12-11): NOT YET DONE — duplicate \u00a77c heading and malformed
   meta/nn register rows still present on disk (see F3/F4). §7b split (F4b) deliberately not recommended — see P4.]*
4. **F6 (crawl/records dup) — collapse, but keep crawl/ as the flight-input home.** Replace the two
   `crawl/specs/*.md` copies with 1-line pointers to `records/`. Small, and it removes the only real
   drift risk the review found. Do it before anyone edits the crawl docs again.
5. **F9a (CV10/CV7) — verify, don't just rename.** Check which identity the design actually is
   (hull/modules in the file vs a CV7 and a CV10 elsewhere) before touching either name. One shipyard
   load settles it; a blind rename could create the collision it's meant to fix.

### Where I push back

- **P1 — F1 severity is right, but "canonical recent work not in git" needs one qualifier.**
  The fire checkout symlinks mean much of this content has a second living path, and `combat-data/`
  logs are deliberately unversioned. The real risk is narrower: *ship-lab-only* trees (meta/, operations/,
  records/, packs/, mcp/) exist in exactly one place. Say that in the commit plan, commit those first.

- **P2 — F2 is MEDIUM, not HIGH.** No agent action depends on the exact count today; designs are
  discovered by globbing `ships/`, not by reading PLACEMENT. Wrong-by-2× in a human-facing count is
  embarrassing and trust-eroding, not dangerous. Downgrade to MEDIUM, fix anyway (it's two lines).

- **P3 — F7 (HTML) pushback: do not gitignore the HTML yet.** The site is published (GitHub Pages,
  `crunchygremlin.github.io/STSA-Ship` lineage + ship-lab pages). Generated-and-tracked is a legitimate
  publishing mechanism for a repo with no CI. The honest fix is "regenerate on change + fix the
  build-site docstring", not ignore-and-hope. `fleet.html` at 7.5 MB is ugly but it's data (embedded
  flight traces), not bloat to be ashamed of. Decide publish-then-check-in explicitly; don't drift into it.

- **P4 — F4b/F9b (splitting §7b and BOMBER-SCENARIOS) pushback: not now, maybe not ever as stated.**
  The slim-pass rule is "a table moves only if it fits a register's existing shape." §7b carriers and
  the bomber scenarios are *procedures with numbers interleaved* — exactly what SCHEMA forbids in
  resource files ("a resource file carries no procedure"). Splitting them to satisfy a line count
  would violate the architecture the review elsewhere praises. If §7b grows, the answer is a fleet
  register mechanism file in `m<N>/f<N>` shape (engine/trigger/evidence), authored as such — not a
  cut-paste move. Same for BOMBER-SCENARIOS: leave it whole until someone needs it as data.

- **P5 — F8 (hardcoded paths) pushback, mild: 59 hits overstates it.** Most hits are run-output
  locations (`/mnt/fire/...` arena roots, `/tmp/...`) that are *supposed* to be machine-local, plus
  SKILL.md command examples meant to be copied verbatim on this machine. The real subset worth fixing
  is import-time roots in `scripts/tools/*.py` (config, not examples). Env-var-ify those opportunistically;
  leave the prose examples alone — "fixing" them would make the skill less copy-pasteable here.

- **P6 — F10 pushback: don't annotate 76 combat-data refs; annotate ~5.** PLACEMENT made combat-data
  the log home *on purpose*, so the log-path refs are correct-by-design and annotating them adds noise.
  Only the knowledge-path misdirections (ANALYSIS-PROMPT fire spec, BOMBER STSA-Ship specs) deserve a
  "(moved to ship-lab)" note. And the frozen 45% progress header: §11 recompute is the mechanism —
  bumping it casually without a run-end measurement would be worse than stale. Leave it to the next
  real run-end, or mark it "as of 2026-11-28" (it already is).

- **P7 — The review under-rates one thing: the register table is load-bearing.** F3/F5 are filed
  MEDIUM as hygiene. In this system SKILL.md's index *is* the router — a malformed row or a missing
  `records/` entry doesn't just look bad, it changes what a fresh agent loads. I'd file F5 as HIGH:
  it's the only finding that silently breaks the skill's core contract ("this file is the only entry point").

### Net assessment

The repo is in better shape than the HIGH count suggests: links, JSON, syntax, names, secrets all
clean; the architecture (register+SCHEMA+stubs) is coherent. The debt is concentrated and boring —
uncommitted work (F1), two stale numbers (F2), one broken table (F3/F5), one numbering collision (F4a),
one duplicated doc pair (F6). Fix those five after committing, in that order, and the ship-lab is in
good shape. Everything else is either deliberate design (F7 publish model, F10 log home, F12 archives)
or refactor bait (F4b/F9b/F8) that should wait for a run that actually needs it.

<<<MODEL-EVAL PAUSE — Flint 1.1 -> another model will rate the next section>>>

## Verification pass (2026-12-11, independent re-derivation)

Every claim in the findings and the addendum was re-tested against disk in this pass. Method:
re-ran the original commands (git counts, link scan, design-name scan, diff, grep counts), not a
re-read of the earlier output.

### Confirmed (evidence reproduced)

| Claim | Re-test | Verdict |
|---|---|---|
| F1 198 untracked, 10 modified, ahead 3 | 199 untracked / 10 modified / ahead 3 | PASS — 199 = 198 + this findings file |
| F2 docs claim 199; disk 100/70/99=269 | `grep -c 199` = 3 hits; 100 tracked flat, 70 packs, 99 crawl, 269 total | PASS |
| F3 meta row 4 cells, nn row no leading pipe | `sed -n '1118,1125p'` shows `\| \| \`references/meta/…` and `\`references/nn/\` \|` | PASS |
| F4a duplicate `## 7c` | lines 667 and 673 both `## 7c.` | PASS |
| F4b §7b is ~210 lines | 458 → 667 = 209 lines | PASS |
| F5 register row lacks `records/` | `records/` appears in SKILL.md only at 1069 and 1175 (prose annotations), never in the table | PASS |
| F7 build-site reads old fire path | `build-site.py:567` still `combat-data/skills/llm-ship-construction/SKILL.md` | PASS |
| F7 site is published | `.nojekyll` + `index.html` both tracked | PASS (supports pushback P3) |
| F9 CV10 has Name=CV7 | only mismatch of 269 files | PASS |
| F10 frozen header, 76 combat-data refs | line 53 `45 %** (2026-11-28)`; 76 hits | PASS |
| F12 plan executed but unchecked | 3 `- [ ]` remain; `mcp/package.json` ships `skill/**`; crawl/ has drayley…ralyeh | PASS |
| Clean: 0 broken links | full re-scan = 0 | PASS |
| Clean: 268/269 names | 269 total, 1 mismatch | PASS |
| P4 SCHEMA forbids procedure in resource files | SCHEMA:37 "No file may hold a rule about the executable, a procedure…" | PASS — pushback is grounded |
| P7 index is load-bearing | SKILL:958 and :1067 "the only entry point" | PASS |

### Corrections to the findings

- **C1 — F6 overstated for `tech-crawl.md`.** The findings said both crawl docs "differ only by the
  2-line provenance banner". True for `crawl-ledger.md` (diff = 3 lines), **false for `tech-crawl.md`
  (diff = 25 lines)**: it also carries path rewrites (`tools/`→`scripts/stsa/`, `specs/`→`records/`)
  and two annotated deprecated-repo paths. Consequence for the fix: `records/tech-crawl.md` is the
  *corrected* copy, `crawl/specs/tech-crawl.md` is the stale-path one — collapse must point crawl→records,
  and the pointer must say the paths were rewritten, not that the content is identical.
- **C2 — F11 hit count is 16, not 19.** Re-grep `STSA-Ship` outside `records/` returns 16 lines
  (notes:55; 00-index:47,51,72,87,88,93,102,103,110,205; tech-strategies:8; c8-remnant:47;
  BOMBER-SCENARIOS:1496,1497,1584). The earlier 19 was a counting slip; the substance (all annotations
  or legit archive/site pointers) is unchanged.
- **C3 — F8's "59 hits" needs the split the review skipped.** 28 of 59 are import-time roots
  (`/mnt/fire/StarDrive` ×24, plus game/combat-data/catalog/UnitTests variants); the rest are run-output
  dirs and shell defaults. My pushback P5 said "most hits are machine-local by design" — that was too
  generous: **~half are configuration that should be env-var'd**, so F8 is a real (if mechanical) cleanup,
  not mostly noise. Corrected position: env-var the 28 config roots, leave the example text.
- **C4 — F1 count drift is benign but the file should note it.** 198 → 199 because the findings file
  itself is untracked. Any future count must subtract documents added by the review.

### New finding (missed by both documents)

### F13 — MEDIUM/HIGH — Four reference files have zero route from SKILL.md, including the largest one
Evidence: name-scan for every `skill/references/**/*.md` against SKILL.md returns 39 files with no
name hit; 11 are STSA clusters (expected — routed through `00-index.md`) and 16 are `records/`
(expected once F5 adds the register row). The remaining 12 are: 8 whose topics are covered by an
existing register row's pattern text but whose filenames are not named (`evolution/FIELD.md`,
`evolution/KINETIC-WALK.md`, `evolution/TECHLINES.md`, `movement/m2-planet-inhibition.md`,
`movement/m3-warp-power.md`, `strategies/s1-kinetic-wall.md`, `strategies/s2-ordnance-standoff.md`,
`strategies/s3-beam-gunline.md` — the evolution row names "field, kinetic walk, techlines" and the
movement/strategies rows name the `m<N>-`/`s<N>-` pattern but not these files) and **4 genuinely
orphaned**: `BOMBER-SCENARIOS.md` (**120,768 B / 1,767 lines — the largest reference in the repo**),
`ANALYSIS-PROMPT.md`, `fleet-lab-README.md` (45,578 B), `kestrel-report.md`. Verified
`grep -c <name> skill/SKILL.md` = 0 for all four genuinely orphaned files.
Risk: this is the same contract F5 breaks, only worse for the four true orphans — "this file is the
only entry point" (SKILL:958/1067) is false for the bomber doc, so a fresh session can build
bombs/planetary attacks without ever loading the one document that explains the mechanism, and can
never find the fleet-lab or analysis instructions at all. BOMBER-SCENARIOS is only reachable if
another reference mentions it (stsa-planet does, for one §).
Fix: add one resource-index row (or extend the operations/fleet rows) naming these four explicitly;
`BOMBER-SCENARIOS.md` deserves its own row given size and subject. Do this in the same SKILL.md
edit as F3/F5 — it is the same table and the same contract. (Optional follow-up: make m2/m3 and
s1-s3 explicit by name in the movement/strategies rows as F5 already recommended.)

### Verdict on the review vs its response

The review's **evidence is sound** (all 15 data rows in the Confirmed table reproduce; 4
counts/qualifications corrected above, none of which change a severity except by adding F13). The
response's **judgment calls hold up** where testable: P3 (publish model — `.nojekyll` + tracked
index confirm Pages), P4 (SCHEMA:37 forbids procedure bodies in resource files, so splitting §7b
would violate the architecture), P7 (index is the router — "only entry point" is stated twice and
F13 shows what breaks when ignored). P5 was **too lenient** and is corrected by C3. The one thing
both documents missed is F13, which strengthens the response's P7 argument rather than weakening
it: the router already fails to route the biggest document in the package.

### Actions taken (2026-12-11, this pass)

Applied on disk (no push):

- **F2** — corrected design counts in `PLACEMENT.md` (two locations) and `ships/README.md` to the
  three-way split (100 tracked flat / 70 packs / 99 crawl = 269 on disk). Dated 2026-12-11.
- **F3 + F5 + F13 (one SKILL.md edit)** — rebuilt malformed meta row (stray empty cell) and nn row
  (missing leading pipe); named `records/<slug>.md` and `scripts/<mod>/` in the mods row; renamed
  `support-slot.md` ref from §7c to §7e in the operations row; added a top-level row for
  `BOMBER-SCENARIOS.md`, `ANALYSIS-PROMPT.md`, `fleet-lab-README.md`, `kestrel-report.md`.
- **F4a** — renumbered duplicate `## 7c. The support slot...` to `## 7e`; updated
  `skill/references/operations/support-slot.md` title to match.
- **F6** — replaced `crawl/specs/crawl-ledger.md` and `crawl/specs/tech-crawl.md` with pointer stubs
  to `skill/references/mods/stsa/records/` (tech-crawl stub notes the records copy is the
  path-rewritten corrected one; C1 honoured).
- **F7 (partial)** — `build-site.py` now reads the canonical skill from this checkout (`skill/`),
  not the old `combat-data/skills/llm-ship-construction` fire path; docstring updated. Generated HTML
  was **not** regenerated (7.5 MB `fleet.html` would churn; publish decision stays P3/Danny-gated).
- **F8 (partial, mechanical)** — 27 tracked `scripts/tools` + `scripts/fleet-lab` Python files now
  read import-time roots from `STARDRIVE_*` env vars (defaults unchanged, so behaviour is identical
  on this machine); `pdblock.py`/`rebay.py` gained `import os`. Shell run-output defaults and
  untracked `scripts/stsa/` (28 files, separate migrated tree) were left as-is. `python3 -m py_compile`
  passes for touched Python files.
- **F9a (verified, minimal fix)** — `ships/LLM Kestrel CV10.design` is a distinct design (271 modules,
  adds `OrdnanceLocker` vs CV7's 292-module layout); the only defect was `Name=LLM Kestrel CV7` in the
  header. Fixed the header to `Name=LLM Kestrel CV10`. File was **not** renamed (specs already fly it
  as CV10).
- **Review arithmetic corrected** — Confirmed table is 15 data rows (not "13/13"); F13 remainder
  arithmetic made explicit (12 = 8 covered-by-pattern + 4 true orphans).

Not done (deliberate): F1 topical commits/push (Danny-gated), F7 HTML regeneration, F10 progress-header
bump (needs a real §11 run-end), F10 mass annotation of 76 combat-data refs (P6 — log home is
correct), F4b §7b split / F9b BOMBER split (P4 — would violate SCHEMA procedure rule), F8 shell/stsa
path sweep, plan-checkbox ticking (plan header already says EXECUTED; boxes are not evidence of
re-verification).
