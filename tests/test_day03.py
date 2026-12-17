"""Day 3 behavioral and HTTP contracts, including independent expected fixtures."""

import asyncio
import inspect
from copy import deepcopy
from math import isfinite
from time import sleep

import pytest
from fastapi.testclient import TestClient

from workshop.app import app
from workshop.day03 import lessons as L
from workshop.day03.catalog import CHALLENGES, TOPICS
from workshop.day03.questions import QUESTIONS
from workshop.day03.repository import AssetRepository, get_repository
from workshop.day03.schemas import Asset
from workshop.day03.services import fleet_report

client = TestClient(app)
FIXTURES = [(c["id"], t) for c in CHALLENGES for t in c["tests"]]


@pytest.mark.parametrize(
    "operation,case",
    FIXTURES,
    ids=[f"{name}-{i}" for i, (name, _) in enumerate(FIXTURES)],
)
def test_reference_contract(operation, case):
    original = deepcopy(case)
    response = client.post(
        "/api/day-03/execute", json={"operation": operation, "data": case["input"]}
    )
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["output"] == case["expected"]
    assert result["expected"] == case["expected"]
    assert result["matches"] is True
    assert result["duration_ms"] >= 0
    assert result["explanation"]
    assert case == original


@pytest.mark.parametrize("spec", TOPICS, ids=[s["id"] for s in TOPICS])
def test_copyable_topic_example(spec, capsys):
    exec(compile(spec["code"], "<trusted reference>", "exec"), {})
    assert capsys.readouterr().out.strip()
    assert spec["typescript"] and spec["enterprise"]


@pytest.mark.parametrize(
    "data",
    [
        {"operation": "__import__", "data": {}},
        {"operation": "transform", "data": {"values": [1] * 101}},
        {"operation": "closures", "data": {"count": 101}},
        {"operation": "closures", "data": {"count": -1}},
        {"operation": "closures", "data": {"count": True}},
        {"operation": "returns", "data": {"expected": 0}},
        {"operation": "weighted", "data": {"values": [1], "weights": []}},
        {"operation": "weighted", "data": {"values": [1], "weights": [0]}},
        {"operation": "discount", "data": {"rate": 2}},
        {"operation": "transform", "data": {"values": ["bad"]}},
        {"operation": "scope", "data": {"start": 10001}},
        {"operation": "packing", "data": {"args": ["x" * 1001]}},
        {"operation": "returns", "data": {}, "source": "print(1)"},
        {"operation": "returns", "data": {"unknown": 1}},
    ],
)
def test_bounded_invalid_inputs(data):
    assert client.post("/api/day-03/execute", json=data).status_code in (404, 422)


@pytest.mark.parametrize(
    "args,kwargs",
    [
        ([], {}),
        ([], {"asset": "Pump"}),
        (["Pump", 1, "C"], {}),
        (["Pump", 1], {"reading": 2}),
    ],
)
def test_binding_errors(args, kwargs):
    assert "error" in L.argument_binding(dict(args=args, kwargs=kwargs))


def test_mutable_defaults_isolated_between_requests():
    payload = {"operation": "defaults", "data": {"values": [1, 2]}}
    assert (
        client.post("/api/day-03/execute", json=payload).json()["output"]
        == client.post("/api/day-03/execute", json=payload).json()["output"]
    )


def test_return_hints_and_docstring():
    assert L.efficiency.__annotations__["return"] is float
    assert L.efficiency.__doc__
    assert L.efficiency(50) == 50


def test_counter_independence():
    a, b = L.counter_factory(), L.counter_factory(10)
    assert (a(), a(), b(), a()) == (1, 2, 11, 3)


def test_threshold_boundary():
    classify = L.classification_factory(80)
    assert [classify(x) for x in [79, 80, 81]] == ["Normal", "Normal", "Critical"]


def test_timing_is_measured_and_metadata_preserved():
    @L.timed
    def slow(value: int):
        """A measured service."""
        sleep(0.01)
        return value

    result = slow(3)
    assert result["result"] == 3 and result["duration_ms"] >= 8
    assert slow.__name__ == "slow" and slow.__doc__ == "A measured service."
    assert "value" in inspect.signature(slow).parameters


def test_async_timing_awaits_body():
    @L.timed
    async def slow():
        await asyncio.sleep(0.01)
        return 7

    result = asyncio.run(slow())
    assert result["result"] == 7 and result["duration_ms"] >= 8


def test_timed_exception_propagates():
    @L.timed
    def fail():
        raise ValueError("failure")

    with pytest.raises(ValueError, match="failure"):
        fail()


def test_repository_copy_isolation():
    repo = AssetRepository()
    repo.list()[0].name = "Changed"
    assert repo.get(101).name == "Industrial Pump"


