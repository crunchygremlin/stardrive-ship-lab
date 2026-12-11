# combat-data -> ship-lab move plan (for DeepSeek 4.1 Flash execution, Buffy review)

Status: EXECUTED 2026-12-09 (Phase A-E run; no git push; fire paths kept live as symlinks, not deletes).
Date: 2026-12-09. Canonical skill = ~/Code/stardrive-ship-lab/skill/ (this project).
Fire checkout = /mnt/fire/StarDrive (game repo, combat-data/ is logs).

## Principle (agreed)
- ship-lab project = primary skill + resource files. SKILL.md is the framework/entry point;
  resource files carry detail. (Framework refactor is FUTURE, not now.)
- General mechanisms (how damage/flight/fleet sort work in code) -> references/movement|fleet (common).
- Module/tech inventory, numbers, prices, gates -> references/mods/<content>/.
  `content` = loaded package (a Mods/ folder, or vanilla as a content). Vanilla inherits via UseVanilla* flags.
  Do not rename `mods/` -> `content/` in this pass unless Buffy approves (one-way rename risk).
- combat-data/ = logs only (arena/duel/planet JSON+CSV, blackbox.log, specs, pools).
  "Skill tells AI to load resource like sub-skill" is the target shape; today SKILL.md §10b index routes.

## Already done (Buffy, this session) - verify, do not redo
1. m4 damage-map: added Placement-knob procedure (general vs content split), knob #22 in SKILL.md,
   M61 (N=1) matrix row, movement routing line. Fire copy synced + canonical banner.
2. Drift reconciled: 4 STSA files were ship-lab-only edits (fire clean) -> canonical wins.
   SKILL.md: fire hunks merged (resource-files index, §10b row; telemetry/m5 already present).
3. COPIES made (no deletes yet): evolution/ + nn/ + BOMBER-SCENARIOS + kestrel{,5} +
   ANALYSIS-PROMPT + fleet-lab/README -> ship-lab/skill/references/;
   1015 extra files -> ship-lab/scripts/tools/ (30 shared identical, 0 conflicts).

## Phase A - Verify copies (no moves)
- [x] hash-compare every copied file fire vs ship-lab; list mismatches.
      (2026-12-11: `scripts/tools/*.py` 30 = 30 fire vs ship-lab, contents identical -
      `diff -rq` shows only `__pycache__/*.pyc` differing and fire-only non-.py extras
      not copied here: `cv4.json`, `era1/`, `gen1-gen4/`, `lin-*/` dirs. No full-tree hash.)
- [x] grep ship-lab skill for stale paths (combat-data/evolution, combat-data/tools,
      skills/llm-ship-construction) and list each hit with file:line. Do NOT rewrite yet.
      (2026-12-11: 0 hits in `skill/**/*.md`. The wider `combat-data` prose count - 76 hits -
      is a separate F10 sweep, not done here.)
- [x] confirm fire combat-data logs untouched (du -sh, git status --short in StarDrive).
      (2026-12-11: `du -sh /mnt/fire/StarDrive/combat-data` = 11G; `git -C
      /mnt/fire/StarDrive status --short -- combat-data` clean. Logs untouched by the move.)

## Phase B - Classify remaining fire non-logs (table, then stop for review)
Classify each as LOG (stay) / KNOWLEDGE (move) / TOOL (move) / SITE-OUTPUT (regenerate):
top-level *.md/*.html, doc/*.txt, fleet-lab/{README,*.py,run.sh,specs}, baseline-v{1,2},
site/, champions/, evolution/ leftovers, nn/. Output: plan/move-manifest.tsv with
source, dest, action (move|copy|delete-after-verify|stay), reason, references-found.

## Phase C - Execute moves (only after Buffy approves manifest)
- Move KNOWLEDGE -> ship-lab/skill/references/<register>/ (evolution, nn, fleet docs).
  Add SCHEMA.md per new register if missing; add one index row in SKILL.md §10b per register.
- Move TOOL -> ship-lab/scripts/tools/ (already copied; delete fire originals only after
  hash-equal + runner smoke: _runner run.sh check/arena still resolves).
- Leave LOGS in fire combat-data/. Replace moved fire paths with 1-line stubs
  ("moved to ~/Code/stardrive-ship-lab/...") like FLEET-SCENARIOS.md already does.
- site/: decide regenerate-from-ship-lab vs delete fire copy (0 tracked). Do not hand-edit HTML.

## Phase D - Git hygiene (separate commits, NO push)
- StarDrive repo: skill copy is tracked + .gitignore whitelists combat-data/skills/.
  If stubs replace it: git rm the duplicate files, keep stub, update .gitignore in same commit.
  Unrelated StarDrive dirty files (telemetry etc.) must NOT be swept in - stage by path only.
- ship-lab repo: stage only skill/references + scripts/tools + plan/. Commit, do not push.
- Hub ~/Code: refresh PROJECTS.md (projects.sh), update memory/stardrive.md + memory/stsa-ship.md if stale.

## Phase E - Smoke (Buffy runs, DeepSeek does not claim)
- shipyard check on FB Worker MicroTorpedo Mk2; 1-seed planet probe if paths moved.
- Confirm no skill path points at a deleted fire file; confirm logs still written to combat-data/.

## Review (Buffy)
- Diff every moved file (no silent edits), manifest completeness, git status clean-by-path,
  PROJECTS.md refreshed. Report: files moved/deleted/stubbed counts, remaining drift, blockers.

## Open decisions for Danny/Buffy (do not guess)
1. Rename references/mods/ -> references/content/ now, or later with framework refactor?
2. Fire skill copy: delete+stub, or keep synced mirror? (banner added; recommend stub later)
3. Tracked session docs (OVERNIGHT/STATE/STATUS): stay as logs, or archive to hub memory?
