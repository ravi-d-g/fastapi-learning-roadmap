# Day 3 — Python functions and advanced concepts

Day 3 extends the existing Python Workshop at `/playground/day-03`.
Day 2 remains at `/playground`. Both use one FastAPI application and one service.

## Run from the repository root

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
.\.venv\Scripts\python.exe -m workshop.day03
```

The second command runs all 15 references against 30 explicit sample/edge fixtures.
Copyable portal examples also run from the repository root. Their imports use the
`workshop.day03` package, never a hyphenated dotted module name. Existing starter
files are retained; runtime calculations live in the package.

## Ten workbenches

| Topic | Executable demonstration | Enterprise application |
| --- | --- | --- |
| Declarations, returns, hints, docstrings | Efficiency calculation and inspected metadata | Reusable calculation contracts |
| Argument binding | Positional/keyword binding with `/` and `*`, including errors | Explicit configuration APIs |
| Default parameters | Shared mutable list versus fresh `None` default | Prevent cross-request leakage |
| Packing and forwarding | `*args`, `**kwargs`, unpacking into a forwarded call | Service adapters |
| Lambda and iterators | map/filter/sorted/reduce and exhausted iterator | Sensor transformations |
| Scope | LEGB lookup, nonlocal rebinding, mutation and shadowing | Request-local state |
| Closures | Independent counters, late binding and captured defaults | Configurable policy factories |
| Decorators | Parameterized stacking, wraps and awaited async timing | Instrumentation |
| FastAPI architecture | Classification closure and interactive enterprise API | Schemas, repository and dependency injection |
| Practical integration | Fleet summary and assessment | End-to-end service composition |

Every workbench includes editable bounded JSON, an actual Python result, measured
execution duration, an explicit sample expectation, execution explanation,
TypeScript comparison, enterprise use case, reset and copy-code controls.
Custom inputs without an explicit fixture are labeled as having no expected result.
All runtime operations are allowlisted; no visitor source is evaluated.

Python defaults are evaluated at definition time; JavaScript/TypeScript defaults
are evaluated at call time. Python annotations are metadata, not runtime validation.
Pydantic validates HTTP inputs. Python `map`/`filter` are lazy iterators, unlike
JavaScript array methods. JavaScript options objects approximate Python keyword
arguments; they are not a positional-only/keyword-only syntax equivalent.

### A standalone global-rebinding example

The portal reads module scope without changing shared server state. To practice
`global` rebinding locally, run this separate example:

```python
requests_seen = 0


def record_request():
    global requests_seen
    requests_seen += 1
    return requests_seen


assert record_request() == 1
assert record_request() == 2
```

Without `global`, assignment creates a local binding and the read before assignment
raises `UnboundLocalError`. Appending to a referenced list mutates the object and
needs no rebinding declaration. Do not use this toy counter as a concurrent or
multi-worker production metric. Use request-local state or a suitable shared store.

## Fifteen challenges and assessment

The first ten challenge references cover the ten workbenches. Five further
challenges implement weighted averages, keyword-only discount policy, function
composition, stable deduplication and sorting/pagination. Each has a prompt,
sample, expected output, reference source and two explicit fixtures. Write your
own implementation locally before opening a reference, then run your own tests.

The browser executes only reference operations, not learner code. Independent
completion checkboxes are explicitly self-reported. Verified independent mastery
remains **unassessed**. Reference activity, independence claims and quiz scores
occupy separate localStorage fields under `python-workshop-day03-v1`; Day 2 storage
is unaffected. Data is local, editable and not a certification. Clear controls
remove only Day 3 progress. QA runs use temporary browser profiles.

The assessment has 30 single-select questions across nine topics (4 each for the
first three topics, 3 each for the remaining six). It provides explanations,
topic-level results, retry and a 24/30 (80%) passing threshold. Unanswered items
are incorrect. Answers are withheld from the initial catalog, but this is a
learning quiz, not a secure examination system.

## Industrial Asset Intelligence API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/day-03/catalog` | Topics, references, fixtures, question prompts |
| POST | `/api/day-03/execute` | Execute one bounded allowlisted reference |
| POST | `/api/day-03/assessment` | Grade exactly 30 answers |
| GET | `/api/day-03/assets` | Filter, classify, sort and paginate assets |
| GET | `/api/day-03/assets/{asset_id}` | Typed asset detail or 404 |
| GET | `/api/day-03/report` | Fleet counts and actual service duration |
| POST | `/api/day-03/sensor-metrics` | Validated sensor statistics |
| GET | `/api/day-03/efficiency` | Preserved starter efficiency endpoint |
| GET | `/api/day-03/temperature-statistics` | Preserved starter metrics endpoint |