def test_dependency_override():
    class FakeRepository(AssetRepository):
        def list(self):
            return [
                Asset(id=9, name="Test", temperature=99, pressure=10, is_active=True)
            ]

    app.dependency_overrides[get_repository] = FakeRepository
    try:
        assert client.get("/api/day-03/assets").json()["total"] == 1
        assert client.get("/api/day-03/assets/9").json()["classification"] == "Critical"
        assert client.get("/api/day-03/report").json()["result"]["critical"] == 1
    finally:
        app.dependency_overrides.clear()


def test_empty_repository_report():
    class Empty(AssetRepository):
        def list(self):
            return []

    assert fleet_report(Empty())["result"]["average_temperature"] is None


def test_filter_sort_pagination():
    result = client.get(
        "/api/day-03/assets?search=pump&sort=temperature&descending=true&limit=1"
    ).json()
    assert result["total"] == 2
    assert result["items"][0]["id"] == 104
    assert (
        client.get("/api/day-03/assets?active=false").json()["items"][0][
            "classification"
        ]
        == "Offline"
    )
    assert client.get("/api/day-03/assets?offset=99").json()["items"] == []


@pytest.mark.parametrize(
    "path",
    [
        "/api/day-03/assets?limit=0",
        "/api/day-03/assets?offset=-1",
        "/api/day-03/assets?sort=__dict__",
        "/api/day-03/assets?threshold=nan",
        "/api/day-03/efficiency?actual_output=inf",
        "/api/day-03/efficiency?expected_output=0",
        "/api/day-03/temperature-statistics?readings=nan",
    ],
)
def test_query_validation(path):
    assert client.get(path).status_code == 422


def test_missing_asset():
    assert client.get("/api/day-03/assets/999").status_code == 404


def test_sensor_metrics():
    response = client.post(
        "/api/day-03/sensor-metrics", json={"readings": [30, 50, 70]}
    )
    assert response.status_code == 200
    assert response.json() == dict(total_readings=3, minimum=30, maximum=70, average=50)


@pytest.mark.parametrize("readings", [[], [-1], [1] * 101, ["bad"]])
def test_sensor_validation(readings):
    assert (
        client.post(
            "/api/day-03/sensor-metrics", json={"readings": readings}
        ).status_code
        == 422
    )


def test_nonfinite_json_is_safely_rejected():
    response = client.post(
        "/api/day-03/sensor-metrics",
        content='{"readings":[NaN]}',
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
    assert "NaN" not in response.text


def test_body_limit():
    response = client.post("/api/day-03/execute", content="x" * 65537)
    assert response.status_code == 413


def test_unknown_source_is_never_executed():
    response = client.post(
        "/api/day-03/execute",
        json={"operation": "exec", "data": {"source": "raise SystemExit"}},
    )
    assert response.status_code == 404


def test_catalog_inventory_and_hidden_answers():
    result = client.get("/api/day-03/catalog").json()
    assert len(result["topics"]) == 10 and len(result["challenges"]) == 15
    assert len(result["questions"]) == 30
    assert len({q["topic"] for q in result["questions"]}) == 9
    assert all(
        "answer" not in q and "explanation" not in q for q in result["questions"]
    )


@pytest.mark.parametrize(
    "correct,passed", [(0, False), (23, False), (24, True), (30, True)]
)
def test_assessment_threshold(correct, passed):
    answers = [q["answer"] if i < correct else None for i, q in enumerate(QUESTIONS)]
    result = client.post("/api/day-03/assessment", json={"answers": answers}).json()
    assert result["correct"] == correct and result["passed"] is passed
    assert sum(t["correct"] for t in result["topics"].values()) == correct
    assert all(r["explanation"] for r in result["results"])


@pytest.mark.parametrize("answers", [[0] * 29, [0] * 31, [4] * 30, [True] * 30])
def test_assessment_validation(answers):
    assert (
        client.post("/api/day-03/assessment", json={"answers": answers}).status_code
        == 422
    )


def test_report_has_real_duration_and_expected_counts():
    result = client.get("/api/day-03/report").json()
    assert result["result"] == dict(
        total=4, active=3, critical=1, average_temperature=55.25, threshold=80
    )
    assert isfinite(result["duration_ms"]) and result["duration_ms"] >= 0


@pytest.mark.parametrize(
    "path", ["/playground", "/playground/day-03", "/health", "/docs", "/openapi.json"]
)
def test_portal_and_root_smoke(path):
    assert client.get(path).status_code == 200


def test_day03_route_inventory():
    paths = client.get("/openapi.json").json()["paths"]
    assert len([p for p in paths if p.startswith("/api/day-03/")]) == 9
