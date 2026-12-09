"""Test actual Python results, all operation routes, limits and assessment grading."""

from copy import deepcopy
from math import factorial

import pytest
from fastapi.testclient import TestClient
from main import ASSETS, app
from playground_catalog import CHALLENGES, OPERATIONS, QUESTION_ROWS

client = TestClient(app)
CASES = [
    (topic, operation, spec["data"])
    for topic, operations in OPERATIONS.items()
    for operation, spec in operations.items()
]


def run(topic, operation, data, **extra):
    response = client.post(
        "/api/playground/" + topic, json={"operation": operation, "data": data, **extra}
    )
    assert response.status_code == 200, response.text
    return response.json()


@pytest.mark.parametrize(
    "topic,operation,data", CASES, ids=[f"{t}-{o}" for t, o, _ in CASES]
)
def test_every_operation_default(topic, operation, data):
    original = deepcopy(data)
    result = run(topic, operation, data)
    assert result["status"] == "success", result
    assert result["input_data"] == original
    assert result["duration_ms"] >= 0
    assert result["steps"]
    assert result["validation_errors"] == []
    assert data == original
    assert result["passed"] is None  # execution does not imply a solved challenge


EXPECTED = [
    ("conditions", "health", "Critical"),
    ("conditions", "parity", "odd"),
    ("conditions", "grade", "B"),
    ("for-loop", "range", [0, 2, 4, 6, 8]),
    ("for-loop", "matrix", [[1, 2, 3, 4], [2, 4, 6, 8], [3, 6, 9, 12]]),
    ("for-loop", "statistics", {"sum": 10, "average": 2.5}),
    ("while-loop", "control", [1, 2, 4, 5, 6, 7, 8]),
    ("while-loop", "factorial", 120),
    ("while-loop", "digits", {"sum": 6, "reverse": 3021}),
    ("list", "append", {"return_value": None, "collection": [3, 1, 2, 4]}),
    ("list", "extend", {"return_value": None, "collection": [3, 1, 2, 4, 5]}),
    ("list", "insert", {"return_value": None, "collection": [3, 8, 1, 2]}),
    ("list", "remove", {"return_value": None, "collection": [3, 2]}),
    ("list", "pop", {"return_value": 2, "collection": [3, 1]}),
    ("list", "clear", {"return_value": None, "collection": []}),
    ("list", "index", {"return_value": 1, "collection": [3, 1, 2]}),
    ("list", "count", {"return_value": 1, "collection": [3, 1, 2]}),
    ("list", "sort", {"return_value": None, "collection": [1, 2, 3]}),
    ("list", "reverse", {"return_value": None, "collection": [2, 1, 3]}),
    ("list", "copy", {"return_value": [3, 1, 2], "collection": [3, 1, 2]}),
    ("list", "slice", {"return_value": [3, 2], "collection": [3, 1, 2]}),
    ("list", "rotate", {"return_value": [2, 3, 1], "collection": [3, 1, 2]}),
    ("list", "pagination", {"return_value": [3, 1], "collection": [3, 1, 2]}),
    (
        "list",
        "copies",
        {"alias": [[1, 9], [2]], "shallow": [[1, 9], [2]], "deep": [[1], [2]]},
    ),
    ("tuple", "single", {"values": [7], "python_repr": "(7,)"}),
    ("tuple", "unpack", {"left": 1, "right": 2}),
    ("tuple", "starred", {"first": 1, "middle": [2, 3], "last": 4}),
    ("tuple", "swap", {"left": 2, "right": 1}),
    ("tuple", "statistics", [35.5, 85, 55.25]),
    ("dictionary", "clear", {"return_value": None, "collection": {}}),
    ("dictionary", "copy", {"return_value": {"pump": 1}, "collection": {"pump": 1}}),
    (
        "dictionary",
        "fromkeys",
        {"return_value": {"a": 0, "b": 0}, "collection": {"pump": 1}},
    ),
    ("dictionary", "get", {"return_value": 0, "collection": {"pump": 1}}),
    ("dictionary", "items", {"return_value": [["pump", 1]], "collection": {"pump": 1}}),
    ("dictionary", "keys", {"return_value": ["pump"], "collection": {"pump": 1}}),
    ("dictionary", "pop", {"return_value": 1, "collection": {}}),
    ("dictionary", "popitem", {"return_value": ["pump", 1], "collection": {}}),
    (
        "dictionary",
        "setdefault",
        {"return_value": 2, "collection": {"pump": 1, "motor": 2}},
    ),
    (
        "dictionary",
        "update",
        {"return_value": None, "collection": {"pump": 1, "motor": 2}},
    ),
    ("dictionary", "values", {"return_value": [1], "collection": {"pump": 1}}),
    (
        "dictionary",
        "merge",
        {"return_value": {"pump": 1, "motor": 2}, "collection": {"pump": 1}},
    ),
    ("dictionary", "frequency", {"p": 2, "u": 1, "m": 1}),
    ("dictionary", "counter", {"p": 2, "u": 1, "m": 1}),
    (
        "comprehension",
        "compare",
        {
            "loop": [4, 16],
            "list": [4, 16],
            "set": [4, 16],
            "dictionary": {"2": 4, "4": 16},
        },
    ),
    ("comprehension", "generator", {"first_pass": [4, 16], "second_pass": []}),
    ("comprehension", "flatten", [1, 2, 3]),
    ("builtin", "map", [2, 4, 6]),
    ("builtin", "filter", [2]),
    ("builtin", "zip", [[1, "a"]]),
    ("builtin", "strict_zip", [[1, "a"], [2, "b"]]),
    ("builtin", "zip_longest", [[1, "a"], [2, None]]),
    ("builtin", "enumerate", [[1, 10], [2, 20]]),
    ("builtin", "any", {"result": True, "remaining": [0], "evaluated": 2}),
    ("builtin", "all", {"result": False, "remaining": [2], "evaluated": 2}),
    ("builtin", "reduce", 6),
    ("builtin", "exhaustion", {"first": [1, 2, 3], "second": []}),
]


