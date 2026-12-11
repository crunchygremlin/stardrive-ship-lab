# Star Trek: Shattered Alliance - tech strategies

mod: Star Trek: Shattered Alliance
kind: tech-strategies
id: -
scope: whole mod

Data only; the method is `../../../SKILL.md`. Sources (in `records/`, migrated 2026-12-10 from `~/Code/STSA-Ship`): `records/tech-crawl.md`
(17 races, 99 designs, 594 flights), `records/crawl-ledger.md` (82 transitions),
`records/race-lines.md` (18 races, 52 designs, 256 flights), `records/cluster-board.md`
(2,099 designs, era census), `scripts/stsa/line-groups.py` (research groups), `ladder.md` (race dials).

STSA spends research differently from vanilla in one decisive way: **the hulls are almost free and
the modules are the tree**. A plan written from hull rungs is a plan for a different game.

## ST1 - the hulls are cheap; the module signature is the cost

> Dated: crawl numbers below are 0014. 0017 rebalances 513 modules (Cost/HP) and reorganises the
> tree (368 runtime techs, 13 clusters, 8 eras); re-fly before quoting as current.

- Every researchable hull unlocks inside E1: **304 of 318** unlocked hulls are E1 by unlock tech
  (cluster-board). What a design pays for is its modules' closures, not its chassis.
- So "the next hull" is a small purchase and "the next weapon tier" is the large one. A line plan
  that quotes hull rungs without the module bills is quoting the cheap column.

## ST2 - era is the deepest node in the bill, not the hull's price

- A design's era is the band of the most expensive node on its bill: **E4 = a 16,000-19,999 node**,
  not a 16,000-point hull (cluster-board, `era-scan.py` reach costs).
- Consequence: two designs on the same hull can be two eras apart, and a refit that adds the
  signature weapon is the era step. Price every rung by its deepest node.

## ST3 - E4 is a signature-weapon tier, and it is empty

- E4 holds **18 buildable designs mod-wide**; Klingon, Cardassia, Dominion and vulcan have none.
- The tier exists as weapons, at a narrow set of reaches: 12,340 / 14,400 / 15,200 / 16,350 /
  **18,200** / 20,900 / 21,700 / 22,600+. The 18,200 tier is the race signature torpedoes
  (`Fed_Photonstorm`, `Klingon_cloaked_torpedo`, `cardassian_prototype_torpedo`,
  `dom_torpedo_BARAGE`, `vul_torpedo_BARAGE`, `gravametric_torpedo_mk3`, `singlarity_torpedo`).
- **Most of that tier is mounted by zero designs.** `Klingon_cloaked_torpedo` (2x6, 1,000 ordnance)
  is the worked example: the step the Klingon line is missing is already in the tree.
- The E4 research plan is therefore "buy the race's 18,200 torpedo", not "buy a bigger hull".

## ST4 - branch by module cluster, never by race

- The scan clusters on the module UIDs a race's designs mount (Jaccard >= 0.5): **13 clusters** in
  0017 (was 11 in 0014).
  C1 (0017) serves three races (Cordrazine, Human, Vulfen), so
  one design in C1 covers three races' gap. 0014's C1 eight-race membership (Draylok, Kulrathi,
  Opteris, Pollops, Ralyeh since removed) is superseded.
- C2 (Corsairs, Draugar) stops at E3 and 25 of its 29 designs are broken, C7 (Orion) 9 of 17: those
  are **content-policy** problems (which modules a pirate faction may mount), not design problems.
  Do not spend a build on a cluster whose catalogue is the defect.

## ST5 - a rung is a hull that grows the race's maximum; same-reach hulls are branches

- The crawl's rule: a rung is a hull that raises the race's maximum affordable combat hull. Smaller
  hulls at the same reach are **branches**, not rungs, and are not flown. 114 planned steps became
  **99 designs** once identical top fits were dropped.
- Corsairs and Orion reach one hull only (`Corsair/HeavyFrigate`, 480), so they have two rungs each
  and stop; that is a content limit, not a research plan.

## ST6 - 35% guns, then a defence floor; the failures are fit failures

- The crawl build gives guns **35% of the hull's cells** (up to 120 mounts) and spends the rest on
  plate/shield, one command, one engine and plants. Stance is `Artillery` when the gun reaches
  9,000, otherwise `ShortRange`.
- **14 of 82 transitions failed with `taken/hp` up**, all at the small-to-mid jumps (380-1,380),
  because the new hull's extra cells went to guns rather than plates, PD or shields. The fix is a
  defence floor before extra mounts - a fit rule, not a tree rule.
