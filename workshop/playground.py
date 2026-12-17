"""Bounded, predefined Python operations. No browser-supplied code is executed."""

import importlib
import inspect
from collections import Counter
from copy import deepcopy
from functools import reduce
from itertools import zip_longest
from math import isfinite
from operator import add
from time import perf_counter
from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

from workshop.playground_catalog import (
    API_PATHS,
    CHALLENGES,
    OPERATIONS,
    QUESTION_ROWS,
    TOPICS,
)

router = APIRouter(prefix="/api/playground", tags=["Learning playground"])


def bound_json(value: JsonValue) -> JsonValue:
    """Limit depth, total nodes, strings, collections and numeric magnitude."""
    nodes = 0

    def visit(item: JsonValue, depth: int = 0) -> None:
        nonlocal nodes
        nodes += 1
        if nodes > 600 or depth > 5:
            raise ValueError("Input exceeds 600 nodes or 5 nesting levels")
        if isinstance(item, (dict, list)):
            if len(item) > 100:
                raise ValueError("Collections may contain at most 100 items")
            for child in item.values() if isinstance(item, dict) else item:
                visit(child, depth + 1)
            if isinstance(item, dict) and any(len(key) > 100 for key in item):
                raise ValueError("Dictionary keys are limited to 100 characters")
        elif isinstance(item, str) and len(item) > 1000:
            raise ValueError("Strings are limited to 1000 characters")
        elif type(item) in (int, float) and (
            not isfinite(item) or abs(item) > 1_000_000
        ):
            raise ValueError("Numbers must be finite and between -1000000 and 1000000")

    visit(value)
    return value


class ExecutionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    operation: str = Field(min_length=1, max_length=40)
    data: dict[str, JsonValue]
    case_id: int | None = Field(default=None, ge=0, le=10)
    has_prediction: bool = False
    prediction: JsonValue = None

    @field_validator("data", "prediction")
    @classmethod
    def validate_bounds(cls, value: JsonValue) -> JsonValue:
        return bound_json(value)


class ExecutionResponse(BaseModel):
    status: Literal["success", "error"]
    operation: str
    input_data: dict[str, JsonValue]
    output: JsonValue = None
    expected: JsonValue = None
    comparison: str = "No defined expectation for custom input"
    before: JsonValue = None
    after: JsonValue = None
    steps: list[JsonValue] = Field(default_factory=list)
    duration_ms: float
    validation_errors: list[str] = Field(default_factory=list)
    passed: bool | None = None


def logic():
    # Deferred import avoids a cycle while main registers this router.
    return importlib.import_module("workshop.legacy")


def exercises():
    return importlib.import_module("workshop.exercises")


def integer(data: dict, key: str, low: int = -1_000_000, high: int = 1_000_000) -> int:
    value = data[key]
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{key} must be an integer in {low}..{high}")
    return value


def number(
    data: dict, key: str, low: float = -1_000_000, high: float = 1_000_000
) -> float:
    value = data[key]
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError(f"{key} must be a finite number in {low}..{high}")
    return value


def sequence(data: dict, key: str, kind: str = "numbers") -> list:
    values = data[key]
    if not isinstance(values, list):
        raise ValueError(f"{key} must be an array")
    for value in values:
        if kind == "numbers" and type(value) not in (int, float):
            raise ValueError(f"{key} must contain numbers")
        if kind == "integers" and type(value) is not int:
            raise ValueError(f"{key} must contain integers")
        if kind == "strings" and not isinstance(value, str):
            raise ValueError(f"{key} must contain strings")
        if kind == "scalars" and isinstance(value, (dict, list)):
            raise ValueError(f"{key} must contain scalar values")
    return values


def string(data: dict, key: str) -> str:
    if not isinstance(data[key], str):
        raise ValueError(f"{key} must be text")
    return data[key]


def boolean(data: dict, key: str) -> bool:
    if type(data[key]) is not bool:
        raise ValueError(f"{key} must be true or false")
    return data[key]


def mapping(data: dict, key: str) -> dict:
    if not isinstance(data[key], dict):
        raise ValueError(f"{key} must be an object")
    return data[key]


def rows(data: dict) -> list[list]:
    values = sequence(data, "rows", "any")
    for row in values:
        sequence({"row": row}, "row")
    return values


