"""New practice: annotations document types; conversion can raise errors."""


def celsius_to_fahrenheit(celsius: float) -> float:
    return celsius * 9 / 5 + 32


raw_temperature: str = "45.5"
temperature: float = float(raw_temperature)
print(f"Fahrenheit: {celsius_to_fahrenheit(temperature):.1f}")
print(int("101"), str(temperature), bool(1))
print(f"A nonempty string is truthy, even 'False': {bool('False')}")
try:
    int("pump")
except ValueError:
    print("Cannot convert 'pump' to an integer.")
