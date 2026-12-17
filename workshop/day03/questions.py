"""Thirty single-select questions spanning the nine learning topics."""

ROWS = [
    (
        "returns",
        "A function falls through without return. What is returned?",
        ["None", "0", "False", "An empty tuple"],
        0,
        "Python implicitly returns None.",
    ),
    (
        "returns",
        "What does a float annotation enforce at runtime?",
        ["Nothing by itself", "Automatic conversion", "A TypeError", "Rounding"],
        0,
        "Annotations are metadata; validation requires additional code.",
    ),
    (
        "returns",
        "Where is a function docstring stored?",
        ["__doc__", "__name__", "__args__", "__return__"],
        0,
        "The first string statement becomes __doc__.",
    ),
    (
        "returns",
        "What happens after return is executed?",
        [
            "The function exits",
            "The next line runs",
            "All loops restart",
            "The function pauses",
        ],
        0,
        "return ends this call and sends a value to its caller.",
    ),
    (
        "binding",
        "In f(x, /, *, y), how must x be supplied?",
        ["Positionally", "By keyword", "Either way", "It cannot be supplied"],
        0,
        "Parameters before / are positional-only.",
    ),
    (
        "binding",
        "In f(x, *, y), how must y be supplied?",
        ["By keyword", "Positionally", "Only with **args", "It is optional"],
        0,
        "Parameters after * are keyword-only; no default means required.",
    ),
    (
        "binding",
        "f(1, x=2) for def f(x): ... produces?",
        ["TypeError", "2", "1", "A tuple"],
        0,
        "The same parameter has two bindings.",
    ),
    (
        "binding",
        "When are missing required arguments detected?",
        ["Before the body executes", "At return", "Only by a type checker", "Never"],
        0,
        "Argument binding precedes function-body execution.",
    ),
    (
        "defaults",
        "When is a default list created?",
        ["At function definition", "At every call", "On every append", "At return"],
        0,
        "Default expressions are evaluated when def executes.",
    ),
    (
        "defaults",
        "Which pattern allocates a fresh list when omitted?",
        [
            "Use None, then allocate inside",
            "Use [] as default",
            "Use a global list",
            "Use list() as default",
        ],
        0,
        "Both [] and list() defaults are evaluated once; allocate in the body.",
    ),
    (
        "defaults",
        "Does rebinding a local parameter mutate the caller list?",
        ["No", "Always", "Only when empty", "Only with annotations"],
        0,
        "Assignment changes a local binding; append changes the shared object.",
    ),
    (
        "defaults",
        "Are immutable defaults generally vulnerable to append leakage?",
        ["No", "Yes", "Only strings", "Only tuples"],
        0,
        "Immutable values cannot be mutated in place like a list.",
    ),
    (
        "packing",
        "What type does *args collect?",
        ["tuple", "list", "dict", "set"],
        0,
        "Extra positional arguments are packed into a tuple.",
    ),
    (
        "packing",
        "What type does **kwargs collect?",
        ["dict", "tuple", "list", "generator"],
        0,
        "Extra keyword arguments form a dictionary.",
    ),
    (
        "packing",
        "How do you forward both parameter groups?",
        [
            "f(*args, **kwargs)",
            "f(args, kwargs)",
            "f(**args, *kwargs)",
            "f(args + kwargs)",
        ],
        0,
        "Stars unpack positional and keyword collections at a call.",
    ),
    (
        "transform",
        "After list(map_iterator), what does another list call yield?",
        ["[]", "Original results", "None", "TypeError"],
        0,
        "map is a single-pass iterator and has been exhausted.",
    ),
    (
        "transform",
        "Does sorted mutate the original list?",
        ["No", "Yes", "Only numbers", "Only with key"],
        0,
        "sorted creates a new list; list.sort mutates in place.",
    ),
    (
        "transform",
        "Why give reduce an initializer?",
        [
            "It defines the empty case",
            "It sorts inputs",
            "It makes results lazy",
            "It changes variable scope",
        ],
        0,
        "The initializer is returned for an empty iterable.",
    ),
    (
        "scope",
        "Which is the name lookup order?",
        [
            "Local enclosing global built-in",
            "Global local enclosing built-in",
            "Built-in global local enclosing",
            "Local global built-in enclosing",
        ],
        0,
        "LEGB searches the nearest lexical scope first.",
    ),
    (
        "scope",
        "What declaration rebinds an enclosing function variable?",
        ["nonlocal", "global", "local", "static"],
        0,
        "nonlocal targets an existing enclosing function binding.",
    ),
    (
        "scope",
        "Does items.append(1) require global when items is a module list?",
        ["No", "Yes", "Only if empty", "Only in async code"],
        0,
        (
            "Mutation does not rebind the name; global is needed for assignment to "
            "that name."
        ),
    ),
    (
        "closures",
        "Two calls to counter_factory create what?",
        ["Independent cells", "One shared counter", "Two global names", "No state"],
        0,
        "Each factory invocation owns its local environment.",
    ),
    (
        "closures",
        "Why do loop lambdas return the last loop value?",
        [
            "They read a shared cell later",
            "They copy each value",
            "They run immediately",
            "lambda cannot use loops",
        ],
        0,
        "Free variables are looked up when the closure executes.",
    ),
    (
        "closures",
        "Which captures a loop value at definition time?",
        ["lambda i=i: i", "lambda: i", "lambda: global i", "lambda i: global"],
        0,
        "The default expression freezes the current value.",
    ),
    (
        "decorators",
        "@outer above @inner transforms f into?",
        ["outer(inner(f))", "inner(outer(f))", "outer(f)+inner(f)", "f(outer, inner)"],
        0,
        "Decorators are applied from the bottom upward.",
    ),
    (
        "decorators",
        "What does functools.wraps preserve?",
        [
            "Metadata and __wrapped__",
            "Thread safety",
            "Exception suppression",
            "Return type validation",
        ],
        0,
        "wraps copies metadata and exposes the wrapped callable for inspection.",
    ),
    (
        "decorators",
        "A timing wrapper for an async function must?",
        [
            "Await the coroutine inside the timing span",
            "Time coroutine construction only",
            "Call asyncio.run inside a running loop",
            "Remove async",
        ],
        0,
        "The coroutine body executes when awaited, not merely when constructed.",
    ),
    (
        "classification",
        "Where should reusable policy calculations live?",
        [
            "Service functions",
            "HTML strings",
            "Only route bodies",
            "Global mutable caches",
        ],
        0,
        "Services separate business policy from HTTP and storage.",
    ),
    (
        "classification",
        "How can a test replace a FastAPI repository dependency?",
        [
            "app.dependency_overrides",
            "Rewrite JSON responses",
            "Change browser localStorage",
            "Disable Pydantic",
        ],
        0,
        "Map the dependency callable to a test provider, then clear the override.",
    ),
    (
        "classification",
        "Which response fits a missing asset ID?",
        ["404", "200 with a fake asset", "500", "301"],
        0,
        "404 communicates that the requested resource does not exist.",
    ),
]
QUESTIONS = []
for index, (topic, prompt, options, _answer, explanation) in enumerate(ROWS):
    # Rotate correct option so the assessment is not position-biased.
    shift = index % 4
    options = options[-shift:] + options[:-shift] if shift else options
    QUESTIONS.append(
        dict(
            id=index,
            topic=topic,
            prompt=prompt,
            options=options,
            answer=shift,
            explanation=explanation,
        )
    )
