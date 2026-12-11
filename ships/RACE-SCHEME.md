# Per-race design scheme — vanilla traits → ship builds

kind: scheme
topic: race-doctrine
scope: vanilla races (`game/Content/Races/*.xml` + `RacialTraits/RacialTraits.xml` + stock empire designs)
source: read 2026-12-10 from vanilla content; build laws from `skill/SKILL.md` §3-§9, `references/meta/knobs.md`, `references/meta/evidence.md`.

## How to use this file

A race's XML gives three different things, and only the first changes a `.design`:

1. **Ship-affecting trait modifiers** (`RacialTraits.xml`) — the only ones a design must respect:
   `ModHpModifier` (module HP), `TargetingModifier` (accuracy), `DodgeMod` (evasion),
   `RepairMod` + `Cybernetic` (self-repair), `ShipCostMod` (hull cost), `GroundCombatModifier`
   (troop/assault strength), `PassengerBonus` (troop capacity).
2. **Stock empire designs** (`ShipDesigns/<Race>/`) — the flavour the AI already fits.
   Copy the *signature weapons/stance* from these; they are what players expect the race to fly.
3. **Personality / economic weights** — AI behaviour and economy only (Aggressive, Pacifist,
   Technologists/Industrialists/Expansionists, taxes, research, diplomacy). These do **not**
   change any module choice in a `.design`; they only say how the race is *played*.

Build laws that override flavour (measured, `evidence.md`): store before flow before guns
(knob 3/4, M23); a 3rd gun on a small store burst-starves (Fang Ion/Tri, §9.2); the magazine is
the clock on big ships (M20); Broadside desires 0.9× **average** range, so a mixed gun+missile
battery stands off near 11 km and stalls there (§5). Where a trait and a law conflict, the law
wins in flight — the trait is a tendency, not an excuse for a ship that cannot fire.

## The scheme

| Race | Ship-affecting traits (from XML) | Stock signature | Doctrine (applicable scheme) | Stance by tier |
|---|---|---|---|---|
| **Terran / Human** | Militaristic, Industrious (+25% production), Astronomers. No ship-stat modifier. | HVVulcan / AdvancedKinetic / MagneticTurrets; Rocket Scout (`RocketLauncher` x3) | **Balanced kinetic generalist.** The baseline everyone else is tuned against. Guns up the kinetic ladder (railgun-class), deep ordnance, carrier wing work. Spend the production edge on numbers: more hulls, standard fits. | Fighter `AttackRuns`; small `ShortRange`; big `BroadsideRight`/`Artillery` |
| **Kulrathi** | Savage (+30% ground combat), Skilled Engineers (+20% module HP), Naval Tradition (−20% ship cost), Militaristic | Fang Strafer = 2× HVVulcan; salvage = missiles/LRM | **Cheap, tough, close.** The +20% module HP and −20% cost say: build *more slightly-tougher ships*, brawl in the kinetic band, keep the magazine deep. Do not chase exotic guns — Kulrathi's edge is hulls-per-production. (Tuned proof: Fang/Razor CombatEngine uptime, Mauler gun-heavy; see `kulrathi-line/README.md`.) | Fighter `AttackRuns`; corvette/frigate `ShortRange`; big `BroadsideRight` |
| **Vulfen** | Pack, Militaristic, Haphazard Engineers (**−20% module HP**), Naval Tradition (−20% cost), Dumb (−10% research), Eagle Eyed (+20% targeting), Ponderous (−25% dodge) | Type I Vulcan = 2× HVVulcan; otherwise generic | **Many cheap, accurate, fragile ships.** −20% module HP + −20% dodge means *don't armour — outnumber and out-hit*: favour targeting/accuracy (knob: Eagle Eyed +20%), swarm numbers (Pack + cheap hulls), accept modules dying. Kinetic ballistics (accuracy pays), avoid beam-volley starvation. | Fighter `AttackRuns`; small `ShortRange`; big `BroadsideRight` |
| **Cordrazine** | Skilled Engineers (+20% module HP), Ponderous (−25% dodge), Efficient Metabolism (−15% consumption), Timid (−30% ground) | **PolaronTurret2x2/4x4 + DisruptorTurret** on the big salvage hulls; lasers low | **Heavy energy standoff.** Tough modules, slow, shoots Polaron/disruptor beams from range. Ponderous says *don't brawl* — stand off and let +HP soak. Respect M23 hard: Polaron is 1049 power/shot `store`-gated — big reactors/store or it never fires (the Shuttle fighter proved it). Deep store (CombatEngine/Fusion), fewer larger beams. | Fighter `AttackRuns` (kinetic — no Polaron on a fighter); big `Artillery`/`BroadsideRight` at beam range |
| **Draylok** | Smart (+20% research), Duplicitous/Corrupt (−tax). No ship-stat modifier. | Photon/Laser turrets + LaserCannon (energy) | **Energy gunline.** Research edge → climb the energy ladder (photon/laser turrets), keep range. No HP/dodge edge, so win on range + focus fire. Photon 3x3 class at cruiser/battleship, lasers for volume. | Small `ShortRange`; big `Artillery` (kite at max range) |
| **Opteris** | Cybernetic (**RepairMod +1** — self-repair), Blind (−20% targeting), Timid, Industrious, Militaristic | Drone Interceptor = **Beam1x2**; Fusion/Phasor + Laser turrets | **Self-repairing beam swarm.** Cybernetic repair = build *beam* ships that can disengage and heal; Blind (−20% targeting) is the tax — compensate with volume/proximity (beams at knife range, `AttackRuns`), not precision standoff. Cheap drone hulls, many of them. | Fighter/corvette `AttackRuns` (beams close); big `Artillery` only with volume |
| **Pollops** | Reflexes (**+25% dodge**), Efficient Metabolism, Timid, Lazy (−production) | **PolaronTurret2x2 + LRMmk1** on Corpse Flower; missiles on frigate; Disruptor on cruiser | **Fast, dodgy missile/beam skirmishers.** Dodge is the defence — spend cells on engines/store, *not* armour. Missiles (LRM) + Polaron beams, keep moving. Lazy = fewer, better ships; don't mass-produce. | Fighter `AttackRuns`; frigate `ShortRange` (missiles); big `Artillery` kite |
| **Ralyeh** | Spiritual, Skilled Engineers (+20% module HP), Gluttonous (+consumption), Astronomers, Prototype Flagship | Ralyeh Interceptor = **Beam1x2**; Magnetic/HV 3x3 kinetics up the ladder | **Beam-then-kinetic specialists.** Beam interceptor start, then kinetic 3x3 turrets (Magnetic/HV) as the signature. +HP modules soak while beams work. Gluttonous = watch power/ordnance depth — the magazine runs dry faster. | Fighter `AttackRuns` (beam); small `ShortRange`; big `BroadsideRight` (kinetic battery) |
| **Remnant** | *Faction, not a playable trait set.* `BaseShipLevel 3`, exotic module sets | EMP + Siphon + Tractor + Thalaron + DarkMatter + Polaron + QTCannon + Photons (Assimilator/Carrier/Torpedo Cruiser set) | **Exotic-drain guardians.** The killer is systems-denial (knob 11-14): Siphon strips shields, EMP shuts systems down, Tractor holds position. Build around the drain family on big hulls, energy beams for damage. Not a production race — overwhelming per-hull overmatch. On Xeno hulls, use Remnant-engine/beam flavour where it fits, keep the drain core. | Big `Artillery`; Assimilator-style `ShortRange` |
| **Corsairs** (pirate faction) | Pirate faction — no empire traits. Mk1/Mk2/Mk3 stock tiers | Slavers: Tractor + Siphon + EMP + lasers; fighters = rockets/ions/plasma | **Sublead raiders.** Hit-and-run: tractor/siphon/EMP capture kit on fast hulls, rocket/ion/plasma fighters. Raiders, not line battleships — speed + capture, `AttackRuns`. | `AttackRuns`/`ShortRange` |
| **Draugar** (pirate faction) | Pirate faction — no empire traits | Draug fighters = DarkMatter + rockets; flagships on borrowed hulls | **Fighter-only raiders** (same scheme — the race has fighter hulls only). DarkMatter-beam fighters, rockets for alpha. Numbers + speed. | `AttackRuns` |
| **Revoran** | *No `Races/Revoran.xml` in this build* (no hulls in catalog) | — | No scheme possible until hulls exist. | — |

