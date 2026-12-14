"""Reading documents written for an older MINOR of the format.

A model declaring an older MINOR of this MAJOR keeps its original meaning. Where
a later MINOR changed what a field means, the document is rewritten into its
equivalent in the current format, step by step, so everything downstream only
ever sees the current format. omle-runtime applies the same steps when it loads
a model.

The steps change only what a later MINOR reads differently. Behaviour the older
format left open, or a consumer bug a later MINOR fixed, is not reproduced.
"""

from __future__ import annotations

import copy
import struct
from typing import Callable, Optional

from ._format import FORMAT_VERSION, parse_format_version
from .ir.enums import CovarianceType, DataType
from .ir.model import OMLEModel
from .ir.node import Attribute, Node
from .ir.tensor import Tensor
from .ir.types import TensorType, TensorValue

__all__ = ["upgrade_model"]


def _walk(nodes: list[Node], fn: Callable[[Node], None]) -> None:
    for node in nodes:
        fn(node)
        if node.composite is not None:
            _walk(node.composite.nodes, fn)


def _doubles(tv: Optional[TensorValue], model: OMLEModel) -> list[float]:
    """A dense tensor value's numbers, inline or through a tensor entry."""
    if tv is None:
        return []
    t = tv.tensor
    if t is None and tv.tensor_ref is not None:
        entry = next((e for e in model.tensor_entries if e.id == tv.tensor_ref.id), None)
        t = entry.dense if entry is not None else None
    if t is None:
        return []
    if t.float64_data:
        return list(t.float64_data)
    if t.float32_data:
        return list(t.float32_data)
    if t.raw_data and t.type is not None:
        if t.type.dtype == DataType.FLOAT64:
            return list(struct.unpack(f"<{len(t.raw_data) // 8}d", t.raw_data))
        if t.type.dtype == DataType.FLOAT32:
            return list(struct.unpack(f"<{len(t.raw_data) // 4}f", t.raw_data))
    return []


def _upgrade_0_1_to_0_2(model: OMLEModel) -> None:
    """0.1 -> 0.2.

    GaussianMixtureClustering.covariances: a 0.1 file held each component's
    precision Cholesky factor there for FULL (tied written as FULL), which 0.2
    keeps in precisions_cholesky, and for SPHERICAL each component's variance
    repeated across the features, [K, F] where 0.2 has [K].

    HashingVectorizer: hash_function became required in 0.2. A 0.1 model without
    it was hashed with MurmurHash3 x86_32, seed 42 and the non-negative
    remainder, Spark's HashingTF.
    """
    def fix(node: Node) -> None:
        gm = node.clustering.gaussian_mixture if node.clustering is not None else None
        if gm is not None:
            if gm.covariance_type == CovarianceType.SPHERICAL:
                tiled = _doubles(gm.covariances, model)
                k = len(_doubles(gm.weights, model))
                if k and len(tiled) > k and len(tiled) % k == 0:
                    f = len(tiled) // k
                    gm.covariances = TensorValue(tensor=Tensor(
                        type=TensorType(dtype=DataType.FLOAT64, shape=[k]),
                        float64_data=[tiled[c * f] for c in range(k)]))
            elif (gm.covariance_type != CovarianceType.DIAGONAL
                  and gm.precisions_cholesky is None and gm.covariances is not None):
                gm.precisions_cholesky = gm.covariances
                gm.covariances = None
        if node.op == "HashingVectorizer" and node.domain in ("", "omle.text"):
            names = {a.name for a in node.attributes}
            if "hash_function" not in names:
                node.attributes.append(Attribute(name="hash_function", s="murmurhash3"))
                if "seed" not in names:
                    node.attributes.append(Attribute(name="seed", i=42))
                if "index_rule" not in names:
                    node.attributes.append(Attribute(name="index_rule", s="non_negative_mod"))

    _walk(model.nodes, fix)


def upgrade_model(model: OMLEModel) -> OMLEModel:
    """*model* in the current format, keeping its meaning.

    Returns *model* itself when it already declares the current MINOR (or no
    version, or one this library does not read), else an upgraded copy, which
    still declares its original version.
    """
    v = parse_format_version(model.metadata.format_version if model.metadata else "")
    cur = parse_format_version(FORMAT_VERSION)
    assert cur is not None
    if v is None or v[0] != cur[0] or v[1] >= cur[1]:
        return model
    out = copy.deepcopy(model)
    if v[0] == 0 and v[1] < 2:
        _upgrade_0_1_to_0_2(out)
    return out
