# Changelog

All notable changes to this project will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [1.0.0] — 2026-07-09

### Added

- **Console Arkanoid game** (`main.py`, `arkanoid/`) — fully playable Breakout
  clone running in any POSIX terminal (minimum 24 rows × 60 columns).
- **Paddle control** — left/right arrow keys move the paddle one cell per tick,
  clamped to the play-field boundary; `q`/`Q` and `Ctrl+C` quit immediately and
  restore the terminal.
- **Ball physics** — ball bounces off the left, right, and top walls and off the
  paddle; falling below the paddle ends the game with a loss.
- **Brick grid** — 4 rows × 10 columns of bricks rendered in the upper third of
  the play field; each brick is destroyed on first contact.
- **Win / loss overlay** — centred messages displayed when all bricks are cleared
  (win) or the ball is lost (game over); press any key to exit.
- **Terminal-size guard** — game exits cleanly with a readable error message if
  the terminal is smaller than 24 rows × 60 columns.
- **Error logging** — unhandled exceptions written to `arkanoid_error.log` before
  the terminal is restored, enabling post-mortem debugging.
- **Configurable tick rate** — `TICK_RATE` constant in `arkanoid/game_state.py`
  (default 20 FPS; minimum 15 FPS per performance NFR).
- **50-test suite** — unit tests (pure physics/state), component tests (mocked
  curses window), and E2E tests (subprocess + POSIX PTY).
