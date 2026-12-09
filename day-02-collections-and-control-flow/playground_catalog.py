"Allowlisted lessons and independent fixtures shared by"

"the UI and API tests."

TOPICS = [
    ("conditions", "Conditional statements", "Evaluate branches and guard clauses."),
    ("for-loop", "For loops & range", "Inspect iteration, accumulation and filtering."),
    ("while-loop", "While loops", "Trace termination and control flow safely."),
    ("list", "Advanced lists", "Explore mutation, copies and ordered collections."),
    (
        "tuple",
        "Tuples & unpacking",
        "Work with fixed-shape values and multiple returns.",
    ),
    ("set", "Sets & permissions", "Compare memberships and visualize set regions."),
    ("dictionary", "Dictionaries", "Index, group and aggregate key-value records."),
    (
        "comprehension",
        "Comprehensions",
        "Compare eager collections and lazy generators.",
    ),
    ("builtin", "Built-in functions", "Observe pairing, reduction and short circuits."),
    (
        "challenge",
        "Practical assessment",
        "Run 15 references, then test your understanding.",
    ),
]

OPERATIONS: dict[str, dict[str, dict]] = {topic[0]: {} for topic in TOPICS[:-1]}


def add(topic: str, name: str, data: dict, code: str, note: str = "") -> None:
    OPERATIONS[topic][name] = {"data": data, "code": code, "description": note}


add(
    "conditions",
    "health",
    {"temperature": 85, "pressure": 120, "is_active": True},
    "status = classify_asset(temperature, pressure, is_active)",
    "Offline takes precedence. Critical: temperature >80 or pressure >150.",
)
add(
    "conditions",
    "parity",
    {"number": 7},
    'result = "even" if number % 2 == 0 else "odd"',
)
add(
    "conditions",
    "grade",
    {"score": 85},
    'if score >= 90:\n    grade = "A"\nelif score >= 80:\n    grade = "B"\n'
    'elif score >= 70:\n    grade = "C"\nelif score >= 60:\n   '
    ' grade = "D"\nelse:\n    grade = "F"',
)
add(
    "for-loop",
    "range",
    {"start": 0, "stop": 10, "step": 2},
    "total = 0\nfor value in range(start, stop, step):\n    total += value",
    "Stop is excluded. Negative steps are supported; zero steps are invalid.",
)
add(
    "for-loop",
    "matrix",
    {"rows": 3, "columns": 4},
    "matrix = []\nfor row in range(1, rows + 1):\n    matrix.append([])\n"
    "    for column in range(1, columns + 1):\n        matrix"
    "[-1].append(row * column)",
)
add(
    "for-loop",
    "statistics",
    {"values": [1, 2, 3, 4]},
    "total = 0\nfor value in values:\n    total += value\navera"
    "ge = total / len(values) if values else None",
)
add(
    "for-loop",
    "assets",
    {"search": "pump", "is_active": True},
    "result = []\nfor asset in ASSETS:\n    if search.casefold"
    '() in asset["name"].casefold() '
    'and asset["is_active"] == is_active:\n        result.append(asset)',
)
add(
    "while-loop",
    "control",
    {"limit": 8, "action": "continue", "trigger": 3},
    "i = 0\nvisited = []\nwhile i < limit:\n    i += 1\n    if i == trigger:\n"
    '        if action == "break":\n            break\n       '
    ' if action == "continue":\n'
    "            continue\n        pass\n    visited.append(i)",
    "Choose break, continue or pass. Limit is at most 100; i"
    "ncrement precedes continue.",
)
add(
    "while-loop",
    "factorial",
    {"number": 5},
    "result = 1\nwhile number > 1:\n    result *= number\n    number -= 1",
)
add(
    "while-loop",
    "digits",
    {"number": 1203},
    "remaining = abs(number)\ntotal = reverse = 0\nwhile remaining:\n"
    "    remaining, digit = divmod(remaining, 10)\n    total "
    "+= digit\n    reverse = reverse * 10 + digit",
)
add(
    "while-loop",
    "retry",
    {"max_attempts": 3, "success_at": 2},
    "result = retry_sensor(max_attempts, success_at)",
    "Deterministic simulation, no network or delay.",
)

