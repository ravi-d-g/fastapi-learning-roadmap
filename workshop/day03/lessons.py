"""Inspectable, allowlisted lesson functions; no evaluation of submitted source."""

import asyncio
import inspect
from functools import reduce, wraps
from time import perf_counter


def timed(function):
    """Return a result and measured milliseconds; preserve callable metadata."""
    if inspect.iscoroutinefunction(function):

        @wraps(function)
        async def async_wrapper(*args, **kwargs):
            start = perf_counter()
            result = await function(*args, **kwargs)
            return {"result": result, "duration_ms": (perf_counter() - start) * 1000}

        return async_wrapper

    @wraps(function)
    def wrapper(*args, **kwargs):
        start = perf_counter()
        result = function(*args, **kwargs)
        return {"result": result, "duration_ms": (perf_counter() - start) * 1000}

    return wrapper


def efficiency(actual: float, expected: float = 100) -> float:
    """Return percent efficiency; reject nonpositive target output."""
    if expected <= 0:
        raise ValueError("expected must be positive")
    return round(actual / expected * 100, 2)


def binding(asset, /, reading=20, *, unit="C"):
    """asset is positional-only; unit is keyword-only."""
    return {"asset": asset, "reading": reading, "unit": unit}


def argument_binding(data):
    signature = inspect.signature(binding)
    try:
        bound = signature.bind(*data["args"], **data["kwargs"])
        bound.apply_defaults()
        return {
            "bound": dict(bound.arguments),
            "result": binding(*bound.args, **bound.kwargs),
        }
    except TypeError as error:
        return {"error": str(error)}


def mutable_defaults(data):
    # A fresh teaching function isolates the demonstration between HTTP requests.
    def shared(value, bucket=[]):  # noqa: B006
        bucket.append(value)
        return bucket.copy()

    def safe(value, bucket=None):
        if bucket is None:
            bucket = []
        bucket.append(value)
        return bucket.copy()

    return {
        "shared": [shared(v) for v in data["values"]],
        "safe": [safe(v) for v in data["values"]],
    }


def packing(data):
    def collect(*args, **kwargs):
        return {"positional": list(args), "keywords": kwargs}

    def forward(*args, **kwargs):
        return collect(*args, **kwargs)

    return forward(*data["args"], **data["kwargs"])


def transformations(data):
    values = data["values"]
    lazy = map(lambda x: x * 2, values)
    return {
        "mapped": list(lazy),
        "exhausted": list(lazy),
        "filtered": list(filter(lambda x: x > 0, values)),
        "sorted": sorted(values, key=lambda x: -x),
        "sum": reduce(lambda a, b: a + b, values, 0),
    }


_SCOPE_VALUE = "module"


def scope(data):
    global _SCOPE_VALUE
    # Read global, mutate a local object, rebind a closure variable. No shared writes.
    value = data["start"]
    items = []

    def inner():
        nonlocal value
        value += 1
        items.append(value)
        local = "shadow"
        return {
            "local": local,
            "enclosing": value,
            "global": _SCOPE_VALUE,
            "builtin": len(items),
        }

    result = inner()
    return {"resolution": result, "mutated": items, "rebound": value}


def counter_factory(start=0):
    """Each invocation owns an independent enclosing cell."""
    count = start

    def increment():
        nonlocal count
        count += 1
        return count

    return increment


def closures(data):
    first, second = counter_factory(data["start"]), counter_factory(data["start"])
    late = [lambda: i for i in range(3)]  # noqa: B023 - deliberate late binding lesson
    fixed = [lambda i=i: i for i in range(3)]
    return {
        "first": [first() for _ in range(data["count"])],
        "second": second(),
        "late": [f() for f in late],
        "fixed": [f() for f in fixed],
    }


def decorators(data):
    trace = []

    def tag(name):
        def decorate(function):
            @wraps(function)
            def wrapper(*args, **kwargs):
                trace.append(name + " before")
                result = function(*args, **kwargs)
                trace.append(name + " after")
                return result

            return wrapper

        return decorate

    @tag("outer")
    @tag("inner")
    def double(value):
        """Double a reading."""
        trace.append("function")
        return value * 2

    @timed
    async def async_double(value):
        return value * 2

    async_result = asyncio.run(async_double(data["value"]))
    return {
        "value": double(data["value"]),
        "order": trace,
        "name": double.__name__,
        "async_value": async_result["result"],
    }


def classification_factory(threshold):
    """Capture a configurable educational threshold."""

    def classify(reading):
        return "Critical" if reading > threshold else "Normal"

    return classify


def classification(data):
    classify = classification_factory(data["threshold"])
    return [classify(v) for v in data["values"]]


def report(data):
    values = data["values"]
    classify = classification_factory(data["threshold"])
    return {
        "count": len(values),
        "average": sum(values) / len(values) if values else None,
        "critical": sum(classify(v) == "Critical" for v in values),
    }


def weighted(data):
    pairs = list(zip(data["values"], data["weights"], strict=True))
    total = sum(data["weights"])
    if total <= 0:
        raise ValueError("Total weight must be positive")
    return sum(v * w for v, w in pairs) / total


def discount(data):
    def apply(price, /, *, rate=0.1):
        return round(price * (1 - rate), 2)

    return apply(data["value"], rate=data["rate"])


def compose(data):
    def compose_functions(first, second):
        return lambda value: second(first(value))

    return compose_functions(lambda v: v + 1, lambda v: v * 2)(data["value"])


def deduplicate(data):
    return list(dict.fromkeys(data["values"]))


def paginate(data):
    ordered = sorted(data["values"])
    return ordered[data["offset"] : data["offset"] + data["limit"]]


def returns(data):
    return {
        "efficiency": efficiency(data["actual"], data["expected"]),
        "docstring": efficiency.__doc__,
        "annotations": {k: v.__name__ for k, v in efficiency.__annotations__.items()},
    }
