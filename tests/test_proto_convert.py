"""Tests for IR ↔ protobuf conversion (omle.proto.convert)."""

from __future__ import annotations

import pytest

from omle import (
    Apply,
    DataType,
    DefineFunction,
    Expression,
    Feature,
    FunctionParameter,
    InputSpec,
    Linear,
    MeasureLevel,
    ModelMetadata,
    NamespaceImport,
    Node,
    NodeInput,
    NodeOutput,
    OMLEModel,
    OutputRole,
    OutputSpec,
    PostTransform,
    Scalar,
    SourceFramework,
    Target,
    TargetKind,
    Tensor,
    TensorEntry,
    TensorRef,
    TensorType,
    TensorValue,
    Tree,
    TreeAggregation,
    TreeEnsemble,
    TreeNodeKind,
    TreeSplitOp,
)

pb2 = pytest.importorskip(
    "omle.proto.omle_pb2",
    reason="omle_pb2 not generated; run scripts/gen_proto.sh",
)

from omle.proto.convert import (  # noqa: E402
    ir_to_bytes,
    ir_to_proto,
    proto_to_ir,
)

# ── helpers ───────────────────────────────────────────────────────────────────

def _proto_to_json_str(msg) -> str:
    from google.protobuf import json_format
    return json_format.MessageToJson(
        msg,
        preserving_proto_field_name=True,
        indent=2,
    )


def _print_proto_json(msg, label: str, enabled: bool) -> None:
    if not enabled:
        return
    print(f"\n{'─' * 60}")
    print(f"  {label}")
    print('─' * 60)
    print(_proto_to_json_str(msg))


def _build_linear_model() -> OMLEModel:
    return OMLEModel(
        metadata=ModelMetadata(
            format_version="0.8.0",
            name="linear_iris",
            producer="test",
            source_frameworks=[SourceFramework(name="scikit-learn")],
        ),
        operator_imports=[NamespaceImport(namespace="omle.ml", version="0.3")],
        inputs=[InputSpec(
            name="X", type=TensorType(dtype=DataType.FLOAT32, shape=[-1, 4]),
            features=[
                Feature(name="sl", index=0,
                        measure_level=MeasureLevel.CONTINUOUS),
            ])],
        outputs=[OutputSpec(name="y_pred", role=OutputRole.PREDICTION)],
        targets=[
            Target(name="species", kind=TargetKind.MULTICLASS,
                   class_labels=[Scalar.string(s) for s in
                                 ("setosa", "versicolor", "virginica")])
        ],
        tensor_entries=[
            TensorEntry(id="coef", dense=Tensor(
                name="coef",
                type=TensorType(dtype=DataType.FLOAT32, shape=[3, 4]),
                float32_data=[0.1] * 12,
            )),
            TensorEntry(id="bias", dense=Tensor(
                name="bias",
                type=TensorType(dtype=DataType.FLOAT32, shape=[3]),
                float32_data=[0.0, 0.0, 0.0],
            )),
        ],
        nodes=[
            Node(
                name="clf",
                domain="omle.ml",
                op="LinearClassifier",
                inputs=[NodeInput(name="X")],
                outputs=[NodeOutput(name="y_pred", role=OutputRole.PREDICTION)],
                linear=Linear(
                    coefficients=TensorValue.of_ref(TensorRef(id="coef")),
                    intercept=TensorValue.of_tensor(Tensor(float64_data=[0.5])),
                    post_transform=PostTransform.SOFTMAX,
                ),
            )
        ],
    )


def _build_tree_ensemble_model() -> OMLEModel:
    tree = Tree(
        num_nodes=3,
        node_kind=[TreeNodeKind.BRANCH, TreeNodeKind.LEAF, TreeNodeKind.LEAF],
        split_feature=[0],
        split_threshold=TensorValue.of_tensor(Tensor(float64_data=[0.5])),
        split_op=[TreeSplitOp.LESS_THAN],
        children_index=[1, 2],
        children_offset=[0],
        children_count=[2],
        default_child=[1],
        leaf_value=TensorValue.of_tensor(Tensor(float64_data=[0.0, 1.0])),
    )
    return OMLEModel(
        metadata=ModelMetadata(
            format_version="0.8.0",
            name="tree_ensemble_model",
            producer="test",
        ),
        inputs=[InputSpec(name="X")],
        outputs=[OutputSpec(name="y_pred", role=OutputRole.PREDICTION)],
        nodes=[
            Node(
                name="ensemble",
                domain="omle.ml",
                op="TreeEnsembleClassifier",
                inputs=[NodeInput(name="X")],
                outputs=[NodeOutput(name="y_pred", role=OutputRole.PREDICTION)],
                tree_ensemble=TreeEnsemble(
                    trees=[tree],
                    aggregation=TreeAggregation.SUM,
                    post_transform=PostTransform.SIGMOID,
                    base_scores=TensorValue.of_tensor(Tensor(float64_data=[0.5])),
                ),
            )
        ],
    )


