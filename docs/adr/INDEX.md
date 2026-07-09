# docs/adr — Architecture Decision Records

Architecture decisions for the Arkanoid console game, written before
implementation.  Each record captures the context, constraints, and trade-offs
that led to the decision.

## Module Map

| File | Status | Decision |
|------|--------|----------|
| `0001-python-curses-standard-library-only.md` | Accepted | Use Python's built-in `curses` module with no third-party packages |
| `0002-pure-logic-rendering-separation.md` | Accepted | Separate pure game logic from curses I/O to enable zero-mock unit testing |
