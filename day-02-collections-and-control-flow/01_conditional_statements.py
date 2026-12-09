"""Classify assets; distinguish absent values from falsy values.

TS if/else, &&/|| become if/elif/else, and/or. Empty Python containers are falsy.
Input: active 85 C, pressure 120 -> Critical. Time/space O(1).
Edges: offline overrides readings; exactly 80/150 is Warning, not Critical.
"""

from lesson_support import check
from main import app, classify_asset  # noqa: F401 -- preserve starter ASGI app


def describe(value: int | None) -> str:
    if value is None:  # guard clause: zero is present
        return "missing"
    if value >= 0:
        if value == 0:  # nested
            return "zero"
        return "positive"
    elif value < 0:
        return "negative"
    else:
        return "unreachable for integers"


def action(status: str) -> str:
    match status:  # TS switch, without fall-through
        case "Critical" | "Warning":
            return "inspect"
        case "Offline":
            return "connect"
        case _:
            return "monitor"


def demo() -> None:
    check("health(85,120,True)", classify_asset(85, 120, True), "Critical")
    check(
        "None/zero/negative",
        [describe(None), describe(0), describe(-1)],
        ["missing", "zero", "negative"],
    )
    check(
        "truthiness",
        [bool(x) for x in (None, 0, "", [], {}, set(), [0])],
        [False, False, False, False, False, False, True],
    )
    alerts = []
    temperature, pressure = 85, 160
    if temperature > 80:  # independent conditions: both execute
        alerts.append("temperature")
    if pressure > 150:
        alerts.append("pressure")
    check("independent", alerts, ["temperature", "pressure"])
    check("logical", temperature > 80 and not pressure < 0, True)
    check("expression", "hot" if temperature > 80 else "cool", "hot")
    check("match", action("Warning"), "inspect")


if __name__ == "__main__":
    demo()
