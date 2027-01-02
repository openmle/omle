"""Tests for registry-based validation (operators.v1.json + functions.v1.json)."""


import pytest

from omle import (
    Apply,
    Attribute,
    DataType,
    DefineFunction,
    Expression,
    FunctionParameter,
    InputSpec,
    Linear,
    ModelMetadata,
    NamespaceImport,
    Node,
    NodeInput,
    NodeOutput,
    OMLEModel,
    OutputRole,
    OutputSpec,
    Scalar,
    TaskType,
    Tensor,
    TensorEntry,
    TensorRef,
    TensorType,
    validate,
)
from omle.registry import (
    load_function_registry,
    load_operator_registry,
)

# ── Registry loading ──────────────────────────────────────────────────────────

def test_operator_registry_loads():
    reg = load_operator_registry()
    assert reg.known_namespace("omle.core")
    assert reg.known_namespace("omle.feature")
    assert reg.known_namespace("omle.ml")


def test_operator_registry_known_ops():
    reg = load_operator_registry()
    assert reg.get("omle.core", "Identity") is not None
    assert reg.get("omle.core", "Cast") is not None
    assert reg.get("omle.core", "Split") is not None
    assert reg.get("omle.feature", "StandardScaler") is not None
    assert reg.get("omle.feature", "OneHotEncoder") is not None
    assert reg.get("omle.feature", "Imputer") is not None
    assert reg.get("omle.feature", "Binarizer") is not None
    assert reg.get("omle.feature", "Bucketizer") is not None
    assert reg.get("omle.feature", "Discretizer") is not None
    assert reg.get("omle.feature", "LabelEncoder") is not None
    assert reg.get("omle.feature", "NormDiscrete") is not None
    assert reg.get("omle.feature", "MapValues") is not None
    assert reg.get("omle.ml", "Linear") is not None
    assert reg.get("omle.ml", "TreeEnsemble") is not None


def test_operator_registry_unknown_op():
    reg = load_operator_registry()
    assert reg.get("omle.core", "DoesNotExist") is None


def test_function_registry_loads():
    reg = load_function_registry()
    assert reg.known_namespace("omle.functions")


def test_function_registry_known_functions():
    reg = load_function_registry()
    for name in ("add", "sub", "mul", "div", "log", "exp", "sqrt",
                 "if", "coalesce", "is_missing", "map_values",
                 "equal", "less_than", "and", "or", "not",
                 "concat", "lower", "upper", "trim",
                 "in", "not_in", "cast"):
        assert reg.get("omle.functions", name) is not None, f"Missing function: {name}"


def test_function_registry_arity():
    reg = load_function_registry()
    add = reg.get("omle.functions", "add")
    assert add.min_args == 2
    assert add.max_args == 2
    assert not add.is_variadic

    log_ = reg.get("omle.functions", "log")
    assert log_.min_args == 1
    assert log_.max_args == 1

    coalesce = reg.get("omle.functions", "coalesce")
    assert coalesce.min_args == 1   # x1 required, x2 variadic (min 0 extra)
    assert coalesce.is_variadic

    map_values = reg.get("omle.functions", "map_values")
    assert map_values.min_args == 1   # x required, pairs variadic
    assert map_values.is_variadic


def test_function_registry_resolve_unqualified():
    reg = load_function_registry()
    fn = reg.resolve("log", ["omle.functions"])
    assert fn is not None
    assert fn.name == "log"


def test_function_registry_resolve_unknown():
    reg = load_function_registry()
    assert reg.resolve("does_not_exist", ["omle.functions"]) is None


# ── Helpers ───────────────────────────────────────────────────────────────────

def _base_model(**kwargs) -> OMLEModel:
    return OMLEModel(
        metadata=ModelMetadata(format_version="0.8.0", name="test"),
        inputs=[InputSpec(name="X")],
        outputs=kwargs.pop("outputs", [OutputSpec(name="X", role=OutputRole.PREDICTION)]),
        **kwargs,
    )


def _attr(name: str, **kw) -> Attribute:
    return Attribute(name=name, **kw)


# ── Operator import declaration ───────────────────────────────────────────────

