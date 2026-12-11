# STSA tech crawl - damage ledger

> Migrated 2026-12-10 from `~/Code/STSA-Ship` (deprecated; STSA = Star Trek: Shattered Alliance). Paths/numbers below may reference the original repo layout.

Fixed 60 s window, three Remnant opponents, both seats (6 flights per design).
`taken/hp` is the share of the hull lost in the window; a step passes when `dealt`
does not fall and `taken/hp` does not rise against the previous rung of the race.

## Cardassia

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 0 | LLM-Sabre Janissary r0 | 6 | 9932 | 85353 | 0.67 | 0.12 | 61 | base |
| 380 | LLM-Sabre Vasad r380 | 6 | 554983 | 419790 | 0.64 | 1.32 | 89 | ok |
| 1280 | LLM-Sabre Makur r1280 | 6 | 1587631 | 948912 | 0.69 | 1.67 | 81 | hp share up |
| 4780 | LLM-Sabre Loknar r4780 | 6 | 2811329 | 34839 | 0.01 | 80.69 | 100 | ok |
| 6600 | LLM-Sabre Kulinor r6600 | 6 | 2896975 | 44409 | 0.02 | 65.23 | 100 | hp share up |
| 11280 | LLM-Sabre Hutet r11280 | 6 | 3199072 | 47807 | 0.01 | 66.92 | 100 | ok |
| 14781 | LLM-Sabre Brinok r14781 | 6 | 3219825 | 33134 | 0.00 | 97.18 | 100 | ok |
| 23781 | LLM-Sabre Tonga r23781 | 6 | 3069107 | 33794 | 0.00 | 90.82 | 100 | ok |

## Cordrazine

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 100 | LLM-Ward Litving r100 | 6 | 4200 | 159524 | 0.48 | 0.03 | 68 | base |
| 480 | LLM-Ward Metving r480 | 6 | 124558 | 237337 | 0.44 | 0.52 | 72 | ok |
| 1380 | LLM-Ward Storving r1380 | 6 | 765154 | 571443 | 0.58 | 1.34 | 84 | hp share up |
| 4880 | LLM-Ward Dodaving r4880 | 6 | 1605940 | 613289 | 0.13 | 2.62 | 98 | ok |
| 11380 | LLM-Ward Mordaving r11380 | 6 | 2398850 | 585868 | 0.05 | 4.09 | 99 | ok |
| 23881 | LLM-Ward Tornaving r23881 | 6 | 1350304 | 634692 | 0.01 | 2.13 | 100 | dealt down |

## Corsairs

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 480 | LLM-Wake Corsair r480 | 6 | 365422 | 344385 | 0.36 | 1.06 | 81 | base |
| 28350 | LLM-Wake Corsair r28350 | 6 | 901606 | 554950 | 0.12 | 1.62 | 100 | ok |

## Dominion

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 0 | LLM-Chain Dominator r0 | 6 | 15628 | 113083 | 0.89 | 0.14 | 63 | base |
| 380 | LLM-Chain Chimera r380 | 6 | 297953 | 410571 | 0.75 | 0.73 | 65 | ok |
| 1280 | LLM-Chain Leviathan r1280 | 6 | 1098808 | 954582 | 0.51 | 1.15 | 86 | ok |
| 4780 | LLM-Chain Enslaver r4780 | 6 | 1857114 | 621165 | 0.13 | 2.99 | 97 | ok |
| 11280 | LLM-Chain Devastator r11280 | 6 | 1996294 | 537041 | 0.10 | 3.72 | 98 | ok |
| 23781 | LLM-Chain Reaper r23781 | 6 | 2370673 | 107301 | 0.01 | 22.09 | 100 | ok |

## Draylok

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 100 | LLM-Talon Crescent r100 | 6 | 7350 | 184991 | 0.40 | 0.04 | 63 | base |
| 480 | LLM-Talon Scythe r480 | 6 | 158077 | 170094 | 0.32 | 0.93 | 78 | ok |
| 1380 | LLM-Talon Bird of Prey r1380 | 6 | 1267766 | 786748 | 0.37 | 1.61 | 88 | hp share up |
| 4880 | LLM-Talon Warbird r4880 | 6 | 2227999 | 689471 | 0.04 | 3.23 | 98 | ok |
| 11380 | LLM-Talon Sentinel r11380 | 6 | 2528425 | 139956 | 0.00 | 18.07 | 100 | ok |
| 23881 | LLM-Talon Aferka r23881 | 6 | 1712718 | 297997 | 0.00 | 5.75 | 100 | dealt down |

