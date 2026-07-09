#
# Copyright 2026 Kealu Inc. All rights reserved.
# Licensed under the Kealu Vector License v1.0 — PATENT PENDING
#
"""Arkanoid console game package.

Modules
-------
game_state     — Constants, dataclasses (Paddle, Ball, Brick, GameState),
                 GameStatus enum, and the ``init_game_state`` factory.
physics        — Pure physics functions: paddle/ball movement, wall/paddle/brick
                 collision detection, and the top-level ``tick`` compositor.
renderer       — Curses rendering functions (draw_border, draw_paddle, draw_ball,
                 draw_bricks, draw_message, render_frame).
input_handler  — Non-blocking key reader (get_action) that maps curses key codes
                 to paddle-direction integers.
game_loop      — Tick-rate game loop (run_game_loop) that orchestrates input,
                 physics, and rendering at TICK_RATE frames per second.
"""
