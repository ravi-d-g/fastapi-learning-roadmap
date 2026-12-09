"""Build lookups and groups; demonstrate all 11 public dictionary methods.

TS Map resembles dict; Python keys must be hashable, unlike Map object keys.
Input 'pump' -> p:2,u:1,m:1. Expected grouping a:[1,2].
Average lookup/update O(1), worst O(n); grouping O(n) time/space.
get never inserts; setdefault inserts only if absent. Views are live.
"""

from collections import Counter, defaultdict
from copy import deepcopy

from lesson_support import check


def demo() -> None:
    data = {"pump": 1}
    keys, values, items = data.keys(), data.values(), data.items()
    check("access/get", (data["pump"], data.get("missing", 0)), (1, 0))
    data.setdefault("motor", 2)
    data.update({"pump": 3})
    check(
        "live views",
        (list(keys), list(values), list(items)),
        (["pump", "motor"], [3, 2], [("pump", 3), ("motor", 2)]),
    )
    merged = data | {"valve": 4}
    check("merge", merged["valve"], 4)
    check("pop/popitem", (data.pop("pump"), data.popitem()), (3, ("motor", 2)))
    data.clear()
    check("clear", data, {})
    check("missing pop default", data.pop("absent", None), None)
    try:
        data["absent"]
    except KeyError:
        check("missing direct access", True, True)
    nested = {"pump": {"readings": [1]}}
    shallow, deep = nested.copy(), deepcopy(nested)
    nested["pump"]["readings"].append(2)
    check(
        "shallow/deep",
        (shallow["pump"]["readings"], deep["pump"]["readings"]),
        ([1, 2], [1]),
    )
    shared = dict.fromkeys(["a", "b"], [])
    shared["a"].append(1)
    check("mutable fromkeys pitfall", shared["b"], [1])
    independent = {key: [] for key in ["a", "b"]}
    independent["a"].append(1)
    check("independent defaults", independent["b"], [])
    frequency: dict[str, int] = {}
    for character in "pump":
        frequency[character] = frequency.get(character, 0) + 1
    check("frequency / Counter", frequency, {"p": 2, "u": 1, "m": 1})
    check("Counter", dict(Counter("pump")), frequency)
    groups: dict[str, list[int]] = defaultdict(list)
    for department, employee in [("a", 1), ("a", 2)]:
        groups[department].append(employee)
    check("grouping", dict(groups), {"a": [1, 2]})
    check("aggregation", {key: sum(group) for key, group in groups.items()}, {"a": 3})
    lookup = {record["id"]: record for record in [{"id": 1, "name": "pump"}]}
    check("lookup instead of repeated scan", lookup[1]["name"], "pump")
    check("hashable composite key", {("plant", 1): 9}[("plant", 1)], 9)


if __name__ == "__main__":
    demo()
