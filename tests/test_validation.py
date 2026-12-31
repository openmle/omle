"""Tests for the ModelValidator."""

import pytest

from omle import (
    DataType,
    DefineFunction,
    Expression,
    Feature,
    FunctionParameter,
    InputSpec,
    MeasureLevel,
    ModelMetadata,
    NameRange,
    Node,
    NodeInput,
    NodeOutput,
    OMLEModel,
    OutputRole,
    OutputSpec,
    Scalar,
    Target,
    TensorRef,
    TensorType,
    assert_valid,
    validate,
)


def _minimal_valid_model() -> OMLEModel:
    return OMLEModel(
        metadata=ModelMetadata(format_version="0.7.0", name="test"),
        inputs=[InputSpec(name="X")],
        outputs=[OutputSpec(name="X", role=OutputRole.PREDICTION)],
    )


# ── metadata ──────────────────────────────────────────────────────────────────

def test_valid_minimal_model():
    result = validate(_minimal_valid_model())
    assert result.is_valid, str(result)


def test_missing_format_version():
    model = _minimal_valid_model()
    model.metadata.format_version = ""
    result = validate(model)
    assert not result.is_valid
    assert any("format_version" in e.path for e in result.errors)


# ── inputs ────────────────────────────────────────────────────────────────────

def test_duplicate_input_names():
    model = _minimal_valid_model()
    model.inputs = [InputSpec(name="X"), InputSpec(name="X")]
    result = validate(model)
    assert not result.is_valid
    assert any("Duplicate input" in e.message for e in result.errors)


def test_empty_input_name():
    model = _minimal_valid_model()
    model.inputs = [InputSpec(name="")]
    result = validate(model)
    assert not result.is_valid


# ── outputs ───────────────────────────────────────────────────────────────────

def test_output_resolves_to_input():
    model = _minimal_valid_model()
    result = validate(model)
    assert result.is_valid


def test_output_does_not_resolve():
    model = _minimal_valid_model()
    model.outputs = [OutputSpec(name="nonexistent")]
    result = validate(model)
    assert not result.is_valid
    assert any("does not resolve" in e.message for e in result.errors)


def test_output_resolves_to_node_output():
    model = _minimal_valid_model()
    model.nodes = [
        Node(
            name="n1",
            outputs=[NodeOutput(name="prediction")],
            inputs=[NodeInput(name="X")],
        )
    ]
    model.outputs = [OutputSpec(name="prediction")]
    result = validate(model)
    assert result.is_valid


# ── name ranges ───────────────────────────────────────────────────────────────

def _matrix_input(*features, width=100):
    return InputSpec(name="X", type=TensorType(dtype=DataType.FLOAT64, shape=[-1, width]),
                     features=list(features))


def test_name_range_negative_start():
    model = _minimal_valid_model()
    model.inputs = [_matrix_input(Feature(range=NameRange(prefix="f", start=-1, end=10)))]
    result = validate(model)
    assert not result.is_valid
    assert any("start" in e.message for e in result.errors)


def test_name_range_end_less_than_start():
    model = _minimal_valid_model()
    model.inputs = [_matrix_input(Feature(range=NameRange(prefix="f", start=5, end=3)))]
    result = validate(model)
    assert not result.is_valid
    assert any("end" in e.message for e in result.errors)


# ── features ──────────────────────────────────────────────────────────────────

def test_duplicate_feature_names():
    model = _minimal_valid_model()
    model.inputs = [_matrix_input(Feature(name="age", index=0), Feature(name="age", index=1))]
    result = validate(model)
    assert not result.is_valid
    assert any("Duplicate feature" in e.message for e in result.errors)


def test_feature_index_outside_the_input():
    model = _minimal_valid_model()
    model.inputs = [_matrix_input(Feature(range=NameRange(prefix="f", start=0, end=3), index=2),
                                  width=4)]
    result = validate(model)
    assert not result.is_valid
    assert any("fall outside" in e.message for e in result.errors)


def test_matrix_features_name_its_columns():
    spec = _matrix_input(Feature(name="a", index=0),
                         Feature(range=NameRange(prefix="f", start=0, end=2), index=1), width=3)
    model = _minimal_valid_model()
    model.inputs = [spec]
    assert validate(model).is_valid, str(validate(model))
    assert spec.column_names() == ["a", "f0", "f1"]


