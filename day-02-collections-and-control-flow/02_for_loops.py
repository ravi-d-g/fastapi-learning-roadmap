"""Process collections using loops. TS for...of resembles Python for.

Input [3,1,3,2] -> unique [3,1,2]. Empty extrema should use None.
Traversal O(n), unique storage O(n); range excludes stop.
"""

from lesson_support import check
from main import ASSETS, app  # noqa: F401


def demo() -> None:
    unique, seen = [], set()
    low = high = None
    total = 0
    for number in [3, 1, 3, 2]:
        if number not in seen:
            seen.add(number)
            unique.append(number)
        low = number if low is None or number < low else low
        high = number if high is None or number > high else high
        if number % 2:
            total += number
    check("unique/min/max/odd sum", (unique, low, high, total), ([3, 1, 2], 1, 3, 7))
    check("range start stop step", list(range(2, 9, 3)), [2, 5, 8])
    check("reverse range", list(range(3, 0, -1)), [3, 2, 1])
    reverse = []
    for letter in reversed("pump"):
        reverse.append(letter)
    check("string reverse", "".join(reverse), "pmup")
    pairs = []
    for row in (1, 2):
        for column in ("a", "b"):
            pairs.append((row, column))
    check("nested", pairs, [(1, "a"), (1, "b"), (2, "a"), (2, "b")])
    visited = []
    for collection in ([1], (2,), {3}, {"key": 4}.values(), range(5, 6)):
        for item in collection:
            visited.append(item)
    check("collections", visited, [1, 2, 3, 4, 5])
    check(
        "enumerate", list(enumerate(["pump", "motor"], 1)), [(1, "pump"), (2, "motor")]
    )
    active = []
    for asset in ASSETS:
        if asset["is_active"]:
            active.append(asset["id"])
    check("asset processing", active, [101, 102, 104])


if __name__ == "__main__":
    demo()
