"""Behavioral API, boundary, regression and executable-lesson tests."""

import importlib.util
import runpy
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import workshop.legacy as main

client = TestClient(main.app)
ROOT = Path(__file__).parent


@pytest.mark.parametrize(
    "path,expected",
    [
        ("/", {"application": "Day 2 Asset Management", "status": "Running"}),
        ("/health", {"status": "healthy"}),
        (
            "/assets/temperature/statistics",
            {"minimum": 35.5, "maximum": 85.0, "average": 55.25, "range": 49.5},
        ),
        (
            "/assets/status/counts",
            {
                "Normal": 2,
                "Warning": 0,
                "Critical": 1,
                "Offline": 1,
                "Invalid reading": 0,
            },
        ),
        (
            "/assets/health-map",
            {"101": "Normal", "102": "Critical", "103": "Offline", "104": "Normal"},
        ),
        (
            "/assets/validation",
            {"has_readings": True, "all_valid": True, "any_critical": True},
        ),
    ],
)
def test_exact_endpoint_results(path, expected):
    response = client.get(path)
    assert response.status_code == 200
    assert response.json() == expected


def test_dashboard_and_analytics():
    expected = dict(
        total_assets=4,
        active_assets=3,
        inactive_assets=1,
        critical_assets=1,
        normal_assets=2,
        offline_assets=1,
        average_temperature=55.25,
    )
    assert client.get("/dashboard").json() == expected
    assert client.get("/assets/analytics").json() == {
        **expected,
        "hottest_asset": "Electric Motor",
        "temperature": {
            "minimum": 35.5,
            "maximum": 85.0,
            "average": 55.25,
            "range": 49.5,
        },
    }


@pytest.mark.parametrize(
    "query,ids",
    [
        ("", [101, 102, 103, 104]),
        ("?search=%20PuMP%20", [101, 104]),
        ("?is_active=true", [101, 102, 104]),
        ("?is_active=false", [103]),
        ("?search=pump&is_active=false", []),
        ("?search=absent", []),
        ("?sort_by=temperature&sort_order=desc", [102, 104, 101, 103]),
        ("?sort_by=name", [104, 102, 101, 103]),
        ("?page=2&page_size=2", [103, 104]),
        ("?page=99", []),
    ],
)
def test_assets_queries(query, ids):
    response = client.get("/assets" + query)
    assert response.status_code == 200
    assert [a["id"] for a in response.json()["data"]] == ids


def test_pagination_metadata():
    body = client.get("/assets?page=2&page_size=3").json()
    assert (body["total"], body["total_pages"], body["page"], body["page_size"]) == (
        4,
        2,
        2,
        3,
    )
    assert client.get("/assets?search=absent").json()["total_pages"] == 0


@pytest.mark.parametrize(
    "path",
    [
        "/assets?page=0",
        "/assets?page_size=0",
        "/assets?page_size=101",
        "/assets?page=x",
        "/assets?sort_by=unknown",
        "/assets?sort_order=down",
        "/assets?is_active=maybe",
        "/assets/lookup/abc",
        "/assets/lookup/1.5",
        "/assets/lookup/-1",
        "/assets/lookup/0",
        "/assets/sensor/retry?max_attempts=0",
        "/assets/sensor/retry?max_attempts=11",
        "/assets/sensor/retry?success_at=21",
        "/assets/sensor/retry?success_at=0",
        "/permissions/check?role=root",
        "/assets/health?temperature=-1",
        "/assets/health?temperature=nan",
        "/assets/health?pressure=inf",
        "/assets/health?temperature=-inf",
        "/assets/validation?readings=nan",
        "/assets/validation?readings=inf",
        "/assets/validation?readings=-1",
    ],
)
def test_invalid_queries(path):
    response = client.get(path)
    assert response.status_code == 422
    assert response.json()["detail"]


@pytest.mark.parametrize(
    "temperature,pressure,active,expected",
    [
        (45, 90, True, "Normal"),
        (60, 100, True, "Normal"),
        (60.1, 100, True, "Warning"),
        (80, 150, True, "Warning"),
        (80.1, 100, True, "Critical"),
        (45, 150.1, True, "Critical"),
        (100, 200, False, "Offline"),
        (-1, 90, True, "Invalid reading"),
        (float("nan"), 90, True, "Invalid reading"),
        (45, float("inf"), True, "Invalid reading"),
    ],
)
def test_classification(temperature, pressure, active, expected):
    assert main.classify_asset(temperature, pressure, active) == expected


def test_health_route():
    body = client.get("/assets/health?temperature=85&pressure=120").json()
    assert body["status"] == "Critical" and body["requires_attention"] is True
    assert client.get("/assets/health?is_active=false").json()["status"] == "Offline"


def test_retry_success():
    body = client.get("/assets/sensor/retry").json()
    assert body == {
        "success": True,
        "attempts": 2,
        "logs": [
            {"attempt": 1, "status": "Failed"},
            {"attempt": 2, "status": "Connected"},
        ],
    }


def test_retry_failure():
    response = client.get("/assets/sensor/retry?max_attempts=2&success_at=3")
    assert response.status_code == 503
    body = response.json()["detail"]
    assert body["success"] is False and body["attempts"] == 2
    assert len(body["logs"]) == 2
    assert all(log["status"] == "Failed" for log in body["logs"])


