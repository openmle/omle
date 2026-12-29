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
- **Namespace versions** (`NamespaceImport.version`) — operator and function sets, one version per namespace, stated in the `version` field of each namespace file under [`registries/`](../registries). Adding an operator bumps its namespace and leaves the format version unchanged.
- **Producer version** (`ModelMetadata.producer_version`) — the release of the tool that produced the model and may move with every tool release.

Before 1.0 (MAJOR 0), each MINOR may change anything, field numbers included. A tool reads exactly one MINOR and refuses a document declaring any other, whatever verification cases it carries: decoded against another MINOR's field numbers, values can land in the wrong fields without an error. A 0.6 tool reads 0.6.x documents only, and an older model is re-exported with a matching converter.

From 1.0, compatibility is determined by evidence before declaration.

A model containing verification cases records what its producer computed. A consumer that reproduces those outputs has demonstrated that it can read the model correctly and should not reject it solely because of the declared version.

When a model contains no verification cases, the declared version becomes the primary compatibility signal:

- **An older MINOR, newer tool:** read with its original meaning, without a warning. A MINOR that changes what an older document's content means defines how such a document is read, and every consumer applies that rule.
- **A newer MINOR, older tool:** the tool says so, because the document may use fields it cannot see, and it then loads the model or refuses it as it chooses.
- **Another MAJOR:** not compatible.

### Changes in 0.6.2

- **Constants set the precision:** a floating-point constant (a tensor, a floating-point attribute or an expression literal) sets the precision of the arithmetic it takes part in, and the values it meets are widened or narrowed to it; an operation without one follows its operands. Before, a node computed at its inputs' precision and used FLOAT64 constants at full width, and the producer wrote `Cast` nodes to reach the source framework's precision. A model whose constants already had its inputs' precision, as every model omle-convert wrote did, means the same.
- **Typed literals:** `Scalar.float_value` is a FLOAT32 literal and `double_value` a FLOAT64 one; a consumer no longer coerces a literal to the type around it.

### Changes in 0.6.1

Additive: every 0.6.0 document is a valid 0.6.1 document with the same meaning, and 0.6 tools read both.

- **`PostTransform`:** `SIGMOID_NORMALIZED` (a sigmoid per output, normalized across outputs) and `MODIFIED_HUBER` (`(clip(s, -1, 1) + 1) / 2` per output, normalized, uniform for a row of zeros), the probabilities of scikit-learn's `SGDClassifier` with `log_loss` over more than two classes and with `modified_huber`. A `MODIFIED_HUBER` classifier's label is its largest score.
- **Optional operator outputs (`omle.ml` 0.3):** a registry output may be marked `required: false`, and a node gives every required output and any optional ones, each identified by its role (rule 17.7). `probability` is optional on Tree, TreeEnsemble, Linear, NeuralNetwork, NaiveBayes, KNN and SVM, as is Clustering's `scores`.
- **Function imports checked in full:** rule 2.2 applies to every expression, in composites too, and to a qualified name such as `omle.functions.add`, which used to pass without its namespace in `function_imports`; operator imports, and each operator against the registry (its name, required attributes and outputs), are checked in composites as well. A model that calls functions without importing their namespace, as omle-convert's Spark converter wrote them, no longer validates and is re-exported.
- **Decision values (`omle.ml` 0.3):** Linear and SVM gain an optional `score` output, the decision function of a classifier without probabilities (a RidgeClassifier, a LinearSVC, an SVC without Platt parameters); a binary one's label is `d > 0` (an SVM's `d >= 0`). KNN gains its `probability` output.
- **Cast takes several inputs (`omle.core` 0.4):** one Cast node casts several inputs to the same dtype, one output per input in order, so several inputs cast to one dtype take one node, not one each. A one-input Cast is unchanged.

### Changes in 0.6

The format moved from 0.2 to 0.6, the MINOR of the tool releases that read it (omle, omle-runtime, omle.js, omle-convert and omle-spark 0.6.x). A 0.2 model is refused and must be re-exported.

