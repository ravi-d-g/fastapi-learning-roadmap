"""Compatibility launcher; use the permanent root main:app for deployment."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from workshop.app import app as app  # noqa: E402
