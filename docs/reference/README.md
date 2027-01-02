# OMLE Registry Reference

_Registry version 0.1_

## ML Model Operators

Trained model families. Operators of kind `structured` carry a dedicated
protobuf message that preserves the model's own semantics; generic ones
carry their parameters as typed attributes.

- [`omle.ml`](operators/omle.ml.md) — ML model operators for OMLE. (10 operators, 8 with a dedicated proto body)

## Feature and Graph Operators

Everything around the model: preprocessing before it, and aggregation,
voting and score selection after it.

- [`omle.core`](operators/omle.core.md) — Core graph operators for OMLE. (26 operators, 1 with a dedicated proto body)
- [`omle.feature`](operators/omle.feature.md) — Feature preprocessing operators for OMLE. (32 operators)
- [`omle.text`](operators/omle.text.md) — Text preprocessing, tokenization, vectorization, and embedding operators for OMLE. (15 operators)

## Function Namespaces

- [`omle.functions`](functions/omle.functions.md) — Standard elementwise expression functions for OMLE. Null is NaN in a numeric result and a null string in a string one (StringList.null_indices); an empty string is an ordinary value. A function's null rule says when its result is null. (133 functions)
