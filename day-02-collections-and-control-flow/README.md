# Day 2: Collections, control flow and Industrial Asset Management

## Interactive browser playground

The complete Day 2 workbench is available at **http://localhost:8000/playground**.
It uses this FastAPI backend with local HTML, CSS and vanilla JavaScript. No Node
installation, frontend framework, CDN or separate frontend server is required to
run the playground. Swagger remains at `/docs`; health remains at `/health`.

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
Set-Location day-02-collections-and-control-flow
python -m uvicorn main:app --reload
```

Without activation, from the Day 2 directory use
`..\.venv\Scripts\python.exe -m uvicorn main:app --reload`.
Uvicorn defaults to loopback. Do not expose this educational app publicly as an
authenticated service. Stop the server with Ctrl+C.

### Screens and features

- **Overview:** ten topic coverage cards, attempts, successful reference fixtures,
  self-reported independent practice, cumulative assessment, topic assessments,
  weak concepts, revision guidance, successful API requests and readiness.
- **Topic workbenches:** 73 operations across conditions, for loops, while loops,
  lists, tuples, sets, dictionaries, comprehensions and built-ins. All calculations
  execute predefined Python functions. Sliders/toggles, selectors and JSON collection
  editors provide input. Run, Reset and Copy Code work without external libraries.
- **Execution panels:** actual output, optional prediction comparison, before/after
  state, backend milliseconds and manually navigable traces. For sets, the Venn
  diagram displays Python-computed A-only, intersection and B-only regions.
- **Challenges:** all fifteen references, 31 independently authored fixtures,
  editable inputs, expected outputs, pass/fail, difficulty and revealable source.
  Editing fixture inputs disables that fixture's comparison rather than claiming
  the old expectation still applies. Custom reference execution is not a test pass.
- **Assessment:** 30 questions, three per topic, server-side grading, correct-answer
  explanations, topic results, weak topics and retakes. Topic practice is saved
  separately from the most recent cumulative attempt. Unanswered questions are wrong.
- **Asset dashboard:** API-derived KPIs, temperature bars, status distribution,
  search, activity filtering, sortable columns, pagination, details, groups,
  statistics, dynamic name options, summaries, health maps and numbered records.
  Five simulators call the original lookup, retry, permissions, validation and
  health endpoints. All displayed asset values come from actual GET responses.
- **API Explorer:** all 17 original GET endpoints, editable parameters (including
  invalid values), actual URL, status, round-trip duration, JSON response, optional
  expected JSON comparison, copy actions and parameter reset. Commas split repeated
  `required` and `readings` query values; blank query controls omit that parameter.
- **Preferences:** light/dark theme, responsive navigation and non-sensitive local
  progress persistence. Export JSON or reset progress after confirmation. Theme
  stays unchanged when learning progress is reset.

Reference runs, self-reported independence and assessment scores are distinct.
Readiness requires at least 80% on the latest cumulative assessment plus fifteen
self-reported independent exercises; it is only a suggestion for mentor review.
Browser test profiles are temporary and do not populate the learner's real profile.

### Interactive operation inventory

| Topic | Available operations |
| --- | --- |
| Conditions | health with live sliders/toggle and evaluated branches; parity; grade |
| For loops | positive/negative ranges and trace; nested multiplication matrix; sum/average; asset filtering |
| While loops | break/continue/pass with bounded trace and while-else; factorial; signed reversal/digit sum; bounded retry |
| Lists | append, extend, insert, remove, pop, clear, index, count, sort asc/desc, reverse, copy; slicing, rotation, shallow/deep copies, pagination |
| Tuples | creation/repr, indexing, singleton, packing/unpacking, starred unpacking, swap, nested unpacking, multiple-return temperature statistics |
| Sets | union, intersection, difference, symmetric difference, subset/superset/proper subset/disjoint, deduplication, frozenset, role simulation and Venn regions |
| Dictionaries | all eleven methods; merge, nested path access, manual frequency count, Counter, defaultdict employee grouping and sample asset ID lookup |
| Comprehensions | loop/list/set/dict comparison; square/double/negate transforms; all/even/odd/positive filters; flattening; generator consumption/exhaustion |
| Built-ins | map, filter, zip, strict zip, zip_longest, custom enumerate start, any/all short circuits, reduce trace, statistics and iterator exhaustion |
| Final practice | fifteen references and 31 fixtures, including empty/duplicate/negative/alternative inputs; topic and cumulative assessment |

### Playground API architecture

`playground.py` owns the APIRouter, request/response models, validation, execution,
timing, tracing and assessment grading. `playground_catalog.py` holds the allowlist,
sample inputs, code excerpts, fixtures and question bank. The existing coding
exercise functions and main API helpers are reused where applicable. Importing
the known lesson module is internal; clients cannot select modules or files.
`main.py` mounts `/static` using an absolute path relative to itself and serves the
HTML at `/playground`, independently of the shell's current working directory.

POST execution routes:

```text
/api/playground/conditions
/api/playground/for-loop
/api/playground/while-loop
/api/playground/list
/api/playground/tuple
/api/playground/set
/api/playground/dictionary
/api/playground/comprehension
/api/playground/builtin
/api/playground/challenge/{challenge_id}
```

Additional routes: GET `/api/playground/catalog`, GET
`/api/playground/challenge/{challenge_id}/solution`, GET/POST
`/api/playground/assessment`, and POST `/api/playground/compare`.

Example request to POST `/api/playground/for-loop`:

```json
{"operation":"range","data":{"start":0,"stop":6,"step":2},"has_prediction":true,"prediction":[0,2,4]}
```

The response has `status`, `operation`, `input_data`, `output`, `expected`,
`comparison`, `before`, `after`, `steps`, `duration_ms`, `validation_errors` and
`passed`. The example returns output `[0,2,4]`, passed `true`, and three cumulative
steps. Duration is measured using `time.perf_counter()`; it is not a fixed fixture.
Without a defined fixture or explicit prediction, `passed` is null.

Expected operation errors (missing list values, invalid indices, mismatched zip,
unknown operations) return HTTP 200 with `status="error"` and readable errors.
Malformed requests and structural/bounds violations return HTTP 422; oversized
bodies return 413; unknown challenges return 404. Original API statuses are
unchanged, including retry exhaustion returning 503. Large exact integer outputs,
such as 100!, are decimal strings to avoid JavaScript integer rounding. JSON tuples
are arrays; tuple creation also returns Python repr to demonstrate their syntax.

### Input and security boundaries

- No eval, exec, user-provided imports, shell commands or subprocess execution in
  the request execution path. Only allowlisted operations accept fixed input fields.
- JSON request body capped at 64 KiB, including chunked bodies. Collection inputs
  capped at 100 items each, nesting at five levels, total nodes at 600, strings at
  1,000 characters, keys at 100, and finite numeric magnitudes at 1,000,000.
- Ranges/while loops capped at 100 iterations, matrices at 10 × 10, factorial at
  100, missing-number spans at 101 integers, retry attempts at ten.
- Operation-specific type checks reject booleans as numbers, invalid roles,
  unhashable collection members and arbitrary transformation expressions.
- DOM construction uses text nodes/textContent, never user-provided HTML.
  Validation responses omit raw invalid input and exception context; no stack
  trace, filesystem path or environment value is exposed.
- localStorage contains only theme, operation identifiers, self-reports and scores;
  it does not store request inputs, credentials or sensor secrets.
- The optional browser test harness starts a fixed, local Uvicorn command for QA;
  that process launcher is not exposed through the application.

### Browser and automated verification

From the repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest day-02-collections-and-control-flow/test_main.py day-02-collections-and-control-flow/test_playground.py tests -v
.\.venv\Scripts\python.exe -m ruff format day-02-collections-and-control-flow
.\.venv\Scripts\python.exe -m ruff check day-02-collections-and-control-flow
.\.venv\Scripts\python.exe -m compileall -q day-02-collections-and-control-flow
```

