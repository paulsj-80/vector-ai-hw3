"""Component tests for arkanoid/input_handler.py.

Uses unittest.mock.MagicMock as the curses window boundary.  The mock captures
getch() return values so tests assert on the observable direction integer returned
by get_action(), without requiring a real terminal.

These tests will FAIL until arkanoid/input_handler.py is implemented.
"""
import curses
from unittest.mock import MagicMock

import pytest

from arkanoid.input_handler import get_action


def make_win(key_value: int) -> MagicMock:
    """Return a mock curses window whose getch() returns *key_value*."""
    win = MagicMock()
    win.getch.return_value = key_value
    return win


# ---------------------------------------------------------------------------
# Directional keys
# ---------------------------------------------------------------------------

def test_key_left_returns_minus_one():
    """KEY_LEFT keystroke must map to direction -1 (move paddle left)."""
    win = make_win(curses.KEY_LEFT)
    assert get_action(win) == -1


def test_key_right_returns_plus_one():
    """KEY_RIGHT keystroke must map to direction +1 (move paddle right)."""
    win = make_win(curses.KEY_RIGHT)
    assert get_action(win) == 1


# ---------------------------------------------------------------------------
# Quit keys
# ---------------------------------------------------------------------------

def test_key_q_raises_system_exit():
    """Pressing 'q' must raise SystemExit to quit the game cleanly."""
    win = make_win(ord("q"))
    with pytest.raises(SystemExit):
        get_action(win)


def test_key_Q_raises_system_exit():
    """Pressing 'Q' (upper-case) must also raise SystemExit."""
    win = make_win(ord("Q"))
    with pytest.raises(SystemExit):
        get_action(win)


# ---------------------------------------------------------------------------
# No-op keys
# ---------------------------------------------------------------------------

def test_no_key_returns_zero():
    """curses.ERR (no key ready in non-blocking mode) must return direction 0."""
    win = make_win(curses.ERR)
    assert get_action(win) == 0


def test_unknown_key_returns_zero():
    """Any unrecognised key code must return 0 — silently ignored."""
    win = make_win(ord("a"))
    assert get_action(win) == 0
