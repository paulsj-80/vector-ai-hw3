#
# Copyright 2026 Kealu Inc. All rights reserved.
# Licensed under the Kealu Vector License v1.0 — PATENT PENDING
#
"""Input handler for the Arkanoid console game.

The window must have ``nodelay(True)`` set by the caller so ``getch()``
returns ``curses.ERR`` immediately when no key is pending, rather than
blocking the game loop.
"""
from __future__ import annotations

import curses


def get_action(win: curses.window) -> int:
    """Read one key from *win* and return a paddle-direction integer.

    The caller is responsible for setting ``win.nodelay(True)`` before the
    game loop starts so this function never blocks.

    Args:
        win: Curses window with ``nodelay(True)`` already set.

    Returns:
        -1 — ``KEY_LEFT`` pressed; move paddle left.
         0 — no key ready (``curses.ERR``) or unrecognised key; no movement.
        +1 — ``KEY_RIGHT`` pressed; move paddle right.

    Raises:
        SystemExit(0): when 'q' or 'Q' is pressed, signalling a clean quit.
    """
    key = win.getch()
    if key == curses.KEY_LEFT:
        return -1
    if key == curses.KEY_RIGHT:
        return 1
    # Both lower- and upper-case 'q' quit so the player does not need CapsLock.
    if key in (ord("q"), ord("Q")):
        raise SystemExit(0)
    # curses.ERR (-1) and all other key codes are silently ignored.
    return 0