LIST_DATA = {"values": [3, 1, 2]}
for method, extra, expression in [
    ("append", {"value": 4}, "values.append(value)"),
    ("extend", {"other": [4, 5]}, "values.extend(other)"),
    ("insert", {"index": 1, "value": 8}, "values.insert(index, value)"),
    ("remove", {"value": 1}, "values.remove(value)"),
    ("pop", {"index": -1}, "removed = values.pop(index)"),
    ("clear", {}, "values.clear()"),
    ("index", {"value": 1}, "position = values.index(value)"),
    ("count", {"value": 3}, "count = values.count(value)"),
    ("sort", {"descending": False}, "values.sort(reverse=descending)"),
    ("reverse", {}, "values.reverse()"),
    ("copy", {}, "copied = values.copy()"),
    ("slice", {"start": 0, "stop": 3, "step": 2}, "result = values[start:stop:step]"),
    (
        "rotate",
        {"steps": 1},
        "k = steps % len(values) if values else 0\nresult = value"
        "s[-k:] + values[:-k] if k else values.copy()",
    ),
    (
        "pagination",
        {"page": 1, "page_size": 2},
        "offset = (page - 1) * page_size\nresult = values[offset:offset + page_size]",
    ),
]:
    add("list", method, {**LIST_DATA, **extra}, expression)
add(
    "list",
    "copies",
    {"rows": [[1], [2]], "value": 9},
    "alias = rows\nshallow = rows.copy()\ndeep = deepcopy(rows)\nrows[0].append(value)",
    "Compare aliasing and nested mutation after a shallow versus deep copy.",
)

for name, data, code in [
    ("create", {"values": [1, 2, 3]}, "result = tuple(values)"),
    ("index", {"values": [1, 2, 3], "index": 1}, "result = tuple(values)[index]"),
    ("single", {"value": 7}, "result = (value,)  # comma creates a tuple"),
    ("unpack", {"values": [1, 2]}, "left, right = tuple(values)"),
    ("starred", {"values": [1, 2, 3, 4]}, "first, *middle, last = tuple(values)"),
    ("swap", {"left": 1, "right": 2}, "left, right = right, left"),
    (
        "nested",
        {"name": "pump", "values": [45, 90]},
        "name, (temperature, pressure) = (name, tuple(values))",
    ),
    (
        "statistics",
        {"values": [35.5, 85, 45.5, 55]},
        "low, high, average = statistics_tuple(values)",
    ),
]:
    add("tuple", name, data, code)

for name, expression in [
    ("union", "a | b"),
    ("intersection", "a & b"),
    ("difference", "a - b"),
    ("symmetric_difference", "a ^ b"),
    (
        "relationships",
        '{"subset": a <= b, "superset": a >= b, "proper_subset":'
        ' a < b, "disjoint": a.isdisjoint(b)}',
    ),
    ("deduplicate", "set(values)"),
    ("frozenset", "frozenset(a)"),
]:
    add(
        "set",
        name,
        {"a": [1, 2, 3], "b": [3, 4, 4]},
        "a, b = set(a), set(b)\nresult = "
        + expression.replace("set(values)", "set(a)"),
    )
add(
    "set",
    "permissions",
    {"role": "viewer", "required": ["read", "operate"]},
    "missing = set(required) - PERMISSIONS[role]\ngranted = not missing",
    "Client-supplied role is a teaching input, never trusted authorization.",
)

for name, extra, code in [
    ("clear", {}, "mapping.clear()"),
    ("copy", {}, "result = mapping.copy()"),
    (
        "fromkeys",
        {"keys": ["a", "b"], "value": 0},
        "result = dict.fromkeys(keys, value)",
    ),
    ("get", {"key": "missing", "default": 0}, "result = mapping.get(key, default)"),
    ("items", {}, "result = list(mapping.items())"),
    ("keys", {}, "result = list(mapping.keys())"),
    ("pop", {"key": "pump"}, "result = mapping.pop(key)"),
    ("popitem", {}, "result = mapping.popitem()"),
    (
        "setdefault",
        {"key": "motor", "default": 2},
        "result = mapping.setdefault(key, default)",
    ),
    ("update", {"other": {"motor": 2}}, "mapping.update(other)"),
    ("values", {}, "result = list(mapping.values())"),
    ("merge", {"other": {"motor": 2}}, "result = mapping | other"),
]:
    add("dictionary", name, {"mapping": {"pump": 1}, **extra}, code)
add(
    "dictionary",
    "nested",
    {"mapping": {"pump": {"temperature": 45}}, "path": ["pump", "temperature"]},
    "result = mapping\nfor key in path:\n    result = result[key]",
)
for name in ["frequency", "counter"]:
    add(
        "dictionary",
        name,
        {"text": "pump"},
        "result = dict(Counter(text))"
        if name == "counter"
        else "result = {}\nfor character in text:\n    result[character"
        "] = result.get(character, 0) + 1",
    )