def transforms(data: dict):
    transform_name = data.get("transform", "square")
    filter_name = data.get("filter", "all")
    transforms_map = {
        "square": lambda x: x * x,
        "double": lambda x: x * 2,
        "negate": lambda x: -x,
    }
    filters = {
        "all": lambda x: True,
        "even": lambda x: x % 2 == 0,
        "odd": lambda x: x % 2 != 0,
        "positive": lambda x: x > 0,
    }
    if not isinstance(transform_name, str) or transform_name not in transforms_map:
        raise ValueError("Choose square, double or negate")
    if not isinstance(filter_name, str) or filter_name not in filters:
        raise ValueError("Choose all, even, odd or positive")
    return transforms_map[transform_name], filters[filter_name]


def run_conditions(op: str, data: dict, steps: list) -> object:
    if op == "health":
        temperature, pressure = (
            number(data, "temperature", 0),
            number(data, "pressure", 0),
        )
        active = boolean(data, "is_active")
        conditions = [
            ("not is_active", not active),
            ("temperature > 80 or pressure > 150", temperature > 80 or pressure > 150),
            ("temperature > 60 or pressure > 100", temperature > 60 or pressure > 100),
        ]
        for condition, result in conditions:
            steps.append({"condition": condition, "result": result})
            if result:
                break
        return logic().classify_asset(temperature, pressure, active)
    if op == "parity":
        value = integer(data, "number")
        steps.append({"number % 2": value % 2})
        return "even" if value % 2 == 0 else "odd"
    score = number(data, "score", 0, 100)
    for threshold, grade in [(90, "A"), (80, "B"), (70, "C"), (60, "D")]:
        steps.append(
            {"condition": f"score >= {threshold}", "result": score >= threshold}
        )
        if score >= threshold:
            return grade
    return "F"


def run_for(op: str, data: dict, steps: list) -> object:
    if op == "range":
        start, stop, step = (integer(data, key) for key in ("start", "stop", "step"))
        if step == 0:
            raise ValueError("Range step cannot be zero")
        values = range(start, stop, step)
        if len(values) > 100:
            raise ValueError("Range exceeds 100 iterations")
        total = 0
        for index, value in enumerate(values):
            total += value
            steps.append({"iteration": index + 1, "value": value, "total": total})
        return list(values)
    if op == "matrix":
        height, width = integer(data, "rows", 0, 10), integer(data, "columns", 0, 10)
        matrix = []
        for row in range(1, height + 1):
            matrix.append([])
            for column in range(1, width + 1):
                matrix[-1].append(row * column)
                steps.append({"row": row, "column": column, "value": row * column})
        return matrix
    if op == "assets":
        query, active = (
            string(data, "search").strip().casefold(),
            boolean(data, "is_active"),
        )
        result = []
        for asset in logic().ASSETS:
            matched = query in asset["name"].casefold() and asset["is_active"] == active
            steps.append({"id": asset["id"], "matches": matched})
            if matched:
                result.append(asset)
        return result
    values = sequence(data, "values")
    total = 0
    for value in values:
        total += value
        steps.append({"value": value, "total": total})
    return {"sum": total, "average": total / len(values) if values else None}


def run_while(op: str, data: dict, steps: list) -> object:
    if op == "control":
        limit, trigger = (
            integer(data, "limit", 0, 100),
            integer(data, "trigger", 0, 100),
        )
        action = string(data, "action")
        if action not in {"break", "continue", "pass"}:
            raise ValueError("Choose break, continue or pass")
        index, values = 0, []
        while index < limit:
            index += 1
            steps.append(
                {"iteration": index, "action": action if index == trigger else "append"}
            )
            if index == trigger:
                if action == "break":
                    break
                if action == "continue":
                    continue
                pass
            values.append(index)
        else:
            steps.append({"while_else": "exhausted without break"})
        return values
    if op == "retry":
        result = logic().retry_sensor(
            integer(data, "max_attempts", 1, 10), integer(data, "success_at", 1, 20)
        )
        steps.extend(result["logs"])
        return result
    value = (
        integer(data, "number", 0, 100)
        if op == "factorial"
        else integer(data, "number")
    )
    if op == "factorial":
        result = 1
        while value > 1:
            result *= value
            steps.append({"multiplier": value, "result": str(result)})
            value -= 1
        return result
    remaining, total, reverse = abs(value), 0, 0
    while remaining:
        remaining, digit = divmod(remaining, 10)
        total += digit
        reverse = reverse * 10 + digit
        steps.append(
            {"remaining": remaining, "digit": digit, "sum": total, "reverse": reverse}
        )
    return {"sum": total, "reverse": -reverse if value < 0 else reverse}