def test_undeclared_operator_namespace():
    model = _base_model(
        nodes=[Node(name="n1", domain="omle.core", op="Identity",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("operator_imports" in e.message for e in result.errors)


def test_declared_operator_namespace_passes():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        nodes=[Node(name="n1", domain="omle.core", op="Identity",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


# ── Unknown operator ──────────────────────────────────────────────────────────

def test_unknown_operator_in_known_namespace():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        nodes=[Node(name="n1", domain="omle.core", op="Nonexistent",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("Unknown operator" in e.message for e in result.errors)


def test_vendor_namespace_skipped():
    """Custom/vendor namespaces are not validated against the registry."""
    model = _base_model(
        nodes=[Node(name="n1", domain="vendor.custom", op="MyOp",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    # Should be valid (no registry check for unknown namespace)
    assert result.is_valid, str(result)


# ── Required attributes ───────────────────────────────────────────────────────

def test_cast_missing_required_attribute():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        nodes=[Node(name="n1", domain="omle.core", op="Cast",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[])],   # missing output_dtype
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("output_dtype" in e.message for e in result.errors)


def test_cast_with_required_attribute_passes():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        nodes=[Node(name="n1", domain="omle.core", op="Cast",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[_attr("output_dtype", s="FLOAT32")])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


# ── Enum attribute values ─────────────────────────────────────────────────────

def test_normalizer_invalid_norm_enum():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="n1", domain="omle.feature", op="Normalizer",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[_attr("norm", s="l99")])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("norm" in e.message and "l99" in e.message for e in result.errors)


def test_normalizer_valid_norm_enum():
    for norm in ("l1", "l2", "max"):
        model = _base_model(
            operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
            nodes=[Node(name="n1", domain="omle.feature", op="Normalizer",
                        inputs=[NodeInput(name="X")],
                        outputs=[NodeOutput(name="y")],
                        attributes=[_attr("norm", s=norm)])],
            outputs=[OutputSpec(name="y")],
        )
        result = validate(model)
        assert result.is_valid, f"norm={norm!r}: {result}"


# ── Structured operators: body field required ─────────────────────────────────

def test_ml_linear_missing_body():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.ml", version="0.3")],
        nodes=[Node(name="clf", domain="omle.ml", op="Linear",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("linear" in e.message for e in result.errors)


def test_ml_linear_with_body_passes():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.ml", version="0.3")],
        nodes=[Node(name="clf", domain="omle.ml", op="Linear",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    linear=Linear(task_type=TaskType.REGRESSION,
                                  coefficients=TensorRef(id="coef")))],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


def test_ml_tree_ensemble_missing_body():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.ml", version="0.3")],
        nodes=[Node(name="te", domain="omle.ml", op="TreeEnsemble",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("tree_ensemble" in e.message for e in result.errors)


# ── Split operator ────────────────────────────────────────────────────────────

def test_split_output_count_mismatch():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        nodes=[Node(name="s1", domain="omle.core", op="Split",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="a"), NodeOutput(name="b")],
                    attributes=[_attr("sections", ints=[3, 3, 4])])],  # 3 sections, 2 outputs
        outputs=[OutputSpec(name="a")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("Split" in e.message and "outputs" in e.message for e in result.errors)


def test_split_negative_section():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        nodes=[Node(name="s1", domain="omle.core", op="Split",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="a"), NodeOutput(name="b")],
                    attributes=[_attr("sections", ints=[5, -1])])],
        outputs=[OutputSpec(name="a")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("positive" in e.message for e in result.errors)


def test_split_valid():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        nodes=[Node(name="s1", domain="omle.core", op="Split",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="a"), NodeOutput(name="b"), NodeOutput(name="c")],
                    attributes=[_attr("sections", ints=[3, 3, 4])])],
        outputs=[OutputSpec(name="a")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


# ── Impute operator ───────────────────────────────────────────────────────────

def test_impute_no_fill():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="imp", domain="omle.feature", op="Imputer",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("Impute" in e.message for e in result.errors)


def test_impute_both_fills():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="imp", domain="omle.feature", op="Imputer",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[
                        _attr("fill_value", f64=0.0),
                        _attr("fill_tensor", tensor=TensorRef(id="fill")),
                    ])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("Impute" in e.message for e in result.errors)


def test_impute_fill_value_only():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="imp", domain="omle.feature", op="Imputer",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[_attr("fill_value", f64=0.0)])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


def test_impute_fill_tensor_only():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="imp", domain="omle.feature", op="Imputer",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[_attr("fill_tensor", tensor=TensorRef(id="fill"))])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


# ── OneHotEncode operator ─────────────────────────────────────────────────────

def _ohe_attrs(cats: list[str], id_prefix: str):
    """Build categories + category_offsets tensor entries and attributes for OneHotEncoder."""
    cats_entry = TensorEntry(
        id=f"{id_prefix}_cats",
        dense=Tensor(
            name=f"{id_prefix}_cats",
            type=TensorType(dtype=DataType.STRING, shape=[len(cats)]),
            string_data=cats,
        ),
    )
    offsets_entry = TensorEntry(
        id=f"{id_prefix}_offsets",
        dense=Tensor(
            name=f"{id_prefix}_offsets",
            type=TensorType(dtype=DataType.INT64, shape=[2]),
            int64_data=[0, len(cats)],
        ),
    )
    attrs = [
        _attr("categories", tensor_ref=TensorRef(id=cats_entry.id)),
        _attr("category_offsets", tensor_ref=TensorRef(id=offsets_entry.id)),
    ]
    return [cats_entry, offsets_entry], attrs


def test_ohe_shape_mismatch():
    entries, attrs = _ohe_attrs(["a", "b", "c"], "ohe")
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="ohe", domain="omle.feature", op="OneHotEncoder",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(
                        name="y",
                        type=TensorType(dtype=DataType.FLOAT32, shape=[-1, 5]),  # 5 cols
                    )],
                    attributes=attrs)],  # 3 cats
        tensor_entries=entries,
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("OneHotEncode" in e.message for e in result.errors)


def test_ohe_shape_matches():
    entries, attrs = _ohe_attrs(["a", "b", "c"], "ohe")
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="ohe", domain="omle.feature", op="OneHotEncoder",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(
                        name="y",
                        type=TensorType(dtype=DataType.FLOAT32, shape=[-1, 3]),
                    )],
                    attributes=attrs)],
        tensor_entries=entries,
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


def _ohe_per_column_model(widths):
    """Two logical columns (2 + 3 categories) read from one [N, 2] input, one
    output per column with the given declared widths."""
    entries, attrs = _ohe_attrs(["a", "b", "x", "y", "z"], "ohe")
    entries[1].dense.type = TensorType(dtype=DataType.INT64, shape=[3])
    entries[1].dense.int64_data = [0, 2, 5]
    return _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="ohe", domain="omle.feature", op="OneHotEncoder",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name=f"y{j}", type=TensorType(
                                 dtype=DataType.FLOAT32, shape=[-1, w]))
                             for j, w in enumerate(widths)],
                    attributes=attrs)],
        tensor_entries=entries,
        outputs=[OutputSpec(name=f"y{j}") for j in range(len(widths))],
    )


