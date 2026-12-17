"""Read-only sample repository; return fresh typed records."""

from workshop.day03.schemas import Asset
from workshop.legacy import ASSETS


class AssetRepository:
    def list(self) -> list[Asset]:
        return [Asset(**row) for row in ASSETS]

    def get(self, asset_id: int) -> Asset | None:
        return next((asset for asset in self.list() if asset.id == asset_id), None)


def get_repository() -> AssetRepository:
    return AssetRepository()