def run_list(op: str, data: dict, steps: list) -> object:
    if op == "copies":
        nested = rows(data)
        if not nested:
            raise ValueError("Provide at least one nested row")
        value = number(data, "value")
        alias, shallow, deep = nested, nested.copy(), deepcopy(nested)
        nested[0].append(value)
        steps.append({"mutation": "rows[0].append(value)", "shared_inner_list": True})
        return {"alias": alias, "shallow": shallow, "deep": deep}
    values = sequence(data, "values")
    result = None
    if op == "append":
        values.append(number(data, "value"))
    elif op == "extend":
        values.extend(sequence(data, "other"))
    elif op == "insert":
        values.insert(integer(data, "index"), number(data, "value"))
    elif op == "remove":
        values.remove(number(data, "value"))
    elif op == "pop":
        result = values.pop(integer(data, "index"))
    elif op == "clear":
        values.clear()
    elif op == "index":
        result = values.index(number(data, "value"))
    elif op == "count":
        result = values.count(number(data, "value"))
    elif op == "sort":
        values.sort(reverse=boolean(data, "descending"))
    elif op == "reverse":
        values.reverse()
    elif op == "copy":
        result = values.copy()
    elif op == "slice":
        start, stop, step = (integer(data, key) for key in ("start", "stop", "step"))
        if step == 0:
            raise ValueError("Slice step cannot be zero")
        result = values[start:stop:step]
    elif op == "rotate":
        count = integer(data, "steps") % len(values) if values else 0
        result = values[-count:] + values[:-count] if count else values.copy()
    elif op == "pagination":
        page, size = integer(data, "page", 1), integer(data, "page_size", 1, 100)
        offset = (page - 1) * size
        result = values[offset : offset + size]
    steps.append({"operation": op, "return_value": result, "collection": values.copy()})
    return {"return_value": result, "collection": values}


def run_tuple(op: str, data: dict, steps: list) -> object:
    if op == "single":
        value = (number(data, "value"),)
    elif op == "swap":
        left, right = number(data, "left"), number(data, "right")
        left, right = right, left
        return {"left": left, "right": right}
    else:
        value = tuple(sequence(data, "values"))
        if op == "index":
            return value[integer(data, "index")]
        if op == "unpack":
            if len(value) != 2:
                raise ValueError("Unpacking needs exactly two values")
            left, right = value
            return {"left": left, "right": right}
        if op == "starred":
            if len(value) < 2:
                raise ValueError("Starred unpacking needs at least two values")
            first, *middle, last = value
            return {"first": first, "middle": middle, "last": last}
        if op == "nested":
            if len(value) != 2:
                raise ValueError("Nested example requires two sensor values")
            name, (temperature, pressure) = (string(data, "name"), value)
            return {"name": name, "temperature": temperature, "pressure": pressure}
        if op == "statistics":
            return exercises().statistics_tuple(list(value))
    steps.append({"type": "tuple", "immutable_slots": True})
    return {"values": value, "python_repr": repr(value)}


def run_set(op: str, data: dict, steps: list) -> object:
    if op == "permissions":
        role, required = (
            string(data, "role"),
            set(sequence(data, "required", "strings")),
        )
        if role not in logic().PERMISSIONS:
            raise ValueError("Choose viewer, operator or admin")
        missing = sorted(required - logic().PERMISSIONS[role])
        return {"missing": missing, "granted": not missing, "simulation": True}
    a, b = set(sequence(data, "a")), set(sequence(data, "b"))
    regions = {"only_a": sorted(a - b), "both": sorted(a & b), "only_b": sorted(b - a)}
    steps.append(regions)
    results = {
        "union": sorted(a | b),
        "intersection": sorted(a & b),
        "difference": sorted(a - b),
        "symmetric_difference": sorted(a ^ b),
        "deduplicate": sorted(a),
        "frozenset": {"values": sorted(frozenset(a)), "immutable": True},
        "relationships": {
            "subset": a <= b,
            "superset": a >= b,
            "proper_subset": a < b,
            "disjoint": a.isdisjoint(b),
        },
    }
    return {"result": results[op], "regions": regions}


def employees(data: dict) -> list[dict[str, str]]:
    records = sequence(data, "employees", "any")
    for record in records:
        if not isinstance(record, dict) or set(record) != {"name", "department"}:
            raise ValueError("Each employee needs name and department")
        string(record, "name")
        string(record, "department")
    return records