def test_ohe_one_output_per_column_is_an_error():
    """Several logical columns give one output, their blocks side by side."""
    result = validate(_ohe_per_column_model([2, 3]))
    assert not result.is_valid
    assert any("has 1 output; the node declares 2" in e.message for e in result.errors)


def test_feature_operator_with_several_inputs_has_one_output():
    """Imputer over two columns: one output holds both; two outputs are refused."""
    def model(n_out):
        return _base_model(
            operator_imports=[NamespaceImport(namespace="omle.feature", version="0.3")],
            nodes=[Node(name="imp", domain="omle.feature", op="Imputer",
                        inputs=[NodeInput(name="x0"), NodeInput(name="x1")],
                        outputs=[NodeOutput(name=f"y{j}") for j in range(n_out)],
                        attributes=[_attr("fill_value", f64=0.0)])],
            outputs=[OutputSpec(name=f"y{j}") for j in range(n_out)],
        )
    assert validate(model(1)).is_valid, str(validate(model(1)))
    assert any("Imputer" in e.message and "declares 2" in e.message
               for e in validate(model(2)).errors)


def test_a_node_gives_every_required_output():
    """Rule 17.7: an Imputer's one output is required, so a node without it is
    refused; one with it is valid."""
    def model(n_out):
        return _base_model(
            operator_imports=[NamespaceImport(namespace="omle.feature", version="0.3")],
            nodes=[Node(name="imp", domain="omle.feature", op="Imputer",
                        inputs=[NodeInput(name="x0")],
                        outputs=[NodeOutput(name=f"y{j}") for j in range(n_out)],
                        attributes=[_attr("fill_value", f64=0.0)])],
            outputs=[OutputSpec(name=f"y{j}") for j in range(n_out)] or [OutputSpec(name="x0")],
        )
    assert validate(model(1)).is_valid, str(validate(model(1)))
    assert any("requires 1 output; the node declares 0" in e.message
               for e in validate(model(0)).errors)


def test_optional_outputs_set_the_output_count_range():
    """An output marked required: false may be left out: a regressor gives no
    probability, and an SVM gives probability or score, not both."""
    from omle.registry import load_operator_registry
    reg = load_operator_registry()
    for op in ("NeuralNetwork", "NaiveBayes", "KNN", "Clustering"):
        d = reg.get("omle.ml", op)
        assert (d.min_outputs, d.max_outputs) == (1, 2), op
    # A tree also gives its leaves (omle.ml 0.5), and a regressor no probability.
    for op in ("Tree", "TreeEnsemble"):
        d = reg.get("omle.ml", op)
        assert (d.min_outputs, d.max_outputs) == (1, 3), op
    # A classifier with probabilities or, without them, its decision values.
    for op in ("SVM", "Linear"):
        d = reg.get("omle.ml", op)
        assert (d.min_outputs, d.max_outputs) == (1, 3), op
    assert reg.get("omle.ml", "AnomalyDetection").min_outputs == 3


# ── Binarize operator ─────────────────────────────────────────────────────────

