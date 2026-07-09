#
# Copyright 2026 Kealu Inc. All rights reserved.
# Licensed under the Kealu Vector License v1.0 — PATENT PENDING
#
"""Curses rendering functions for the Arkanoid console game.

All public functions accept a ``curses.window`` (the stdscr passed by
``curses.wrapper``) and a ``GameState``.  They write directly to the window
and never modify game state.
"""
from __future__ import annotations

import curses

from arkanoid.game_state import GameState, GameStatus


# ---------------------------------------------------------------------------
# Primitive draw helpers
# ---------------------------------------------------------------------------

def draw_border(win: curses.window) -> None:
    """Draw a single-line border around the entire curses window.

    Uses ``win.border()`` which draws box-drawing characters around the
    perimeter of the window.  The border occupies row 0, row (height-1),
    column 0, and column (width-1).  All game objects must be positioned
    within the interior so they do not overlap the border glyphs.

    Args:
        win: Curses window to draw the border into.
    """
    win.border()


def draw_paddle(win: curses.window, state: GameState) -> None:
    """Draw the paddle as a row of box-drawing double-horizontal characters.

    The paddle character '═' (U+2550) gives a visually distinct appearance
    that does not clash with the border glyphs drawn by ``win.border()``.

    Args:
        win:   Curses window to draw into.
        state: Current game state (``state.paddle`` is read).
    """
    p = state.paddle
    win.addstr(p.y, p.x, "═" * p.width)


def draw_ball(win: curses.window, state: GameState) -> None:
    """Draw the ball at its current position, truncating float coords to int.

    Float-to-int truncation (not rounding) is intentional: it matches the
    integer arithmetic used in collision detection so the visual position is
    always consistent with the physics position.

    Args:
        win:   Curses window to draw into.
        state: Current game state (``state.ball`` is read).
    """
    b = state.ball
    win.addstr(int(b.y), int(b.x), "●")


def draw_bricks(win: curses.window, state: GameState) -> None:
    """Draw all surviving bricks; silently ignore ``curses.error`` from clipping.

    ``curses.error`` is raised when ``addstr`` is called at a position outside
    the window bounds (e.g. bottom-right corner on some curses implementations).
    Ignoring it is safe because a clipped brick is simply not rendered, which
    is preferable to crashing the game.

    Args:
        win:   Curses window to draw into.
        state: Current game state (``state.bricks`` is read).
    """
    for brick in state.bricks:
        try:
            win.addstr(brick.y, brick.x, "█" * brick.width)
        except curses.error:
            # Silently skip bricks that fall outside the drawable window area.
            pass


def draw_message(
    win: curses.window,
    text: str,
    field_height: int,
    field_width: int,
) -> None:
    """Draw *text* centred both horizontally and vertically within the field.

    Used for the win / game-over overlay messages.

    Args:
        win:          Curses window to draw into.
        text:         Message string to display.
        field_height: Total play-field height in rows (for vertical centring).
        field_width:  Total play-field width in columns (for horizontal centring).
    """
    x = (field_width - len(text)) // 2
    y = field_height // 2
    win.addstr(y, x, text)


# ---------------------------------------------------------------------------
# Full frame renderer
# ---------------------------------------------------------------------------

def render_frame(win: curses.window, state: GameState) -> None:
    """Render a complete frame: erase, draw all objects, then refresh.

    Draw order:
    1. ``win.erase()``   — clear previous frame.
    2. ``draw_border``   — visible border around the play field.
    3. ``draw_bricks``   — bricks in the upper field.
    4. ``draw_paddle``   — paddle near the bottom.
    5. ``draw_ball``     — ball (drawn last so it appears on top of bricks).
    6. Overlay message   — win/loss text when the game has ended.
    7. ``win.refresh()`` — push the back buffer to the terminal.

    When the game is WON or LOST the bricks, paddle, and ball are still drawn
    beneath the overlay message so the final game state remains visible.

    Args:
        win:   Curses window representing the full play field.
        state: Current game state.
    """
    win.erase()

    draw_border(win)
    draw_bricks(win, state)
    draw_paddle(win, state)
    draw_ball(win, state)

    if state.status == GameStatus.WON:
        draw_message(win, "You Win! Press any key...", state.field_height, state.field_width)
    elif state.status == GameStatus.LOST:
        draw_message(win, "Game Over! Press any key...", state.field_height, state.field_width)

    win.refresh()
