"""One application, preserving the existing Day 2 API and static portal."""

from pathlib import Path

from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from workshop.day03.api import router
from workshop.legacy import app

app.title = "Python Workshop · Industrial Asset APIs"
app.include_router(router)
STATIC = Path(__file__).parent / "static"
app.mount("/day03-static", StaticFiles(directory=STATIC), name="day03-static")


@app.get("/playground/day-03", include_in_schema=False)
def day03_page():
    return FileResponse(STATIC / "day03.html")


@app.exception_handler(RequestValidationError)
async def safe_validation(request, error):
    if request.url.path.startswith(("/api/day-03", "/api/playground")):
        return JSONResponse(
            status_code=422,
            content={
                "detail": [
                    {"loc": list(e["loc"]), "msg": e["msg"], "type": e["type"]}
                    for e in error.errors()
                ]
            },
        )
    return await request_validation_exception_handler(request, error)
