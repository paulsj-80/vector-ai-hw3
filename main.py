#
# Copyright 2026 Kealu Inc. All rights reserved.
# Licensed under the Kealu Vector License v1.0 — PATENT PENDING
#
"""Entry point for the Arkanoid console game.

Run with:
    python main.py

Requirements:
  - POSIX terminal, minimum 24 rows × 60 columns.
  - Unhandled exceptions are written to arkanoid_error.log.
"""
from __future__ import annotations

import curses
import os
import sys
import traceback

# Minimum terminal dimensions required for the game to render correctly.
# 24 rows × 60 cols is the smallest layout that can accommodate the border,
# the 4-row brick grid (with spacing), the play field, and the paddle row
# without objects overlapping each other or the border glyphs.
_MIN_ROWS = 24
_MIN_COLS = 60


def _check_terminal_size() -> None:
    """Raise RuntimeError if the terminal is smaller than the minimum required size.

    The check is performed *before* ``curses.initscr()`` via ``os.get_terminal_size``
    (which uses TIOCGWINSZ).  This avoids a potential hang: on some platforms,
    curses will attempt to draw the initial screen before raising its own size
    error, which can leave the terminal in a corrupted state on a tiny PTY.

    Raises:
        RuntimeError: If the terminal reports a size below ``_MIN_ROWS × _MIN_COLS``.
            The message is written to ``arkanoid_error.log`` by ``main`` before exit.
    """
    try:
        size = os.get_terminal_size()
        rows, cols = size.lines, size.columns
    except OSError:
        # Redirected I/O or no controlling terminal — skip the size check so
        # automated test runners that pipe stdout still work.
        return
    if rows < _MIN_ROWS or cols < _MIN_COLS:
        raise RuntimeError(
            f"Terminal too small: {rows}x{cols} — minimum {_MIN_ROWS}x{_MIN_COLS}"
        )


def _main(stdscr: curses.window) -> None:
    """Inner entry point called by ``curses.wrapper``.

    ``curses.wrapper`` has already initialised the curses environment and will
    restore the terminal (echo, cursor visibility, etc.) when this function
    returns or raises — even on unhandled exceptions.

    Args:
        stdscr: The full-screen curses window provided by ``curses.wrapper``.
    """
    from arkanoid.game_state import init_game_state
    from arkanoid.game_loop import run_game_loop

    rows, cols = stdscr.getmaxyx()
    curses.curs_set(0)  # Hide the blinking cursor during gameplay
    # Subtract 2 on each axis so game objects are initialised inside the
    # one-cell-wide border drawn by draw_border (border occupies row 0,
    # row rows-1, col 0, and col cols-1 of the terminal window).
    state = init_game_state(rows - 2, cols - 2)
    run_game_loop(stdscr, state)


def main() -> None:
    """Application entry point: run terminal size checks then launch the game.

    Exception handling strategy:

    - ``SystemExit``      — raised by ``get_action`` on 'q'/'Q'; treated as a
                            clean exit with code 0.
    - ``KeyboardInterrupt``— Ctrl+C; ``curses.wrapper`` already restored the
                             terminal before propagating; exit with code 0.
    - ``RuntimeError``    — expected user-facing errors (e.g. terminal too
                            small); message written to ``arkanoid_error.log``
                            then exit with code 1.
    - ``Exception``       — unexpected crash; full traceback written to
                            ``arkanoid_error.log`` then exit with code 1.
                            ``curses.wrapper`` guarantees terminal restoration
                            before the exception reaches this handler.
    """
    try:
        _check_terminal_size()
        curses.wrapper(_main)
    except SystemExit:
        # Clean quit via 'q'/'Q' — propagate as exit code 0.
        sys.exit(0)
    except KeyboardInterrupt:
        # Ctrl+C — curses.wrapper already restored the terminal before here.
        sys.exit(0)
    except RuntimeError as exc:
        # Terminal-too-small or similar expected runtime errors.
        with open("arkanoid_error.log", "w") as f:
            f.write(str(exc) + "\n")
        sys.exit(1)
    except Exception:  # noqa: BLE001
        # Unexpected crash: capture the full traceback before the process dies
        # so the developer can inspect it without a curses-corrupted terminal.
        with open("arkanoid_error.log", "w") as f:
            traceback.print_exc(file=f)
        sys.exit(1)


if __name__ == "__main__":
    main()
