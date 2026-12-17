import pytest

from workshop.day03.services import (
    calculate_efficiency,
    calculate_temperature_metrics,
    classify_efficiency,
)


def test_efficiency():
    assert calculate_efficiency(850, 1000) == 85.0


def test_zero_expected_output():
    with pytest.raises(ValueError):
        calculate_efficiency(850, 0)


def test_negative_actual_output():
    with pytest.raises(ValueError):
        calculate_efficiency(-10, 1000)


def test_efficiency_classification():
    assert classify_efficiency(95) == "Excellent"
    assert classify_efficiency(85) == "Good"
    assert classify_efficiency(65) == "Average"
    assert classify_efficiency(30) == "Poor"


def test_temperature_metrics():
    assert calculate_temperature_metrics([45, 85, 35]) == (35, 85, 55.0)


def test_empty_temperature_readings():
    with pytest.raises(ValueError):
        calculate_temperature_metrics([])
