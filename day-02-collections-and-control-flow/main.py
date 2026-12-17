"""Compatibility entry point for existing Render start commands."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from workshop.app import app as app  # noqa: E402
from workshop.legacy import *  # noqa: E402,F403
