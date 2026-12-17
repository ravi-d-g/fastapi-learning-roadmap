from math import isfinite

from workshop.day03.lessons import classification_factory, timed
from workshop.day03.schemas import ClassifiedAsset


def calculate_efficiency(
    actual_output: float,
    expected_output: float,
) -> float:

    if not all(map(isfinite, (actual_output, expected_output))):
        raise ValueError("Output values must be finite")

    if expected_output <= 0:
        raise ValueError("Expected output must be positive")

    if actual_output < 0:
        raise ValueError("Actual output cannot be negative")

    return round((actual_output / expected_output) * 100, 2)


def classify_efficiency(efficiency: float) -> str:

    if efficiency >= 90:
        return "Excellent"

    if efficiency >= 75:
        return "Good"

    if efficiency >= 50:
        return "Average"

    return "Poor"


def calculate_temperature_metrics(
    readings: list[float],
) -> tuple[float, float, float]:

    if not readings:
        raise ValueError("Readings cannot be empty")

    if not all(map(isfinite, readings)):
        raise ValueError("Readings must be finite")

    return (
        min(readings),
        max(readings),
        round(sum(readings) / len(readings), 2),
    )


def build_efficiency_summary(
    actual_output: float,
    expected_output: float,
) -> dict:

    efficiency = calculate_efficiency(
        actual_output,
        expected_output,
    )

    return {
        "actual_output": actual_output,
        "expected_output": expected_output,
        "efficiency": efficiency,
        "status": classify_efficiency(efficiency),
    }


# Enterprise services remain independent of HTTP and dependency injection.


def classify_record(asset, threshold=80):
    classify = classification_factory(threshold)
    return ClassifiedAsset(
        **asset.model_dump(),
        classification=(classify(asset.temperature) if asset.is_active else "Offline"),
    )


def list_assets(
    repository,
    *,
    search="",
    active=None,
    sort="id",
    descending=False,
    offset=0,
    limit=10,
    threshold=80,
):
    rows = [
        asset
        for asset in repository.list()
        if search.casefold() in asset.name.casefold()
        and (active is None or asset.is_active == active)
    ]
    rows.sort(key=lambda asset: getattr(asset, sort), reverse=descending)
    return dict(
        total=len(rows),
        offset=offset,
        limit=limit,
        items=[
            classify_record(asset, threshold) for asset in rows[offset : offset + limit]
        ],
    )


@timed
def fleet_report(repository, threshold=80):
    rows = repository.list()
    return dict(
        total=len(rows),
        active=sum(a.is_active for a in rows),
        critical=sum(
            classify_record(a, threshold).classification == "Critical" for a in rows
        ),
        average_temperature=sum(a.temperature for a in rows) / len(rows)
        if rows
        else None,
        threshold=threshold,
    )