- The 7 top-rung failures are the opposite: `dealt` falls because the bench dies before the window
  ends (hp 98-100), so it is a saturation artifact and time-to-kill is the missing measure.

## ST7 - rank guns by dps per cell times range weight, not by the brief's dps

- The crawl ranks by the compiler's **module dps per cell x min(range, 9000)/9000**, skips guns under
  90 degrees of arc, and falls through to the next candidate when a gun will not fit.
- The brief's `dps` is per **salvo** for some families - plasma prices at 700 a cell and lands 140 -
  so the brief cannot rank a gun. This is the STSA version of vanilla T2: buy the band, measure the
  dps in the compiler's units.

## ST8 - the race dial prices the same node differently

- Cost/hp traits: StarFleet **+25% build / +45% module hp**, Cardassia **-25% / -25%**, FreeBorg
  **-30% / +20%**, Klingon/Dominion **-20% / +20%**, Vulfen **-20% / -20%**, the rest 0/0.
- Plate is per people (0017): StarFleet `Fed_` 3,045 hp, vulcan `Vul_` 3,000, generic 2,000,
  Species8472 `S8472_` 3,000 (new), Cardassia
  `Car_` **756**. The same `ArmorTheory` 210 is a wall on a Vulcan hull and a placeholder on a
  Cardassian one.
- A research plan is per race at the point of value, even when the node is shared.

## ST9 - research groups are the ladder; only the marginal is paid

- `scripts/stsa/line-groups.py` prices each design by its **module-only** closure, hull separate, and prints
  the marginals: `new mod` / `new hull` are the nodes no earlier group bought, plus a `dead` column
  for nodes no later design mounts. Labels are permanent (`G0`, `G10b`, ...).
- Cutting rule: a step is cuttable only where no later design mounts the node. Otherwise the buy
  moves forward and raises the next group's marginal - the one thing a line report must not do.
- Off-path allowance per rung: about that rung's own bill; essential roles (bomber, carrier, troop,
  station) scheduled late, because a role-opening rung is the largest detour a line can take.

## ST10 - range buys survival, not damage, and the window caps it

- `LLM-Taurik Lance mk2`: 25 x `MissileLauncher1x3` (13,000, 52.5 dps each = **1,312 dps**), rung
  510, build 804, 100 % fill. It ends at 69.7 % vs the Ancient Frigate where the cannon mk1 ends
  40.1 % - and its exchange is **0.21x**. 1,312 dps against 443,743 hp is **338 s** of fire and the
  cap is 90 s (race-lines).
- So a long, low-dps gun is a survival purchase: it wins the health bar and loses the exchange. Buy
  it for a hull that cannot close, not for a damage rung, and measure kill time, not dealt.

## ST11 - what is not on the tree cannot be bought

- **Civil roles stop at E1**: bomber 10 of 12, scout 27 (all E1), supply 19, construction 9, colony
  21, troop 17. A civil line above E1 is new content, not a refit.
- **Remnant is event content**: all 22 designs mount `Ancient*`/`Remnant*` modules from
  `Technology/Secret/`, which never appear on the research tree. Do not plan or "fix" a Remnant
  line; it is the bench (crawl: `Support Drone`, `Medium Ancient Bomber`, `Ancient Frigate`).

## How the lines use these

| line | tech strategies it relies on |
|---|---|
| a race's combat ladder | ST1, ST2, ST4, ST5, ST6, ST7 |
| filling E4 | ST3 (signature torpedo), ST2, ST8 |
| refits inside a rung | ST6 (defence floor), ST7 (gun rank), ST10 (range vs window) |
| reporting the research bill | ST9 (groups, marginals, dead ends) |
| civil content | ST11 (new content above E1) |

## What the logs do not have

- **No time-to-kill.** The arena records the 60 s window, not the death, which is why the top rungs'
  `dealt` cannot be scored. Every ST6 and ST10 claim about finishing is bounded by this.
- **No controlled research ladder** like vanilla's `techline.py`: the crawl holds the hull rung and
  lets the modules move, so a rung's gain is the hull and the tier together, not the tier alone.
- **Race-dial effects are quoted, not ablated.** The trait table is content; no flight isolates a
  trait from the fit.
- **E4 has never been flown** - 18 designs exist and none is in the crawl (the crawl went to each
  race's max module reach, which in practice skipped the 18,200 tier).
