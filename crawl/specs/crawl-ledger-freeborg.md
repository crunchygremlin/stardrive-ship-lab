# STSA tech crawl - damage ledger

Fixed 60 s window, three Remnant opponents, both seats (6 flights per design).
`taken/hp` is the share of the hull lost in the window; a step passes when `dealt`
does not fall and `taken/hp` does not rise against the previous rung of the race.

## FreeBorg

| rung | design | flights | dealt | taken | taken/hp | exchange | hp % | verdict |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 100 | LLM-Node Scout r100 | 6 | 2878 | 226810 | 0.22 | 0.01 | 84 | base |
| 480 | LLM-Node Coffin r480 | 6 | 535082 | 455594 | 0.53 | 1.17 | 85 | hp share up |
| 1380 | LLM-Node Cylinder r1380 | 6 | 864233 | 563972 | 0.06 | 1.53 | 98 | ok |
| 4880 | LLM-Node Sphere r4880 | 6 | 1166967 | 526379 | 0.02 | 2.22 | 98 | ok |
| 11380 | LLM-Node Pyramid r11380 | 6 | 1874112 | 0 | 0.00 | 0.00 | 100 | ok |
| 14881 | LLM-Node TacticalPyramid r14881 | 6 | 2030604 | 0 | 0.00 | 0.00 | 100 | ok |
| 23881 | LLM-Node Cube r23881 | 6 | 1745735 | 0 | 0.00 | 0.00 | 100 | dealt down |
| 28350 | LLM-Node Cube r28350 | 6 | 1861595 | 0 | 0.00 | 0.00 | 100 | ok |

