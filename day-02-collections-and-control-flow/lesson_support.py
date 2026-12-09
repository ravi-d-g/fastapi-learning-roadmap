"""Shared executable-example harness."""


def check(label: str, actual: object, expected: object) -> None:
    assert actual == expected, f"{label}: {actual!r} != {expected!r}"
    print(f"{label}: expected={expected!r}; actual={actual!r}; PASS")
