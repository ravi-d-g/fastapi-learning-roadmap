from fastapi import FastAPI

app = FastAPI()

ASSETS = [
    {
        "id": 101,
        "name": "Industrial Pump",
        "temperature": 36.5,
        "is_active": True,
        "tags": ["pump", "production"],
    },
    {
        "id": 102,
        "name": "Motor",
        "temperature": 42.5,
        "is_active": False,
        "tags": ["motor", "maintenance"],
    },
]


@app.get("/assets")
def get_assets() -> dict[str, object]:
    return {"success": True, "total": len(ASSETS), "data": ASSETS}
