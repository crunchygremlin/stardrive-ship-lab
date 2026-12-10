# The field, as a boxing record

Every decided flight in this harness is a kill: `winner` is only ever the survivor,
the string `draw` when both hulls died, or `none` when the bell rang. So there are no
official points decisions — a ship that out-damages but does not kill scores nothing.
The bell flights still carry `dealt`/`taken`, so they are shown here as **P**, an
unofficial decision on damage, and kept out of **W**.

**The seat decides most duels.** The second-listed ship won 441 of 716 decided flights here (62%), and the first-listed ship only 275. Every pair is flown both ways, so each design gets the same number of flights in each seat and the totals across designs stay fair — but one flight per pair says more about the seat than about the ship. The verification
round below is worse, not better. The **rating** column is the first number in this
file that is not paying for the seat: the fit carries the seat as a term and reports
what is left of each design.

## What has been flown

- This chart: `arena-20261128-005837.json` (tag `b4`) — 870 flights, 30 designs, every ordered pair once, 58 flights per design, 60 s cap, spawns 200,000 apart.
- Earlier rounds still on disk: 13 arena runs, 3,838 flights (includes re-runs and the superseded first authored set).
- Evolution: 30 names descend from 6 authored roots through 26 proposed children, 24 of them kept; the chart shows each name's distance from its root as **evo**, and `python3 tools/path.py N` prints the steps behind chart row N.
- Verification: `arena-20261128-005918.json` (tag `b5-final`) — 70 flights, b3c6 against 7 designs, five flights per side (b2c0, b3c0, b3c1, b3c2, b3c3, b3c4, b4c1); the second-listed ship won 37 of 45 decided flights.
- Dropped by the shipyard, before flying: 2 children — `b1c4` (completion under 75% - the shipyard will not judge it); `b4c0` (completion under 75% - the shipyard will not judge it).
- Dropped on their record: 4 authored designs flew one round and were not carried forward (table below, with the reason each one stopped).
- Who they were facing: 15 missile 18k, 8 kinetic HvyGB, 4 gunboat kinetic, 3 gunboat shielded.
- 30 names, 20 distinct hull-and-loadout combinations: the rest are the same ship built twice by different operators. Every one of the 30 is the **same game role**, so role cannot separate them — the signature (hull + stance + pile) is what does.

## The chart

870 flights: 716 KO wins, 13 decided on damage at the bell, 282 double KOs, 0 bells with nothing between them, 998 hulls destroyed. Ordered by rating, not by wins — order by wins and the design that drew the easiest schedule goes top.

