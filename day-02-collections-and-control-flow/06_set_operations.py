"""Deduplicate and compare memberships; demonstrate all 17 set methods.

TS Set stores unique values; Python also has operators and immutable frozenset.
Input required {read,operate}, granted {read} -> missing {operate}.
Average membership O(1), worst O(n); set construction O(n) time/space.
Sets have no insertion-order contract. Elements must be hashable (no lists).
"""

from lesson_support import check


def demo() -> None:
    empty: set[int] = set()  # {} is a dictionary
    empty.add(1)
    empty.update([2, 2, 3])
    check("add/update/deduplicate", empty, {1, 2, 3})
    a, b = {1, 2}, {2, 3}
    check("union", a.union(b), a | b)
    check("intersection", a.intersection(b), {2})
    check("difference", a.difference(b), {1})
    check("symmetric_difference", a.symmetric_difference(b), {1, 3})
    check(
        "subset/superset/proper/disjoint",
        ({1}.issubset(a), a.issuperset({1}), {1} < a, a.isdisjoint({4})),
        (True, True, True, True),
    )
    copied = a.copy()
    copied.intersection_update(b)
    check("intersection_update", copied, {2})
    copied.difference_update({2})
    check("difference_update", copied, set())
    copied.symmetric_difference_update(a)
    check("symmetric_difference_update", copied, {1, 2})
    copied.remove(1)  # raises KeyError if absent
    copied.discard(99)  # absent is harmless
    check("pop singleton", copied.pop(), 2)  # arbitrary item; empty raises KeyError
    copied.clear()
    check("clear", copied, set())
    a |= {4}
    a &= {1, 4}
    a -= {1}
    a ^= {5}
    check("in-place operators", a, {4, 5})
    check("frozenset key", {frozenset({1, 2}): "valid"}[frozenset({2, 1})], "valid")
    try:
        hash([1])
    except TypeError:
        check("list unhashable", True, True)
    check("ordered duplicates", list(dict.fromkeys([3, 1, 3, 2])), [3, 1, 2])
    check("missing numbers", sorted(set(range(1, 6)) - {1, 3, 5}), [2, 4])
    check("missing permissions", {"read", "operate"} - {"read"}, {"operate"})


if __name__ == "__main__":
    demo()
