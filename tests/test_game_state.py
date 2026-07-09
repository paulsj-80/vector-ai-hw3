"""Unit tests for arkanoid/game_state.py — init_game_state factory.

These tests will FAIL until arkanoid/game_state.py is implemented.
They act as the completion signal for the implementation phase.
"""
import pytest

from arkanoid.game_state import (
    GameStatus,
    BRICK_ROWS,
    BRICK_COLS,
    init_game_state,
)

# Use a reasonably large field so layout constraints are unambiguous
FIELD_HEIGHT = 30
FIELD_WIDTH = 70


def test_init_creates_correct_brick_count():
    """Grid must contain exactly BRICK_ROWS × BRICK_COLS bricks at initialisation."""
    state = init_game_state(FIELD_HEIGHT, FIELD_WIDTH)
    expected = BRICK_ROWS * BRICK_COLS
    assert len(state.bricks) == expected, (
        f"Expected {expected} bricks ({BRICK_ROWS}×{BRICK_COLS}), got {len(state.bricks)}"
    )


def test_init_paddle_at_bottom_centre():
    """Paddle must be near the bottom row and horizontally centred."""
    state = init_game_state(FIELD_HEIGHT, FIELD_WIDTH)

    # Bottom row check
    assert state.paddle.y == FIELD_HEIGHT - 2, (
        f"Paddle y should be {FIELD_HEIGHT - 2}, got {state.paddle.y}"
    )

    # Centre check — paddle centre must be within 3 cells of field centre
    field_centre = FIELD_WIDTH // 2
    paddle_centre = state.paddle.x + state.paddle.width // 2
    assert abs(paddle_centre - field_centre) <= 3, (
        f"Paddle centre {paddle_centre} is more than 3 cells from field centre {field_centre}"
    )


def test_init_ball_above_paddle():
    """Ball must start exactly one row above the paddle."""
    state = init_game_state(FIELD_HEIGHT, FIELD_WIDTH)
    expected_ball_row = state.paddle.y - 1
    actual_ball_row = int(state.ball.y)
    assert actual_ball_row == expected_ball_row, (
        f"Ball y={actual_ball_row} should be paddle.y - 1 = {expected_ball_row}"
    )


def test_init_ball_moves_upward():
    """Ball initial vy must be negative — ball moves toward the top of the screen."""
    state = init_game_state(FIELD_HEIGHT, FIELD_WIDTH)
    assert state.ball.vy < 0, (
        f"ball.vy={state.ball.vy} must be < 0 (upward) at game start"
    )


def test_init_ball_moves_diagonally():
    """Ball initial vx must be non-zero — ball moves diagonally, not straight up."""
    state = init_game_state(FIELD_HEIGHT, FIELD_WIDTH)
    assert state.ball.vx != 0, (
        "ball.vx must be non-zero so the ball moves diagonally at game start"
    )


def test_init_status_is_playing():
    """Game status must be PLAYING immediately after initialisation."""
    state = init_game_state(FIELD_HEIGHT, FIELD_WIDTH)
    assert state.status == GameStatus.PLAYING, (
        f"Expected status PLAYING, got {state.status}"
    )


def test_init_bricks_in_upper_third():
    """All bricks must reside in the upper third of the play field.

    Tested at two field sizes to confirm the layout formula scales correctly.
    """
    for field_height in (30, 24):
        state = init_game_state(field_height, FIELD_WIDTH)
        upper_third = field_height // 3
        for brick in state.bricks:
            assert brick.y < upper_third, (
                f"Brick at y={brick.y} exceeds upper-third boundary "
                f"(field_height={field_height}, upper_third={upper_third})"
            )
