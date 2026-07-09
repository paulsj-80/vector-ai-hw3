# arkanoid — Game Logic Package

Core package for the Arkanoid console game.  Contains all constants, data
structures, pure physics functions, curses rendering helpers, non-blocking
input reader, and the main game loop.  Only `renderer.py`, `input_handler.py`,
and `game_loop.py` import `curses`; every other module is pure Python.

## Key Abstractions

- **`GameState`** — immutable dataclass snapshot of the game world; every
  physics function takes one and returns a new one via `dataclasses.replace`.
- **`GameStatus`** — enum with three values: `PLAYING`, `WON`, `LOST`.
- **`tick(state, direction)`** — full physics pipeline for one frame; safe to
  call after the game has ended (no-op when status ≠ `PLAYING`).
- **`render_frame(win, state)`** — erases, redraws all objects, overlays the
  win/loss message when appropriate, and calls `win.refresh()`.
- **`get_action(win)`** — non-blocking key reader; maps arrow keys to ±1,
  `q`/`Q` to `SystemExit`, and anything else to 0.
- **`run_game_loop(win, state)`** — tick-rate loop; sleeps the remainder of
  each tick budget and blocks on a key-press after the game ends.

## Design Constraints

- `physics.py` and `game_state.py` must never import `curses` — they are the
  unit-testable boundary.
- `TICK_RATE` (in `game_state.py`) must remain ≥ 15.0 (performance NFR).
- Ball coordinates are `float`; integer truncation is applied only at render
  time and in collision detection — never round.
- Brick collisions reverse velocity *once* regardless of how many bricks are
  hit in the same tick, to avoid cancellation.

## Module Map

| File | Purpose |
|------|---------|
| `__init__.py` | Package marker (empty) |
| `game_state.py` | Constants, `GameStatus` enum, `Paddle`/`Ball`/`Brick`/`GameState` dataclasses, `init_game_state()` factory |
| `physics.py` | Pure functions: `move_paddle`, `move_ball`, `check_wall_collisions`, `check_paddle_collision`, `check_brick_collisions`, `check_loss`, `check_win`, `tick` |
| `renderer.py` | Curses draw helpers: `draw_border`, `draw_paddle`, `draw_ball`, `draw_bricks`, `draw_message`, `render_frame` |
| `input_handler.py` | Non-blocking key reader: `get_action` |
| `game_loop.py` | Tick-rate loop: `run_game_loop` |
