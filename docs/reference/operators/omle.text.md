# omle.text — Operators

_Text preprocessing, tokenization, vectorization, and embedding operators for OMLE._

**Registry version:** 0.3

## Operators

| Operator | Category | Kind | Summary |
|----------|----------|------|---------|
| [`Lowercase`](#lowercase) | normalization | generic | Convert text to lowercase. |
| [`StripAccents`](#stripaccents) | normalization | generic | Remove accents: a text's NFKD decomposition, with its combining marks, or all but its ASCII, left out. |
| [`Trim`](#trim) | normalization | generic | Remove leading and trailing whitespace. |
| [`NormalizeWhitespace`](#normalizewhitespace) | normalization | generic | Collapse repeated whitespace to single spaces. |
| [`StringReplace`](#stringreplace) | normalization | generic | Replace string occurrences. |
| [`RegexReplace`](#regexreplace) | normalization | generic | Replace text matched by a regular expression. |
| [`Tokenizer`](#tokenizer) | tokenization | generic | Split each input string into a token sequence using whitespace tokenization. |
| [`RegexTokenizer`](#regextokenizer) | tokenization | generic | Split each input string into a token sequence using a regular expression. |
| [`NGram`](#ngram) | sequence | generic | Produce token n-grams for sizes in the inclusive range [n_min, n_max]. |
| [`CharNGram`](#charngram) | sequence | generic | Produce a text's character n-grams for sizes in the inclusive range [n_min, n_max]. |
| [`StopWordsRemover`](#stopwordsremover) | sequence | generic | Remove stop words from token sequences. |
| [`CountVectorizer`](#countvectorizer) | vectorization | generic | Convert token sequences to sparse count vectors. |
| [`HashingVectorizer`](#hashingvectorizer) | vectorization | generic | Convert token sequences to sparse hashed feature vectors. |
| [`TfIdfTransformer`](#tfidftransformer) | weighting | generic | Apply inverse-document-frequency weighting to count vectors. |
| [`Word2Vec`](#word2vec) | embedding | generic | Convert token sequences to dense document embeddings using a learned word embedding table. |

---

## Lowercase

**Category:** normalization  ·  **Since:** 0.1  ·  **Kind:** generic

Convert text to lowercase.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `x` | yes | no | string_tensor | rank = 1 |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | string | same_shape(x) | TEXT |  |

### Attributes

_(none)_

### Validation Rules

- Each code point is replaced by its full Unicode lowercase mapping, as Python's str.lower() and Java's toLowerCase() give it: a code point can map to several (U+0130 to U+0069 U+0307), and a code point with no mapping is unchanged.
- Capital sigma (U+03A3) maps to final sigma (U+03C2) when it ends a word -- preceded by a cased letter and not followed by one, case-ignorable characters skipped on both sides (Unicode's Final_Sigma condition) -- and to small sigma (U+03C3) otherwise.
- The output preserves the input's shape.

### Converter Notes

- Equivalent source operators: the lowercasing step of a text pipeline. Tokenizer and RegexTokenizer carry their own lowercase attribute, so converters need this operator only for lowercasing not followed by tokenization.
- Coverage notes: exact.
- Lowering notes: emit this before Tokenizer when the source vectorizer had lowercase enabled, rather than baking case-folding into the vocabulary.

---

## StripAccents

**Category:** normalization  ·  **Since:** 0.3  ·  **Kind:** generic

Remove accents: a text's NFKD decomposition, with its combining marks, or all but its ASCII, left out.

As scikit-learn's strip_accents="unicode" and "ascii".

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `x` | yes | no | string_tensor |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | string | same_shape(x) | TEXT |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `mode` | string | yes |  | `unicode`, `ascii` |

### Validation Rules

- The text is decomposed to Unicode Normalization Form KD (NFKD), by the Unicode Character Database (14.0 or later; a code point the implementation's data does not assign is left as it is).
- If mode = 'unicode', the code points whose canonical combining class is not 0 are then left out (Python's unicodedata.combining): ligatures are split, compatibility forms replaced, accents removed; other letters (ß, Ω, 日) stay.
- If mode = 'ascii', every code point above U+007F is then left out, so a letter with no ASCII decomposition is removed (Straße becomes Strae, 日本 nothing).
- A null string stays null.

### Converter Notes

- Equivalent source operators: strip_accents="unicode" / "ascii" of scikit-learn's CountVectorizer, TfidfVectorizer and HashingVectorizer (strip_accents_unicode, strip_accents_ascii).
- Lowering notes: scikit-learn lowercases first (Lowercase), then strips, then tokenizes (the RegexTokenizer's own lowercase then false).

---

## Trim

**Category:** normalization  ·  **Since:** 0.1  ·  **Kind:** generic

Remove leading and trailing whitespace.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `x` | yes | no | string_tensor | rank = 1 |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | string | same_shape(x) | TEXT |  |

### Attributes

_(none)_

### Validation Rules

- Removes the leading and trailing ASCII whitespace characters U+0020, U+0009, U+000A, U+000B, U+000C and U+000D.
- The output preserves the input's shape.

### Converter Notes

- Equivalent source operators: leading and trailing whitespace stripping in text preprocessing chains.
- Coverage notes: exact. No converter emits this operator today; it exists so a preprocessing chain can be represented explicitly rather than implied.
- Lowering notes: use together with NormalizeWhitespace when the source pipeline normalized surrounding whitespace before tokenization.

---

## NormalizeWhitespace

**Category:** normalization  ·  **Since:** 0.1  ·  **Kind:** generic

Collapse repeated whitespace to single spaces.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `x` | yes | no | string_tensor | rank = 1 |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | string | same_shape(x) | TEXT |  |

### Attributes

_(none)_

### Validation Rules

- Replaces each run of the ASCII whitespace characters U+0020, U+0009, U+000A, U+000B, U+000C and U+000D with one space. Leading and trailing runs become one space each and are not removed; Trim removes them.
- The output preserves the input's shape.

### Converter Notes

- Equivalent source operators: whitespace collapsing in text preprocessing chains, including the default whitespace splitting behaviour that precedes tokenization.
- Coverage notes: exact. No converter emits this operator today; it exists so a preprocessing chain can be represented explicitly rather than implied.
- Lowering notes: collapses runs of whitespace to a single space; pair with Trim to fully normalize surrounding whitespace before Tokenizer.

---

## StringReplace

**Category:** normalization  ·  **Since:** 0.1  ·  **Kind:** generic

Replace string occurrences.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `x` | yes | no | string_tensor | rank = 1 |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | string | same_shape(x) | TEXT |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `old` | string | yes |  |  |
| `new` | string | yes |  |  |
| `replace_all` | bool | no | True |  |

### Validation Rules

- String matching and replacement operate on Unicode code points. Input strings are treated as UTF-8 encoded.

### Converter Notes

- Equivalent source operators: literal substring replacement in text preprocessing chains.
- Coverage notes: exact for literal replacement. No converter emits this operator today. Use RegexReplace when the source step used a pattern rather than a literal.
- Lowering notes: literal replacement only — the pattern is not interpreted as a regular expression.

---

## RegexReplace

**Category:** normalization  ·  **Since:** 0.1  ·  **Kind:** generic

Replace text matched by a regular expression.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `x` | yes | no | string_tensor | rank = 1 |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | string | same_shape(x) | TEXT |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `pattern` | string | yes |  |  |
| `replacement` | string | yes |  |  |

### Validation Rules

- pattern must be a valid RE2 syntax regular expression.
- Pattern matching and replacement operate on Unicode code points. Input strings are treated as UTF-8 encoded.
- Converters from scikit-learn or Spark must verify that source patterns are RE2-compatible and must reject or flag patterns that rely on unsupported constructs such as backreferences or lookarounds.

### Converter Notes

- Equivalent source operators: regular-expression substitution in text preprocessing chains, including custom preprocessor callables in sklearn vectorizers.
- Coverage notes: exact for the stored pattern. No converter emits this operator today, because sklearn preprocessor callables are arbitrary Python and cannot be extracted automatically.
- Lowering notes: the pattern must be written in a portable regular-expression syntax; avoid engine-specific constructs, since consumers use their own regex implementations.

---

## Tokenizer

**Category:** tokenization  ·  **Since:** 0.1  ·  **Kind:** generic

Split each input string into a token sequence using whitespace tokenization.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `x` | yes | no | string_tensor | rank = 1 |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | string | token_sequence_variable | TEXT |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `lowercase` | bool | no | True |  | If true, the text is lowercased as the Lowercase operator does (full Unicode, Python's str.lower()) before it is tokenized. |

### Validation Rules

- If lowercase = true, the text is first lowercased as Lowercase does.
- Splits on the ASCII whitespace characters U+0020, U+0009, U+000A, U+000B, U+000C and U+000D (Java's \s, which Spark uses).
- Consecutive whitespace characters are treated as a single separator.
- Leading and trailing whitespace produce no empty tokens.

### Converter Notes

- Equivalent source operators: pyspark.ml.feature.Tokenizer (lowercase = true). Spark keeps an empty token between two consecutive whitespace characters; this operator does not, so such a row can differ.
- Coverage notes: exact for simple whitespace tokenization. sklearn vectorizers tokenize with a regular expression rather than plain whitespace and therefore lower to RegexTokenizer.
- Lowering notes: produces a per-row token sequence rather than a fixed-width tensor; downstream operators must accept token_sequence.

---

## RegexTokenizer

**Category:** tokenization  ·  **Since:** 0.1  ·  **Kind:** generic

Split each input string into a token sequence using a regular expression.

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `x` | yes | no | string_tensor | rank = 1 |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | string | token_sequence_variable | TEXT |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `pattern` | string | yes |  |  |  |
| `gaps` | bool | no | True |  | If true, pattern matches separators between tokens (split on match). If false, pattern matches tokens themselves (keep matches). Mirrors Spark RegexTokenizer.gaps semantics. |
| `min_token_length` | int | no | 1 |  |  |
| `lowercase` | bool | no | True |  | If true, the text is lowercased as the Lowercase operator does (full Unicode, Python's str.lower()) before it is tokenized. |
| `group` | int | no | 0 |  | 0: a token is the match; k >= 1: the text of the match's capturing group k (omle.text 0.3). |

### Validation Rules

- If lowercase = true, the text is first lowercased as Lowercase does; the pattern is then applied to the lowercased text.
- pattern must be a valid RE2 syntax regular expression, optionally preceded by the inline flag (?u).
- Without (?u), character classes are ASCII as in RE2: \w is [0-9A-Za-z_], \b an ASCII word boundary. Java regular expressions (Spark) agree.
- With (?u), \w, \W, \b and \B use Unicode word characters as Python's re module defines them for str patterns: the code points c with c.isalnum() true, and '_'. scikit-learn's token_pattern is such a pattern.
- Consumers must support at least the (?u) word-run patterns: (?u), an optional \b, k >= 1 copies of \w the last followed by +, and an optional \b. Their tokens are the maximal runs of word characters of at least k code points.
- If gaps = false, tokens are the non-overlapping regex matches of pattern, scanned left to right.
- If gaps = true, tokens are the non-empty spans between regex matches of pattern.
- Tokens shorter than min_token_length code points are dropped.
- min_token_length must be >= 1.
- Converters from scikit-learn or Spark must verify that source patterns are RE2-compatible and must reject or flag patterns that rely on unsupported constructs such as backreferences or lookarounds.
- group must be >= 0, at most the pattern's number of capturing groups, and 0 when gaps = true.
- If group = k >= 1, a match's token is the text of its capturing group k, "" where the group takes no part in it (scikit-learn's token_pattern with one capturing group); min_token_length applies to that text.

### Converter Notes

- Equivalent source operators: pyspark.ml.feature.RegexTokenizer (lowercase = toLowercase); the preprocessing and token_pattern steps inside sklearn.feature_extraction.text.CountVectorizer/TfidfVectorizer/HashingVectorizer (lowercase = the vectorizer's lowercase, gaps = false).
- Coverage notes: exact for word-run patterns, scikit-learn's default (?u)\b\w\w+\b among them. A Python pattern is Unicode by default, so a scikit-learn converter adds (?u) when the source pattern lacks it.
- Lowering notes: produces a per-row token sequence rather than a fixed-width tensor; downstream operators must accept token_sequence.

---

## NGram

**Category:** sequence  ·  **Since:** 0.1  ·  **Kind:** generic

Produce token n-grams for sizes in the inclusive range [n_min, n_max].

Output token count per row is the sum over n in [n_min, n_max] of max(0, len(row) - n + 1). Tokens within each n-gram are joined with a single space character U+0020.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `x` | yes | no | token_sequence |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | string | token_sequence_variable | TEXT |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `n_min` | int | no | 1 |  |
| `n_max` | int | yes |  |  |

### Validation Rules

- n_min must be >= 1.
- n_max must be >= n_min.
- Tokens within each n-gram are joined with a single space character U+0020.

### Converter Notes

- Equivalent source operators: pyspark.ml.feature.NGram; the ngram_range expansion inside sklearn.feature_extraction.text.CountVectorizer/TfidfVectorizer/HashingVectorizer.
- Coverage notes: exact. A single node covers a range of n, so scikit-learn and Spark style n-gram ranges do not require multiple NGram nodes plus Concat.
- Lowering notes: use n_min = n_max for single-n behaviour, matching Spark's NGram; use n_min < n_max for a sklearn ngram_range.

---

## CharNGram

**Category:** sequence  ·  **Since:** 0.3  ·  **Kind:** generic

Produce a text's character n-grams for sizes in the inclusive range [n_min, n_max].

One row of tokens per text: its character n-grams, as scikit-learn's analyzer="char" and "char_wb" make them. A text is a sequence of Unicode code points; whitespace is what Python's str.isspace() counts (the regular-expression dialect's (?u)\s).

### Inputs

| Name | Required | Variadic | Kind(s) | Shape Constraints |
|------|----------|----------|---------|-------------------|
| `x` | yes | no | string_tensor | rank = 1 |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | string | token_sequence_variable | TEXT |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `n_min` | int | no | 1 |  |  |
| `n_max` | int | yes |  |  |  |
| `within_words` | bool | no | False |  | false: n-grams of the whole text (scikit-learn's analyzer="char"); true: of each word padded with a space on either side (analyzer="char_wb"). |

### Validation Rules

- n_min must be >= 1.
- n_max must be >= n_min.
- First, each run of two or more whitespace code points is replaced by one space U+0020; a single whitespace code point is kept as it is.
- If within_words = false, the row's tokens are, for each n from n_min to n_max, the text's substrings of n code points, in order of position: max(0, L - n + 1) of them, L being the text's length.
- If within_words = true, the text is split into words at whitespace (leading and trailing whitespace giving no word), and each word w becomes ' ' + w + ' ', of length L. For each n from n_min to n_max in turn, its substrings of n code points are tokens, in order of position; when L <= n, the padded word is one token, whole, and the larger n give it no more (a short word is counted once).
- A row's tokens are the words' tokens in word order. A null or empty text has no tokens.
- Rows are padded with "" to the longest; no token is "".

### Converter Notes

- Equivalent source operators: the analyzer="char" and analyzer="char_wb" of sklearn.feature_extraction.text.CountVectorizer, TfidfVectorizer and HashingVectorizer.
- Lowering notes: lowercase=True is a Lowercase node before it; the tokens feed CountVectorizer (with a TfIdfTransformer for TfidfVectorizer) or HashingVectorizer, which hashes each n-gram's UTF-8 bytes as scikit-learn does.
- Coverage notes: strip_accents, a custom preprocessor or tokenizer are not in it.

---

## StopWordsRemover

**Category:** sequence  ·  **Since:** 0.1  ·  **Kind:** generic

Remove stop words from token sequences.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `x` | yes | no | token_sequence |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | string | token_sequence_variable | TEXT |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `stop_words` | tensor_ref | yes |  |  |
| `case_sensitive` | bool | no | False |  |

### Validation Rules

- stop_words must reference a STRING tensor of shape [K].

### Converter Notes

- Equivalent source operators: pyspark.ml.feature.StopWordsRemover; the stop_words filtering step inside sklearn.feature_extraction.text.CountVectorizer/TfidfVectorizer.
- Coverage notes: exact for an explicit stop-word list. sklearn's stop_words='english' resolves to its built-in list, which converters must materialize into an explicit list rather than referencing by name.
- Lowering notes: apply after tokenization and before vectorization, matching the source pipeline's order.

---

## CountVectorizer

**Category:** vectorization  ·  **Since:** 0.1  ·  **Kind:** generic

Convert token sequences to sparse count vectors.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `x` | yes | no | token_sequence |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | same_type(attr:output_dtype) | matrix(n_rows=N,n_cols=K) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `vocabulary` | tensor_ref | yes |  |  |
| `binary` | bool | no | False |  |
| `output_dtype` | string | no | FLOAT32 | `FLOAT32`, `FLOAT64`, `INT32`, `INT64` |

### Validation Rules

- Tokens not present in vocabulary are silently ignored.
- vocabulary must reference a STRING tensor of shape [K].
- If binary = false, y[i, vocab_index(token)] is incremented by 1 for each occurrence of token in row i.
- If binary = true, y[i, vocab_index(token)] is set to 1 regardless of occurrence count.
- Output y is typically represented as SparseTensor in runtime implementations when sparse materialization is available.

### Converter Notes

- Equivalent source operators: sklearn.feature_extraction.text.CountVectorizer; pyspark.ml.feature.CountVectorizerModel.
- Coverage notes: exact for the fitted vocabulary and term counts. sklearn's TfidfVectorizer lowers to CountVectorizer followed by TfIdfTransformer, since it is the composition of the two.
- Lowering notes: store the fitted vocabulary in its fitted index order; the column order of the output depends on it.

---

## HashingVectorizer

**Category:** vectorization  ·  **Since:** 0.1  ·  **Kind:** generic

Convert token sequences to sparse hashed feature vectors.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `x` | yes | no | token_sequence |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | same_type(attr:output_dtype) | matrix(n_rows=N,n_cols=K) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values | Description |
|------|------|----------|---------|-------------|-------------|
| `num_features` | int | yes |  |  |  |
| `binary` | bool | no | False |  |  |
| `alternate_sign` | bool | no | False |  |  |
| `hash_function` | string | yes |  | `murmurhash2`, `murmurhash3` | The hash. Required: the frameworks differ, and a consumer using another hash produces silently wrong columns. |
| `seed` | int | no |  |  | Seed of murmurhash3_x86_32, read as an unsigned 32-bit value. Required when hash_function = 'murmurhash3': Spark's HashingTF uses 42, scikit-learn uses 0. |
| `index_rule` | string | no |  | `non_negative_mod`, `abs_mod` | How a signed murmurhash3 value h picks a column. 'non_negative_mod': ((h % K) + K) % K (Spark's HashingTF). 'abs_mod': |h| % K, and (2147483647 - (K - 1)) % K when h = -2147483648 (scikit-learn). Required when hash_function = 'murmurhash3'. |
| `output_dtype` | string | no | FLOAT32 | `FLOAT32`, `FLOAT64`, `INT32`, `INT64` |  |

### Validation Rules

- K = num_features.
- num_features must be >= 1.
- Tokens are encoded as UTF-8 bytes before hashing.
- If hash_function = 'murmurhash2', index = murmurhash2_unsigned(token_bytes) % num_features.
- If hash_function = 'murmurhash3', let h = murmurhash3_x86_32(token_bytes, seed), read as a signed 32-bit integer. If index_rule = 'non_negative_mod', index = ((h % K) + K) % K. If index_rule = 'abs_mod', index = |h| % K, except that h = -2147483648 gives index = (2147483647 - (K - 1)) % K.
- If alternate_sign = false, each token contributes a positive unit or count to its hashed index.
- If alternate_sign = true and hash_function = 'murmurhash2', let h = murmurhash2_unsigned(token_bytes). The feature sign is +1 if ((h >> 31) & 1) = 0, else -1.
- If alternate_sign = true and hash_function = 'murmurhash3', let h = murmurhash3_x86_32(token_bytes, seed). The feature sign is +1 if ((h >> 31) & 1) = 0, else -1.
- If hash_function = 'murmurhash3', seed and index_rule must be present.
- Converters must record the source framework's hash_function, and for murmurhash3 its seed and index_rule.
- If binary = true, every column a token of the row hashes to is 1, even where alternate signs cancel; otherwise the column's signed or unsigned count.

### Converter Notes

- Equivalent source operators: sklearn.feature_extraction.text.HashingVectorizer (murmurhash3, seed 0, abs_mod; its norm is a following omle.feature/Normalizer); pyspark.ml.feature.HashingTF (murmurhash3, seed 42, non_negative_mod).
- Coverage notes: exact given a matching hash function. It is stateless — there is no fitted vocabulary — so the hash function and feature count fully determine the output.
- Lowering notes: record the hash function and n_features exactly; a consumer using a different hash produces silently wrong columns rather than an error.

---

## TfIdfTransformer

**Category:** weighting  ·  **Since:** 0.1  ·  **Kind:** generic

Apply inverse-document-frequency weighting to count vectors.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `x` | yes | no | numeric_tensor, sparse_tensor |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | promote_to_float(x) | same_shape(x) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `idf` | tensor_ref | yes |  |  |

### Validation Rules

- idf must reference a floating-point tensor of shape [K] where K matches the trailing feature dimension of x.
- Output is computed elementwise: y[i, j] = x[i, j] * idf[j].
- Output dtype follows promote_to_float(x) regardless of the stored dtype of idf.

### Converter Notes

- Equivalent source operators: sklearn.feature_extraction.text.TfidfTransformer and the IDF half of TfidfVectorizer; pyspark.ml.feature.IDFModel.
- Coverage notes: exact for precomputed IDF weights. The two frameworks use different smoothing — sklearn's default smooth IDF is idf[i] = log((1 + n) / (1 + df[i])) + 1, while Spark's IDFModel uses idf[i] = log((N + 1) / (df[i] + 1)) — so the idf tensor must match the source framework's fitted formula.
- Lowering notes: extract the fitted idf array directly rather than recomputing it from document frequencies.
- Lowering notes: TfIdfTransformer does not normalize. Apply an explicit omle.feature.Normalizer node after it when the source used L1 or L2 normalization, as sklearn's TfidfVectorizer does by default.

---

## Word2Vec

**Category:** embedding  ·  **Since:** 0.1  ·  **Kind:** generic

Convert token sequences to dense document embeddings using a learned word embedding table.

### Inputs

| Name | Required | Variadic | Kind(s) |
|------|----------|----------|---------|
| `x` | yes | no | token_sequence |

### Outputs

| Name | Required | Type Rule | Shape Rule | Measure Level Rule | Role Rule |
|------|----------|-----------|------------|--------------------|-----------|
| `y` | yes | floating_type(attr:output_dtype) | matrix(n_rows=N,n_cols=K) | CONTINUOUS |  |

### Attributes

| Name | Type | Required | Default | Enum Values |
|------|------|----------|---------|-------------|
| `vocabulary` | tensor_ref | yes |  |  |
| `embeddings` | tensor_ref | yes |  |  |
| `pooling` | string | no | mean | `mean`, `sum` |
| `unknown_token_policy` | string | no | ignore | `ignore`, `zero` |
| `output_dtype` | string | no | FLOAT32 | `FLOAT32`, `FLOAT64` |

### Validation Rules

- vocabulary must reference a STRING tensor of shape [V].
- embeddings must reference a floating-point tensor of shape [V, K].
- The leading dimension of embeddings must equal len(vocabulary).
- K is the embedding dimension derived from embeddings.
- unknown_token_policy = 'ignore': unknown tokens contribute nothing to pooling; for mean pooling they are excluded from the denominator.
- unknown_token_policy = 'zero': unknown tokens contribute a zero vector; for mean pooling they are included in the denominator.
- If pooling = 'sum' and no tokens in a row are matched, output row is the zero vector.
- If pooling = 'mean' and no tokens in a row are matched, whether because the row is empty or all tokens are unknown, output row is the zero vector.

### Converter Notes

- Equivalent source operators: pyspark.ml.feature.Word2VecModel.
- Coverage notes: exact for the fitted vocabulary and embedding matrix. Inference averages the embeddings of the tokens in each row, matching Spark's transform semantics; training is out of scope.
- Lowering notes: preserve the learned token-to-row alignment between vocabulary and embeddings — the vocabulary order indexes the embedding matrix.

---