def run_dictionary(op: str, data: dict, steps: list) -> object:
    if op in {"frequency", "counter"}:
        text = string(data, "text")
        if op == "counter":
            return dict(Counter(text))
        counts = {}
        for char in text:
            counts[char] = counts.get(char, 0) + 1
        return counts
    if op == "group":
        return exercises().group_employees(employees(data))
    if op == "lookup":
        return logic().ASSET_LOOKUP.get(integer(data, "asset_id", 1))
    values = mapping(data, "mapping")
    result = None
    if op == "clear":
        values.clear()
    elif op == "copy":
        result = values.copy()
    elif op == "fromkeys":
        result = dict.fromkeys(sequence(data, "keys", "strings"), data["value"])
    elif op == "get":
        result = values.get(string(data, "key"), data["default"])
    elif op == "items":
        result = list(values.items())
    elif op == "keys":
        result = list(values.keys())
    elif op == "pop":
        result = values.pop(string(data, "key"))
    elif op == "popitem":
        result = values.popitem()
    elif op == "setdefault":
        result = values.setdefault(string(data, "key"), data["default"])
    elif op == "update":
        values.update(mapping(data, "other"))
    elif op == "values":
        result = list(values.values())
    elif op == "merge":
        result = values | mapping(data, "other")
    elif op == "nested":
        result = values
        for key in sequence(data, "path", "strings"):
            if not isinstance(result, dict) or key not in result:
                raise ValueError("Nested path not found")
            result = result[key]
            steps.append({"key": key, "value": deepcopy(result)})
    return {"return_value": result, "collection": values}


def run_comprehension(op: str, data: dict, steps: list) -> object:
    if op == "flatten":
        return [value for row in rows(data) for value in row]
    values = sequence(data, "values")
    transform, keep = transforms(data)
    for value in values:
        steps.append(
            {
                "input": value,
                "kept": keep(value),
                "transformed": transform(value) if keep(value) else None,
            }
        )
    if op == "generator":
        generator = (transform(value) for value in values if keep(value))
        return {"first_pass": list(generator), "second_pass": list(generator)}
    traditional = []
    for value in values:
        if keep(value):
            traditional.append(transform(value))
    return {
        "loop": traditional,
        "list": [transform(v) for v in values if keep(v)],
        "set": sorted({transform(v) for v in values if keep(v)}),
        "dictionary": {str(v): transform(v) for v in values if keep(v)},
    }


def run_builtin(op: str, data: dict, steps: list) -> object:
    if op in {"zip", "strict_zip", "zip_longest"}:
        left, right = (
            sequence(data, "left", "scalars"),
            sequence(data, "right", "scalars"),
        )
        if op == "zip_longest":
            return list(zip_longest(left, right))
        return list(zip(left, right, strict=op == "strict_zip"))
    values = sequence(data, "values")
    if op == "map":
        transform, _ = transforms(data)
        return list(map(transform, values))
    if op == "filter":
        _, keep = transforms(data)
        return list(filter(keep, values))
    if op == "enumerate":
        return list(enumerate(values, integer(data, "start")))
    if op in {"any", "all"}:
        iterator = iter(values)

        def traced():
            for value in iterator:
                steps.append({"value": value, "truthy": bool(value)})
                yield value

        result = any(traced()) if op == "any" else all(traced())
        return {"result": result, "remaining": list(iterator), "evaluated": len(steps)}
    if op == "reduce":
        initial = number(data, "initial")

        def accumulate(total, value):
            result = add(total, value)
            steps.append({"before": total, "value": value, "after": result})
            return result

        return reduce(accumulate, values, initial)
    if op == "statistics":
        return {**logic().temperature_statistics(values), "sum": sum(values)}
    iterator = iter(values)
    return {"first": list(iterator), "second": list(iterator)}


HANDLERS = {
    "conditions": run_conditions,
    "for-loop": run_for,
    "while-loop": run_while,
    "list": run_list,
    "tuple": run_tuple,
    "set": run_set,
    "dictionary": run_dictionary,
    "comprehension": run_comprehension,
    "builtin": run_builtin,
}


