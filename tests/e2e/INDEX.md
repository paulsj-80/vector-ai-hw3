# tests/e2e — End-to-End Tests

End-to-end tests that spawn `python main.py` in a real POSIX PTY and verify
observable process behaviour: exit code, timeout safety, and file side effects.

## Key Abstractions

- **`spawn_game(rows, cols)`** — opens a master/slave PTY pair, sets the
  terminal size via `TIOCSWINSZ`, and launches `python main.py` as a subprocess
  with stdin/stdout connected to the PTY slave.
- **`set_pty_size(fd, rows, cols)`** — issues the `TIOCSWINSZ` ioctl to
  configure the PTY dimensions before the game starts.

## Design Constraints

- Tests are POSIX-only (require the `pty` stdlib module).
- Tests import nothing from `arkanoid.*` — they are true black-box tests.
- Each test enforces a 5-second `proc.wait()` timeout to catch hangs.

## Module Map

| File | Purpose |
|------|---------|
| `__init__.py` | Package marker (empty) |
| `conftest.py` | Patches `GAME_CMD` to the absolute path of `main.py` |
| `test_cli.py` | 4 E2E scenarios: quit with `q`, small terminal, error log, `Ctrl+C` |
