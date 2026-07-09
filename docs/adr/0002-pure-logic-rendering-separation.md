# 0002: Separate Pure Game Logic from Curses Rendering

## Status

Accepted

## Context

Console games that mix physics / collision logic with curses API calls are
difficult to unit-test: every test needs a real or simulated terminal.  A
testability requirement was stated explicitly in the spec:

> "Game logic (physics, collision, state machine) must be separated from
> rendering code to allow unit testing of logic without a real terminal."

We need to choose an architectural boundary that keeps the core domain
(game state, physics) terminal-agnostic.

Alternatives considered:
- **Single-file implementation** — simple to write, but all logic must be
  tested through a mocked curses window, which is fragile and verbose.
- **Full hexagonal / ports-and-adapters** — more boundary abstractions than a
  game of this size warrants.

## Decision

Split the package into two groups:

1. **Pure modules** (`game_state.py`, `physics.py`) — no `curses` imports, no
   I/O, no side effects.  All functions take a `GameState` and return a new
   `GameState` via `dataclasses.replace`.  These modules are unit-tested
   without mocking.

2. **I/O modules** (`renderer.py`, `input_handler.py`, `game_loop.py`) — depend
   on `curses.window`.  Tested at the component level with
   `unittest.mock.MagicMock` as the window; real `GameState` and `tick()` are
   used so composition bugs are still caught.

`GameState` is an immutable dataclass; physics functions never mutate it.  This
makes the full-tick pipeline composable and easy to reason about.

## Consequences

**Positive:**
- `physics.py` and `game_state.py` achieve 100% line/branch coverage in
  zero-mock unit tests — high confidence in the collision math.
- Adding new physics rules (power-ups, multi-hit bricks) does not require
  touching any I/O code.
- The `tick()` function is a pure transformation; replaying a game session is
  trivially possible by replaying the sequence of `direction` values.

**Negative:**
- Two module groups require developers to be aware of the pure/I/O boundary and
  not accidentally import `curses` into pure modules.
- `dataclasses.replace` produces a new object on every tick; for very high tick
  rates this generates garbage-collection pressure (acceptable at 20 FPS on
  modern hardware).
