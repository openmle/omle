# omle.ml — Operators

_ML model operators for OMLE._

**Registry version:** 0.5

## Operators

| Operator | Category | Kind | Summary |
|----------|----------|------|---------|
| [`Tree`](#tree) | tree | structured | Decision tree classifier or regressor. |
| [`TreeEnsemble`](#treeensemble) | ensemble | structured | Tree ensemble classifier or regressor. |
| [`Linear`](#linear) | linear | structured | Linear regressor, linear classifier, or linear transform. |
| [`SVM`](#svm) | svm | structured | Support vector machine classifier or regressor. |
| [`NeuralNetwork`](#neuralnetwork) | neural_network | structured | Feed-forward neural network classifier or regressor. |
| [`NaiveBayes`](#naivebayes) | probabilistic | structured | Naive Bayes classifier. |
| [`Clustering`](#clustering) | clustering | structured | Clustering model. |
| [`AnomalyDetection`](#anomalydetection) | anomaly_detection | structured | Anomaly detection model with algorithm-specific structured body variants. |
| [`KNN`](#knn) | instance_based | generic | k-nearest or radius-neighbors classifier or regressor. |
| [`AssociationRules`](#associationrules) | association | generic | Recommend items from fitted association rules: every rule whose antecedent a row contains contributes its consequent items the row lacks. |

---

## Tree

**Category:** tree  ·  **Since:** 0.1  ·  **Kind:** structured  ·  **Body type:** `tree`

Decision tree classifier or regressor.

Structured body fields are defined by the Tree proto message. The model consumes the flattened slot sequence formed by concatenating all input tensors in input order. Probability output is available when the body task_type is binary or multiclass classification.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `xs` | yes | yes | numeric_tensor |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule | Domain Rule |
|------|----------|-----------|------------|--------------------|-----------|-------------|
| `prediction` | yes | derived_from_body | derived_from_body | derived_from_body | PREDICTION |  |
| `probability` | no | derived_from_body | derived_from_body | CONTINUOUS | PROBABILITY | probability_0_1 |
| `leaf` | no | float64 | derived_from_body | NOMINAL | TRANSFORMED_VALUE |  |

### Attributes

_(none)_

### Validation Rules

- Each input in xs must have leading row dimension N.
- The tree body feature references are resolved against the flattened slot sequence formed by concatenating all inputs in order.
- The optional output leaf (omle.ml 0.5) is, for each row and tree, the number of the leaf the row reaches: the tree's LEAF nodes reachable from the root (node 0) through children, numbered from 0 in preorder, each branch's children visited in the order children_index lists them. A row sent to a leaf by a default_child gets that leaf's number.
- leaf has shape [N].

### Converter Notes

- Equivalent source operators: sklearn.tree.DecisionTreeClassifier; sklearn.tree.DecisionTreeRegressor; pyspark.ml.classification.DecisionTreeClassifier; pyspark.ml.regression.DecisionTreeRegressor; PMML TreeModel.
- Coverage notes: exact for the fitted split structure and leaf values. Probability output is meaningful only for classification task types.
- Lowering notes: the model consumes the flattened slot sequence formed by concatenating all inputs in order, so a converter may pass feature columns directly. Inserting an explicit Concat node first is permitted but not required.

---

## TreeEnsemble

**Category:** ensemble  ·  **Since:** 0.1  ·  **Kind:** structured  ·  **Body type:** `tree_ensemble`

Tree ensemble classifier or regressor.

Structured body fields are defined by the TreeEnsemble proto message. The model consumes the flattened slot sequence formed by concatenating all input tensors in input order. Probability output is available when the body task_type is binary or multiclass classification.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `xs` | yes | yes | numeric_tensor |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule | Domain Rule |
|------|----------|-----------|------------|--------------------|-----------|-------------|
| `prediction` | yes | derived_from_body | derived_from_body | derived_from_body | PREDICTION |  |
| `probability` | no | derived_from_body | derived_from_body | CONTINUOUS | PROBABILITY | probability_0_1 |
| `leaf` | no | float64 | derived_from_body | NOMINAL | TRANSFORMED_VALUE |  |

### Attributes

_(none)_

### Validation Rules

- Each input in xs must have leading row dimension N.
- The tree ensemble body feature references are resolved against the flattened slot sequence formed by concatenating all inputs in order.
- The optional output leaf (omle.ml 0.5) is, for each row and tree, the number of the leaf the row reaches: the tree's LEAF nodes reachable from the root (node 0) through children, numbered from 0 in preorder, each branch's children visited in the order children_index lists them. A row sent to a leaf by a default_child gets that leaf's number.
- leaf has shape [N, T], T the number of trees, in the order trees lists them (every tree, whatever its tree_group).

### Converter Notes

- Equivalent source operators: sklearn.ensemble.RandomForestClassifier/Regressor; sklearn.ensemble.ExtraTreesClassifier/Regressor; sklearn.ensemble.GradientBoostingClassifier/Regressor; sklearn.ensemble.HistGradientBoostingClassifier/Regressor; xgboost.Booster and the XGB* sklearn wrappers; lightgbm.Booster and the LGBM* sklearn wrappers; catboost.CatBoostClassifier/Regressor; pyspark.ml RandomForestClassificationModel/RandomForestRegressionModel/GBTClassificationModel/GBTRegressionModel; PMML MiningModel segmentation.
- Coverage notes: exact for the fitted trees, per-tree weights and base score. Probability output is meaningful only for classification task types; set post_transform to match the source framework's link function rather than pre-applying it to leaf values.
- Lowering notes: the model consumes the flattened slot sequence formed by concatenating all inputs in order. Inserting an explicit Concat node first is permitted but not required.
- Lowering notes: use tree_group to associate trees with class indices for multiclass boosting, and tree_weights for weighted ensembles such as AdaBoost-style aggregation.

---

## Linear

**Category:** linear  ·  **Since:** 0.1  ·  **Kind:** structured  ·  **Body type:** `linear`

Linear regressor, linear classifier, or linear transform.

Structured body fields are defined by the Linear proto message. The model consumes the flattened slot sequence formed by concatenating all input tensors in input order. Probability output is available when the body task_type is binary or multiclass classification.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `xs` | yes | yes | numeric_tensor |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule | Domain Rule |
|------|----------|-----------|------------|--------------------|-----------|-------------|
| `prediction` | yes | derived_from_body | derived_from_body | derived_from_body | linear_task |  |
| `probability` | no | derived_from_body | derived_from_body | CONTINUOUS | PROBABILITY | probability_0_1 |
| `score` | no | float32_or_float64 | derived_from_body | CONTINUOUS | SCORE |  |

### Attributes

_(none)_

### Validation Rules

- With task_type TRANSFORM the node is a linear transform, y = x · coefficientsᵀ + intercept: its one output, prediction, has role TRANSFORMED_VALUE and no binding; there is no probability or score output, no post_transform other than IDENTITY, and no weight_covariances or noise_precision.
- A classifier gives probability when its post_transform makes probabilities (SIGMOID, SOFTMAX), or score, the raw decision values, when it has none (no post_transform): one of the two, after prediction. With score, a binary classifier predicts class 1 when its one decision value d > 0, and a multiclass one the class with the largest, a tie going to the smaller class.
- Each input in xs must have leading row dimension N.
- The linear body coefficient layout is resolved against the flattened slot sequence formed by concatenating all inputs in order.

### Converter Notes

- Equivalent source operators: sklearn.linear_model.LinearRegression/Ridge/Lasso/ElasticNet/LogisticRegression/SGDClassifier/SGDRegressor; sklearn.linear_model.BayesianRidge and ARDRegression for the Bayesian posterior fields; pyspark.ml LinearRegressionModel/LogisticRegressionModel/GeneralizedLinearRegressionModel/LinearSVCModel; PMML RegressionModel and GeneralRegressionModel; statsmodels OLS/WLS/GLS/RLM/QuantReg, GLM/GEE/GLMGam (the inverse link as post_transform where one exists, else a Derive after the node), Logit/Probit/MNLogit and the count models, each from its design matrix; as a linear transform (task_type TRANSFORM): sklearn.decomposition.PCA/IncrementalPCA/SparsePCA, pyspark.ml PCAModel/DCT and random-projection LSH.
- Coverage notes: exact for coefficients and intercept. Probability output is available when the body task_type is binary or multiclass classification. weight_covariance and noise_precision carry the Bayesian posterior and are optional.
- Lowering notes: keep the source framework's coefficient layout — 1-D for regression and binary classification, 2-D [n_classes, n_features] for multiclass — and let n_outputs follow from it.
- Lowering notes: the model consumes the flattened slot sequence formed by concatenating all inputs in order. Inserting an explicit Concat node first is permitted but not required.

---

## SVM

**Category:** svm  ·  **Since:** 0.1  ·  **Kind:** structured  ·  **Body type:** `svm`

Support vector machine classifier or regressor.

Structured body fields are defined by the SVM proto message. The model consumes the flattened slot sequence formed by concatenating all input tensors in input order. Probability output is available only when the structured body represents classification with fitted probability parameters or calibrated probability support.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `xs` | yes | yes | numeric_tensor |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule | Domain Rule |
|------|----------|-----------|------------|--------------------|-----------|-------------|
| `prediction` | yes | derived_from_body | derived_from_body | derived_from_body | PREDICTION |  |
| `probability` | no | derived_from_body | derived_from_body | CONTINUOUS | PROBABILITY | probability_0_1 |
| `score` | no | float32_or_float64 | derived_from_body | CONTINUOUS | SCORE |  |

### Attributes

_(none)_

### Validation Rules

- Each input in xs must have leading row dimension N.
- The SVM body feature layout is resolved against the flattened slot sequence formed by concatenating all inputs in order.
- Probability output is meaningful only for classification task types.
- If probability output is exposed, the structured body must contain the fitted probability-related parameters required by inference.
- A classifier gives probability only when the body has Platt parameters (prob_a and prob_b); without them it gives score, its decision function, which is not bounded. A node gives one of the two, after prediction.
- A linear SVM over K > 2 classes is one-vs-rest: score is the K decision values, one per class, and the label is the class with the largest, a tie going to the smaller class.
- A kernel SVM over K > 2 classes (n_support with K entries) is one-vs-one, as libsvm computes it: the label is the vote of the K(K-1)/2 pairwise decisions (d > 0 votes for the first class of the pair), a tie going to the smaller class; with Platt parameters the probability output is the pairwise-coupled probabilities (Wu, Lin and Weng), which the label need not agree with, and without them score is scikit-learn's one-vs-rest decision function (the votes, d >= 0 for the first class, plus s / (3 (|s| + 1)) for each class's summed confidence s).
- A binary classifier without Platt parameters predicts class 1 when its decision value d >= 0, and its score is d itself, one column.

### Converter Notes

- Equivalent source operators: sklearn.svm.SVC/SVR/NuSVC/NuSVR/LinearSVC/LinearSVR; pyspark.ml.classification.LinearSVCModel; PMML SupportVectorMachineModel.
- Coverage notes: exact for support vectors, dual coefficients and intercepts. Use the linear body for LinearSVC/LinearSVR and the kernel body for the kernel-based estimators. Probability output requires Platt scaling parameters prob_a and prob_b, which are present only when the source estimator was fitted with probability estimation enabled.
- Lowering notes: the multiclass decomposition follows from the parameters' layout — sklearn SVC's one-vs-one is a KernelSVM with n_support in libsvm's layout, LinearSVC's one-vs-rest a row of coefficients per class.
- Lowering notes: the model consumes the flattened slot sequence formed by concatenating all inputs in order. Inserting an explicit Concat node first is permitted but not required.

---

## NeuralNetwork

**Category:** neural_network  ·  **Since:** 0.1  ·  **Kind:** structured  ·  **Body type:** `neural_network`

Feed-forward neural network classifier or regressor.

Structured body fields are defined by the NeuralNetwork proto message. The model consumes the flattened slot sequence formed by concatenating all input tensors in input order. Probability output is available when the structured body represents binary or multiclass classification with a probability-producing final activation or post-transform.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `xs` | yes | yes | numeric_tensor |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule | Domain Rule |
|------|----------|-----------|------------|--------------------|-----------|-------------|
| `prediction` | yes | derived_from_body | derived_from_body | derived_from_body | PREDICTION |  |
| `probability` | no | derived_from_body | derived_from_body | CONTINUOUS | PROBABILITY | probability_0_1 |

### Attributes

_(none)_

### Validation Rules

- Each input in xs must have leading row dimension N.
- The neural network body feature layout is resolved against the flattened slot sequence formed by concatenating all inputs in order.
- Probability output is meaningful only for classification task types.
- If probability output is exposed, the final network layer or post-transform must define probability semantics.

### Converter Notes

- Equivalent source operators: sklearn.neural_network.MLPClassifier/MLPRegressor; pyspark.ml.classification.MultilayerPerceptronClassificationModel; PMML NeuralNetwork.
- Coverage notes: exact for dense feed-forward layers with per-layer activations. Limited to fully connected layers; convolutional, recurrent and attention architectures are out of scope for this operator.
- Lowering notes: NeuralNetwork has no post_transform field — the output activation is carried by the final layer's activation instead, so emit SOFTMAX or LOGISTIC there rather than as a separate transform.
- Lowering notes: the model consumes the flattened slot sequence formed by concatenating all inputs in order. Inserting an explicit Concat node first is permitted but not required.

---

## NaiveBayes

**Category:** probabilistic  ·  **Since:** 0.1  ·  **Kind:** structured  ·  **Body type:** `naive_bayes`

Naive Bayes classifier.

Structured body fields are defined by the NaiveBayes proto message. The model consumes the flattened slot sequence formed by concatenating all input tensors in input order.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `xs` | yes | yes | numeric_tensor |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule | Domain Rule |
|------|----------|-----------|------------|--------------------|-----------|-------------|
| `prediction` | yes | derived_from_body | derived_from_body | derived_from_body | PREDICTION |  |
| `probability` | no | derived_from_body | derived_from_body | CONTINUOUS | PROBABILITY | probability_0_1 |

### Attributes

_(none)_

### Validation Rules

- Each input in xs must have leading row dimension N.
- The NaiveBayes body feature layout is resolved against the flattened slot sequence formed by concatenating all inputs in order.

### Converter Notes

- Equivalent source operators: sklearn.naive_bayes.GaussianNB/MultinomialNB/BernoulliNB/ComplementNB/CategoricalNB; pyspark.ml.classification.NaiveBayesModel; PMML NaiveBayesModel.
- Coverage notes: exact for fitted class priors and per-variant likelihood parameters. Exactly one implementation variant may be set. ComplementNB is lowered to the multinomial variant with its fitted complement weights.
- Lowering notes: store class_log_priors and the likelihood parameters in log space as the source framework does, rather than converting back to probabilities.
- Lowering notes: the model consumes the flattened slot sequence formed by concatenating all inputs in order. Inserting an explicit Concat node first is permitted but not required.

---

## Clustering

**Category:** clustering  ·  **Since:** 0.1  ·  **Kind:** structured  ·  **Body type:** `clustering`

Clustering model.

Structured body fields are defined by the Clustering proto message. The model consumes the flattened slot sequence formed by concatenating all input tensors in input order.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `xs` | yes | yes | numeric_tensor |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `prediction` | yes | derived_from_body | derived_from_body | derived_from_body | PREDICTION |
| `scores` | no | derived_from_body | matrix(n_rows=N,n_cols=K) | CONTINUOUS | derived_from_body |

### Attributes

_(none)_

### Validation Rules

- Each input in xs must have leading row dimension N.
- The clustering body feature layout is resolved against the flattened slot sequence formed by concatenating all inputs in input order.
- Let K be the number of clusters (prototype centers or mixture components).
- The scores output is optional (required: false). A node declares it as a second output.
- For a Gaussian mixture, scores holds each component's posterior probability, the softmax over components of log(weight) + log N(x; mean, covariance); its role is PROBABILITY and each row sums to 1.
- For prototype clustering, scores holds the distance from the row to each center under the body's distance measure; its role is SCORE.
- Euclidean distance is sqrt(sum (x - c)^2); squared Euclidean omits the square root; cosine distance is 1 - x.c / (||x|| ||c||).

### Converter Notes

- Equivalent source operators: sklearn.cluster.KMeans/MiniBatchKMeans; sklearn.mixture.GaussianMixture; pyspark.ml.clustering.KMeansModel/GaussianMixtureModel; PMML ClusteringModel.
- Coverage notes: exact for fitted centroids, and for mixture weights, means and covariances. Use the prototype body for centroid-based clustering and the gaussian_mixture body for mixture models.
- Lowering notes: the primary output is a cluster identifier with role ENTITY_ID and INT32 dtype, not a prediction. Structured bodies may define additional semantic outputs such as distances or cluster scores according to their body contract.
- Lowering notes: the model consumes the flattened slot sequence formed by concatenating all inputs in order. Inserting an explicit Concat node first is permitted but not required.
- Lowering notes: GaussianMixture.predict_proba (scikit-learn) and GaussianMixtureModel's probability column (Spark) map to scores; KMeans.transform (scikit-learn) to Euclidean-distance scores.

---

## AnomalyDetection

**Category:** anomaly_detection  ·  **Since:** 0.1  ·  **Kind:** structured  ·  **Body type:** `anomaly_detection`

Anomaly detection model with algorithm-specific structured body variants.

Structured body fields are defined by the anomaly_detection proto message. The body contains anomaly_kind and an algorithm-specific structured variant such as isolation forest, local outlier factor, or elliptic envelope. LocalOutlierFactor is supported only for novelty-detection inference.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `xs` | yes | yes | numeric_tensor |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `prediction` | yes | derived_from_body | column | NOMINAL | PREDICTION |
| `score` | yes | derived_from_body | column | CONTINUOUS | SCORE |
| `decision_value` | yes | derived_from_body | column | CONTINUOUS | derived_from_body |

### Attributes

_(none)_

### Validation Rules

- Each input in xs must have leading row dimension N.
- The anomaly detection body feature layout is resolved against the flattened slot sequence formed by concatenating all inputs in order.
- The concrete inference semantics are determined by body.anomaly_kind and its corresponding structured sub-body.
- LocalOutlierFactor bodies must represent novelty-detection inference only.

### Converter Notes

- Equivalent source operators: sklearn.ensemble.IsolationForest; sklearn.neighbors.LocalOutlierFactor; sklearn.covariance.EllipticEnvelope; sklearn.svm.OneClassSVM and sklearn.linear_model.SGDOneClassSVM via the one_class_svm body; PMML AnomalyDetectionModel.
- Coverage notes: exact for the fitted detector state. One structured operator covers every family; the specific algorithm is selected by the body variant. The common output contract is prediction, score, and optional decision_value.
- Lowering notes: set mode to distinguish outlier detection (the training set may contain anomalies) from novelty detection, and set raw_score_polarity to record whether higher or lower raw scores mean more abnormal — these differ between source libraries and cannot be inferred from the scores alone.
- Lowering notes: the model consumes the flattened slot sequence formed by concatenating all inputs in order. Inserting an explicit Concat node first is permitted but not required.

---

## KNN

**Category:** instance_based  ·  **Since:** 0.1  ·  **Kind:** generic

k-nearest or radius-neighbors classifier or regressor.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `xs` | yes | yes | numeric_tensor |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule | Domain Rule |
|------|----------|-----------|------------|--------------------|-----------|-------------|
| `prediction` | yes | derived_from_knn_targets | column | derived_from_knn_targets | PREDICTION |  |
| `probability` | no | float32_or_float64 | matrix(n_rows=N,n_cols=num_classes) | CONTINUOUS | PROBABILITY | probability_0_1 |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `train_features` | tensor_like | yes |  |  |  |
| `train_targets` | tensor_like | yes |  |  |  |
| `task_type` | string | yes |  | `regression`, `binary_classification`, `multiclass_classification` |  |
| `neighbor_mode` | string | no | k_neighbors | `k_neighbors`, `radius` |  |
| `n_neighbors` | int | no |  |  |  |
| `radius` | float | no |  |  |  |
| `metric` | string | no | minkowski | `euclidean`, `manhattan`, `minkowski`, `chebyshev`, `mahalanobis`, `seuclidean`, `cosine`, `haversine`, `precomputed` |  |
| `metric_param_names` | strings | no |  |  |  |
| `metric_param_values` | tensor_like | no |  |  |  |
| `weights` | string | no | uniform | `uniform`, `distance` |  |
| `empty_neighbor_policy` | string | no | error | `error`, `default_value` |  |
| `default_target` | tensor_like | no |  |  |  |
| `outlier_label` | tensor_like | no |  |  |  |
| `n_classes` | int | no |  |  | Since 0.2. The number of classes of a classifier: train_targets hold class indices 0 .. n_classes - 1 into the target's class labels, and the probability output has n_classes columns. |
| `task` | string | no |  | `regression`, `classification` | The 0.1 name of task_type, which models written before 0.2 carry; read only when task_type is absent. |
| `p` | float | no |  |  | The 0.1 Minkowski exponent, which models written before 0.2 carry; metric_param_values' p takes precedence. |

### Validation Rules

- Each input in xs must have leading row dimension N.
- The query feature layout is resolved against the flattened slot sequence formed by concatenating all inputs in order.
- If metric != 'precomputed', train_features must provide a rank-2 tensor with shape [M, D].
- If metric = 'precomputed', train_features must represent the fitted reference distance structure required by the chosen neighbor mode.
- train_targets must have leading dimension M.
- If metric != 'precomputed', the flattened trailing query feature dimension must equal D.
- If neighbor_mode = 'k_neighbors', n_neighbors is required, n_neighbors must be >= 1 and <= M, and radius must be absent or ignored.
- If neighbor_mode = 'radius', radius is required, radius must be > 0, and n_neighbors must be absent or ignored.
- If metric_param_names is present, metric_param_values must also be present.
- If metric_param_values is present, metric_param_names must also be present.
- metric_param_names and metric_param_values must have the same logical length.
- For metric = 'minkowski', metric_params may include parameter 'p'.
- For metric = 'mahalanobis', metric_params may include 'V' or 'VI' encoded in metric_param_values.
- For metric = 'seuclidean', metric_params may include parameter 'V' encoded in metric_param_values.
- If empty_neighbor_policy = 'default_value', default_target must be present.
- Callable metrics are not supported.
- Callable weights are not supported.
- For binary_classification or multiclass_classification, train_targets must represent class labels.
- For regression, train_targets must represent numeric target values.
- For radius mode classification, outlier_label may be used when no neighbors are found within radius.
- For regression, train_targets is [M] or [M, T]; the prediction has one column per target.
- Neighbours are ordered by distance, a tie by training row; k_neighbors takes the first n_neighbors, radius those within radius.
- weights = distance weighs each neighbour 1 / d, except that when any neighbour of a row is at distance 0 those neighbours weigh 1 and the others 0 (scikit-learn's rule). Regression is the weighted mean of the targets (the plain mean for uniform weights); classification the class of the largest total weight, a tie going to the smaller class index, with the probabilities each class's share of the weight.
- A row with no neighbour (radius mode): a classifier with outlier_label predicts that class (probability 1 for it); otherwise empty_neighbor_policy = default_value gives default_target and error is an error.
- A classifier may declare a second output, probability: those class probabilities, [N, K] in the order of the class labels. A regressor has no probability output.
- For metric = 'haversine', D must be 2, each row [latitude, longitude] in radians, and the distance between rows a and b is 2 arcsin(sqrt(sin^2((b_lat - a_lat) / 2) + cos(a_lat) cos(b_lat) sin^2((b_lon - a_lon) / 2))), the great-circle distance on the unit sphere (scikit-learn's haversine). It takes no metric_params.

### Converter Notes

- Equivalent source operators: sklearn.neighbors.KNeighborsClassifier/KNeighborsRegressor/RadiusNeighborsClassifier/RadiusNeighborsRegressor. sklearn.neighbors.NearestCentroid could be represented as k = 1 over class centroids, but no converter emits it today.
- Coverage notes: exact for the fitted reference dataset, distance metric and weighting. KNN is a generic operator — it has no dedicated proto body, so all fitted state travels as typed attributes and tensor references. Structured probability or score outputs may be added if OMLE standardizes KNN auxiliary outputs.
- Lowering notes: store the fitted reference dataset and target values as tensor entries, inline tensors, or sparse tensors; large reference sets should use tensor_ref so they are shared rather than duplicated.
- Lowering notes: the model consumes the flattened slot sequence formed by concatenating all inputs in order. Inserting an explicit Concat node first is permitted but not required.

---

## AssociationRules

**Category:** association  ·  **Since:** 0.2  ·  **Kind:** generic

Recommend items from fitted association rules: every rule whose antecedent a row contains contributes its consequent items the row lacks.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `x` | yes | no | string_tensor | rank in {1,2} |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | string | matrix(n_rows=N,n_cols=K) | NOMINAL |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `antecedents` | strings | yes |  |  | The antecedent items of every rule, concatenated in rule order. |
| `antecedent_offsets` | ints | yes |  |  | R + 1 non-decreasing offsets starting at 0: rule r's antecedent is antecedents[antecedent_offsets[r] : antecedent_offsets[r + 1]]. |
| `consequents` | strings | yes |  |  | The consequent items of every rule, concatenated in rule order. |
| `consequent_offsets` | ints | yes |  |  | R + 1 non-decreasing offsets starting at 0: rule r's consequent is consequents[consequent_offsets[r] : consequent_offsets[r + 1]]. |
| `confidence` | floats | no |  |  | Per-rule confidence, R values. Recorded for reference; the output does not depend on it. |
| `lift` | floats | no |  |  | Per-rule lift, R values. Recorded for reference; the output does not depend on it. |
| `support` | floats | no |  |  | Per-rule support, R values. Recorded for reference; the output does not depend on it. |

### Validation Rules

- Let R = len(antecedent_offsets) - 1, the number of rules. R may be 0.
- antecedent_offsets and consequent_offsets must both have R + 1 entries, start at 0, never decrease, and end at len(antecedents) and len(consequents) respectively.
- Every rule's antecedent must be non-empty, and so must every consequent. Items are non-empty strings.
- confidence, lift and support, when present, must each have R values.
- Let K be the number of distinct items among consequents, or 1 when that number is 0. The output y has shape [N, K].
- Input: a rank-2 x holds one row's items per row; the empty string marks padding and is not an item. A rank-1 x holds one item per row, or none when it is empty. Repeated items count once.
- For each row, let S be its set of items. Scan the rules in order. A rule whose every antecedent item is in S contributes each of its consequent items that is not in S and has not been output for this row yet, in consequent order.
- The row's output holds the contributed items in the order contributed, followed by empty strings up to width K.
- A row with no items outputs only empty strings.

### Converter Notes

- Equivalent source operators: pyspark.ml.fpm.FPGrowthModel (transform, the prediction column).
- Coverage notes: the same items as Spark. FPGrowthModel saves only its frequent itemsets and rebuilds the rules when loaded, so a converter rebuilds them the same way: for each frequent itemset of two or more items and each item c in it, the rule (itemset without c) -> c, kept when freq(itemset) / freq(itemset without c) >= minConfidence.
- Lowering notes: Spark collects the rules from a distributed join, so their order, and therefore the order of the items in one row's prediction, depends on Spark's partitioning; the set of items does not. A converter records the rules in a fixed order of its choosing.
- Lowering notes: Spark's prediction is a variable-length array; this operator pads it to the fixed width K with empty strings.

---
