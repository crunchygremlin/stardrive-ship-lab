# Star Trek: Shattered Alliance - notes

mod: Star Trek: Shattered Alliance
kind: notes
id: -
scope: loading, dataset caveats, dead content, gaps

Data only; the method is `../../../SKILL.md`.

## Loading

Two checks, both in the executable:

- **`UseVanillaShips` decides what loads.** `False` reads only `Mods/Star Trek/ShipDesigns`; the 1,801
  vanilla designs in the pristine tree are then absent, not merely unbuildable. `True` reads vanilla
  first and lets the mod's files override by name.
- **`ModName` decides what may spawn** (`GlobalStats.IsShipValidForCurrentMod`). No mod active: an
  empty `ModName` only. Mod active with vanilla ships: empty or the mod's exact name. Mod active
  without them: **only the exact mod name**. Refusal reads `Failed to find ship template`.

A design written for this mod therefore cannot be flown from a modless tree. Blank `ModName=` on the
test copy, never in `designs/`; `Name=` must still equal the file name.

STSA designs carry `ModName=Star Trek`. All 647 `.design` files under
`/mnt/fire/StarDrive/game/Content/ShipDesigns` carry no `ModName` at all.

## Dataset caveats

- **`<RootNode>0</RootNode>` is not a root node.** `IsRootNode` is `RootNode != 0`; reading the
  element's presence frees 8 mod techs and puts 56 nodes at reach 0. `era-scan.py` does this;
  `tech-line.py` and `tech-walk.py` do not, so quote their ladder.
- **`UnlockedMod/Type` is the race gate.** `era-scan.py` prices a module by the cheapest tech listing
  it, whoever's `<Type>` is on the entry; for a design only empty, `ALL` or the race's own `ShipType`
  counts.
- **Module role flags are the yard filter.** A `StationModule`/`PlatformModule` battery has every ship
  role false; the in-game builder will not offer it.
- **The install's Content is not vanilla.** The patcher copied 544 files into `game/Content/`; a tool
  run against the install double-counts the mod. Use the pristine tree as the base.
- **319 scanned techs are not the runtime tree.** `UseVanillaTechs: false` is ignored by the merge, so
  7 vanilla leftovers (`advamplifier`, `armoredshield`, `crystalarmor`, `energyshielding`,
  `fighter shields`, `heavyshields`, `integrated systems`) are counted. The real tree is 312.
- **Folder is not race.** Attribution uses `Style` first and falls back to the folder; the game does
  not gate major empires on style. Cardassia's `StartingScout` is `Style=Terran`, so it surveys as
  Human.
- **Two races share `ShipType` `Corsair`** (Corsairs and Orion Syndicate), so `Style=Corsair` is
  ambiguous; the scan is first-match-wins. Do not read Orion's count as authoritative.
- **Duplicate design names silently delete a twin** (`RemoveDuplicateShipDesigns`); several Klingon
  designs exist in both the race folder and the root.
- **Pages caches for 600 s.** Verify a deploy by md5-comparing `docs/*.html` against the bytes at
  `https://crunchygremlin.github.io/STSA-Ship/?cb=$(date +%s)`.

## Dead content

Nine modules no tech in this content root unlocks. A design mounting one is unbuildable for every
race; fixing one is a tech-file job.

| module | designs mounting it |
|---|---:|
| `Raider Bay` | 15 |
| `MeteorPart` | 7 |
| `Pirate Inhibitor` | 6 |
| `PirateAssaultBay` | 6 |
| `CombatEngine_2x2` | 5 |
| `SalvageCargo1x1`, `SalvageCargo2x2` | 1 |
| `TEST_ModuleAmplifier`, `TEST_ModuleShield` | 1 |

33 hulls have no unlocking tech and are unreachable in play. 125 designs are broken (104 unbuildable
for their own race, 21 over their hull's cells); 164 sit on another race's hull.

## Missing

- **C2 stops at E3** (13,000) while every other cluster reaches 21,000; 25 of its 29 designs are broken.
  Content policy first: which modules a pirate faction may mount once the `Pirate*` and Ancient modules
  are removed.
- **Auxiliaries are almost all vanilla.** Only 9 construction and 21 colony designs exist mod-wide;
  most races rely on the vanilla `Colony Ship`, `Terran Constructor`, `Human Troop`.
- **Bombers and scouts are thin**: 19 bomber and 28 scout designs across 21 races; 6 clusters have no
  bomber.
- **Draugar has no hull at any rung** (three fighters on low techs, one flagship at `Titans`), and
  Remnant is the bench, not a line.
- **No STSA packer.** `mkdesign.py` is hardcoded to the vanilla tree and has no STSA module footprints;
  the race pass uses `tools/shiplayout.py` and `tools/race-fill.py`.
- **Roles absent per cluster** are listed in each cluster file; mod-wide none are absent.