@pytest.mark.parametrize("topic,operation,expected", EXPECTED)
def test_independent_expected_outputs(topic, operation, expected):
    result = run(topic, operation, OPERATIONS[topic][operation]["data"])
    assert result["output"] == expected


CHALLENGE_CASES = [
    (index, row[1], case, data, expected)
    for index, row in enumerate(CHALLENGES, 1)
    for case, (data, expected) in enumerate(row[4])
]


@pytest.mark.parametrize("index,operation,case,data,expected", CHALLENGE_CASES)
def test_all_challenge_fixtures(index, operation, case, data, expected):
    result = run(f"challenge/{index}", operation, data, case_id=case)
    assert result["status"] == "success"
    assert result["output"] == expected
    assert result["expected"] == expected
    assert result["passed"] is True


def test_custom_challenge_does_not_inherit_expected_result():
    result = run("challenge/1", "second_largest", {"values": [10, 7]}, case_id=0)
    assert result["output"] == 7
    assert result["passed"] is None
    assert "Edited input" in result["comparison"]


@pytest.mark.parametrize("prediction,passed", [("odd", True), ("even", False)])
def test_prediction_comparison(prediction, passed):
    result = run(
        "conditions",
        "parity",
        {"number": 7},
        has_prediction=True,
        prediction=prediction,
    )
    assert result["passed"] is passed


@pytest.mark.parametrize(
    "topic,operation,data",
    [
        ("for-loop", "range", {"start": 0, "stop": 10, "step": 0}),
        ("for-loop", "range", {"start": 0, "stop": 1000, "step": 1}),
        ("for-loop", "matrix", {"rows": 11, "columns": 2}),
        ("while-loop", "factorial", {"number": 101}),
        ("while-loop", "factorial", {"number": -1}),
        ("while-loop", "control", {"limit": 101, "trigger": 3, "action": "pass"}),
        ("list", "pop", {"values": [], "index": 0}),
        ("list", "remove", {"values": [1], "value": 2}),
        ("list", "slice", {"values": [1], "start": 0, "stop": 1, "step": 0}),
        ("list", "pagination", {"values": [1], "page": 0, "page_size": 2}),
        ("tuple", "unpack", {"values": [1]}),
        ("tuple", "index", {"values": [], "index": 0}),
        ("set", "permissions", {"role": "root", "required": ["read"]}),
        ("dictionary", "popitem", {"mapping": {}}),
        ("dictionary", "nested", {"mapping": {"a": 1}, "path": ["b"]}),
        (
            "comprehension",
            "compare",
            {"values": [1], "transform": "__import__", "filter": "all"},
        ),
        ("builtin", "strict_zip", {"left": [1], "right": []}),
        ("conditions", "parity", {"number": True}),
        ("conditions", "parity", {"number": "7"}),
        ("conditions", "grade", {"score": 101}),
        (
            "conditions",
            "health",
            {"temperature": 1, "pressure": 2, "is_active": "false"},
        ),
        ("list", "append", {"values": ["wrong"], "value": 2}),
        ("list", "append", {"values": [1], "value": 2, "code": "print(1)"}),
        ("list", "__class__", {"values": []}),
        ("challenge/3", "missing_numbers", {"values": [], "start": 0, "stop": 1000}),
        ("challenge/10", "asset_lookup", {"ids": [101, 101]}),
        ("challenge/10", "asset_lookup", {"ids": [999]}),
    ],
)
def test_operation_errors_are_safe(topic, operation, data):
    result = run(topic, operation, data)
    assert result["status"] == "error"
    assert result["validation_errors"]
    assert result["passed"] is False
    assert "Traceback" not in str(result)


