# Ships

This folder holds **final product ship packs** — the shippable design sets.

- `*.design` files sitting directly here are the current (grandfathered) pack:
  the 100 tracked flat LLM-authored designs (plus 70 in `packs/` and 99 in
  `crawl/designs/` — 269 on disk 2026-12-11).
- New finished sets go in a named subfolder: `ships/<pack-name>/` (e.g. a fleet
  set for one mod/era). Copy a pack into a mod's `ShipDesigns` to ship it.
- **Do not put evolution intermediates here.** The b1/b2/b3/b4 knob runs,
  screening sweeps, and variant-letter iterations (p/q/r/w/...) are run output,
  not products. They stay in `combat-data/` (logs) until one design is
  *selected* as final — then only that one file is copied into a pack.
- The game's load path is `game/Content/ShipDesigns/Prototypes/` (a working
  copy). That is where a design is flown from; it is not the canonical home.

See `../PLACEMENT.md` for the full rule.

## Per-race lines (2026-12-10)

| pack | contents |
|---|---|
| `packs/cordrazine-line/` | 6 — Ving/Litving/Metving/Storving/Dodaving/Mordaving |
| `packs/kulrathi-line/` | 6 — Fang/Razor/Talon/Mauler/Ravager/Yamamoto |
| `packs/vulfen-line/` | 6 — Type I/III/VII/X/XIII/XIX |
| `packs/draylok-line/` | 6 — Wisp/Crescent/Scythe/BirdofPrey/Warbird/Sentinel |
| `packs/opteris-line/` | 6 — Drone/Worker/Soldier/Chitin/Hiver/Queen |
| `packs/pollops-line/` | 6 — Thorn/Thicket/Fern/Chrysalis/CorpseFlower/Entangler |
| `packs/ralyeh-line/` | 6 — Inquisitor/Missionary/Zion/Acolyte/Sceptre/Godcaller |
| `packs/remnant-line/` | 6 — XenoFighter/XenoGunship/AncientFrigate/XenoCruiser/XenoHeavyCruiser/Behemoth |
| `packs/draugar-line/` | 2 — DraugFighter/DraugFighterAdvanced (race has no larger combat hull) |
| `packs/corsair-line/` | 2 — HeavyFrigate/CorsairFlagShip (race has no fighter/battleship hull) |
| `packs/terran-line/` | 4 — Hunter/HeavyGunboat/LightCarrier/Dreadnought (supplements the existing Terran corpus) |

Each pack: `*.design` + pile `*.spec.json` + README table. Built via `scripts/tools/mkdesign.py` with per-hull scaled piles; Gate 1 (completion ≥75, weapons ≥1, no Critical) passes 56/56. The Terran fighter (`LLM Wasp Duo`) and Kestrel carrier line remain the measured champions — these race lines are validated starters, not yet ablation-tuned.
