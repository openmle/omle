# omle.feature — Operators

_Feature preprocessing operators for OMLE._

**Registry version:** 0.5

## Operators

| Operator | Category | Kind | Summary |
|----------|----------|------|---------|
| [`StandardScaler`](#standardscaler) | scaling | generic | Standardize numeric inputs using fitted mean and scale values. |
| [`MinMaxScaler`](#minmaxscaler) | scaling | generic | Rescale numeric inputs into a configured target range. |
| [`RobustScaler`](#robustscaler) | scaling | generic | Scale numeric inputs using fitted robust center and scale statistics. |
| [`MaxAbsScaler`](#maxabsscaler) | scaling | generic | Scale numeric inputs by the fitted maximum absolute value per feature. |
| [`Normalizer`](#normalizer) | scaling | generic | Divide each row by its l1, l2, max or general p-norm over the combined logical feature space. |
| [`PowerTransformer`](#powertransformer) | scaling | generic | Apply a fitted power transform independently to numeric feature inputs. |
| [`QuantileTransformer`](#quantiletransformer) | scaling | generic | Apply a fitted quantile-based transform independently to numeric feature inputs. |
| [`Bucketizer`](#bucketizer) | binning | generic | Map numeric inputs to ordinal bucket indices feature-wise. |
| [`Discretizer`](#discretizer) | binning | generic | Map numeric inputs to configured values according to interval bins. |
| [`NormContinuous`](#normcontinuous) | normalization | generic | Apply feature-wise piecewise linear normalization using ordered breakpoints. |
| [`SplineTransformer`](#splinetransformer) | basis_expansion | generic | Expand numeric features into B-spline basis features. |
| [`OneHotEncoder`](#onehotencoder) | encoding | generic | Map one or more categorical input columns to binary indicator matrices, one per logical input column or all of them side by side. |
| [`OrdinalEncoder`](#ordinalencoder) | encoding | generic | Map one or more categorical input columns to ordinal indices or precomputed numeric lookup values. |
| [`LabelEncoder`](#labelencoder) | encoding | generic | Map one or more nominal label inputs to integer identifiers. |
| [`NormDiscrete`](#normdiscrete) | encoding | generic | Map a column to a binary indicator for equality with one target value. |
| [`MapValues`](#mapvalues) | lookup | generic | Map input values to output values by exact-match lookup. |
| [`TargetEncoder`](#targetencoder) | encoding | generic | Map one or more categorical input columns to precomputed target-encoding values. |
| [`LabelBinarizer`](#labelbinarizer) | encoding | generic | Binarize labels in a one-vs-all fashion. |
| [`MultiLabelBinarizer`](#multilabelbinarizer) | encoding | generic | Convert per-row label sets to a binary indicator matrix. |
| [`FeatureHasher`](#featurehasher) | encoding | generic | Hash numeric, boolean and string columns into a fixed-width feature vector. |
| [`PolynomialFeatures`](#polynomialfeatures) | basis_expansion | generic | Generate polynomial and interaction features from the flattened numeric feature space. |
| [`TruncatedSVD`](#truncatedsvd) | dimensionality_reduction | generic | Project the flattened numeric feature space to a lower-dimensional latent space using fitted truncated singular vectors. |
| [`FastICA`](#fastica) | dimensionality_reduction | generic | Project the flattened numeric feature space to independent components using a fitted ICA transform. |
| [`FactorAnalysis`](#factoranalysis) | dimensionality_reduction | generic | Project the flattened numeric feature space to latent factors using a fitted factor analysis transform. |
| [`KernelPCA`](#kernelpca) | dimensionality_reduction | generic | Project the flattened numeric feature space to a lower-dimensional latent space using a fitted kernel PCA transform. |
| [`SparsePCA`](#sparsepca) | dimensionality_reduction | generic | Project the flattened numeric feature space to sparse latent components using a fitted sparse PCA transform. |
| [`NMF`](#nmf) | dimensionality_reduction | generic | Non-negative coding against fixed NMF components: each row's non-negative least-squares solution, with optional l1 and l2 penalties. |
| [`LatentDirichletAllocation`](#latentdirichletallocation) | topic_modeling | generic | Project the flattened document-term feature space to document-topic features using a fitted latent Dirichlet allocation transform. |
| [`Imputer`](#imputer) | missing | generic | Replace missing values in one or more inputs with configured fitted fill values. |
| [`Binarizer`](#binarizer) | threshold | generic | Convert numeric inputs to binary indicator values using per-column thresholds. |
| [`MissingIndicator`](#missingindicator) | missing | generic | Generate binary indicators for missing values across the logical feature space. |
| [`KNNImputer`](#knnimputer) | missing | generic | Impute missing numeric values using nearest neighbors from the fitted training data. |

---

## StandardScaler

**Category:** scaling  ·  **Since:** 0.1  ·  **Kind:** generic

Standardize numeric inputs using fitted mean and scale values.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | logical_columns(xs) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `mean` | tensor_like | no |  |  | Per-feature centering values. Omitted when the source transformer disabled centering (Spark withMean=false, sklearn with_mean=False); consumers then skip centering. |
| `scale` | tensor_like | no |  |  | Per-feature scaling values. Omitted when the source transformer disabled scaling (Spark withStd=false, sklearn with_std=False); consumers then skip scaling. |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- mean and scale, when present, must be numeric tensors compatible with F.
- Scaling is applied independently to each logical input column.

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.StandardScaler; pyspark.ml.feature.StandardScaler.
- Coverage notes: exact for fitted inference parameters mean and scale.
- Lowering notes: multiple logical input columns may be supplied either as one matrix or as mixed column and matrix inputs.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## MinMaxScaler

**Category:** scaling  ·  **Since:** 0.1  ·  **Kind:** generic

Rescale numeric inputs into a configured target range.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | logical_columns(xs) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `data_min` | tensor_like | yes |  |  |
| `data_max` | tensor_like | yes |  |  |
| `feature_range_min` | float | no | 0.0 |  |
| `feature_range_max` | float | no | 1.0 |  |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- data_min and data_max must be numeric tensors compatible with F.
- Scaling is applied independently to each logical input column.

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.MinMaxScaler; pyspark.ml.feature.MinMaxScaler.
- Coverage notes: exact for fitted inference parameters data_min, data_max, and feature range.
- Lowering notes: multiple logical input columns may be supplied either as one matrix or as mixed column and matrix inputs.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## RobustScaler

**Category:** scaling  ·  **Since:** 0.1  ·  **Kind:** generic

Scale numeric inputs using fitted robust center and scale statistics.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | logical_columns(xs) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `center` | tensor_like | yes |  |  |
| `scale` | tensor_like | yes |  |  |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- center and scale must be numeric tensors compatible with F.
- Scaling is applied independently to each logical input column.

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.RobustScaler.
- Coverage notes: exact for fitted inference parameters center and scale.
- Lowering notes: no direct built-in Spark ML, PMML, or category_encoders equivalent is assumed.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## MaxAbsScaler

**Category:** scaling  ·  **Since:** 0.1  ·  **Kind:** generic

Scale numeric inputs by the fitted maximum absolute value per feature.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | logical_columns(xs) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `scale` | tensor_like | yes |  |  |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- scale must be a numeric tensor compatible with F.
- Scaling is applied independently to each logical input column.

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.MaxAbsScaler; pyspark.ml.feature.MaxAbsScaler.
- Coverage notes: exact for fitted inference parameter scale.
- Lowering notes: multiple logical input columns may be supplied either as one matrix or as mixed column and matrix inputs.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## Normalizer

**Category:** scaling  ·  **Since:** 0.1  ·  **Kind:** generic

Divide each row by its l1, l2, max or general p-norm over the combined logical feature space.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | matrix(n_rows=N,n_cols=num_logical_input_columns) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `norm` | string | no | l2 | `l1`, `l2`, `max` | The norm, when p is absent: l1 = sum |x|, l2 = sqrt(sum x^2), max = max |x|. |
| `p` | float | no |  |  | A general p-norm, (sum |x|^p)^(1/p), for p >= 1; +infinity is the max norm. Overrides norm when present. |
| `zero_threshold` | float | no | 0.0 |  | A row whose norm is 0, or below this value, is left unchanged instead of divided. scikit-learn uses 10 * float64 epsilon (2.220446049250313e-15); Spark uses 0. |

### Validation Rules

- Each input in xs must have leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator first forms the flattened feature vector of width F for each row, then applies row normalization across that full vector.
- The output matrix y has shape [N, F].
- p, when present, must be >= 1 or +infinity.
- Each row's norm: if p is present, (sum_f |x_f|^p)^(1/p), with p = 1 the sum of |x_f|, p = 2 the square root of the sum of x_f^2, and p = +infinity the largest |x_f|; otherwise as norm names.
- If the norm is 0 or less than zero_threshold, the row is output unchanged; otherwise every value is divided by the norm.

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.Normalizer (norm; zero_threshold = 10 * float64 epsilon); pyspark.ml.feature.Normalizer (p, or norm for p = 1, 2, infinity; zero_threshold = 0).
- Coverage notes: exact for row-wise normalization semantics.
- Lowering notes: the operator flattens all logical input columns into one feature vector per row before applying the selected norm.

---

## PowerTransformer

**Category:** scaling  ·  **Since:** 0.1  ·  **Kind:** generic

Apply a fitted power transform independently to numeric feature inputs.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | logical_columns(xs) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `method` | string | yes |  | `box_cox`, `yeo_johnson` |
| `lambdas` | tensor_like | yes |  |  |
| `standardize` | bool | no | True |  |
| `mean` | tensor_like | no |  |  |
| `scale` | tensor_like | no |  |  |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- lambdas must provide a floating-point tensor compatible with F.
- If standardize = true, mean and scale must both be present and compatible with F.
- If standardize = false, mean and scale must be absent or ignored.
- If method = 'box_cox', all input values must be strictly positive.
- The power transform is applied feature-wise using the fitted lambda values.
- If standardize = true, the transformed values are standardized using the fitted mean and scale.

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.PowerTransformer.
- Coverage notes: exact for fitted inference parameters of Box-Cox and Yeo-Johnson transforms.
- Lowering notes: only fitted inference parameters are exported; training-time estimation details are not represented.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## QuantileTransformer

**Category:** scaling  ·  **Since:** 0.1  ·  **Kind:** generic

Apply a fitted quantile-based transform independently to numeric feature inputs.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | logical_columns(xs) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `quantiles` | tensor_like | yes |  |  |
| `references` | tensor_like | yes |  |  |
| `output_distribution` | string | yes |  | `uniform`, `normal` |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- quantiles must provide a floating-point tensor of shape [Q, F] or equivalent compatible form.
- references must provide a floating-point tensor of shape [Q].
- Q must be >= 2.
- Each logical input column is transformed independently using the fitted quantile landmarks and references.
- If output_distribution = 'uniform', the output is the interpolated cumulative probability.
- If output_distribution = 'normal', the output is the inverse-normal transform of the interpolated cumulative probability.

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.QuantileTransformer.
- Coverage notes: exact for fitted inference parameters quantiles, references, and output distribution.
- Lowering notes: only fitted quantile landmarks and references are exported; training-time sampling details are not represented.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## Bucketizer

**Category:** binning  ·  **Since:** 0.1  ·  **Kind:** generic

Map numeric inputs to ordinal bucket indices feature-wise.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | int64 | logical_columns(xs) | ORDINAL |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `boundaries` | tensor_like | yes |  |  |
| `boundary_offsets` | tensor_like | yes |  |  |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- boundaries must provide a rank-1 tensor containing concatenated boundary lists across logical input columns.
- boundary_offsets must provide an integer tensor of shape [F + 1].
- For logical input column j, its boundary list is boundaries[boundary_offsets[j] : boundary_offsets[j + 1]].
- Bucketization is applied independently to each logical input column.

### Converter Notes

- Equivalent source operators: pyspark.ml.feature.Bucketizer; sklearn.preprocessing.KBinsDiscretizer with ordinal encoding.
- Coverage notes: exact for bucket-index style inference.
- Lowering notes: Supports one matrix with multiple columns, multiple single-column inputs, or mixed input forms.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## Discretizer

**Category:** binning  ·  **Since:** 0.1  ·  **Kind:** generic

Map numeric inputs to configured values according to interval bins.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | same_type(attr:output_dtype) | logical_columns(xs) | derived_from_input_and_operator |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `bin_left` | tensor_like | yes |  |  |
| `bin_right` | tensor_like | yes |  |  |
| `left_closed` | tensor_like | yes |  |  |
| `right_closed` | tensor_like | yes |  |  |
| `bin_values` | tensor_like | yes |  |  |
| `bin_offsets` | tensor_like | yes |  |  |
| `default_value` | scalar | no |  |  |
| `map_missing_to` | scalar | no |  |  |
| `output_dtype` | string | yes |  |  |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- bin_left, bin_right, left_closed, right_closed, and bin_values must provide concatenated interval definitions across logical input columns.
- bin_offsets must provide an integer tensor of shape [F + 1].
- For logical input column j, its interval definitions are sliced by bin_offsets[j] : bin_offsets[j + 1].
- Within each logical input column, intervals should be non-overlapping.
- For each input value, the first matching interval for that logical input column determines the output.
- If no interval matches, default_value is used when present; otherwise the result is missing.
- If map_missing_to is present, missing input values map to that value.

### Converter Notes

- Equivalent source operators: PMML Discretize; sklearn.preprocessing.KBinsDiscretizer only for partial interval-binning analogies.
- Coverage notes: exact for interval-to-value lookup semantics, including default and missing mapping.
- Lowering notes: Use Bucketizer instead when only ordinal bin indices are needed.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## NormContinuous

**Category:** normalization  ·  **Since:** 0.1  ·  **Kind:** generic

Apply feature-wise piecewise linear normalization using ordered breakpoints.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | logical_columns(xs) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `orig_points` | tensor_like | yes |  |  |
| `norm_points` | tensor_like | yes |  |  |
| `point_offsets` | tensor_like | yes |  |  |
| `outlier_treatment` | string | no | as_is | `as_is`, `as_missing_values`, `as_extreme_values` |
| `map_missing_to` | scalar | no |  |  |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- orig_points and norm_points must provide rank-1 tensors containing concatenated breakpoint definitions across all logical input columns.
- point_offsets must provide an integer tensor of shape [F + 1].
- For logical input column j, its breakpoint pairs are defined by orig_points[point_offsets[j] : point_offsets[j + 1]] and norm_points[point_offsets[j] : point_offsets[j + 1]].
- orig_points and norm_points must have the same total length.
- Each logical input column must have at least two breakpoint pairs.
- Within each logical input column, orig_points must be strictly increasing.
- If outlier_treatment = 'as_is', values below the first orig_point extrapolate linearly using the first segment and values above the last orig_point extrapolate linearly using the last segment.
- If outlier_treatment = 'as_extreme_values', values below the first orig_point map to the first norm_point and values above the last orig_point map to the last norm_point.
- If outlier_treatment = 'as_missing_values', values outside the breakpoint range are treated as missing values.
- If an input value is missing and map_missing_to is present, the output is map_missing_to.
- If an input value is missing and map_missing_to is absent, the output is missing.
- If outlier_treatment = 'as_missing_values' and an outlier is encountered, map_missing_to is used when present; otherwise the output is missing.
- For an input value between two adjacent orig_points, output is computed by linear interpolation between the corresponding norm_points.

### Converter Notes

- Equivalent source operators: PMML NormContinuous.
- Coverage notes: exact for PMML piecewise linear interpolation semantics, including missing-value and outlier-treatment behavior.
- Lowering notes: Supports one matrix with multiple columns, multiple single-column inputs, or mixed input forms.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## SplineTransformer

**Category:** basis_expansion  ·  **Since:** 0.1  ·  **Kind:** generic

Expand numeric features into B-spline basis features.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | derived_from_input_and_operator | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `knots` | tensor_like | yes |  |  |  |
| `degree` | int | yes |  |  |  |
| `include_bias` | bool | no | True |  |  |
| `extrapolation` | string | no | constant | `error`, `constant`, `linear`, `continue`, `periodic` |  |
| `handle_missing` | string | no | error | `error`, `zeros` | Since 0.2. A missing value's splines: null (error), or 0 (zeros). |

### Validation Rules

- Each input in xs must have leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- knots must provide a floating-point tensor compatible with the fitted spline basis definition.
- degree must be >= 0.
- The spline basis is evaluated feature-wise using the fitted knot vectors.
- Output feature count is determined by the fitted knots, degree, number of logical input columns, and include_bias.
- knots is [n_t, F]: each feature's augmented knot vector t (scikit-learn's BSpline.t), the fitted range [t[degree], t[n_t - degree - 1]].
- Each feature gives n = n_t - degree - 1 B-splines (periodic: n - degree, its first degree splines adding the wrapped ones), evaluated as scipy's BSpline is; include_bias = false drops each feature's last spline.
- Outside the fitted range: constant sets the first (below) or last (above) degree columns to their values at the boundary and the rest to 0; linear sets the first (last) degree columns, degree + 1 of them for degree <= 1, to their boundary value plus the distance times their derivative there, the rest 0; continue extends the end polynomials; periodic maps x into the range by its period; error gives null.

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.SplineTransformer.
- Coverage notes: exact for fitted spline basis inference semantics.
- Lowering notes: The operator preserves sklearn-compatible basis ordering.

---

## OneHotEncoder

**Category:** encoding  ·  **Since:** 0.1  ·  **Kind:** generic

Map one or more categorical input columns to binary indicator matrices, one per logical input column or all of them side by side.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, string_tensor, integer_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule | Domain Rule |
|------|----------|-----------|------------|--------------------|-----------|-------------|
| `y` | yes | same_type(attr:output_dtype) | derived_from_input_and_operator | FLAG |  | binary_0_1 |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `categories` | tensor_like | yes |  |  |  |
| `category_offsets` | tensor_like | yes |  |  |  |
| `output_dtype` | string | no | FLOAT32 | `FLOAT32`, `FLOAT64`, `INT32`, `INT64` |  |
| `on_unknown` | string | no | default | `default`, `error` | What a value that matches no category of its column gives: 'default', what the operator's other rules say (a default value, a missing value); 'error', a row error (README.md, Row Errors). omle.feature 0.5. |
| `on_missing` | string | no | default | `default`, `error` | What a missing value gives: 'default', what the operator's other rules say (a default value, a missing value); 'error', a row error (README.md, Row Errors). omle.feature 0.5. |

### Validation Rules

- Each input in xs must have leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y has shape [N, K_0 + ... + K_(F-1)]: the indicator block of each logical input column, side by side in column order.
- categories must provide a rank-1 tensor containing the concatenated category vocabulary across all logical input columns.
- category_offsets must provide an integer tensor of shape [F + 1].
- For logical input column j, its category list is categories[category_offsets[j] : category_offsets[j + 1]].
- Each logical input column j is encoded independently into a binary indicator block of width K_j = category_offsets[j+1] - category_offsets[j].
- If on_unknown is 'error', a value that matches no category of its column is a row error (README.md, Row Errors), whatever default the other attributes give; a missing value is not unknown.
- If on_missing is 'error', a missing value is a row error, unless the categories (or keys) include the missing value itself, when it matches it.
- on_unknown and on_missing need an import of omle.feature 0.5 or later (validation rule 17.8).

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.OneHotEncoder; pyspark.ml.feature.OneHotEncoder; category_encoders.OneHotEncoder.
- Coverage notes: exact for fitted one-hot category lookup; each logical input column produces its own indicator block, side by side in the one output.
- Lowering notes: For single-column encoding, category_offsets typically has shape [2]. Use tensor_ref for large shared vocabularies and inline tensor for small local vocabularies.
- Lowering notes: several categorical columns held in one rank-2 tensor (such as a multi-column OrdinalEncoder's single output) can be read whole: each of its columns is a logical input column, with no need to split it into rank-1 tensors first.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## OrdinalEncoder

**Category:** encoding  ·  **Since:** 0.1  ·  **Kind:** generic

Map one or more categorical input columns to ordinal indices or precomputed numeric lookup values.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, string_tensor, integer_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | int64_if_attr_absent_else_same_type(encoded_values) | logical_columns(xs) | ORDINAL_if_attr_absent_else_CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `categories` | tensor_like | yes |  |  |  |
| `category_offsets` | tensor_like | yes |  |  |  |
| `encoded_values` | tensor_like | no |  |  |  |
| `default_values` | tensor_like | no |  |  |  |
| `on_unknown` | string | no | default | `default`, `error` | What a value that matches no category of its column gives: 'default', what the operator's other rules say (a default value, a missing value); 'error', a row error (README.md, Row Errors). omle.feature 0.5. |
| `on_missing` | string | no | default | `default`, `error` | What a missing value gives: 'default', what the operator's other rules say (a default value, a missing value); 'error', a row error (README.md, Row Errors). omle.feature 0.5. |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- categories must provide a rank-1 tensor containing the concatenated category vocabulary across all logical input columns.
- category_offsets must provide an integer tensor of shape [F + 1].
- For logical input column j, its category list is categories[category_offsets[j] : category_offsets[j + 1]].
- If encoded_values is absent, each logical input column is encoded independently using the zero-based local category index within that column.
- If encoded_values is present, encoded_values must provide a numeric tensor aligned one-to-one with categories and having the same total logical length as categories.
- If encoded_values is present, each known category maps to its corresponding entry in encoded_values instead of its ordinal index.
- If default_values is present, default_values must provide a numeric tensor of shape [F] giving the per-feature fallback for unseen categories.
- If default_values is present, encoded_values must also be present.
- If encoded_values is present and an unseen category is encountered for logical input column f, default_values[f] is used when default_values is present; otherwise the result is missing or follows the runtime unknown-category policy.
- If on_unknown is 'error', a value that matches no category of its column is a row error (README.md, Row Errors), whatever default the other attributes give; a missing value is not unknown.
- If on_missing is 'error', a missing value is a row error, unless the categories (or keys) include the missing value itself, when it matches it.
- on_unknown and on_missing need an import of omle.feature 0.5 or later (validation rule 17.8).

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.OrdinalEncoder; pyspark.ml.feature.StringIndexer as the closest Spark ML analogue; category_encoders.OrdinalEncoder.
- Coverage notes: exact for fitted category lookup tables; Spark StringIndexer ordering policies may require converter-specific preprocessing.
- Lowering notes: Supports one matrix with multiple columns, multiple single-column inputs, or mixed input forms. Without encoded_values, this matches standard ordinal encoding semantics. With encoded_values, this operator performs per-category numeric lookup using the same category tables.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## LabelEncoder

**Category:** encoding  ·  **Since:** 0.1  ·  **Kind:** generic

Map one or more nominal label inputs to integer identifiers.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, string_tensor, integer_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | int64 | logical_columns(xs) | NOMINAL |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `labels` | tensor_like | yes |  |  |  |
| `label_offsets` | tensor_like | yes |  |  |  |
| `on_unknown` | string | no | default | `default`, `error` | What a value that matches no label gives: 'default', what the operator's other rules say (a default value, a missing value); 'error', a row error (README.md, Row Errors). omle.feature 0.5. |
| `on_missing` | string | no | default | `default`, `error` | What a missing value gives: 'default', what the operator's other rules say (a default value, a missing value); 'error', a row error (README.md, Row Errors). omle.feature 0.5. |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- labels must provide a rank-1 tensor containing the concatenated label vocabulary across all logical input columns.
- label_offsets must provide an integer tensor of shape [F + 1].
- For logical input column j, its label list is labels[label_offsets[j] : label_offsets[j + 1]].
- Each logical input column is encoded independently to one nominal integer-ID logical output column.
- Encoded integer IDs are nominal identifiers and do not imply semantic order.
- If on_unknown is 'error', a value that matches no label is a row error (README.md, Row Errors), whatever default the other attributes give; a missing value is not unknown.
- If on_missing is 'error', a missing value is a row error, unless the categories (or keys) include the missing value itself, when it matches it.
- on_unknown and on_missing need an import of omle.feature 0.5 or later (validation rule 17.8).

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.LabelEncoder for single-target style usage; pyspark.ml.feature.StringIndexer as the closest Spark ML analogue.
- Coverage notes: exact for nominal label-to-id lookup semantics across logical input columns.
- Lowering notes: Supports one matrix with multiple columns, multiple single-column inputs, or mixed input forms. Unlike OrdinalEncoder, the encoded integer IDs are nominal rather than ordinal.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## NormDiscrete

**Category:** encoding  ·  **Since:** 0.1  ·  **Kind:** generic

Map a column to a binary indicator for equality with one target value.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `x` | yes | no | column |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule | Domain Rule |
|------|----------|-----------|------------|--------------------|-----------|-------------|
| `y` | yes | same_type(attr:output_dtype) | same_shape(x) | FLAG |  | binary_0_1 |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `value` | scalar | yes |  |  |
| `map_missing_to` | scalar | no |  |  |
| `output_dtype` | string | no | INT64 | `INT32`, `INT64`, `FLOAT32`, `FLOAT64` |

### Validation Rules

- If x equals value, output is 1; otherwise output is 0.
- If map_missing_to is present, missing input values map to that value instead of normal equality semantics.
- map_missing_to must be compatible with output_dtype.

### Converter Notes

- Equivalent source operators: PMML NormDiscrete.
- Coverage notes: exact for single-value indicator semantics, including missing-value override.
- Lowering notes: no direct built-in sklearn, Spark ML, or category_encoders equivalent is assumed.

---

## MapValues

**Category:** lookup  ·  **Since:** 0.1  ·  **Kind:** generic

Map input values to output values by exact-match lookup.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `x` | yes | no | column |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | same_type(attr:output_dtype) | same_shape(x) | derived_from_input_and_operator |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `keys` | tensor_like | yes |  |  |  |
| `values` | tensor_like | yes |  |  |  |
| `default_value` | scalar | no |  |  |  |
| `map_missing_to` | scalar | no |  |  |  |
| `output_dtype` | string | yes |  |  |  |
| `on_unknown` | string | no | default | `default`, `error` | What a value that matches no key gives: 'default', what the operator's other rules say (a default value, a missing value); 'error', a row error (README.md, Row Errors). omle.feature 0.5. |
| `on_missing` | string | no | default | `default`, `error` | What a missing value gives: 'default', what the operator's other rules say (a default value, a missing value); 'error', a row error (README.md, Row Errors). omle.feature 0.5. |

### Validation Rules

- keys and values must provide tensors with the same leading dimension K.
- keys must be rank-1.
- values must be rank-1.
- Lookup uses exact equality matching.
- If no key matches, default_value is used when present; otherwise the result is missing.
- If map_missing_to is present, missing input values map to that value.
- If on_unknown is 'error', a value that matches no key is a row error (README.md, Row Errors), whatever default the other attributes give; a missing value is not unknown.
- If on_missing is 'error', a missing value is a row error; map_missing_to must then be absent.
- on_unknown and on_missing need an import of omle.feature 0.5 or later (validation rule 17.8).

### Converter Notes

- Equivalent source operators: PMML MapValues.
- Coverage notes: exact for single-key dictionary-style lookup semantics.
- Lowering notes: This version supports single-key lookup. Multi-key lookup may be added in a future version.

---

## TargetEncoder

**Category:** encoding  ·  **Since:** 0.1  ·  **Kind:** generic

Map one or more categorical input columns to precomputed target-encoding values.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, string_tensor, integer_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | same_type(encoded_values) | derived_from_input_and_operator | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `categories` | tensor_like | yes |  |  |  |
| `category_offsets` | tensor_like | yes |  |  |  |
| `encoded_values` | tensor_like | yes |  |  |  |
| `default_values` | tensor_like | yes |  |  |  |
| `target_kind` | string | yes |  | `regression`, `binary`, `multiclass` |  |
| `on_unknown` | string | no | default | `default`, `error` | What a value that matches no category of its column gives: 'default', what the operator's other rules say (a default value, a missing value); 'error', a row error (README.md, Row Errors). omle.feature 0.5. |
| `on_missing` | string | no | default | `default`, `error` | What a missing value gives: 'default', what the operator's other rules say (a default value, a missing value); 'error', a row error (README.md, Row Errors). omle.feature 0.5. |

### Validation Rules

- Each input in xs must have leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- categories must provide a rank-1 tensor containing the concatenated category vocabulary across all logical input columns.
- category_offsets must provide an integer tensor of shape [F + 1].
- For logical input column j, its category list is categories[category_offsets[j] : category_offsets[j + 1]].
- If target_kind is 'regression' or 'binary', encoded_values must provide a floating-point tensor of shape [C_total] and default_values must provide a floating-point tensor of shape [F].
- If target_kind is 'multiclass', encoded_values must provide a floating-point tensor of shape [C_total, K] and default_values must provide a floating-point tensor of shape [F, K].
- default_values must have dtype compatible with encoded_values.
- Lookup uses exact equality matching independently for each logical input column.
- If an input value matches a category for its logical input column, output uses the corresponding encoded value.
- If an input value does not match any category or is missing, output uses the default_values for that logical input column.
- If target_kind is 'regression' or 'binary', the output matrix has shape [N, F].
- If target_kind is 'multiclass', the output has K columns per logical input column, concatenated in logical input column order.
- If on_unknown is 'error', a value that matches no category of its column is a row error (README.md, Row Errors), whatever default the other attributes give; a missing value is not unknown.
- If on_missing is 'error', a missing value is a row error, unless the categories (or keys) include the missing value itself, when it matches it.
- on_unknown and on_missing need an import of omle.feature 0.5 or later (validation rule 17.8).

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.TargetEncoder; category_encoders.TargetEncoder.
- Coverage notes: exact for exported fitted lookup tables for regression, binary, and multiclass target encoding.
- Lowering notes: Supports one matrix with multiple columns, multiple single-column inputs, or mixed input forms. Export the fitted target-encoding values directly; do not export training-time smoothing or cross-fitting logic. For multiclass target encoding, each logical input column expands to one block of K output columns.

---

## LabelBinarizer

**Category:** encoding  ·  **Since:** 0.1  ·  **Kind:** generic

Binarize labels in a one-vs-all fashion.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `x` | yes | no | column |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | same_type(attr:output_dtype) | derived_from_input_and_operator | FLAG |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `classes` | tensor_like | yes |  |  |
| `neg_label` | int | no | 0 |  |
| `pos_label` | int | no | 1 |  |
| `output_dtype` | string | no | INT64 | `INT32`, `INT64`, `FLOAT32`, `FLOAT64` |

### Validation Rules

- classes must provide a tensor of shape [K].
- K must be >= 2.
- If K = 2, output shape is [N] and y[i] = pos_label when x[i] equals classes[1], else neg_label.
- If K > 2, output shape is [N, K] and y[i, j] = pos_label when x[i] equals classes[j], else neg_label.
- If x[i] does not match any class, all outputs for that row are neg_label.

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.LabelBinarizer.
- Coverage notes: exact for one-vs-all label binarization semantics, including the binary special case.
- Lowering notes: This operator is target-oriented and should not be replaced by OneHotEncoder.

---

## MultiLabelBinarizer

**Category:** encoding  ·  **Since:** 0.1  ·  **Kind:** generic

Convert per-row label sets to a binary indicator matrix.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `x` | yes | no | label_set_sequence |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule | Domain Rule |
|------|----------|-----------|------------|--------------------|-----------|-------------|
| `y` | yes | same_type(attr:output_dtype) | matrix(n_rows=N,n_cols=K) | FLAG |  | binary_0_1 |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `classes` | tensor_like | yes |  |  |
| `output_dtype` | string | no | INT64 | `INT32`, `INT64`, `FLOAT32`, `FLOAT64` |

### Validation Rules

- classes must provide a tensor of shape [K].
- K must be >= 1.
- For each row i and class j, y[i, j] = 1 if classes[j] is present in x[i], else 0.
- Duplicate labels within the same input row do not increase the output value beyond 1.
- Labels not present in classes are ignored.

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.MultiLabelBinarizer.
- Coverage notes: exact for per-row label-set to binary-indicator expansion.
- Lowering notes: This operator requires a collection-valued input kind such as label_set_sequence.

---

## FeatureHasher

**Category:** encoding  ·  **Since:** 0.2  ·  **Kind:** generic

Hash numeric, boolean and string columns into a fixed-width feature vector.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, numeric_tensor, boolean_tensor, string_tensor | rank = 1 |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | float64 | matrix(n_rows=N,n_cols=K) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `num_features` | int | yes |  |  | Output width K. |
| `column_names` | strings | yes |  |  | The source column name of each input in xs, in order. The names are part of the hashed keys. |
| `categorical` | ints | no |  |  | One 0/1 flag per input in xs: 1 hashes a numeric input's value as a category instead of adding it. Defaults to all 0. |

### Validation Rules

- K = num_features.
- num_features must be >= 1.
- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- column_names must have exactly one entry per input in xs.
- categorical, when present, must have exactly one entry per input in xs, each 0 or 1.
- The output starts as zeros. Each input contributes to each row independently, and contributions to the same index add.
- bucket(key) = h mod K made non-negative, where h = murmurhash3_x86_32(UTF-8 bytes of key, seed=42) read as a signed 32-bit integer: ((h % K) + K) % K.
- A numeric input with categorical = 0 adds its value v at bucket(name), where name is the input's entry in column_names.
- A string input adds 1 at bucket(name + '=' + value).
- A boolean input adds 1 at bucket(name + '=true') or bucket(name + '=false').
- A numeric input with categorical = 1 adds 1 at bucket(name + '=' + text), where text is the value's decimal form: an integer dtype prints as an integer (3); a floating-point dtype prints as Java's Double.toString does (3.0, 0.001, 1.0E-4, 1.0E7).
- A missing value (null, or NaN in a floating-point input) contributes nothing.

### Converter Notes

- Equivalent source operators: pyspark.ml.feature.FeatureHasher.
- Coverage notes: exact. Spark's output is a sparse vector; this operator's output is the same values as a dense matrix.
- Lowering notes: record the source column names, not graph tensor names; they are hashed. Spark treats string and boolean columns as categorical regardless of categoricalCols; the categorical flag only changes numeric columns.
- Lowering notes: sklearn.feature_extraction.FeatureHasher hashes differently (seed 0, signed values, dict or string-pair input) and does not map to this operator.

---

## PolynomialFeatures

**Category:** basis_expansion  ·  **Since:** 0.1  ·  **Kind:** generic

Generate polynomial and interaction features from the flattened numeric feature space.

Each output column is the product of the logical input columns, each raised to a non-negative integer power. The powers come from the powers attribute when it is present; otherwise they are generated from the degree attributes, in scikit-learn's order.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | derived_from_input_and_operator | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `powers` | tensor_like | no |  |  | Since 0.2. An integer tensor [K, F]: output column k is the product over logical input columns f of x_f ** powers[k, f] (x ** 0 = 1, a missing x included). When present it defines the output alone and the degree attributes are ignored. |
| `min_degree` | int | no | 0 |  |  |
| `max_degree` | int | no |  |  | Required unless powers is present. |
| `interaction_only` | bool | no | False |  |  |
| `include_bias` | bool | no | True |  |  |

### Validation Rules

- Each input in xs must have leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- The operator first forms the flattened feature space from all logical input columns, then generates polynomial and interaction features over that full space.
- Either powers or max_degree must be present.
- powers, when present, must be an integer tensor of shape [K, F] with F the number of logical input columns and every entry >= 0; the output is [N, K].
- min_degree must be >= 0.
- max_degree must be >= 0.
- max_degree must be >= min_degree.
- Without powers, the output columns are, in order: the constant 1 if include_bias = true; then for each degree d from max(1, min_degree) to max_degree, every multiset of d logical input columns (every set of d distinct columns if interaction_only = true), as sorted index tuples in lexicographic order, each column the product of its members. This is scikit-learn's PolynomialFeatures order: for F = 2 and max_degree = 2, [1, x0, x1, x0^2, x0 x1, x1^2].
- min_degree = 0 is the same as min_degree = 1: the constant column is governed by include_bias alone, and appears at most once.

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.PolynomialFeatures; pyspark.ml.feature PolynomialExpansion and Interaction (as powers).
- Coverage notes: exact for fitted polynomial and interaction feature generation semantics.
- Lowering notes: write powers (scikit-learn's powers_) where the source has them, so the output does not depend on the generated order; a source whose term order differs from scikit-learn's (Spark's PolynomialExpansion) must write powers.

---

## TruncatedSVD

**Category:** dimensionality_reduction  ·  **Since:** 0.1  ·  **Kind:** generic

Project the flattened numeric feature space to a lower-dimensional latent space using fitted truncated singular vectors.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | derived_from_input_and_operator | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `components` | tensor_like | yes |  |  |

### Validation Rules

- Each input in xs must have leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator first forms the flattened feature space of width F, then applies the fitted linear projection.
- components must provide a floating-point tensor compatible with F.

### Converter Notes

- Equivalent source operators: sklearn.decomposition.TruncatedSVD.
- Coverage notes: exact for fitted linear latent-space projection inference.
- Lowering notes: Only fitted inference parameters are exported; training-time solver details are not represented.

---

## FastICA

**Category:** dimensionality_reduction  ·  **Since:** 0.1  ·  **Kind:** generic

Project the flattened numeric feature space to independent components using a fitted ICA transform.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | derived_from_input_and_operator | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `mean` | tensor_like | no |  |  |
| `whitening` | tensor_like | no |  |  |
| `components` | tensor_like | yes |  |  |

### Validation Rules

- Each input in xs must have leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator first forms the flattened feature space of width F, then applies centering, optional whitening, and the fitted ICA projection.
- components must provide a floating-point tensor compatible with F.
- If mean is present, it must be compatible with F.
- If whitening is present, it must be compatible with the fitted preprocessing step used before applying components.

### Converter Notes

- Equivalent source operators: sklearn.decomposition.FastICA.
- Coverage notes: exact for fitted ICA transform inference.
- Lowering notes: Converters should export the fitted transform in the exact form needed to reproduce sklearn-compatible output.

---

## FactorAnalysis

**Category:** dimensionality_reduction  ·  **Since:** 0.1  ·  **Kind:** generic

Project the flattened numeric feature space to latent factors using a fitted factor analysis transform.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | derived_from_input_and_operator | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `mean` | tensor_like | yes |  |  |
| `components` | tensor_like | yes |  |  |
| `noise_variance` | tensor_like | no |  |  |

### Validation Rules

- Each input in xs must have leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator first forms the flattened feature space of width F, then applies the fitted factor-analysis transform.
- mean must provide a floating-point tensor compatible with F.
- components must provide a floating-point tensor compatible with F.
- If noise_variance is present, it must be compatible with F.

### Converter Notes

- Equivalent source operators: sklearn.decomposition.FactorAnalysis.
- Coverage notes: exact for fitted factor-analysis transform inference.
- Lowering notes: Converters should export the fitted parameters needed to reproduce sklearn-compatible transform output.

---

## KernelPCA

**Category:** dimensionality_reduction  ·  **Since:** 0.1  ·  **Kind:** generic

Project the flattened numeric feature space to a lower-dimensional latent space using a fitted kernel PCA transform.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | derived_from_input_and_operator | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `fit_samples` | tensor_like | yes |  |  |
| `dual_components` | tensor_like | yes |  |  |
| `kernel` | string | yes |  | `linear`, `poly`, `rbf`, `sigmoid`, `cosine`, `precomputed` |
| `gamma` | float | no |  |  |
| `degree` | int | no |  |  |
| `coef0` | float | no |  |  |
| `kernel_center_row_mean` | tensor_like | no |  |  |
| `kernel_center_all_mean` | tensor_like | no |  |  |

### Validation Rules

- Each input in xs must have leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator first forms the flattened feature space of width F, then applies the fitted kernel map and dual projection.
- If kernel != 'precomputed', fit_samples must provide a floating-point tensor compatible with F.
- dual_components must provide a floating-point tensor compatible with the fitted kernel basis.
- If kernel = 'precomputed', the runtime input must represent precomputed kernel rows against the fitted samples.
- If kernel centering statistics are present, they must be compatible with the fitted kernel centering procedure.

### Converter Notes

- Equivalent source operators: sklearn.decomposition.KernelPCA.
- Coverage notes: exact for fitted kernel PCA transform inference.
- Lowering notes: Only fitted inference parameters are exported; training-time eigensolver details are not represented.

---

## SparsePCA

**Category:** dimensionality_reduction  ·  **Since:** 0.1  ·  **Kind:** generic

Project the flattened numeric feature space to sparse latent components using a fitted sparse PCA transform.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | derived_from_input_and_operator | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `mean` | tensor_like | no |  |  |
| `components` | tensor_like | yes |  |  |

### Validation Rules

- Each input in xs must have leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator first forms the flattened feature space of width F, then applies the fitted sparse PCA transform.
- components must provide a floating-point tensor compatible with F.
- If mean is present, it must be compatible with F.

### Converter Notes

- Equivalent source operators: sklearn.decomposition.SparsePCA.
- Coverage notes: exact for fitted sparse PCA transform inference.
- Lowering notes: Converters should export the fitted transform parameters needed to reproduce sklearn-compatible output.

---

## NMF

**Category:** dimensionality_reduction  ·  **Since:** 0.1  ·  **Kind:** generic

Non-negative coding against fixed NMF components: each row's non-negative least-squares solution, with optional l1 and l2 penalties.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | derived_from_input_and_operator | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `components` | tensor_like | yes |  |  | H, shape [K, F]. |
| `l1_reg` | float | no | 0.0 |  | l1 penalty on the row's code w. |
| `l2_reg` | float | no | 0.0 |  | l2 penalty on the row's code w. |

### Validation Rules

- Each input in xs must have leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs, and K the number of rows of components H, shape [K, F]. The output y has shape [N, K].
- All input values must be non-negative. l1_reg and l2_reg must be >= 0.
- Each row's output is w = argmin over w >= 0 of 0.5 * ||x - w H||^2 + l1_reg * sum(w) + 0.5 * l2_reg * ||w||^2, where x is the row.
- The minimizer is unique when H H^T + l2_reg I is positive definite; a consumer computes it to convergence (for example by coordinate descent from w = 0: w_t = max(0, w_t - (sum_s A[t,s] w_s - b_t) / A[t,t]) with A = H H^T + l2_reg I and b = H x - l1_reg, until no coordinate changes).
- The result for a row depends on that row alone.

### Converter Notes

- Equivalent source operators: sklearn.decomposition.NMF and MiniBatchNMF with the Frobenius loss (beta_loss = 2): l1_reg = n_features * alpha_W * l1_ratio, l2_reg = n_features * alpha_W * (1 - l1_ratio).
- Coverage notes: scikit-learn's transform runs its solver from a fixed start until a tolerance (tol) measured over the whole batch, so its output lies within that tolerance of this solution and can depend on the other rows in the call. This operator gives the exact solution for each row on its own.
- Lowering notes: other beta losses (Kullback-Leibler, Itakura-Saito) minimize a different objective and do not map to this operator.

---

## LatentDirichletAllocation

**Category:** topic_modeling  ·  **Since:** 0.1  ·  **Kind:** generic

Project the flattened document-term feature space to document-topic features using a fitted latent Dirichlet allocation transform.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor, sparse_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | derived_from_input_and_operator | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `components` | tensor_like | yes |  |  |  |
| `doc_topic_prior` | tensor_like | no |  |  | Dirichlet prior alpha on each document's topic distribution: one value for every topic, or a vector of K values, one per topic. Defaults to 1/K. |
| `topic_word_prior` | float | no |  |  | Recorded for reference; the transform does not use it. |
| `initial_doc_topic` | tensor_like | no |  |  | Starting value of gamma, a vector of K positive values, the same for every row. Defaults to all ones. |
| `max_doc_update_iter` | int | no | 100 |  | Most iterations per row. 0 means no limit: iterate until the mean change falls below mean_change_tol. |
| `mean_change_tol` | float | no | 0.001 |  | Stop once the mean absolute change of gamma over one iteration is below this value. |
| `phi_norm_epsilon` | float | no | 2.220446049250313e-16 |  | Added to every phi normaliser to keep it non-zero. The default is the float64 machine epsilon. |
| `empty_document` | string | no | prior | `prior`, `zeros` | Result for a row whose features are all zero. 'prior': run the iteration as usual, which yields doc_topic_prior normalised to sum to 1. 'zeros': all zeros. |
| `digamma` | string | no | exact | `exact`, `scikit-learn`, `commons-math` | The digamma function psi the iteration uses. Each framework uses its own approximation, and the results differ by about 3e-9: 'exact' is the true digamma; 'scikit-learn' and 'commons-math' are defined in the validation rules. |

### Validation Rules

- Each input in xs must have leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator first forms the flattened document-term feature space of width F, then applies the fitted LDA transform.
- Input values must be non-negative document-term features.
- components must provide a floating-point tensor compatible with F.
- Let K be the number of rows of components, which has shape [K, F]. The output y has shape [N, K].
- doc_topic_prior, when it is a vector, and initial_doc_topic must each have K values, all positive.
- max_doc_update_iter must be >= 0. mean_change_tol and phi_norm_epsilon must be >= 0.
- Notation: psi is the digamma function, and E(v)_t = exp(psi(v_t) - psi(sum_s v_s)) for a positive vector v.
- Let B[t, w] = exp(psi(components[t, w]) - psi(sum_u components[t, u])).
- For each row, let W be the features whose value c_w is non-zero.
- Start with gamma = initial_doc_topic and theta = E(gamma).
- Each iteration: for each w in W, phi_w = c_w / (sum_t theta_t * B[t, w] + phi_norm_epsilon). Then gamma_t = theta_t * sum_{w in W} phi_w * B[t, w] + alpha_t, where alpha is doc_topic_prior. Then theta = E(gamma).
- The iteration stops when the mean over topics of |gamma_t - previous gamma_t| is below mean_change_tol, or after max_doc_update_iter iterations when that is non-zero.
- The row's output is gamma / sum(gamma).
- When W is empty and empty_document = 'zeros', the row's output is all zeros and no iteration runs.
- digamma = 'scikit-learn' (scikit-learn's LDA, its Cython psi): psi(x) = -0.5772156649015328606 - 1/x for x <= 1e-6; otherwise r = 0; while x < 6: r -= 1/x, x += 1; then with q = 1/x, r += log(x) - q/2 and, with s = q^2, r -= s * (1/12 - s * (1/120 - s/252)).
- digamma = 'commons-math' (Spark, through Breeze, uses Apache Commons Math 3's Gamma.digamma): psi(x) = -0.577215664901532860606512090082 - 1/x for 0 < x <= 1e-5; for x >= 49, with s = 1/x^2, psi(x) = log(x) - 0.5/x - s * (1/12 + s * (1/120 - s/252)); otherwise psi(x) = psi(x + 1) - 1/x. (Its series adds the 1/(120 x^4) term the true expansion subtracts; that is the function Spark computes.)

### Converter Notes

- Equivalent source operators: sklearn.decomposition.LatentDirichletAllocation; pyspark.ml.clustering.LocalLDAModel and DistributedLDAModel.
- Coverage notes: exact for fitted document-topic transform inference.
- Lowering notes: sklearn: components = components_, doc_topic_prior = doc_topic_prior_, max_doc_update_iter and mean_change_tol from the estimator, digamma = 'scikit-learn'; the other new attributes keep their defaults.
- Lowering notes: Spark: components = topicsMatrix transposed, doc_topic_prior = docConcentration (a vector), max_doc_update_iter = 0, phi_norm_epsilon = 1e-100, empty_document = 'zeros', digamma = 'commons-math', and initial_doc_topic = K draws from Gamma(gammaShape, 1/gammaShape). Spark draws them with Breeze from a Mersenne Twister seeded by the model's seed, so they are the same for every row and a converter can reproduce them.
- Lowering notes: This operator is intended for fitted transform semantics only; training-time variational learning details are not represented.

---

## Imputer

**Category:** missing  ·  **Since:** 0.1  ·  **Kind:** generic

Replace missing values in one or more inputs with configured fitted fill values.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | same_type(xs) | logical_columns(xs) | same_measure_level(xs) |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `fill_value` | scalar | no |  |  |
| `fill_tensor` | tensor_like | no |  |  |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Exactly one of fill_value or fill_tensor must be provided.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- All inputs in xs must have the same dtype, all numeric or all STRING; y has that dtype and measure level.
- If fill_value is present, it must be coercible to the dtype of xs.
- If fill_tensor is present, it must provide fitted fill values compatible with the F logical feature slots contributed by xs.
- Missing-value replacement is applied independently to each logical feature slot.

### Converter Notes

- Equivalent source operators: sklearn.impute.SimpleImputer for fixed fitted fill values; pyspark.ml.feature.Imputer for fitted mean or median numeric imputation.
- Coverage notes: exact for runtime missing-value substitution using exported fill values.
- Lowering notes: converters may lower framework-specific mean, median, most-frequent, or constant strategies into explicit fill_value or fill_tensor parameters.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## Binarizer

**Category:** threshold  ·  **Since:** 0.1  ·  **Kind:** generic

Convert numeric inputs to binary indicator values using per-column thresholds.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule | Domain Rule |
|------|----------|-----------|------------|--------------------|-----------|-------------|
| `y` | yes | same_type(attr:output_dtype) | logical_columns(xs) | FLAG |  | binary_0_1 |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `thresholds` | tensor_like | yes |  |  |
| `output_dtype` | string | no | INT64 | `INT32`, `INT64`, `FLOAT32`, `FLOAT64` |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- thresholds must be a rank-1 tensor of shape [F], one threshold per logical input column, or of shape [1], one threshold for every column.
- Binarization is applied independently to each logical input column j: a value greater than its threshold gives 1, any other value 0 (scikit-learn and Spark ML compare strictly).

### Converter Notes

- Equivalent source operators: sklearn.preprocessing.Binarizer; pyspark.ml.feature.Binarizer.
- Coverage notes: exact for threshold-based binary conversion semantics.
- Lowering notes: For a single-column encoder, thresholds has shape [1]. Use the same value for all columns to replicate a uniform threshold.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---

## MissingIndicator

**Category:** missing  ·  **Since:** 0.1  ·  **Kind:** generic

Generate binary indicators for missing values across the logical feature space.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule | Domain Rule |
|------|----------|-----------|------------|--------------------|-----------|-------------|
| `y` | yes | same_type(attr:output_dtype) | derived_from_input_and_operator | FLAG |  | binary_0_1 |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `features_mode` | string | no | missing_only | `missing_only`, `all` |
| `feature_indices` | tensor_like | no |  |  |
| `error_on_new` | bool | no | True |  |
| `output_dtype` | string | no | INT64 | `INT32`, `INT64`, `FLOAT32`, `FLOAT64` |

### Validation Rules

- Each input in xs must have leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- If features_mode = 'all', output contains one indicator column per logical input column.
- If features_mode = 'missing_only', feature_indices must provide an INT tensor listing the logical input columns that had missing values at fit time.
- If features_mode = 'missing_only', output contains one indicator column for each logical input column listed in feature_indices, in that order.
- If error_on_new = true and features_mode = 'missing_only', runtime must raise or signal an error when a logical input column not listed in feature_indices contains missing values.
- If error_on_new = false and features_mode = 'missing_only', missing values in logical input columns not listed in feature_indices do not add new output columns.
- Each output value is 1 when the corresponding logical input column is missing, else 0.

### Converter Notes

- Equivalent source operators: sklearn.impute.MissingIndicator.
- Coverage notes: exact for fitted missing-indicator generation semantics.
- Lowering notes: converters should resolve the fitted feature selection and export feature_indices explicitly when features_mode = 'missing_only'.

---

## KNNImputer

**Category:** missing  ·  **Since:** 0.1  ·  **Kind:** generic

Impute missing numeric values using nearest neighbors from the fitted training data.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `xs` | yes | yes | column, matrix, numeric_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(xs) | logical_columns(xs) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `train_features` | tensor_like | yes |  |  |  |
| `n_neighbors` | int | yes |  |  |  |
| `weights` | string | no | uniform | `uniform`, `distance` |  |
| `metric` | string | no | nan_euclidean | `nan_euclidean` |  |
| `keep_empty_features` | bool | no | False |  | What a column with no observed value in train_features imputes: 0 when true, null when false. |
| `distance_formula` | string | no | direct | `direct`, `expanded` | How nan_euclidean distances are computed. 'direct' sums squared differences over the coordinates both rows have (exact). 'expanded' is scikit-learn's formula, whose cancellation the neighbour weights inherit; see the validation rules. |

### Validation Rules

- At least one input must be present in xs.
- All inputs in xs must have the same leading row dimension N.
- Each rank-1 input contributes one logical input column.
- Each rank-2 input contributes its trailing column dimension logical input columns in order.
- Let F be the total number of logical input columns contributed by xs.
- The operator has exactly one output, y, however many inputs xs holds.
- y holds the logical input columns in order: with a single input it has the shape of xs[0], otherwise shape [N, F].
- The operator forms the logical feature space of width F for neighbor-distance computation.
- train_features must provide a numeric rank-2 tensor of shape [M, F].
- n_neighbors must be >= 1 and <= M.
- metric = 'nan_euclidean' computes distances using only jointly observed logical feature columns and ignores columns missing in either row.
- Observed input values pass through unchanged.
- For each missing logical feature value, neighbors are selected from training rows using the configured metric.
- If weights = 'uniform', the imputed value is the arithmetic mean of the selected neighbor values that are observed for that logical feature column.
- If weights = 'distance', the imputed value is the distance-weighted mean of the selected neighbor values that are observed for that logical feature column.
- nan_euclidean distance between a row x and a training row y: with P the coordinates present in both, d = sqrt(F / |P| * s), where s depends on distance_formula; d is NaN when P is empty.
- distance_formula = 'direct': s = sum over j in P of (x_j - y_j)^2.
- distance_formula = 'expanded' (scikit-learn's nan_euclidean_distances): set missing coordinates of x and y to 0; s = max(0, max(0, (-2 * sum_j x_j y_j + sum_j x_j^2) + sum_j y_j^2) - sum over j missing in y of x_j^2 - sum over j missing in x of y_j^2), evaluated in that order.
- In float32 (the node's precision), distance_formula = 'expanded' computes the three sums of its first max(0, ...) in float64 and rounds that max to float32; the two missing-coordinate sums, the subtractions and the second max are float32; s / |P| is computed in float64 and rounded to float32; the multiplication by F and the square root are float32. (scikit-learn's _euclidean_distances_upcast, then nan_euclidean_distances.) Every other step, the 1/d weights and the weighted mean included, is computed in the node's precision.
- For each missing column f of a row, the donors are the training rows where f is present; the n = min(n_neighbors, number of donors) nearest are averaged, a donor at NaN distance weighing 0. weights = 'distance' weighs by 1/d, except that when any of the n is at distance 0 only those count. With no donor at a finite distance the column's training mean is used.
- Among donors at equal distance, those with the lower training-row index come first, and NaN distances come after every finite one; the weighted mean sums the n donors in that order, nearest first. (scikit-learn selects them with np.argpartition, which leaves the choice among ties to numpy's selection algorithm, and that differs by platform: where ties straddle the n-th donor its result can differ from this one.)
- A logical column with no observed value in train_features has no donor: each of its missing values is 0 when keep_empty_features = true, and null otherwise. (scikit-learn drops such a column from its output unless keep_empty_features; a converter selects the remaining columns after this operator.)

### Converter Notes

- Equivalent source operators: sklearn.impute.KNNImputer.
- Coverage notes: exact for fitted nearest-neighbor imputation semantics using exported training features.
- Lowering notes: converters should export the fitted training feature matrix directly in train_features. Converters may still insert an explicit Concat node before KNNImputer, but it is not required.
- Lowering notes: several inputs give one output, y; NodeOutput.field_names names its columns.

---
