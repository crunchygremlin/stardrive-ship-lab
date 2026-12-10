# Movement - register and schema

kind: schema
scope: vanilla (a mod adds hull numbers, not these mechanics)

A **movement file** is one mechanism of how a hull gets from A to B, read out of the checkout and
quoted with its lines. It is a resource file, not a law: the method is
`/home/danny/Code/stardrive-ship-lab/skill/SKILL.md`, and a movement file only says what the engine
does with a hull's engines, and what a design can do about it.

This directory is the living register. Add a file when a new mechanism is read; update the existing
file when a code change or a flight moves its numbers. Do not delete a mechanism that stopped
mattering - mark it `status: retired` and keep the reading that retired it.

## File shape

One file per mechanism, `m<N>-<slug>.md`:

```
mechanism: M1                   # stable label, never renumbered
status: read | measured | open | retired
topic: warp-end                 # the one question the file answers

engine:   what the hull does, in the engine's own words
trigger:  the condition that starts and ends it
design:   what a hull can spend cells on to change it
evidence: file:line for every claim, and the flight that measured it
open:     what is still unknown, and the flight that would close it
```

## Why the lines, not the numbers

A movement mechanism is a code path, not a balance dial: the same 25 m/s hull in the same fleet
either warps or crawls depending on inhibition, facing and the fleet's surface-weighted readiness.
Quote the function and the line, and name the state the flight was in when it mattered. A number
without its state (for example "the fleet makes 25 m/s") is only true while nothing is inhibiting.

## Files

- `m1-warp-end.md` - where a warp step stops: gravity well entry vs the AI's exit circle, the
  inhibition that follows, and the fleet readiness gate that decides whether the jump happens at all.
- `m2-planet-inhibition.md` - a well as an inhibitor: the radius, who it holds (at war, outside
  friendly projectors), the 1 s it costs, and why a fleet's last leg into a planet is sublight.
- `m3-warp-power.md` - how far one jump goes: power duration x `MaxFTLSpeed`, checked against a flat
  10 km by the gate, so a long leg is flown in hops and the body widens at each one.
- `m4-damage-map.md` - per-cell damage heatmap (arena hits CSV or fleet `MODULEDIED` by cell):
  where a hull takes fire, which modules are the kill zones, and how to spend armour cells to
  protect them (nose, Main Engineering block, cockpit; fighter spine/edge-O case). Encodes the
  placement knob (one lever per probe, restriction-aware) and a measured-row record; N>=3 to
  promote a sentence, no deaths => no map => stop. Includes stance-observation notes.
- `m5-combat-stance.md` - how a `CombatState` becomes `DesiredCombatRange`: the formula in
  `Ship.cs`, the per-stance tactic overrides (AttackRuns replaces the avg-based field aim with
  max x0.8), the multiple ranges that interact (field vs tactic vs spacer vs cooldown-derived),
  and the per-stance movement character. Read before choosing a stance or a mixed-range gun set.
