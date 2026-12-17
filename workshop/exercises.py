"""Fifteen challenges. See README for contracts, TS comparisons and complexity.

Each demo gives sample input and an independently specified expected output;
the harness prints the actual result and fails if it differs.
"""

from collections import Counter, defaultdict
from collections.abc import Hashable, Iterable

from workshop.legacy import (
    ASSETS,
    Asset,
    sort_and_paginate,
    temperature_statistics,
    validate_readings,
)
from workshop.lesson_support import check


def second_largest(values: list[int]) -> int | None:
    """Find the runner-up distinct value in one pass; None if fewer than two."""
    largest = second = None
    for value in values:
        if largest is None or value > largest:
            second, largest = largest, value
        elif value != largest and (second is None or value > second):
            second = value
    return second


def ordered_unique[T: Hashable](values: Iterable[T]) -> list[T]:
    """Keep first occurrence of each hashable value."""
    return list(dict.fromkeys(values))


def missing_numbers(values: list[int], start: int, stop: int) -> list[int]:
    """Find missing integers in inclusive bounds, rejecting reversed bounds."""
    if start > stop:
        raise ValueError("start must not exceed stop")
    return sorted(set(range(start, stop + 1)) - set(values))


def character_frequencies(text: str) -> dict[str, int]:
    """Count Unicode code points, including spaces and case differences."""
    return dict(Counter(text))


def first_non_repeating(text: str) -> str | None:
    """Return first code point occurring exactly once."""
    counts = Counter(text)
    return next((character for character in text if counts[character] == 1), None)


def are_anagrams(left: str, right: str) -> bool:
    """Compare case-insensitively, ignoring whitespace; punctuation is significant."""

    def normalize(text: str) -> Counter[str]:
        return Counter(
            character for character in text.casefold() if not character.isspace()
        )

    return normalize(left) == normalize(right)


def flatten_unique[T: Hashable](rows: list[list[T]]) -> list[T]:
    """Flatten one nesting level and preserve first occurrence."""
    return ordered_unique(value for row in rows for value in row)


def statistics_tuple(
    values: list[float],
) -> tuple[float | None, float | None, float | None]:
    """Return minimum, maximum, average, or three Nones for empty input."""
    stats = temperature_statistics(values)
    return stats["minimum"], stats["maximum"], stats["average"]


def group_employees(employees: list[dict[str, str]]) -> dict[str, list[str]]:
    """Group employee names by required department key; preserve input order."""
    groups: dict[str, list[str]] = defaultdict(list)
    for employee in employees:
        groups[employee["department"]].append(employee["name"])
    return dict(groups)


def asset_lookup(assets: list[Asset]) -> dict[int, Asset]:
    """Build an ID index; reject duplicates instead of silently overwriting."""
    lookup = {}
    for asset in assets:
        if asset["id"] in lookup:
            raise ValueError("Duplicate asset ID")
        lookup[asset["id"]] = asset
    return lookup


def missing_permissions(required: Iterable[str], granted: Iterable[str]) -> list[str]:
    """Deduplicate requirements and return deterministic missing permissions."""
    return sorted(set(required) - set(granted))


def even_squares(values: list[int]) -> list[int]:
    """Filter even integers and square them, preserving duplicates and order."""
    return [value * value for value in values if value % 2 == 0]


def combine_strict(left: list[int], right: list[str]) -> list[tuple[int, str]]:
    """Combine equal-length collections; mismatch raises ValueError."""
    return list(zip(left, right, strict=True))


# Exercises 14 and 15 reuse validate_readings and sort_and_paginate from main.
def demo() -> None:
    check("01 second_largest([4,4,2,1])", second_largest([4, 4, 2, 1]), 2)
    check("02 ordered_unique([3,1,3])", ordered_unique([3, 1, 3]), [3, 1])
    check("03 missing_numbers([1,3],1,4)", missing_numbers([1, 3], 1, 4), [2, 4])
    check(
        "04 frequencies('pump')",
        character_frequencies("pump"),
        {"p": 2, "u": 1, "m": 1},
    )
    check("05 first_non_repeating('swiss')", first_non_repeating("swiss"), "w")
    check("06 anagrams('Listen','Silent')", are_anagrams("Listen", "Silent"), True)
    check(
        "07 flatten_unique([[1,2],[2,3]])", flatten_unique([[1, 2], [2, 3]]), [1, 2, 3]
    )
    check("08 statistics([1,2,3])", statistics_tuple([1, 2, 3]), (1, 3, 2.0))
    check(
        "09 group_employees",
        group_employees(
            [
                {"name": "Ravi", "department": "Engineering"},
                {"name": "Maya", "department": "Engineering"},
            ]
        ),
        {"Engineering": ["Ravi", "Maya"]},
    )
    check("10 asset_lookup", asset_lookup(ASSETS)[102]["name"], "Electric Motor")
    check(
        "11 permissions",
        missing_permissions(["read", "operate", "operate"], ["read"]),
        ["operate"],
    )
    check("12 even_squares([1,2,-4])", even_squares([1, 2, -4]), [4, 16])
    check("13 combine_strict", combine_strict([1, 2], ["a", "b"]), [(1, "a"), (2, "b")])
    check(
        "14 validate_readings([45,85])",
        validate_readings([45, 85]),
        {"has_readings": True, "all_valid": True, "any_critical": True},
    )
    check(
        "15 sort/page temperature desc",
        [a["id"] for a in sort_and_paginate(ASSETS, "temperature", "desc", 1, 2)],
        [102, 104],
    )
    check("empty runner-up", second_largest([]), None)
    check("empty statistics", statistics_tuple([]), (None, None, None))


if __name__ == "__main__":
    demo()
