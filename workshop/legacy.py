"""In-memory teaching API. Thresholds, retries and permissions are simulations."""

from collections import Counter, defaultdict
from math import isfinite
from pathlib import Path as FilePath
from typing import Annotated, Literal, TypedDict

from fastapi import FastAPI, HTTPException, Path, Query
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from workshop.playground import BodyLimitMiddleware
from workshop.playground import router as playground_router


class Asset(TypedDict):
    id: int
    name: str
    temperature: float
    pressure: float
    is_active: bool


ASSETS: list[Asset] = [
    dict(id=101, name="Industrial Pump", temperature=45.5, pressure=90, is_active=True),
    dict(id=102, name="Electric Motor", temperature=85.0, pressure=120, is_active=True),
    dict(id=103, name="Pressure Valve", temperature=35.5, pressure=80, is_active=False),
    dict(id=104, name="Cooling Pump", temperature=55.0, pressure=95, is_active=True),
]
ASSET_LOOKUP = {asset["id"]: asset for asset in ASSETS}
PERMISSIONS = {
    "viewer": frozenset({"read"}),
    "operator": frozenset({"read", "operate"}),
    "admin": frozenset({"read", "operate", "manage"}),
}
Role = Literal["viewer", "operator", "admin"]
SortKey = Literal["id", "name", "temperature", "pressure"]
Reading = Annotated[float, Query(ge=0, allow_inf_nan=False)]
app = FastAPI(title="Day 2 - Industrial Asset Management", version="1.0.0")
app.add_middleware(BodyLimitMiddleware)
app.include_router(playground_router)
STATIC_DIR = (
    FilePath(__file__).resolve().parent.parent
    / "day-02-collections-and-control-flow"
    / "static"
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.exception_handler(RequestValidationError)
async def safe_playground_validation(request, error: RequestValidationError):
    if request.url.path.startswith("/api/playground/"):
        # Avoid echoing invalid NaN/Infinity or arbitrary input in error payloads.
        return JSONResponse(
            status_code=422,
            content={
                "detail": [
                    {"loc": list(item["loc"]), "msg": item["msg"], "type": item["type"]}
                    for item in error.errors()
                ]
            },
        )
    return await request_validation_exception_handler(request, error)


@app.get("/playground", include_in_schema=False)
def playground_page() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


def classify_asset(temperature: float, pressure: float, is_active: bool) -> str:
    """Offline takes precedence; thresholds are educational, not engineering limits."""
    if not is_active:
        return "Offline"
    if not all(isfinite(value) and value >= 0 for value in (temperature, pressure)):
        return "Invalid reading"
    if temperature > 80 or pressure > 150:
        return "Critical"
    if temperature > 60 or pressure > 100:
        return "Warning"
    return "Normal"


def asset_status(asset: Asset) -> str:
    return classify_asset(asset["temperature"], asset["pressure"], asset["is_active"])


def temperature_statistics(values: list[float]) -> dict[str, float | None]:
    if any(not isfinite(value) for value in values):
        raise ValueError("Readings must be finite")
    if not values:
        return dict(minimum=None, maximum=None, average=None, range=None)
    low, high = min(values), max(values)
    return dict(
        minimum=low, maximum=high, average=sum(values) / len(values), range=high - low
    )


def status_counts(records: list[Asset]) -> dict[str, int]:
    counts = Counter(asset_status(asset) for asset in records)
    return {
        status: counts[status]
        for status in ("Normal", "Warning", "Critical", "Offline", "Invalid reading")
    }


def dashboard_data(records: list[Asset]) -> dict[str, object]:
    counts = status_counts(records)
    active = sum(asset["is_active"] for asset in records)
    return dict(
        total_assets=len(records),
        active_assets=active,
        inactive_assets=len(records) - active,
        critical_assets=counts["Critical"],
        normal_assets=counts["Normal"],
        offline_assets=counts["Offline"],
        average_temperature=temperature_statistics(
            [asset["temperature"] for asset in records]
        )["average"],
    )


def sort_and_paginate(
    records: list[Asset],
    sort_by: SortKey = "id",
    sort_order: Literal["asc", "desc"] = "asc",
    page: int = 1,
    page_size: int = 10,
) -> list[Asset]:
    if page < 1 or not 1 <= page_size <= 100:
        raise ValueError("Page must be positive; page size must be 1..100")
    if sort_by not in ("id", "name", "temperature", "pressure"):
        raise ValueError("Unknown sort key")
    if sort_order not in ("asc", "desc"):
        raise ValueError("Unknown sort order")
    ordered = sorted(
        records,
        key=lambda a: a[sort_by].casefold() if sort_by == "name" else a[sort_by],
        reverse=sort_order == "desc",
    )
    offset = (page - 1) * page_size
    return ordered[offset : offset + page_size]


def retry_sensor(max_attempts: int, success_at: int) -> dict[str, object]:
    if not 1 <= max_attempts <= 10 or not 1 <= success_at <= 20:
        raise ValueError("Retry bounds exceeded")
    attempt = 0
    logs = []
    while attempt < max_attempts:
        attempt += 1
        connected = attempt == success_at
        logs.append(
            {"attempt": attempt, "status": "Connected" if connected else "Failed"}
        )
        if connected:
            break
    else:
        return {"success": False, "attempts": attempt, "logs": logs}
    return {"success": True, "attempts": attempt, "logs": logs}


def validate_readings(readings: list[float]) -> dict[str, bool]:
    return {
        "has_readings": bool(readings),
        "all_valid": bool(readings)
        and all(isfinite(x) and 0 <= x <= 150 for x in readings),
        "any_critical": any(isfinite(x) and x > 80 for x in readings),
    }


@app.get("/")
def home() -> dict[str, str]:
    return {"application": "Day 2 Asset Management", "status": "Running"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.get("/assets")
def get_assets(
    search: str = "",
    is_active: bool | None = None,
    sort_by: SortKey = "id",
    sort_order: Literal["asc", "desc"] = "asc",
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
) -> dict[str, object]:
    search = search.strip().casefold()
    filtered = [
        a
        for a in ASSETS
        if search in a["name"].casefold()
        and (is_active is None or a["is_active"] == is_active)
    ]
    return dict(
        success=True,
        total=len(filtered),
        page=page,
        page_size=page_size,
        total_pages=(len(filtered) + page_size - 1) // page_size,
        data=sort_and_paginate(filtered, sort_by, sort_order, page, page_size),
    )


@app.get("/assets/health")
def get_asset_health(
    temperature: Reading = 45, pressure: Reading = 90, is_active: bool = True
) -> dict[str, object]:
    status = classify_asset(temperature, pressure, is_active)
    return dict(
        temperature=temperature,
        pressure=pressure,
        is_active=is_active,
        status=status,
        requires_attention=status in {"Critical", "Warning"},
    )


@app.get("/dashboard")
def get_dashboard() -> dict[str, object]:
    return dashboard_data(ASSETS)


@app.get("/assets/sensor/retry")
def retry_sensor_connection(
    max_attempts: Annotated[int, Query(ge=1, le=10)] = 3,
    success_at: Annotated[int, Query(ge=1, le=20)] = 2,
) -> dict[str, object]:
    result = retry_sensor(max_attempts, success_at)
    if not result["success"]:
        raise HTTPException(503, detail=result)
    return result


@app.get("/assets/temperature/statistics")
def get_statistics() -> dict[str, float | None]:
    return temperature_statistics([a["temperature"] for a in ASSETS])


@app.get("/permissions/check")
def check_permissions(
    role: Role = "viewer", required: Annotated[list[str] | None, Query()] = None
) -> dict[str, object]:
    # Client-supplied role is ONLY a simulation, never authorization.
    requested = set(required if required is not None else ["read"])
    missing = requested - PERMISSIONS[role]
    return dict(
        role=role,
        required=sorted(requested),
        missing=sorted(missing),
        granted=not missing,
        simulation=True,
    )


@app.get("/assets/groups")
def get_groups() -> dict[str, list[Asset]]:
    groups: dict[str, list[Asset]] = defaultdict(list)
    for asset in ASSETS:
        groups[asset_status(asset)].append(asset)
    return dict(groups)


@app.get("/assets/status/counts")
def get_counts() -> dict[str, int]:
    return status_counts(ASSETS)


@app.get("/assets/lookup/{asset_id}")
def get_asset(asset_id: Annotated[int, Path(gt=0)]) -> Asset:
    asset = ASSET_LOOKUP.get(asset_id)
    if asset is None:
        raise HTTPException(404, detail=f"Asset {asset_id} not found")
    return asset


@app.get("/assets/summary")
def get_summary() -> list[dict[str, object]]:
    return [
        {"id": a["id"], "name": a["name"], "health": asset_status(a)} for a in ASSETS
    ]


@app.get("/assets/filter-options")
def get_filter_options() -> dict[str, list[str]]:
    return {
        "names": sorted({a["name"] for a in ASSETS}),
        "health": sorted({asset_status(a) for a in ASSETS}),
    }


@app.get("/assets/health-map")
def get_health_map() -> dict[int, str]:
    return {a["id"]: asset_status(a) for a in ASSETS}


@app.get("/assets/analytics")
def get_analytics() -> dict[str, object]:
    hottest = max(ASSETS, key=lambda a: a["temperature"], default=None)
    return {
        **dashboard_data(ASSETS),
        "temperature": get_statistics(),
        "hottest_asset": hottest["name"] if hottest else None,
    }


@app.get("/assets/validation")
def get_validation(
    readings: Annotated[list[Reading] | None, Query()] = None,
) -> dict[str, bool]:
    return validate_readings(
        readings if readings is not None else [a["temperature"] for a in ASSETS]
    )


@app.get("/assets/numbered")
def get_numbered() -> list[dict[str, object]]:
    return [{"serial_number": i, **a} for i, a in enumerate(ASSETS, start=1)]
