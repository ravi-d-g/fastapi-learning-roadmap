# Day 3 completion report — 2026-12-17

Local implementation is verified. The user approved commit and push on
2026-12-18, including the Day 2 theme alignment. Publication and live deployment
results will be reported after the push; `f0cfae6` is the pre-existing Day 2 commit.

## Delivered

All ten requested topics are covered: declarations/returns/hints/docstrings;
argument binding; defaults and mutation; packing/unpacking/forwarding;
lambda/map/filter/sorted/reduce/laziness; scope/global/nonlocal/shadowing;
closures/factories/late binding; decorators/wraps/stacking/async; reusable FastAPI
layers; and the practical assessment/enterprise integration.

The portal has ten workbenches with editable inputs, real Python outputs,
explicit sample expectations, explanations, TypeScript comparisons, enterprise
examples, reset and copy controls. Fifteen challenge references include thirty
sample/edge fixtures. Thirty MCQs provide explanations, topic scores, retry and
an 80% target. Independent practice is self-reported separately from reference
runs; verified independent mastery is unassessed.

The Industrial Asset Intelligence dashboard makes actual Fetch requests and shows
metric cards, asset rows, HTTP status, JSON and measured round-trip latency.
Python decorators measure real service execution. Repositories, response schemas,
DI overrides, filtering, sorting, pagination, sensor metrics and reports are
implemented. Visitor source is never executed; inputs and bodies are bounded.

One permanent root `main:app` composes both days. Day 2 launchers remain compatible,
Day 1 source is unchanged, and the original `/playground` stays available. The new
module is `/playground/day-03`. No new dependency or Render service is introduced.

## Actual verification

| Check | Result |
| --- | --- |
| Combined pytest | **389 passed**, plus **4 Day 1 subtests** |
| Day 3 pytest | **107 collected and passed cases**, from **34 test functions** |
| Reference target comparison | 84 separate functions was a reference target; actual count is 34, with parameterized cases |
| Reference CLI | All **30 fixtures** passed |
| Ruff formatting | **60 files** already formatted |
| Ruff lint | All checks passed |
| compileall | Exit 0 across root/runtime/tests/Days 1–3 |
| JavaScript syntax | Node `--check` exit 0 |
| Dependency consistency | `pip check`: no broken requirements |
| Day 2 Chromium | Full existing interaction suite passed |
| Day 3 Chromium | Ten workbenches, 15 challenges/30 fixtures, quiz, persistence, reset/copy, safe rendering, errors/recovery, mobile/desktop passed |
| Local HTTP smoke | Nine Day 3 operations, `/health`, `/docs`, `/openapi.json` passed |
| API inventory | **9 new operations**, **41 total operations across 40 OpenAPI paths** |
| Live Render | Baseline requests timed out; new deployment not attempted |

The pytest run retains one existing Starlette/HTTPX deprecation warning. Browser
checks use Chromium and temporary profiles; they do not establish learner mastery.
Desktop/mobile screenshots were inspected locally under the ignored
`.local-backups/day03-browser` directory. Initial failures were corrected before
these passing results: migrated-module monkeypatching, route-inventory scope,
a navigation-label encoding issue, and cramped mobile navigation.

Raw evidence: [pytest and checks](VERIFICATION_RESULTS.txt),
[Day 3 browser and HTTP checks](BROWSER_RESULTS.txt),
[Day 2 browser checks](../day-02-collections-and-control-flow/BROWSER_RESULTS.txt).

## Files and migration

- Added root `main.py` and `TASKS.md`; updated root README and learning progress.
- Added `workshop/app.py` and package initializers for application composition.
- Packaged the existing Day 2 runtime in `workshop/legacy.py`, `playground.py`,
  `playground_catalog.py`, `exercises.py` and `lesson_support.py`.
- Converted Day 2 `main.py`, `playground.py`, and `playground_catalog.py` to
  compatibility shims; added the Day 3 navigation link and adapted regression
  imports/inventory assertions to the combined application.
- Added `workshop/day03/{lessons,catalog,questions,schemas,repository,services,api}.py`
  and `__main__.py` for the runnable fixture suite.
- Added `workshop/static/day03.{html,css,js}`.
- Preserved the supplied Day 3 starter functions; replaced its standalone app/router
  with compatibility exports and repaired the starter test import.
- Added `tests/test_day03.py` and `tests/browser_day03.py`.
- Added Day 3 README, completion report and verification artifacts; refreshed the
  Day 2 browser result/date. Original draft backups remain ignored locally.

## Publication and remaining limits

Proposed commit:

`feat(day-03): complete Python functions and FastAPI practical assessment`

The user explicitly approved committing and pushing on 2026-12-18. The reviewed
changes include the matching Day 2 light/dark theme, shared component styles,
overview and split workbenches. After push, verify the existing Render service,
live portal, health, docs, all Day 3 APIs and Day 2 regression endpoints.

No Render configuration file was present. The preferred start command is
`uvicorn main:app --host 0.0.0.0 --port "$PORT"` from the repository root. Old
Day 2 launch commands work when the full repository is available. Render's remote
Root Directory/build settings remain unverified; a service restricted to deploying
only the Day 2 folder must use the repository root to include `workshop/`.

The dataset is educational, read-only and in-memory. Production persistence,
authentication, multi-worker shared state, other browsers and fresh-machine
installation are outside this verified implementation. The live service's status
cannot be established from the timed-out probes. No implementation/test failure
remains in the completed local checks.

Day 4 development can proceed after review. Personal Day 4 learning readiness
requires independently implementing the Day 3 challenges and explaining their
edge cases; it is not inferred from reference runs or automated tests.
