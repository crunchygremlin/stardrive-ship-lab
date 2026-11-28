# StarDrive ship lab

Era-1 warships for StarDrive, built by hand inside a 1,830-point research budget, flown in an
instrumented arena, and published as measured exchanges rather than opinions.

**Site:** https://crunchygremlin.github.io/stardrive-ship-lab/

| page | what it holds |
|---|---|
| `index.html` | what the project is, what it found, what is open |
| `state.html` | current state, every champion by module signature, the reach frontier |
| `skill.html` | the construction procedure: knobs, clusters, the ten steps, the learning matrix |
| `ships.html` | all 38 hand-authored designs, signatures and cell layouts |
| `data.html` | what 5,425 flights weigh, and what fits on GitHub |

| directory | what it holds |
|---|---|
| `skill/SKILL.md` | the skill verbatim, front matter included |
| `ships/` | the `.design` files, one per hull |
| `scripts/run.sh` | the arena wrapper: `check` for the shipyard, `arena` to fly |
| `scripts/tools/` | the design and analysis toolkit |
| `scripts/specs/` | the arena spec of every run, one `design\|opponent\|tag` line per flight |
| `build-site.py` | the generator: pages are built from the skill, the designs and the state page |

The pages are generated: edit `build-site.py` or its inputs, not the HTML. The flight corpus
(1.2 GB of json, 390 MB of csv) stays on the machine that ran it; it is replayable from the specs.
