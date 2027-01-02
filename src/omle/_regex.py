"""The OMLE regular-expression dialect (docs/README.md, Regular Expressions).

``check(pattern)`` parses a pattern and returns its number of capturing
groups, or raises ``RegexError`` naming what is outside the dialect. It checks
the syntax only; the runtimes match.
"""
from __future__ import annotations

from dataclasses import dataclass

# Characters that mean something outside a class, and must be escaped to be
# themselves.
_META = set("\\.^$|?*+()[]{}")
# What a backslash may escape outside a class: the metacharacters and /.
_ESCAPABLE = _META | {"/"}
_CONTROL = {"t": "\t", "n": "\n", "r": "\r", "f": "\f"}
_CLASS_ESCAPES = set("dwsDWS")
_ANCHOR_ESCAPES = set("bB")
_FLAGS = ("(?iu)", "(?ui)", "(?i)", "(?u)")


class RegexError(ValueError):
    """A pattern outside the OMLE dialect."""


@dataclass
class _Parser:
    text: str
    pos: int = 0
    groups: int = 0

    def error(self, why: str):
        raise RegexError(f"{why} at position {self.pos} of {self.text!r}")

    def peek(self, k: int = 0):
        i = self.pos + k
        return self.text[i] if i < len(self.text) else None

    def take(self):
        c = self.peek()
        self.pos += 1
        return c

    # alternation := concat ('|' concat)*
    def alternation(self):
        self.concat()
        while self.peek() == "|":
            self.take()
            self.concat()

    def concat(self):
        while self.peek() not in (None, "|", ")"):
            self.repeat()

    def repeat(self):
        quantifiable = self.atom()
        if self.quantifier():
            if not quantifiable:
                self.error("a repetition of nothing that can repeat")
            if self.peek() in ("*", "+", "?", "{"):
                self.error("a repetition of a repetition")

    def quantifier(self) -> bool:
        c = self.peek()
        if c in ("*", "+", "?"):
            self.take()
            self._lazy_marker()
            return True
        if c == "{":
            start = self.pos
            self.take()
            low = self.number()
            high = low
            if self.peek() == ",":
                self.take()
                high = self.number() if self.peek() != "}" else None
            if low is None or self.peek() != "}":
                self.pos = start
                self.error("a { that is not a repetition {n}, {n,} or {n,m} (write \\{)")
            self.take()
            if high is not None and high < low:
                self.error(f"a repetition {{{low},{high}}} with its bounds reversed")
            self._lazy_marker()
            return True
        return False

    def _lazy_marker(self):
        if self.peek() == "?":
            self.take()
        if self.peek() == "+":
            self.error("a possessive quantifier")

    def number(self):
        digits = ""
        while self.peek() is not None and self.peek().isdigit() and self.peek().isascii():
            digits += self.take()
        return int(digits) if digits else None

    def atom(self) -> bool:
        """One atom; whether a quantifier may follow it."""
        c = self.peek()
        if c == "(":
            self.take()
            if self.peek() == "?":
                self.take()
                if self.peek() != ":":
                    kind = {"=": "a lookahead", "!": "a lookahead",
                            "<": "a lookbehind or named group", "P": "a named group",
                            ">": "an atomic group"}.get(self.peek(), "an inline flag")
                    self.error(f"{kind} (only (?:...) and a leading (?i) / (?u) are in "
                               "the dialect)")
                self.take()
            else:
                self.groups += 1
            self.alternation()
            if self.take() != ")":
                self.error("a group that is not closed")
            return True
        if c == "[":
            self.klass()
            return True
        if c in ("^", "$"):
            self.take()
            return False
        if c == "\\":
            return self.escape(in_class=False)
        if c in ("*", "+", "?"):
            self.error(f"a {c} with nothing before it to repeat")
        if c in ("]", "}", "{"):
            self.error(f"a {c} that is not escaped (write \\{c})")
        self.take()
        return True

    def escape(self, in_class: bool) -> bool:
        self.take()                                  # the backslash
        c = self.take()
        if c is None:
            self.error("a pattern that ends in a lone \\")
        if c in _CONTROL or c in _CLASS_ESCAPES:
            return True
        if not in_class and c in _ANCHOR_ESCAPES:
            return False
        if c in _ESCAPABLE or (in_class and c == "-"):
            return True
        if c.isdigit():
            self.error("a backreference")
        what = {"p": "a \\p{...} class", "P": "a \\P{...} class", "v": "\\v",
                "A": "\\A", "z": "\\z", "Z": "\\Z", "-": "\\- outside a class"}.get(c, f"\\{c}")
        self.error(f"{what}, which is not in the dialect")

    def klass(self):
        self.take()                                  # [
        if self.peek() == "^":
            self.take()
        first, items = True, 0
        while True:
            c = self.peek()
            if c is None:
                self.error("a class that is not closed")
            if c == "]":
                if items == 0:
                    self.error("an empty class")
                self.take()
                return
            if c == "[":
                self.error("a [ inside a class (write \\[: Java nests classes)")
            if c == "&" and self.peek(1) == "&":
                self.error("&& inside a class (Java intersects classes)")
            if c == "-" and not first and self.peek(1) != "]":
                self.error("a - that is not first or last in a class and not a range (write \\-)")
            low = self.class_char()
            if self.peek() == "-" and self.peek(1) not in ("]", None):
                self.take()
                if self.peek() == "[":
                    self.error("a [ inside a class (write \\[: Java nests classes)")
                high = self.class_char()
                if low is None or high is None:
                    self.error("a range with a class escape at an end")
                if high < low:
                    self.error(f"a range {chr(low)!r}-{chr(high)!r} with its ends reversed")
            first = False
            items += 1

    def class_char(self):
        """A class member: its code point, or None for \\d \\w \\s and the like."""
        if self.peek() == "\\":
            start = self.pos
            self.escape(in_class=True)
            c = self.text[start + 1]
            if c in _CLASS_ESCAPES:
                return None
            return ord(_CONTROL.get(c, c))
        return ord(self.take())


def check(pattern: str) -> int:
    """The number of capturing groups of *pattern*; RegexError if it is not
    in the OMLE dialect."""
    if not isinstance(pattern, str):
        raise RegexError(f"a pattern is a string, got {type(pattern).__name__}")
    text = pattern
    for flag in _FLAGS:
        if text.startswith(flag):
            text = text[len(flag):]
            break
    p = _Parser(text)
    p.alternation()
    if p.peek() is not None:
        p.error("a ) that closes no group")
    return p.groups
