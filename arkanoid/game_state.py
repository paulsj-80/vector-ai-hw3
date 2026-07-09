#
# Copyright 2026 Kealu Inc. All rights reserved.
# Licensed under the Kealu Vector License v1.0 — PATENT PENDING
#
"""Game state dataclasses and factory for the Arkanoid console game."""
from __future__ import annotations

import dataclasses
import enum
from typing import List

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

#: Target frame rate (frames per second).  Must be >= 15 to satisfy the NFR.
TICK_RATE: float = 20.0

#: Default paddle width in terminal columns.
PADDLE_WIDTH: int = 7

#: Number of brick rows in the initial layout.
BRICK_ROWS: int = 4

#: Number of brick columns in the initial layout.
BRICK_COLS: int = 10

#: Width of each brick in terminal columns.
BRICK_WIDTH: int = 5

#: Height of each brick in terminal rows.
BRICK_HEIGHT: int = 1

#: Gap between bricks (columns).
BRICK_COL_GAP: int = 1

#: Row offset for the first brick row from the top of the field.
BRICK_ROW_OFFSET: int = 1


# ---------------------------------------------------------------------------
# Status enum
# ---------------------------------------------------------------------------

class GameStatus(enum.Enum):
    """Terminal states of a game session.

    PLAYING — the game loop is still active.
    WON     — all bricks have been destroyed; player wins.
    LOST    — ball fell below the paddle; player loses.
    """

    PLAYING = "playing"
    WON = "won"
    LOST = "lost"


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclasses.dataclass
class Paddle:
    """Player-controlled paddle that bounces the ball back into the field.

    Attributes:
        x:     Left-most column of the paddle within the field (1-based).
        y:     Row at which the paddle is drawn (typically field_height - 2).
        width: Paddle length in terminal columns.
    """

    x: int
    y: int
    width: int = PADDLE_WIDTH


@dataclasses.dataclass
class Ball:
    """Moving ball whose position and direction change each tick.

    Coordinates are *float* so the ball can travel sub-cell distances per tick,
    enabling smooth-feeling motion even at non-integer speeds.  Integer
    truncation is applied only at render time.

    Attributes:
        x:  Horizontal position (columns, float).
        y:  Vertical position (rows, float).  Increases downward.
        vx: Horizontal velocity (columns per tick).
        vy: Vertical velocity (rows per tick).  Negative means upward.
    """

    x: float
    y: float
    vx: float
    vy: float


@dataclasses.dataclass
class Brick:
    """A single destructible brick in the grid.

    Attributes:
        row:    Grid row index (0-based, for bookkeeping only).
        col:    Grid column index (0-based, for bookkeeping only).
        y:      Terminal row at which the brick is drawn.
        x:      Left-most terminal column of the brick.
        height: Brick height in terminal rows.
        width:  Brick width in terminal columns.
    """

    row: int
    col: int
    y: int
    x: int
    height: int = BRICK_HEIGHT
    width: int = BRICK_WIDTH


@dataclasses.dataclass
class GameState:
    """Immutable snapshot of the complete game world at a single tick.

    Physics functions consume a GameState and return a new one via
    ``dataclasses.replace``; no in-place mutation occurs.

    Attributes:
        paddle:       Current paddle position and dimensions.
        ball:         Current ball position and velocity.
        bricks:       Surviving bricks; an empty list means the player has won.
        status:       One of PLAYING, WON, or LOST.
        field_height: Usable play-field height in terminal rows
                      (excludes the border).
        field_width:  Usable play-field width in terminal columns
                      (excludes the border).
    """

    paddle: Paddle
    ball: Ball
    bricks: List[Brick]
    status: GameStatus
    field_height: int
    field_width: int


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------

def init_game_state(field_height: int, field_width: int) -> GameState:
    """Return a fully initialised ``GameState`` ready for the first game tick.

    The play field is assumed to occupy a rectangle of *field_height* rows by
    *field_width* columns, with row 0 at the top (just inside the border).

    Layout decisions:
    - Paddle is placed at the bottom row (``field_height - 2``), centred.
    - Ball starts one row above the paddle, horizontally aligned with the
      paddle's midpoint, moving diagonally upward (``vx=1.0, vy=-1.0``).
    - Bricks are laid out in a ``BRICK_ROWS × BRICK_COLS`` grid centred
      horizontally, starting at row ``BRICK_ROW_OFFSET`` from the top.

    Args:
        field_height: Usable play-field height in terminal rows.
        field_width:  Usable play-field width in terminal columns.

    Returns:
        A ``GameState`` with status ``PLAYING`` and ``BRICK_ROWS * BRICK_COLS``
        bricks in the upper portion of the field.
    """
    # --- Paddle ---
    paddle_y = field_height - 2
    paddle_x = (field_width - PADDLE_WIDTH) // 2
    paddle = Paddle(x=paddle_x, y=paddle_y, width=PADDLE_WIDTH)

    # --- Ball ---
    # Place ball at the horizontal midpoint of the paddle, one row above it.
    # Diagonal upward velocity ensures the ball immediately interacts with bricks.
    ball_x = float(paddle_x + PADDLE_WIDTH // 2)
    ball_y = float(paddle_y - 1)
    ball = Ball(x=ball_x, y=ball_y, vx=1.0, vy=-1.0)

    # --- Bricks ---
    # Centre the grid horizontally:
    #   total grid width = cols * brick_width + (cols - 1) * gap
    grid_width = BRICK_COLS * BRICK_WIDTH + (BRICK_COLS - 1) * BRICK_COL_GAP
    grid_start_x = (field_width - grid_width) // 2

    bricks: List[Brick] = []
    for row in range(BRICK_ROWS):
        for col in range(BRICK_COLS):
            # Each brick row is separated by one row of space (BRICK_HEIGHT + 1).
            brick_y = BRICK_ROW_OFFSET + row * (BRICK_HEIGHT + 1)
            brick_x = grid_start_x + col * (BRICK_WIDTH + BRICK_COL_GAP)
            bricks.append(Brick(row=row, col=col, y=brick_y, x=brick_x,
                                height=BRICK_HEIGHT, width=BRICK_WIDTH))

    return GameState(
        paddle=paddle,
        ball=ball,
        bricks=bricks,
        status=GameStatus.PLAYING,
        field_height=field_height,
        field_width=field_width,
    )