def run_challenge(challenge_id: int, data: dict) -> object:
    module = exercises()
    if challenge_id in {1, 3, 12}:
        values = sequence(data, "values", "integers")
        if challenge_id == 1:
            return module.second_largest(values)
        if challenge_id == 12:
            return module.even_squares(values)
        start, stop = integer(data, "start"), integer(data, "stop")
        if stop - start > 100:
            raise ValueError("Missing-number range is limited to 101 integers")
        return module.missing_numbers(values, start, stop)
    if challenge_id == 2:
        return module.ordered_unique(sequence(data, "values", "scalars"))
    if challenge_id in {4, 5}:
        text = string(data, "text")
        return (
            module.character_frequencies(text)
            if challenge_id == 4
            else module.first_non_repeating(text)
        )
    if challenge_id == 6:
        return module.are_anagrams(string(data, "left"), string(data, "right"))
    if challenge_id == 7:
        return module.flatten_unique(rows(data))
    if challenge_id == 8:
        return module.statistics_tuple(sequence(data, "values"))
    if challenge_id == 9:
        return module.group_employees(employees(data))
    if challenge_id == 10:
        ids = sequence(data, "ids", "integers")
        if any(asset_id not in logic().ASSET_LOOKUP for asset_id in ids):
            raise ValueError("Unknown sample asset ID")
        return module.asset_lookup([logic().ASSET_LOOKUP[asset_id] for asset_id in ids])
    if challenge_id == 11:
        return module.missing_permissions(
            sequence(data, "required", "strings"), sequence(data, "granted", "strings")
        )
    if challenge_id == 13:
        return module.combine_strict(
            sequence(data, "left", "integers"), sequence(data, "right", "strings")
        )
    if challenge_id == 14:
        return logic().validate_readings(sequence(data, "readings"))
    return logic().sort_and_paginate(
        logic().ASSETS,
        string(data, "sort_by"),
        string(data, "sort_order"),
        integer(data, "page", 1),
        integer(data, "page_size", 1, 100),
    )


def normalize(value: object) -> JsonValue:
    # Exact integers beyond JS's safe range are represented as decimal strings.
    value = jsonable_encoder(value)
    if type(value) is int and abs(value) > 2**53 - 1:
        return str(value)
    if isinstance(value, list):
        return [normalize(item) for item in value]
    if isinstance(value, dict):
        return {str(key): normalize(item) for key, item in value.items()}
    return value


def execute(
    topic: str, request: ExecutionRequest, challenge_id: int | None = None
) -> ExecutionResponse:
    started = perf_counter()
    data, steps = deepcopy(request.data), []
    response = ExecutionResponse(
        status="success",
        operation=request.operation,
        input_data=request.data,
        before=deepcopy(data),
        duration_ms=0,
    )
    try:
        if challenge_id is not None:
            if not 1 <= challenge_id <= len(CHALLENGES):
                raise HTTPException(404, "Unknown challenge")
            challenge = CHALLENGES[challenge_id - 1]
            if request.operation != challenge[1]:
                raise ValueError("Operation does not match this challenge")
            allowed = challenge[4][0][0]
        else:
            if request.operation not in OPERATIONS[topic]:
                raise ValueError("Unknown operation for this topic")
            allowed = OPERATIONS[topic][request.operation]["data"]
        if set(data) != set(allowed):
            raise ValueError("Input fields must be: " + ", ".join(allowed))
        output = (
            run_challenge(challenge_id, data)
            if challenge_id is not None
            else HANDLERS[topic](request.operation, data, steps)
        )
        response.output = normalize(output)
        if request.has_prediction:
            response.expected = normalize(request.prediction)
            response.comparison = "Compared with your prediction"
            response.passed = response.output == response.expected
        if challenge_id is not None and request.case_id is not None:
            cases = CHALLENGES[challenge_id - 1][4]
            if request.case_id >= len(cases):
                raise ValueError("Unknown test case")
            case_data, expected = cases[request.case_id]
            if request.data == case_data:
                response.expected = expected
                response.passed = response.output == expected
                response.comparison = "Compared with predefined fixture"
            else:
                response.comparison = (
                    "Edited input: predefined expectation does not apply"
                )
                response.passed = None
        response.after = normalize(data)
        response.steps = normalize(
            steps or [{"operation": request.operation, "result": output}]
        )
    except (ValueError, TypeError, KeyError, IndexError) as error:
        response.status = "error"
        # Messages are domain errors only; never include tracebacks or local paths.
        response.validation_errors = [
            str(error)
            if isinstance(error, ValueError)
            else "Invalid value, missing key or out-of-range index"
        ]
        response.passed = False
    response.duration_ms = round((perf_counter() - started) * 1000, 3)
    return response


