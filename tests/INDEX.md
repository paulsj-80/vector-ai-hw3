# tests — Test Suite

Three-layer test suite for the Arkanoid console game.  No third-party testing
packages beyond `pytest` are required.

## Key Abstractions

- **Unit layer** (`test_physics.py`, `test_game_state.py`) — pure Python, zero
  mocking; calls physics and state functions directly with hand-crafted values.
- **Component layer** (`test_input_handler.py`, `test_renderer.py`,
  `test_game_loop.py`) — replaces the `curses.window` with `unittest.mock.MagicMock`;
  real `GameState` and `tick()` are used.
- **E2E layer** (`e2e/test_cli.py`) — spawns `python main.py` in a real POSIX
  PTY via `subprocess` + `pty`; no imports from `arkanoid.*`.

## Design Constraints

- Unit tests must never import `curses` or mock any `arkanoid` module.
- E2E tests are POSIX-only; they are skipped on platforms without `pty`.
- The constant `TICK_RATE >= 15.0` is asserted in `test_physics.py` as a
  regression guard against inadvertent NFR violations.

## Module Map

| File | Purpose |
|------|---------|
| `__init__.py` | Package marker (empty) |
| `test_physics.py` | 20 unit tests for `arkanoid/physics.py` |
| `test_game_state.py` | 7 unit tests for `arkanoid/game_state.py` |
| `test_input_handler.py` | 6 component tests for `arkanoid/input_handler.py` |
| `test_renderer.py` | 8 component tests for `arkanoid/renderer.py` |
| `test_game_loop.py` | 5 component tests for `arkanoid/game_loop.py` |
| `e2e/` | E2E tests via subprocess + POSIX PTY |