def _build_function_model() -> OMLEModel:
    return OMLEModel(
        metadata=ModelMetadata(
            format_version="0.8.0",
            name="function_model",
            producer="test",
        ),
        function_imports=[NamespaceImport(namespace="omle.functions", version="0.2")],
        inputs=[InputSpec(name="X")],
        outputs=[OutputSpec(name="y", role=OutputRole.PREDICTION)],
        nodes=[],
        functions=[
            DefineFunction(
                name="scale2x",
                parameters=[FunctionParameter(name="x", data_type=DataType.FLOAT64)],
                result_data_type=DataType.FLOAT64,
                body=Expression(apply=Apply(
                    function="mul",
                    arguments=[
                        Expression.from_ref("x"),
                        Expression.from_literal(Scalar.float(2.0)),
                    ],
                )),
            )
        ],
    )


# ── ir_to_proto ───────────────────────────────────────────────────────────────

def test_ir_to_proto_linear(proto_json):
    model = _build_linear_model()
    msg = ir_to_proto(model)
    _print_proto_json(msg, "Linear model proto JSON", proto_json)

    assert msg.metadata.name == "linear_iris"
    assert msg.metadata.format_version == "0.8.0"
    assert len(msg.inputs) == 1
    assert msg.inputs[0].name == "X"
    assert len(msg.outputs) == 1
    assert msg.outputs[0].name == "y_pred"
    assert len(msg.nodes) == 1
    node = msg.nodes[0]
    assert node.name == "clf"
    assert node.linear.coefficients.tensor_ref.id == "coef"
    assert list(node.linear.intercept.tensor.float64_data.values) == [0.5]
    assert len(msg.tensor_entries) == 2
    assert msg.tensor_entries[0].id == "coef"


def test_ir_to_proto_tree_ensemble(proto_json):
    model = _build_tree_ensemble_model()
    msg = ir_to_proto(model)
    _print_proto_json(msg, "TreeEnsemble model proto JSON", proto_json)

    assert msg.metadata.name == "tree_ensemble_model"
    node = msg.nodes[0]
    assert len(node.tree_ensemble.trees) == 1
    assert node.tree_ensemble.trees[0].num_nodes == 3
    assert node.tree_ensemble.aggregation == TreeAggregation.SUM.value
    assert abs(node.tree_ensemble.base_scores.tensor.float64_data.values[0] - 0.5) < 1e-9


def test_ir_to_proto_functions(proto_json):
    model = _build_function_model()
    msg = ir_to_proto(model)
    _print_proto_json(msg, "Function model proto JSON", proto_json)

    assert len(msg.function_imports) == 1
    assert msg.function_imports[0].namespace == "omle.functions"
    assert len(msg.functions) == 1
    fn = msg.functions[0]
    assert fn.name == "scale2x"
    assert len(fn.parameters) == 1
    assert fn.parameters[0].name == "x"


def test_ir_to_proto_features_and_targets(proto_json):
    model = _build_linear_model()
    msg = ir_to_proto(model)
    _print_proto_json(msg, "Features and targets proto JSON", proto_json)

    assert len(msg.inputs[0].features) == 1
    assert msg.inputs[0].features[0].name == "sl"
    assert len(msg.targets) == 1
    assert msg.targets[0].name == "species"
    assert len(msg.targets[0].class_labels) == 3


# ── ir_to_bytes ───────────────────────────────────────────────────────────────

def test_ir_to_bytes_produces_bytes():
    model = _build_linear_model()
    raw = ir_to_bytes(model)
    assert isinstance(raw, bytes)
    assert len(raw) > 0


def test_ir_to_bytes_deserializable():
    model = _build_linear_model()
    raw = ir_to_bytes(model)
    msg = pb2.OMLEModel()
    msg.ParseFromString(raw)
    assert msg.metadata.name == "linear_iris"


# ── proto_to_ir (round-trip) ──────────────────────────────────────────────────

