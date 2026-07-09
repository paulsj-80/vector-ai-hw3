#
# Copyright 2026 Kealu Inc. All rights reserved.
# Licensed under the Kealu Vector License v1.0 — PATENT PENDING
#
"""Pure physics functions for the Arkanoid console game.

All functions take a GameState and return a (possibly modified) GameState.
No curses calls, no I/O — fully unit-testable.
"""
from __future__ import annotations

import dataclasses
import math
from typing import List

from arkanoid.game_state import Ball, Brick, GameState, GameStatus, Paddle


# ---------------------------------------------------------------------------
# Paddle
# ---------------------------------------------------------------------------

def move_paddle(state: GameState, direction: int) -> GameState:
    """Move the paddle left (-1) or right (+1) by one column, clamped to field.

    Args:
        state:     Current game state.
        direction: -1 to move left, +1 to move right, 0 for no movement.

    Returns:
        New ``GameState`` with the paddle x-coordinate updated.  All other
        fields are unchanged.  The paddle is silently clamped so it cannot
        cross the left (column 1) or right (``field_width - paddle.width - 1``)
        boundary.
    """
    p = state.paddle
    new_x = p.x + direction
    # Boundaries are 1 cell inside the border on each side so the paddle
    # characters never overlap the border glyphs drawn by win.border().
    new_x = max(1, min(new_x, state.field_width - p.width - 1))
    new_paddle = dataclasses.replace(p, x=new_x)
    return dataclasses.replace(state, paddle=new_paddle)


# ---------------------------------------------------------------------------
# Ball
# ---------------------------------------------------------------------------

def move_ball(state: GameState) -> GameState:
    """Advance the ball by its velocity vector for one tick.

    Args:
        state: Current game state.

    Returns:
        New ``GameState`` with ``ball.x += ball.vx`` and ``ball.y += ball.vy``.
    """
    b = state.ball
    new_ball = dataclasses.replace(b, x=b.x + b.vx, y=b.y + b.vy)
    return dataclasses.replace(state, ball=new_ball)


# ---------------------------------------------------------------------------
# Collision: walls
# ---------------------------------------------------------------------------

def check_wall_collisions(state: GameState) -> GameState:
    """Reverse ball velocity components on left, right, and top wall contacts.

    The bottom wall has no reflection — falling past it is a loss condition
    handled separately by ``check_loss``.  Using ``abs``/``-abs`` instead of
    sign-flip ensures the ball always bounces *away* from the wall even if
    floating-point drift moved it slightly past the boundary.

    Args:
        state: Current game state (ball already moved this tick).

    Returns:
        New ``GameState`` with corrected ball velocity.
    """
    b = state.ball
    vx, vy = b.vx, b.vy

    # Left border is at column 0; playfield starts at column 1.
    if b.x <= 1:
        vx = abs(vx)   # force rightward

    # Right border is at field_width - 1; playfield ends at field_width - 2.
    if b.x >= state.field_width - 2:
        vx = -abs(vx)  # force leftward

    # Top border is at row 0; playfield starts at row 1.
    if b.y <= 1:
        vy = abs(vy)   # force downward

    new_ball = dataclasses.replace(b, vx=vx, vy=vy)
    return dataclasses.replace(state, ball=new_ball)


# ---------------------------------------------------------------------------
# Collision: paddle
# ---------------------------------------------------------------------------

def check_paddle_collision(state: GameState) -> GameState:
    """Reverse ball vy upward when the ball overlaps the paddle.

    Uses integer truncation of the ball's float coordinates so the test is
    consistent with how the ball is rendered.  ``vy = -abs(vy)`` always
    produces an upward direction regardless of sign, preventing the degenerate
    case where the ball clips through the paddle if it enters at high speed.

    Args:
        state: Current game state (wall collisions already resolved this tick).

    Returns:
        New ``GameState`` with ``ball.vy`` negated if the ball overlaps the
        paddle; otherwise returns *state* unchanged.
    """
    b = state.ball
    p = state.paddle
    ball_col = int(b.x)
    ball_row = int(b.y)

    # Ball must be on the exact paddle row and within the paddle's horizontal span.
    if ball_row == p.y and p.x <= ball_col < p.x + p.width:
        new_ball = dataclasses.replace(b, vy=-abs(b.vy))
        return dataclasses.replace(state, ball=new_ball)

    return state


# ---------------------------------------------------------------------------
# Collision: bricks
# ---------------------------------------------------------------------------

def _ball_hits_brick(b: Ball, brick: Brick) -> bool:
    """Return True if the ball's bounding box overlaps *brick*.

    Row test uses floor(ball.y); column test checks *both* floor and ceil of
    ball.x.  The dual-column test means a ball whose float x sits exactly on a
    brick boundary is counted as hitting *both* adjacent bricks in the same
    tick, which is the desired behaviour for the simultaneous-collision edge case.

    Args:
        b:    Current ball state.
        brick: Brick to test against.

    Returns:
        True when the ball overlaps *brick*; False otherwise.
    """
    by = int(b.y)
    # Fast vertical reject — most bricks are in different rows.
    if not (brick.y <= by < brick.y + brick.height):
        return False
    bx_floor = int(b.x)
    bx_ceil = math.ceil(b.x)
    return (brick.x <= bx_floor < brick.x + brick.width or
            brick.x <= bx_ceil < brick.x + brick.width)