| # | design | evo | hull | stance | sig | flights | W-P-D-L-PL | W att/def | kills | deaths | KO% | prod | research | rating | bred |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | b3c6 | 3 | HvyGB | SR | 28d971 | 58 | 42-0-10-6-0 | 18/24 | 52 | 16 | 72% | 726 | 2,410 | +496 ±67 | 1 |
| 2 | b2c0 | 2 | HvyGB | SR | 3382e4 | 58 | 40-3-7-8-0 | 17/26 | 47 | 15 | 69% | 729 | 2,410 | +463 ±68 | 3 |
| 3 | b4c1 | 4 | HvyGB | SR | b8f342 | 58 | 41-0-9-8-0 | 16/25 | 50 | 17 | 71% | 722 | 2,410 | +458 ±65 | 0 |
| 4 | b3c1 | 2 | HvyGB | Art | 28d971 | 58 | 39-0-12-7-0 | 17/22 | 51 | 19 | 67% | 726 | 2,410 | +446 ±65 | 0 |
| 5 | b3c4 | 2 | HvyGB | SR | 3382e4 | 58 | 36-3-11-7-1 | 17/22 | 47 | 18 | 62% | 729 | 2,410 | +433 ±67 | 0 |
| 6 | b3c0 | 2 | HvyGB | Art | 06cf5e | 58 | 36-0-11-9-2 | 15/21 | 47 | 20 | 62% | 656 | 2,410 | +401 ±65 | 0 |
| 7 | b1c1 | 1 | HvyGB | SR | 0200b6 | 58 | 34-1-14-7-2 | 16/19 | 48 | 21 | 59% | 656 | 2,410 | +372 ±64 | 1 |
| 8 | b3c2 | 2 | HvyGB | SR | 3382e4 | 58 | 34-1-13-9-1 | 12/23 | 47 | 22 | 59% | 729 | 2,410 | +360 ±64 | 0 |
| 9 | b3c7 | 3 | HvyGB | SR | 3382e4 | 58 | 35-0-11-12-0 | 16/19 | 46 | 23 | 60% | 729 | 2,410 | +345 ±62 | 0 |
| 10 | b3c3 | 2 | HvyGB | SR | 442ff1 | 58 | 32-0-15-10-1 | 13/19 | 47 | 25 | 55% | 659 | 2,410 | +337 ±62 | 0 |
| 11 | b3c5 | 3 | HvyGB | SR | 3382e4 | 58 | 31-1-16-9-1 | 14/18 | 47 | 25 | 53% | 729 | 2,410 | +331 ±63 | 0 |
| 12 | b2c1 | 1 | HvyGB | SR | 0200b6 | 58 | 35-1-9-13-0 | 17/19 | 44 | 22 | 60% | 656 | 2,410 | +328 ±62 | 3 |
| 13 | b2c4 | 1 | HvyGB | Art | 442ff1 | 58 | 30-0-16-10-2 | 10/20 | 46 | 26 | 52% | 659 | 2,410 | +310 ±62 | 0 |
| 14 | b2c6 | 1 | HvyGB | Art | 442ff1 | 58 | 30-2-14-11-1 | 12/20 | 44 | 25 | 52% | 659 | 2,410 | +301 ±63 | 2 |
| 15 | b2c3 | 1 | HvyGB | SR | 0200b6 | 58 | 28-1-19-9-1 | 14/15 | 47 | 28 | 48% | 656 | 2,410 | +294 ±62 | 0 |
| 16 | b2c5 | 1 | HvyGB | Art | dd2150 | 58 | 22-0-9-27-0 | 10/12 | 31 | 36 | 38% | 312 | 810 | +52 ±61 | 0 |
| 17 | b1c5 | 1 | HvyGB | Art | dd2150 | 58 | 18-0-15-25-0 | 5/13 | 33 | 40 | 31% | 312 | 810 | +30 ±62 | 0 |
| 18 | H1 HvyGB brawl | 0 | HvyGB | SR | 276f55 | 58 | 19-0-10-29-0 | 7/12 | 29 | 39 | 33% | 294 | 810 | -3 ±63 | 5 |
| 19 | b1c6 | 1 | HvyGB | Art | dd2150 | 58 | 17-0-13-27-1 | 5/12 | 30 | 40 | 29% | 312 | 810 | -11 ±63 | 0 |
| 20 | H1 HvyGB kinetic artillery | 0 | HvyGB | Art | 80b9c6 | 58 | 17-0-5-36-0 | 6/11 | 22 | 41 | 29% | 294 | 810 | -110 ±66 | 6 |
| 21 | b2c7 | 1 | HvyGB | Art | 059f74 | 58 | 16-0-7-35-0 | 5/11 | 23 | 42 | 28% | 288 | 810 | -110 ±66 | 0 |
| 22 | b1c0 | 1 | HvyGB | SR | 33df3e | 58 | 14-0-10-34-0 | 3/11 | 24 | 44 | 24% | 315 | 810 | -122 ±66 | 0 |
| 23 | b2c2 | 1 | HvyGB | SR | 33df3e | 58 | 15-0-5-38-0 | 5/10 | 20 | 43 | 26% | 315 | 810 | -161 ±68 | 0 |
| 24 | H1 Gunboat shield brawl | 0 | Gunboat | SR | d6aba6 | 58 | 13-0-6-39-0 | 4/9 | 19 | 45 | 22% | 275 | 2,490 | -202 ±70 | 2 |
| 25 | b1c2 | 1 | Gunboat | SR | 8f2888 | 58 | 11-0-6-41-0 | 2/9 | 17 | 47 | 19% | 276 | 2,490 | -260 ±73 | 0 |
| 26 | b1c3 | 1 | Gunboat | SR | 897a90 | 58 | 12-0-4-42-0 | 3/9 | 16 | 46 | 21% | 280 | 2,490 | -260 ±73 | 0 |
| 27 | H1 Gunboat brawl | 0 | Gunboat | SR | 90db94 | 58 | 11-0-2-45-0 | 3/8 | 13 | 47 | 19% | 211 | 1,490 | -325 ±78 | 1 |
| 28 | b1c7 | 1 | Gunboat | SR | 95a681 | 58 | 6-0-3-49-0 | 2/4 | 9 | 52 | 10% | 231 | 1,490 | -516 ±98 | 0 |
| 29 | H1 Gunboat fast artillery | 0 | Gunboat | Art | 29802f | 58 | 1-0-0-57-0 | 0/1 | 1 | 57 | 2% | 163 | 1,490 | -1839 ±186 | 0 |
| 30 | H1 Gunboat kinetic artillery | 0 | Gunboat | Art | a27a86 | 58 | 1-0-0-57-0 | 0/1 | 1 | 57 | 2% | 165 | 1,490 | -1839 ±186 | 0 |

