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

An expression (a `Derive` node's computation, a user-defined function's body) is written as text:

```text
ln1p(prepare_amount_slots)
if(amount > 1000.0 AND country IN ('DE', 'FR'), log(amount), 0.0)
case_when(score >= 0.9, 'A', score >= 0.7, 'B', 'C')
```

Operators are calls to `omle.functions` (`a + b` is `add(a, b)`); every other function is called by name. The syntax, its literals and how names resolve are in [Expression Syntax](expression-syntax.md).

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

- [`omle.functions`](reference/functions/omle.functions.md) — arithmetic, comparison, logical, math (including trigonometric and hyperbolic functions, `expm1`, `hypot`, and both rounding rules: `round` ties away from zero, `rint` ties to even), conditional, null handling, string (including `replace`, the regular-expression functions, `like`, trimming, padding, searching and `translate`), date and time (calendar parts, date arithmetic, truncation and parsing, in UTC or a fixed offset), type conversion, and value mapping

### Regular Expressions

`regex_matches`, `regex_replace`, `regex_extract` and `regex_split_part` take a pattern in one dialect, defined here, so a pattern means the same in every runtime. It is close to Java's and Python's, the engines models come from, but fixes a meaning where those and ECMAScript or RE2, which runtimes may be built on, differ: a converter translates a framework's pattern into it (or refuses it), and a runtime translates it for its engine. A pattern is a literal (validation rule 12.8), and one outside the dialect makes the model invalid (12.9).

A pattern and the text it is matched against are sequences of Unicode code points, not bytes.

