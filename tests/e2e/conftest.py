"""E2E conftest — patches GAME_CMD to use an absolute path to main.py.

The test module defines GAME_CMD as [sys.executable, "main.py"] (relative).
When Popen is called with cwd set to a tmp directory, Python looks for
"main.py" relative to that tmp directory and fails.  This conftest replaces
GAME_CMD with an absolute path at import time so all E2E tests can use a
non-default cwd without losing the script reference.
"""
import os
import sys

import tests.e2e.test_cli as _test_cli

_MAIN_PY = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "main.py")
)
_test_cli.GAME_CMD = [sys.executable, _MAIN_PY]