## Same ship, many names

One row per signature, pooling every name that is the same hull, stance and pile. This
is the level at which a field can actually be compared: role is identical across the
whole chart, so the dimensions that separate these ships are **hull**, **stance** and
**signature**, and the role column is here to show it.

| signature | role | hull | stance | names | evo | flights | W-P-D-L-PL | prod | research | best rating | above/below | most faced |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **HvyGB SR 3382e4** | frigate | HvyGB | SR | b2c0, b3c2, b3c4, b3c5, b3c7 | 2-3 | 290 | 176-8-58-45-3 | 729 | 2,410 | +463 | 20/0 | HvyGB missile 50-45 |
| **HvyGB SR 0200b6** | frigate | HvyGB | SR | b1c1, b2c1, b2c3 | 1 | 174 | 97-3-42-29-3 | 656 | 2,410 | +372 | 15/0 | HvyGB missile 19-29 |
| **HvyGB Art 442ff1** | frigate | HvyGB | Art | b2c4, b2c6 | 1 | 116 | 60-2-30-21-3 | 659 | 2,410 | +310 | 15/4 | HvyGB missile 14-21 |
| **HvyGB Art dd2150** | frigate | HvyGB | Art | b1c5, b1c6, b2c5 | 1 | 174 | 57-0-37-79-1 | 312 | 810 | +52 | 11/15 | HvyGB missile 0-64 |
| **HvyGB SR 28d971** | frigate | HvyGB | SR | b3c6 | 3 | 58 | 42-0-10-6-0 | 726 | 2,410 | +496 | 23/0 | HvyGB missile 12-6 |
| **HvyGB SR b8f342** | frigate | HvyGB | SR | b4c1 | 4 | 58 | 41-0-9-8-0 | 722 | 2,410 | +458 | 19/0 | HvyGB missile 11-8 |
| **HvyGB Art 28d971** | frigate | HvyGB | Art | b3c1 | 2 | 58 | 39-0-12-7-0 | 726 | 2,410 | +446 | 18/0 | HvyGB missile 10-7 |
| **HvyGB Art 06cf5e** | frigate | HvyGB | Art | b3c0 | 2 | 58 | 36-0-11-9-2 | 656 | 2,410 | +401 | 15/0 | HvyGB missile 9-9 |
| **HvyGB SR 442ff1** | frigate | HvyGB | SR | b3c3 | 2 | 58 | 32-0-15-10-1 | 659 | 2,410 | +337 | 15/1 | HvyGB missile 10-10 |
| **HvyGB SR 33df3e** | frigate | HvyGB | SR | b1c0, b2c2 | 1 | 116 | 29-0-15-72-0 | 315 | 810 | -122 | 4/17 | HvyGB missile 0-49 |
| **HvyGB SR 276f55** | frigate | HvyGB | SR | H1 HvyGB brawl | 0 | 58 | 19-0-10-29-0 | 294 | 810 | -3 | 8/15 | HvyGB missile 0-23 |
| **HvyGB Art 80b9c6** | frigate | HvyGB | Art | H1 HvyGB kinetic artillery | 0 | 58 | 17-0-5-36-0 | 294 | 810 | -110 | 6/17 | HvyGB missile 0-28 |
| **HvyGB Art 059f74** | frigate | HvyGB | Art | b2c7 | 1 | 58 | 16-0-7-35-0 | 288 | 810 | -110 | 6/17 | HvyGB missile 0-26 |
| **Gunboat SR d6aba6** | frigate | Gunboat | SR | H1 Gunboat shield brawl | 0 | 58 | 13-0-6-39-0 | 275 | 2,490 | -202 | 3/19 | HvyGB missile 0-27 |
| **Gunboat SR 897a90** | frigate | Gunboat | SR | b1c3 | 1 | 58 | 12-0-4-42-0 | 280 | 2,490 | -260 | 3/21 | HvyGB missile 0-27 |
| **Gunboat SR 90db94** | frigate | Gunboat | SR | H1 Gunboat brawl | 0 | 58 | 11-0-2-45-0 | 211 | 1,490 | -325 | 3/23 | HvyGB missile 0-30 |
| **Gunboat SR 8f2888** | frigate | Gunboat | SR | b1c2 | 1 | 58 | 11-0-6-41-0 | 276 | 2,490 | -260 | 3/21 | HvyGB missile 0-24 |
| **Gunboat SR 95a681** | frigate | Gunboat | SR | b1c7 | 1 | 58 | 6-0-3-49-0 | 231 | 1,490 | -516 | 2/27 | HvyGB missile 0-30 |
| **Gunboat Art 29802f** | frigate | Gunboat | Art | H1 Gunboat fast artillery | 0 | 58 | 1-0-0-57-0 | 163 | 1,490 | -1839 | 0/28 | HvyGB missile 0-30 |
| **Gunboat Art a27a86** | frigate | Gunboat | Art | H1 Gunboat kinetic artillery | 0 | 58 | 1-0-0-57-0 | 165 | 1,490 | -1839 | 0/28 | HvyGB missile 0-30 |