def test_column_input_feature_is_unnamed():
    """A FLOAT64 column read as FLOAT32: the feature only adds properties."""
    model = _minimal_valid_model()
    col = TensorType(dtype=DataType.FLOAT64, shape=[-1])
    model.inputs = [InputSpec(name="X", type=col, features=[Feature(
        measure_level=MeasureLevel.CONTINUOUS)])]
    assert validate(model).is_valid, str(validate(model))


@pytest.mark.parametrize("feature", [Feature(name="X"), Feature(name="age"),
                                     Feature(range=NameRange(prefix="f", start=0, end=1))])
def test_column_input_feature_sets_no_name(feature):
    model = _minimal_valid_model()
    col = TensorType(dtype=DataType.FLOAT64, shape=[-1])
    model.inputs = [InputSpec(name="X", type=col, features=[feature])]
    assert any("sets no name or range" in e.message for e in validate(model).errors)
    model.inputs = [InputSpec(name="X", type=col, features=[Feature(), Feature()])]
    assert any("at most one feature" in e.message for e in validate(model).errors)


def test_duplicate_target_names():
    model = _minimal_valid_model()
    model.targets = [Target(name="y"), Target(name="y")]
    assert any("Duplicate target" in e.message for e in validate(model).errors)


# ── nodes ─────────────────────────────────────────────────────────────────────

def test_duplicate_node_names():
    model = _minimal_valid_model()
    model.nodes = [
        Node(name="n1", inputs=[NodeInput(name="X")],
             outputs=[NodeOutput(name="out1")]),
        Node(name="n1", inputs=[NodeInput(name="X")],
             outputs=[NodeOutput(name="out2")]),
    ]
    result = validate(model)
    assert not result.is_valid
    assert any("Duplicate node" in e.message for e in result.errors)


def test_empty_node_name():
    model = _minimal_valid_model()
    model.nodes = [Node(name="", outputs=[NodeOutput(name="out")])]
    result = validate(model)
    assert not result.is_valid


def test_duplicate_node_output_names():
    model = _minimal_valid_model()
    model.nodes = [
        Node(
            name="n1",
            inputs=[NodeInput(name="X")],
            outputs=[NodeOutput(name="dup"), NodeOutput(name="dup")],
        )
    ]
    result = validate(model)
    assert not result.is_valid
    assert any("Duplicate NodeOutput" in e.message for e in result.errors)


def test_dag_cycle_detection():
    """Two nodes that depend on each other form a cycle."""
    model = _minimal_valid_model()
    model.nodes = [
        Node(name="a", inputs=[NodeInput(name="b_out")],
             outputs=[NodeOutput(name="a_out")]),
        Node(name="b", inputs=[NodeInput(name="a_out")],
             outputs=[NodeOutput(name="b_out")]),
    ]
    result = validate(model)
    assert not result.is_valid
    assert any("cycle" in e.message.lower() for e in result.errors)


# ── constants ─────────────────────────────────────────────────────────────────

def test_duplicate_constant_names():
    from omle import Tensor, TensorEntry
    model = _minimal_valid_model()
    model.tensor_entries = [
        TensorEntry(id="w", dense=Tensor(name="w", float32_data=[1.0])),
        TensorEntry(id="w", dense=Tensor(name="w", float32_data=[2.0])),
    ]
    result = validate(model)
    assert not result.is_valid
    assert any("Duplicate constant" in e.message for e in result.errors)


# ── functions ─────────────────────────────────────────────────────────────────

def test_duplicate_function_names():
    model = _minimal_valid_model()
    model.functions = [
        DefineFunction(name="double", body=Expression.from_ref("x")),
        DefineFunction(name="double", body=Expression.from_ref("x")),
    ]
    result = validate(model)
    assert not result.is_valid
    assert any("Duplicate function" in e.message for e in result.errors)


def test_function_self_recursion():
    model = _minimal_valid_model()
    # f(x) = f(x) — direct self-recursion
    model.functions = [
        DefineFunction(
            name="f",
            parameters=[FunctionParameter(name="x", data_type=DataType.FLOAT64)],
            body=Expression.from_apply("f", Expression.from_ref("x")),
        )
    ]
    result = validate(model)
    assert not result.is_valid
    assert any("recursive" in e.message.lower() for e in result.errors)