| Syntax | Meaning |
|---|---|
| a character other than `\ . ^ $ \| ? * + ( ) [ ] { }` | itself |
| `\` followed by one of `\ . ^ $ \| ? * + ( ) [ ] { } /` | that character (and `\-` inside a class) |
| `\t` `\n` `\r` `\f` | tab, line feed, carriage return, form feed |
| `.` | any code point but line feed (U+000A), as in Python and RE2 (Java and ECMAScript also leave out carriage return and other line terminators) |
| `[...]`, `[^...]` | a class, and its complement: characters, ranges `a-z` by code point, and the escapes in this table; a `-` first or last is itself, and `[` and `]` inside a class are written `\[` and `\]` (Java nests classes, and gives `&&` a meaning, which are not in the dialect) |
| `\d` `\w` `\s`, `\D` `\W` `\S` | a digit `[0-9]`, a word character `[A-Za-z0-9_]`, whitespace `[ \t\n\r\f]` and vertical tab (U+000B), and their complements: ASCII, as Java's and Python's `re.ASCII` (ECMAScript's `\s` is Unicode whitespace, RE2's leaves out vertical tab) |
| `^`, `$` | the start of the text; its end, or just before a final line feed, as in Java and Python (ECMAScript and RE2: the end alone) |
| `\b`, `\B` | a word boundary (a `\w` character on one side, a `\W` character or the text's start or end on the other), and not one |
| `*` `+` `?` `{n}` `{n,}` `{n,m}` | repetition, greedy; followed by `?`, lazy |
| `(...)`, `(?:...)` | a group, numbered from 1 by its opening parenthesis; a group that is not numbered |
| `a\|b` | either |
| `(?i)`, `(?u)`, `(?iu)` at the start | `i`: case-insensitive, by Unicode simple case folding (Java folds ASCII alone unless `UNICODE_CASE`); `u`: Unicode classes, `\d` a decimal digit (Nd), `\w` a code point that is alphanumeric or `_` (Python's `str.isalnum`), `\s` whitespace (Python's `str.isspace`), and `\b` by them (Python's default for a string pattern; Java's `(?U)`) |

Matching is leftmost, and among the ways to match there, the first in backtracking order: the first alternative, as many repetitions as can still match (as few, lazily). Java, Python, ECMAScript and RE2 (leftmost-first) all choose that match.

Not in the dialect: backreferences, lookahead and lookbehind, possessive quantifiers and atomic groups, named groups, `\p{...}` classes, `\v`, `\A` `\z` `\Z`, and inline flags anywhere but at the start.

### Dates and Times

A DATE value is a number of days since 1970-01-01, and a TIMESTAMP value an instant, the number of milliseconds since 1970-01-01T00:00:00Z (`DataType` in [`omle.proto`](../protobuf/omle.proto)); in an expression each is that number, and null is NaN, as for any number. The calendar is the proleptic Gregorian one, without leap seconds. A runtime that takes a language's own date and time values as input (numpy's `datetime64`, Java's `LocalDate` and `Instant`) converts them to these numbers, rounding a finer timestamp down to a millisecond.

A function that reads a timestamp as a calendar date and time of day (`year` … `second`, `months_between`, `date_trunc`, `parse_timestamp`, `to_date`, `to_timestamp`) does so in a time zone, its `zone` argument: `"UTC"`, the default, or a fixed offset from it, `"+HH:MM"` or `"-HH:MM"` up to 18:00. Named zones, whose offset changes with daylight saving, are not in this version: a converter whose framework reads timestamps in one (Spark's session time zone) refuses the model, unless the zone is UTC or told to be a fixed offset.

`parse_date` and `parse_timestamp` read a string by a pattern in one dialect, defined here, close to Java's `DateTimeFormatter` (Spark's) and the same in every runtime. A pattern is a literal (validation rule 12.8), and one outside the dialect makes the model invalid (12.10).

| Pattern | Reads |
|---|---|
| `yyyy` | a year, four digits |
| `yy` | a year, two digits: 2000 to 2099 |
| `MM`, `M` | a month, 01 to 12: two digits; one or two |
| `dd`, `d` | a day of the month, two digits; one or two |
| `HH`, `H` | an hour, 00 to 23 |
| `mm`, `m` | a minute, 00 to 59 |
| `ss`, `s` | a second, 00 to 59 |
| `S` to `SSSSSSSSS` | a fraction of a second, one digit to as many digits as letters (`SSS` reads `.1`, `.12` and `.123`); past milliseconds it is truncated |
| `XXX`, `XX` | an offset: `Z`, or `+HH:MM` / `-HH:MM`; `Z`, or `+HHMM` / `-HHMM` |
| `'text'`, `''` | that text; a single quote |
| a character that is not an ASCII letter | itself |

Any other ASCII letter is not in the dialect; quote it to read it as text. The whole string must match the pattern, and the fields must make a day and time that exist (not February 30, not hour 24); otherwise the result is null.

`format_date` writes by the same patterns: `yyyy` the year with at least four digits (and `-` before a negative one), `yy` its last two; `MM`, `dd`, `HH`, `mm`, `ss` two digits, and `M`, `d`, `H`, `m`, `s` as few as the value needs; `S` to `SSSSSSSSS` the fraction of the second's first digits, as many as letters (zeros past milliseconds); `XXX` `Z` at offset zero and `+HH:MM` / `-HH:MM` otherwise, `XX` `Z` or `+HHMM`; quoted text, and any other character, itself. Java's `yyyy` agrees for the years 1 to 9999; outside them it writes the year of the era (year 0 as `0001`, year -5 as `0006`) and a `+` before a year past 9999 (`+12345`).

Without a pattern, or with the empty one, a string is read in the ISO form, the code points up to U+0020 around it left out first:

- `parse_timestamp`: `yyyy`, `yyyy-M` or `yyyy-M-d` (one or two digits each), then optionally `T` or a space and a time: `H`, `H:m` or `H:m:s`, the last optionally followed by `.` and up to nine digits of a fraction (`10:00:00.` is 10:00:00). Only after the seconds, an offset may follow, with or without code points up to U+0020 before it: `Z`, `UTC`, or `+H`, `+HH`, `+HH:MM` or `+HHMM` (or with `-`). So `10:00:00 +05:30` and `10:00:00.5Z` have an offset, and `10:00Z` does not parse.
- `parse_date`: `yyyy`, `yyyy-M` or `yyyy-M-d`; after a whole `yyyy-M-d`, a space or `T` may follow, and then anything, which is not read (`2024-01-05 10:00 +05:30` and `2024-01-05T` are 2024-01-05; `2024-01-05x` and `2024-01 x` do not parse).

A part left out is its least value. This is what Spark's CAST of a string to a timestamp and to a date reads, but for named time zones in the text.

## Row Errors

Some models refuse an input: Spark's `StringIndexer` with `handleInvalid="error"` and scikit-learn's encoders with `handle_unknown="error"` raise on a category they never saw, and Spark's ANSI-mode `CAST` on a malformed string. A model keeps that behaviour with a **row error**: the row's input is not one the model accepts. It is raised by an `omle.feature` encoder whose `on_unknown` or `on_missing` is `"error"`, and by the function `error_if`.

A row error is not a value:

- It belongs to one row. Every operator and function is row-wise, so the same value of another row is unaffected.
- No operator or function consumes it: a node output, or an expression, that reads a value in error for a row is in error for that row too. Of the functions, `if` looks only at the branch it takes for the row, `case_when` only at its conditions up to the first that is true and the value it selects, and `coalesce` only at its arguments up to the first that is not null; a row error in an argument a function does not look at is not one. Every other function looks at all its arguments.
- An output of the model is in error for a row when the value it is bound to is.

A runtime must not return a value for an output in error. By default it fails the call, as Spark and scikit-learn do, and reports at least the first row in error (its index in the batch), the node that raised the error, and its reason (the encoder's value, or `error_if`'s message). A runtime may also let the caller ask for per-row results, where an output in error is null for that row and the row's error is reported with it. Only errors in values the requested outputs depend on count: a runtime need not compute the others, and must not report errors from them.

A runtime that does not implement row errors must refuse a model that can raise one (that calls `error_if` or sets `on_unknown` or `on_missing` to `"error"`), rather than score it without them.

## Versioning

OMLE uses three independently versioned axes:

- **Format version** (`ModelMetadata.format_version`) — the wire format. Its current value is stated once, in the header of [`omle.proto`](../protobuf/omle.proto) (`// Format version: …`), and moves only when `omle.proto` changes.
- **Namespace versions** (`NamespaceImport.version`) — operator and function sets, one version per namespace, stated in the `version` field of each namespace file under [`registries/`](../registries), and what each version changed in the [Registry changelog](registry-changelog.md). Adding an operator bumps its namespace and leaves the format version unchanged.
- **Producer version** (`ModelMetadata.producer_version`) — the release of the tool that produced the model and may move with every tool release.

