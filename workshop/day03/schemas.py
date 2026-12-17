"""Bounded transport contracts."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

from workshop.playground import bound_json

Number = Annotated[float, Field(ge=-1_000_000, le=1_000_000, allow_inf_nan=False)]
Reading = Annotated[float, Field(ge=0, le=1_000_000, allow_inf_nan=False)]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Execution(StrictModel):
    operation: str = Field(min_length=1, max_length=40)
    data: dict[str, JsonValue]

    @field_validator("data")
    @classmethod
    def bounded(cls, value):
        return bound_json(value)


class LessonInput(StrictModel):
    values: list[Number] = Field(default_factory=list, max_length=100)
    weights: list[Reading] = Field(default_factory=list, max_length=100)
    actual: Reading = 85
    expected: Annotated[float, Field(gt=0, le=1_000_000, allow_inf_nan=False)] = 100
    args: list[JsonValue] = Field(default_factory=list, max_length=20)
    kwargs: dict[str, JsonValue] = Field(default_factory=dict, max_length=20)
    start: int = Field(default=0, ge=-10000, le=10000, strict=True)
    count: int = Field(default=3, ge=0, le=100, strict=True)
    value: Number = 4
    rate: float = Field(default=0.1, ge=0, le=1, allow_inf_nan=False)
    threshold: Reading = 80
    offset: int = Field(default=0, ge=0, le=10000, strict=True)
    limit: int = Field(default=10, ge=1, le=100, strict=True)


class Submission(StrictModel):
    answers: list[Annotated[int, Field(ge=0, le=3, strict=True)] | None] = Field(
        min_length=30, max_length=30
    )


class SensorBatch(StrictModel):
    readings: list[Reading] = Field(min_length=1, max_length=100)


class Asset(StrictModel):
    id: int
    name: str
    temperature: Reading
    pressure: Reading
    is_active: bool


class ClassifiedAsset(Asset):
    classification: Literal["Normal", "Critical", "Offline"]


class AssetPage(StrictModel):
    total: int
    offset: int
    limit: int
    items: list[ClassifiedAsset]


class Metrics(StrictModel):
    total_readings: int
    minimum: float
    maximum: float
    average: float


class FleetReport(StrictModel):
    total: int
    active: int
    critical: int
    average_temperature: float | None
    threshold: float


class TimedReport(StrictModel):
    result: FleetReport
    duration_ms: float
