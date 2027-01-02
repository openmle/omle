"""The expression syntax (docs/expression-syntax.md): text to tree and back.

Format 0.8 stores an expression as text. ``parse`` reads it into the
``Expression`` tree the rest of the SDK works with, and ``format`` writes the
canonical text of a tree; ``parse(format(e))`` gives ``e`` back, its function
names resolved (section 5 of the syntax).

Function names resolve against a ``FunctionScope``: the model's own functions
and its imported function namespaces. ``OMLEModel`` sets one while it reads
or writes a document (``scope_for``), so an ``Attribute`` read on its own
resolves against ``omle.functions`` alone.
"""

from __future__ import annotations

import contextlib
import contextvars
import math
import re
import struct
from dataclasses import dataclass, field
from typing import Iterator, Optional

from .expression import Apply, Expression
from .types import NameRef, Scalar

__all__ = [
    "ExpressionSyntaxError", "FunctionScope", "parse", "format", "scope",
    "current_scope",
]

STD = "omle.functions"

# Text operator → function of omle.functions (section 4).
_BINARY = {
    "+": "add", "-": "sub", "*": "mul", "/": "div", "%": "mod",
    "=": "equal", "==": "equal", "!=": "not_equal", "<>": "not_equal",
    "<": "less_than", "<=": "less_or_equal", ">": "greater_than",
    ">=": "greater_or_equal",
}
# Function → (canonical sign, precedence level).
_OR, _AND, _NOT, _CMP, _ADD, _MUL, _UNARY, _PRIMARY = range(1, 9)
_OPERATOR_OF = {
    "or": ("OR", _OR), "and": ("AND", _AND),
    "equal": ("=", _CMP), "not_equal": ("!=", _CMP), "less_than": ("<", _CMP),
    "less_or_equal": ("<=", _CMP), "greater_than": (">", _CMP),
    "greater_or_equal": (">=", _CMP),
    "add": ("+", _ADD), "sub": ("-", _ADD), "mul": ("*", _MUL), "div": ("/", _MUL),
    "mod": ("%", _MUL),
}
_KEYWORDS = {"AND", "OR", "NOT", "IN", "TRUE", "FALSE", "NAN", "INFINITY", "NANF",
             "INFINITYF"}
_BARE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
_INT64 = (-(2 ** 63), 2 ** 63 - 1)


class ExpressionSyntaxError(ValueError):
    """A text that does not parse, or names no function (rule 12.12)."""

    def __init__(self, message: str, line: int, column: int) -> None:
        super().__init__(f"{line}:{column}: {message}")
        self.message, self.line, self.column = message, line, column


# ── Function names (section 5) ────────────────────────────────────────────────

@dataclass(frozen=True)
class FunctionScope:
    """The functions a bare name can mean: the model's own, then the imported
    function namespaces'."""

    local: frozenset = frozenset()
    namespaces: tuple = (STD,)
    _cache: dict = field(default_factory=dict, compare=False, hash=False, repr=False)

    @classmethod
    def of_model(cls, function_imports, functions) -> "FunctionScope":
        names = [i.get("namespace", "") if isinstance(i, dict) else getattr(i, "namespace", "")
                 for i in function_imports]
        local = [f.get("name", "") if isinstance(f, dict) else getattr(f, "name", "")
                 for f in functions]
        return cls(local=frozenset(n for n in local if n),
                   namespaces=tuple(n for n in names if n) or (STD,))

    def candidates(self, name: str) -> list[str]:
        """The qualified names a bare *name* could mean, in the imports."""
        if name not in self._cache:
            from ..registry import get_function_registry
            reg = get_function_registry()
            self._cache[name] = [f"{ns}.{name}" for ns in self.namespaces
                                 if reg.get(ns, name) is not None]
        return self._cache[name]

    def resolve(self, name: str) -> Optional[str]:
        """The stored name of bare *name*, or None when it names no function
        or more than one."""
        if name in self.local:
            return name
        c = self.candidates(name)
        return c[0] if len(c) == 1 else None

    def short(self, stored: str) -> str:
        """How *stored* is written: bare when the bare name reads back to it."""
        if stored in self.local:
            return stored
        bare = stored.rsplit(".", 1)[-1]
        return bare if "." in stored and self.resolve(bare) == stored else stored

    def canonical(self, stored: str) -> str:
        """*stored* resolved: a bare name of an imported function qualified."""
        if "." in stored or stored in self.local:
            return stored
        return self.resolve(stored) or stored


