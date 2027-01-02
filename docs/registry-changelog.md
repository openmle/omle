# Registry Changelog

What each version of the operator and function namespaces changed, grouped by the format release it first shipped with, newest first. The namespaces are versioned on their own (see [Versioning](README.md#versioning)): each namespace's current version is the `version` field of its file under [`registries/`](../registries), and its operators and functions are described in the [reference](reference/README.md). Format releases that changed no namespace are not listed; what they changed in the format is in the [Format changelog](format-changelog.md).

Each namespace version has a heading `### <namespace> <version>`. `tools/validate_registry.py` checks that every namespace's current version, and every operator's and function's `since`, has one, so a namespace's version is not bumped without its entry.

## Format 0.8

### omle.functions 0.3

- Functions added: `regex_matches`, `regex_replace`, `regex_extract` and `regex_split_part`, in one regular-expression dialect ([README.md](README.md#regular-expressions)); `like`; `ltrim`, `rtrim`, `lpad`, `rpad`; `find`, `starts_with`, `ends_with`, `contains`; `translate`; `initcap`.
- Date and time functions added: `year`, `quarter`, `month`, `day`, `day_of_week`, `day_of_year`, `week_of_year`, `hour`, `minute`, `second`; `date_add`, `add_months`, `date_diff`, `months_between`, `last_day`, `date_trunc`, `make_date`; `parse_date`, `parse_timestamp` with one date pattern dialect ([README.md](README.md#dates-and-times)); `to_date`, `to_timestamp`, `unix_seconds`, `from_unix_seconds`. A timestamp is read in UTC or a fixed offset (validation rule 12.10).
- An argument may be marked `literal` (validation rule 12.8): the patterns are, and the date functions' `zone` and `unit`.
- An argument may be marked `optional` (validation rule 12.11): it, and every argument after it, may be left out. `substring`'s `length` is: without it, the rest of the string, as every runtime already read a two-argument `substring`.
- The type rules `date`, `timestamp` and `float64`.
- `error_if(condition, message, x)`: a row error where condition holds ([README.md](README.md#row-errors)), and its null rule.
- `format_date(x, pattern[, zone])`: a date or timestamp written by a pattern in the date pattern dialect.
- `number_to_string(x, style)`: a number written as Java's `Double.toString` (`java_double`) or `Float.toString` (`java_float`) writes it.
- Functions added: `case_when(c1, v1, …, default)`, the value of the first true condition (a null condition is not true, as SQL's `CASE WHEN`; validation rule 12.13); `between(x, lo, hi)`; `nullif(x, y)`; `greatest(x1, x2, …)` and `least(x1, x2, …)`, nulls skipped. Each is as SQL defines it, and a shorthand for functions already in the registry.
- Math functions added: `atan2(y, x)`, `asinh`, `acosh`, `atanh`, `cbrt`.
- String functions added: `reverse`, `ascii`, `chr`, `substring_index`, `levenshtein`, `octet_length`, and `regex_count` / `regex_find`, in the regular-expression dialect (validation rule 12.9).
- The null rules `case_when`, `nullif` and `skip_nulls`.

### omle.text 0.3

- `StripAccents`: a text's NFKD decomposition without its combining marks (`mode = "unicode"`) or without its non-ASCII code points (`"ascii"`), as scikit-learn's `strip_accents`.
- `RegexTokenizer` takes `group`: a token is the text of the match's capturing group `k`, as scikit-learn's `token_pattern` with one capturing group.
- `CharNGram`: a text's character n-grams, of the whole text or within each word padded with spaces, as scikit-learn's `analyzer="char"` and `"char_wb"` make them.

### omle.ml 0.5

- `Tree` and `TreeEnsemble` have an optional output `leaf`: the number of the leaf each row reaches in each tree, the leaves numbered in preorder from 0 (Spark's `leafCol`).
- `KNN`'s `metric = 'haversine'` is defined: the great-circle distance between `[latitude, longitude]` rows in radians, as scikit-learn's. It was listed and never defined.

### omle.feature 0.5

- `OrdinalEncoder`, `OneHotEncoder`, `LabelEncoder`, `TargetEncoder` and `MapValues` take `on_unknown` and `on_missing`, `"default"` or `"error"`: `"error"` makes an unknown (or missing) value a row error, as Spark's `handleInvalid="error"` and scikit-learn's `handle_unknown="error"` raise. Validation rule 17.8.

## Format 0.7

### omle.core 0.5

- `TakeSlots` `names` are the slot names of its own inputs: a column's name in its value's `field_names` (`NodeOutput.field_names`, or a matrix input's feature names), and for an `[N]` value its one `field_names` entry if it gives one, else its name. Each name must occur exactly once among them. Slot names are not names in the scope, so other values may have columns of the same name; before, `names` were said to resolve uniquely "within the visible scope".

### omle.feature 0.4

- `KNNImputer` donor ties: among donors at equal distance, those with the lower training-row index come first, and NaN distances come after every finite one; the weighted mean sums the donors in that order, nearest first. (scikit-learn leaves ties to numpy's `np.argpartition`, which differs by platform.)
- `KNNImputer` in float32 with `distance_formula = 'expanded'`: which steps of the distance are computed in float64 and rounded, as scikit-learn's float32 `nan_euclidean_distances` does, and that every other step is in the node's precision. Neither was defined before.

### omle.ml 0.4

- `Linear` with `task_type = TRANSFORM` is a linear transform, `y = x · coefficientsᵀ + intercept`, not a model: its one output, `prediction`, has role `TRANSFORMED_VALUE` and no binding, and it has no `probability` or `score` output, no post-transform other than `IDENTITY`, and no `weight_covariances` or `noise_precision`. Its `prediction` output's role rule is the new `linear_task`: `PREDICTION`, or `TRANSFORMED_VALUE` for a transform.

## Format 0.6.1

### omle.core 0.4

- `Cast` takes several inputs, `xs`, and gives one output per input, `ys`, in order, all cast to its one `dtype`. A one-input Cast is unchanged.

### omle.ml 0.3

- Optional outputs: a registry output may be marked `required: false`, and a node gives every required output and any optional ones, each identified by its role. `probability` is optional on `Tree`, `TreeEnsemble`, `Linear`, `NeuralNetwork`, `NaiveBayes`, `KNN` and `SVM`, as is `Clustering`'s `scores`.
- `Linear` and `SVM` gain an optional `score` output, the decision values of a classifier without probabilities; a binary one's label is `d > 0` (an SVM's `d >= 0`).
- `KNN` gains its `probability` output.

## Format 0.6

### omle.core 0.3

- `Cast` is numeric only, to `FLOAT32`, `FLOAT64`, `INT32` or `INT64`, named in capitals; an integer dtype truncates toward zero, as numpy and Spark do (the runtimes used to round).

### omle.feature 0.3

- One output per operator: given several inputs, `StandardScaler`, `MinMaxScaler`, `RobustScaler`, `MaxAbsScaler`, `PowerTransformer`, `QuantileTransformer`, `Bucketizer`, `Discretizer`, `NormContinuous`, `OneHotEncoder` (each column's indicator block side by side), `OrdinalEncoder`, `LabelEncoder`, `Imputer`, `KNNImputer` and `Binarizer` write one output, `y`, holding their logical columns in order, where they wrote one output per input, `ys`.

## Format 0.2

### omle.core 0.2

- `Median` of an even number of inputs is the mean of the two middle values; its inputs all have one shape.
- A `MajorityVote` or `WeightedMajorityVote` tie goes to the smallest label, as in scikit-learn's hard `VotingClassifier`.
- A `Derive` expression whose first input is an `[N, F]` matrix is evaluated once per column.

### omle.feature 0.2

- Operator added: `FeatureHasher`.
- Attributes added: `LatentDirichletAllocation` (`initial_doc_topic`, `max_doc_update_iter`, `mean_change_tol`, `phi_norm_epsilon`, `empty_document`, `digamma`), `Normalizer` (`p`, `zero_threshold`), `NMF` (`l1_reg`, `l2_reg`), `KNNImputer` (`distance_formula`), `PolynomialFeatures` (`powers`; `max_degree` is required only without it), `SplineTransformer` (`handle_missing`).
- `NMF` is each row's exact non-negative least-squares code.
- Defined where 0.1 left them open: a `KNNImputer` column with no training value imputes 0 under `keep_empty_features` and null otherwise; `PolynomialFeatures` without `powers` generates scikit-learn's terms in scikit-learn's order, the constant once; `SplineTransformer` extrapolates as scikit-learn does in each mode and drops each feature's last spline without bias; `Normalizer` states its norms and leaves a zero-norm row unchanged.

### omle.ml 0.2

- Operator added: `AssociationRules`.
- `Clustering` gains an optional `scores` output: each component's posterior probability for a Gaussian mixture (role `PROBABILITY`), the distance to each center for prototype clustering (role `SCORE`).
- `KNN` gains `n_classes`, and documents `task` and `p` as the names models before 0.2 carry. Its distance weights, ties and empty neighbourhoods follow scikit-learn, and a regressor predicts one column per target.
- A one-vs-one kernel `SVM`'s label is the pairwise vote, and an SVM without Platt parameters gives its decision values as its second output.

### omle.text 0.2

- Attributes added: `HashingVectorizer` (`seed`, `index_rule`; `hash_function` is now required), `Tokenizer` and `RegexTokenizer` (`lowercase`).
- A 0.1 `HashingVectorizer` without `hash_function` meant MurmurHash3 x86_32, seed 42, and the non-negative remainder (Spark's `HashingTF`).
- Case mapping is full Unicode, with Greek final sigma; `(?u)` token patterns match Unicode word characters.
- `Tokenizer` splits on ASCII whitespace, as Spark does (0.1 said Unicode whitespace); `Trim` removes ASCII whitespace, and `NormalizeWhitespace` replaces each ASCII whitespace run with one space.

### omle.functions 0.2

- Functions added: `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sinh`, `cosh`, `tanh`, `expm1`, `hypot`, `rint`, `replace`.
- `round` rounds ties away from zero, as its only 0.1 producer (Spark SQL `ROUND`) and the 0.1 runtime did, where 0.1 said to even (`rint` rounds them to even); `mod` takes the remainder with the sign of the dividend, as Spark SQL `%` does, where 0.1 said floor division.
- `map_values` takes its default as an odd argument after the pairs, not as a named parameter, which `Apply` cannot carry.
- Defined where 0.1 left them open: `trim` removes spaces (U+0020), as SQL `TRIM` does; `cast`, `div`, `floordiv` and `mod` by zero, and the date and distribution functions.

## Format 0.1

### omle.core 0.1

- The first version.

### omle.feature 0.1

- The first version.

### omle.ml 0.1

- The first version.

### omle.text 0.1

- The first version.

### omle.functions 0.1

- The first version.