## FreeBorg

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 100 | LLM-Node Scout r100 | 6 | 23700 | 295793 | 0.35 | 0.08 | 73 | base |
| 480 | LLM-Node Coffin r480 | 6 | 396331 | 436479 | 0.50 | 0.91 | 82 | hp share up |
| 1380 | LLM-Node Cylinder r1380 | 6 | 1937278 | 754033 | 0.24 | 2.57 | 92 | ok |
| 4880 | LLM-Node Sphere r4880 | 6 | 2355297 | 527517 | 0.03 | 4.46 | 99 | ok |
| 11380 | LLM-Node Pyramid r11380 | 6 | 2433005 | 110673 | 0.00 | 21.98 | 100 | ok |
| 14881 | LLM-Node TacticalPyramid r14881 | 6 | 2492159 | 147360 | 0.00 | 16.91 | 100 | ok |
| 23881 | LLM-Node Cube r23881 | 6 | 2452409 | 120638 | 0.00 | 20.33 | 100 | ok |

## Human

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 0 | LLM-Charger Hunter r0 | 6 | 14325 | 100702 | 0.55 | 0.14 | 79 | base |
| 380 | LLM-Charger HeavyGunboat r380 | 6 | 210672 | 348351 | 0.80 | 0.60 | 64 | hp share up |
| 1280 | LLM-Charger LightCarrier r1280 | 6 | 1404126 | 954448 | 0.64 | 1.47 | 84 | ok |
| 4780 | LLM-Charger Battleship r4780 | 6 | 2395948 | 535043 | 0.07 | 4.48 | 99 | ok |
| 11280 | LLM-Charger Dreadnought r11280 | 6 | 2660846 | 260839 | 0.02 | 10.20 | 100 | ok |
| 23781 | LLM-Charger Scarlet r23781 | 6 | 1726143 | 189351 | 0.00 | 9.12 | 100 | dealt down |

## Klingon

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 0 | LLM-Blade Brel r0 | 6 | 19290 | 169608 | 1.08 | 0.11 | 58 | base |
| 380 | LLM-Blade Riskadh r380 | 6 | 358376 | 613469 | 0.73 | 0.58 | 65 | ok |
| 1280 | LLM-Blade Vorcha r1280 | 6 | 2041316 | 1129074 | 0.31 | 1.81 | 86 | ok |
| 4780 | LLM-Blade Kron r4780 | 6 | 2060807 | 543344 | 0.06 | 3.79 | 97 | ok |
| 11280 | LLM-Blade Warblood r11280 | 6 | 2690557 | 445221 | 0.03 | 6.04 | 99 | ok |
| 14781 | LLM-Blade QehRal r14781 | 6 | 2602271 | 392801 | 0.04 | 6.62 | 98 | hp share up |
| 23781 | LLM-Blade NeghVar r23781 | 6 | 2541636 | 61278 | 0.00 | 41.48 | 100 | ok |

## Kulrathi

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 0 | LLM-Claw Razor r0 | 6 | 14601 | 74239 | 0.49 | 0.20 | 78 | base |
| 380 | LLM-Claw Claw r380 | 6 | 431360 | 557867 | 0.55 | 0.77 | 76 | hp share up |
| 1280 | LLM-Claw Mauler r1280 | 6 | 955879 | 668951 | 0.49 | 1.43 | 87 | ok |
| 4780 | LLM-Claw Ravager r4780 | 6 | 2321204 | 588462 | 0.08 | 3.94 | 99 | ok |
| 11280 | LLM-Claw Yamamoto r11280 | 6 | 2386125 | 380771 | 0.02 | 6.27 | 100 | ok |
| 14781 | LLM-Claw Yamamoto r14781 | 6 | 2567761 | 434558 | 0.01 | 5.91 | 99 | ok |
| 23781 | LLM-Claw Protector r23781 | 6 | 1354837 | 365897 | 0.01 | 3.70 | 100 | dealt down |

## Opteris

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 0 | LLM-Chitin Worker r0 | 6 | 10168 | 56996 | 0.26 | 0.18 | 86 | base |
| 380 | LLM-Chitin Soldier r380 | 6 | 268646 | 360533 | 0.64 | 0.75 | 75 | hp share up |
| 1280 | LLM-Chitin Chitin r1280 | 6 | 1112929 | 849375 | 0.39 | 1.31 | 90 | ok |
| 4780 | LLM-Chitin Hiver r4780 | 6 | 2421538 | 219978 | 0.02 | 11.01 | 100 | ok |
| 11280 | LLM-Chitin Queen r11280 | 6 | 2430268 | 103984 | 0.00 | 23.37 | 100 | ok |
| 23781 | LLM-Chitin Queen r23781 | 6 | 2324499 | 348504 | 0.00 | 6.67 | 100 | ok |

## Orion Syndicate

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 480 | LLM-Ledger Corsair r480 | 6 | 360548 | 309312 | 0.43 | 1.17 | 83 | base |
| 28350 | LLM-Ledger Corsair r28350 | 6 | 876617 | 584137 | 0.12 | 1.50 | 100 | ok |

