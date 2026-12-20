# Pack: FB line (finals)

> The designs are in `content/vanilla/human/{kinetic,beam,carrier,ordnance}/designs/ships/` and the Opteris `Worker` hulls in `content/vanilla/opteris/{ordnance,beam}/designs/ships/` (moved 2026-12-20; see `ships/README.md`). This folder keeps the README.

The current fleet line, promoted to a shippable pack. Canonical copies here in
the ship-lab; the game loads working copies from
`game/Content/ShipDesigns/Prototypes/`.

## In the pack (14 finals)

| file | role |
|---|---|
| `FB B1p Flagship.design` | flagship (tracked in fire too) |
| `FB B2p Battery.design` | battery (tracked in fire too) |
| `FB B3w Screen.design` | screen (tracked in fire too) |
| `FB B6 Escort.design` | escort |
| `FB CV LongRange.design` | carrier |
| `FB G1 Generalist.design` … `FB G4 Generalist.design` | generalist guns |
| `FB Polaron Fighter.design`, `FB Rocket Fighter.design` | fighters |
| `FB Worker LRM.design`, `FB Worker Polaron.design` | worker hulls |
| `FB Worker MicroTorpedo Mk2.design` | worker, edge-O Crystal (M61) |

## NOT in the pack (knob intermediates, stay in `combat-data/` run output)

Every other `FB*` variant in `Prototypes/` is a measurement intermediate and
stays out — the pile is the evidence, not the product:

- B1/B2/B3/B4 variant letters: `B1, B1pK, B1pR, B1q, B1r`, `B2, B2q, B2qK,
  B2qR, B2s, B2sK, B2t`, `B3, B3p, B3q, B3v, B3vK, B3vR, B3x, B3y`,
  `B4, B4a, B4b, B4c, B4p, B4pK, B4pR, B4q, B4r, B4s, B4s Support, B4t, B4u,
  B4v, B4w Support` (34 files)
- `FB Worker MicroTorpedo.design` (pre-Crystal Mk1 — superseded by Mk2)

To promote an intermediate later: copy that one file in here and add it to the
table above. Never import a pile.
