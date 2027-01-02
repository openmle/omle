"""User-defined functions (DefineFunction), on the shared cases in
tests/define_function/cases.json, which omle-runtime and omle.js run too: each
valid case validates and keeps its text, each invalid one reports its rule."""

import json
from pathlib import Path

import pytest

import omle

CASES = json.loads((Path(__file__).parent / "define_function" / "cases.json").read_text())


def model(case) -> omle.OMLEModel:
    dtype = case.get("dtype", "FLOAT64")
    return omle.OMLEModel.from_dict({
        "metadata": {"name": "m", "format_version": omle.FORMAT_VERSION},
        "operator_imports": [{"namespace": "omle.core", "version": "0.5"}],
        "function_imports": [{"namespace": "omle.functions", "version": "0.3"}],
        "inputs": [{"name": n, "type": {"dtype": dtype, "shape": [-1]}} for n in ("x", "y")],
        "outputs": [{"name": "out"}],
        "functions": [{"name": f["name"],
                       "parameters": [{"name": p, "data_type": dtype} for p in f["parameters"]],
                       "result_data_type": dtype, "body": f["body"]} for f in case["functions"]],
        "nodes": [{"name": "d", "domain": "omle.core", "op": "Derive",
                   "inputs": [{"name": {"value": "x"}}, {"name": {"value": "y"}}],
                   "outputs": [{"name": "out"}],
                   "attributes": [{"name": "expr", "expr": case["expr"]}]}],
    })


@pytest.mark.parametrize("case", CASES["valid"], ids=[c["name"] for c in CASES["valid"]])
def test_a_valid_case_validates_and_keeps_its_text(case):
    m = model(case)
    r = omle.validate(m)
    assert r.is_valid, str(r)
    d = m.to_dict()
    assert [f["body"] for f in d["functions"]] == [
        omle.Expression.parse(f["body"], m).to_text(m) for f in case["functions"]]
    # A call of the model's function is stored by its bare name.
    back = omle.OMLEModel.from_dict(d)
    assert back.nodes[0].attributes[0].expr == m.nodes[0].attributes[0].expr


@pytest.mark.parametrize("case", CASES["invalid"], ids=[c["name"] for c in CASES["invalid"]])
def test_an_invalid_case_reports_its_rule(case):
    r = omle.validate(model(case))
    assert not r.is_valid
    assert f"rule {case['rule']}" in str(r), str(r)


def test_a_call_of_a_model_function_is_its_bare_name():
    m = model(CASES["valid"][1])                      # quad calls twice
    quad = m.functions[1].body
    assert quad.apply.function == "twice"
    assert m.nodes[0].attributes[0].expr.apply.function == "quad"