add(
    "dictionary",
    "group",
    {
        "employees": [
            {"name": "Ravi", "department": "Engineering"},
            {"name": "Maya", "department": "Engineering"},
        ]
    },
    "groups = defaultdict(list)\nfor employee in employees:\n "
    '   groups[employee["department"]].append(employee["name'
    '"])',
)
add("dictionary", "lookup", {"asset_id": 102}, "result = ASSET_LOOKUP.get(asset_id)")

for name, code in [
    (
        "compare",
        "loop = []\nfor value in values:\n    if keep(value):\n    "
        "    loop.append(transform(value))\n\n# Equivalent compreh"
        "ension\nresult = [transform(value) for value in values i"
        "f keep(value)]",
    ),
    (
        "generator",
        "iterator = (transform(value) for value in values if kee"
        "p(value))\nfirst_pass = list(iterator)\nsecond_pass = lis"
        "t(iterator)",
    ),
]:
    add(
        "comprehension",
        name,
        {"values": [1, 2, 3, 4], "transform": "square", "filter": "even"},
        code,
        "Transforms: square, double, negate. Filters: all, even, odd, positive.",
    )
add(
    "comprehension",
    "flatten",
    {"rows": [[1, 2], [], [3]]},
    "result = [value for row in rows for value in row]",
)

for name, data, code in [
    (
        "map",
        {"values": [1, 2, 3], "transform": "double"},
        "result = list(map(transform, values))",
    ),
    (
        "filter",
        {"values": [1, 2, 3], "filter": "even"},
        "result = list(filter(keep, values))",
    ),
    (
        "zip",
        {"left": [1, 2], "right": ["a"]},
        "result = list(zip(left, right, strict=False))",
    ),
    (
        "strict_zip",
        {"left": [1, 2], "right": ["a", "b"]},
        "result = list(zip(left, right, strict=True))",
    ),
    (
        "zip_longest",
        {"left": [1, 2], "right": ["a"]},
        "result = list(zip_longest(left, right, fillvalue=None))",
    ),
    (
        "enumerate",
        {"values": [10, 20], "start": 1},
        "result = list(enumerate(values, start))",
    ),
    (
        "any",
        {"values": [0, 2, 0]},
        "iterator = iter(values)\nresult = any(iterator)\nremaining = list(iterator)",
    ),
    (
        "all",
        {"values": [1, 0, 2]},
        "iterator = iter(values)\nresult = all(iterator)\nremaining = list(iterator)",
    ),
    (
        "reduce",
        {"values": [1, 2, 3], "initial": 0},
        "result = reduce(add, values, initial)",
    ),
    (
        "statistics",
        {"values": [1, 2, 3]},
        "result = (min(values, default=None), max(values, default=None), sum(values))",
    ),
    (
        "exhaustion",
        {"values": [1, 2, 3]},
        "iterator = iter(values)\nfirst = list(iterator)\nsecond = list(iterator)",
    ),
]:
    add("builtin", name, data, code)