The combined OpenAPI document has **41 HTTP operations across 40 paths**:
17 original asset operations, 15 Day 2 playground operations and 9 Day 3 operations.
Portal HTML and static mounts are excluded from this count.

Asset list parameters: `search`, `active`, `sort` (id/name/temperature/pressure),
`descending`, `offset`, `limit` (1–100), and `threshold` (0–1,000,000).
Filter and sort happen before pagination; `total` is the filtered pre-page count.
Offline classification takes precedence. Active temperatures strictly greater
than the configurable threshold are Critical; equality is Normal. These are
educational policies, not industrial safety limits. Day 2's policy is unchanged.

The dashboard uses Fetch and displays readable metric cards, an asset table,
complete response JSON, actual HTTP status and browser round-trip latency.
`duration_ms` in reports measures only the wrapped Python service invocation;
it is not network latency. Repository reads return copies. Data is read-only,
in-memory, and has no database persistence or production authentication.

JSON bodies are bounded to 64 KiB, including chunked requests. Lesson inputs also
have depth, node, collection, string and numeric bounds. Sensor batches have at
most 100 finite nonnegative readings. Invalid input returns 422; unknown operations
and missing assets return 404. Browser output uses textContent, never HTML from
visitor input. Async timing awaits the coroutine; synchronous timing uses the
same high-resolution monotonic clock. Exceptions propagate to the caller.

## Architecture and deployment

- `main.py`: permanent root `main:app` export.
- `workshop/app.py`: composes Day 2 and Day 3, static routes and safe validation.
- `workshop/legacy.py`, `playground.py`, `playground_catalog.py`: packaged Day 2 runtime.
- `workshop/day03/lessons.py`, `catalog.py`, `questions.py`: teaching and assessment.
- `workshop/day03/schemas.py`, `repository.py`, `services.py`, `api.py`: enterprise layers.
- `workshop/static/day03.*`: same-origin HTML/CSS/JavaScript portal.
- Old Day 2 launch/import files remain compatibility shims. The original lesson
  scripts and Day 1 APIs remain available.

No Render blueprint was present. No new Render service or dependency changes are
introduced. Existing root-checkout commands using `--app-dir
 day-02-collections-and-control-flow` or changing into that folder remain compatible.
The preferred start command, from repository root, is:

```sh
uvicorn main:app --host 0.0.0.0 --port "$PORT"
```

If Render is configured to deploy **only** the Day 2 subdirectory as its Root
Directory, switch that existing service to the repository root after approval;
the new package must be included. Remote Render settings were not accessible and
must not be claimed verified. Keep `pip install -r requirements.txt` as the build
command and `/health` as the health check. No second service is required.

## Verification

```powershell
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m compileall -q main.py workshop tests day-01-python-fundamentals day-02-collections-and-control-flow day-03-functions-and-advanced-concepts
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe tests/browser_day03.py
.\.venv\Scripts\python.exe day-02-collections-and-control-flow/browser_checks.py
```

See `VERIFICATION_RESULTS.txt`, `BROWSER_RESULTS.txt` and `COMPLETION_REPORT.md`
for actual results and limitations. Chromium must be installed for Playwright.
The suite uses 34 Day 3 test functions expanded to 107 collected cases, not 84
separate test functions. Parameterization covers distinct fixtures and boundaries.
Day 4 implementation can begin after review; personal Day 3 mastery still requires
independent coding and explanation.
