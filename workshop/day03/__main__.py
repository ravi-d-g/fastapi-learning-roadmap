"""Run every lesson sample and challenge fixture: python -m workshop.day03."""

from workshop.day03.catalog import CHALLENGES, OPERATIONS


def main():
    for challenge in CHALLENGES:
        for index, case in enumerate(challenge["tests"], 1):
            result = OPERATIONS[challenge["id"]](case["input"])
            assert result == case["expected"], (
                challenge["id"],
                result,
                case["expected"],
            )
            print(f"PASS {challenge['id']} case {index}: {result}")


if __name__ == "__main__":
    main()
