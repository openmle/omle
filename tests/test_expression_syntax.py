"""The expression syntax (docs/expression-syntax.md) and expressions stored as
text (format 0.8): the shared test vectors, and reading and writing models."""

import json
import math
from pathlib import Path

import pytest

import omle
from omle.ir.expression import Expression
from omle.ir.expression_text import ExpressionSyntaxError

CASES = json.loads((Path(__file__).parent / "expression_syntax" / "cases.json").read_text())
OK = [c for c in CASES["cases"] if "tree" in c]
BAD = [c for c in CASES["cases"] if "error" in c]


def _plain(v):
    """A tree with its floats as the vectors write them."""
    if isinstance(v, float):
        if math.isnan(v):
            return "NaN"
        if math.isinf(v):
            return "Infinity" if v > 0 else "-Infinity"
        if v == 0 and math.copysign(1, v) < 0:
            return "-0"
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_plain(x) for x in v]
    return v


@pytest.mark.parametrize("case", OK, ids=[c["text"] for c in OK])
def test_vector_parses_to_its_tree_and_canonical_text(case):
    e = Expression.parse(case["text"])
    assert _plain(e.to_dict()) == case["tree"]
    assert e.to_text() == case["canonical"]
    assert _plain(Expression.parse(case["canonical"]).to_dict()) == case["tree"]


@pytest.mark.parametrize("case", BAD, ids=[c["text"] or "(empty)" for c in BAD])
def test_vector_error_position(case):
    with pytest.raises(ExpressionSyntaxError) as ex:
        Expression.parse(case["text"])
    assert (ex.value.line, ex.value.column) == (case["error"]["line"],
                                                case["error"]["column"])


def _model(version="0.8.0", expr="ln1p(x) + case_when(x > 1.0, 2.0, 0.0)", functions=()):
    m = omle.OMLEModel.from_dict({
        "metadata": {"name": "m", "format_version": version},
        "operator_imports": [{"namespace": "omle.core", "version": "0.5"}],
        "function_imports": [{"namespace": "omle.functions", "version": "0.3"}],
        "inputs": [{"name": "x", "type": {"dtype": "FLOAT64", "shape": [-1]}}],
        "outputs": [{"name": "y"}],
        "functions": list(functions),
        "nodes": [{"name": "d", "domain": "omle.core", "op": "Derive",
                   "inputs": [{"name": {"value": "x"}}],
                   "outputs": [{"name": "y", "type": {"dtype": "FLOAT64", "shape": [-1]}}],
                   "attributes": [{"name": "expr", "expr": expr}]}],
    })
    return m


def test_a_0_8_model_stores_text_in_json_and_proto():
    m = _model()
    assert m.to_dict()["nodes"][0]["attributes"][0]["expr"] == \
        "ln1p(x) + case_when(x > 1.0, 2.0, 0.0)"
    from omle.proto.convert import ir_to_proto, proto_to_ir
    msg = ir_to_proto(m)
    attr = msg.nodes[0].attributes[0]
    assert attr.WhichOneof("value") == "expr" and attr.expr.startswith("ln1p(x)")
    back = proto_to_ir(msg)
    assert back.nodes[0].attributes[0].expr == m.nodes[0].attributes[0].expr
    assert omle.validate(back).is_valid, str(omle.validate(back))


def test_a_0_7_model_is_refused():
    """0.8 is the oldest readable MINOR: a 0.7 model's expressions were trees."""
    r = omle.validate(_model("0.7.0"))
    assert not r.is_valid and "format_version" in str(r)


def test_a_tree_in_a_document_is_rule_12_12():
    """A 0.7 JSON document held the tree under "expr": not text."""
    tree = Expression.parse("sqrt(x)").to_dict()
    a = omle.Attribute.from_dict({"name": "expr", "expr": tree})
    assert a.expr is None and "not dict" in str(a._expr_error)
    m = _model()
    m.nodes[0].attributes[0] = a
    assert "12.12" in str(omle.validate(m))


def test_text_that_does_not_parse_is_rule_12_12_and_is_kept():
    m = _model(expr="ln1p(x")
    assert m.nodes[0].attributes[0].expr is None
    r = omle.validate(m)
    assert not r.is_valid and "12.12" in str(r) and "1:7" in str(r)
    assert m.to_dict()["nodes"][0]["attributes"][0]["expr"] == "ln1p(x"


def test_case_when_arity_rule_12_13():
    assert "12.13" in str(omle.validate(_model(expr="case_when(x > 1.0, 2.0)")))
    assert "12.13" in str(omle.validate(_model(expr="case_when(1.0, 2.0, 0.0)")))
    assert omle.validate(_model(expr="case_when(x > 1.0, 2.0, x > 0.0, 1.0, 0.0)")).is_valid


def test_a_function_body_is_text_and_calls_resolve_to_the_model_function():
    fn = {"name": "twice", "parameters": [{"name": "v", "data_type": "FLOAT64"}],
          "result_data_type": "FLOAT64", "body": "v * 2.0"}
    m = _model(expr="twice(x) + sqrt(x)", functions=[fn])
    e = m.nodes[0].attributes[0].expr
    assert e.apply.arguments[0].apply.function == "twice"
    assert e.apply.arguments[1].apply.function == "omle.functions.sqrt"
    d = m.to_dict()
    assert d["functions"][0]["body"] == "v * 2.0"
    assert d["nodes"][0]["attributes"][0]["expr"] == "twice(x) + sqrt(x)"
    assert omle.validate(m).is_valid, str(omle.validate(m))


def test_expressions_built_in_code_are_written_as_text():
    e = Expression.from_apply("omle.functions.add", Expression.from_ref("a"),
                              Expression.from_apply("omle.functions.mul",
                                                    Expression.from_ref("b"),
                                                    Expression.from_ref("c")))
    assert e.to_text() == "a + b * c"
    assert Expression.from_apply("add", Expression.from_ref("a"),
                                 Expression.from_ref("b")).to_text() == "a + b"
