# Fleet - register and schema

kind: schema
scope: vanilla (a mod adds hull numbers, not these mechanics)

A **fleet file** is one mechanism of how a group of hulls is sorted, placed, stamped and ordered,
read out of the checkout and quoted with its lines, plus the flights that measured it. It is a
resource file, not a law: the method is `../SKILL.md`, the hull half is that file's laws (§1, §5,
§6), the role-by-role design question is the `fleet-design` skill in the hub, and the hull itself is
authored in the ship lab (`~/Code/stardrive-ship-lab`) by `../SKILL.md`'s steps.
A fleet file only says what the engine does with a group of ships, and what a design can do about it.

This directory is the living register. Add a file when a new mechanism is read; update the existing
file when a code change or a flight moves its numbers. Do not delete a mechanism that stopped
mattering - mark it `status: retired` and keep the reading that retired it.

## File shape

One file per mechanism, `f<N>-<slug>.md`:

```
file: F1                       # stable label, never renumbered
status: read | measured | open | retired
topic: fleet-vs-fleet          # the one question the file answers

engine:   what the fleet does, in the engine's own words
trigger:  the condition that sorts, stamps or moves it
design:   what a hull can spend cells on to change it
evidence: file:line for every claim, and the flight that measured it
open:     what is still unknown, and the flight that would close it
```

## Why the lines, not the numbers

A fleet mechanism is a code path, not a balance dial. The same ten hulls either screen and hold or
scatter and die depending on which flank the mean arithmetic puts them on, which stance the arrange
stamps, and what speed they leave warp at. Quote the function and the line, and name the fleet the
measurement was taken in - a number without its fleet ("the screen takes 33 % of the damage") is
only true while the mix that produced it is the mix under test.

## Files

- `f1-scenarios.md` - fleet-vs-fleet in the planet harness: how `defend=` becomes a fleet through the
  AI's own requisition, the five flanks and the squad grid, the task that is the fleet's brain, and
  the 2026-12-01 to 2026-12-03 campaigns over stance, reach, design stance and flank target range.