def test_duplicate_function_parameters():
    model = _minimal_valid_model()
    model.functions = [
        DefineFunction(
            name="f",
            parameters=[
                FunctionParameter(name="x"),
                FunctionParameter(name="x"),
            ],
            body=Expression.from_ref("x"),
        )
    ]
    result = validate(model)
    assert not result.is_valid
    assert any("Duplicate parameter" in e.message for e in result.errors)


# ── assert_valid ──────────────────────────────────────────────────────────────

def test_assert_valid_passes():
    assert_valid(_minimal_valid_model())


def test_assert_valid_raises():
    model = _minimal_valid_model()
    model.outputs = [OutputSpec(name="does_not_exist")]
    with pytest.raises(ValueError, match="Validation failed"):
        assert_valid(model)


# ── verification ──────────────────────────────────────────────────────────────

def _model_with_tensor_entry(tensor_name: str, entry_id: str):
    from omle import Tensor, TensorEntry
    model = _minimal_valid_model()
    model.inputs  = [InputSpec(name="X")]
    model.outputs = [OutputSpec(name="X", role=OutputRole.PREDICTION)]
    model.tensor_entries = [
        TensorEntry(id=entry_id, dense=Tensor(name=tensor_name, float32_data=[1.0, 2.0]))
    ]
    return model


def test_verification_valid():
    from omle.ir.verification import (
        ModelVerification,
        NumericTolerance,
        VerificationCase,
    )
    model = _model_with_tensor_entry("X", "inp0")
    model.verification = ModelVerification(
        cases=[VerificationCase(
            inputs=[TensorRef(id="inp0")],
            expected_outputs=[TensorRef(id="inp0")],
        )],
        tolerance=NumericTolerance(atol=1e-5, rtol=1e-4),
    )
    result = validate(model)
    assert result.is_valid, str(result)


def test_verification_bad_tensor_ref():
    from omle.ir.verification import ModelVerification, VerificationCase
    model = _model_with_tensor_entry("X", "inp0")
    model.verification = ModelVerification(
        cases=[VerificationCase(inputs=[TensorRef(id="missing")])]
    )
    result = validate(model)
    assert not result.is_valid
    assert any("does not match any tensor_entry" in e.message for e in result.errors)


def test_verification_inner_name_mismatch():
    from omle.ir.verification import ModelVerification, VerificationCase
    model = _model_with_tensor_entry("wrong_name", "inp0")
    model.verification = ModelVerification(
        cases=[VerificationCase(inputs=[TensorRef(id="inp0")])]
    )
    result = validate(model)
    assert not result.is_valid
    assert any("inner name" in e.message for e in result.errors)


def test_verification_negative_tolerance():
    from omle.ir.verification import ModelVerification, NumericTolerance
    model = _minimal_valid_model()
    model.verification = ModelVerification(
        tolerance=NumericTolerance(atol=-0.1)
    )
    result = validate(model)
    assert not result.is_valid
    assert any("atol" in e.message for e in result.errors)


def test_verification_scalar_tolerance():
    """Tolerances arriving as Scalar messages (as converters emit them) validate."""
    from omle.ir.verification import ModelVerification, NumericTolerance
    model = _minimal_valid_model()
    model.verification = ModelVerification(
        tolerance=NumericTolerance(atol=Scalar.float(1e-4), rtol=Scalar.float(1e-4))
    )
    assert validate(model).is_valid


def test_verification_negative_scalar_tolerance():
    from omle.ir.verification import ModelVerification, NumericTolerance
    model = _minimal_valid_model()
    model.verification = ModelVerification(tolerance=NumericTolerance(atol=Scalar.float(-0.1)))
    result = validate(model)
    assert not result.is_valid
    assert any("atol" in e.message for e in result.errors)


def test_verification_non_numeric_tolerance():
    from omle.ir.verification import ModelVerification, NumericTolerance
    model = _minimal_valid_model()
    model.verification = ModelVerification(tolerance=NumericTolerance(atol=Scalar.string("tight")))
    result = validate(model)
    assert not result.is_valid
    assert any("atol" in e.message for e in result.errors)