def test_binarize_missing_threshold():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="bin", domain="omle.feature", op="Binarizer",
                    inputs=[NodeInput(name="x0")],
                    outputs=[NodeOutput(name="y0")],
                    attributes=[])],
        outputs=[OutputSpec(name="y0")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("thresholds" in e.message for e in result.errors)


def test_binarize_with_threshold_passes():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="bin", domain="omle.feature", op="Binarizer",
                    inputs=[NodeInput(name="x0")],
                    outputs=[NodeOutput(name="y0")],
                    attributes=[_attr("thresholds", tensor=Tensor(
                        type=TensorType(dtype=DataType.FLOAT64, shape=[1]),
                        float64_data=[0.5],
                    ))])],
        outputs=[OutputSpec(name="y0")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


# ── Bucketize operator ────────────────────────────────────────────────────────

def test_bucketize_missing_boundaries():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="bkt", domain="omle.feature", op="Bucketizer",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("boundaries" in e.message for e in result.errors)


def test_bucketize_with_boundaries_passes():
    bnd_entry = TensorEntry(
        id="bkt_boundaries",
        dense=Tensor(
            name="bkt_boundaries",
            type=TensorType(dtype=DataType.FLOAT64, shape=[3]),
            float64_data=[1.0, 2.0, 3.0],
        ),
    )
    off_entry = TensorEntry(
        id="bkt_offsets",
        dense=Tensor(
            name="bkt_offsets",
            type=TensorType(dtype=DataType.INT64, shape=[2]),
            int64_data=[0, 3],
        ),
    )
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="bkt", domain="omle.feature", op="Bucketizer",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[
                        _attr("boundaries",      tensor_ref=TensorRef(id="bkt_boundaries")),
                        _attr("boundary_offsets", tensor_ref=TensorRef(id="bkt_offsets")),
                    ])],
        tensor_entries=[bnd_entry, off_entry],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


# ── LabelEncode operator ──────────────────────────────────────────────────────

def test_label_encode_missing_labels():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="le", domain="omle.feature", op="LabelEncoder",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("labels" in e.message for e in result.errors)


def test_label_encode_with_labels_passes():
    labels = ["cat", "dog", "fish"]
    labels_entry = TensorEntry(
        id="le_labels",
        dense=Tensor(
            name="le_labels",
            type=TensorType(dtype=DataType.STRING, shape=[len(labels)]),
            string_data=labels,
        ),
    )
    offsets_entry = TensorEntry(
        id="le_offsets",
        dense=Tensor(
            name="le_offsets",
            type=TensorType(dtype=DataType.INT64, shape=[2]),
            int64_data=[0, len(labels)],
        ),
    )
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="le", domain="omle.feature", op="LabelEncoder",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[
                        _attr("labels", tensor=TensorRef(id="le_labels")),
                        _attr("label_offsets", tensor=TensorRef(id="le_offsets")),
                    ])],
        tensor_entries=[labels_entry, offsets_entry],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


# ── NormDiscrete operator ─────────────────────────────────────────────────────

def test_norm_discrete_missing_value():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="nd", domain="omle.feature", op="NormDiscrete",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("value" in e.message for e in result.errors)


def test_norm_discrete_with_value_passes():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="nd", domain="omle.feature", op="NormDiscrete",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[_attr("value", s="cat")])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


# ── MapValues operator ────────────────────────────────────────────────────────

def test_map_values_missing_required_attrs():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="mv", domain="omle.feature", op="MapValues",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid


def test_map_values_with_required_attrs_passes():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="mv", domain="omle.feature", op="MapValues",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[
                        _attr("keys", tensor=TensorRef(id="keys")),
                        _attr("values", tensor=TensorRef(id="vals")),
                        _attr("output_dtype", s="FLOAT32"),
                    ])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


# ── OrdinalEncoder with encoded_values ───────────────────────────────────────

def test_ordinal_encoder_with_encoded_values_passes():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="oe", domain="omle.feature", op="OrdinalEncoder",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[
                        _attr("categories",       tensor=TensorRef(id="cats")),
                        _attr("category_offsets", tensor=TensorRef(id="offs")),
                        _attr("encoded_values",   tensor=TensorRef(id="vals")),
                        _attr("default_values",   tensor=TensorRef(id="unk")),
                    ])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


def test_ordinal_encoder_without_encoded_values_passes():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="oe", domain="omle.feature", op="OrdinalEncoder",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[
                        _attr("categories",       tensor=TensorRef(id="cats")),
                        _attr("category_offsets", tensor=TensorRef(id="offs")),
                    ])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


# ── TargetEncoder required attributes ─────────────────────────────────────────

def test_target_encoder_with_required_attrs_passes():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="te", domain="omle.feature", op="TargetEncoder",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[
                        _attr("categories",       tensor=TensorRef(id="cats")),
                        _attr("category_offsets", tensor=TensorRef(id="offs")),
                        _attr("encoded_values",   tensor=TensorRef(id="enc")),
                        _attr("default_values",   tensor=TensorRef(id="def")),
                        _attr("target_kind",      s="regression"),
                    ])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


