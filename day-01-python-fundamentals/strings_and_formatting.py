"""New practice: normalize search text and format measurements."""

asset_name: str = "  Practice Pump  "
normalized_name: str = asset_name.strip().casefold()
print(normalized_name)
print(f"{asset_name.strip()}: {45.5:.2f} degrees Celsius")
print(asset_name.strip().replace("Pump", "Motor"))
print("pump,motor,valve".split(","))
print(" | ".join(["pump", "motor", "valve"]))
print(normalized_name[:8])