# ── warmup ────────────────────────────────────────────────────────────────────

def test_warmup_valid():
    from omle.ir.verification import RuntimeWarmup, WarmupCase
    model = _model_with_tensor_entry("X", "inp0")
    model.warmup = RuntimeWarmup(
        cases=[WarmupCase(inputs=[TensorRef(id="inp0")], repeat=3)]
    )
    result = validate(model)
    assert result.is_valid, str(result)


def test_warmup_negative_repeat():
    from omle.ir.verification import RuntimeWarmup, WarmupCase
    model = _minimal_valid_model()
    model.warmup = RuntimeWarmup(cases=[WarmupCase(repeat=-1)])
    result = validate(model)
    assert not result.is_valid
    assert any("repeat" in e.message for e in result.errors)


def test_warmup_bad_tensor_ref():
    from omle.ir.verification import RuntimeWarmup, WarmupCase
    model = _minimal_valid_model()
    model.warmup = RuntimeWarmup(
        cases=[WarmupCase(inputs=[TensorRef(id="no_such_entry")])]
    )
    result = validate(model)
    assert not result.is_valid
    assert any("does not match any tensor_entry" in e.message for e in result.errors)


# ── sample_inputs ─────────────────────────────────────────────────────────────

def test_sample_inputs_valid():
    from omle.ir.verification import SampleInputCase, SampleInputSet
    model = _model_with_tensor_entry("X", "inp0")
    model.sample_inputs = SampleInputSet(
        cases=[SampleInputCase(inputs=[TensorRef(id="inp0")], description="example")]
    )
    result = validate(model)
    assert result.is_valid, str(result)


def test_sample_inputs_bad_tensor_ref():
    from omle.ir.verification import SampleInputCase, SampleInputSet
    model = _minimal_valid_model()
    model.sample_inputs = SampleInputSet(
        cases=[SampleInputCase(inputs=[TensorRef(id="ghost")])]
    )
    result = validate(model)
    assert not result.is_valid
    assert any("does not match any tensor_entry" in e.message for e in result.errors)


# ── tree structure: every walk from the root ends at a leaf (16.1.4 - 16.1.6) ──

def _tree_model(default_child, children_index=(1, 2), kinds=None, ensemble=False):
    from omle import Tree, TreeEnsemble, TreeNodeKind
    kinds = kinds or [TreeNodeKind.BRANCH, TreeNodeKind.LEAF, TreeNodeKind.LEAF]
    n = len(kinds)
    tree = Tree(num_nodes=n, node_kind=kinds, split_feature=[0] * n,
                children_index=list(children_index),
                children_offset=[0] + [len(children_index)] * (n - 1),
                children_count=[len(children_index)] + [0] * (n - 1),
                default_child=list(default_child))
    node = Node(name="t", domain="omle.ml", op="TreeEnsemble" if ensemble else "Tree",
                inputs=[NodeInput(name="X")], outputs=[NodeOutput(name="y")])
    if ensemble:
        node.tree_ensemble = TreeEnsemble(trees=[tree])
    else:
        node.tree = tree
    return OMLEModel(metadata=ModelMetadata(format_version="0.7.0", name="test"),
                     inputs=[InputSpec(name="X")],
                     outputs=[OutputSpec(name="y", role=OutputRole.PREDICTION)],
                     nodes=[node])


def _walk_errors(model):
    return [e.message for e in validate(model, use_registry=False).errors if "rule 16.1" in e.message]


@pytest.mark.parametrize("ensemble", [False, True])
def test_tree_default_child_down_the_tree_is_valid(ensemble):
    assert _walk_errors(_tree_model([2, -1, -1], ensemble=ensemble)) == []


@pytest.mark.parametrize("ensemble", [False, True])
def test_tree_default_child_back_to_the_root_never_ends(ensemble):
    """What a Spark converter once produced: a missing value at node 0 went
    back to node 0, and the runtime looped forever."""
    errors = _walk_errors(_tree_model([0, -1, -1], ensemble=ensemble))
    assert len(errors) == 1 and "never end" in errors[0] and "16.1.5" in errors[0]


