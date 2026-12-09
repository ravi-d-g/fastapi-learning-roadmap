"""Use bounded loops. TS has no loop-else; else means no break occurred.

5! -> 120; digits 1203 -> (6,3021). 0! = 1; reject negative factorial.
O(n) factorial multiplications; digit traversal O(log n); integer sizes grow.
"""

from lesson_support import check
from main import app, retry_sensor  # noqa: F401


def factorial(number: int) -> int:
    if number < 0:
        raise ValueError("Nonnegative integer required")
    result = 1
    while number > 1:
        result *= number
        number -= 1
    return result


def digits(number: int) -> tuple[int, int]:
    remaining, total, reverse = abs(number), 0, 0
    while remaining:
        remaining, digit = divmod(remaining, 10)
        total += digit
        reverse = reverse * 10 + digit
    return total, -reverse if number < 0 else reverse


def demo() -> None:
    check("factorial 5/0", (factorial(5), factorial(0)), (120, 1))
    check("digits 1203", digits(1203), (6, 3021))
    check("digits zero", digits(0), (0, 0))
    count, odd = 0, []
    while count < 5:
        count += 1  # advance before continue to prevent infinite loop
        if count % 2 == 0:
            continue
        odd.append(count)
    else:
        check("while-else", odd, [1, 3, 5])
    for number in [2, 4]:
        if number % 2:
            break
    else:
        check("for-else", True, True)
    found = None
    for row in [[1, 2], [3, 4]]:
        for value in row:
            if value == 3:
                found = value
                break
        if found is not None:  # break exits only one level
            break
    check("nested termination", found, 3)
    if found:
        pass  # intentional no-op; does not skip subsequent statements
    check("retry success attempts", retry_sensor(3, 2)["attempts"], 2)
    check("retry exhausted", retry_sensor(2, 3)["success"], False)


if __name__ == "__main__":
    demo()
