"""Permanent deployment entry point: uvicorn main:app."""

from workshop.app import app as app
from workshop.legacy import *  # noqa: F403