CHALLENGES = [
    (
        "Second-largest unique",
        "second_largest",
        "Find the second-largest distinct integer; return null if absent.",
        "Easy",
        [
            ({"values": [4, 4, 2, 1]}, 2),
            ({"values": [2, 2]}, None),
            ({"values": [-3, -1, -2]}, -2),
        ],
    ),
    (
        "Ordered deduplication",
        "ordered_unique",
        "Keep only the first occurrence of each value.",
        "Easy",
        [({"values": [3, 1, 3]}, [3, 1]), ({"values": []}, [])],
    ),
    (
        "Missing numbers",
        "missing_numbers",
        "Find absent integers between inclusive start and stop.",
        "Easy",
        [
            ({"values": [1, 3], "start": 1, "stop": 4}, [2, 4]),
            ({"values": [], "start": 1, "stop": 2}, [1, 2]),
        ],
    ),
    (
        "Character frequencies",
        "character_frequencies",
        "Count characters; spaces and case are significant.",
        "Easy",
        [({"text": "pump"}, {"p": 2, "u": 1, "m": 1}), ({"text": ""}, {})],
    ),
    (
        "First non-repeating",
        "first_non_repeating",
        "Return the first character appearing once, or null.",
        "Medium",
        [({"text": "swiss"}, "w"), ({"text": "aabb"}, None)],
    ),
    (
        "Anagrams",
        "are_anagrams",
        "Ignore whitespace and case; compare character counts.",
        "Easy",
        [
            ({"left": "Listen", "right": "Silent"}, True),
            ({"left": "a!", "right": "a"}, False),
        ],
    ),
    (
        "Flatten and deduplicate",
        "flatten_unique",
        "Flatten one level and keep first occurrences.",
        "Medium",
        [({"rows": [[1, 2], [2, 3]]}, [1, 2, 3]), ({"rows": [[], []]}, [])],
    ),
    (
        "Tuple statistics",
        "statistics_tuple",
        "Return minimum, maximum and average; nulls for empty input.",
        "Easy",
        [({"values": [1, 2, 3]}, [1, 3, 2.0]), ({"values": []}, [None, None, None])],
    ),
    (
        "Group employees",
        "group_employees",
        "Group names by department in insertion order.",
        "Medium",
        [
            (
                {"employees": [{"name": "Ravi", "department": "Engineering"}]},
                {"Engineering": ["Ravi"]},
            ),
            ({"employees": []}, {}),
        ],
    ),
    (
        "Asset index",
        "asset_lookup",
        "Index sample assets by unique ID. Enter sample asset ID"
        "s; duplicates are rejected.",
        "Easy",
        [
            ({"ids": []}, {}),
            (
                {"ids": [101]},
                {
                    "101": {
                        "id": 101,
                        "name": "Industrial Pump",
                        "temperature": 45.5,
                        "pressure": 90,
                        "is_active": True,
                    }
                },
            ),
        ],
    ),
    (
        "Missing permissions",
        "missing_permissions",
        "Return sorted missing permissions, ignoring duplicates.",
        "Easy",
        [
            (
                {"required": ["read", "operate", "operate"], "granted": ["read"]},
                ["operate"],
            ),
            ({"required": [], "granted": []}, []),
        ],
    ),
    (
        "Even squares",
        "even_squares",
        "Square even integers, preserving order and duplicates.",
        "Easy",
        [({"values": [1, 2, -4]}, [4, 16]), ({"values": []}, [])],
    ),
    (
        "Strict zip",
        "combine_strict",
        "Pair equal-length lists; a length mismatch is an error.",
        "Easy",
        [
            ({"left": [1, 2], "right": ["a", "b"]}, [[1, "a"], [2, "b"]]),
            ({"left": [], "right": []}, []),
        ],
    ),
    (
        "Sensor validation",
        "validate_readings",
        "Use any/all, require nonempty finite readings in 0..150.",
        "Medium",
        [
            (
                {"readings": [45, 85]},
                {"has_readings": True, "all_valid": True, "any_critical": True},
            ),
            (
                {"readings": []},
                {"has_readings": False, "all_valid": False, "any_critical": False},
            ),
        ],
    ),
    (
        "Sorting and pagination",
        "sort_and_paginate",
        "Sort the sample dataset, then return one page.",
        "Medium",
        [
            (
                {
                    "sort_by": "temperature",
                    "sort_order": "desc",
                    "page": 99,
                    "page_size": 2,
                },
                [],
            ),
            (
                {"sort_by": "id", "sort_order": "asc", "page": 1, "page_size": 1},
                [
                    {
                        "id": 101,
                        "name": "Industrial Pump",
                        "temperature": 45.5,
                        "pressure": 90,
                        "is_active": True,
                    }
                ],
            ),
        ],
    ),
]

