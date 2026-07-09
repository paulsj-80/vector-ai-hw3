"""Unit tests for arkanoid/physics.py — pure logic, no curses, no mocks.

These tests will FAIL until arkanoid/physics.py and arkanoid/game_state.py are
implemented.  They act as the completion signal for the implementation phase.
"""
import dataclasses

import pytest

from arkanoid.game_state import (
    Ball,
    Brick,
    GameState,
    GameStatus,
    Paddle,
    TICK_RATE,
    PADDLE_WIDTH,
    init_game_state,
)
from arkanoid.physics import (
    move_paddle,
    move_ball,
    check_wall_collisions,
    check_paddle_collision,
    check_brick_collisions,
    check_loss,
    check_win,
    tick,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_state(field_height: int = 20, field_width: int = 40) -> GameState:
    """Return a freshly initialised GameState for the given field dimensions."""
    return init_game_state(field_height, field_width)


def make_custom_state(
    field_height: int = 20,
    field_width: int = 40,
    paddle_x: int = 15,
    paddle_y: int = 18,
    paddle_width: int = 7,
    ball_x: float = 18.0,
    ball_y: float = 17.0,
    ball_vx: float = 1.0,
    ball_vy: float = -1.0,
    bricks=None,
    status: GameStatus = GameStatus.PLAYING,
) -> GameState:
    """Build a GameState with full control over every field."""
    if bricks is None:
        bricks = []
    return GameState(
        paddle=Paddle(x=paddle_x, y=paddle_y, width=paddle_width),
        ball=Ball(x=ball_x, y=ball_y, vx=ball_vx, vy=ball_vy),
        bricks=bricks,
        status=status,
        field_height=field_height,
        field_width=field_width,
    )


def make_brick(y: int, x: int, height: int = 1, width: int = 4) -> Brick:
    """Return a Brick placed at (*y*, *x*) with the given dimensions.

    ``row`` and ``col`` are set to 0 as they are not used by physics functions.
    """
    return Brick(row=0, col=0, y=y, x=x, height=height, width=width)


# ---------------------------------------------------------------------------
# Paddle movement tests
# ---------------------------------------------------------------------------

def test_move_paddle_left_normal():
    """Pressing left (direction=-1) moves paddle one cell to the left."""
    state = make_custom_state(paddle_x=10)
    new_state = move_paddle(state, -1)
    assert new_state.paddle.x == 9


def test_move_paddle_right_normal():
    """Pressing right (direction=+1) moves paddle one cell to the right."""
    state = make_custom_state(paddle_x=10)
    new_state = move_paddle(state, 1)
    assert new_state.paddle.x == 11


def test_move_paddle_left_clamp():
    """Paddle at left boundary (x=1) does not move further left on KEY_LEFT."""
    state = make_custom_state(paddle_x=1)
    new_state = move_paddle(state, -1)
    assert new_state.paddle.x == 1


def test_move_paddle_right_clamp():
    """Paddle at right boundary does not move further right on KEY_RIGHT."""
    field_width = 40
    paddle_width = 7
    max_x = field_width - paddle_width - 1
    state = make_custom_state(field_width=field_width, paddle_x=max_x, paddle_width=paddle_width)
    new_state = move_paddle(state, 1)
    assert new_state.paddle.x == max_x


# ---------------------------------------------------------------------------
# Ball movement tests
# ---------------------------------------------------------------------------

def test_move_ball_updates_position():
    """Ball x and y advance by vx and vy respectively each call."""
    state = make_custom_state(ball_x=10.0, ball_y=10.0, ball_vx=1.5, ball_vy=-2.0)
    new_state = move_ball(state)
    assert new_state.ball.x == pytest.approx(11.5)
    assert new_state.ball.y == pytest.approx(8.0)


# ---------------------------------------------------------------------------
# Wall collision tests
# ---------------------------------------------------------------------------

def test_wall_bounce_left():
    """Ball at or past the left wall reverses horizontal velocity to positive."""
    state = make_custom_state(ball_x=1.0, ball_vx=-1.0)
    new_state = check_wall_collisions(state)
    assert new_state.ball.vx > 0


def test_wall_bounce_right():
    """Ball at or past the right wall reverses horizontal velocity to negative."""
    field_width = 40
    state = make_custom_state(field_width=field_width, ball_x=float(field_width - 2), ball_vx=1.0)
    new_state = check_wall_collisions(state)
    assert new_state.ball.vx < 0


def test_wall_bounce_top():
    """Ball at or past the top wall reverses vertical velocity to positive."""
    state = make_custom_state(ball_y=1.0, ball_vy=-1.0)
    new_state = check_wall_collisions(state)
    assert new_state.ball.vy > 0


# ---------------------------------------------------------------------------
# Paddle collision tests
# ---------------------------------------------------------------------------

def test_paddle_collision_reverses_vy():
    """Ball overlapping the paddle reverses vy to negative (bounces upward)."""
    # Ball sitting on top of paddle row, moving downward
    state = make_custom_state(
        paddle_x=10, paddle_y=15, paddle_width=7,
        ball_x=13.0, ball_y=15.0, ball_vy=1.0,
    )
    new_state = check_paddle_collision(state)
    assert new_state.ball.vy < 0


def test_paddle_no_collision_below():
    """Ball far below the paddle is not reversed (missed the paddle)."""
    state = make_custom_state(
        paddle_x=10, paddle_y=15, paddle_width=7,
        ball_x=13.0, ball_y=18.0, ball_vy=1.0,
    )
    new_state = check_paddle_collision(state)
    # vy must stay positive (downward) — no reversal for a miss
    assert new_state.ball.vy == pytest.approx(1.0)


# ---------------------------------------------------------------------------
# Brick collision tests
# ---------------------------------------------------------------------------

def test_brick_collision_removes_brick():
    """Ball overlapping exactly one brick removes that brick from the list."""
    brick = make_brick(y=5, x=10, height=1, width=4)
    state = make_custom_state(ball_x=11.0, ball_y=5.0, ball_vy=1.0, bricks=[brick])
    new_state = check_brick_collisions(state)
    assert len(new_state.bricks) == 0


def test_brick_collision_reverses_vy_top_hit():
    """Ball hitting a brick from above reverses vy (top/bottom contact)."""
    brick = make_brick(y=5, x=10, height=1, width=4)
    state = make_custom_state(
        ball_x=11.0, ball_y=5.0,
        ball_vx=0.0, ball_vy=1.0,
        bricks=[brick],
    )
    new_state = check_brick_collisions(state)
    assert new_state.ball.vy < 0


def test_corner_brick_collision_reverses_both():
    """Ball hitting a brick corner reverses both vx and vy."""
    brick = make_brick(y=5, x=10, height=1, width=4)
    # Ball positioned at the corner of the brick with both velocity components positive
    state = make_custom_state(
        ball_x=10.0, ball_y=5.0,
        ball_vx=1.0, ball_vy=1.0,
        bricks=[brick],
    )
    new_state = check_brick_collisions(state)
    assert new_state.ball.vx < 0, "vx must reverse on corner hit"
    assert new_state.ball.vy < 0, "vy must reverse on corner hit"


def test_simultaneous_two_bricks_both_removed():
    """Ball overlapping two adjacent bricks in the same tick removes both."""
    brick1 = make_brick(y=5, x=10, height=1, width=4)
    brick2 = make_brick(y=5, x=14, height=1, width=4)
    state = make_custom_state(
        ball_x=13.5, ball_y=5.0,
        ball_vx=1.0, ball_vy=1.0,
        bricks=[brick1, brick2],
    )
    new_state = check_brick_collisions(state)
    assert len(new_state.bricks) == 0


def test_simultaneous_two_bricks_single_velocity_reversal():
    """Velocity is reversed exactly once even when two bricks are hit simultaneously.

    Reversing twice would cancel out and leave velocity unchanged — this test
    catches that bug by confirming the sign changed (not stayed the same).
    """
    brick1 = make_brick(y=5, x=10, height=1, width=4)
    brick2 = make_brick(y=5, x=14, height=1, width=4)
    original_vy = 1.0
    state = make_custom_state(
        ball_x=13.5, ball_y=5.0,
        ball_vx=0.0, ball_vy=original_vy,
        bricks=[brick1, brick2],
    )
    new_state = check_brick_collisions(state)
    # Reversed once → negative.  Reversed twice → positive again (wrong).
    assert new_state.ball.vy < 0, (
        "vy must be negative after one reversal; double-reversal would leave it positive"
    )


# ---------------------------------------------------------------------------
# Loss / win condition tests
# ---------------------------------------------------------------------------

def test_check_loss_when_ball_below_field():
    """Ball at the bottom boundary (y >= field_height - 1) triggers loss."""
    field_height = 20
    state = make_custom_state(field_height=field_height, ball_y=float(field_height - 1))
    assert check_loss(state) is True


def test_check_loss_false_when_ball_in_play():
    """Ball one row above the bottom boundary does NOT trigger loss."""
    field_height = 20
    state = make_custom_state(field_height=field_height, ball_y=float(field_height - 2))
    assert check_loss(state) is False


def test_check_win_when_no_bricks():
    """Empty brick list satisfies the win condition."""
    state = make_custom_state(bricks=[])
    assert check_win(state) is True


def test_check_win_false_when_bricks_remain():
    """Non-empty brick list does NOT satisfy the win condition."""
    state = make_custom_state(bricks=[make_brick(y=3, x=5)])
    assert check_win(state) is False


# ---------------------------------------------------------------------------
# NFR regression guard
# ---------------------------------------------------------------------------

def test_tick_rate_constant_meets_nfr():
    """TICK_RATE must be >= 15.0 fps to satisfy the performance NFR.

    This is a regression guard: lowering TICK_RATE below 15 to 'optimise'
    would silently violate the NFR; this test makes the violation visible.
    """
    assert TICK_RATE >= 15.0