`prod`, `research` and `best rating` come from the highest-rated name in the row;
`flights`, the record and `most faced` are the whole row. `above/below` is how many of
the other 29 names that best design is measurably above and below.

By hull, both seats pooled: Gunboat vs HvyGB: 14-289, both seats pooled.

**What the gunboats were fighting.** The four Gunboat signatures never chose their
opponents — the round file paired them with everything twice. Their `most faced` column
is the answer: they spent their flights on the class that was most plentiful, and every
one of those classes out-ranged or out-gunned them. That is the confound in one table:
a Gunboat win means "beat a missile ship" only if the column says missile.

## Family against family

Both seats pooled, so each cell is the wins of the row family against the column family.
The diagonal is the mirror: how many of those fights end with both hulls destroyed.

| family v family | missile 18k | kinetic HvyGB | gunboat shielded | gunboat kinetic |
|---|---|---|---|---|
| **missile 18k** | mirror: 63 double KOs, 135 decided | 190-0 | 78-0 | 120-0 |
| **kinetic HvyGB** | | mirror: 9 double KOs, 47 decided | 33-11 | 58-3 |
| **gunboat shielded** | | | mirror: 0 double KOs, 6 decided | 19-5 |
| **gunboat kinetic** | | | | mirror: 1 double KOs, 11 decided |

## Strength with the opponent taken out

