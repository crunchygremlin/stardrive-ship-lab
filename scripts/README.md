# Scripts

- `run.sh` — the arena wrapper: builds the test runner, then runs `check` or `arena` under Wine.
- `tools/` — the design and analysis toolkit. The skill forbids using it to answer a question
  during a hand-built run; it checks a reading, it does not invent a ship.
- `specs/` — the arena specification for every run: one `design|opponent|tag` line per flight,
  and the file name is the log name.

The game repository is https://github.com/TeamStarDrive/StarDrive; the runner it drives lives
in `UnitTests` there and is not part of this repository.
