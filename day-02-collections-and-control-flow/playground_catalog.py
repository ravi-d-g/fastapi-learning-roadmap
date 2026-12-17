"""Compatibility exports for the packaged Day 2 runtime."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from workshop.playground_catalog import *  # noqa: E402,F403
