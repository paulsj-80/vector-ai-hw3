"""Component tests for arkanoid/renderer.py.

Uses unittest.mock.MagicMock as the curses window boundary.  Tests assert on
the observable calls made to addstr/erase/refresh — not on internal state.

These tests will FAIL until arkanoid/renderer.py is implemented.
"""
import curses
from unittest.mock import MagicMock

import pytest

from arkanoid.game_state import Ball, Brick, GameState, GameStatus, Paddle
from arkanoid.renderer import (
    draw_ball,
    draw_bricks,
    draw_message,
    draw_paddle,
    render_frame,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_win() -> MagicMock:
    """Return a fresh mock curses window with no pre-configured side effects."""
    return MagicMock()


def make_state(status: GameStatus = GameStatus.PLAYING) -> GameState:
    """Minimal GameState suitable for renderer tests."""
    return GameState(
        paddle=Paddle(x=10, y=18, width=7),
        ball=Ball(x=13.7, y=17.2, vx=1.0, vy=-1.0),
        bricks=[
            Brick(row=0, col=0, y=3, x=5, height=1, width=4),
            Brick(row=0, col=1, y=3, x=10, height=1, width=4),
        ],
        status=status,
        field_height=20,
        field_width=40,
    )


def _addstr_texts(win: MagicMock) -> list:
    """Extract text-string arguments from all addstr calls, lowercased.

    Text is lowercased so message assertions are case-insensitive — the exact
    capitalisation of win/loss messages is an implementation detail; what
    matters is that the right word appears in the message.

    Args:
        win: MagicMock window whose addstr call history is inspected.

    Returns:
        List of strings (lowercased third argument of each addstr call).
        Calls with fewer than 3 arguments are skipped.
    """
    texts = []
    for c in win.addstr.call_args_list:
        args = c[0]  # positional args tuple: (row, col, text[, attr])
        if len(args) >= 3:
            texts.append(str(args[2]).lower())
    return texts


# ---------------------------------------------------------------------------
# draw_paddle
# ---------------------------------------------------------------------------

def test_draw_paddle_calls_addstr_at_correct_position():
    """draw_paddle must call addstr with '═' characters at (paddle.y, paddle.x)."""
    win = make_win()
    state = make_state()
    draw_paddle(win, state)
    p = state.paddle
    win.addstr.assert_called_with(p.y, p.x, "═" * p.width)


# ---------------------------------------------------------------------------
# draw_ball
# ---------------------------------------------------------------------------

def test_draw_ball_calls_addstr_at_int_position():
    """draw_ball must truncate float coordinates to int before calling addstr.

    ball.x=13.7 → column 13; ball.y=17.2 → row 17.
    """
    win = make_win()
    state = make_state()
    draw_ball(win, state)
    win.addstr.assert_called_with(17, 13, "●")


# ---------------------------------------------------------------------------
# draw_bricks
# ---------------------------------------------------------------------------

def test_draw_bricks_calls_addstr_for_each_brick():
    """draw_bricks must call addstr exactly once per brick in state.bricks."""
    win = make_win()
    state = make_state()
    draw_bricks(win, state)
    assert win.addstr.call_count == len(state.bricks)


def test_draw_bricks_ignores_curses_error():
    """draw_bricks must not propagate curses.error raised by addstr (e.g. clipping)."""
    win = make_win()
    win.addstr.side_effect = curses.error("clipped at edge")
    state = make_state()
    # Must complete without raising
    draw_bricks(win, state)


# ---------------------------------------------------------------------------
# draw_message
# ---------------------------------------------------------------------------

def test_draw_message_centres_text():
    """draw_message must place text horizontally centred and vertically mid-field."""
    win = make_win()
    text = "Hello World"
    field_height = 20
    field_width = 40
    draw_message(win, text, field_height, field_width)

    expected_x = (field_width - len(text)) // 2
    expected_y = field_height // 2
    win.addstr.assert_called_with(expected_y, expected_x, text)


# ---------------------------------------------------------------------------
# render_frame
# ---------------------------------------------------------------------------

def test_render_frame_calls_erase_and_refresh():
    """render_frame must call erase() before drawing and refresh() at the end."""
    win = make_win()
    state = make_state()
    render_frame(win, state)
    win.erase.assert_called_once()
    win.refresh.assert_called_once()


def test_render_frame_shows_win_message_when_won():
    """render_frame must draw a win message when state.status == WON."""
    win = make_win()
    state = make_state(status=GameStatus.WON)
    render_frame(win, state)

    texts = _addstr_texts(win)
    assert any("win" in t or "you" in t for t in texts), (
        f"No win message found in addstr calls: {texts}"
    )


def test_render_frame_shows_loss_message_when_lost():
    """render_frame must draw a game-over message when state.status == LOST."""
    win = make_win()
    state = make_state(status=GameStatus.LOST)
    render_frame(win, state)

    texts = _addstr_texts(win)
    assert any("game" in t or "over" in t for t in texts), (
        f"No game-over message found in addstr calls: {texts}"
    )
