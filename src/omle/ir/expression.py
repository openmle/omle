"""Expression and Apply IR classes."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from ._util import obj_to_dict
from .types import NameRef, Scalar, ref_from_dict


@dataclass
class Apply:
    """Elementwise primitive application."""

    function: str = ""
    arguments: list["Expression"] = field(default_factory=list)

    def to_dict(self) -> dict:
        return obj_to_dict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Apply":
        return cls(
            function=d.get("function", ""),
            arguments=[Expression.from_dict(a) for a in d.get("arguments", [])],
        )


@dataclass
class Expression:
    """Tensor expression over row-aligned named values (oneof: literal/ref/apply)."""

    literal: Optional[Scalar] = None
    # The referenced name; a NameRef when it names one field of the value.
    ref: Optional["str | NameRef"] = None
    apply: Optional[Apply] = None

    def __post_init__(self) -> None:
        set_fields = sum(1 for v in (self.literal, self.ref, self.apply) if v is not None)
        if set_fields > 1:
            raise ValueError("Expression: only one of literal, ref, or apply may be set")

    # ── convenience constructors ──────────────────────────────────────────────

    @classmethod
    def from_literal(cls, scalar: Scalar) -> "Expression":
        return cls(literal=scalar)

    @classmethod
    def from_ref(cls, name: str) -> "Expression":
        return cls(ref=name)

    @classmethod
    def from_apply(cls, function: str, *args: "Expression") -> "Expression":
        return cls(apply=Apply(function=function, arguments=list(args)))

    # ── text (docs/expression-syntax.md) ──────────────────────────────────────

    @classmethod
    def parse(cls, text: str, model=None) -> "Expression":
        """The tree *text* means; *model* (an OMLEModel) resolves bare function
        names against its imports and functions, else omle.functions alone.
        Raises omle.ir.expression_text.ExpressionSyntaxError."""
        from . import expression_text as et
        return et.parse(text, _scope_of(model))

    def to_text(self, model=None) -> str:
        """The canonical text of this expression."""
        from . import expression_text as et
        return et.format(self, _scope_of(model))

    def to_dict(self) -> dict:
        return obj_to_dict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Expression":
        ref_raw = ref_from_dict(d.get("ref", d.get("column")))  # old "column" key too
        return cls(
            literal=Scalar.from_dict(d["literal"]) if "literal" in d else None,
            ref=ref_raw,
            apply=Apply.from_dict(d["apply"]) if "apply" in d else None,
        )


def _scope_of(model):
    from . import expression_text as et
    if model is None:
        return None
    return et.FunctionScope.of_model(model.function_imports, model.functions)


def expression_from_document(value):
    """An expression as a document holds it: (tree or None, the text when it
    does not parse, the error). Text is parsed against the current scope
    (expression_text.scope). Anything but text is an error (rule 12.12): a
    0.7 document's tree included."""
    from . import expression_text as et
    if isinstance(value, str):
        try:
            return et.parse(value), None, None
        except et.ExpressionSyntaxError as e:
            return None, value, e
    return None, None, ValueError(
        "an expression is text in the expression syntax (format 0.8), not "
        f"{type(value).__name__}")


def expression_to_document(expr: "Expression") -> str:
    """The text a document stores for *expr*."""
    from . import expression_text as et
    return et.format(expr)
