#
# Copyright 2026 Kealu Inc. All rights reserved.
# Licensed under the Kealu Vector License v1.0 — PATENT PENDING
#
"""Main game loop for the Arkanoid console game."""
from __future__ import annotations

import curses
import time

from arkanoid.game_state import GameState, GameStatus, TICK_RATE
from arkanoid.input_handler import get_action
from arkanoid.physics import tick
from arkanoid.renderer import render_frame

# Seconds per tick derived from TICK_RATE; pre-computed to avoid division each loop.
_TICK_INTERVAL: float = 1.0 / TICK_RATE


def run_game_loop(win: curses.window, state: GameState) -> None:
    """Run the game loop until the player wins, loses, or quits.

    Each iteration of the loop:

    1. Reads player input (non-blocking — returns immediately with 0 if no key).
    2. Advances the game state by one tick via ``physics.tick``.
    3. Renders the new state to the window.
    4. Sleeps for the remainder of the tick budget so the loop runs at
       ``TICK_RATE`` ticks per second.  If the tick took longer than the budget
       (overrun) the sleep is skipped to avoid falling further behind.

    After the game ends (WON or LOST) the loop:

    - Renders a final frame showing the win/loss overlay.
    - Switches the window back to blocking mode.
    - Waits for the player to press any key before returning, so the end
      message remains visible.

    Args:
        win:   Curses window (stdscr) with ``keypad(True)`` already set by the
               caller.  This function sets ``nodelay`` itself.
        state: Initial game state (expected status ``PLAYING``).
    """
    win.nodelay(True)  # Non-blocking getch so ball keeps moving while player thinks

    while state.status == GameStatus.PLAYING:
        t_start = time.perf_counter()

        direction = get_action(win)
        state = tick(state, direction)
        render_frame(win, state)

        elapsed = time.perf_counter() - t_start
        remaining = _TICK_INTERVAL - elapsed
        # Only sleep when the tick finished early; skip sleep on overrun to
        # avoid compounding latency across subsequent frames.
        if remaining > 0:
            time.sleep(remaining)

    # Game over: switch to blocking mode and wait for the player to acknowledge.
    # The last render_frame call inside the loop already displayed the end message,
    # so no extra render is needed here.
    win.nodelay(False)
    win.getch()
