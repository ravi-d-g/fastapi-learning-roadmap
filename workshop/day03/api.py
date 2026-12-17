"""Day 3 lesson, assessment and Industrial Asset Intelligence routes."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import ValidationError

from workshop.day03.catalog import CHALLENGES, OPERATIONS, TOPICS
from workshop.day03.lessons import timed
from workshop.day03.questions import QUESTIONS
from workshop.day03.repository import AssetRepository, get_repository
from workshop.day03.schemas import (
    AssetPage,
    ClassifiedAsset,
    Execution,
    LessonInput,
    Metrics,
    SensorBatch,
    Submission,
    TimedReport,
)
from workshop.day03.services import (
    build_efficiency_summary,
    calculate_temperature_metrics,
    classify_record,
    fleet_report,
    list_assets,
)

router = APIRouter(prefix="/api/day-03", tags=["Day 3"])
Repository = Annotated[AssetRepository, Depends(get_repository)]
Threshold = Annotated[float, Query(ge=0, le=1_000_000, allow_inf_nan=False)]


@router.get("/catalog")
def catalog():
    return dict(
        topics=TOPICS,
        challenges=CHALLENGES,
        questions=[
            {k: v for k, v in q.items() if k not in ("answer", "explanation")}
            for q in QUESTIONS
        ],
    )


@router.post("/execute")
def execute(request: Execution):
    if request.operation not in OPERATIONS:
        raise HTTPException(404, "Unknown allowlisted operation")
    try:
        validated = LessonInput.model_validate(request.data)
        data = validated.model_dump()
        measured = timed(OPERATIONS[request.operation])(data)
    except (ValueError, TypeError, KeyError, ValidationError) as error:
        raise HTTPException(
            422, "Invalid operation inputs: " + str(error).split("\n")[0]
        ) from error
    fixture = next(
        (
            case
            for challenge in CHALLENGES
            if challenge["id"] == request.operation
            for case in challenge["tests"]
            if case["input"] == request.data
        ),
        None,
    )
    topic = next((t for t in TOPICS if t["id"] == request.operation), None)
    return dict(
        output=measured["result"],
        duration_ms=measured["duration_ms"],
        expected=fixture["expected"] if fixture else None,
        matches=measured["result"] == fixture["expected"] if fixture else None,
        explanation=topic["explanation"]
        if topic
        else "Run the reference function against the validated inputs.",
    )


@router.post("/assessment")
def assessment(submission: Submission):
    correct = 0
    topics = {}
    results = []
    for question, answer in zip(QUESTIONS, submission.answers, strict=True):
        passed = answer == question["answer"]
        correct += passed
        score = topics.setdefault(question["topic"], dict(correct=0, total=0))
        score["correct"] += passed
        score["total"] += 1
        results.append(
            dict(
                id=question["id"],
                correct=passed,
                answer=question["answer"],
                explanation=question["explanation"],
            )
        )
    return dict(
        correct=correct,
        total=30,
        percent=round(correct / 30 * 100, 2),
        passed=correct >= 24,
        topics=topics,
        results=results,
        mastery="Knowledge check only; independent coding mastery is not verified.",
    )


@router.get("/assets", response_model=AssetPage)
def assets(
    repository: Repository,
    search: str = Query("", max_length=100),
    active: bool | None = None,
    sort: Literal["id", "name", "temperature", "pressure"] = "id",
    descending: bool = False,
    offset: int = Query(0, ge=0, le=10000),
    limit: int = Query(10, ge=1, le=100),
    threshold: Threshold = 80,
):
    return list_assets(
        repository,
        search=search,
        active=active,
        sort=sort,
        descending=descending,
        offset=offset,
        limit=limit,
        threshold=threshold,
    )


@router.get("/assets/{asset_id}", response_model=ClassifiedAsset)
def asset(asset_id: int, repository: Repository, threshold: Threshold = 80):
    record = repository.get(asset_id)
    if record is None:
        raise HTTPException(404, "Asset not found")
    return classify_record(record, threshold)


@router.get("/report", response_model=TimedReport)
def report(repository: Repository, threshold: Threshold = 80):
    return fleet_report(repository, threshold)


@router.post("/sensor-metrics", response_model=Metrics)
def sensor_metrics(batch: SensorBatch):
    minimum, maximum, average = calculate_temperature_metrics(batch.readings)
    return dict(
        total_readings=len(batch.readings),
        minimum=minimum,
        maximum=maximum,
        average=average,
    )


@router.get("/efficiency")
def efficiency(
    actual_output: float = Query(850, ge=0, le=1_000_000, allow_inf_nan=False),
    expected_output: float = Query(1000, gt=0, le=1_000_000, allow_inf_nan=False),
):
    return build_efficiency_summary(actual_output, expected_output)


@router.get("/temperature-statistics", response_model=Metrics)
def temperature_statistics(
    readings: Annotated[list[float], Query(min_length=1, max_length=100)],
):
    try:
        return sensor_metrics(SensorBatch(readings=readings))
    except ValueError as error:
        raise HTTPException(
            422, "Readings must be finite, nonnegative and bounded"
        ) from error
