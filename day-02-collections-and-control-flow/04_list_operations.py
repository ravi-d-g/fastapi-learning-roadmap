"""Manipulate lists without accidentally mutating shared nested data.

TS push->append, splice->slice assignment, spread->shallow copy.
[3,1,2] sorted -> [1,2,3]. Empty rotation stays empty.
append/pop-end amortized O(1); insert/remove/search O(n); sort O(n log n).
Copies and slices use O(k) space; sorting uses up to O(n) auxiliary space.
"""

from copy import deepcopy

from lesson_support import check
from main import ASSETS, app, sort_and_paginate  # noqa: F401


def rotate(values: list[int], steps: int) -> list[int]:
    if not values:
        return []
    steps %= len(values)
    return values[-steps:] + values[:-steps] if steps else values.copy()


def demo() -> None:
    values = [3, 1, 2]
    values.append(4)
    values.extend([5, 5])
    values.insert(0, 0)
    values.remove(5)  # absent item raises ValueError
    check("pop", values.pop(), 5)  # empty list raises IndexError
    check("index/count", (values.index(3), values.count(5)), (1, 0))
    values.sort()
    values.reverse()
    check("sort/reverse", values, [4, 3, 2, 1, 0])
    copied = values.copy()
    copied.clear()
    check("copy/clear", (copied, len(values)), ([], 5))
    check(
        "sorted/reversed",
        (sorted(values), list(reversed(values))),
        ([0, 1, 2, 3, 4], [0, 1, 2, 3, 4]),
    )
    check("advanced slice", values[1:5:2], [3, 1])
    values[1:3] = [9]
    check("slice assignment", values, [4, 9, 1, 0])
    original = [[1], [2]]
    alias, shallow, deep = original, original.copy(), deepcopy(original)
    alias[0].append(8)
    check(
        "reference/shallow/deep",
        (alias is original, shallow[0], deep[0]),
        (True, [1, 8], [1]),
    )
    records = [{"group": "a", "value": 2}, {"group": "a", "value": 1}]
    check(
        "multiple keys",
        sorted(records, key=lambda r: (r["group"], r["value"])),
        [{"group": "a", "value": 1}, {"group": "a", "value": 2}],
    )
    filtered = [a for a in ASSETS if "pump" in a["name"].casefold()]
    check(
        "filter/page",
        [a["id"] for a in sort_and_paginate(filtered, page_size=1)],
        [101],
    )
    check("rotation", rotate([1, 2, 3], 1), [3, 1, 2])
    check("empty rotation", rotate([], 5), [])
    check("unique maxima", sorted(set([3, 3, 2, 1]), reverse=True)[:2], [3, 2])


if __name__ == "__main__":
    demo()
