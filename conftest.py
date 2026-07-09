"""Root conftest.py — ensures the project root is on sys.path for arkanoid imports."""
import os
import sys

# Prepend the repo root so that `from arkanoid.xxx import yyy` works when
# pytest is run from this directory.
sys.path.insert(0, os.path.dirname(__file__))
