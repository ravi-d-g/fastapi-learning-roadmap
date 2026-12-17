"""Curated lessons and independently specified expected fixtures."""

import inspect

from workshop.day03 import lessons as L

ROWS = [
    (
        "returns",
        "Declarations, returns and contracts",
        L.returns,
        {"actual": 85, "expected": 100},
        {
            "efficiency": 85.0,
            "docstring": "Return percent efficiency; reject nonpositive target output.",
            "annotations": {"actual": "float", "expected": "float", "return": "float"},
        },
        (
            "def creates a callable. return ends execution; falling through returns "
            "None. Type hints document contracts but do not validate calls; "
            "docstrings explain semantics."
        ),
        (
            "function efficiency(actual: number, expected = 100): number { return "
            "actual / expected * 100; }"
        ),
        "Document reusable production calculations and validate at system boundaries.",
    ),
    (
        "binding",
        "Argument binding",
        L.argument_binding,
        {"args": ["Pump", 30], "kwargs": {"unit": "C"}},
        {
            "bound": {"asset": "Pump", "reading": 30, "unit": "C"},
            "result": {"asset": "Pump", "reading": 30, "unit": "C"},
        },
        (
            "Python binds arguments before entering the body. / ends positional- "
            "only parameters; * starts keyword-only parameters. Duplicate or "
            "missing bindings raise TypeError. Try placing asset in kwargs or unit "
            "as a third positional value."
        ),
        (
            "function reading(asset: string, options: {reading?: number; unit?: "
            "string}) {} // options simulate keyword arguments"
        ),
        "Keyword-only configuration prevents accidental unit swaps.",
    ),
    (
        "defaults",
        "Defaults and shared mutation",
        L.mutable_defaults,
        {"values": [1, 2]},
        {"shared": [[1], [1, 2]], "safe": [[1], [2]]},
        (
            "Defaults are evaluated once at function definition. A mutable list "
            "survives calls. Use None and allocate inside the function. This "
            "demonstration defines a fresh function for each request."
        ),
        (
            "function append(v: number, bucket: number[] = []) { bucket.push(v); "
            "return bucket; } // JS evaluates defaults each call"
        ),
        "Avoid cross-request state leakage in service helpers.",
    ),
    (
        "packing",
        "Packing, unpacking and forwarding",
        L.packing,
        {"args": [1, 2], "kwargs": {"unit": "C"}},
        {"positional": [1, 2], "keywords": {"unit": "C"}},
        (
            "In declarations *args packs a tuple and **kwargs packs a dictionary. "
            "At calls *sequence and **mapping unpack. Forward both to preserve the "
            "caller contract. Duplicate keywords fail before execution."
        ),
        (
            "const forward = (...args: number[]) => target(...args); // pass named "
            "options as an object"
        ),
        "Build adapters that forward parameters without dropping configuration.",
    ),
    (
        "transform",
        "Lambda and lazy transformations",
        L.transformations,
        {"values": [3, -1, 2]},
        {
            "mapped": [6, -2, 4],
            "exhausted": [],
            "filtered": [3, 2],
            "sorted": [3, 2, -1],
            "sum": 4,
        },
        (
            "lambda is a single-expression callable. map and filter are lazy, "
            "single-pass iterators; sorted returns a new list. reduce combines "
            "values with an explicit empty-input initializer."
        ),
        (
            "values.map(x => x*2); values.filter(x => x>0); "
            "[...values].sort((a,b)=>b-a); values.reduce((a,b)=>a+b,0); // arrays "
            "are eager"
        ),
        "Transform sensor batches without mutating repository records.",
    ),
    (
        "scope",
        "LEGB, mutation and rebinding",
        L.scope,
        {"start": 4},
        {
            "resolution": {
                "local": "shadow",
                "enclosing": 5,
                "global": "module",
                "builtin": 1,
            },
            "mutated": [5],
            "rebound": 5,
        },
        (
            "Names resolve Local, Enclosing, Global, Built-in. Assignment creates a "
            "local unless global or nonlocal declares otherwise. Mutating a list "
            "needs neither. Shadowing hides an outer name. global targets module "
            "scope; nonlocal targets an existing enclosing cell."
        ),
        (
            "let count=4; function increment(){ count += 1; } // lexical closure; "
            "JS has block-scoped let"
        ),
        (
            "Keep request-local state explicit; avoid rebinding shared globals "
            "under concurrency."
        ),
    ),
    (
        "closures",
        "Factories, state and late binding",
        L.closures,
        {"start": 0, "count": 3},
        {"first": [1, 2, 3], "second": 1, "late": [2, 2, 2], "fixed": [0, 1, 2]},
        (
            "A closure retains enclosing cells after the factory returns. Separate "
            "factory calls own independent cells. Loop lambdas capture a shared "
            "cell, not its current value; a default argument freezes the value."
        ),
        (
            "const factory=(start=0)=>()=>++start; // for(let i=0;...) creates "
            "separate loop bindings"
        ),
        (
            "Create independent configurable classifiers; shared counters require "
            "synchronization."
        ),
    ),
    (
        "decorators",
        "Decorators, wraps, stacking and async",
        L.decorators,
        {"value": 4},
        {
            "value": 8,
            "order": [
                "outer before",
                "inner before",
                "function",
                "inner after",
                "outer after",
            ],
            "name": "double",
            "async_value": 8,
        },
        (
            "@outer @inner becomes outer(inner(function)). Entry runs outside-in "
            "and exit inside-out. wraps preserves metadata and __wrapped__. A "
            "parameterized decorator returns a decorator. Async wrappers must await "
            "the wrapped coroutine; timing must surround that await."
        ),
        (
            "const trace = fn => (...args) => fn(...args); const timedAsync = fn => "
            "async (...args) => await fn(...args);"
        ),
        (
            "Instrument service latency while preserving signatures for dependency "
            "injection."
        ),
    ),
    (
        "classification",
        "Services, repositories and dependencies",
        L.classification,
        {"threshold": 80, "values": [80, 81]},
        ["Normal", "Critical"],
        (
            "Separate transport schemas, repository reads and service policy. "
            "Inject the repository with Depends; replace it in tests via "
            "dependency_overrides. Validate finite inputs with Pydantic and map "
            "missing records to HTTP 404."
        ),
        (
            "const classifier=(limit: number)=>(v: "
            "number)=>v>limit?'Critical':'Normal'; // inject repository interfaces"
        ),
        "Use configurable classification closures with typed API responses.",
    ),
    (
        "report",
        "Final assessment and enterprise integration",
        L.report,
        {"values": [40, 90], "threshold": 80},
        {"count": 2, "average": 65.0, "critical": 1},
        (
            "Compose small tested functions into a report. Handle empty inputs, "
            "threshold equality and filtering before pagination. Reference "
            "execution is learning activity, not evidence of independent "
            "implementation."
        ),
        (
            "const report=(xs: number[])=>({count: xs.length, average: xs.length ? "
            "xs.reduce((a,b)=>a+b,0)/xs.length : null});"
        ),
        "Report fleet health and measured service latency in the Fetch dashboard.",
    ),
]
TOPICS = []
OPERATIONS = {}
for key, title, function, sample, expected, explanation, ts, enterprise in ROWS:
    OPERATIONS[key] = function
    TOPICS.append(
        dict(
            id=key,
            title=title,
            sample=sample,
            expected=expected,
            explanation=explanation,
            typescript=ts,
            enterprise=enterprise,
            code=inspect.getsource(function),
        )
    )

