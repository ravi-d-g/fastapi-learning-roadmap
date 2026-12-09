"""Represent fixed-shape results with tuples and unpack them.

TS tuple types constrain arrays statically; Python tuples disallow slot changes.
Input temperatures [35.5,85,45.5,55] -> (35.5,85,55.25).
Empty statistics return (None,None,None); scan O(n), auxiliary space O(1).
"""

from lesson_support import check
from main import temperature_statistics


def statistics(values: list[float]) -> tuple[float | None, float | None, float | None]:
    result = temperature_statistics(values)
    return result["minimum"], result["maximum"], result["average"]


def demo() -> None:
    single = (101,)
    packed = 1, 2, 2, 4
    first, *middle, last = packed
    check("single/index/slice", (single[0], packed[1:3]), (101, (2, 2)))
    check("count/index", (packed.count(2), packed.index(4)), (2, 3))
    check("starred unpacking", (first, middle, last), (1, [2, 2], 4))
    name, (temperature, pressure) = ("pump", (45, 90))
    check("nested unpacking", (name, temperature, pressure), ("pump", 45, 90))
    left, right = 1, 2
    left, right = right, left
    check("swap", (left, right), (2, 1))
    nested = ([1], "fixed")
    nested[0].append(2)  # tuple immutable; contained list is mutable
    check("nested mutable", nested, ([1, 2], "fixed"))
    try:
        single[0] = 102
    except TypeError:
        check("immutability", single, (101,))
    lookup = {("plant-a", 101): "pump"}
    check("composite key", lookup[("plant-a", 101)], "pump")
    check("statistics", statistics([35.5, 85, 45.5, 55]), (35.5, 85, 55.25))
    check("empty statistics", statistics([]), (None, None, None))


if __name__ == "__main__":
    demo()
