"""The OMLE regular-expression dialect's parser (docs/README.md)."""
import pytest

from omle._regex import RegexError, check


@pytest.mark.parametrize("pattern, groups", [
    ("a+b", 0), (r"(?u)\b\w\w+\b", 0), (r"^\d{3}-\d{4}$", 0), (r"[a-z0-9_]+", 0),
    (r"[^\s,]+", 0), (r"(a|b)(c)?", 2), (r"(?:a)(b)", 1), (r"\.\*\/", 0), (r"x{2,}?", 0),
    (r"[-a]", 0), (r"[a-]", 0), (r"(?i)hello", 0), (r"(?iu)\w", 0), (r"[\[\]\-]", 0),
    (r"\t\n\r\f", 0), (r"((a)(b))", 3), ("", 0), ("ü+", 0)])
def test_in_the_dialect(pattern, groups):
    assert check(pattern) == groups


@pytest.mark.parametrize("pattern, why", [
    (r"(a)\1", "backreference"), (r"(?=a)", "lookahead"), (r"(?!a)", "lookahead"),
    (r"(?<=a)", "lookbehind"), (r"(?P<n>a)", "named group"), (r"(?>a)", "atomic"),
    (r"a*+", "possessive"), (r"a**", "repetition of a repetition"), (r"[a-[b]]", "nests"),
    (r"[a&&b]", "intersects"), (r"\p{L}", r"\p"), (r"\v", r"\v"), (r"[]", "empty class"),
    ("{", "not escaped"), ("]", "not escaped"), (r"a{3,1}", "reversed"), ("(a", "not closed"),
    ("a)", "closes no group"), (r"\A", r"\A"), (r"a\-b", "outside a class"),
    (r"a(?i)b", "inline flag"), (r"\q", r"\q"), ("*a", "nothing before it"),
    (r"[b-a]", "reversed"), ("a\\", "lone"), (r"[a-b-c]", "not first or last")])
def test_outside_the_dialect(pattern, why):
    with pytest.raises(RegexError, match=__import__("re").escape(why)):
        check(pattern)
