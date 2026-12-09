"""Use built-ins and understand iterator consumption and short-circuiting.

TS map/filter return arrays; Python map/filter/zip return lazy iterators.
any/all resemble some/every. Input [1,2,3] -> sum 6, product 6.
O(n) traversals; sorted O(n log n) time/O(n) space. Lazy iterators use O(1) state.
all([]) is True and any([]) is False; domain validation may reject emptiness.
"""

from functools import reduce
from itertools import zip_longest
from operator import mul

from lesson_support import check
from main import ASSETS, validate_readings


def demo() -> None:
    mapped = map(lambda n: n * 2, [1, 2, 3])
    check("map", list(mapped), [2, 4, 6])
    check("consumed", list(mapped), [])
    check("filter", list(filter(lambda n: n % 2 == 0, [1, 2, 3])), [2])
    check("zip truncates", list(zip([1, 2], ["a"], strict=False)), [(1, "a")])
    check("strict zip", list(zip([1], ["a"], strict=True)), [(1, "a")])
    try:
        list(zip([1, 2], ["a"], strict=True))  # error occurs during consumption
    except ValueError:
        check("length mismatch", True, True)
    check(
        "zip_longest",
        list(zip_longest([1, 2], ["a"], fillvalue=None)),
        [(1, "a"), (2, None)],
    )
    check("enumerate", list(enumerate(["pump"], start=1)), [(1, "pump")])
    check("reduce", reduce(mul, [1, 2, 3], 1), 6)
    check(
        "sum/min/max/len/sorted",
        (
            sum([1, 2, 3]),
            min([1, 2, 3]),
            max([1, 2, 3]),
            len([1, 2, 3]),
            sorted([3, 1, 2]),
        ),
        (6, 1, 3, 3, [1, 2, 3]),
    )
    check(
        "empty defaults",
        (
            sum([]),
            min([], default=None),
            max([], default=None),
            reduce(mul, [], 1),
            any([]),
            all([]),
        ),
        (0, None, None, 1, False, True),
    )
    stream = iter([False, True, False])
    check("any short circuit", any(stream), True)
    check("remaining after any", list(stream), [False])
    stream = iter([True, False, True])
    check("all short circuit", all(stream), False)
    check("remaining after all", list(stream), [True])
    check("asset average", sum(a["temperature"] for a in ASSETS) / len(ASSETS), 55.25)
    check("empty readings invalid", validate_readings([])["all_valid"], False)


if __name__ == "__main__":
    demo()
