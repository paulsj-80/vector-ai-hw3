"""Component tests for arkanoid/game_loop.py.

Uses MagicMock for the curses window and patches time functions to control
tick-budget arithmetic without real delays.  tick() and get_action() are also
patched so the loop state-machine can be exercised deterministically.

These tests will FAIL until arkanoid/game_loop.py is implemented.
"""
import dataclasses
from unittest.mock import MagicMock, patch, call

import pytest

from arkanoid.game_state import Ball, GameState, GameStatus, Paddle, TICK_RATE
from arkanoid.game_loop import run_game_loop


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

# Derived from TICK_RATE to keep the tick-budget sleep assertions DRY.
TICK_INTERVAL: float = 1.0 / TICK_RATE


def _playing_state() -> GameState:
    """Return a minimal GameState in PLAYING status with no bricks."""
    return GameState(
        paddle=Paddle(x=10, y=18, width=7),
        ball=Ball(x=13.0, y=17.0, vx=1.0, vy=-1.0),
        bricks=[],
        status=GameStatus.PLAYING,
        field_height=20,
        field_width=40,
    )


def _won_state() -> GameState:
    """Return a GameState identical to _playing_state() but with status WON."""
    return dataclasses.replace(_playing_state(), status=GameStatus.WON)


def _lost_state() -> GameState:
    """Return a GameState identical to _playing_state() but with status LOST."""
    return dataclasses.replace(_playing_state(), status=GameStatus.LOST)


def _make_win() -> MagicMock:
    """Return a mock curses window whose getch() simulates 'no key pressed'."""
    win = MagicMock()
    win.getch.return_value = -1  # curses.ERR — no key pressed
    return win


# ---------------------------------------------------------------------------
# Termination tests
# ---------------------------------------------------------------------------

@patch("arkanoid.game_loop.render_frame")
@patch("arkanoid.game_loop.tick")
@patch("arkanoid.game_loop.get_action", return_value=0)
@patch("time.sleep")
@patch("time.perf_counter", side_effect=[0.0, 0.005])
def test_loop_terminates_on_won_status(
    mock_perf, mock_sleep, mock_action, mock_tick, mock_render
):
    """Loop exits after the first tick() that returns a WON state."""
    initial = _playing_state()
    mock_tick.return_value = _won_state()

    run_game_loop(_make_win(), initial)

    mock_tick.assert_called_once()  # exactly one game tick before exit


@patch("arkanoid.game_loop.render_frame")
@patch("arkanoid.game_loop.tick")
@patch("arkanoid.game_loop.get_action", return_value=0)
@patch("time.sleep")
@patch("time.perf_counter", side_effect=[0.0, 0.005])
def test_loop_terminates_on_lost_status(
    mock_perf, mock_sleep, mock_action, mock_tick, mock_render
):
    """Loop exits after the first tick() that returns a LOST state."""
    initial = _playing_state()
    mock_tick.return_value = _lost_state()

    run_game_loop(_make_win(), initial)

    mock_tick.assert_called_once()


# ---------------------------------------------------------------------------
# Post-game blocking behaviour
# ---------------------------------------------------------------------------

@patch("arkanoid.game_loop.render_frame")
@patch("arkanoid.game_loop.tick")
@patch("arkanoid.game_loop.get_action", return_value=0)
@patch("time.sleep")
@patch("time.perf_counter", side_effect=[0.0, 0.005])
def test_loop_blocks_on_exit_key_press(
    mock_perf, mock_sleep, mock_action, mock_tick, mock_render
):
    """After the game ends, the window must switch to blocking mode and wait for a key.

    Specifically: win.nodelay(False) then win.getch() must both be called so the
    end-game message stays visible until the player presses a key.
    """
    win = _make_win()
    mock_tick.return_value = _won_state()

    run_game_loop(win, _playing_state())

    win.nodelay.assert_called_with(False)
    assert win.getch.called, "Blocking getch() must be called after the game ends"


# ---------------------------------------------------------------------------
# Tick-budget sleep behaviour
# ---------------------------------------------------------------------------

@patch("arkanoid.game_loop.render_frame")
@patch("arkanoid.game_loop.tick")
@patch("arkanoid.game_loop.get_action", return_value=0)
@patch("time.sleep")
@patch("time.perf_counter", side_effect=[0.0, 0.010])
def test_loop_calls_sleep_for_remaining_tick_budget(
    mock_perf, mock_sleep, mock_action, mock_tick, mock_render
):
    """time.sleep is called with (tick_interval - elapsed) when the tick is fast.

    Elapsed = 0.010 s; expected sleep = tick_interval - 0.010.
    """
    mock_tick.return_value = _won_state()

    run_game_loop(_make_win(), _playing_state())

    expected_sleep = TICK_INTERVAL - 0.010
    sleep_args = [c[0][0] for c in mock_sleep.call_args_list if c[0]]
    assert sleep_args, "time.sleep must be called when tick finishes early"
    assert any(
        abs(s - expected_sleep) < 1e-6 for s in sleep_args
    ), f"Expected sleep ≈ {expected_sleep:.6f}, got {sleep_args}"


@patch("arkanoid.game_loop.render_frame")
@patch("arkanoid.game_loop.tick")
@patch("arkanoid.game_loop.get_action", return_value=0)
@patch("time.sleep")
@patch("time.perf_counter", side_effect=[0.0, 1.0])
def test_loop_skips_sleep_when_tick_overrun(
    mock_perf, mock_sleep, mock_action, mock_tick, mock_render
):
    """time.sleep is NOT called (or called with ≤0) when the tick takes longer than budget.

    Elapsed = 1.0 s >> tick_interval; sleeping would cause the game to fall
    further behind schedule.
    """
    mock_tick.return_value = _won_state()

    run_game_loop(_make_win(), _playing_state())

    sleep_args = [c[0][0] for c in mock_sleep.call_args_list if c[0]]
    assert all(s <= 0 for s in sleep_args) or not sleep_args, (
        f"sleep must not be called (or called with ≤0) on overrun; got {sleep_args}"
    )