_SCOPE: contextvars.ContextVar[Optional[FunctionScope]] = contextvars.ContextVar(
    "omle_expression_scope", default=None)
def current_scope() -> FunctionScope:
    return _SCOPE.get() or FunctionScope()


@contextlib.contextmanager
def scope(s: Optional[FunctionScope]) -> Iterator[None]:
    """Resolve function names against *s* inside the block."""
    token = _SCOPE.set(s)
    try:
        yield
    finally:
        _SCOPE.reset(token)


# ── Lexer (section 2) ─────────────────────────────────────────────────────────

@dataclass
class _Tok:
    kind: str          # num, str, name, qname, kw, op, end
    text: str
    line: int
    col: int
    value: object = None


_NUM = re.compile(r"(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


_FLT_MAX = 3.4028234663852886e38
_FLT_OVERFLOW = _FLT_MAX + 2.0 ** 103       # halfway to the next power: ties go to inf


def _f32(x: float) -> float:
    """The float32 nearest x (ties to even), as a Python float."""
    if math.isnan(x) or math.isinf(x):
        return x
    if abs(x) > _FLT_MAX:
        return math.copysign(math.inf if abs(x) >= _FLT_OVERFLOW else _FLT_MAX, x)
    return struct.unpack("<f", struct.pack("<f", x))[0]


def _lex(text: str) -> list[_Tok]:
    toks: list[_Tok] = []
    i, line, col = 0, 1, 1
    n = len(text)

    def err(msg: str) -> ExpressionSyntaxError:
        return ExpressionSyntaxError(msg, line, col)

    while i < n:
        c = text[i]
        if c in " \t\r\n":
            if c == "\n":
                line, col = line + 1, 1
            else:
                col += 1
            i += 1
            continue
        start_line, start_col = line, col
        if c == "'" or c == "`":
            q = c
            j, buf = i + 1, []
            while True:
                if j >= n:
                    raise err("unterminated " + ("string" if q == "'" else "quoted name"))
                if text[j] == q:
                    if j + 1 < n and text[j + 1] == q:
                        buf.append(q)
                        j += 2
                        continue
                    break
                buf.append(text[j])
                j += 1
            value = "".join(buf)
            if q == "`" and not value:
                raise err("empty quoted name")
            toks.append(_Tok("str" if q == "'" else "qname", text[i:j + 1], start_line,
                             start_col, value))
            for ch in text[i:j + 1]:
                line, col = (line + 1, 1) if ch == "\n" else (line, col + 1)
            i = j + 1
            continue
        if c == '"':
            raise err("double quotes are not name quotes: quote a name with `backticks`, "
                      "a string with 'single quotes'")
        m = _NUM.match(text, i) if (c in "0123456789" or (
            c == "." and i + 1 < n and text[i + 1] in "0123456789")) else None
        if m:
            s = m.group(0)
            j = m.end()
            f32 = j < n and text[j] in "fF"
            if f32:
                j += 1
            if j < n and (text[j].isalnum() or text[j] == "_"):
                raise err(f"unexpected {text[j]!r} after the number {text[i:j]!r}")
            if f32:
                value: object = ("f32", _f32(float(s)))
            elif "." in s or "e" in s or "E" in s:
                value = ("f64", float(s))
            else:
                value = ("int", int(s))
            toks.append(_Tok("num", text[i:j], start_line, start_col, value))
            col += j - i
            i = j
            continue
        if c.isalpha() or c == "_":
            j = i + 1
            while j < n and (text[j].isalnum() or text[j] == "_") and text[j].isascii():
                j += 1
            word = text[i:j]
            if not _BARE.match(word):
                raise err(f"unexpected {text[j - 1]!r}")
            up = word.upper()
            if up in ("NAN", "INFINITY", "NANF", "INFINITYF"):
                x = math.nan if up.startswith("NAN") else math.inf
                toks.append(_Tok("num", word, start_line, start_col,
                                 ("f32" if up.endswith("F") else "f64", x)))
            elif up in _KEYWORDS:
                toks.append(_Tok("kw", up, start_line, start_col))
            else:
                toks.append(_Tok("name", word, start_line, start_col, word))
            col += j - i
            i = j
            continue
        two = text[i:i + 2]
        if two in ("<=", ">=", "!=", "<>", "=="):
            toks.append(_Tok("op", two, start_line, start_col))
            i, col = i + 2, col + 2
            continue
        if c in "+-*/%=<>(),.":
            toks.append(_Tok("op", c, start_line, start_col))
            i, col = i + 1, col + 1
            continue
        raise err(f"unexpected character {c!r}")
    toks.append(_Tok("end", "", line, col))
    return toks


# ── Parser (section 3) ────────────────────────────────────────────────────────

class _Parser:
    def __init__(self, text: str, scope_: FunctionScope) -> None:
        self.toks = _lex(text)
        self.k = 0
        self.scope = scope_

    @property
    def tok(self) -> _Tok:
        return self.toks[self.k]

    def next(self) -> _Tok:
        t = self.toks[self.k]
        self.k += 1
        return t

    def err(self, msg: str, t: Optional[_Tok] = None) -> ExpressionSyntaxError:
        t = t or self.tok
        return ExpressionSyntaxError(msg, t.line, t.col)

    def is_op(self, *signs: str) -> bool:
        return self.tok.kind == "op" and self.tok.text in signs

    def is_kw(self, *words: str) -> bool:
        return self.tok.kind == "kw" and self.tok.text in words

    def expect(self, sign: str, opened: Optional[_Tok] = None) -> None:
        if not self.is_op(sign):
            what = f"expected {sign!r}"
            if opened is not None:
                what += f" to close {opened.text!r} at {opened.line}:{opened.col}"
            raise self.err(what + (f", found {self.tok.text!r}" if self.tok.kind != "end"
                                   else ", found the end of the text"))
        self.next()

    def top(self) -> Expression:
        if self.tok.kind == "end":
            raise self.err("empty expression")
        e = self.or_()
        if self.tok.kind != "end":
            raise self.err(f"unexpected {self.tok.text!r}")
        return e

    @staticmethod
    def call(name: str, *args: Expression) -> Expression:
        return Expression(apply=Apply(function=f"{STD}.{name}", arguments=list(args)))

    def or_(self) -> Expression:
        e = self.and_()
        while self.is_kw("OR"):
            self.next()
            e = self.call("or", e, self.and_())
        return e

    def and_(self) -> Expression:
        e = self.not_()
        while self.is_kw("AND"):
            self.next()
            e = self.call("and", e, self.not_())
        return e

    def not_(self) -> Expression:
        if self.is_kw("NOT"):
            self.next()
            return self.call("not", self.not_())
        return self.comparison()

    def comparison(self) -> Expression:
        e = self.additive()
        if self.tok.kind == "op" and self.tok.text in ("=", "==", "!=", "<>", "<", "<=",
                                                       ">", ">="):
            op = self.next().text
            e = self.call(_BINARY[op], e, self.additive())
        elif self.is_kw("IN") or (self.is_kw("NOT") and self.toks[self.k + 1].kind == "kw"
                                  and self.toks[self.k + 1].text == "IN"):
            negate = self.is_kw("NOT")
            if negate:
                self.next()
            self.next()
            opened = self.tok
            self.expect("(")
            items = [self.or_()]
            while self.is_op(","):
                self.next()
                items.append(self.or_())
            self.expect(")", opened)
            e = self.call("not_in" if negate else "in", e, *items)
        if (self.tok.kind == "op" and self.tok.text in _BINARY and
                _OPERATOR_OF.get(_BINARY[self.tok.text], ("", 0))[1] == _CMP) or \
                self.is_kw("IN"):
            raise self.err("comparisons do not chain: parenthesize one of them")
        return e

    def additive(self) -> Expression:
        e = self.term()
        while self.is_op("+", "-"):
            op = self.next().text
            e = self.call(_BINARY[op], e, self.term())
        return e

    def term(self) -> Expression:
        e = self.unary()
        while self.is_op("*", "/", "%"):
            op = self.next().text
            e = self.call(_BINARY[op], e, self.unary())
        return e

    def unary(self) -> Expression:
        if self.is_op("-"):
            minus = self.next()
            if self.tok.kind == "num":
                return Expression(literal=self.number(self.next(), negative=True, at=minus))
            return self.call("neg", self.unary())
        if self.is_op("+"):
            raise self.err("there is no unary '+'")
        return self.primary()

    def number(self, t: _Tok, negative: bool = False, at: Optional[_Tok] = None) -> Scalar:
        kind, v = t.value                                        # type: ignore[misc]
        if kind == "int":
            v = -v if negative else v
            if not _INT64[0] <= v <= _INT64[1]:
                raise self.err(f"the integer {('-' if negative else '') + t.text} is "
                               "outside int64", at or t)
            return Scalar(int_value=v)
        v = -v if negative else v
        return Scalar(float_value=v) if kind == "f32" else Scalar(double_value=v)

    def primary(self) -> Expression:
        t = self.tok
        if t.kind == "num":
            self.next()
            return Expression(literal=self.number(t))
        if t.kind == "str":
            self.next()
            return Expression(literal=Scalar(string_value=t.value))    # type: ignore[arg-type]
        if self.is_kw("TRUE", "FALSE"):
            self.next()
            return Expression(literal=Scalar(bool_value=t.text == "TRUE"))
        if self.is_op("("):
            self.next()
            e = self.or_()
            self.expect(")", t)
            return e
        if t.kind in ("name", "qname"):
            parts = [self.next()]
            while self.is_op(".") and self.toks[self.k + 1].kind in ("name", "qname"):
                self.next()
                parts.append(self.next())
            if self.is_op("("):
                return self.call_of(parts)
            if len(parts) > 2:
                raise self.err(f"{'.'.join(p.value for p in parts)!r} is not a name: a "
                               "reference is a value or value.field; quote a name that "
                               "holds a dot", parts[0])
            if len(parts) == 2:
                return Expression(ref=NameRef(value=parts[0].value, field=parts[1].value))
            return Expression(ref=parts[0].value)
        if t.kind == "end":
            raise self.err("expected an operand, found the end of the text")
        raise self.err(f"expected an operand, found {t.text!r}")

    def call_of(self, parts: list[_Tok]) -> Expression:
        opened = self.tok
        self.next()
        args: list[Expression] = []
        if not self.is_op(")"):
            args.append(self.or_())
            while self.is_op(","):
                self.next()
                args.append(self.or_())
        self.expect(")", opened)
        if len(parts) > 1:
            name = ".".join(p.value for p in parts)
        else:
            bare = parts[0].value
            name = self.scope.resolve(bare)
            if name is None:
                c = self.scope.candidates(bare)
                if c:
                    raise self.err(f"function {bare!r} is in more than one imported "
                                   f"namespace ({', '.join(c)}): qualify it", parts[0])
                raise self.err(f"unknown function {bare!r}", parts[0])
        return Expression(apply=Apply(function=name, arguments=args))


def parse(text: str, scope_: Optional[FunctionScope] = None) -> Expression:
    """The tree *text* means. Raises ExpressionSyntaxError."""
    return _Parser(text, scope_ or current_scope()).top()


# ── Formatter ─────────────────────────────────────────────────────────────────

def _name(n: str) -> str:
    if _BARE.match(n) and n.upper() not in _KEYWORDS:
        return n
    return "`" + n.replace("`", "``") + "`"


def _layout(x: float, digits: int, reads_back) -> str:
    """x in the fewest significant digits (at most *digits*) that read back,
    laid out as section 2.6 says (Python's repr for a float64): positional
    when the decimal exponent k is in [-4, 16), with at least one digit
    after the point, else d[.ddd]e±kk with at least two exponent digits."""
    for p in range(1, digits + 1):
        s = f"{x:.{p - 1}e}"
        if reads_back(float(s)):
            break
    mant, exp = s.split("e")
    sign = "-" if mant.startswith("-") else ""
    ds = mant.lstrip("-").replace(".", "").rstrip("0") or "0"
    k = int(exp)
    if -4 <= k < 16:
        if k >= 0:
            whole = ds[:k + 1].ljust(k + 1, "0")
            frac = ds[k + 1:] or "0"
        else:
            whole, frac = "0", "0" * (-k - 1) + ds
        return f"{sign}{whole}.{frac}"
    m = ds[0] + ("." + ds[1:] if len(ds) > 1 else "")
    return f"{sign}{m}e{'-' if k < 0 else '+'}{abs(k):02d}"


def _literal(s: Scalar) -> str:
    if s.bool_value is not None:
        return "TRUE" if s.bool_value else "FALSE"
    if s.int_value is not None:
        return str(int(s.int_value))
    if s.string_value is not None:
        return "'" + s.string_value.replace("'", "''") + "'"
    f32 = s.float_value is not None
    x = float(s.float_value if f32 else (s.double_value if s.double_value is not None
                                         else 0.0))
    suffix = "f" if f32 else ""
    if math.isnan(x):
        return "NAN" + suffix
    if math.isinf(x):
        return ("-" if x < 0 else "") + "INFINITY" + suffix
    if x == 0:
        return ("-0.0" if math.copysign(1.0, x) < 0 else "0.0") + suffix
    if f32:
        x = _f32(x)
        return _layout(x, 9, lambda y: _f32(y) == x) + suffix
    return _layout(x, 17, lambda y: y == x)


class _Formatter:
    def __init__(self, scope_: FunctionScope) -> None:
        self.scope = scope_

    def std(self, fn: str) -> Optional[str]:
        """The omle.functions name *fn* is, or None."""
        c = self.scope.canonical(fn)
        return c[len(STD) + 1:] if c.startswith(STD + ".") else None

    def fmt(self, e: Expression) -> tuple[str, int]:
        if e.literal is not None:
            return _literal(e.literal), _PRIMARY
        if e.ref is not None:
            if isinstance(e.ref, NameRef) and e.ref.field:
                return f"{_name(e.ref.value)}.{_name(e.ref.field)}", _PRIMARY
            v = e.ref.value if isinstance(e.ref, NameRef) else e.ref
            return _name(v), _PRIMARY
        if e.apply is None:
            raise ValueError("an Expression with no literal, ref or apply")
        a, args = e.apply, e.apply.arguments
        std = self.std(a.function)
        if std in _OPERATOR_OF and len(args) == 2:
            sign, level = _OPERATOR_OF[std]
            if level == _CMP:
                left = self.wrap(args[0], lambda lv: lv <= _CMP)
                right = self.wrap(args[1], lambda lv: lv <= _CMP)
            else:
                left = self.wrap(args[0], lambda lv: lv < level)
                right = self.wrap(args[1], lambda lv: lv <= level)
            return f"{left} {sign} {right}", level
        if std == "neg" and len(args) == 1:
            x = args[0]
            t, lv = self.fmt(x)
            if x.literal is not None or lv < _UNARY or (x.apply is not None and
                                                        self.std(x.apply.function) == "neg"):
                return f"-({t})", _UNARY
            return f"-{t}", _UNARY
        if std == "not" and len(args) == 1:
            return "NOT " + self.wrap(args[0], lambda lv: lv < _NOT), _NOT
        if std in ("in", "not_in") and len(args) >= 2:
            x = self.wrap(args[0], lambda lv: lv <= _CMP)
            items = ", ".join(self.fmt(i)[0] for i in args[1:])
            return f"{x} {'NOT IN' if std == 'not_in' else 'IN'} ({items})", _CMP
        name = self.scope.short(a.function)
        written = ".".join(_name(p) for p in name.split(".")) if "." in name and \
            name not in self.scope.local else _name(name)
        return f"{written}({', '.join(self.fmt(x)[0] for x in args)})", _PRIMARY

    def wrap(self, e: Expression, needs) -> str:
        t, lv = self.fmt(e)
        return f"({t})" if needs(lv) else t


def format(expr: Expression, scope_: Optional[FunctionScope] = None) -> str:  # noqa: A001
    """The canonical text of *expr*."""
    return _Formatter(scope_ or current_scope()).fmt(expr)[0]
