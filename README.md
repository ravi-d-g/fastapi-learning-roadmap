# fastapi-learning-roadmap

A 30-day Python and FastAPI learning repository. Day 1 contains Python fundamentals
and progressively richer, read-only FastAPI examples. Days 2-30 are not implemented.

## Learning objectives

Practice Python values, annotations, conversion, operators, strings and functions;
then apply them to routes, path parameters, searching and asset health summaries.
See [Day 1](day-01-python-fundamentals/README.md) for topics and endpoint examples,
and [learning progress](LEARNING_PROGRESS.md) for verified status.

## Setup

Verified on Windows with Python 3.13.17. Keep the existing environment if present.
For a fresh clone, run from the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

On macOS/Linux use `.venv/bin/python` instead. Requirements preserve the existing
installed package versions; a fresh installation on another machine is unverified.
The local directory can remain `fastapi-day-1`; the intended GitHub repository name
is `fastapi-learning-roadmap`. Avoid moving an existing virtual environment.

## Run

```powershell
.\.venv\Scripts\python.exe day-01-python-fundamentals/coding_exercises.py
.\.venv\Scripts\python.exe -m uvicorn asset_management_api:app --app-dir day-01-python-fundamentals/fastapi_examples --reload
```

Open http://127.0.0.1:8000/docs or http://127.0.0.1:8000/redoc.
OpenAPI JSON: http://127.0.0.1:8000/openapi.json.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/assets/101
Invoke-RestMethod 'http://127.0.0.1:8000/assets/search?search=pump'
```

The full API provides GET `/`, `/health`, `/assets`, `/assets/search`,
`/assets/{asset_id}` and `/dashboard`. It uses an in-memory dataset and has no
persistence, authentication or write endpoints. Health describes temperature and
pressure ranges, independently of whether an asset is active.

## Verification

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
ruff check .
ruff format --check .
```

Ruff 0.14.1 was already available outside the virtual environment. It is an optional
development tool, not a runtime dependency; install that version separately if needed.
On 2026-12-07: all nine Day 1 scripts executed; syntax checks passed; both unittest
methods passed (four real Uvicorn applications, HTTP endpoints and boundary checks).
Original endpoint outputs were compared before and after refactoring and matched.
Swagger/ReDoc HTML and OpenAPI JSON were verified over HTTP; browser rendering was
not tested. See [review report](REVIEW_REPORT.md) for limits and publication status.