def check_brick_collisions(state: GameState) -> GameState:
    """Remove all bricks hit this tick and reverse ball velocity exactly once.

    Collision resolution uses a *penetration-depth* heuristic to determine which
    velocity component to flip:

    - ``horiz_inside`` — how many cells the ball centre overlaps the brick
      horizontally (distance to nearest left/right edge).
    - ``vert_inside``  — same measure for top/bottom edges.

    Rules (applied simultaneously, enabling corner detection):
    - If ``horiz_inside <= vert_inside``: left/right edge (or corner) → flip vx.
    - If ``vert_inside <= horiz_inside``: top/bottom edge (or corner) → flip vy.
    - Corner hit satisfies *both* conditions → both vx and vy flip.

    When multiple bricks are hit in the same tick, all are removed but velocity
    is reversed only *once* (based on the first hit brick).  Applying reversal
    per brick would cancel out and leave the velocity unchanged.

    Args:
        state: Current game state (paddle collisions already resolved this tick).

    Returns:
        New ``GameState`` with hit bricks removed and ball velocity updated.
        Returns *state* unchanged if no bricks were hit.
    """
    b = state.ball

    hit: List[Brick] = [br for br in state.bricks if _ball_hits_brick(b, br)]
    if not hit:
        return state

    surviving = [br for br in state.bricks if br not in hit]

    # Use the first hit brick as the reference geometry for the depth calculation.
    # All bricks have the same height/width so the choice only matters for corner
    # cases where the ball straddles two bricks — the first brick's geometry is
    # representative.
    ref = hit[0]
    vx, vy = b.vx, b.vy

    bx_int = int(b.x)
    by_int = int(b.y)

    # Minimum distance from ball centre to each pair of opposite edges.
    horiz_inside = min(bx_int - ref.x, ref.x + ref.width - 1 - bx_int)
    vert_inside = min(by_int - ref.y, ref.y + ref.height - 1 - by_int)

    if horiz_inside <= vert_inside:
        # Ball entered from a left/right side (or corner) — horizontal bounce.
        vx = -vx
    if vert_inside <= horiz_inside:
        # Ball entered from a top/bottom side (or corner) — vertical bounce.
        vy = -vy

    new_ball = dataclasses.replace(b, vx=vx, vy=vy)
    return dataclasses.replace(state, ball=new_ball, bricks=surviving)


# ---------------------------------------------------------------------------
# Terminal conditions
# ---------------------------------------------------------------------------

def check_loss(state: GameState) -> bool:
    """Return True when the ball has fallen below the bottom of the play field.

    The loss threshold is ``field_height - 1`` (the row occupied by the border
    or just beyond the last playable row), so a ball that merely grazes the
    paddle row but is not caught still counts as a loss on the next tick.

    Args:
        state: Current game state.
    """
    return state.ball.y >= state.field_height - 1


def check_win(state: GameState) -> bool:
    """Return True when all bricks have been destroyed.

    Args:
        state: Current game state.
    """
    return len(state.bricks) == 0


# ---------------------------------------------------------------------------
# Full tick
# ---------------------------------------------------------------------------

def tick(state: GameState, direction: int) -> GameState:
    """Advance the game by one tick and return the updated state.

    Applies the full physics pipeline in order:

    1. ``move_paddle``          — apply player input.
    2. ``move_ball``            — advance ball position by velocity.
    3. ``check_wall_collisions``— reflect off left, right, and top borders.
    4. ``check_paddle_collision``— reflect off paddle (if hit).
    5. ``check_brick_collisions``— remove struck bricks, reflect ball.
    6. Status update            — set WON or LOST if terminal condition reached.

    If the state is already WON or LOST the tick is a no-op, so it is safe to
    call even after the game has ended.

    Args:
        state:     Current game state.
        direction: Paddle movement: -1 (left), 0 (none), +1 (right).

    Returns:
        New ``GameState`` reflecting all changes for this tick.
    """
    if state.status != GameStatus.PLAYING:
        return state

    state = move_paddle(state, direction)
    state = move_ball(state)
    state = check_wall_collisions(state)
    state = check_paddle_collision(state)
    state = check_brick_collisions(state)

    # Loss is checked before win so that an impossible simultaneous condition
    # (no bricks remaining AND ball off screen) is treated as a loss.
    if check_loss(state):
        state = dataclasses.replace(state, status=GameStatus.LOST)
    elif check_win(state):
        state = dataclasses.replace(state, status=GameStatus.WON)

    return state