def test_target_encoder_missing_required_attrs_fails():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.feature", version="0.2")],
        nodes=[Node(name="te", domain="omle.feature", op="TargetEncoder",
                    inputs=[NodeInput(name="X")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[])],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid


# ── Function reference validation ─────────────────────────────────────────────

def _expr_node(fn_name: str, n_args: int) -> Node:
    """Node with a Derive operator whose expr attribute calls fn_name with n_args columns."""
    args = [Expression.from_ref(f"c{i}") for i in range(n_args)]
    return Node(
        name="derive",
        domain="omle.core",
        op="Derive",
        inputs=[NodeInput(name="X")],
        outputs=[NodeOutput(name="y")],
        attributes=[_attr("expr", expr=Expression(
            apply=Apply(function=fn_name, arguments=args)
        ))],
    )


def test_unknown_function_with_import():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        function_imports=[NamespaceImport(namespace="omle.functions", version="0.2")],
        nodes=[_expr_node("totally_unknown_fn", 1)],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("totally_unknown_fn" in e.message for e in result.errors)


def test_known_function_correct_args():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        function_imports=[NamespaceImport(namespace="omle.functions", version="0.2")],
        nodes=[_expr_node("log", 1)],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


def test_function_too_few_args():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        function_imports=[NamespaceImport(namespace="omle.functions", version="0.2")],
        nodes=[_expr_node("add", 1)],   # add requires 2 args
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("add" in e.message and "2" in e.message for e in result.errors)


def test_function_too_many_args():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        function_imports=[NamespaceImport(namespace="omle.functions", version="0.2")],
        nodes=[_expr_node("log", 3)],   # log requires exactly 1 arg
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("log" in e.message and "1" in e.message for e in result.errors)


def test_variadic_function_many_args():
    """coalesce is variadic — any count >= 1 should be valid."""
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        function_imports=[NamespaceImport(namespace="omle.functions", version="0.2")],
        nodes=[_expr_node("coalesce", 5)],
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


def _no_imports(*nodes, functions=()):
    return _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        nodes=list(nodes), functions=list(functions), outputs=[OutputSpec(name="y")],
    )


def test_a_function_call_needs_its_namespace_imported():
    """Rule 2.2: a model calling omle.functions declares it in function_imports.
    A qualified name used to resolve without the import, and a model with no
    imports went unchecked: the Spark converter wrote such models."""
    errors = validate(_no_imports(_expr_node("omle.functions.add", 2))).errors
    assert any("'omle.functions'" in e.message and "function_imports" in e.message
               for e in errors), errors
    # Unqualified, a name resolves only in an imported namespace.
    assert not validate(_no_imports(_expr_node("add", 2))).is_valid
    assert not validate(_no_imports(_expr_node("my_custom_func", 2))).is_valid
    imported = _no_imports(_expr_node("omle.functions.add", 2))
    imported.function_imports = [NamespaceImport(namespace="omle.functions", version="0.2")]
    assert validate(imported).is_valid, str(validate(imported))


def test_own_and_vendor_functions_need_no_import():
    """A function the model defines needs no import; a vendor namespace the
    registry does not know is not checked, as for operators."""
    own = DefineFunction(name="my_fn", parameters=[
        FunctionParameter(name="x", data_type=DataType.FLOAT64)],
        body=Expression.from_ref("x"))
    assert validate(_no_imports(_expr_node("my_fn", 1), functions=[own])).is_valid
    assert validate(_no_imports(_expr_node("acme.functions.score", 2))).is_valid


def test_function_imports_are_checked_inside_composites():
    """A Derive inside a composite is checked like one at the top level."""
    from omle import CompositeNode, NameAlias
    inner = _expr_node("omle.functions.add", 2)
    outer = Node(name="block", domain="omle.core", op="Composite",
                 inputs=[NodeInput(name="X")], outputs=[NodeOutput(name="y")],
                 composite=CompositeNode(input_aliases=[NameAlias(from_name="X", to_name="X")],
                                         nodes=[inner],
                                         output_aliases=[NameAlias(from_name="y", to_name="y")]))
    errors = validate(_no_imports(outer)).errors
    assert any("composite" in e.path and "function_imports" in e.message for e in errors), errors


