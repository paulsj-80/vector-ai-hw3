# Arkanoid — Console Edition

A console-based Arkanoid (Breakout) game in Python using only the standard-library
`curses` module.  Game logic is kept strictly separate from rendering to allow
unit testing without a real terminal.

## Key Abstractions

- **`GameState`** — immutable snapshot of the complete game world (paddle, ball,
  bricks, status) consumed and produced by every physics function.
- **`tick(state, direction)`** — composes the full physics pipeline for one frame
  and returns the next `GameState`.
- **`run_game_loop(win, state)`** — drives the tick-rate loop, renders each frame,
  and blocks on the end-of-game acknowledgement.
- **`main()`** — validates terminal size, wraps `curses.wrapper`, and handles all
  exit paths (clean quit, `Ctrl+C`, errors).

## Design Constraints

- No third-party packages — runs on Python 3.8+ with the standard library only.
- POSIX terminals only; Windows `windows-curses` is out of scope.
- All physics functions are pure (no I/O, no side effects) so they can be unit-tested
  without mocking curses.
- `TICK_RATE` must remain ≥ 15.0 to satisfy the performance NFR (≤ 67 ms/tick).

## Module Map

| File / Directory | Purpose |
|------------------|---------|
| `main.py` | Entry point: terminal-size check, `curses.wrapper`, error logging |
| `arkanoid/` | Game logic and rendering package |
| `tests/` | Unit, component, and E2E test suite |
| `readme.md` | User-facing documentation (setup, controls, configuration) |
| `CHANGELOG.md` | Release history |
