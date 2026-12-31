# OMLE Documentation

This directory contains the technical documentation for **OMLE — Open Machine Learning Exchange**.

## Design Overview

OMLE uses a hybrid representation designed to preserve machine learning semantics while supporting general inference pipelines.

An OMLE model combines:

```text
Model Schema
    │
    ▼
Operator Graph
    │
    ├── Preprocessing
    ├── Feature transformations
    ├── Structured ML models
    ├── Generic operators
    └── Postprocessing
```

### Model Schema

`InputSpec.features` (`Feature`) and `OMLEModel.targets` (`Target`) describe the logical model interface, including data types, measure levels, value domains, and preprocessing policies.

This allows OMLE models to preserve information beyond raw tensor shapes.

### Feature Policies and Imputer Nodes

A missing value can be filled in two places: by a feature's missing policy (`MISSING_AS_VALUE` and its replacement), or by an `Imputer` or `KNNImputer` node. They are not interchangeable descriptions of the same thing.

A **feature policy** is how the model reads an input. It applies before any node runs, to every node reading the input, and leaves one value under the input's name: no node sees the value before it, and the value after it has no name of its own. Its replacement is one constant per feature, of the input's type. Use it when the source framework treats the handling as part of its input contract rather than as a step: PMML's `MiningField` missing, invalid and outlier treatments, a model's declared value domain and what happens to values outside it, or a replacement the model states for callers. A model that routes missing values itself, as a tree with `default_child` does, keeps the default `MISSING_PROPAGATE`.

An **Imputer node** is a step of the model. A source pipeline's imputation step (scikit-learn's `SimpleImputer`, `KNNImputer` or `IterativeImputer`, Spark ML's `Imputer`) is always one, never a feature policy, as it is in particular when:

- its result has a name of its own, as a Spark `outputCols` column has;
- another step still reads the raw value, as a `MissingIndicator` or `add_indicator` does;
- it fills a value that is not a model input, such as the output of another transformer;
- its fills are not one constant per column (`KNNImputer`), or carry a precision of their own.

An `Imputer` given several inputs writes one `[N, F]` output whose `field_names` name its columns. A node that reads one of them refers to it by field, `NameRef { value: "<output>", field: "<column>" }`, with no `TakeSlots` node.

### Operator Graph

Inference is represented as a directed acyclic graph of named nodes.

Nodes consume named inputs and produce named outputs, allowing complete inference pipelines to include preprocessing, model execution, composition, and postprocessing.

Named graph values use the leading dimension:

```text
[N, ...]
```

where `N` is the batch size.

### Numeric Precision

A model declares the data it takes, and its graph the precision it computes in; neither depends on the data a caller gives it:

- **Inputs.** An `InputSpec` dtype is the data the model takes, its training data's dtype. A consumer converts each supplied input to it before evaluation: FLOAT32 data given to a FLOAT64 input is widened, FLOAT64 data given to a FLOAT32 input is narrowed. The dtype of the caller's array never changes the computation. A feature has its input's type: there is no separate feature type.
- **Constants set the precision.** Each floating-point constant sets the precision of the arithmetic it takes part in: a split threshold that of its comparison, leaf values that of their sum, a scaler's mean and scale that of its scaling, a coefficient that of its product. Where several take part in one operation, the widest decides: FLOAT64 if any is FLOAT64, otherwise FLOAT32. The values a constant meets are converted to its precision first, widened or narrowed, and a floating-point result has that dtype. A constant is a tensor (an attribute's or a structured body's), a floating-point attribute (`f32` or `f64`), or a literal in an expression (`Scalar.float_value` or `double_value`); integer constants and literals set no precision.
- **Without constants, the inputs decide.** An operation with no floating-point constant follows its operands: `promote_to_float` gives FLOAT32 when every numeric operand is FLOAT32, and FLOAT64 otherwise.
- **The producer writes the framework's precision into the constants.** A step the source framework runs in float32 gets FLOAT32 constants, rounded as the framework rounds them; a step it runs in float64 gets FLOAT64 constants. The data reaches either precision with no `Cast`: float32 data read by a float64 step is widened by the step, float64 data read by a float32 step is narrowed by it. `Cast` remains for a change of type that the next step's constants do not express: rounding data to float32 before a float64 step reads it, truncating to an integer, or an output that must have a given dtype.

Within this contract two conforming consumers can still differ in the last bits, from the order of floating-point operations and the rounding of library functions such as `exp`; they must not differ by computing at a different precision.

### Structured Models

Classical ML models can use dedicated structured representations rather than being reduced entirely to low-level arithmetic operators.

Examples include:

- trees and tree ensembles
- linear models
- SVM
- neural networks
- naive Bayes
- clustering
- KNN
- anomaly detection

This preserves model semantics and makes models easier to inspect, validate, convert, visualize, and optimize.

### Expressions and Generic Operators

OMLE uses two complementary mechanisms for computation:

- **Expressions** for elementwise operations such as arithmetic, comparisons, strings, dates, null handling, and value mapping.
- **Operators** for structural transformations, feature preprocessing, model execution, aggregation, and graph composition.

### Composite Nodes

`CompositeNode` defines an isolated subgraph with explicit inputs and outputs.

Internal nodes do not automatically inherit values from the enclosing graph, providing predictable scope and reusable composition.

### Model Verification

OMLE models can carry verification cases containing sample inputs, expected outputs, and numerical tolerances.

Verification allows consumers to check that a model behaves consistently after conversion, serialization, transport, or execution by another runtime.

## Proto Schema

The protobuf schema ([`protobuf/omle.proto`](../protobuf/omle.proto)) defines the wire format. Key messages:

