from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="Industrial Asset Management API",
    description="Day 1 FastAPI learning project",
    version="1.0.0",
)

ASSETS = [
    {
        "id": 101,
        "name": "Industrial Pump",
        "temperature": 45.5,
        "pressure": 100,
        "is_active": True,
    },
    {
        "id": 102,
        "name": "Electric Motor",
        "temperature": 85.0,
        "pressure": 120,
        "is_active": True,
    },
    {
        "id": 103,
        "name": "Pressure Valve",
        "temperature": 35.5,
        "pressure": 90,
        "is_active": False,
    },
    {
        "id": 104,
        "name": "Cooling Pump",
        "temperature": 55.0,
        "pressure": 110,
        "is_active": True,
    },
]


def is_asset_healthy(temperature: float, pressure: float) -> bool:
    """Evaluate the shared temperature and pressure limits."""
    return 20 <= temperature <= 80 and 50 <= pressure <= 150


@app.get("/")
def home() -> dict[str, str]:
    return {
        "application": "Asset Management API",
        "version": "1.0.0",
        "status": "Running",
    }


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "healthy", "service": "Asset Management API"}


@app.get("/assets")
def get_assets() -> dict[str, object]:
    return {"success": True, "total": len(ASSETS), "data": ASSETS}


@app.get("/assets/search")
def search_assets(search: str = "") -> dict[str, object]:
    search = search.strip().casefold()

    result = [asset for asset in ASSETS if search in asset["name"].casefold()]

    return {
        "success": True,
        "message": f"Found {len(result)} assets",
        "total": len(result),
        "data": result,
    }


@app.get("/assets/{asset_id}")
def get_asset(asset_id: int) -> dict[str, object]:
    for asset in ASSETS:
        if asset["id"] == asset_id:
            is_healthy = is_asset_healthy(asset["temperature"], asset["pressure"])

            return {
                "success": True,
                "data": asset,
                "health": ("Healthy" if is_healthy else "Critical"),
            }

    raise HTTPException(status_code=404, detail=f"Asset {asset_id} not found")


@app.get("/dashboard")
def get_dashboard() -> dict[str, int | float]:
    total = len(ASSETS)

    active = sum(1 for asset in ASSETS if asset["is_active"])

    critical = sum(
        1
        for asset in ASSETS
        if not (is_asset_healthy(asset["temperature"], asset["pressure"]))
    )

    average_temperature = (
        sum(asset["temperature"] for asset in ASSETS) / total if total > 0 else 0
    )

    return {
        "total_assets": total,
        "active_assets": active,
        "inactive_assets": total - active,
        "critical_assets": critical,
        "average_temperature": round(average_temperature, 2),
    }
