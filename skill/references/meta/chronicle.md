# Chronicle — ship lab (updated 2026-12-12)

kind: chronicle
topic: Tier-0 state of the ship-building lab
scope: whole skill — read before building; detail lives in evidence.md and the clusters

## Goal

Handed a weapon family and a tech tree, return a line a human player
would have to think about. Sign-off: G1 a line of four roles, G2 builds
clean (Gate 1 zeros), G3 fires (hit rows, no power/ordnance criticals),
G4 trades (median L ≤ 0.90 vs family baseline, n≥3, both seats), G5
survives 10 s vs the mirror, G6 beats the imported champion set.
(SKILL.md, "The goal".)

## Decision rule

Loss L = taken/dealt, median over n. |ΔL| < 0.11 is inside the seat
effect — do not call it. n<3 is a signal (OPEN), not MEASURED. Both
seats, always. (evidence.md, tiers + noise floor.)

## State now

Progress to the net **48%** (2026-12-11, SKILL.md): environment and
telemetry done; labelled corpus 9/25 (62 matrix rows, 16 OPEN, ~2 reps
per cell); training code 0/15; evaluation 2/10 — G6 untestable with
one imported champion (`Talon Slayer mk1`).

## Standing lessons

- 2026-12-12 — Attempts now get a ledger row + index row before the
  result is reported; beliefs live in evidence.md, changes live in
  attempt-index.md. See `runs/2026-12-12-lab-core-redesign.ledger.md`.
- Range rung > tonnage > stance (SKILL.md §3.1, §4.1).

## Pointers

- Attempts: `attempt-index.md` · Lockbox: `lockbox.md`
- Evidence/claims: `evidence.md` · Runs: `runs/`
- Entry point: `../../SKILL.md` (§10b routes to a mod's `00-index.md`)
- Audit: `audit.md` — GREEN 2026-12-12 (A 6/6, B 3/3)