- `OMLEModel` — root document containing metadata, imports, interface, schema, graph, tensor entries, and functions
- `Feature` / `Target` — an input's features with preprocessing policies, and the model's targets
- `Node` / `NodeInput` / `NodeOutput` — graph structure with rich output metadata
- `CompositeNode` / `NameAlias` — scoped subgraphs with explicit name binding
- `Expression` / `Apply` — elementwise tensor expression DSL
- `Predicate` — boolean predicate trees for trees and predicates
- `Tree` / `TreeEnsemble` / `Linear` / `NaiveBayes` / `Clustering` / `SVM` / `NeuralNetwork` / `AnomalyDetection` — structured model bodies. A Gaussian mixture stores its covariances as the covariances themselves, with optional precision Cholesky factors, a choice of factorization (Cholesky, or eigendecomposition with a pseudo-inverse as Spark uses) and Spark's density-space posterior epsilon
- `Tensor` / `TensorRef` / `TensorType` / `SparseTensor` / `CSRMatrix` — tensor storage, references, and type contracts

The features deferred beyond the current version are listed in the "restrictions" comment block at the top of [`protobuf/omle.proto`](../protobuf/omle.proto), which is the authoritative list.

## Operator Registry

Each operator entry declares input kinds, output type/shape/measure-level derivation rules, required attributes, validation constraints, and converter notes.

The generated per-operator reference is linked below.

### ML Model Operators

Trained model families. Most carry a dedicated protobuf message that preserves the model's own semantics; the rest carry their parameters as typed attributes.

- [`omle.ml`](reference/operators/omle.ml.md) — trees, ensembles, linear, SVM, neural networks, naive Bayes, clustering (with optional per-cluster scores: mixture probabilities or center distances), KNN, anomaly detection, association rules

### Feature and Graph Operators

Everything around the model: preprocessing before it, and aggregation, voting, and score selection after it.

- [`omle.core`](reference/operators/omle.core.md) — structural manipulation, expression evaluation, reductions, voting
- [`omle.feature`](reference/operators/omle.feature.md) — preprocessing transformers such as scalers, encoders, feature hashing, imputers, decomposition and topic models
- [`omle.text`](reference/operators/omle.text.md) — text normalization (full Unicode case mapping), tokenization (Unicode word characters for `(?u)` patterns), hashed and counted vectorization, and embeddings

The registry is authored as one file per namespace under `registries/operators/namespaces/`, merged at build time into `omle/registry/operators.json` inside the installed package.

The same layout is used for functions.

## Function Registry

The elementwise primitives available inside `Expression`.

Each entry declares argument types, return type rules, null propagation semantics, and measure-level derivation.

- [`omle.functions`](reference/functions/omle.functions.md) — arithmetic, comparison, logical, math (including trigonometric and hyperbolic functions, `expm1`, `hypot`, and both rounding rules: `round` ties away from zero, `rint` ties to even), conditional, null handling, string (including `replace`), date, type conversion, and value mapping

## Versioning

OMLE uses three independently versioned axes:

- **Format version** (`ModelMetadata.format_version`) — the wire format. Its current value is stated once, in the header of [`omle.proto`](../protobuf/omle.proto) (`// Format version: …`), and moves only when `omle.proto` changes.
- **Namespace versions** (`NamespaceImport.version`) — operator and function sets, one version per namespace, stated in the `version` field of each namespace file under [`registries/`](../registries), and what each version changed in the [Registry changelog](registry-changelog.md). Adding an operator bumps its namespace and leaves the format version unchanged.
- **Producer version** (`ModelMetadata.producer_version`) — the release of the tool that produced the model and may move with every tool release.

Before 1.0 (MAJOR 0), each MINOR may change anything, field numbers included. 0.6 is the oldest MINOR whose field numbers the format keeps, so a tool refuses a document declaring an older MINOR, or another MAJOR, whatever verification cases it carries: decoded against these field numbers, its values can land in the wrong fields without an error. Such a model is re-exported with a current converter.

Otherwise compatibility is determined by evidence before declaration. A model containing verification cases records what its producer computed. A consumer that reproduces those outputs has demonstrated that it can read the model correctly and should not reject it solely because of the declared version.

When a model contains no verification cases, the declared version becomes the primary compatibility signal:

- **An older MINOR, newer tool** (back to 0.6): read with its original meaning, without a warning. A MINOR that changes what an older document's content means defines how such a document is read, and every consumer applies that rule.
- **A newer MINOR, older tool:** the tool says so, because the document may use fields it cannot see, and it then loads the model or refuses it as it chooses.
- **Another MAJOR, or a MINOR older than 0.6:** not compatible.

The normative rule is documented on `format_version` in [`protobuf/omle.proto`](../protobuf/omle.proto).

The format is currently pre-1.0 and stabilizing toward a v1 release. Minor releases may still contain breaking changes before v1.

What each format version changed is in the [Format changelog](format-changelog.md).

## Documents in This Directory

Hand-written documentation:

- [Name scoping](name-scoping.md) — name visibility and resolution, in the top-level scope and at `CompositeNode` boundaries, and field references
- [Validation rules](validation-rules.md) — requirements for a conforming validator
- [Format changelog](format-changelog.md) — what each format version changed, newest first
- [Registry changelog](registry-changelog.md) — what each operator and function namespace version changed, by format release

Generated documentation:

- [`reference/`](reference/README.md) — per-operator and per-function reference generated from `registries/`

Generated reference documentation should not be edited directly.

Run:

```bash
python tools/gen_docs.py
```

to regenerate it after registry changes.

`tools/check_docs_current.py` verifies that generated documentation remains synchronized with the registry definitions.