## Pollops

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 100 | LLM-Bloom Thicket r100 | 6 | 2325 | 57967 | 0.18 | 0.04 | 84 | base |
| 480 | LLM-Bloom Fern r480 | 6 | 152525 | 162380 | 0.36 | 0.94 | 77 | hp share up |
| 1380 | LLM-Bloom Chrysalis r1380 | 6 | 915412 | 528548 | 0.46 | 1.73 | 90 | hp share up |
| 4880 | LLM-Bloom Corpse Flower r4880 | 6 | 2320004 | 428495 | 0.06 | 5.41 | 100 | ok |
| 11380 | LLM-Bloom Entangler r11380 | 6 | 2405925 | 616609 | 0.02 | 3.90 | 99 | ok |
| 23881 | LLM-Bloom Eldritch r23881 | 6 | 1377404 | 386573 | 0.00 | 3.56 | 100 | dealt down |

## Ralyeh

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 100 | LLM-Psalm Missionary r100 | 6 | 2300 | 67725 | 0.47 | 0.03 | 68 | base |
| 480 | LLM-Psalm Zion r480 | 6 | 73939 | 160129 | 0.58 | 0.46 | 73 | hp share up |
| 1380 | LLM-Psalm Acolyte r1380 | 6 | 659209 | 702109 | 0.49 | 0.94 | 86 | ok |
| 4880 | LLM-Psalm Sceptre r4880 | 6 | 2063835 | 404976 | 0.07 | 5.10 | 100 | ok |
| 11380 | LLM-Psalm Godcaller r11380 | 6 | 2560071 | 139836 | 0.01 | 18.31 | 100 | ok |
| 23881 | LLM-Psalm Pious r23881 | 6 | 1379172 | 484391 | 0.01 | 2.85 | 100 | dealt down; hp share up |

## Romulan

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 0 | LLM-Talon GallantWing r0 | 6 | 19820 | 159579 | 1.18 | 0.12 | 51 | base |
| 380 | LLM-Talon Veles r380 | 6 | 327496 | 415447 | 0.60 | 0.79 | 84 | ok |
| 1280 | LLM-Talon Griffin r1280 | 6 | 1499610 | 783322 | 0.40 | 1.91 | 86 | ok |
| 4780 | LLM-Talon Noraxan r4780 | 6 | 1859200 | 564128 | 0.11 | 3.30 | 98 | ok |
| 11280 | LLM-Talon Venator r11280 | 6 | 2422410 | 236972 | 0.01 | 10.22 | 100 | ok |
| 23781 | LLM-Talon DDeridex r23781 | 6 | 1340343 | 529407 | 0.02 | 2.53 | 99 | dealt down; hp share up |

## StarFleet

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 100 | LLM-Sabre Oberth r100 | 6 | 5502 | 225336 | 0.67 | 0.02 | 59 | base |
| 480 | LLM-Sabre Miranda r480 | 6 | 304577 | 285384 | 0.33 | 1.07 | 82 | ok |
| 1380 | LLM-Sabre Excelsior r1380 | 6 | 1572849 | 1027668 | 0.36 | 1.53 | 90 | hp share up |
| 4880 | LLM-Sabre Akira r4880 | 6 | 1679282 | 386770 | 0.06 | 4.34 | 99 | ok |
| 11380 | LLM-Sabre Sovereign r11380 | 6 | 2168051 | 618843 | 0.05 | 3.50 | 98 | ok |
| 23881 | LLM-Sabre Galaxy Class r23881 | 6 | 2434395 | 106576 | 0.00 | 22.84 | 100 | ok |

## Vulfen

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 0 | LLM-Fang Type III r0 | 6 | 8730 | 103763 | 0.82 | 0.08 | 69 | base |
| 380 | LLM-Fang Type VII r380 | 6 | 385220 | 386013 | 0.45 | 1.00 | 77 | ok |
| 1280 | LLM-Fang Type X r1280 | 6 | 1176872 | 911273 | 0.44 | 1.29 | 81 | ok |
| 4780 | LLM-Fang Type XIII r4780 | 6 | 2354890 | 381349 | 0.05 | 6.18 | 100 | ok |
| 11280 | LLM-Fang Type XIX r11280 | 6 | 2559914 | 109999 | 0.00 | 23.27 | 100 | ok |
| 23781 | LLM-Fang Type XVI r23781 | 6 | 1624526 | 295637 | 0.00 | 5.49 | 100 | dealt down |

## vulcan

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 100 | LLM-Sehlat Hellis r100 | 6 | 12400 | 205515 | 0.37 | 0.06 | 78 | base |
| 480 | LLM-Sehlat Taurik r480 | 6 | 428138 | 722261 | 0.37 | 0.59 | 79 | ok |
| 1380 | LLM-Sehlat Mirres r1380 | 6 | 935598 | 734030 | 0.41 | 1.27 | 88 | hp share up |
| 4880 | LLM-Sehlat Tran r4880 | 6 | 2498119 | 371434 | 0.04 | 6.73 | 100 | ok |
| 11380 | LLM-Sehlat Trankis r11380 | 6 | 2592750 | 176478 | 0.01 | 14.69 | 100 | ok |
| 23881 | LLM-Sehlat Tokra r23881 | 6 | 2355698 | 320587 | 0.01 | 7.35 | 100 | dealt down |