def test_operators_are_checked_inside_composites():
    """A node inside a composite is checked against the registry like one at
    the top level: its operator must exist, with the attributes it requires."""
    from omle import CompositeNode, NameAlias

    def block(*inner):
        return Node(name="block", domain="omle.core", op="Composite",
                    inputs=[NodeInput(name="X")], outputs=[NodeOutput(name="y")],
                    composite=CompositeNode(
                        input_aliases=[NameAlias(from_name="X", to_name="X")],
                        nodes=list(inner),
                        output_aliases=[NameAlias(from_name="y", to_name="y")]))

    def errors(outer):
        return validate(_base_model(
            operator_imports=[NamespaceImport(namespace="omle.core", version="0.3")],
            function_imports=[NamespaceImport(namespace="omle.functions", version="0.2")],
            nodes=[outer], outputs=[OutputSpec(name="y")])).errors

    unknown = Node(name="n", domain="omle.core", op="Nope",
                   inputs=[NodeInput(name="X")], outputs=[NodeOutput(name="y")])
    assert [(e.path, e.message) for e in errors(block(unknown))] == [
        ("nodes[0].composite.nodes[0].op", "Unknown operator 'Nope' in namespace 'omle.core'")]

    no_expr = Node(name="d", domain="omle.core", op="Derive",
                   inputs=[NodeInput(name="X")], outputs=[NodeOutput(name="y")])
    assert any(e.path.startswith("nodes[0].composite.nodes[0]") and "'expr'" in e.message
               for e in errors(block(no_expr))), errors(block(no_expr))
    assert errors(block(_expr_node("omle.functions.add", 2))) == []


# ── map_values pairs check ────────────────────────────────────────────────────

def _map_values_node(n_pair_elements: int) -> Node:
    """Node whose expr calls map_values with x + n_pair_elements extra args."""
    args = [Expression.from_ref("x")] + [
        Expression.from_literal(Scalar.int(i)) for i in range(n_pair_elements)
    ]
    return Node(
        name="derive",
        domain="omle.core",
        op="Derive",
        inputs=[NodeInput(name="X")],
        outputs=[NodeOutput(name="y")],
        attributes=[_attr("expr", expr=Expression(
            apply=Apply(function="map_values", arguments=args)
        ))],
    )


def test_map_values_needs_a_pair():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        function_imports=[NamespaceImport(namespace="omle.functions", version="0.2")],
        nodes=[_map_values_node(1)],   # x and a default, no pair
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("map_values" in e.message and "pair" in e.message for e in result.errors)


def test_map_values_pairs_then_a_default():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        function_imports=[NamespaceImport(namespace="omle.functions", version="0.2")],
        nodes=[_map_values_node(3)],   # x, one pair, a default
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


def test_map_values_even_pairs():
    model = _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        function_imports=[NamespaceImport(namespace="omle.functions", version="0.2")],
        nodes=[_map_values_node(4)],   # x + 4 pair elements = even
        outputs=[OutputSpec(name="y")],
    )
    result = validate(model)
    assert result.is_valid, str(result)


# ── Function body validation ──────────────────────────────────────────────────

def test_function_body_unknown_call():
    model = _base_model(
        function_imports=[NamespaceImport(namespace="omle.functions", version="0.2")],
        functions=[
            DefineFunction(
                name="my_fn",
                parameters=[FunctionParameter(name="x", data_type=DataType.FLOAT64)],
                body=Expression(apply=Apply(
                    function="unknown_builtin",
                    arguments=[Expression.from_ref("x")],
                )),
            )
        ],
    )
    result = validate(model)
    assert not result.is_valid
    assert any("unknown_builtin" in e.message for e in result.errors)


def test_function_body_valid_call():
    model = _base_model(
        function_imports=[NamespaceImport(namespace="omle.functions", version="0.2")],
        functions=[
            DefineFunction(
                name="my_log",
                parameters=[FunctionParameter(name="x", data_type=DataType.FLOAT64)],
                body=Expression(apply=Apply(
                    function="log",
                    arguments=[Expression.from_ref("x")],
                )),
            )
        ],
    )
    result = validate(model)
    assert result.is_valid, str(result)


# ── Cast: one output per input (omle.core 0.4) ───────────────────────────────

def _cast_model(n_in: int, n_out: int):
    from omle import DataType, TensorType
    return OMLEModel(
        metadata=ModelMetadata(format_version="0.8.0", name="test"),
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.4")],
        inputs=[InputSpec(name=f"x{k}", type=TensorType(dtype=DataType.FLOAT32, shape=[-1]))
                for k in range(n_in)],
        nodes=[Node(name="cast", domain="omle.core", op="Cast",
                    inputs=[NodeInput(name=f"x{k}") for k in range(n_in)],
                    outputs=[NodeOutput(name=f"y{k}") for k in range(n_out)],
                    attributes=[_attr("output_dtype", s="FLOAT64")])],
        outputs=[OutputSpec(name=f"y{k}") for k in range(n_out)],
    )


def test_cast_has_one_output_per_input():
    for n in (1, 3):
        assert validate(_cast_model(n, n)).errors == []
    for n_in, n_out in ((3, 2), (1, 2)):
        errors = validate(_cast_model(n_in, n_out)).errors
        assert any("Cast: one output per input" in e.message for e in errors), errors


# ── Literal arguments and regular expressions (rules 12.8, 12.9) ──────────────

