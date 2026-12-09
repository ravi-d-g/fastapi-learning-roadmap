"""Transform and filter with comprehensions; defer work with generators.

TS filter().map() resembles a list comprehension; generators resemble function*.
Input [1,2,3,4] -> even squares [4,16]. Empty input -> empty collection.
Traversal O(n); eager output O(n) space, generator state O(1) excluding source.
Nested Cartesian work is O(rows*columns); avoid side effects in comprehensions.
"""

from lesson_support import check
from main import ASSETS


def demo() -> None:
    numbers = [1, 2, 3, 4]
    check("filter/transform", [n * n for n in numbers if n % 2 == 0], [4, 16])
    check("set comprehension", {n % 2 for n in numbers}, {0, 1})
    check("dictionary comprehension", {n: n * n for n in [1, 2]}, {1: 1, 2: 4})
    check(
        "conditional",
        ["even" if n % 2 == 0 else "odd" for n in [1, 2]],
        ["odd", "even"],
    )
    check("multiple conditions", [n for n in numbers if n > 1 if n < 4], [2, 3])
    check("nested", [[r * c for c in [1, 2]] for r in [1, 2]], [[1, 2], [2, 4]])
    check("flatten", [n for row in [[1, 2], [], [3]] for n in row], [1, 2, 3])
    n = 99
    eager = [n * n for n in numbers]
    lazy = (n * n for n in numbers)
    numbers[0] = 5  # generator executes later against the live list
    check("eager snapshot", eager, [1, 4, 9, 16])
    check("lazy evaluation", list(lazy), [25, 4, 9, 16])
    check("consumed generator", list(lazy), [])
    check("comprehension local scope", n, 99)
    check(
        "asset response",
        [{"id": a["id"]} for a in ASSETS if not a["is_active"]],
        [{"id": 103}],
    )


if __name__ == "__main__":
    demo()