def test_proto_roundtrip_linear(proto_json):
    original = _build_linear_model()
    proto_msg = ir_to_proto(original)
    _print_proto_json(proto_msg, "Linear model round-trip proto JSON", proto_json)
    recovered = proto_to_ir(proto_msg)

    assert recovered.metadata.name == original.metadata.name
    assert len(recovered.inputs) == len(original.inputs)
    assert recovered.inputs[0].name == "X"
    assert len(recovered.nodes) == 1
    node = recovered.nodes[0]
    assert node.linear is not None
    assert node.linear.coefficients.tensor_ref.id == "coef"
    assert node.linear.post_transform == PostTransform.SOFTMAX


def test_proto_roundtrip_tree_ensemble(proto_json):
    original = _build_tree_ensemble_model()
    recovered = proto_to_ir(ir_to_proto(original))
    _print_proto_json(ir_to_proto(original), "TreeEnsemble round-trip proto JSON", proto_json)

    node = recovered.nodes[0]
    assert node.tree_ensemble is not None
    assert len(node.tree_ensemble.trees) == 1
    assert node.tree_ensemble.aggregation == TreeAggregation.SUM
    assert abs(node.tree_ensemble.base_scores.tensor.float64_data[0] - 0.5) < 1e-9


def test_proto_roundtrip_metadata(proto_json):
    original = _build_linear_model()
    recovered = proto_to_ir(ir_to_proto(original))

    assert recovered.metadata.format_version == "0.8.0"
    assert recovered.metadata.producer == "test"
    assert recovered.metadata.source_frameworks[0].name == "scikit-learn"


def test_proto_roundtrip_tensor_entries(proto_json):
    original = _build_linear_model()
    recovered = proto_to_ir(ir_to_proto(original))
    _print_proto_json(ir_to_proto(original), "Tensor entries round-trip proto JSON", proto_json)

    assert len(recovered.tensor_entries) == 2
    coef_entry = next(e for e in recovered.tensor_entries if e.id == "coef")
    assert coef_entry is not None
    assert len(coef_entry.dense.float32_data) == 12


def test_proto_roundtrip_sparse_tensor_entry():
    """A sparse constant (a KNN's or an SVM's training points fitted on
    sparse data) serialises and comes back with its shape and CSR arrays."""
    from omle import CSRMatrix, SparseTensor, TensorEntry
    model = _build_linear_model()
    model.tensor_entries.append(TensorEntry(id="points", sparse=SparseTensor(
        name="points", type=TensorType(dtype=DataType.FLOAT64, shape=[2, 3]),
        csr=CSRMatrix(indices=[0, 2, 1], indptr=[0, 2, 3], float64_data=[1.5, -2.0, 4.0]))))
    recovered = proto_to_ir(ir_to_proto(model))
    entry = next(e for e in recovered.tensor_entries if e.id == "points")
    assert entry.sparse.type.shape == [2, 3]
    assert entry.sparse.csr.indices == [0, 2, 1]
    assert entry.sparse.csr.indptr == [0, 2, 3]
    assert entry.sparse.csr.float64_data == [1.5, -2.0, 4.0]


def test_proto_roundtrip_features_and_targets(proto_json):
    original = _build_linear_model()
    recovered = proto_to_ir(ir_to_proto(original))

    assert [f.name for f in recovered.inputs[0].features] == ["sl"]
    assert len(recovered.targets) == 1
    labels = [s.string_value for s in recovered.targets[0].class_labels]
    assert labels == ["setosa", "versicolor", "virginica"]

def test_int64_fields_survive_a_proto_roundtrip():
    """int64 fields must come back as ints, not strings.

    proto_to_ir delegates to MessageToJson, and protobuf's canonical JSON mapping
    encodes 64-bit integers as strings. Without coercion in from_dict, a loaded
    model carried shape=['-1'] and re-serializing it raised
    TypeError: 'str' object cannot be interpreted as an integer.
    """
    model = OMLEModel(
        metadata=ModelMetadata(format_version="0.8.0", name="int64"),
        inputs=[InputSpec(name="X", type=TensorType(dtype=DataType.FLOAT32, shape=[-1, 4]))],
        outputs=[OutputSpec(name="y", type=TensorType(dtype=DataType.FLOAT32, shape=[-1]),
                            role=OutputRole.PREDICTION)],
    )
    recovered = proto_to_ir(ir_to_proto(model))

    for spec in list(recovered.inputs) + list(recovered.outputs):
        assert all(isinstance(d, int) for d in spec.type.shape), spec.type.shape
    assert recovered.inputs[0].type.shape == [-1, 4]
    assert recovered.outputs[0].type.shape == [-1]

    # The load → save path must not raise.
    assert ir_to_proto(recovered).SerializeToString() == ir_to_proto(model).SerializeToString()


