from fastapi import FastAPI

app = FastAPI()


@app.get("/assets/{asset_id}")
def get_asset(asset_id: int) -> dict[str, object]:
    return {"asset_id": asset_id, "type": type(asset_id).__name__}
