# 0001: Python + Standard-Library curses, POSIX-Only

## Status

Accepted

## Context

We need a runtime and I/O framework for a console Arkanoid game.  The game must
run in a terminal without requiring the user to install any packages beyond a
standard Python distribution.  The target audience is developers on POSIX
systems (Linux, macOS, WSL); Windows support is explicitly out of scope for
this release.

Constraints:
- No package installation step for end users.
- Must run on Python 3.8+.
- Terminal must be fully restored on normal exit, Ctrl+C, and unhandled exceptions.
- Minimum supported terminal size is 24 rows × 60 columns.

Alternatives considered:
- **`blessed` / `urwid` / `rich`** — higher-level terminal libraries that
  simplify drawing, but require `pip install` and add packaging complexity.
- **`pygame` (graphical)** — out of scope; the spec explicitly requires a
  console interface.
- **Raw ANSI escape codes** — portable but fragile; cursor addressing, screen
  clearing, and terminal restore would need to be reimplemented manually.
  `curses` already provides all of this.

## Decision

Use Python's built-in `curses` module as the sole terminal I/O layer.  Wrap all
curses initialisation in `curses.wrapper()` so the terminal is restored
automatically on every exit path.  Pre-flight terminal-size validation is done
via `os.get_terminal_size()` (POSIX `TIOCGWINSZ`) *before* `curses.initscr()`.
No third-party packages are declared or required.

## Consequences

**Positive:**
- Zero installation friction — `python main.py` is the only command needed.
- `curses.wrapper` guarantees terminal restoration on normal exit, `KeyboardInterrupt`,
  and re-raised exceptions.
- `curses` is battle-tested on POSIX platforms and behaves consistently across
  Linux and macOS.

**Negative:**
- `curses` is not available on native Windows without `windows-curses`; Windows
  support is deferred.
- Wide-character alignment edge cases (e.g., CJK terminals with double-width glyphs)
  are not handled.
- `curses` API is low-level; draw helpers in `renderer.py` add a thin abstraction
  layer but do not eliminate all boilerplate.