def test_tree_default_child_back_to_an_ancestor_never_ends():
    from omle import TreeNodeKind
    branch, leaf = TreeNodeKind.BRANCH, TreeNodeKind.LEAF
    # 0 -> (1, 2); 1 -> (3, 4) with default_child 0
    from omle import Tree
    model = _tree_model([2, 0, -1, -1, -1], kinds=[branch, branch, leaf, leaf, leaf])
    t = model.nodes[0].tree
    model.nodes[0].tree = Tree(num_nodes=5, node_kind=t.node_kind, split_feature=[0] * 5,
                               children_index=[1, 2, 3, 4], children_offset=[0, 2, 4, 4, 4],
                               children_count=[2, 2, 0, 0, 0], default_child=[2, 0, -1, -1, -1])
    errors = _walk_errors(model)
    assert len(errors) == 1 and "node 1: default_child 0" in errors[0]


def test_tree_indices_out_of_range():
    errors = _walk_errors(_tree_model([7, -1, -1], children_index=(1, 5)))
    assert any("child 5 is outside" in e and "16.1.4" in e for e in errors)
    assert any("default_child 7 is outside" in e and "16.1.6" in e for e in errors)


def test_tree_branch_with_nowhere_to_go():
    from omle import Tree, TreeNodeKind
    model = _tree_model([2, -1, -1])
    model.nodes[0].tree = Tree(num_nodes=1, node_kind=[TreeNodeKind.BRANCH], split_feature=[0],
                               children_offset=[0], children_count=[0])
    errors = _walk_errors(model)
    assert len(errors) == 1 and "no children and no default_child" in errors[0]


# ── field references (rules 8.9-8.12, 11.17) ──────────────────────────────────

def _imputed_model(*readers, field_names=("a_i", "b_i", "c_i")):
    """Inputs a, b, c; node "imp" writing "m" [N, 3] with field_names; then
    readers."""
    from omle import NameRef  # noqa: F401  (used by callers)
    col = TensorType(dtype=DataType.FLOAT64, shape=[-1])
    return OMLEModel(
        metadata=ModelMetadata(format_version="0.7.0", name="t"),
        inputs=[InputSpec(name=n, type=col) for n in ("a", "b", "c")],
        nodes=[Node(name="imp", inputs=[NodeInput(name=n) for n in ("a", "b", "c")],
                    outputs=[NodeOutput(name="m", field_names=list(field_names),
                                        type=TensorType(dtype=DataType.FLOAT64,
                                                        shape=[-1, 3]))]),
               *readers],
        outputs=[OutputSpec(name="y")],
    )


def _reader(*refs, name="r", out="y"):
    from omle import NameRef
    return Node(name=name, inputs=[NodeInput(name=NameRef(value=v, field=f)) for v, f in refs],
                outputs=[NodeOutput(name=out)])


def _messages(result):
    return [str(e) for e in result.errors]


def test_field_reference_names_a_column():
    result = validate(_imputed_model(_reader(("m", "b_i"), ("m", "c_i"))))
    assert result.is_valid, str(result)


def test_field_reference_to_a_missing_column():
    result = validate(_imputed_model(_reader(("m", "z"))))
    assert any("no column of that name" in m and "8.9" in m for m in _messages(result))


def test_field_reference_to_a_column_value():
    # An [N] value has no fields, even its own name.
    result = validate(_imputed_model(_reader(("a", "a"))))
    assert any("is an [N] value" in m for m in _messages(result))


def test_field_reference_to_a_duplicated_name():
    result = validate(_imputed_model(_reader(("m", "b_i")),
                                     field_names=("a_i", "b_i", "b_i")))
    assert any("given to 2 columns" in m for m in _messages(result))
    assert any("8.12" in str(w) for w in result.warnings)


def test_field_reference_to_an_unknown_value():
    result = validate(_imputed_model(_reader(("nope", "x"))))
    assert any("no value 'nope'" in m for m in _messages(result))


def test_field_reference_to_a_matrix_inputs_feature():
    from omle import NameRef
    model = _minimal_valid_model()
    model.inputs = [_matrix_input(Feature(name="age", index=0), Feature(name="inc", index=1),
                                  width=2)]
    model.nodes = [Node(name="r", inputs=[NodeInput(name=NameRef(value="X", field="inc"))],
                        outputs=[NodeOutput(name="y")])]
    model.outputs = [OutputSpec(name="y")]
    assert validate(model).is_valid, str(validate(model))
    model.nodes[0].inputs[0].name.field = "height"
    assert any("no column of that name" in m for m in _messages(validate(model)))