@pytest.mark.parametrize(
    "role,required,granted,missing",
    [
        ("viewer", ["read"], True, []),
        ("viewer", ["operate"], False, ["operate"]),
        ("operator", ["read", "operate", "operate"], True, []),
        ("admin", ["manage", "unknown"], False, ["unknown"]),
    ],
)
def test_permissions(role, required, granted, missing):
    response = client.get(
        "/permissions/check", params={"role": role, "required": required}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["granted"] is granted
    assert body["missing"] == missing
    assert body["required"] == sorted(set(required))
    assert body["simulation"] is True


def test_grouping():
    groups = client.get("/assets/groups").json()
    assert {key: [a["id"] for a in value] for key, value in groups.items()} == {
        "Normal": [101, 104],
        "Critical": [102],
        "Offline": [103],
    }


def test_lookup():
    assert client.get("/assets/lookup/102").json() == main.ASSETS[1]
    assert client.get("/assets/lookup/999").status_code == 404


def test_summary_options_numbered():
    summary = client.get("/assets/summary").json()
    assert len(summary) == 4
    assert summary[0] == {"id": 101, "name": "Industrial Pump", "health": "Normal"}
    options = client.get("/assets/filter-options").json()
    assert options == {
        "names": [
            "Cooling Pump",
            "Electric Motor",
            "Industrial Pump",
            "Pressure Valve",
        ],
        "health": ["Critical", "Normal", "Offline"],
    }
    numbered = client.get("/assets/numbered").json()
    assert [a["serial_number"] for a in numbered] == [1, 2, 3, 4]
    assert [
        {k: v for k, v in a.items() if k != "serial_number"} for a in numbered
    ] == main.ASSETS


def test_sensor_validation():
    assert (
        client.get("/assets/validation?readings=0&readings=150").json()["all_valid"]
        is True
    )
    assert client.get("/assets/validation?readings=151").json()["all_valid"] is False
    assert main.validate_readings([]) == {
        "has_readings": False,
        "all_valid": False,
        "any_critical": False,
    }
    assert main.validate_readings([float("nan")])["all_valid"] is False


def test_empty_collections(monkeypatch):
    monkeypatch.setattr(main, "ASSETS", [])
    assert client.get("/assets").json()["data"] == []
    assert client.get("/dashboard").json()["total_assets"] == 0
    assert client.get("/assets/analytics").json()["hottest_asset"] is None
    assert client.get("/assets/temperature/statistics").json() == {
        "minimum": None,
        "maximum": None,
        "average": None,
        "range": None,
    }
    assert client.get("/assets/groups").json() == {}
    assert client.get("/assets/validation").json()["all_valid"] is False


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_nonfinite_statistics(value):
    with pytest.raises(ValueError):
        main.temperature_statistics([value])


@pytest.mark.parametrize(
    "path", sorted(ROOT.glob("[0-9][0-9]_*.py")), ids=lambda p: p.stem
)
def test_executable_lessons(path):
    runpy.run_path(str(path), run_name="__main__")


def test_exercise_edge_cases():
    spec = importlib.util.spec_from_file_location(
        "exercises", ROOT / "10_coding_exercises.py"
    )
    exercises = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(exercises)
    assert exercises.second_largest([2, 2]) is None
    assert exercises.second_largest([-3, -1, -2]) == -2
    assert exercises.first_non_repeating("aabb") is None
    assert exercises.character_frequencies("") == {}
    assert exercises.are_anagrams("Dormitory", "Dirty room")
    assert not exercises.are_anagrams("a!", "a")
    assert exercises.flatten_unique([[], []]) == []
    assert exercises.group_employees([]) == {}
    assert exercises.asset_lookup([]) == {}
    assert exercises.missing_permissions([], []) == []
    assert exercises.even_squares([]) == []
    assert exercises.combine_strict([], []) == []
    with pytest.raises(ValueError):
        exercises.combine_strict([1], [])
    with pytest.raises(ValueError):
        exercises.asset_lookup([main.ASSETS[0], main.ASSETS[0]])
    with pytest.raises(ValueError):
        exercises.missing_numbers([], 3, 1)
    with pytest.raises(ValueError):
        main.sort_and_paginate([], page=0)


def test_route_inventory():
    paths = client.get("/openapi.json").json()["paths"]
    assert {
        path
        for path in paths
        if not path.startswith(("/api/playground/", "/api/day-03/"))
    } == {
        "/",
        "/health",
        "/assets",
        "/assets/health",
        "/dashboard",
        "/assets/sensor/retry",
        "/assets/temperature/statistics",
        "/permissions/check",
        "/assets/groups",
        "/assets/status/counts",
        "/assets/lookup/{asset_id}",
        "/assets/summary",
        "/assets/filter-options",
        "/assets/health-map",
        "/assets/analytics",
        "/assets/validation",
        "/assets/numbered",
    }
    assert all(
        set(operations) == {"get"}
        for path, operations in paths.items()
        if not path.startswith(("/api/playground/", "/api/day-03/"))
    )
