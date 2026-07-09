# Arkanoid — Console Edition

A console-based Arkanoid (Breakout) game implemented in Python using only the
standard-library `curses` module.  Control a paddle with the arrow keys to
bounce a ball into a grid of bricks; destroy every brick to win.

## Requirements

- Python 3.8 or later (no third-party packages required)
- A POSIX terminal (Linux, macOS, WSL) with at least **24 rows × 60 columns**
- A locale that supports UTF-8 (for the `═`, `●`, and `█` characters)

## Running the Game

```bash
python main.py
```

If the terminal is smaller than the minimum required size the game prints an
error to `arkanoid_error.log` and exits with code 1 without corrupting the
terminal.

## Controls

| Key | Action |
|-----|--------|
| `←` Left arrow | Move paddle left |
| `→` Right arrow | Move paddle right |
| `q` / `Q` | Quit immediately |
| `Ctrl+C` | Quit immediately |
| Any key | Dismiss win / game-over screen |

One directional input is processed per game tick; holding a key moves the
paddle one cell per tick (the key-repeat rate does not cause the paddle to skip
across the screen).

## Gameplay

- The ball starts above the paddle and moves upward at a diagonal angle.
- The ball bounces off the left, right, and top walls and off the paddle.
- Each brick is destroyed on first contact.
- **Win**: clear all 40 bricks (4 rows × 10 columns).
- **Lose**: let the ball fall below the paddle.

## Configuration

Open `arkanoid/game_state.py` to adjust the named constants at the top of the
file:

| Constant | Default | Meaning |
|----------|---------|---------|
| `TICK_RATE` | `20.0` | Game-loop ticks per second (minimum 15 to meet the performance NFR) |
| `PADDLE_WIDTH` | `7` | Paddle width in terminal columns |
| `BRICK_ROWS` | `4` | Number of brick rows |
| `BRICK_COLS` | `10` | Number of brick columns per row |
| `BRICK_WIDTH` | `5` | Width of each brick in terminal columns |

## Error Logging

Unhandled exceptions and expected runtime errors (e.g., terminal too small) are
written to `arkanoid_error.log` in the working directory before the terminal is
restored, so post-mortem debugging is possible without a corrupted terminal.

## Project Structure

```
main.py               Entry point: terminal-size check + curses.wrapper
arkanoid/
  game_state.py       Constants, GameStatus enum, dataclasses (Paddle, Ball,
                      Brick, GameState), init_game_state() factory
  physics.py          Pure physics functions: move_paddle, move_ball,
                      wall/paddle/brick collision, tick()
  renderer.py         Curses draw functions: border, bricks, paddle, ball,
                      overlay messages, render_frame()
  input_handler.py    Non-blocking key reader: get_action()
  game_loop.py        Tick-rate game loop: run_game_loop()
tests/
  test_physics.py     20 unit tests for physics.py (zero mocking)
  test_game_state.py  7 unit tests for game_state.py (zero mocking)
  test_input_handler.py  6 component tests (MagicMock window)
  test_renderer.py    8 component tests (MagicMock window)
  test_game_loop.py   5 component tests (MagicMock window + mocked time)
  e2e/test_cli.py     4 E2E tests via subprocess + POSIX PTY
```

## Running Tests

```bash
pytest
```

All 50 tests run in under 5 seconds.  E2E tests spawn real subprocesses through
a POSIX PTY and require a POSIX host (Linux, macOS, WSL).