def test_gaussian_mixture_precisions_and_epsilon_round_trip():
    """The fields added to GaussianMixtureClustering survive IR -> proto -> IR."""
    from omle.ir.bodies import Clustering, GaussianMixtureClustering
    from omle.ir.enums import CovarianceType, DataType, TaskType
    from omle.ir.interface import InputSpec, OutputSpec
    from omle.ir.model import OMLEModel
    from omle.ir.node import Node, NodeInput, NodeOutput
    from omle.ir.tensor import Tensor
    from omle.ir.types import NameRef, TensorType, TensorValue
    from omle.proto.convert import ir_to_proto, proto_to_ir

    def tv(shape, data):
        return TensorValue(tensor=Tensor(type=TensorType(dtype=DataType.FLOAT64, shape=shape),
                                         float64_data=data))
    gm = GaussianMixtureClustering(
        weights=tv([1], [1.0]), means=tv([1, 1], [0.0]), covariances=tv([1, 1, 1], [4.0]),
        covariance_type=CovarianceType.FULL, precisions_cholesky=tv([1, 1, 1], [0.5]),
        probability_epsilon=2.220446049250313e-16, factorization="EIGEN_PSEUDO_INVERSE")
    node = Node(name="c", domain="omle.ml", op="Clustering", inputs=[NodeInput(name=NameRef("X"))],
                outputs=[NodeOutput(name="cluster_id")],
                clustering=Clustering(task_type=TaskType.CLUSTERING, gaussian_mixture=gm))
    model = OMLEModel(inputs=[InputSpec(name="X")], outputs=[OutputSpec(name="cluster_id")], nodes=[node])
    back = proto_to_ir(ir_to_proto(model)).nodes[0].clustering.gaussian_mixture
    assert back.probability_epsilon == 2.220446049250313e-16
    assert back.precisions_cholesky is not None
    assert back.factorization == "EIGEN_PSEUDO_INVERSE"


def test_null_strings_survive_proto_and_json():
    """A null string (None) is not the empty string: StringList.null_indices."""
    t = Tensor(name="s", type=TensorType(dtype=DataType.STRING, shape=[3]),
               string_data=["a", None, ""])
    model = OMLEModel(metadata=ModelMetadata(name="m"),
                      tensor_entries=[TensorEntry(id="s", dense=t)])
    msg = ir_to_proto(model)
    assert list(msg.tensor_entries[0].dense.string_data.values) == ["a", "", ""]
    assert list(msg.tensor_entries[0].dense.string_data.null_indices) == [1]
    assert proto_to_ir(msg).tensor_entries[0].dense.string_data == ["a", None, ""]
    assert (OMLEModel.from_dict(model.to_dict()).tensor_entries[0].dense.string_data
            == ["a", None, ""])


def test_field_references_round_trip_through_proto():
    """NameRef.field survives IR -> proto -> IR in node inputs, expression refs
    and predicate columns, and a predicate column read from proto keeps its
    name."""
    from omle import (
        Apply,
        Attribute,
        Expression,
        InputSpec,
        ModelMetadata,
        NameRef,
        Node,
        NodeInput,
        NodeOutput,
        OMLEModel,
        OutputSpec,
        Predicate,
        Scalar,
        SimplePredicate,
        SimplePredicateOperator,
    )
    ref = NameRef(value="m", field="b_i")
    model = OMLEModel(
        metadata=ModelMetadata(format_version="0.8.0", name="t"),
        inputs=[InputSpec(name="m")],
        nodes=[Node(name="d", inputs=[NodeInput(name=ref)], outputs=[NodeOutput(name="y")],
                    attributes=[
                        Attribute(name="expr", expr=Expression(apply=Apply(
                            function="neg", arguments=[Expression(ref=ref)]))),
                        Attribute(name="when", predicate=Predicate(simple=SimplePredicate(
                            column=ref, op=SimplePredicateOperator.LESS_THAN,
                            value=Scalar(double_value=1.0)))),
                        Attribute(name="plain", predicate=Predicate(simple=SimplePredicate(
                            column="m", op=SimplePredicateOperator.LESS_THAN,
                            value=Scalar(double_value=1.0)))),
                    ])],
        outputs=[OutputSpec(name="y")],
    )
    back = proto_to_ir(ir_to_proto(model))
    node = back.nodes[0]
    attrs = {a.name: a for a in node.attributes}
    assert node.inputs[0].name == ref
    assert attrs["expr"].expr.apply.arguments[0].ref == ref
    assert attrs["when"].predicate.simple.column == ref
    assert attrs["plain"].predicate.simple.column == "m"