def test_composite_inputs_are_whole_values():
    from omle import CompositeNode, NameRef
    inner = _reader(("m", "b_i"))
    whole = Node(name="stage", inputs=[NodeInput(name="m")], outputs=[NodeOutput(name="y")],
                 composite=CompositeNode(nodes=[inner]))
    assert validate(_imputed_model(whole)).is_valid, str(validate(_imputed_model(whole)))

    field = Node(name="stage", inputs=[NodeInput(name=NameRef(value="m", field="b_i"))],
                 outputs=[NodeOutput(name="y")],
                 composite=CompositeNode(nodes=[_reader(("m", "b_i"))]))
    assert any("11.17" in m for m in _messages(validate(_imputed_model(field))))


def test_composite_alias_keeps_the_field_names():
    from omle import CompositeNode, NameAlias
    stage = Node(name="stage", inputs=[NodeInput(name="m")], outputs=[NodeOutput(name="y")],
                 composite=CompositeNode(input_aliases=[NameAlias(from_name="m", to_name="w")],
                                         nodes=[_reader(("w", "c_i"))]))
    assert validate(_imputed_model(stage)).is_valid


def test_expression_field_reference():
    from omle import Apply, Attribute, NameRef
    expr = Expression(apply=Apply(function="sub", arguments=[
        Expression(ref=NameRef(value="m", field="a_i")),
        Expression(ref=NameRef(value="m", field="nope"))]))
    node = Node(name="d", inputs=[NodeInput(name="m")], outputs=[NodeOutput(name="y")],
                attributes=[Attribute(name="expr", expr=expr)])
    result = validate(_imputed_model(node), use_registry=False)
    assert any("'m' field 'nope'" in m for m in _messages(result))


def test_take_slots_names_are_its_inputs_columns():
    from omle import Attribute
    def take(*names):
        return Node(name="t", domain="omle.core", op="TakeSlots",
                    inputs=[NodeInput(name="m"), NodeInput(name="a")],
                    outputs=[NodeOutput(name="y")],
                    attributes=[Attribute(name="names", strings=list(names))])
    ok = validate(_imputed_model(take("c_i", "a")), use_registry=False)
    assert ok.is_valid, str(ok)
    bad = validate(_imputed_model(take("z")), use_registry=False)
    assert any("TakeSlots name 'z' names no column" in m for m in _messages(bad))


# ── task types and node metadata (rules 16.0.1, 16.3.5-16.3.7, 19.5, 19.6) ──

def _linear_model(task, *, outputs=None, post=None, metadata=None, frameworks=(),
                  format_version="0.7.0"):
    """Input x [N, 2] → a Linear node "lin" writing "y"."""
    from omle import Linear, PostTransform, SourceFramework
    return OMLEModel(
        metadata=ModelMetadata(format_version=format_version, name="t",
                               source_frameworks=[SourceFramework(name=f) for f in frameworks]),
        inputs=[InputSpec(name="x", type=TensorType(dtype=DataType.FLOAT64, shape=[-1, 2]))],
        nodes=[Node(name="lin", domain="omle.ml", op="Linear", inputs=[NodeInput(name="x")],
                    outputs=outputs or [NodeOutput(name="y")],
                    metadata=dict(metadata or {}),
                    linear=Linear(task_type=task, coefficients=TensorRef(id="w"),
                                  post_transform=post or PostTransform.POST_TRANSFORM_UNSPECIFIED))],
        outputs=[OutputSpec(name="y")],
    )


def _warnings(result):
    return [str(w) for w in result.warnings]


def test_a_transform_linear_is_valid():
    from omle import TaskType
    for role in (OutputRole.TRANSFORMED_VALUE, OutputRole.OUTPUT_ROLE_UNSPECIFIED):
        model = _linear_model(TaskType.TRANSFORM, outputs=[NodeOutput(name="y", role=role)])
        result = validate(model, use_registry=False)
        assert result.is_valid, str(result)