@pytest.mark.parametrize(
    "body",
    [
        '{"operation":"parity","data":{"number":NaN}}',
        '{"operation":"parity","data":{"number":Infinity}}',
        '{"operation":"parity","data":{"number":1e309}}',
        '{"operation":"parity","data":{"number":1000001}}',
        '{"operation":"parity","data":',
        '{"operation":"parity","data":{"number":1},"code":"bad"}',
    ],
)
def test_malformed_and_nonfinite_json(body):
    response = client.post(
        "/api/playground/conditions",
        content=body,
        headers={"content-type": "application/json"},
    )
    assert response.status_code == 422
    assert response.json()["detail"]


def test_resource_bounds():
    for data in (
        {"values": list(range(101))},
        {"values": [[[[[[1]]]]]]},
        {"text": "x" * 1001},
    ):
        response = client.post(
            "/api/playground/list", json={"operation": "copy", "data": data}
        )
        assert response.status_code == 422
    response = client.post("/api/playground/list", content=b"x" * 65537)
    assert response.status_code == 413
    result = run("while-loop", "factorial", {"number": 100})
    assert result["output"] == str(factorial(100))  # no JS integer rounding


def test_boundaries_and_short_circuits():
    assert run("for-loop", "range", {"start": 5, "stop": 0, "step": -2})["output"] == [
        5,
        3,
        1,
    ]
    assert run("for-loop", "statistics", {"values": []})["output"] == {
        "sum": 0,
        "average": None,
    }
    assert run("while-loop", "factorial", {"number": 0})["output"] == 1
    assert run("while-loop", "digits", {"number": -120})["output"] == {
        "sum": 3,
        "reverse": -21,
    }
    for action, expected in [
        ("break", [1, 2]),
        ("continue", [1, 2, 4]),
        ("pass", [1, 2, 3, 4]),
    ]:
        result = run(
            "while-loop", "control", {"limit": 4, "trigger": 3, "action": action}
        )
        assert result["output"] == expected
    for op, expected in [("any", False), ("all", True)]:
        result = run("builtin", op, {"values": []})
        assert result["output"] == {"result": expected, "remaining": [], "evaluated": 0}


def test_set_regions_and_permissions():
    result = run("set", "union", {"a": [1, 2, 2], "b": [2, 3]})
    assert result["output"] == {
        "result": [1, 2, 3],
        "regions": {"only_a": [1], "both": [2], "only_b": [3]},
    }
    result = run(
        "set", "permissions", {"role": "viewer", "required": ["operate", "operate"]}
    )
    assert result["output"] == {
        "missing": ["operate"],
        "granted": False,
        "simulation": True,
    }


def test_static_catalog_and_solution_routes():
    for path in ["/playground", "/static/css/styles.css", "/static/js/app.js", "/docs"]:
        assert client.get(path).status_code == 200
    catalog = client.get("/api/playground/catalog").json()
    assert len(catalog["topics"]) == 10 and len(catalog["challenges"]) == 15
    assert len(catalog["api_paths"]) == 17
    for index in range(1, 16):
        assert (
            "def "
            in client.get(f"/api/playground/challenge/{index}/solution").json()["code"]
        )
    assert client.get("/api/playground/challenge/16/solution").status_code == 404
    assert (
        client.post(
            "/api/playground/challenge/0", json={"operation": "x", "data": {}}
        ).status_code
        == 404
    )
    assert client.get("/static/../main.py").status_code == 404


def test_assessment_grading_and_retake():
    questions = client.get("/api/playground/assessment").json()
    assert len(questions) == 30
    assert all("answer" not in question for question in questions)
    answers = {str(index): row[3] for index, row in enumerate(QUESTION_ROWS, 1)}
    result = client.post("/api/playground/assessment", json={"answers": answers}).json()
    assert result["correct"] == 30 and result["percent"] == 100
    assert result["weak_topics"] == []
    answers["1"] = 0
    result = client.post("/api/playground/assessment", json={"answers": answers}).json()
    assert result["correct"] == 29 and result["weak_topics"] == ["1"]
    assert result["results"][0]["explanation"]
    assert result["topics"]["1"] == {"correct": 2, "total": 3}
    assert (
        client.post("/api/playground/assessment", json={"answers": {}}).json()[
            "correct"
        ]
        == 0
    )
    for answers in ({"31": 0}, {"1": 3}, {"1": True}):
        assert (
            client.post(
                "/api/playground/assessment", json={"answers": answers}
            ).status_code
            == 422
        )


def test_compare_and_no_global_mutation():
    response = client.post(
        "/api/playground/compare",
        json={"expected": {"a": 1, "b": 2}, "actual": {"b": 2, "a": 1}},
    )
    assert response.json() == {"passed": True}
    before = deepcopy(ASSETS)
    run("for-loop", "assets", {"search": "pump", "is_active": True})
    run(
        "challenge/15",
        "sort_and_paginate",
        {"sort_by": "name", "sort_order": "desc", "page": 1, "page_size": 2},
    )
    assert ASSETS == before