Optional real-browser checks use Python Playwright, without a Node project:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-browser.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe day-02-collections-and-control-flow/browser_checks.py
```

The browser script owns and cleans up a loopback server on a free port. It uses
temporary browser storage and writes screenshots to ignored
`.local-backups/playground-browser/`. Actual results are in `BROWSER_RESULTS.txt`
and `PLAYGROUND_VERIFICATION_RESULTS.txt`. Final combined verification: **282 tests and 4 Day 1 subtests passed**, comprising
202 new playground cases, 78 existing Day 2 cases and 2 Day 1 cases. Ruff,
compilation, dependency consistency and JavaScript syntax checks also passed.
One existing Starlette/HTTPX deprecation warning remains.

Chromium was actually used to exercise all operations and fixtures, all 17 GET
Explorer requests, assessments, clipboard actions, reset, persistence, loading,
intentional offline errors and recovery. Desktop 1440px, tablet 820px and mobile
390px layouts were checked. XSS input is tested as literal text. Unexpected
console errors, failed requests and HTTP errors fail the browser run.

Known limits: Chromium only (Firefox/Safari and real touch devices unverified);
no cross-device progress sync; browser storage is user-editable and is not a
credential or mastery certificate; request duration is machine-dependent;
not a general Python editor/debugger. Code excerpts omit surrounding validation
and imports; use the lesson files for runnable standalone examples. The existing
Starlette/HTTPX deprecation warning remains. The playground itself loads no CDN
assets; the pre-existing Swagger UI retains FastAPI's default documentation assets.

## Standalone Python curriculum

Build confidence translating TypeScript collection idioms into Python, explain
mutation and iterator behavior, and apply reusable functions to a tested API.
This implementation is AI-assisted. Completion does not establish independent
learner mastery. Day 1 is unchanged.

## Setup and execution

Use Python 3.13 (verified: 3.13.17). From the repository root in PowerShell:

```powershell
python -m venv .venv # only if the environment does not already exist
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\Activate.ps1
python day-02-collections-and-control-flow/10_coding_exercises.py
Get-ChildItem day-02-collections-and-control-flow/[0-9][0-9]_*.py | ForEach-Object {
    python $_.FullName
}
python -m uvicorn main:app --app-dir day-02-collections-and-control-flow --reload
```

If activation is unavailable, substitute `.\.venv\Scripts\python.exe` for
`python`. On macOS/Linux use `.venv/bin/python`. Run from the root using `--app-dir`
to avoid confusing Day 1 and Day 2 modules. Open http://127.0.0.1:8000/docs.
Executing a numbered file runs assertions and prints expected and actual results;
it does not start a server. The first four files also retain an `app` import for
their earlier ASGI entry points; these now expose the consolidated application.

## Structure and complete syllabus

| File | Problem and covered concepts |
| --- | --- |
| `01_conditional_statements.py` | Classify asset health: if/elif/else, nested and independent conditions, logical operators, truthy/falsy values, None validation, guard clauses, conditional expressions, match-case |
| `02_for_loops.py` | Process asset records: different collections, range start/stop/step, reverse iteration, nested loops, enumerate, filtering, accumulation, manual min/max, string reversal, duplicate removal |
| `03_while_loops.py` | Terminate reliably: while, break, continue, pass, while-else, for-else, infinite loop prevention, nested termination, factorial, digit sum/reversal, bounded retry |
| `04_list_operations.py` | Transform ordered data: all eleven methods, sorted/reversed, advanced slicing, slice assignment, references, shallow/deep copies, lambda/multiple-key sorting, filtering, pagination, rotation, distinct maxima, complexity |
| `05_tuples_and_unpacking.py` | Return statistics: tuple creation, singleton, indexing/slicing, immutability, mutable contents, count/index, packing/unpacking, starred/nested unpacking, swap, multiple returns, type hints, composite keys |
| `06_set_operations.py` | Compare memberships: all seventeen methods, empty sets, deduplication, algebra, subset/superset/proper subset/disjoint, in-place operators, hashability, frozenset, membership costs, ordered deduplication, missing numbers, permissions |
| `07_dictionary_operations.py` | Index and group: all eleven methods, access/missing keys, get/setdefault, merging, nested dictionaries, live views, copying, fromkeys pitfalls, frequency counting, Counter/defaultdict, grouping/aggregation, lookup optimization, hashability and complexity |
| `08_comprehensions.py` | Produce responses: list/set/dict comprehensions, filtering/transformation, conditional expressions, multiple conditions, nested comprehensions, flattening, generators, lazy/eager execution, scope and memory |
| `09_builtin_functions.py` | Analyze readings: map/filter, zip/strict zip/zip_longest, enumerate, any/all, reduce, sum/min/max/len/sorted, consumption, short-circuiting, empty collections, analytics/validation |
| `10_coding_exercises.py` | Fifteen final challenges listed below |
| `main.py` | Dataset, shared business logic and seventeen GET endpoints |
| `lesson_support.py` | Assertion harness printing expected and actual values |
| `test_main.py` | TestClient integration tests, boundary checks and lesson execution |
| `TASKS.md` | Implementation checklist, separate from personal mastery |
| `EXECUTION_RESULTS.txt` | Actual captured output from all ten lessons |
| `VERIFICATION_RESULTS.txt` | Actual quality, dependency and test command output |

### Methods inventory

- List (11): append, extend, insert, remove, pop, clear, index, count, sort,
  reverse, copy.
- Set (17): add, clear, copy, difference, difference_update, discard,
  intersection, intersection_update, isdisjoint, issubset, issuperset, pop,
  remove, symmetric_difference, symmetric_difference_update, union, update.
- Dict (11): clear, copy, fromkeys, get, items, keys, pop, popitem, setdefault,
  update, values.

### Mentor notes and topic examples

Each module begins with its problem, explanation, TS comparison, complexity and
edge cases. Each `demo()` contains literal sample inputs and expected outputs.
The execution transcript records actual results for every assertion.

| Topic | Sample input → expected result | TypeScript comparison / edge to revisit |
| --- | --- | --- |
| Conditions | `(85,120,True)` → `Critical` | `and/or/not` replace `&&/||/!`; empty Python containers are falsy; test `is None` instead of truthiness when zero is valid |
| For loops | `[3,1,3,2]` → unique `[3,1,2]`, min 1, max 3, odd sum 7 | `for...of`; range excludes stop, negative steps reverse; zero step raises ValueError; empty scans need an explicit sentinel |
| While loops | `5!` → 120; `1203` → digit sum 6, reverse 3021 | No TS loop-else equivalent; negative factorial rejected; negative digit reversal preserves sign; leading zeros disappear |
| Lists | `[1,2,3]`, rotate 1 → `[3,1,2]` | Array spread is shallow like list.copy; missing remove/index raises ValueError; empty pop raises IndexError |
| Tuples | `[35.5,85,45.5,55]` → `(35.5,85,55.25)` | TS tuples are array types; Python tuples prohibit slot mutation; empty statistics return three Nones; unpack count mismatch raises ValueError |
| Sets | required `{read,operate}` minus `{read}` → `{operate}` | JS Set; Python elements must be hashable, order is unspecified; discard tolerates missing values, remove does not |
| Dictionaries | `pump` → `{p:2,u:1,m:1}` | Map plus object-like access; get does not insert; setdefault does; fromkeys can alias one mutable default |
| Comprehensions | `[1,2,3,4]` → even squares `[4,16]` | filter/map combined; generators see later source mutations, are single-use, and avoid allocating the whole result |
| Built-ins | `[1,2,3]` → sum 6/product 6 | some/every → any/all; empty all is True, so sensor validation separately requires nonempty input |
| Challenges | See all fifteen rows below | State input contracts before coding; do not confuse static hints with runtime validation |

For n elements: ordinary scans cost O(n); hash lookups average O(1) with O(n)
worst case; building a set/dict costs O(n) expected time and space. Sorting costs
O(n log n) time and up to O(n) additional space. A slice of k items allocates
O(k); list insertion/removal near the front shifts O(n) elements, while append
and end-pop are amortized O(1). Nested loops multiply iteration counts.
Tuple indexing is O(1); tuple slicing/count/index are O(k)/O(n)/O(n).
Set union/difference are bounded by input sizes; intersection can iterate the
smaller set. Shallow copying traverses one level, deep copying the reachable
object graph. Factorial uses n multiplications but arbitrary-size integers make
bit-level cost greater than O(n). These are teaching estimates, not benchmarks.

## Fifteen coding challenges

All functions live in `10_coding_exercises.py`; exercises 14 and 15 intentionally
reuse `main.py`. Space estimates include result storage. Hash costs are expected;
n denotes input length, r the inclusive missing-number range, k output size.

| # / Function and problem | Explanation / TS comparison | Sample input → expected output | Edges / time; space |
| --- | --- | --- | --- |
| 1 `second_largest` | Track two distinct maxima; like a TS loop/reducer | `[4,4,2,1]` → `2` | <2 unique → None; negatives allowed; O(n); O(1) |
| 2 `ordered_unique` | dict keys retain first insertion; TS `[...new Set(xs)]` | `[3,1,3]` → `[3,1]` | Empty → []; hashable inputs only; O(n); O(n) |
| 3 `missing_numbers` | Subtract observed set from inclusive range; TS Set membership | `[1,3],1,4` → `[2,4]` | Reversed bounds raise ValueError, outside values ignored; O(n+r+k log k); O(n+r) |
| 4 `character_frequencies` | Counter tallies code points; TS Map counter | `pump` → `{p:2,u:1,m:1}` | Empty → {}; case/spaces significant, no grapheme segmentation; O(n); O(n) |
| 5 `first_non_repeating` | Count then scan original order; TS find | `swiss` → `w` | Empty/all repeated → None; O(n); O(n) |
| 6 `are_anagrams` | Compare normalized counters; TS normalize then Map | `Listen,Silent` → True | Ignore whitespace/case; punctuation significant; two empty strings True; no Unicode canonical normalization; O(n+m); O(n+m) |
| 7 `flatten_unique` | One-level flatten then ordered dedup; TS flat + Set | `[[1,2],[2,3]]` → `[1,2,3]` | Empty rows allowed, not recursive; hashable elements; O(n); O(n) |
| 8 `statistics_tuple` | Return min/max/average together; TS tuple return | `[1,2,3]` → `(1,3,2.0)` | Empty → `(None,None,None)`; non-finite rejected; O(n); O(1) |
| 9 `group_employees` | defaultdict lists; TS reduce into Map | Ravi and Maya in Engineering → `{Engineering:[Ravi,Maya]}` | Empty → {}; missing name/department raises KeyError; O(n); O(n) |
| 10 `asset_lookup` | Build index once; TS Map keyed by ID | dataset, key 102 → Electric Motor | Duplicate IDs raise ValueError; empty → {}; O(n) build/O(1) lookup; O(n) |
| 11 `missing_permissions` | Set difference; TS filter over Set | `[read,operate,operate]`, `[read]` → `[operate]` | Duplicate requirements collapse, empty required → []; O(n+m+k log k); O(n+m) |
| 12 `even_squares` | Comprehension; TS filter().map() | `[1,2,-4]` → `[4,16]` | Zero/negative evens valid, empty → []; O(n); O(n) |
| 13 `combine_strict` | Consume strict zip; TS must explicitly check lengths | `[1,2]`, `[a,b]` → `[(1,a),(2,b)]` | Unequal lengths raise ValueError; both empty → []; O(n); O(n) |
| 14 `validate_readings` | any/all with nonempty guard; TS some/every | `[45,85]` → has_readings True, all_valid True, any_critical True | Empty invalid; finite range 0..150 inclusive; >80 critical; O(n); O(1) |
| 15 `sort_and_paginate` | sorted copy then slice; TS toSorted().slice() | dataset, temperature desc, page 1 size 2 → IDs `[102,104]` | Invalid bounds/key/order raise ValueError; far page → []; stable ties; O(n log n); O(n) |

## API contracts

All routes are GET. Collection pagination uses `success`, `total`, `page`,
`page_size`, `total_pages`, `data`. Summary/numbered routes return lists; aggregate
routes return named objects or mappings. HTTP errors consistently use FastAPI's
`detail` field. JSON dictionary ID keys become strings. TypedDict describes asset
fields; `/assets/lookup/{asset_id}` validates its response shape through FastAPI.

| Route | Parameters and response |
| --- | --- |
| `/` | Application name and Running status |
| `/health` | `{"status":"healthy"}` |
| `/assets` | `search=""`, optional `is_active`; `sort_by=id\|name\|temperature\|pressure`, `sort_order=asc\|desc`, `page>=1` default 1, `page_size=1..100` default 10. Search strips whitespace and casefolds; name sorting casefolds; pagination after filtering/sorting |
| `/assets/health` | `temperature=45`, `pressure=90`, `is_active=true`; finite nonnegative readings; returns status and requires_attention |
| `/dashboard` | Total/active/inactive/critical/normal/offline counts and average temperature |
| `/assets/sensor/retry` | `max_attempts=3` (1..10), `success_at=2` (1..20); deterministic attempt logs, HTTP 503 on exhaustion |
| `/assets/temperature/statistics` | minimum, maximum, average, range; null fields for empty dataset |
| `/permissions/check` | `role=viewer\|operator\|admin` default viewer; repeated `required` strings, default read. Returns granted, sorted unique required/missing and simulation=true |
| `/assets/groups` | Health label → full asset records |
| `/assets/status/counts` | All five health labels → counts, including zero counts |
| `/assets/lookup/{asset_id}` | Positive integer ID; O(1) average dictionary lookup; 404 for unknown ID |
| `/assets/summary` | Lightweight id/name/health list |
| `/assets/filter-options` | Sorted unique names and observed health labels |
| `/assets/health-map` | ID → health label |
| `/assets/analytics` | Dashboard + nested temperature statistics + hottest_asset name; null hottest for empty input |
| `/assets/validation` | Optional repeated `readings` values, default dataset temperatures; finite nonnegative query values. Values >150 return all_valid=false; non-finite/negative queries return 422 |
| `/assets/numbered` | Full records with serial_number starting at 1 |

Invalid types, bounds, roles and sort options return 422. Unknown permissions are
denied rather than ignored. A denied permission check returns 200 with
`granted=false` because it computes a simulation result, not a protected action.
An explicit blank `required=` is an unknown permission; omission defaults to read.
An empty reading list can be passed to the Python helper; HTTP omission uses the
dataset, while a blank reading query is invalid.

Health precedence: inactive → Offline; active invalid reading → Invalid reading;
temperature >80 OR pressure >150 → Critical; otherwise temperature >60 OR
pressure >100 → Warning; otherwise Normal. Public queries reject invalid readings
before classification, even for inactive assets. Threshold equality is deliberate.

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/assets?search=PuMP&page_size=1'
Invoke-RestMethod 'http://127.0.0.1:8000/assets/health?temperature=85&pressure=120'
Invoke-RestMethod 'http://127.0.0.1:8000/permissions/check?role=viewer&required=read&required=operate'
Invoke-RestMethod 'http://127.0.0.1:8000/dashboard'
```

