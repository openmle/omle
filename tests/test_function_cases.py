"""tests/functions/cases.json, the function cases omle-runtime and omle.js run:
each case is a model that validates, and its expected values are the
registry's definitions, recomputed here from Python's math and re. A wrong
expected value in the file would otherwise be matched by both runtimes."""

import json
import math
import re
from pathlib import Path

import pytest

import omle
from omle.ir.expression import Expression

FILE = json.loads((Path(__file__).parent / "functions" / "cases.json").read_text())
CASES = FILE["cases"]


def _num(v):
    """A numeric value as the cases write it: "NaN" and the infinities are text."""
    return {"NaN": math.nan, "Infinity": math.inf, "-Infinity": -math.inf}.get(v, v) \
        if isinstance(v, str) else v


def _domain(f):
    """A math function outside its domain is NaN; at a pole, the infinity."""
    def g(*a):
        try:
            return f(*a)
        except ValueError:
            return math.nan
    return g


def _atanh(x):
    if abs(x) == 1.0:
        return math.copysign(math.inf, x)
    return _domain(math.atanh)(x)


def _cbrt(x):
    """The real cube root (math.cbrt from Python 3.11)."""
    if hasattr(math, "cbrt"):
        return math.cbrt(x)
    return math.copysign(abs(x) ** (1.0 / 3.0), x)


def _levenshtein(s, t):
    prev = list(range(len(t) + 1))
    for i, a in enumerate(s, 1):
        cur = [i]
        for j, b in enumerate(t, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a != b)))
        prev = cur
    return prev[-1]


def _occurrences(s, delim):
    """Where delim starts in s, overlapping ones included (Spark's
    substring_index)."""
    return [i for i in range(len(s) - len(delim) + 1) if s.startswith(delim, i)] if delim else []


def _substring_index(s, delim, count):
    if count == 0:
        return ""
    at = _occurrences(s, delim)
    if count > 0:
        return s if count > len(at) else s[:at[count - 1]]
    return s if -count > len(at) else s[at[count] + len(delim):]


def _regex_find(s, pattern):
    m = re.search(pattern, s)
    return -1 if m is None else m.start()


def _chr(x):
    x = int(x)
    return None if x < 0 or x > 0x10FFFF or 0xD800 <= x <= 0xDFFF else chr(x)


# Each function of the file by its registry name: arguments in, the value out.
# A null argument gives a null, checked before the function is called.
REFERENCE = {
    "atan2": math.atan2,
    "asinh": math.asinh,
    "acosh": _domain(math.acosh),
    "atanh": _atanh,
    "cbrt": _cbrt,
    "reverse": lambda s: s[::-1],
    "ascii": lambda s: ord(s[0]) if s else 0,
    "octet_length": lambda s: len(s.encode("utf-8")),
    "levenshtein": _levenshtein,
    "regex_count": lambda s, p: len(re.findall(p, s)),
    "regex_find": _regex_find,
    "substring_index": _substring_index,
    "chr": _chr,
}


def _is_null(v):
    return v is None or (isinstance(v, float) and math.isnan(v))


def _parsed(case):
    """The case's function and its arguments: input names, or literals."""
    tree = Expression.parse(case["expr"]).to_dict()["apply"]
    name = tree["function"].removeprefix("omle.functions.")
    args = []
    for a in tree["arguments"]:
        if "ref" in a:
            args.append(("input", a["ref"]))
        else:
            (value,) = a["literal"].values()
            args.append(("literal", value))
    return name, args


def test_every_function_of_the_file_has_a_reference():
    assert {_parsed(c)[0] for c in CASES} == set(REFERENCE)


@pytest.mark.parametrize("case", CASES, ids=[c["expr"] for c in CASES])
def test_case_is_a_valid_model(case):
    inputs = case["inputs"]
    assert len({len(v) for v in inputs.values()} | {len(case["want"])}) == 1
    dtype = {k: "STRING" if any(isinstance(v, str) for v in vs) else "FLOAT64"
             for k, vs in inputs.items()}
    m = omle.OMLEModel.from_dict({
        "metadata": {"name": "m", "format_version": omle.FORMAT_VERSION},
        "operator_imports": [{"namespace": "omle.core", "version": "0.5"}],
        "function_imports": [{"namespace": "omle.functions", "version": "0.3"}],
        "inputs": [{"name": k, "type": {"dtype": dtype[k], "shape": [-1]}} for k in inputs],
        "outputs": [{"name": "o"}],
        "nodes": [{"name": "d", "domain": "omle.core", "op": "Derive",
                   "inputs": [{"name": {"value": k}} for k in inputs], "outputs": [{"name": "o"}],
                   "attributes": [{"name": "expr", "expr": case["expr"]}]}]})
    r = omle.validate(m)
    assert r.is_valid, str(r)


@pytest.mark.parametrize("case", CASES, ids=[c["expr"] for c in CASES])
def test_expected_values_are_the_definitions(case):
    name, args = _parsed(case)
    f = REFERENCE[name]
    for row, want in enumerate(case["want"]):
        values = [_num(case["inputs"][v][row]) if kind == "input" else v for kind, v in args]
        got = None if any(_is_null(v) for v in values) else f(*values)
        want = _num(want)
        if _is_null(want):
            assert _is_null(got), (row, got)
        elif isinstance(want, str):
            assert got == want, (row, got)
        else:
            assert math.isclose(got, want, rel_tol=1e-15, abs_tol=0.0) or got == want, (row, got)