Inside a full round-robin the schedules are identical, so a raw record is fair — about
this field. Every design flew the same 29 opponents, but 15 of the 30 names are
near-copies of one missile ship, so roughly half of every record is a mirror match:
ranking by wins is really ranking by "how did you do against the missile block". And it
does not travel — add or drop one class and every record moves. The **rating** column is
the number that travels, because it is fitted rather than counted. It fits

```
P(A beats B) = sigmoid(rating_A - rating_B + seat)
```

over all decided flights at once, with the seat as a fitted term, double KOs as half a
win each, and bells left out. Ratings are Elo points around the field mean, so a
+100 ship beats a 0 ship about 64% of the time.

- **b3c6 +496 ±67** leads, measurably above 23 of the other 29 names and below 0. It cannot be separated from the 6 names inside its error bar, so the top of this chart is a band, not a ranking — the fight for first is not settled by these flights.
- **The strongest era-1-legal ship is b2c5 +52 ±61**, 444 points under the champion and clearly above 11 names. That gap is the whole argument for spending the 1,020 unspent points: the legal ceiling is not the ceiling.
- **The floor is H1 Gunboat kinetic artillery -1839 ±186**: 2335 points below the champion: it wins past the point where a percentage means anything. That is not a weaker design, it is a different competition.

One measure is deliberately absent: wins above expectation. With a free strength per
design the fit is pinned so each design's actual score equals its expected score, so
that residual is identically zero and cannot rank anything. Separability — the ± and
the above/below counts in the table above — is the honest version of the same question.


## The standardized test

The fix for "everything fought something different" is not more flights, it is a fixed
opponent list. Three rules, and the file carries what they need:

1. **Anchors.** `evolution/gauntlet.json` holds 5 frozen designs spanning the whole range — 
   b3c6 (726 prod / 2410 res), H1 Gunboat shield brawl (275 prod / 2490 res), b2c5 (312 prod / 810 res), H1 Gunboat brawl (211 prod / 1490 res), H1 Gunboat fast artillery (163 prod / 1490 res).
2. **Same test every time.** A new design flies **3 flights per side** against each
   anchor — both seats, same 60 s cap, same 200,000 spacing — and its rating is solved with the anchor
   strengths pinned to the numbers in `gauntlet.json`. No new design flies another new
   design inside the standard test: that is exploration, and it breaks the scale.
3. **Two tiers.** An anchor with `era1: true` is inside the 1,830-point band; the rest
   are over it. Never average across tiers — the missile class is 580 points over era 1
   and beats everything legal, so a mixed score is a legality score, not a design score.

The round-robin still has a job: it is how anchors get their ratings in the first place,
and how a new class of ship gets discovered. But its win counts are not results — they
are the raw material for a rating, and only the rating is comparable.

## Reading it

- `b3c1` — the generation-3 round proposed eight children (`c0`..`c7`); this is the second
  of them. `b3` is not a ship type: it is the third time the breeder looked at the field
  and asked each parent "why did you lose?" `c` is the child index in that round, not a
  version of a ship. Its parent is in `ledger.json`; `b3c1` came from `b2c6` by trading
  four armour plates for one more `ArmoredMissile`.
- **evo** is the number of bred steps between this design and the hand-authored design it
  descends from. `0` means authored, `4` means four operators were applied to it. It is
  not a quality score: a long path can be four bad guesses in a row.
- **sig** is the signature id — the hull and the exact module pile, hashed. Two names with
  the same `sig` are the same ship; `Same ship, many names` pools them.
- **bred** is how many surviving children this design produced. `0` is a leaf: nothing
  was ever bred from it, so its line ends here even though it still flies.
- **rating** is strength with the seat removed, ± its standard error. Anything inside
  one standard error of another design is not measurably different, which is why the
  summary table counts how many names each one is clearly above and clearly below.
- **W** KO win, **P** won on damage at the bell (unofficial), **D** double KO,
  **L** KO loss, **PL** lost on damage at the bell. The five sum to the flight count.
- **W att/def** splits those wins by the seat the design flew in: a seat-neutral design
  splits its wins evenly, and a wide split means the record is reporting the spawn.