## Cross-check against shipped packs (conflicts to fix when tuned)

- **`cordrazine-line` / `pollops-line` starters are generic kinetic/torpedo, not their Polaron
  signature.** Flavour says Cordrazine = Polaron/Disruptor beams, Pollops = Polaron+LRM.
  Both are currently vanilla starter piles (HVVulcan/Ion/torpedoes). **Next tuning step:**
  Cordrazine big hulls → Polaron/Disruptor with store to feed them (test on Dodaving/Mordaving
  first — Gate 1 `powerStore` vs per-shot is the gate); Pollops big hulls → Polaron+LRM with a
  CombatEngine/engine-heavy dodge fit. Do not put Polaron on fighters/corvettes (Shuttle proof:
  store 10–20 vs 1049/shot = never fires).
- **`remnant-line` starter is generic torpedo/gun.** Stock Remnant is EMP/Siphon/Tractor/drain +
  exotic beams. **Next step:** drain-family variant on XenoCruiser/Behemoth (Siphon + EMP core,
  beams for damage), measured as knobs 11/13 — note M22/M25 are still OPEN, so this is a probe,
  not a law.
- **`opteris-line` starter is generic kinetic.** Stock is Beam1x2 fighters + Fusion/Phasor turrets
  with self-repair. **Next step:** beam fit (Beam1x2/Fusion) on Drone/Worker, close-range
  `AttackRuns` to offset Blind targeting.
- **`draylok-line`/`ralyeh-line` starters are close** (energy/beam flavour exists on Ralyeh
  Interceptor stock; Draylok stock is photon/laser). Ralyeh tuned path = beam fighter +
  Magnetic/HV 3x3 kinetics up the ladder. Draylok = photon/laser energy ladder at `Artillery`.
- **Kulrathi and Terran are already consistent** (Kulrathi tuned in `kulrathi-line/`; Terran
  measured `fb-line` + Wasp/Kestrel corpus).

## What “applicable” means here

Each row gives a build you can actually construct with `mkdesign.py` and fly: signature weapons
(from stock designs), stance by tier (the proven stance law), power/store treatment (M23),
and the trait hook that justifies the cell spend (HP, targeting, dodge, repair, ground).
Rows marked *(probe)* have an OPEN evidence row (M22 siphon, M25 EMP, M26 tractor) — fly them
as one-knob cells, both seats, n≥3, before promoting. Nothing here overrides Gate 1 (no Critical)
or the §9.2 never-fire read.