def test_a_linear_needs_a_task_type():
    from omle import TaskType
    result = validate(_linear_model(TaskType.TASK_TYPE_UNSPECIFIED), use_registry=False)
    assert any("16.3.5" in m for m in _messages(result))


def test_a_0_6_linear_without_a_task_type_is_a_transform():
    """0.6 wrote a linear transform with task_type unspecified: a 0.6 document
    is read with 0.6's meaning, as a TRANSFORM, and checked as one."""
    from omle import PostTransform, TaskType
    for role in (OutputRole.TRANSFORMED_VALUE, OutputRole.OUTPUT_ROLE_UNSPECIFIED):
        model = _linear_model(TaskType.TASK_TYPE_UNSPECIFIED, format_version="0.6.2",
                              outputs=[NodeOutput(name="y", role=role)])
        result = validate(model, use_registry=False)
        assert result.is_valid, str(result)
    model = _linear_model(TaskType.TASK_TYPE_UNSPECIFIED, format_version="0.6.2",
                          outputs=[NodeOutput(name="y")], post=PostTransform.SOFTMAX)
    assert any("post_transform" in m for m in _messages(validate(model, use_registry=False)))
    # A 0.6 Linear whose output is a prediction had no task_type rule in 0.6.
    model = _linear_model(TaskType.TASK_TYPE_UNSPECIFIED, format_version="0.6.2",
                          outputs=[NodeOutput(name="y", role=OutputRole.PREDICTION)])
    assert validate(model, use_registry=False).is_valid


def test_a_transform_linear_predicts_nothing():
    from omle import OutputBinding, PostTransform, TaskType
    two = [NodeOutput(name="y", role=OutputRole.TRANSFORMED_VALUE),
           NodeOutput(name="p", role=OutputRole.PROBABILITY)]
    for model, expected in [
        (_linear_model(TaskType.TRANSFORM, outputs=two), "exactly one output"),
        (_linear_model(TaskType.TRANSFORM, outputs=[NodeOutput(name="y", role=OutputRole.PREDICTION)]),
         "not PREDICTION"),
        (_linear_model(TaskType.TRANSFORM, outputs=[NodeOutput(
            name="y", role=OutputRole.TRANSFORMED_VALUE, binding=OutputBinding(target_name="t"))]),
         "no binding"),
        (_linear_model(TaskType.TRANSFORM, post=PostTransform.SIGMOID), "not SIGMOID"),
    ]:
        msgs = _messages(validate(model, use_registry=False))
        assert any(expected in m and "16.3.6" in m for m in msgs), (expected, msgs)


def test_a_model_linear_gives_no_transformed_value():
    from omle import TaskType
    model = _linear_model(TaskType.REGRESSION,
                          outputs=[NodeOutput(name="y", role=OutputRole.TRANSFORMED_VALUE)])
    assert any("16.3.7" in m for m in _messages(validate(model, use_registry=False)))


def test_transform_is_for_linear_only():
    from omle import TaskType, Tree
    node = Node(name="t", domain="omle.ml", op="Tree", inputs=[NodeInput(name="x")],
                outputs=[NodeOutput(name="y")], tree=Tree(task_type=TaskType.TRANSFORM))
    model = _linear_model(TaskType.TRANSFORM)
    model.nodes.append(node)
    assert any("16.0.1" in m for m in _messages(validate(model, use_registry=False)))


def test_source_metadata():
    from omle import TaskType
    good = {"omle.source.framework": "scikit-learn",
            "omle.source.class": "sklearn.decomposition.PCA", "omle.source.step": "pca",
            "vendor.note": "free"}
    result = validate(_linear_model(TaskType.TRANSFORM, metadata=good, frameworks=["scikit-learn"]),
                      use_registry=False)
    assert result.is_valid and not _warnings(result), str(result)
    for meta, rule in [({"omle.sauce": "x"}, "19.5"), ({"omle.source.class": ""}, "19.5"),
                       ({"omle.source.framework": "spark ml"}, "19.6")]:
        result = validate(_linear_model(TaskType.TRANSFORM, metadata=meta, frameworks=["scikit-learn"]),
                          use_registry=False)
        assert result.is_valid and any(rule in w for w in _warnings(result)), (meta, str(result))
