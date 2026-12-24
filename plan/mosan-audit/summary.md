# Mosan graph audit — summary

Date: 2026-12-19.
DB: /home/danny/Code/stardrive-ship-lab/.mosan/mosan.db
Nodes: 6549, Edges: 32917, Concept targets: 246.

## Findings by pass

- Pass A: 1 finding(s)
- Pass C: 1 finding(s)

## Findings by severity

- low: 2

## Total findings: 2

## Open questions for GC

1. Delete all 80 'mentions' edges? (F1)
2. File path 'skills/fleet-design/SKILL.md': rewrite or drop? (F2)
3. Delete old c1-cordrazine nodify leftovers (27 nodes)? (F3)
4. Add 'about' edges for 16 unlinked rules? (F4/F6)
5. Add 'about' edges for 19 unlinked note-like nodes? (F7)
6. Should proposal (6) and question (1) nodes get 'about' edges? (F8)
7. Should concepts stay virtual or become real node rows? (B2)
8. Is content spot-check (D3) in scope, or structure only?

## Automated checks that passed (no findings)

- A5: section textSha256 all match (text integrity good).
- A5: meta.nodes match contains edges (0 mismatches).
- A5: meta.path set on all file nodes.
- B1: no near-duplicate concept targets.
- B4: no concept leaves are common English words.
- A4: 0 sections without in_file, 0 contains/in_file mismatches.
- D2: 64221-char section stored whole.

## Automated checks with findings (expected/operational)

- A5: 84 of 85 file nodes have sha256 mismatch (source files edited since graphify). Re-run graphify.
- A5: 6 sections lack textSha256 (old nodify sections).
- A1: 80 dangling 'mentions' edges (regex artifacts).
- A2: 1 missing file path (skills/fleet-design/SKILL.md).
- A3: 27 old nodify leftovers (c1-cordrazine).
- A4: 16 nodes with no edge at all.

Audit summary recorded for the graph audit run (mosan: p_mxrd5kkh_ee1a8f).