def _call_model(fn_name: str, *args, version="0.3"):
    """A Derive calling fn_name on column c0 and the given arguments."""
    node = Node(name="derive", domain="omle.core", op="Derive",
                inputs=[NodeInput(name="X")], outputs=[NodeOutput(name="y")],
                attributes=[_attr("expr", expr=Expression(apply=Apply(
                    function=fn_name, arguments=[Expression.from_ref("c0"), *args])))])
    return _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        function_imports=[NamespaceImport(namespace="omle.functions", version=version)],
        nodes=[node], outputs=[OutputSpec(name="y")])


def _lit(v):
    from omle.ir.types import Scalar
    return Expression.from_literal(Scalar.string(v) if isinstance(v, str) else Scalar.int(v))


@pytest.mark.parametrize("fn, args", [
    ("regex_matches", [r"^\d+$"]), ("regex_replace", [r"(\w+)@", "$1 at "]),
    ("regex_extract", [r"(a)(b)?", 2]), ("regex_split_part", [r",\s*", 1]),
    ("like", ["a%b_"]), ("ltrim", []), ("rtrim", []), ("lpad", [5, "*"]), ("rpad", [5, "*"]),
    ("find", ["x", 0]), ("starts_with", ["x"]), ("ends_with", ["x"]), ("contains", ["x"]),
    ("translate", ["abc", "xy"]), ("initcap", []),
])
def test_the_string_functions_validate(fn, args):
    result = validate(_call_model(fn, *[_lit(a) for a in args]))
    assert result.is_valid, str(result)


def test_a_pattern_must_be_a_literal():
    result = validate(_call_model("regex_matches", Expression.from_ref("c1")))
    assert any("12.8" in e.message and "pattern" in e.message for e in result.errors), str(result)


@pytest.mark.parametrize("pattern, why", [
    (r"(a)\1", "backreference"), (r"(?=a)", "lookahead"), (r"\p{L}", "\\p"),
    ("[a", "not closed"), ("a**", "repetition of a repetition")])
def test_a_pattern_outside_the_dialect_is_an_error(pattern, why):
    result = validate(_call_model("regex_replace", _lit(pattern), _lit("")))
    assert any("12.9" in e.message and why in e.message for e in result.errors), str(result)


def test_regex_extract_group_beyond_the_patterns_groups():
    result = validate(_call_model("regex_extract", _lit(r"(a)(b)"), _lit(3)))
    assert any("group 3" in e.message for e in result.errors), str(result)


def test_a_0_3_function_needs_the_0_3_namespace():
    result = validate(_call_model("regex_matches", _lit("a"), version="0.2"))
    assert not result.is_valid


# ── Dates and times (rules 12.10, 12.11) ─────────────────────────────────────

@pytest.mark.parametrize("fn, args", [
    ("year", []), ("year", ["UTC"]), ("month", ["+05:30"]), ("day_of_week", ["-08:00"]),
    ("week_of_year", []), ("hour", ["+18:00"]), ("date_add", [3]), ("add_months", [-1]),
    ("date_diff", [0]), ("months_between", [0]), ("months_between", [0, "UTC"]),
    ("last_day", []), ("date_trunc", ["week"]), ("date_trunc", ["hour", "+01:00"]),
    ("make_date", [1, 2]), ("parse_date", []), ("parse_date", ["yyyy-MM-dd"]),
    ("parse_date", [""]), ("parse_timestamp", ["dd/MM/yy HH:mm:ss.SSS XXX", "+02:00"]),
    ("parse_timestamp", ["yyyy-MM-dd'T'HH:mm 'o''clock'"]), ("to_date", ["UTC"]),
    ("to_timestamp", []), ("unix_seconds", []), ("from_unix_seconds", []),
    ("substring", [1]), ("substring", [1, 2]),
])
def test_the_date_functions_validate(fn, args):
    result = validate(_call_model(fn, *[_lit(a) for a in args]))
    assert result.is_valid, str(result)


@pytest.mark.parametrize("fn, args, why", [
    ("year", ["America/Los_Angeles"], "zone"), ("year", ["+19:00"], "at most 18:00"),
    ("hour", ["+5:00"], "zone"), ("hour", ["+05:60"], "at most"), ("to_date", ["utc"], "zone"),
    ("parse_date", ["yyyy-MM-dd E"], "letter 'E'"), ("parse_date", ["yyy"], "'yyy'"),
    ("parse_date", ["MMM d"], "'MMM'"), ("parse_date", ["'open"], "not closed"),
    ("parse_timestamp", ["SSSSSSSSSS"], "'SSSSSSSSSS'"), ("date_trunc", ["decade"], "unit"),
])
def test_a_date_argument_outside_the_spec(fn, args, why):
    result = validate(_call_model(fn, *[_lit(a) for a in args]))
    assert any("12.10" in e.message and why in e.message for e in result.errors), str(result)


