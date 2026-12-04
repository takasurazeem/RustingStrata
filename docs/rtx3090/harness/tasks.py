"""Coding tasks: each has a prompt (what the model sees) and hidden tests (asserts run against its code)."""

TASKS = [
    {
        "id": "lru_cache",
        "prompt": "Write a Python class `LRUCache` with `__init__(self, capacity: int)`, `get(self, key) -> int` (returns -1 if missing) and `put(self, key, value) -> None`. Both operations must be O(1). When capacity is exceeded, evict the least recently used key. `get` counts as a use.",
        "tests": """
c = LRUCache(2)
c.put(1, 1); c.put(2, 2)
assert c.get(1) == 1
c.put(3, 3)
assert c.get(2) == -1
c.put(4, 4)
assert c.get(1) == -1 and c.get(3) == 3 and c.get(4) == 4
c = LRUCache(1); c.put(1, 1); c.put(1, 5); assert c.get(1) == 5
c.put(2, 2); assert c.get(1) == -1 and c.get(2) == 2
""",
    },
    {
        "id": "merge_intervals",
        "prompt": "Write a Python function `merge_intervals(intervals: list[list[int]]) -> list[list[int]]` that merges all overlapping or touching closed intervals and returns them sorted by start. Input may be unsorted and may be empty. Example: [[1,3],[2,6],[8,10],[10,12]] -> [[1,6],[8,12]].",
        "tests": """
assert merge_intervals([[1,3],[2,6],[8,10],[10,12]]) == [[1,6],[8,12]]
assert merge_intervals([]) == []
assert merge_intervals([[5,7],[1,2]]) == [[1,2],[5,7]]
assert merge_intervals([[1,10],[2,3],[4,5]]) == [[1,10]]
assert merge_intervals([[1,4],[0,0]]) == [[0,0],[1,4]]
assert merge_intervals([[2,2],[2,2]]) == [[2,2]]
""",
    },
    {
        "id": "eval_expr",
        "prompt": "Write a Python function `evaluate(expr: str) -> float` that evaluates an arithmetic expression with non-negative decimal numbers (e.g. `3`, `2.5`), the binary operators + - * /, unary minus, parentheses and arbitrary whitespace, with the usual precedence and left associativity. Do not use eval, exec, compile or the ast module.",
        "tests": """
import math
for e, v in [("1 + 2 * 3", 7), ("(1 + 2) * 3", 9), ("10 / 4", 2.5), ("8 - 3 - 2", 3), ("2 * -3", -6),
             ("-(2 + 3) * 2", -10), ("  4.5*2 ", 9), ("100 / 10 / 5", 2), ("--3", 3), ("1 - -1", 2),
             ("((2))", 2), ("3 + 4 * 2 / (1 - 5)", 1)]:
    assert math.isclose(evaluate(e), v), (e, evaluate(e))
""",
    },
    {
        "id": "topo_sort",
        "prompt": "Write a Python function `build_order(deps: dict[str, list[str]]) -> list[str]` where `deps[x]` lists the packages x depends on. Return an order in which every package appears after all of its dependencies; include packages that only appear as dependencies. When several packages are available at once, take them in alphabetical order. Raise `ValueError` if there is a cycle.",
        "tests": """
assert build_order({"app": ["lib", "util"], "lib": ["util"], "util": []}) == ["util", "lib", "app"]
assert build_order({"b": [], "a": []}) == ["a", "b"]
assert build_order({"x": ["y"]}) == ["y", "x"]
assert build_order({"c": ["a", "b"], "d": ["a"]}) == ["a", "b", "c", "d"]
try:
    build_order({"a": ["b"], "b": ["a"]}); assert False
except ValueError:
    pass
try:
    build_order({"a": ["a"]}); assert False
except ValueError:
    pass
""",
    },
    {
        "id": "roman",
        "prompt": "Write two Python functions: `to_roman(n: int) -> str` for 1 <= n <= 3999 using standard subtractive notation, and `from_roman(s: str) -> int` that converts a valid Roman numeral back and raises `ValueError` for invalid input such as 'IIII', 'VV', 'IC', 'MMMM', '' or lowercase letters.",
        "tests": """
for n in range(1, 4000):
    assert from_roman(to_roman(n)) == n
assert to_roman(1994) == "MCMXCIV" and to_roman(3999) == "MMMCMXCIX" and to_roman(4) == "IV"
for bad in ["IIII", "VV", "IC", "MMMM", "", "iv", "XM", "IIV", "VX"]:
    try:
        from_roman(bad); assert False, bad
    except ValueError:
        pass
""",
    },
    {
        "id": "dijkstra",
        "prompt": "Write a Python function `shortest_path(edges: list[tuple[str, str, int]], start: str, goal: str) -> tuple[int, list[str]] | None` for a directed graph with non-negative weights. Return (total cost, list of nodes from start to goal) for a cheapest path, or None if goal is unreachable. If start == goal return (0, [start]).",
        "tests": """
E = [("a","b",1),("b","c",2),("a","c",5),("c","d",1),("b","d",10)]
assert shortest_path(E, "a", "d") == (4, ["a","b","c","d"])
assert shortest_path(E, "d", "a") is None
assert shortest_path(E, "a", "a") == (0, ["a"])
assert shortest_path([("a","b",0),("b","c",0)], "a", "c") == (0, ["a","b","c"])
assert shortest_path([], "x", "y") is None
""",
    },
    {
        "id": "rate_limiter",
        "prompt": "Write a Python class `SlidingWindowLimiter` with `__init__(self, limit: int, window: float)` and `allow(self, key: str, now: float) -> bool`. It allows at most `limit` accepted calls per key within any half-open time window (now - window, now]. Rejected calls do not count. Times passed to `allow` never decrease for a given key.",
        "tests": """
l = SlidingWindowLimiter(2, 10)
assert l.allow("a", 0) and l.allow("a", 1)
assert not l.allow("a", 5)
assert l.allow("b", 5)
assert not l.allow("a", 9.99)
assert l.allow("a", 10)
assert not l.allow("a", 10.5)
assert l.allow("a", 11)
l = SlidingWindowLimiter(1, 1)
assert l.allow("k", 0) and not l.allow("k", 0.5) and l.allow("k", 1) and not l.allow("k", 1.5)
""",
    },
    {
        "id": "json_flatten",
        "prompt": "Write a Python function `flatten(obj, sep='.') -> dict` that flattens nested dicts and lists into a single dict whose keys are paths: dict keys are joined with `sep`, list items use their index. Empty dicts and empty lists are kept as values at their path. A non-container top-level value maps to the key ''. Example: {'a': {'b': 1, 'c': [2, {'d': 3}]}} -> {'a.b': 1, 'a.c.0': 2, 'a.c.1.d': 3}.",
        "tests": """
assert flatten({'a': {'b': 1, 'c': [2, {'d': 3}]}}) == {'a.b': 1, 'a.c.0': 2, 'a.c.1.d': 3}
assert flatten({'x': {}, 'y': []}) == {'x': {}, 'y': []}
assert flatten([1, [2]]) == {'0': 1, '1.0': 2}
assert flatten({'a': {'b': 1}}, sep='/') == {'a/b': 1}
assert flatten(5) == {'': 5}
""",
    },
    {
        "id": "edit_distance",
        "prompt": "Write a Python function `edit_script(a: str, b: str) -> tuple[int, list[str]]` that returns the Levenshtein distance between a and b and one minimal list of operations transforming a into b, each operation a string 'insert X', 'delete X' or 'replace X Y' (X, Y single characters), in left-to-right order. Matching characters produce no operation.",
        "tests": """
def apply(a, ops, b):
    # replay ops by aligning greedily is ambiguous, so check counts and character effects instead
    assert all(o.split()[0] in ("insert","delete","replace") for o in ops)
    return True
for a, b, d in [("kitten","sitting",3),("","abc",3),("abc","",3),("flaw","lawn",2),("same","same",0),("ab","ba",2)]:
    dist, ops = edit_script(a, b)
    assert dist == d, (a, b, dist)
    assert len(ops) == d, (a, b, ops)
    apply(a, ops, b)
    ins = [o.split()[1] for o in ops if o.startswith("insert")]
    dele = [o.split()[1] for o in ops if o.startswith("delete")]
    rep = [o.split()[1:] for o in ops if o.startswith("replace")]
    from collections import Counter
    assert Counter(a) - Counter(dele) - Counter(x for x, _ in rep) + Counter(ins) + Counter(y for _, y in rep) == Counter(b), (a, b, ops)
""",
    },
    {
        "id": "word_wrap",
        "prompt": "Write a Python function `wrap(text: str, width: int) -> list[str]` that word-wraps text into lines of at most `width` characters. Words are separated by any whitespace; lines contain words joined by single spaces with no leading or trailing spaces. A word longer than `width` is split into chunks of exactly `width` characters (the last chunk may be shorter), and the remaining chunk can be followed by more words on the same line. Empty or whitespace-only text returns [].",
        "tests": """
assert wrap("the quick brown fox", 10) == ["the quick", "brown fox"]
assert wrap("", 5) == [] and wrap("   ", 5) == []
assert wrap("abcdefghij", 4) == ["abcd", "efgh", "ij"]
assert wrap("abcdefghij k", 4) == ["abcd", "efgh", "ij k"]
assert wrap("a  b\\n\\tc", 80) == ["a b c"]
assert wrap("hello world", 5) == ["hello", "world"]
assert wrap("aa bb cc", 5) == ["aa bb", "cc"]
""",
    },
]
