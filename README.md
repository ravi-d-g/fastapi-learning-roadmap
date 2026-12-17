# fastapi-learning-roadmap

A 30-day Python and FastAPI learning repository. Day 1 contains Python fundamentals
and progressively richer, read-only FastAPI examples. Day 2 adds collections,
control flow and a tested Industrial Asset Management API. Day 3 adds Python functions, advanced concepts and Industrial Asset Intelligence.
Days 4-30 remain planned.

## Learning objectives

Practice Python values, annotations, conversion, operators, strings and functions;
then apply them to routes, path parameters, searching and asset health summaries.
See [Day 1](day-01-python-fundamentals/README.md) for topics and endpoint examples,
[Day 2](day-02-collections-and-control-flow/README.md) for the complete practical
syllabus and API, and [learning progress](LEARNING_PROGRESS.md) for verified status.
Install Day 2 test tools with `python -m pip install -r requirements-dev.txt`.

Day 2 also includes a browser learning workbench with 73 Python operations,
15 challenges, a 30-question assessment, an asset dashboard and API Explorer.
From the Day 2 directory, run `python -m uvicorn main:app --reload` using the
virtual environment, then open http://localhost:8000/playground.
No Node setup or separate frontend server is required. Optional Chromium tests
use `requirements-browser.txt`; see the Day 2 README for commands and actual results.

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


## Day 3: functions and advanced concepts

Run the combined application from the repository root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Open `/playground` for Day 2 or `/playground/day-03` for Day 3. Both run in the
same service. Day 3 includes ten interactive workbenches, fifteen coding references,
thirty MCQs, and a Fetch dashboard backed by nine new APIs. Runtime modules are
importable packages under `workshop/`; existing Day 2 launch commands retain
compatibility. Day 1 standalone applications remain unchanged.

See [Day 3 documentation](day-03-functions-and-advanced-concepts/README.md),
[tasks](TASKS.md), and the [completion report](day-03-functions-and-advanced-concepts/COMPLETION_REPORT.md)
for architecture, commands, actual test counts, deployment caveats and approval status.
