"""New practice: arithmetic, comparisons, boolean and membership operators."""

temperature: float = 45.5
pressure: int = 100
print(7 + 2, 7 - 2, 7 * 2, 7 / 2, 7 // 2, 7 % 2, 7**2)
print(20 <= temperature <= 80 and 50 <= pressure <= 150)
print(temperature > 80 or pressure > 150)
print(not False, "pump" in ["pump", "motor"], 101 != 102)
count: int = 1
count += 1
print(count)