def make_endpoint(topic: str):
    def endpoint(request: ExecutionRequest) -> ExecutionResponse:
        return execute(topic, request)

    endpoint.__name__ = "execute_" + topic.replace("-", "_")
    return endpoint


for topic_name in HANDLERS:
    router.add_api_route(
        "/" + topic_name,
        make_endpoint(topic_name),
        methods=["POST"],
        response_model=ExecutionResponse,
    )


@router.post("/challenge/{challenge_id}", response_model=ExecutionResponse)
def challenge_endpoint(
    challenge_id: int, request: ExecutionRequest
) -> ExecutionResponse:
    return execute("challenge", request, challenge_id)


@router.get("/catalog")
def catalog() -> dict:
    challenges = []
    for index, (title, function, problem, difficulty, cases) in enumerate(
        CHALLENGES, 1
    ):
        challenges.append(
            {
                "id": index,
                "title": title,
                "operation": function,
                "problem": problem,
                "difficulty": difficulty,
                "cases": [
                    {"data": data, "expected": expected} for data, expected in cases
                ],
            }
        )
    return {
        "topics": [
            {"id": key, "title": title, "description": desc}
            for key, title, desc in TOPICS
        ],
        "operations": OPERATIONS,
        "challenges": challenges,
        "api_paths": API_PATHS,
    }


@router.get("/challenge/{challenge_id}/solution")
def solution(challenge_id: int) -> dict[str, str]:
    if not 1 <= challenge_id <= len(CHALLENGES):
        raise HTTPException(404, "Unknown challenge")
    function = getattr(exercises(), CHALLENGES[challenge_id - 1][1])
    return {"code": inspect.getsource(function)}


class AssessmentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    answers: dict[str, int] = Field(max_length=30)

    @field_validator("answers")
    @classmethod
    def valid_answers(cls, answers: dict[str, int]) -> dict[str, int]:
        for key, value in answers.items():
            if key not in {str(index) for index in range(1, 31)} or not 0 <= value <= 2:
                raise ValueError("Unknown question or answer option")
        return answers


@router.get("/assessment")
def questions() -> list[dict]:
    return [
        {"id": str(index), "topic": row[0], "question": row[1], "options": row[2]}
        for index, row in enumerate(QUESTION_ROWS, 1)
    ]


@router.post("/assessment")
def assess(request: AssessmentRequest) -> dict:
    results, scores = [], {str(i): {"correct": 0, "total": 3} for i in range(1, 11)}
    for index, (topic, _question, _options, answer, explanation) in enumerate(
        QUESTION_ROWS, 1
    ):
        correct = request.answers.get(str(index)) == answer
        scores[str(topic)]["correct"] += int(correct)
        results.append(
            {
                "id": str(index),
                "topic": topic,
                "correct": correct,
                "answer": answer,
                "explanation": explanation,
            }
        )
    total = sum(item["correct"] for item in results)
    return {
        "correct": total,
        "total": len(results),
        "percent": round(total / len(results) * 100, 1),
        "topics": scores,
        "results": results,
        "weak_topics": [
            key for key, score in scores.items() if score["correct"] < score["total"]
        ],
    }


class ComparisonRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    expected: JsonValue
    actual: JsonValue

    @field_validator("expected", "actual")
    @classmethod
    def bounded(cls, value: JsonValue) -> JsonValue:
        return bound_json(value)


@router.post("/compare")
def compare(request: ComparisonRequest) -> dict[str, bool]:
    # Compare JSON semantics on the backend, independent of object key order.
    return {"passed": request.expected == request.actual}


class BodyLimitMiddleware:
    """Reject oversized requests before parsing JSON, including chunked bodies."""

    def __init__(self, app, limit: int = 65536):
        self.app, self.limit = app, limit

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not scope["path"].startswith(
            ("/api/playground", "/api/day-03")
        ):
            await self.app(scope, receive, send)
            return
        body = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            body.extend(message.get("body", b""))
            if len(body) > self.limit:
                from starlette.responses import JSONResponse

                await JSONResponse(
                    {"detail": "Request body exceeds 64 KiB"}, status_code=413
                )(scope, receive, send)
                return
            if not message.get("more_body", False):
                break
        delivered = False

        async def replay():
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        await self.app(scope, replay, send)