Before 1.0 (MAJOR 0), each MINOR may change anything, field numbers included. 0.8 is the oldest MINOR the format reads: 0.8 stores expressions as text, where an older document has trees, in the same fields. A tool refuses a document declaring an older MINOR, or another MAJOR, whatever verification cases it carries: decoded against these field numbers, its values can be dropped or land in the wrong fields without an error. Such a model is re-exported with a current converter.

Otherwise compatibility is determined by evidence before declaration. A model containing verification cases records what its producer computed. A consumer that reproduces those outputs has demonstrated that it can read the model correctly and should not reject it solely because of the declared version.

When a model contains no verification cases, the declared version becomes the primary compatibility signal:

- **An older MINOR, newer tool** (back to 0.8): read with its original meaning, without a warning. A MINOR that changes what an older document's content means defines how such a document is read, and every consumer applies that rule.
- **A newer MINOR, older tool:** the tool says so, because the document may use fields it cannot see, and it then loads the model or refuses it as it chooses.
- **Another MAJOR, or a MINOR older than 0.8:** not compatible.

The normative rule is documented on `format_version` in [`protobuf/omle.proto`](../protobuf/omle.proto).

The format is currently pre-1.0 and stabilizing toward a v1 release. Minor releases may still contain breaking changes before v1.

What each format version changed is in the [Format changelog](format-changelog.md).

## Documents in This Directory

Hand-written documentation:

- [Name scoping](name-scoping.md) — name visibility and resolution, in the top-level scope and at `CompositeNode` boundaries, and field references
- [Expression syntax](expression-syntax.md) — the text an expression is stored as: its grammar, literals, operators and name resolution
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