def test_a_zone_must_be_a_literal():
    result = validate(_call_model("year", Expression.from_ref("c1")))
    assert any("12.8" in e.message and "zone" in e.message for e in result.errors), str(result)


def test_a_required_argument_cannot_be_left_out():
    result = validate(_call_model("date_add"))
    assert any("at least 2" in e.message for e in result.errors), str(result)
    result = validate(_call_model("year", _lit("UTC"), _lit("UTC")))
    assert any("at most 2" in e.message for e in result.errors), str(result)


def test_pattern_tokens():
    from omle._datetime import pattern_tokens, zone_offset_minutes
    assert pattern_tokens("dd/MM/yyyy'T'HH 'o''clock' ''") == [
        ("d", 2), ("text", "/"), ("M", 2), ("text", "/"), ("y", 4), ("text", "T"), ("H", 2),
        ("text", " "), ("text", "o'clock"), ("text", " "), ("text", "'")]
    assert [zone_offset_minutes(z) for z in ("UTC", "+05:30", "-08:00", "+18:00")] == \
        [0, 330, -480, 1080]


# ── Row errors (rule 17.8, error_if) ─────────────────────────────────────────

def _encoder_model(version, **policy):
    from omle.ir.types import Scalar  # noqa: F401 - the attributes are strings
    attrs = [_attr("categories", strings=["a", "b"]), _attr("category_offsets", ints=[0, 2])]
    attrs += [_attr(k, s=v) for k, v in policy.items()]
    node = Node(name="enc", domain="omle.feature", op="OrdinalEncoder",
                inputs=[NodeInput(name="X")], outputs=[NodeOutput(name="y")], attributes=attrs)
    return _base_model(operator_imports=[NamespaceImport(namespace="omle.feature", version=version)],
                       nodes=[node], outputs=[OutputSpec(name="y")])


def test_on_unknown_needs_omle_feature_0_5():
    assert validate(_encoder_model("0.5", on_unknown="error", on_missing="error")).is_valid
    result = validate(_encoder_model("0.4", on_unknown="error"))
    assert any("17.8" in e.message for e in result.errors), str(result)
    assert validate(_encoder_model("0.4")).is_valid


def test_on_unknown_takes_default_or_error():
    result = validate(_encoder_model("0.5", on_unknown="ignore"))
    assert any("on_unknown" in e.message for e in result.errors), str(result)


def _error_if_model(message):
    from omle.ir.types import Scalar
    cond = Expression(apply=Apply(function="omle.functions.is_missing",
                                  arguments=[Expression.from_ref("X")]))
    expr = Expression(apply=Apply(function="omle.functions.error_if", arguments=[
        cond, message, Expression.from_literal(Scalar.float(1.0))]))
    node = Node(name="derive", domain="omle.core", op="Derive",
                inputs=[NodeInput(name="X")], outputs=[NodeOutput(name="y")],
                attributes=[_attr("expr", expr=expr)])
    return _base_model(
        operator_imports=[NamespaceImport(namespace="omle.core", version="0.2")],
        function_imports=[NamespaceImport(namespace="omle.functions", version="0.3")],
        nodes=[node], outputs=[OutputSpec(name="y")])


def test_error_if_validates_and_its_message_is_a_literal():
    assert validate(_error_if_model(_lit("a missing value"))).is_valid
    result = validate(_error_if_model(Expression.from_ref("X")))
    assert any("12.8" in e.message for e in result.errors), str(result)


def test_a_qualified_name_gets_the_signature_checks():
    """omle.functions.x was resolved, then left unchecked: its argument count,
    literal arguments and version (converters always qualify)."""
    result = validate(_call_model("omle.functions.date_add"))
    assert any("at least 2" in e.message for e in result.errors), str(result)
    result = validate(_call_model("omle.functions.regex_matches", Expression.from_ref("c1")))
    assert any("12.8" in e.message for e in result.errors), str(result)
    result = validate(_call_model("omle.functions.year", version="0.2"))
    assert any("18.1" in e.message for e in result.errors), str(result)


@pytest.mark.parametrize("fn, args, ok", [
    ("omle.functions.format_date", ["yyyy-MM-dd'T'HH:mm:ss.SSSXXX"], True),
    ("omle.functions.format_date", ["yyyy-MM-dd", "+05:30"], True),
    ("omle.functions.format_date", [""], False),
    ("omle.functions.format_date", ["MMM"], False),
    ("omle.functions.number_to_string", ["java_double"], True),
    ("omle.functions.number_to_string", ["java_float"], True),
    ("omle.functions.number_to_string", ["python"], False),
])
def test_format_date_and_number_to_string(fn, args, ok):
    result = validate(_call_model(fn, *[_lit(a) for a in args]))
    assert result.is_valid == ok, str(result)
    if not ok:
        assert any("12.10" in e.message for e in result.errors)
