"""New practice: scalar values and collections based on asset concepts."""

asset_id: int = 101
asset_name: str = "Practice Pump"
temperature: float = 45.5
is_active: bool = True
tags: list[str] = ["pump", "practice"]
limits: tuple[int, int] = (20, 80)
unique_tags: set[str] = set(tags)
asset: dict[str, object] = {"id": asset_id, "name": asset_name}
missing_value: None = None

for value in (
    asset_id,
    asset_name,
    temperature,
    is_active,
    tags,
    limits,
    unique_tags,
    asset,
    missing_value,
):
    print(f"{value!r}: {type(value).__name__}")