# Three independently authored questions per topic; answers stay server-side.
QUESTION_ROWS = [
    (
        1,
        "What is bool([])?",
        ["True", "False", "None"],
        1,
        "Empty Python containers are falsy.",
    ),
    (
        1,
        "Which check distinguishes None from zero?",
        ["if not value", "value is None", "value == False"],
        1,
        "Identity with None preserves valid zero values.",
    ),
    (
        1,
        "Inactive asset with temperature 90 is classified as?",
        ["Critical", "Normal", "Offline"],
        2,
        "The offline guard executes before threshold checks.",
    ),
    (
        2,
        "list(range(1, 5, 2)) is?",
        ["[1, 3]", "[1, 3, 5]", "[2, 4]"],
        0,
        "Range excludes its stop value.",
    ),
    (
        2,
        "enumerate(values, 1) yields?",
        ["Only values", "Index-value pairs starting at 1", "Reversed values"],
        1,
        "enumerate pairs each item with a counter.",
    ),
    (
        2,
        "Two nested loops of lengths n and m do how much work?",
        ["O(n+m)", "O(1)", "O(n*m)"],
        2,
        "Every outer iteration executes the inner loop.",
    ),
    (
        3,
        "Loop else runs when?",
        ["The loop exits without break", "Every iteration", "Only after break"],
        0,
        "Loop else means normal exhaustion, even for zero iterations.",
    ),
    (
        3,
        "continue does what?",
        ["Exits every loop", "Skips the rest of this iteration", "Does nothing"],
        1,
        "The next iteration begins; advance counters before continue.",
    ),
    (
        3,
        "pass does what?",
        ["Exits the loop", "Skips the iteration", "Nothing"],
        2,
        "pass is a no-op placeholder.",
    ),
    (
        4,
        "list.copy() copies nested lists too?",
        ["Yes", "No", "Only sorted lists"],
        1,
        "A shallow copy shares contained objects.",
    ),
    (
        4,
        "values.sort() returns?",
        ["A new sorted list", "None", "The largest value"],
        1,
        "sort mutates the list and returns None.",
    ),
    (
        4,
        "Removing the first list item usually costs?",
        ["O(1)", "O(log n)", "O(n)"],
        2,
        "Remaining elements must shift.",
    ),
    (
        5,
        "Which is a singleton tuple?",
        ["(1)", "[1]", "(1,)"],
        2,
        "The trailing comma creates the tuple.",
    ),
    (
        5,
        "Can a list inside a tuple mutate?",
        ["Yes", "No", "Only once"],
        0,
        "Tuple slots are immutable, contained objects may not be.",
    ),
    (
        5,
        "a, *rest = (1,2,3) makes rest?",
        ["(2,3)", "[2,3]", "3"],
        1,
        "Starred unpacking collects a list.",
    ),
    (
        6,
        "set() creates?",
        ["An empty set", "An empty dict", "A tuple"],
        0,
        "Empty braces create a dict; use set() for a set.",
    ),
    (
        6,
        "A - B means?",
        ["Union", "Items in A but not B", "Intersection"],
        1,
        "Difference is directional.",
    ),
    (
        6,
        "Which can be a set member?",
        ["A list", "A dict", "A frozenset"],
        2,
        "frozenset is immutable and hashable.",
    ),
    (
        7,
        "dict.get on a missing key does what?",
        [
            "Inserts the default",
            "Returns the default without insertion",
            "Always raises",
        ],
        1,
        "setdefault inserts; get only reads.",
    ),
    (
        7,
        "dict.fromkeys(keys, []) shares a list?",
        ["Yes", "No", "Only with one key"],
        0,
        "Each key refers to the same default object.",
    ),
    (
        7,
        "Average dictionary lookup cost is?",
        ["O(n)", "O(n log n)", "O(1)"],
        2,
        "Hash lookup is constant on average, not in every worst case.",
    ),
    (
        8,
        "A generator expression is evaluated?",
        ["Entirely at creation", "As it is consumed", "Never"],
        1,
        "Generators defer producing their values.",
    ),
    (
        8,
        "Does a comprehension variable leak to the enclosing scope?",
        ["Yes", "No", "Only strings"],
        1,
        "Comprehension iteration variables have their own scope.",
    ),
    (
        8,
        "Flatten [[1],[2,3]] using?",
        ["[x for row in rows for x in row]", "[rows for x in row]", "set(rows)"],
        0,
        "Outer iteration selects each row; inner iteration selects its items.",
    ),
    (
        9,
        "all([]) returns?",
        ["False", "None", "True"],
        2,
        "No item violates the condition; require nonempty input separately.",
    ),
    (
        9,
        "Strict zip with unequal lengths raises when?",
        ["During consumption", "Never", "Only during sorting"],
        0,
        "zip is lazy; consume it to trigger the mismatch check.",
    ),
    (
        9,
        "any stops after?",
        ["Every item", "The first truthy item", "The first falsy item"],
        1,
        "any short-circuits once the result is known.",
    ),
    (
        10,
        "Second-largest unique in [4,4,2] is?",
        ["4", "2", "None"],
        1,
        "Duplicate maxima do not count as a second distinct value.",
    ),
    (
        10,
        "Correct pagination order is?",
        ["Slice then filter", "Filter, sort, slice", "Slice then sort"],
        1,
        "Filtering and sorting precede selecting the requested page.",
    ),
    (
        10,
        "A reference solution passing establishes independent mastery?",
        ["Yes", "No", "Only with dark mode"],
        1,
        "Reference execution, self-reported practice and assessm"
        "ent are distinct evidence.",
    ),
]

API_PATHS = [
    "/",
    "/health",
    "/assets",
    "/assets/health",
    "/dashboard",
    "/assets/sensor/retry",
    "/assets/temperature/statistics",
    "/permissions/check",
    "/assets/groups",
    "/assets/status/counts",
    "/assets/lookup/{asset_id}",
    "/assets/summary",
    "/assets/filter-options",
    "/assets/health-map",
    "/assets/analytics",
    "/assets/validation",
    "/assets/numbered",
]