EXTRA = [
    (
        "weighted",
        L.weighted,
        {"values": [10, 20], "weights": [1, 3]},
        17.5,
        (
            "Compute a weighted sensor average; reject mismatched lengths or zero "
            "total weight."
        ),
    ),
    (
        "discount",
        L.discount,
        {"value": 100, "rate": 0.2},
        80.0,
        "Use a positional-only price and keyword-only discount rate.",
    ),
    (
        "compose",
        L.compose,
        {"value": 3},
        8,
        "Compose increment then double through a closure.",
    ),
    (
        "deduplicate",
        L.deduplicate,
        {"values": [3, 1, 3]},
        [3, 1],
        "Remove duplicate readings while retaining first-seen order.",
    ),
    (
        "paginate",
        L.paginate,
        {"values": [3, 1, 2], "offset": 1, "limit": 1},
        [2],
        "Sort a copied sequence and return a bounded page.",
    ),
]
CHALLENGES = []
for topic in TOPICS:
    CHALLENGES.append(
        dict(
            id=topic["id"],
            title=topic["title"],
            prompt=topic["explanation"],
            sample=topic["sample"],
            expected=topic["expected"],
            code=topic["code"],
            tests=[dict(input=topic["sample"], expected=topic["expected"])],
        )
    )
for key, function, sample, expected, prompt in EXTRA:
    OPERATIONS[key] = function
    CHALLENGES.append(
        dict(
            id=key,
            title=key.title(),
            prompt=prompt,
            sample=sample,
            expected=expected,
            code=inspect.getsource(function),
            tests=[dict(input=sample, expected=expected)],
        )
    )

