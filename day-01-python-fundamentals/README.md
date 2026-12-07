# Day 1: Python fundamentals and FastAPI

## Objectives and topics

Understand Python values and collections, annotate functions, handle conversions,
combine conditions, format strings, and build simple HTTP routes.

| File | Learning purpose | Origin |
| --- | --- | --- |
| `variables_and_data_types.py` | Scalars, list, tuple, set, dict and None | Added during review |
| `type_hints_and_conversion.py` | Annotations, numeric conversion, ValueError, truthiness | Added during review |
| `operators.py` | Arithmetic, comparisons, boolean logic, membership, assignment | Added during review |
| `strings_and_formatting.py` | strip, casefold, replace, split, join, slicing, f-strings | Added during review |
| `coding_exercises.py` | Search, averages, functions, empty inputs and assertions | Added during review |
| `fastapi_examples/hello_api.py` | First GET route | Original main.py |
| `fastapi_examples/asset_list_api.py` | Collections and JSON responses with tags | Original main2.py |
| `fastapi_examples/path_parameters_api.py` | Integer path conversion | Original main3.py |
| `fastapi_examples/asset_management_api.py` | Search, 404 errors and dashboard | Original main5.py; day1.py was identical |

The original workspace had no standalone fundamentals scripts. The five added files
are supplementary practice, not a claim that these exercises existed before review.

## Setup and execution

From the repository root, use the [root setup instructions](../README.md#setup).
Run every standalone exercise in PowerShell:

```powershell
Get-ChildItem day-01-python-fundamentals/*.py | ForEach-Object {
    & .\.venv\Scripts\python.exe $_.FullName
}
.\.venv\Scripts\python.exe -m uvicorn asset_management_api:app --app-dir day-01-python-fundamentals/fastapi_examples --reload
```

Replace `asset_management_api` with `hello_api`, `asset_list_api`, or
`path_parameters_api` to run each earlier implementation. Run one at a time on port
8000, or specify another `--port`. Executing API files directly only defines the app.

## Endpoints

All routes below use GET.

| Application | Route | Behavior |
| --- | --- | --- |
| hello_api | `/` | Welcome message |
| asset_list_api | `/assets` | Two assets, including tag lists |
| path_parameters_api | `/assets/{asset_id}` | Echo integer ID and its type; no resource lookup |
| asset_management_api | `/` | Application metadata |
| asset_management_api | `/health` | Service health |
| asset_management_api | `/assets` | Four assets |
| asset_management_api | `/assets/search?search=pump` | Trimmed, case-insensitive name search |
| asset_management_api | `/assets/{asset_id}` | Asset data and Healthy/Critical status |
| asset_management_api | `/dashboard` | Counts and average temperature |
| Every app | `/docs`, `/redoc`, `/openapi.json` | API documentation |

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/assets/search?search=%20PuMP%20'
Invoke-RestMethod http://127.0.0.1:8000/dashboard
```

Search returns IDs 101 and 104. Empty search returns all four assets; unmatched
search returns HTTP 200 with an empty list. Asset 102 is Critical. Asset 103 is
Healthy despite being inactive: health uses temperature 20-80 and pressure 50-150,
including boundaries. No physical units are specified by the original API.
The dashboard returns:

```json
{"total_assets":4,"active_assets":3,"inactive_assets":1,"critical_assets":1,"average_temperature":55.25}
```

For the full API, `/assets/999` returns 404 with `Asset 999 not found`;
`/assets/abc` and `/assets/1.5` return 422. The introductory path-parameter app accepts
any integer, including 999, because it demonstrates conversion rather than lookup.

## Actual verification: 2026-12-07

PASS: all nine scripts executed, four exercise assertions, syntax checks, HTTP
startup of all four apps, all application routes, case/whitespace/empty/no-match
searches, missing resources, invalid IDs, documentation HTML and OpenAPI schemas.
PASS: health boundaries and empty-dashboard behavior; original response comparisons.
Reproduce API checks with `python -m unittest discover -s tests -v` in the environment.
Unverified: documentation rendering in a browser and clean installation elsewhere.