- **`ModelSchema` removed:** an input's features are `InputSpec.features`, and the targets are `OMLEModel.targets`. `Feature` has no `source`, since the input that holds it is its source, and its fields are renumbered. The feature of an `[N]` input is that input, so it needs no name or index.
- **Feature reading** is stated in full: missing, then invalid, then outlier, the result keeping the input's type; `INVALID_AS_MISSING` and `OUTLIER_AS_MISSING` continue through the missing policy; a matrix input is processed as a whole.
- **Data and precision:** `InputSpec.type` is the data the model takes (its training data's dtype), and a consumer converts supplied data to it. `Feature.type` is removed: the precision the model computes in is the graph's (operator type rules, a tree's FLOAT32 split thresholds rounding its inputs, Cast nodes where the source framework narrows or widens).
- **One output per operator (`omle.feature` 0.3):** an operator given several inputs writes one output holding their logical columns in order: StandardScaler, MinMaxScaler, RobustScaler, MaxAbsScaler, PowerTransformer, QuantileTransformer, Bucketizer, Discretizer, NormContinuous, OneHotEncoder (each column's indicator block side by side), OrdinalEncoder, LabelEncoder, Imputer, KNNImputer and Binarizer no longer write one output per input. With a single input the output keeps its shape; otherwise it is `[N, F]`. Imputer's inputs must share a dtype. Binarizer compares strictly (a value greater than its threshold gives 1), as scikit-learn and Spark ML do and as the runtimes always have.
- **Cast (`omle.core` 0.3):** numeric only, to FLOAT32, FLOAT64, INT32 or INT64 named in capitals; an integer type truncates toward zero, as numpy and Spark do (the runtimes used to round).
- **Null strings:** `StringList.null_indices` marks null strings. A null string is missing, and an empty string is an ordinary value. An encoder matches a null only to a null category (how a framework that learns missing as a category records it), and otherwise treats it as unseen. Text operators keep a null, tokenizers give no tokens for it, token and item lists skip it like padding, and NormDiscrete and MapValues read it as a missing input; `StringList` states every case.

### Changes in 0.2

The format and every namespace moved from 0.1 to 0.2. 0.2 tools read a 0.1 model with its 0.1 meaning (0.6 tools refuse both). Two things a 0.1 document can contain are read differently in 0.2, and a 0.1 document is rewritten on reading:

- `GaussianMixtureClustering.covariances` held each component's precision Cholesky factor for FULL (and for tied, written as FULL), which 0.2 keeps in `precisions_cholesky`, and for SPHERICAL each component's variance repeated across the features, `[K, F]` where 0.2 has `[K]`.
- `HashingVectorizer` without `hash_function` meant MurmurHash3 x86_32, seed 42, and the non-negative remainder (Spark's `HashingTF`).

Three statements of the 0.1 text were never what any 0.1 producer or consumer did, and 0.2 corrects them without a compatibility rule: `round` was described as rounding ties to even, but its only 0.1 producer (Spark SQL `ROUND`) and the 0.1 runtime round them away from zero; `mod` was described as the remainder of floor division, but its only 0.1 producer (Spark SQL `%` and `MOD`) and the 0.1 runtime take the remainder with the sign of the dividend; and `Tokenizer` was described as splitting on Unicode whitespace where Spark, its only source, splits on ASCII whitespace.

`map_values` took its default as a named parameter, which `Apply` cannot carry: its arguments are positional. In 0.2 an odd argument after the pairs is the default, and a missing `x` is handled by wrapping the call.

The rest of 0.2 is additive, or defines what 0.1 left open in the way its producers meant; a 0.2 consumer can give a 0.1 model better results than the 0.1 runtime did (NMF, LDA and the naive Bayes and Normalizer defaults followed scikit-learn and Spark only approximately there), never different ones by design.

- **Format:** the numeric precision rule (an `InputSpec` dtype is the precision the model computes in; FLOAT64 constants are never narrowed). `GaussianMixtureClustering.covariances` holds the covariances themselves, and gains `precisions_cholesky`, `factorization` and `probability_epsilon`. `GaussianNaiveBayes` variance epsilon defaults to 0.
- **Operators added:** `omle.feature/FeatureHasher`, `omle.ml/AssociationRules`; Clustering gains an optional scores output.
- **Operator attributes added:** LatentDirichletAllocation (`initial_doc_topic`, `max_doc_update_iter`, `mean_change_tol`, `phi_norm_epsilon`, `empty_document`, `digamma`), Normalizer (`p`, `zero_threshold`), NMF (`l1_reg`, `l2_reg`), KNNImputer (`distance_formula`), HashingVectorizer (`seed`, `index_rule`; `hash_function` now required), Tokenizer and RegexTokenizer (`lowercase`), PolynomialFeatures (`powers`, which the scikit-learn and Spark converters already wrote; `max_degree` is required only without it), SplineTransformer (`handle_missing`), KNN (`n_classes`; `task` and `p` are documented as the names models before 0.2 carry).
- **Meanings changed:** NMF is each row's exact non-negative least-squares code; case mapping is full Unicode, with Greek final sigma; `(?u)` token patterns match Unicode word characters.
- **Meanings defined where 0.1 left them open:** `Median` of an even count is the mean of the two middle values; a `KNNImputer` column with no training value imputes 0 under `keep_empty_features` and null otherwise; the `trim` function removes spaces (U+0020), as SQL `TRIM` does, and the `Trim` operator ASCII whitespace; `cast`, `div`, `floordiv` and `mod` by zero, and the date and distribution functions, are specified in full; the `LOGIT`, `PROBIT`, `CLOGLOG`, `CAUCHIT` and `LOGLOG` post-transforms apply the inverse of the link they name, so `PROBIT` is the standard normal CDF and `LOGIT` the sigmoid; `PolynomialFeatures` without `powers` generates scikit-learn's terms in scikit-learn's order, the constant once; a `MajorityVote` or `WeightedMajorityVote` tie goes to the smallest label; KNN's distance weights, ties and empty neighbourhoods follow scikit-learn, and a regressor predicts one column per target; a one-vs-one kernel SVM's label is the pairwise vote, and an SVM without Platt parameters gives its decision values as its second output; `SplineTransformer` extrapolates as scikit-learn does in each mode and drops each feature's last spline without bias; a `Derive` expression over a matrix is evaluated per column.
- **Functions added:** `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sinh`, `cosh`, `tanh`, `expm1`, `hypot`, `rint`, `replace`. `round` now rounds ties away from zero (`rint` rounds them to even).

The normative rule is documented on `format_version` in [`protobuf/omle.proto`](../protobuf/omle.proto).

The format is currently pre-1.0 and stabilizing toward a v1 release. Minor releases may still contain breaking changes before v1.

## Documents in This Directory

Hand-written documentation:

- [Composite scoping](composite-scoping.md) — name visibility at `CompositeNode` boundaries
- [Validation rules](validation-rules.md) — requirements for a conforming validator

Generated documentation:

- [`reference/`](reference/README.md) — per-operator and per-function reference generated from `registries/`

Generated reference documentation should not be edited directly.

Run:

```bash
python tools/gen_docs.py
```

to regenerate it after registry changes.

`tools/check_docs_current.py` verifies that generated documentation remains synchronized with the registry definitions.