# Each fixture is an explicit contract, independent of the implementation.
EDGES = [
    (
        {"actual": 0, "expected": 10},
        {
            "efficiency": 0.0,
            "docstring": "Return percent efficiency; reject nonpositive target output.",
            "annotations": {"actual": "float", "expected": "float", "return": "float"},
        },
    ),
    (
        {"args": ["Valve"], "kwargs": {}},
        {
            "bound": {"asset": "Valve", "reading": 20, "unit": "C"},
            "result": {"asset": "Valve", "reading": 20, "unit": "C"},
        },
    ),
    ({"values": []}, {"shared": [], "safe": []}),
    ({"args": [], "kwargs": {}}, {"positional": [], "keywords": {}}),
    (
        {"values": []},
        {"mapped": [], "exhausted": [], "filtered": [], "sorted": [], "sum": 0},
    ),
    (
        {"start": 0},
        {
            "resolution": {
                "local": "shadow",
                "enclosing": 1,
                "global": "module",
                "builtin": 1,
            },
            "mutated": [1],
            "rebound": 1,
        },
    ),
    (
        {"start": 5, "count": 0},
        {"first": [], "second": 6, "late": [2, 2, 2], "fixed": [0, 1, 2]},
    ),
    (
        {"value": 0},
        {
            "value": 0,
            "order": [
                "outer before",
                "inner before",
                "function",
                "inner after",
                "outer after",
            ],
            "name": "double",
            "async_value": 0,
        },
    ),
    ({"threshold": 80, "values": []}, []),
    ({"values": [], "threshold": 80}, {"count": 0, "average": None, "critical": 0}),
    ({"values": [0], "weights": [1]}, 0.0),
    ({"value": 0, "rate": 1}, 0.0),
    ({"value": 0}, 2),
    ({"values": []}, []),
    ({"values": [], "offset": 0, "limit": 5}, []),
]
for challenge, (data, expected) in zip(CHALLENGES, EDGES, strict=True):
    challenge["tests"].append(dict(input=data, expected=expected))

# Copyable examples run from the repository root with the installed environment.
for spec in TOPICS + CHALLENGES:
    function = OPERATIONS[spec["id"]]
    spec["code"] = (
        "import asyncio\nimport inspect\nfrom functools import wraps, reduce\n"
        "from workshop.day03.lessons import (efficiency, binding, timed, "
        "counter_factory, classification_factory, _SCOPE_VALUE)\n\n"
        + inspect.getsource(function)
        + "\nprint("
        + function.__name__
        + "("
        + repr(spec["sample"])
        + "))\n"
    )