Expected permission response:

```json
{"role":"viewer","required":["operate","read"],"missing":["operate"],"granted":false,"simulation":true}
```

Expected dashboard (verified by exact equality in tests):

```json
{"total_assets":4,"active_assets":3,"inactive_assets":1,"critical_assets":1,"normal_assets":2,"offline_assets":1,"average_temperature":55.25}
```

Statistics are minimum 35.5, maximum 85.0, average 55.25, range 49.5.
Electric Motor is hottest; searching pump matches IDs 101 and 104.

## Verification and review

```powershell
python -m ruff format day-02-collections-and-control-flow
python -m ruff check day-02-collections-and-control-flow
python -m compileall -q day-02-collections-and-control-flow
python -m pytest day-02-collections-and-control-flow/test_main.py -v
python -m pytest tests -v
```

See the captured verification output for actual counts and command results.
Tests cover every route, exact KPI values, search, inactive filters, ordering,
pagination, empty results, query errors, invalid/missing IDs, retry success/failure,
permissions, duplicate requirements, sensor bounds and non-finite numbers.
The first test run passed 78 Day 2 cases. The final run is recorded separately.
Starlette emits an HTTPX deprecation warning; HTTPX TestClient works in this
environment. No runtime dependency upgrade was needed.

Review outcomes: replaced undefined starter references to `assets` and
`classify_asset` with shared implementations; bounded retries; added finite-value
checks; prevented empty-statistics division; separated static routes from the
typed lookup route; preserved Day 1. Sorting does not mutate the source dataset.
No assertion expectations were weakened to obtain passing tests.

## Limitations and revision before Day 3

Thresholds, retries and role permissions are educational simulations. Client-supplied
roles are NEVER trusted production authorization. Viewer has read; operator has
read/operate; admin has read/operate/manage. There is no authentication or protected
action. Retry does not contact sensors, sleep, or perform network I/O. No real
physical units or operational safety guarantees are specified.

The four-record dataset is static and in memory. The lookup index is built once;
future mutation would require updating it together with the dataset. There is no
database, persistence, concurrency model, Docker or deployment setup. Statistics
assume ordinary sensor-scale finite values; arbitrary huge floating-point sums
can overflow. Query pagination simulates server pagination but sorts in memory.
Fresh-machine installation, non-Chromium browsers and production load are unverified.

Before Day 3, independently reimplement the fifteen challenges, explain why
`is None` differs from falsiness, predict shallow-copy and generator outputs,
trace loop-else and boundary behavior, and add one test before changing a rule.
Learn to distinguish response validation from Python type hints, and simulation
inputs from trusted authentication data.