- **kills** enemy hulls destroyed; a double KO counts as one kill and one death each.
- **KO%** is KO wins over flights: how often this design ends a fight with a kill rather
  than surviving to the bell. The closest thing here to a boxing finish rate.
- The list is not "the best that could be achieved per signature". It is the field after
  four generations, and it is full of duplicates: the missile line is 15 of the 30 names,
  and inside it the fights are a coin flip or a mutual kill.

## Verification

`b3c6` against the designs that beat or drew with it, five flights each side.

| design | W-P-D-L-PL | W att-seat/def-seat | flights | kills | deaths |
|---|---|---|---|---|---|
| b2c0 | 4-0-1-5-0 | 1/3 | 10 | 5 | 6 |
| b3c0 | 5-0-3-2-0 | 1/4 | 10 | 8 | 5 |
| b3c1 | 3-0-3-4-0 | 1/2 | 10 | 6 | 7 |
| b3c2 | 1-1-3-5-0 | 1/1 | 10 | 4 | 8 |
| b3c3 | 2-0-7-1-0 | 0/2 | 10 | 9 | 8 |
| b3c4 | 3-1-2-4-0 | 1/3 | 10 | 5 | 6 |
| b3c6 | 22-0-23-23-2 | 4/18 | 70 | 45 | 46 |
| b4c1 | 5-0-4-1-0 | 1/4 | 10 | 9 | 5 |

## Flown and dropped

Every design that flew and is not in this field, with the reason its flying stopped.

| design | round | W-P-D-L-PL | flights | kills | deaths | why it stopped |
|---|---|---|---|---|---|---|
| H1 Gunboat artillery | arena-20261128-004127.json | 0-3-0-6-6 | 18 | 0 | 6 | one round only: never picked as a parent |
| H1 Gunboat attack runs | arena-20261128-004127.json | 0-1-0-14-2 | 18 | 0 | 14 | one round only: never picked as a parent |
| H1 HvyGB artillery | arena-20261128-004127.json | 2-1-0-12-3 | 18 | 2 | 12 | one round only: never picked as a parent |
| H1 HvyGB attack runs | arena-20261128-004127.json | 1-2-0-13-1 | 18 | 1 | 13 | one round only: never picked as a parent |

## Two ideas saved

**1. Spend the unspent era-1 points on the cheap kinetic hull.** `H1 HvyGB brawl` and
`H1 HvyGB kinetic artillery` cost 810 research of the era-1 band's 1,830 and 294
production. They take 19 and 17 of 58 flights, beat the other legal families, and are
190-0 down against the missile family — so what they buy is the best of the legal
ships, not a counter to the winner. That leaves 1,020 research points and 94 hull cells
never used on the only line that is both legal and cheap: shields, a second engine, more
turrets, a second weapon type. Test: two or three children inside 1,830, flown against
the gauntlet at three flights per side.

**2. Price the missile concept with fleets, not duels.** 726 production buys 2.5 kinetic
ships. The duel arena cannot see that by construction, so "the most expensive ship that
wins 1v1" is all it can select for — and with the seat worth more than the design, even
that is measured through a distorting lens. Test: one round with two or three hulls per
side — two kinetic against one missile, three against two — recording production per
side and the seat of every hull.

## What this chart cannot say

- **Era legality.** The harness no longer gates on research (`BANDS` is the full tree), so
  nothing stopped the field walking to 2,410 points. Against the documented era-1 band of
  1,830 that is 580 over, and the whole winning family is illegal there.
- **Fleet cost.** One hull per side. Production efficiency is invisible to it.
- **Design strength from one flight.** With the seat deciding 62% of decided duels, a single flight per pair cannot
  separate two ships. Only the pooled two-seat record, or the rating, means anything.
- **An opponent-free number.** The rating removes schedule *difficulty*, not schedule
  *composition*: a design that has only ever met one class has a rating for one class.

_Generated by `tools/field.py arena-20261128-005837.json` — regenerate, do not hand-edit._
