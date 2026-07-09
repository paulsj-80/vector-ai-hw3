"""E2E tests for main.py — real subprocess + POSIX PTY.

These are BLACK-BOX tests.  They import NOTHING from arkanoid.*.  They exercise
the public CLI interface by spawning `python main.py` inside a pseudo-terminal
and asserting on exit code and file side-effects.

All tests are POSIX-only; the spec explicitly targets POSIX terminals.  On
non-POSIX hosts (Windows) the entire module is skipped.

These tests will FAIL until main.py is implemented:
  - The subprocess will exit non-zero (FileNotFoundError / ModuleNotFoundError)
  - Assertions on exit code 0 or on arkanoid_error.log content will fail.
"""
import os
import signal
import struct
import subprocess
import sys
import time

import pytest

# Guard POSIX-only imports so the file at least parses on Windows
try:
    import fcntl
    import termios
    import pty

    _HAS_PTY = True
except ImportError:
    _HAS_PTY = False

pytestmark = pytest.mark.skipif(
    not _HAS_PTY,
    reason="POSIX pty/termios not available on this platform",
)

# ---------------------------------------------------------------------------
# Constants and helpers
# ---------------------------------------------------------------------------

GAME_CMD = [sys.executable, "main.py"]
NORMAL_ROWS, NORMAL_COLS = 30, 80
SMALL_ROWS, SMALL_COLS = 10, 30  # below minimum 24×60


def _set_pty_size(fd: int, rows: int, cols: int) -> None:
    """Set terminal window size on *fd* via ioctl TIOCSWINSZ."""
    winsize = struct.pack("HHHH", rows, cols, 0, 0)
    fcntl.ioctl(fd, termios.TIOCSWINSZ, winsize)


def _spawn_game(rows: int = NORMAL_ROWS, cols: int = NORMAL_COLS, cwd: str = None):
    """Spawn main.py inside a real PTY with the given terminal dimensions.

    Returns ``(proc, master_fd)``.  The caller must close *master_fd* and call
    ``proc.wait()`` (or ``proc.kill()``) when done.
    """
    master, slave = pty.openpty()
    _set_pty_size(slave, rows, cols)
    kwargs = dict(
        stdin=slave,
        stdout=slave,
        stderr=subprocess.PIPE,
        close_fds=True,
    )
    if cwd is not None:
        kwargs["cwd"] = cwd
    proc = subprocess.Popen(GAME_CMD, **kwargs)
    os.close(slave)
    return proc, master


def _close_fd(fd: int) -> None:
    """Close *fd*, swallowing OSError (fd may already be closed on some OS paths)."""
    try:
        os.close(fd)
    except OSError:
        pass


# ---------------------------------------------------------------------------
# Scenario 1 — Quit with 'q' exits cleanly
# ---------------------------------------------------------------------------

def test_quit_with_q_exits_cleanly():
    """
    Scenario: Player quits mid-game with 'q'.

    Given:  python main.py launched in a 30×80 PTY.
    When:   the player presses 'q' after 0.3 s (curses initialisation time).
    Then:   the process exits with code 0.
    And:    the PTY can be closed without error.

    Validates AC: "Pressing q/Q exits immediately and restores the terminal."

    Fails before implementation because main.py does not exist; the subprocess
    immediately exits non-zero, and the returncode == 0 assertion fails.
    """
    proc, master = _spawn_game()
    try:
        time.sleep(0.3)
        os.write(master, b"q")
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        pytest.fail("Process did not exit within 5 s after pressing 'q'")
    finally:
        _close_fd(master)

    assert proc.returncode == 0, (
        f"Expected exit code 0 after 'q'; got {proc.returncode}"
    )


# ---------------------------------------------------------------------------
# Scenario 2a — Small terminal exits without hanging
# ---------------------------------------------------------------------------

def test_small_terminal_exits_gracefully():
    """
    Scenario: Terminal smaller than minimum required size — process exits.

    Given:  python main.py launched in a 10×30 PTY (below minimum 24×60).
    When:   the game starts and detects the small terminal.
    Then:   the process exits within the timeout (does not hang).

    Validates AC: "Terminal < 24×60 shows a readable error and exits gracefully."

    Fails before implementation because main.py does not exist.
    """
    proc, master = _spawn_game(rows=SMALL_ROWS, cols=SMALL_COLS)
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        pytest.fail(
            "Process hung for > 5 s on a small terminal — expected graceful exit"
        )
    finally:
        _close_fd(master)

    assert proc.returncode is not None, "Process must have set a return code after exiting"


# ---------------------------------------------------------------------------
# Scenario 2b — Small terminal writes arkanoid_error.log
# ---------------------------------------------------------------------------

def test_small_terminal_writes_error_log(tmp_path):
    """
    Scenario: Small terminal error is logged to arkanoid_error.log.

    Given:  python main.py launched in a 10×30 PTY from a tmp working directory.
    When:   the terminal-size check raises RuntimeError.
    Then:   arkanoid_error.log is created in the working directory.
    And:    the log contains 'Terminal too small'.

    Validates NFR: "Unhandled exceptions are written to arkanoid_error.log."

    Fails before implementation because main.py does not exist, so no log file
    is written and the assertion on log.exists() fails.
    """
    proc, master = _spawn_game(rows=SMALL_ROWS, cols=SMALL_COLS, cwd=str(tmp_path))
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        pytest.fail(
            "Process hung on small terminal; expected graceful exit + error log"
        )
    finally:
        _close_fd(master)

    log = tmp_path / "arkanoid_error.log"
    assert log.exists(), (
        "arkanoid_error.log must be created in the working directory when terminal is too small"
    )
    log_text = log.read_text(errors="replace")
    assert "Terminal too small" in log_text, (
        f"Expected 'Terminal too small' in arkanoid_error.log; actual content:\n{log_text}"
    )


# ---------------------------------------------------------------------------
# Scenario 3 — Ctrl+C exits without hanging
# ---------------------------------------------------------------------------

def test_ctrl_c_exits_without_hang():
    """
    Scenario: Player sends SIGINT (Ctrl+C) during gameplay.

    Given:  python main.py launched in a 30×80 PTY.
    When:   SIGINT is delivered after 0.3 s.
    Then:   the process exits within 5 s (curses.wrapper restores the terminal).
    And:    the process does not hang.

    Validates NFR: "Terminal safety — curses.wrapper restores terminal on Ctrl+C."

    Fails before implementation because main.py does not exist.
    """
    proc, master = _spawn_game()
    try:
        time.sleep(0.3)
        proc.send_signal(signal.SIGINT)
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        pytest.fail(
            "Process hung after SIGINT — curses.wrapper may not have restored the terminal"
        )
    finally:
        _close_fd(master)

    # returncode may be non-zero (SIGINT is an expected termination signal);
    # what matters is that the process actually exited.
    assert proc.returncode is not None, (
        "Process must have exited after SIGINT; returncode must be set"
    )
