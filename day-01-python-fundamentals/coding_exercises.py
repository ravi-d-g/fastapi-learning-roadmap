"""New practice: functions, filtering, aggregation and empty collections."""


def find_names(names: list[str], search: str) -> list[str]:
    query = search.strip().casefold()
    return [name for name in names if query in name.casefold()]


def average(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


if __name__ == "__main__":
    matches = find_names(["Practice Pump", "Motor", "Cooling Pump"], " PUMP ")
    assert matches == ["Practice Pump", "Cooling Pump"]
    assert find_names(["Motor"], "valve") == []
    assert average([45.5, 85.0, 35.5, 55.0]) == 55.25
    assert average([]) == 0.0
    print(matches)
    print("All four exercise checks passed.")
