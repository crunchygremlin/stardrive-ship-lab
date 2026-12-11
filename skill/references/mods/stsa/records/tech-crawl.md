# STSA tech crawl

> Migrated 2026-12-10 from `~/Code/STSA-Ship` (deprecated; STSA = Star Trek: Shattered Alliance). Paths/numbers below may reference the original repo layout.

One design per rung, every researchable race, to the end of its tech tree, flown
against the same Remnant bench in a fixed 60 s window. The point is the curve:
each rung should deal at least as much damage as the one below it and lose no
more of its hull doing so.

## Races and rungs

17 races research hulls; Draugar has no hull at any rung and is out, and the
Remnant is the bench rather than a line. Corsairs and Orion Syndicate only ever
reach the patched `Corsair/HeavyFrigate` hull, so they have two rungs each.

A **rung** is a hull that grows the race's maximum affordable combat hull.
Smaller hulls at the same reach are branches, not rungs, so they are not flown.
Rung 0 is the free starter hull. The last rung is a second fit at the race's
maximum affordable module reach, and is dropped when it is identical to the rung
below it — which is why 114 planned steps became 99 designs.

Each fit:

- guns ranked by the compiler's own module dps per cell, weighted by
  `min(range, 9000) / 9000`. The brief's `dps` is per salvo for some families
  (plasma prices at 700/cell and lands 140), so it cannot be used for this.
  Guns under 90° of arc are skipped; a gun that will not fit the hull falls
  through to the next candidate.
- 35% of the hull's cells to guns, up to 120 mounts.
- remaining cells split between the best affordable plate and shield, one
  command module, one engine, and plants for the draw.
- `Combat: Artillery` when the gun reaches 9,000 or more, otherwise
  `ShortRange`; the build supplies `ModName`.

## Bench

`Support Drone`, `Medium Ancient Bomber`, `Ancient Frigate`, both seats, 60 s
cap, tag `crawl-<race-slug>-<reach>`. Six flights per design, 594 flights for the
full campaign.

## Running it

    python3 scripts/stsa/tech-crawl.py --plan --all
    python3 scripts/stsa/tech-crawl.py --clean --build --all        # 99 designs, ~4 min
    python3 scripts/stsa/tech-crawl.py --spec                       # records/crawl-all.txt
    bash scripts/stsa/arena-parallel.sh records/crawl-all.txt 12 60 4 # 594 flights, ~67 s
    python3 scripts/stsa/tech-crawl.py --score                      # records/crawl-ledger.md

Use `--races Cordrazine` (or any race name) on `--plan`, `--build`, `--spec` and
`--score` to work a single line. `--clean` removes the built and installed crawl
designs but keeps the specs and the ledger.

Full (non-LITE) runs write `duel-*.json`, which carry the hull's own health and
the per-sample health. The ledger reads `taken/hp` from those: absolute damage
taken grows with the hull, so comparing it directly would fail every step. A
step passes when `dealt` does not fall by more than 5% and `taken/hp` does not
rise by more than 5% against the previous rung of the same race.

## Result (2026-12-03)

17 races, 99 designs, 594 flights, 8.9 flights/s, 67 s of arena time. 59 of the
82 transitions pass, 17 are base rungs, 23 fail:

| race | rungs | pass | failing rungs |
|---|---:|---:|---|
| Cardassia | 8 | 5 | 1,280 hp share up; 6,600 hp share up |
| Cordrazine | 6 | 3 | 1,380 hp share up; 23,881 dealt down |
| Corsairs | 2 | 1 | - |
| Dominion | 6 | 5 | - |
| Draylok | 6 | 3 | 1,380 hp share up; 23,881 dealt down |
| FreeBorg | 7 | 5 | 480 hp share up |
| Human | 6 | 3 | 380 hp share up; 23,781 dealt down |
| Klingon | 7 | 5 | 14,781 hp share up |
| Kulrathi | 7 | 4 | 380 hp share up; 23,781 dealt down |
| Opteris | 6 | 4 | 380 hp share up |
| Orion Syndicate | 2 | 1 | - |
| Pollops | 6 | 2 | 480 hp share up; 1,380 hp share up; 23,881 dealt down |
| Ralyeh | 6 | 3 | 480 hp share up; 23,881 both |
| Romulan | 6 | 4 | 23,781 both |
| StarFleet | 6 | 4 | 1,380 hp share up |
| Vulfen | 6 | 4 | 23,781 dealt down |
| vulcan | 6 | 3 | 1,380 hp share up; 23,881 dealt down |

Two patterns in the failures:

- **hp share up at the small-to-mid jumps** (380–1,380). The new hull is bigger
  but the fit spends the extra cells on guns, not on plates, PD or shields, so
  the share of hull lost rises. This is a fit problem, and the next pass should
  hold a floor on armour/PD before adding mounts.
- **dealt down at the top rung** (23,781–23,881). All three bench opponents die
  before the window ends at this reach, so `dealt` is capped by the target's
  hull, not by the design's output. A drop here is a saturation artifact, not a
  worse ship; time-to-kill is the right measure and the arena only records the
  window. The rows show hp% 98–100 and exchanges of 40:1 and up.

The fix list is therefore the 14 `hp share up` steps; the top-rung `dealt down`
rows need a shorter bench or a kill-time read before they can mean anything.

## Artifacts

- `designs/crawl/<race-slug>/*.design` — the 99 ships.
- `~/Code/STSA-Ship/specs/crawl/crawl-<race>.txt` — six flights per design for one race.
- `records/crawl-all.txt` — the whole campaign.
- `~/Code/STSA-Ship/specs/layouts/crawl-*.layout` — generated layouts, one per design.
- `records/crawl-ledger.md` — the ledger above, rewritten by `--score`.
- `stardrives/stardriveN/game/Mods/Star Trek/ShipDesigns/Crawl/` — installed
  copies; `combat-data/duel-*.json` holds the raw flights.
