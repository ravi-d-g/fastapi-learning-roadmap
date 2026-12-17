from math import isfinite


def calculate_efficiency(
    actual_output: float,
    expected_output: float,
) -> float:
    """Calculate output efficiency as a percentage."""

    if not all(map(isfinite, (actual_output, expected_output))):
        raise ValueError("Output values must be finite")

    if expected_output <= 0:
        raise ValueError("Expected output must be positive")

    if actual_output < 0:
        raise ValueError("Actual output cannot be negative")

    return round((actual_output / expected_output) * 100, 2)


def classify_efficiency(efficiency: float) -> str:
    """Classify efficiency using illustrative thresholds."""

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
    """Return minimum, maximum and average readings."""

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
    """Build a structured efficiency report."""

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
