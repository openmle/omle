# omle.functions — Functions

_Standard elementwise expression functions for OMLE. Null is NaN in a numeric result and a null string in a string one (StringList.null_indices); an empty string is an ordinary value. A function's null rule says when its result is null._

**Registry version:** 0.3

## Functions

| Function | Category | Summary |
|----------|----------|---------|
| [`cast`](#cast) | conversion | Elementwise type conversion. |
| [`number_to_string`](#number_to_string) | conversion | A number written as a string in a named style. |
| [`add`](#add) | arithmetic | Elementwise numeric addition. |
| [`sub`](#sub) | arithmetic | Elementwise numeric subtraction. |
| [`mul`](#mul) | arithmetic | Elementwise numeric multiplication. |
| [`div`](#div) | arithmetic | Elementwise numeric division. |
| [`floordiv`](#floordiv) | arithmetic | Elementwise floor-style integer division. |
| [`mod`](#mod) | arithmetic | Elementwise remainder, with the sign of the dividend. |
| [`neg`](#neg) | arithmetic | Elementwise numeric negation. |
| [`abs`](#abs) | arithmetic | Elementwise absolute value. |
| [`sum`](#sum) | arithmetic | Elementwise sum across multiple numeric arguments. |
| [`avg`](#avg) | arithmetic | Elementwise average across multiple numeric arguments. |
| [`product`](#product) | arithmetic | Elementwise product across multiple numeric arguments. |
| [`pow`](#pow) | math | Elementwise exponentiation. |
| [`sqrt`](#sqrt) | math | Elementwise square root. |
| [`exp`](#exp) | math | Elementwise exponential. |
| [`log`](#log) | math | Elementwise natural logarithm. |
| [`log2`](#log2) | math | Elementwise base-2 logarithm. |
| [`log10`](#log10) | math | Elementwise base-10 logarithm. |
| [`ln1p`](#ln1p) | math | Elementwise natural logarithm of 1 + x. |
| [`sin`](#sin) | math | Elementwise sine. |
| [`cos`](#cos) | math | Elementwise cosine. |
| [`tan`](#tan) | math | Elementwise tangent. |
| [`asin`](#asin) | math | Elementwise arcsine. |
| [`acos`](#acos) | math | Elementwise arccosine. |
| [`atan`](#atan) | math | Elementwise arctangent. |
| [`atan2`](#atan2) | math | Elementwise two-argument arctangent. |
| [`asinh`](#asinh) | math | Elementwise inverse hyperbolic sine. |
| [`acosh`](#acosh) | math | Elementwise inverse hyperbolic cosine. |
| [`atanh`](#atanh) | math | Elementwise inverse hyperbolic tangent. |
| [`cbrt`](#cbrt) | math | Elementwise real cube root. |
| [`sinh`](#sinh) | math | Elementwise hyperbolic sine. |
| [`cosh`](#cosh) | math | Elementwise hyperbolic cosine. |
| [`tanh`](#tanh) | math | Elementwise hyperbolic tangent. |
| [`expm1`](#expm1) | math | Elementwise exp(x) - 1. |
| [`hypot`](#hypot) | math | Elementwise Euclidean norm of two values. |
| [`round`](#round) | math | Elementwise rounding to the nearest integer, ties away from zero. |
| [`rint`](#rint) | math | Elementwise rounding to the nearest integer, ties to even. |
| [`floor`](#floor) | math | Elementwise floor. |
| [`ceil`](#ceil) | math | Elementwise ceil. |
| [`sign`](#sign) | math | Elementwise sign function. |
| [`threshold`](#threshold) | math | Elementwise threshold comparison. |
| [`equal`](#equal) | comparison | Elementwise equality comparison. |
| [`not_equal`](#not_equal) | comparison | Elementwise inequality comparison. |
| [`less_than`](#less_than) | comparison | Elementwise less-than comparison. |
| [`less_or_equal`](#less_or_equal) | comparison | Elementwise less-than-or-equal comparison. |
| [`greater_than`](#greater_than) | comparison | Elementwise greater-than comparison. |
| [`greater_or_equal`](#greater_or_equal) | comparison | Elementwise greater-than-or-equal comparison. |
| [`between`](#between) | comparison | Whether x lies in [lo, hi], both ends included. |
| [`and`](#and) | boolean | Elementwise boolean conjunction. |
| [`or`](#or) | boolean | Elementwise boolean disjunction. |
| [`xor`](#xor) | boolean | Elementwise boolean exclusive-or. |
| [`not`](#not) | boolean | Elementwise boolean negation. |
| [`if`](#if) | conditional | Elementwise conditional selection. |
| [`case_when`](#case_when) | conditional | The value of the first condition that holds, else a default. |
| [`coalesce`](#coalesce) | null | Return the first non-null argument. |
| [`is_missing`](#is_missing) | null | Test whether the input is null. |
| [`isnull`](#isnull) | null | Alias for is_missing. |
| [`nullif`](#nullif) | null | Null where x equals y, else x. |
| [`is_not_missing`](#is_not_missing) | null | Test whether the input is not null. |
| [`error_if`](#error_if) | null | x, or a row error where a condition holds. |
| [`map_values`](#map_values) | mapping | Map input values through explicit key-value pairs. |
| [`min`](#min) | math | Elementwise minimum of two numeric arguments. |
| [`max`](#max) | math | Elementwise maximum of two numeric arguments. |
| [`greatest`](#greatest) | math | The largest of two or more numbers, nulls skipped. |
| [`least`](#least) | math | The smallest of two or more numbers, nulls skipped. |
| [`clip`](#clip) | math | Clamp values to [lo, hi]. |
| [`concat`](#concat) | string | Elementwise string concatenation. |
| [`length`](#length) | string | Elementwise string length. |
| [`lower`](#lower) | string | Elementwise lowercase conversion. |
| [`upper`](#upper) | string | Elementwise uppercase conversion. |
| [`trim`](#trim) | string | Elementwise string trim. |
| [`substring`](#substring) | string | Elementwise substring extraction. |
| [`replace`](#replace) | string | Elementwise replacement of every occurrence of a substring. |
| [`regex_matches`](#regex_matches) | string | Elementwise regular-expression search. |
| [`regex_replace`](#regex_replace) | string | Elementwise regular-expression replacement. |
| [`regex_extract`](#regex_extract) | string | Elementwise regular-expression group extraction. |
| [`regex_split_part`](#regex_split_part) | string | Elementwise part of a string split by a regular expression. |
| [`like`](#like) | string | Elementwise SQL LIKE pattern match. |
| [`ltrim`](#ltrim) | string | Elementwise left trim. |
| [`rtrim`](#rtrim) | string | Elementwise right trim. |
| [`lpad`](#lpad) | string | Elementwise left padding. |
| [`rpad`](#rpad) | string | Elementwise right padding. |
| [`find`](#find) | string | Elementwise substring position. |
| [`starts_with`](#starts_with) | string | Elementwise prefix test. |
| [`ends_with`](#ends_with) | string | Elementwise suffix test. |
| [`contains`](#contains) | string | Elementwise substring test. |
| [`translate`](#translate) | string | Elementwise character translation. |
| [`initcap`](#initcap) | string | Elementwise capitalization of words. |
| [`reverse`](#reverse) | string | Elementwise string reversal. |
| [`ascii`](#ascii) | string | The code point of a string's first character. |
| [`chr`](#chr) | string | The string of one code point. |
| [`substring_index`](#substring_index) | string | x up to, or after, an occurrence of a delimiter. |
| [`levenshtein`](#levenshtein) | string | Edit distance between two strings. |
| [`regex_count`](#regex_count) | string | Elementwise regular-expression match count. |
| [`regex_find`](#regex_find) | string | Elementwise regular-expression position. |
| [`octet_length`](#octet_length) | string | Elementwise UTF-8 length in bytes. |
| [`in`](#in) | membership | Test whether a value is in a provided set. |
| [`not_in`](#not_in) | membership | Test whether a value is not in a provided set. |
| [`dateDaysSinceYear`](#datedayssinceyear) | datetime | Return the signed day offset from January 1 of a reference year. |
| [`dateSecondsSinceYear`](#datesecondssinceyear) | datetime | Return the signed second offset from January 1 of a reference year. |
| [`dateSecondsSinceMidnight`](#datesecondssincemidnight) | datetime | Return the second offset from midnight. |
| [`year`](#year) | datetime | The year of a date or timestamp. |
| [`quarter`](#quarter) | datetime | The quarter of a date or timestamp. |
| [`month`](#month) | datetime | The month of a date or timestamp. |
| [`day`](#day) | datetime | The day of the month of a date or timestamp. |
| [`day_of_week`](#day_of_week) | datetime | The ISO day of the week of a date or timestamp. |
| [`day_of_year`](#day_of_year) | datetime | The day of the year of a date or timestamp. |
| [`week_of_year`](#week_of_year) | datetime | The ISO 8601 week of the year of a date or timestamp. |
| [`hour`](#hour) | datetime | The hour of a timestamp. |
| [`minute`](#minute) | datetime | The minute of a timestamp. |
| [`second`](#second) | datetime | The second of a timestamp. |
| [`date_add`](#date_add) | datetime | A date moved by a number of days. |
| [`add_months`](#add_months) | datetime | A date moved by a number of months. |
| [`date_diff`](#date_diff) | datetime | The days from one date to another. |
| [`months_between`](#months_between) | datetime | The months from one date or timestamp to another. |
| [`last_day`](#last_day) | datetime | The last day of a date's month. |
| [`date_trunc`](#date_trunc) | datetime | A date or timestamp truncated to a unit. |
| [`make_date`](#make_date) | datetime | The date of a year, month and day. |
| [`parse_date`](#parse_date) | datetime | A date read from a string. |
| [`parse_timestamp`](#parse_timestamp) | datetime | A timestamp read from a string. |
| [`to_date`](#to_date) | datetime | The calendar day of a timestamp. |
| [`to_timestamp`](#to_timestamp) | datetime | The first instant of a date. |
| [`unix_seconds`](#unix_seconds) | datetime | A timestamp as seconds since the epoch. |
| [`from_unix_seconds`](#from_unix_seconds) | datetime | The timestamp a number of seconds since the epoch is. |
| [`format_date`](#format_date) | datetime | A date or timestamp written as a string, by a pattern. |
| [`erf`](#erf) | distribution | Elementwise error function. |
| [`stdNormalPDF`](#stdnormalpdf) | distribution | Elementwise standard normal probability density. |
| [`stdNormalCDF`](#stdnormalcdf) | distribution | Elementwise standard normal cumulative probability. |
| [`stdNormalIDF`](#stdnormalidf) | distribution | Elementwise standard normal inverse cumulative probability. |
| [`normalPDF`](#normalpdf) | distribution | Elementwise normal probability density. |
| [`normalCDF`](#normalcdf) | distribution | Elementwise normal cumulative probability. |
| [`normalIDF`](#normalidf) | distribution | Elementwise normal inverse cumulative probability. |

---

## cast

**Category:** conversion  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise type conversion.

Converts x elementwise to the requested target type.

```
cast(*x*, *target_type*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | any | no |
| `target_type` | string | no |

### Returns

- **Type:** target_type
- **Measure level:** same_as(x)

### Notes

- target_type is a string literal naming an OMLE scalar DataType: an integer type, FLOAT32, FLOAT64, BOOL or STRING.
- A number cast to an integer type is truncated toward zero; one cast to FLOAT32 is rounded to the nearest float32; one cast to BOOL is true when non-zero.
- A string cast to a numeric type is parsed as a decimal number; a string that does not parse yields null.
- A number cast to STRING is written as ECMAScript's Number.prototype.toString writes it: the shortest digits that read back to the same value, in plain notation for 1e-7 <= |x| < 1e21 (1, 2.5, 0.001, 100000) and as d.ddde+n or d.ddde-n otherwise (1e-7, 1.5e+21). NaN, a null, stays null.
- Null stays null.

---

## number_to_string

**Category:** conversion  ·  **Since:** 0.3  ·  **Null rule:** strict

A number written as a string in a named style.

Returns x as a framework writes it: style, a literal, names which.

```
number_to_string(*x*, *style*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |
| `style` (literal) | string | no |

### Returns

- **Type:** string
- **Measure level:** nominal

### Notes

- style is "java_double" or "java_float" (validation rule 12.10).
- "java_double" is Java's Double.toString (the JDK 19 and later definition): the shortest digits that read back as x, the ones cast to STRING writes; written plain for 1e-3 <= |x| < 1e7, with at least one digit after the point (1.0, 0.001, 100.5, 9999999.0), and otherwise as one digit, a point, at least one more digit, E and the exponent without a plus sign (1.0E7, 1.0E-4, 1.23456789E8, 4.9E-324). Zero is 0.0 or -0.0; +-infinity Infinity and -Infinity.
- "java_float" is Java's Float.toString: x rounded to FLOAT32, then the shortest digits that read back as that float, laid out as "java_double" (0.1, 1.0E7, 3.4028235E38).
- Java before JDK 19 writes about 0.3% of doubles with a seventeenth digit the shortest form does not need (1e23 as 9.999999999999999E22); the spec keeps the JDK 19 definition, which every runtime can compute.
- Spark's CAST of a DOUBLE or FLOAT to STRING is it; an integer type is cast to STRING, which writes no point.

---

## add

**Category:** arithmetic  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise numeric addition.

Returns the elementwise sum of x and y.

```
add(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |
| `y` | numeric | no |

### Returns

- **Type:** numeric_promotion(a,b)
- **Measure level:** continuous_if_numeric(args)

---

## sub

**Category:** arithmetic  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise numeric subtraction.

Returns the elementwise difference x - y.

```
sub(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |
| `y` | numeric | no |

### Returns

- **Type:** numeric_promotion(a,b)
- **Measure level:** continuous_if_numeric(args)

---

## mul

**Category:** arithmetic  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise numeric multiplication.

Returns the elementwise product of x and y.

```
mul(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |
| `y` | numeric | no |

### Returns

- **Type:** numeric_promotion(a,b)
- **Measure level:** continuous_if_numeric(args)

---

## div

**Category:** arithmetic  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise numeric division.

Returns the elementwise quotient x / y.

```
div(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |
| `y` | numeric | no |

### Returns

- **Type:** float_division(x,y)
- **Measure level:** continuous_if_numeric(args)

### Notes

- Division always produces a floating-point result, even for integer operands.
- div(x, 0) is null.

---

## floordiv

**Category:** arithmetic  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise floor-style integer division.

Returns the elementwise integer quotient of x divided by y using mathematical floor semantics.

```
floordiv(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | integer | no |
| `y` | integer | no |

### Returns

- **Type:** numeric_promotion(a,b)
- **Measure level:** continuous_if_numeric(args)

### Notes

- For negative operands, behavior follows mathematical floor division, not truncation toward zero: floordiv(-7, 2) = -4.
- floordiv(x, 0) is null.

---

## mod

**Category:** arithmetic  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise remainder, with the sign of the dividend.

Returns the elementwise remainder of x divided by y, x - y * trunc(x / y): the result has the sign of x, as C's fmod, Java's % and Spark SQL's % give it.

```
mod(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | integer | no |
| `y` | integer | no |

### Returns

- **Type:** numeric_promotion(a,b)
- **Measure level:** continuous_if_numeric(args)

### Notes

- Operands may be integer or floating-point.
- mod(7, 3) = 1, mod(-7, 3) = -1, mod(7, -3) = 1, mod(5.5, 2) = 1.5.
- mod(x, 0) is null.
- mod is not the remainder of floordiv: for operands of opposite signs, x - y * floordiv(x, y) differs from mod(x, y).

---

## neg

**Category:** arithmetic  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise numeric negation.

Returns the elementwise negation of x.

```
neg(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** same_as(x)
- **Measure level:** continuous_if_numeric(args)

---

## abs

**Category:** arithmetic  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise absolute value.

Returns the elementwise absolute value of x.

```
abs(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** same_as(x)
- **Measure level:** continuous_if_numeric(args)

---

## sum

**Category:** arithmetic  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise sum across multiple numeric arguments.

Returns the elementwise sum of all provided numeric arguments.

```
sum(*x1*, *x2*...)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x1` | numeric | no |
| `x2` | numeric | yes |

### Returns

- **Type:** numeric_promotion(args)
- **Measure level:** continuous_if_numeric(args)

---

## avg

**Category:** arithmetic  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise average across multiple numeric arguments.

Returns the elementwise arithmetic mean of all provided numeric arguments.

```
avg(*x1*, *x2*...)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x1` | numeric | no |
| `x2` | numeric | yes |

### Returns

- **Type:** float_if_numeric(args)
- **Measure level:** continuous

---

## product

**Category:** arithmetic  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise product across multiple numeric arguments.

Returns the elementwise product of all provided numeric arguments.

```
product(*x1*, *x2*...)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x1` | numeric | no |
| `x2` | numeric | yes |

### Returns

- **Type:** numeric_promotion(args)
- **Measure level:** continuous_if_numeric(args)

---

## pow

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise exponentiation.

Returns x raised elementwise to the power y.

```
pow(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |
| `y` | numeric | no |

### Returns

- **Type:** float_if_numeric(args)
- **Measure level:** continuous

### Notes

- A null argument yields null.

---

## sqrt

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise square root.

Returns the elementwise square root of x.

```
sqrt(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

### Notes

- x < 0 yields null.

---

## exp

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise exponential.

Returns the elementwise exponential of x.

```
exp(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## log

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise natural logarithm.

Returns the elementwise natural logarithm of x.

```
log(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

### Notes

- x <= 0 yields null, as SQL's LN and LOG do.

---

## log2

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise base-2 logarithm.

Returns the elementwise base-2 logarithm of x.

```
log2(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

### Notes

- x <= 0 yields null, as SQL's LN and LOG do.

---

## log10

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise base-10 logarithm.

Returns the elementwise base-10 logarithm of x.

```
log10(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

### Notes

- x <= 0 yields null, as SQL's LN and LOG do.

---

## ln1p

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise natural logarithm of 1 + x.

Returns the elementwise natural logarithm of 1 + x.

```
ln1p(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## sin

**Category:** math  ·  **Since:** 0.2  ·  **Null rule:** strict

Elementwise sine.

Returns the elementwise sine of x, with x in radians.

```
sin(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## cos

**Category:** math  ·  **Since:** 0.2  ·  **Null rule:** strict

Elementwise cosine.

Returns the elementwise cosine of x, with x in radians.

```
cos(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## tan

**Category:** math  ·  **Since:** 0.2  ·  **Null rule:** strict

Elementwise tangent.

Returns the elementwise tangent of x, with x in radians.

```
tan(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## asin

**Category:** math  ·  **Since:** 0.2  ·  **Null rule:** strict

Elementwise arcsine.

Returns the elementwise arcsine of x, in radians in [-pi/2, pi/2].

```
asin(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

### Notes

- Values outside [-1, 1] yield NaN.

---

## acos

**Category:** math  ·  **Since:** 0.2  ·  **Null rule:** strict

Elementwise arccosine.

Returns the elementwise arccosine of x, in radians in [0, pi].

```
acos(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

### Notes

- Values outside [-1, 1] yield NaN.

---

## atan

**Category:** math  ·  **Since:** 0.2  ·  **Null rule:** strict

Elementwise arctangent.

Returns the elementwise arctangent of x, in radians in (-pi/2, pi/2).

```
atan(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## atan2

**Category:** math  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise two-argument arctangent.

Returns the angle of the point (x, y) from the positive x axis, in radians in [-pi, pi], as C's and Java's atan2.

```
atan2(*y*, *x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `y` | numeric | no |
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(args)
- **Measure level:** continuous

### Notes

- The arguments are y, then x.
- Signed zeros and infinities are as IEEE 754 defines them: atan2(0.0, -0.0) is pi, atan2(1, 0) is pi/2.

---

## asinh

**Category:** math  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise inverse hyperbolic sine.

Returns the elementwise inverse hyperbolic sine of x.

```
asinh(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## acosh

**Category:** math  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise inverse hyperbolic cosine.

Returns the elementwise inverse hyperbolic cosine of x.

```
acosh(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

### Notes

- x < 1 yields null.

---

## atanh

**Category:** math  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise inverse hyperbolic tangent.

Returns the elementwise inverse hyperbolic tangent of x.

```
atanh(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

### Notes

- x = 1 and x = -1 yield +infinity and -infinity; |x| > 1 yields null.

---

## cbrt

**Category:** math  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise real cube root.

Returns the real cube root of x: cbrt(-8) is -2, unlike pow(x, 1/3).

```
cbrt(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## sinh

**Category:** math  ·  **Since:** 0.2  ·  **Null rule:** strict

Elementwise hyperbolic sine.

Returns the elementwise hyperbolic sine of x.

```
sinh(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## cosh

**Category:** math  ·  **Since:** 0.2  ·  **Null rule:** strict

Elementwise hyperbolic cosine.

Returns the elementwise hyperbolic cosine of x.

```
cosh(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## tanh

**Category:** math  ·  **Since:** 0.2  ·  **Null rule:** strict

Elementwise hyperbolic tangent.

Returns the elementwise hyperbolic tangent of x.

```
tanh(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## expm1

**Category:** math  ·  **Since:** 0.2  ·  **Null rule:** strict

Elementwise exp(x) - 1.

Returns the elementwise exponential of x minus 1, computed without the loss of precision near x = 0 that exp(x) - 1 would have.

```
expm1(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## hypot

**Category:** math  ·  **Since:** 0.2  ·  **Null rule:** strict

Elementwise Euclidean norm of two values.

Returns sqrt(x * x + y * y) elementwise, without intermediate overflow or underflow.

```
hypot(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |
| `y` | numeric | no |

### Returns

- **Type:** float_if_numeric(args)
- **Measure level:** continuous

### Notes

- If either argument is infinite the result is +infinity, even when the other is NaN.

---

## round

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise rounding to the nearest integer, ties away from zero.

Returns x rounded elementwise to the nearest integer-valued number; a value exactly halfway between two integers rounds away from zero.

```
round(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** same_as(x)
- **Measure level:** continuous

### Notes

- round(0.5) = 1, round(1.5) = 2, round(2.5) = 3, round(-0.5) = -1, round(-2.5) = -3.
- For ties to even use rint.

---

## rint

**Category:** math  ·  **Since:** 0.2  ·  **Null rule:** strict

Elementwise rounding to the nearest integer, ties to even.

Returns x rounded elementwise to the nearest integer-valued number; a value exactly halfway between two integers rounds to the even one.

```
rint(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

### Notes

- rint(0.5) = 0, rint(1.5) = 2, rint(2.5) = 2, rint(-2.5) = -2.
- The result is floating-point even for integer input.

---

## floor

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise floor.

Returns the elementwise floor of x.

```
floor(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** same_as(x)
- **Measure level:** continuous

---

## ceil

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise ceil.

Returns the elementwise ceiling of x.

```
ceil(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** same_as(x)
- **Measure level:** continuous

---

## sign

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise sign function.

Returns -1 for negative values, 0 for zero, and 1 for positive values.

```
sign(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** int64
- **Measure level:** ordinal

---

## threshold

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise threshold comparison.

Returns true where x is greater than the provided threshold value.

```
threshold(*x*, *threshold*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |
| `threshold` | numeric | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

---

## equal

**Category:** comparison  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise equality comparison.

Returns true where x and y are equal.

```
equal(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | comparable | no |
| `y` | comparable | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- Equality is exact at the represented dtype level.
- The validator must require x and y to be mutually comparable or coercible under the active typing rules.

---

## not_equal

**Category:** comparison  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise inequality comparison.

Returns true where x and y are not equal.

```
not_equal(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | comparable | no |
| `y` | comparable | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- The validator must require x and y to be mutually comparable or coercible under the active typing rules.

---

## less_than

**Category:** comparison  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise less-than comparison.

Returns true where x < y.

```
less_than(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | comparable | no |
| `y` | comparable | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- The validator must require x and y to be mutually orderable or coercible under the active typing rules.

---

## less_or_equal

**Category:** comparison  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise less-than-or-equal comparison.

Returns true where x <= y.

```
less_or_equal(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | comparable | no |
| `y` | comparable | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- The validator must require x and y to be mutually orderable or coercible under the active typing rules.

---

## greater_than

**Category:** comparison  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise greater-than comparison.

Returns true where x > y.

```
greater_than(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | comparable | no |
| `y` | comparable | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- The validator must require x and y to be mutually orderable or coercible under the active typing rules.

---

## greater_or_equal

**Category:** comparison  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise greater-than-or-equal comparison.

Returns true where x >= y.

```
greater_or_equal(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | comparable | no |
| `y` | comparable | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- The validator must require x and y to be mutually orderable or coercible under the active typing rules.

---

## between

**Category:** comparison  ·  **Since:** 0.3  ·  **Null rule:** three_valued

Whether x lies in [lo, hi], both ends included.

between(x, lo, hi) is and(greater_or_equal(x, lo), less_or_equal(x, hi)), with and's three-valued logic: a null end gives false where the other comparison is false, as SQL's BETWEEN. lo > hi gives false.

```
between(*x*, *lo*, *hi*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | comparable | no |
| `lo` | comparable | no |
| `hi` | comparable | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

---

## and

**Category:** boolean  ·  **Since:** 0.1  ·  **Null rule:** three_valued

Elementwise boolean conjunction.

Returns x AND y elementwise using three-valued logic.

```
and(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | boolean | no |
| `y` | boolean | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

---

## or

**Category:** boolean  ·  **Since:** 0.1  ·  **Null rule:** three_valued

Elementwise boolean disjunction.

Returns x OR y elementwise using three-valued logic.

```
or(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | boolean | no |
| `y` | boolean | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

---

## xor

**Category:** boolean  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise boolean exclusive-or.

Returns x XOR y elementwise.

```
xor(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | boolean | no |
| `y` | boolean | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- For XOR, null propagates strictly because neither operand alone determines the result.

---

## not

**Category:** boolean  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise boolean negation.

Returns NOT x elementwise.

```
not(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | boolean | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

---

## if

**Category:** conditional  ·  **Since:** 0.1  ·  **Null rule:** if_condition

Elementwise conditional selection.

Returns then_value where condition is true, else else_value.

```
if(*condition*, *then_value*, *else_value*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `condition` | boolean | no |
| `then_value` | any | no |
| `else_value` | any | no |

### Returns

- **Type:** common_supertype(args)
- **Measure level:** common_branch_measure_level(args)

### Notes

- Branches are evaluated lazily: only the selected branch is evaluated.
- The validator must require then_value and else_value to have compatible types and measure levels.
- A null condition yields null. SQL's IF and CASE WHEN take the else branch there; a converter wraps the condition in coalesce(condition, false).

---

## case_when

**Category:** conditional  ·  **Since:** 0.3  ·  **Null rule:** case_when

The value of the first condition that holds, else a default.

Arguments are condition/value pairs followed by a default: case_when(c1, v1, c2, v2, ..., default). Returns the value of the first pair whose condition is true, or the default when none is. A null condition is not true: the next pair is tried, as in SQL's CASE WHEN. case_when(c, a, b) is if(c, a, b) except for a null c.

```
case_when(*condition*, *value*, *rest*...)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `condition` | boolean | no |
| `value` | any | no |
| `rest` | any | yes |

### Returns

- **Type:** same_as_non_null_result_values(args)
- **Measure level:** same_as_non_null_result_values(args)

### Notes

- The arguments are an odd number, at least 3 (rule 12.13): the ones at even positions before the last are the conditions; the values and the default have a common type.
- Only the conditions up to the first true one and the value selected (or the default) are evaluated, so a row error elsewhere is not one (Row Errors).

---

## coalesce

**Category:** null  ·  **Since:** 0.1  ·  **Null rule:** coalesce

Return the first non-null argument.

Evaluates arguments left to right and returns the first non-null value.

```
coalesce(*x1*, *x2*...)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x1` | any | no |
| `x2` | any | yes |

### Returns

- **Type:** common_supertype(args)
- **Measure level:** same_as_non_null(args)

---

## is_missing

**Category:** null  ·  **Since:** 0.1  ·  **Null rule:** is_missing

Test whether the input is null.

Returns true where x is missing/null.

```
is_missing(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | any | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

---

## isnull

**Category:** null  ·  **Since:** 0.1  ·  **Null rule:** is_missing

Alias for is_missing.

Returns true where x is missing/null. This is an alias for is_missing.

```
isnull(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | any | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

---

## nullif

**Category:** null  ·  **Since:** 0.3  ·  **Null rule:** nullif

Null where x equals y, else x.

nullif(x, y) is null where equal(x, y) is true, and x otherwise: a null x gives null, and a null y gives x (equal is then null, not true), as SQL's NULLIF.

```
nullif(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | comparable | no |
| `y` | comparable | no |

### Returns

- **Type:** same_as(x)
- **Measure level:** same_as(x)

---

## is_not_missing

**Category:** null  ·  **Since:** 0.1  ·  **Null rule:** is_not_missing

Test whether the input is not null.

Returns true where x is not missing/null.

```
is_not_missing(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | any | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

---

## error_if

**Category:** null  ·  **Since:** 0.3  ·  **Null rule:** error_if

x, or a row error where a condition holds.

Returns x where condition is false or null, and is a row error (README.md, Row Errors) where it is true, with message as its reason.

```
error_if(*condition*, *message*, *x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `condition` | boolean | no |
| `message` (literal) | string | no |
| `x` | any | no |

### Returns

- **Type:** same_as(x)
- **Measure level:** same_as(x)

### Notes

- message, a literal, is what a runtime reports for the row.
- A converter writes a framework's check on a row's input with it: Spark's ANSI CAST of a malformed string, a vector Spark refuses.
- Inside if, a row error in the branch if does not take for the row is not one (README.md, Row Errors).

---

## map_values

**Category:** mapping  ·  **Since:** 0.1  ·  **Null rule:** strict

Map input values through explicit key-value pairs.

If x is missing, returns null. Otherwise returns the value of the first from/to pair whose from equals x. The arguments after x are the pairs, from then to; an odd number of them leaves a last one, default_value, returned when no pair matches. Without it an unmatched x yields null.

```
map_values(*x*, *pairs*...)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | comparable | no |
| `pairs` | any | yes |

### Returns

- **Type:** same_as_non_null_result_values(args)
- **Measure level:** same_as_non_null_result_values(args)

### Notes

- pairs are interpreted as from/to pairs, optionally followed by one default_value.
- The validator must type-check pair elements as alternating key/value entries.
- The result type is inferred from mapped values and default_value, not from x or key-side pair entries.
- A missing x is mapped by wrapping the call, coalesce(map_values(...), v) or if(is_missing(x), v, map_values(...)).
- Apply passes arguments by position only, so the parameter is positional.

---

## min

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise minimum of two numeric arguments.

Returns the elementwise minimum of x and y.

```
min(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |
| `y` | numeric | no |

### Returns

- **Type:** numeric_promotion(a,b)
- **Measure level:** continuous

### Notes

- A null argument yields null.

---

## max

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise maximum of two numeric arguments.

Returns the elementwise maximum of x and y.

```
max(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |
| `y` | numeric | no |

### Returns

- **Type:** numeric_promotion(a,b)
- **Measure level:** continuous

### Notes

- A null argument yields null.

---

## greatest

**Category:** math  ·  **Since:** 0.3  ·  **Null rule:** skip_nulls

The largest of two or more numbers, nulls skipped.

greatest(x1, x2, ...) is the largest argument that is not null; null only when every argument is null, as SQL's GREATEST. In a float column null is NaN, so a NaN argument is skipped. Where no argument is null it is max folded left to right.

```
greatest(*x1*, *x2*...)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x1` | numeric | no |
| `x2` | numeric | yes |

### Returns

- **Type:** numeric_promotion(args)
- **Measure level:** continuous

---

## least

**Category:** math  ·  **Since:** 0.3  ·  **Null rule:** skip_nulls

The smallest of two or more numbers, nulls skipped.

least(x1, x2, ...) is the smallest argument that is not null; null only when every argument is null, as SQL's LEAST. In a float column null is NaN, so a NaN argument is skipped. Where no argument is null it is min folded left to right.

```
least(*x1*, *x2*...)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x1` | numeric | no |
| `x2` | numeric | yes |

### Returns

- **Type:** numeric_promotion(args)
- **Measure level:** continuous

---

## clip

**Category:** math  ·  **Since:** 0.1  ·  **Null rule:** strict

Clamp values to [lo, hi].

Returns x clamped elementwise to the inclusive interval [lo, hi].

```
clip(*x*, *lo*, *hi*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |
| `lo` | numeric | no |
| `hi` | numeric | no |

### Returns

- **Type:** numeric_promotion(args)
- **Measure level:** continuous

### Notes

- This function has the same scalar semantics as the core Clip operator, but is used inside expressions.

---

## concat

**Category:** string  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise string concatenation.

Returns the elementwise concatenation of x and y.

```
concat(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `y` | string | no |

### Returns

- **Type:** string
- **Measure level:** nominal

---

## length

**Category:** string  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise string length.

Returns the elementwise length of x.

```
length(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |

### Returns

- **Type:** int64
- **Measure level:** continuous

### Notes

- Length is measured in Unicode code points, not bytes.

---

## lower

**Category:** string  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise lowercase conversion.

Returns x converted to lowercase elementwise.

```
lower(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- Full Unicode lowercase mapping, as Python's str.lower() and Java's toLowerCase() give it: one code point can map to several (U+0130 to U+0069 U+0307), and capital sigma (U+03A3) maps to final sigma (U+03C2) at the end of a word -- preceded by a cased letter and not followed by one, case-ignorable characters skipped -- and to small sigma (U+03C3) elsewhere.

---

## upper

**Category:** string  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise uppercase conversion.

Returns x converted to uppercase elementwise.

```
upper(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- Full Unicode uppercase mapping, as Python's str.upper() and Java's toUpperCase() give it: one code point can map to several (U+00DF to 'SS').

---

## trim

**Category:** string  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise string trim.

Returns x with leading and trailing space characters (U+0020) removed elementwise, as SQL TRIM does.

```
trim(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- Other whitespace characters, tab and newline among them, are kept; the omle.text Trim operator removes those.

---

## substring

**Category:** string  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise substring extraction.

Returns a substring of x using integer start and length arguments.

```
substring(*x*, *start*[, *length*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `start` | integer | no |
| `length` (optional) | integer | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- start is 0-based and measured in Unicode code points.
- length is measured in Unicode code points.
- Without length, the rest of the string.
- If start + length exceeds the string length, the result is truncated silently; a start at or past the end yields the empty string.
- Negative start or length yields null.
- SQL's SUBSTRING is 1-based and counts a negative position from the end; a converter translates it.

---

## replace

**Category:** string  ·  **Since:** 0.2  ·  **Null rule:** strict

Elementwise replacement of every occurrence of a substring.

Returns x with every non-overlapping occurrence of search, scanned left to right, replaced by replacement.

```
replace(*x*, *search*, *replacement*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `search` | string | no |
| `replacement` | string | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- Matching is exact and case-sensitive.
- An empty search returns x unchanged.

---

## regex_matches

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise regular-expression search.

Returns true where pattern matches somewhere in x, as SQL RLIKE and REGEXP do.

```
regex_matches(*x*, *pattern*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `pattern` (literal) | string | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- The pattern is a literal (argument `literal`), in the OMLE regular expression dialect (docs/README.md, Regular Expressions); an invalid one makes the model invalid (validation rule 12.9).
- The match may start anywhere: anchor it with ^ and $ to match the whole string.

---

## regex_replace

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise regular-expression replacement.

Returns x with every non-overlapping match of pattern, scanned left to right, replaced by replacement, as SQL REGEXP_REPLACE does.

```
regex_replace(*x*, *pattern*, *replacement*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `pattern` (literal) | string | no |
| `replacement` (literal) | string | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- The pattern is a literal (argument `literal`), in the OMLE regular expression dialect (docs/README.md, Regular Expressions); an invalid one makes the model invalid (validation rule 12.9).
- In replacement, $n (n a digit, 0 the whole match) inserts group n's text, the empty string if the group took no part in the match, and $$ inserts $; every other character is itself. Java writes a literal $ as \$ and Python a group as \1: a converter translates.
- Empty matches are replaced too: after a match ending at position e, the search goes on at e, and an empty match there counts even directly after a non-empty one (REGEXP_REPLACE('abc', 'b*', '-') is '-a--c-', as in Java, Python 3.7+ and JavaScript).

---

## regex_extract

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise regular-expression group extraction.

Returns the text group `group` matched in the first match of pattern in x, as SQL REGEXP_EXTRACT does.

```
regex_extract(*x*, *pattern*, *group*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `pattern` (literal) | string | no |
| `group` (literal) | integer | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- The pattern is a literal (argument `literal`), in the OMLE regular expression dialect (docs/README.md, Regular Expressions); an invalid one makes the model invalid (validation rule 12.9).
- group 0 is the whole match. With no match, or a group that took no part in it, the result is the empty string.
- A group greater than the pattern's number of groups makes the model invalid.

---

## regex_split_part

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise part of a string split by a regular expression.

Splits x at every non-overlapping match of pattern, scanned left to right, and returns part `index`.

```
regex_split_part(*x*, *pattern*, *index*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `pattern` (literal) | string | no |
| `index` | integer | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- The pattern is a literal (argument `literal`), in the OMLE regular expression dialect (docs/README.md, Regular Expressions); an invalid one makes the model invalid (validation rule 12.9).
- index is 0-based; a negative index counts from the end (-1 is the last part). An index outside the parts gives the empty string.
- Empty parts are kept, trailing ones too, as SQL SPLIT(x, pattern, -1) gives them; an empty match at the start of x makes no leading empty part (Java 8's String.split).
- SQL SPLIT(x, p)[i] is index i; ELEMENT_AT(SPLIT(x, p), i) and SPLIT_PART(x, d, i) are 1-based, SPLIT_PART's delimiter a literal string (the pattern is it with every metacharacter escaped): a converter translates.

---

## like

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise SQL LIKE pattern match.

Returns true where x matches pattern as a whole, as SQL LIKE does: % matches any sequence of code points, _ any one, and \ makes the next character literal.

```
like(*x*, *pattern*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `pattern` | string | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- Matching is case-sensitive. SQL ILIKE is like(lower(x), lower(pattern)), as Spark evaluates it.
- A pattern ending in a lone \ matches nothing, and \ before any other character makes that character literal (Spark raises on both). LIKE ... ESCAPE 'c' with another escape character: a converter rewrites the pattern to use \.

---

## ltrim

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise left trim.

Returns x with leading space characters (U+0020) removed, as SQL LTRIM does.

```
ltrim(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- Other whitespace characters are kept, as in trim.

---

## rtrim

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise right trim.

Returns x with trailing space characters (U+0020) removed, as SQL RTRIM does.

```
rtrim(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- Other whitespace characters are kept, as in trim.

---

## lpad

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise left padding.

Returns x padded on the left with repetitions of pad to length code points, or its first length code points when x is longer, as SQL LPAD does.

```
lpad(*x*, *length*, *pad*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `length` | integer | no |
| `pad` | string | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- length is measured in Unicode code points; a length <= 0 gives the empty string.
- The last repetition of pad is cut to fit. An empty pad leaves a shorter x unchanged.

---

## rpad

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise right padding.

Returns x padded on the right with repetitions of pad to length code points, or its first length code points when x is longer, as SQL RPAD does.

```
rpad(*x*, *length*, *pad*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `length` | integer | no |
| `pad` | string | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- As lpad, on the right.

---

## find

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise substring position.

Returns the 0-based position of the first occurrence of search in x at or after start, or -1 if there is none.

```
find(*x*, *search*, *start*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `search` | string | no |
| `start` | integer | no |

### Returns

- **Type:** int64
- **Measure level:** continuous

### Notes

- Positions are measured in Unicode code points; a negative start is 0.
- An empty search is found at start, or at the end of x when start is past it.
- SQL INSTR(x, s) is find(x, s, 0) + 1, and LOCATE(s, x, pos) 0 for pos < 1 and find(x, s, pos - 1) + 1 otherwise (1-based, 0 when not found): a converter translates.

---

## starts_with

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise prefix test.

Returns true where x begins with prefix.

```
starts_with(*x*, *prefix*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `prefix` | string | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- Matching is exact and case-sensitive; an empty prefix is always true.

---

## ends_with

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise suffix test.

Returns true where x ends with suffix.

```
ends_with(*x*, *suffix*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `suffix` | string | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- Matching is exact and case-sensitive; an empty suffix is always true.

---

## contains

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise substring test.

Returns true where search occurs in x.

```
contains(*x*, *search*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `search` | string | no |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- Matching is exact and case-sensitive; an empty search is always true.

---

## translate

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise character translation.

Returns x with each code point that occurs in from replaced by the code point at the same position in to, or removed where to is shorter, as SQL TRANSLATE does.

```
translate(*x*, *from*, *to*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `from` | string | no |
| `to` | string | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- A code point that occurs in from more than once is translated by its first occurrence.
- Code points of to past the length of from are unused.

---

## initcap

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise capitalization of words.

Returns x lowercased, with the first code point of each word mapped to title case, as SQL INITCAP does.

```
initcap(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |

### Returns

- **Type:** string
- **Measure level:** same_as(x)

### Notes

- A word is a maximal run of code points other than the space (U+0020); other whitespace does not separate words.
- Lowercasing is lower's full mapping; the title case of the first code point is its Unicode simple titlecase mapping (Java's Character.toTitleCase).

---

## reverse

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise string reversal.

Returns x with its code points in reverse order.

```
reverse(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |

### Returns

- **Type:** string
- **Measure level:** nominal

---

## ascii

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

The code point of a string's first character.

Returns the code point of the first character of x, or 0 for the empty string.

```
ascii(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |

### Returns

- **Type:** int64
- **Measure level:** nominal

### Notes

- The name is SQL's; the value is any code point, not only ASCII.

---

## chr

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

The string of one code point.

Returns the one-code-point string of code point n, or null where n is not a code point (negative, past U+10FFFF, or a surrogate).

```
chr(*n*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `n` | integer | no |

### Returns

- **Type:** string
- **Measure level:** nominal

---

## substring_index

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

x up to, or after, an occurrence of a delimiter.

As SQL's SUBSTRING_INDEX: for count > 0, x up to (not including) the count-th occurrence of delim from the left; for count < 0, x after the |count|-th occurrence from the right; x itself when it has fewer occurrences; the empty string for count 0 or an empty delim.

```
substring_index(*x*, *delim*, *count*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `delim` | string | no |
| `count` | integer | no |

### Returns

- **Type:** string
- **Measure level:** nominal

### Notes

- The count-th occurrence is searched for one code point after the previous one's start (from the left) or before it (from the right), as SQL's does: occurrences may overlap (substring_index('aaa', 'aa', 2) finds them at 0 and 1).

---

## levenshtein

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Edit distance between two strings.

Returns the fewest insertions, deletions and substitutions of single code points that make x into y.

```
levenshtein(*x*, *y*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `y` | string | no |

### Returns

- **Type:** int64
- **Measure level:** continuous

---

## regex_count

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise regular-expression match count.

Returns the number of matches of pattern in x, found left to right without overlapping; after an empty match the search moves one code point on.

```
regex_count(*x*, *pattern*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `pattern` (literal) | string | no |

### Returns

- **Type:** int64
- **Measure level:** continuous

### Notes

- The pattern is a literal, in the OMLE regular expression dialect (validation rule 12.9).

---

## regex_find

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise regular-expression position.

Returns the 0-based code-point position of the first match of pattern in x, or -1 if there is none, as find does for a plain search.

```
regex_find(*x*, *pattern*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `pattern` (literal) | string | no |

### Returns

- **Type:** int64
- **Measure level:** continuous

### Notes

- The pattern is a literal, in the OMLE regular expression dialect (validation rule 12.9).

---

## octet_length

**Category:** string  ·  **Since:** 0.3  ·  **Null rule:** strict

Elementwise UTF-8 length in bytes.

Returns the number of bytes of x in UTF-8.

```
octet_length(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |

### Returns

- **Type:** int64
- **Measure level:** continuous

---

## in

**Category:** membership  ·  **Since:** 0.1  ·  **Null rule:** strict

Test whether a value is in a provided set.

Returns true where x matches any provided set member.

```
in(*x*, *s1*, *s2*...)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | comparable | no |
| `s1` | comparable | no |
| `s2` | comparable | yes |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- The validator must require all set members to be mutually comparable with x or coercible under the active typing rules.
- Duplicate set members are allowed but have no additional semantic effect.

---

## not_in

**Category:** membership  ·  **Since:** 0.1  ·  **Null rule:** strict

Test whether a value is not in a provided set.

Returns true where x matches none of the provided set members.

```
not_in(*x*, *s1*, *s2*...)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | comparable | no |
| `s1` | comparable | no |
| `s2` | comparable | yes |

### Returns

- **Type:** boolean
- **Measure level:** flag

### Notes

- The validator must require all set members to be mutually comparable with x or coercible under the active typing rules.
- Duplicate set members are allowed but have no additional semantic effect.

---

## dateDaysSinceYear

**Category:** datetime  ·  **Since:** 0.1  ·  **Null rule:** strict

Return the signed day offset from January 1 of a reference year.

Returns the elementwise number of calendar days between x and the start of the given reference year.

```
dateDaysSinceYear(*x*, *year*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date | no |
| `year` | integer | no |

### Returns

- **Type:** int64
- **Measure level:** continuous

### Notes

- This version restricts x to DATE inputs.
- The reference point is the civil date year-01-01.
- The result is signed and may be negative.
- x is in days since the Unix epoch; the calendar is the proleptic Gregorian one.

---

## dateSecondsSinceYear

**Category:** datetime  ·  **Since:** 0.1  ·  **Null rule:** strict

Return the signed second offset from January 1 of a reference year.

Returns the elementwise number of elapsed seconds between x and the start of the given reference year.

```
dateSecondsSinceYear(*x*, *year*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | timestamp | no |
| `year` | integer | no |

### Returns

- **Type:** int64
- **Measure level:** continuous

### Notes

- This version restricts x to TIMESTAMP inputs.
- The reference point is year-01-01T00:00:00.
- The result is signed and may be negative.
- x is in milliseconds since the Unix epoch; the result is (x - ms(year-01-01T00:00:00)) / 1000, fractional when x has a sub-second part.

---

## dateSecondsSinceMidnight

**Category:** datetime  ·  **Since:** 0.1  ·  **Null rule:** strict

Return the second offset from midnight.

Returns the elementwise number of elapsed seconds since 00:00:00.

```
dateSecondsSinceMidnight(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | time | no |

### Returns

- **Type:** int64
- **Measure level:** continuous

### Notes

- This version restricts x to TIME inputs.
- The result is in the range supported by the TIME value domain.
- x is already in seconds since midnight, so the result is x.

---

## year

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The year of a date or timestamp.

Returns x's year, a signed integer (year 0 is 1 BCE), in the proleptic Gregorian calendar.

```
year(*x*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date, timestamp | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** int64
- **Measure level:** ordinal

### Notes

- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version. A DATE x is a calendar day already, and zone does not apply.

---

## quarter

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The quarter of a date or timestamp.

Returns x's quarter, 1 to 4, in the proleptic Gregorian calendar.

```
quarter(*x*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date, timestamp | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** int64
- **Measure level:** ordinal

### Notes

- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version. A DATE x is a calendar day already, and zone does not apply.

---

## month

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The month of a date or timestamp.

Returns x's month, 1 to 12, in the proleptic Gregorian calendar.

```
month(*x*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date, timestamp | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** int64
- **Measure level:** ordinal

### Notes

- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version. A DATE x is a calendar day already, and zone does not apply.

---

## day

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The day of the month of a date or timestamp.

Returns x's day of the month, 1 to 31, in the proleptic Gregorian calendar.

```
day(*x*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date, timestamp | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** int64
- **Measure level:** ordinal

### Notes

- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version. A DATE x is a calendar day already, and zone does not apply.

---

## day_of_week

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The ISO day of the week of a date or timestamp.

Returns x's ISO day of the week, 1 (Monday) to 7 (Sunday), in the proleptic Gregorian calendar.

```
day_of_week(*x*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date, timestamp | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** int64
- **Measure level:** ordinal

### Notes

- SQL's DAYOFWEEK counts from Sunday (day_of_week % 7 + 1), Spark's WEEKDAY from 0 (day_of_week - 1); a converter translates them.
- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version. A DATE x is a calendar day already, and zone does not apply.

---

## day_of_year

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The day of the year of a date or timestamp.

Returns x's day of the year, 1 to 366, in the proleptic Gregorian calendar.

```
day_of_year(*x*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date, timestamp | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** int64
- **Measure level:** ordinal

### Notes

- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version. A DATE x is a calendar day already, and zone does not apply.

---

## week_of_year

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The ISO 8601 week of the year of a date or timestamp.

Returns x's ISO 8601 week of the year, 1 to 53, in the proleptic Gregorian calendar.

```
week_of_year(*x*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date, timestamp | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** int64
- **Measure level:** ordinal

### Notes

- Weeks start on Monday, and week 1 is the one with the year's first Thursday, so the first days of January can be in week 52 or 53 of the year before.
- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version. A DATE x is a calendar day already, and zone does not apply.

---

## hour

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The hour of a timestamp.

Returns x's hour, 0 to 23.

```
hour(*x*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | timestamp | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** int64
- **Measure level:** ordinal

### Notes

- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version.

---

## minute

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The minute of a timestamp.

Returns x's minute, 0 to 59.

```
minute(*x*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | timestamp | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** int64
- **Measure level:** ordinal

### Notes

- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version.

---

## second

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The second of a timestamp.

Returns x's second, 0 to 59, the fraction left out (there are no leap seconds).

```
second(*x*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | timestamp | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** int64
- **Measure level:** ordinal

### Notes

- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version.

---

## date_add

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

A date moved by a number of days.

Returns the date days after x (before it, when days is negative).

```
date_add(*x*, *days*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date | no |
| `days` | integer | no |

### Returns

- **Type:** date
- **Measure level:** same_as(x)

### Notes

- SQL's DATE_SUB(x, n) is date_add(x, -n).

---

## add_months

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

A date moved by a number of months.

Returns the date months after x (before it, when months is negative), its day of the month kept, or the month's last day where that month is shorter.

```
add_months(*x*, *months*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date | no |
| `months` | integer | no |

### Returns

- **Type:** date
- **Measure level:** same_as(x)

### Notes

- add_months(2024-01-31, 1) is 2024-02-29; add_months(2024-02-29, 1) is 2024-03-29 (a month's last day is not kept as the last day, as in Spark 3 and later).

---

## date_diff

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The days from one date to another.

Returns the number of days from start to end: end - start, negative when end is earlier.

```
date_diff(*end*, *start*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `end` | date | no |
| `start` | date | no |

### Returns

- **Type:** int64
- **Measure level:** continuous

### Notes

- The argument order is SQL's DATEDIFF(end, start).

---

## months_between

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The months from one date or timestamp to another.

Returns the number of months from start to end, with a fraction for the part of a month left over, counted in months of 31 days.

```
months_between(*end*, *start*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `end` | date, timestamp | no |
| `start` | date, timestamp | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** float64
- **Measure level:** continuous

### Notes

- With end and start read as calendar dates and times of day in zone: the whole months (end's year * 12 + month) - (start's year * 12 + month), when the two days of the month are equal or both the last day of their month; otherwise that plus ((end's day - start's day) * 86400 + end's second of the day - start's second of the day) / (31 * 86400), the seconds of the day with their fraction.
- The result is not rounded: SQL's MONTHS_BETWEEN rounds it to 8 decimal places by default, and a converter does.
- A DATE is its day's midnight.
- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version.

---

## last_day

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The last day of a date's month.

Returns the last day of x's month.

```
last_day(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date | no |

### Returns

- **Type:** date
- **Measure level:** same_as(x)

---

## date_trunc

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

A date or timestamp truncated to a unit.

Returns the start of the unit x is in: its year, quarter, month, ISO week (from Monday), day, hour, minute or second.

```
date_trunc(*x*, *unit*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date, timestamp | no |
| `unit` (literal) | string | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** same_as(x)
- **Measure level:** same_as(x)

### Notes

- unit is a literal, one of "year", "quarter", "month", "week", "day", "hour", "minute", "second" (validation rule 12.10). A DATE truncated to "day" or a finer unit is itself.
- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version.

---

## make_date

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The date of a year, month and day.

Returns the date year-month-day; null when there is no such day (month 13, February 30).

```
make_date(*year*, *month*, *day*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `year` | integer | no |
| `month` | integer | no |
| `day` | integer | no |

### Returns

- **Type:** date
- **Measure level:** continuous

---

## parse_date

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

A date read from a string.

Returns the date a string gives, by a pattern; null when it does not match or gives no day that exists.

```
parse_date(*x*[, *pattern*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `pattern` (literal, optional) | string | no |

### Returns

- **Type:** date
- **Measure level:** continuous

### Notes

- pattern, a literal, is in the date pattern dialect (README.md, Dates and Times; validation rule 12.10); without it, or when it is empty, the ISO form for dates the README defines, which reads a whole date and leaves out what follows it after a space or T. With a pattern, the whole string must match.
- A pattern with a time of day or an offset reads them and gives the date of the day as written, the offset left out.

---

## parse_timestamp

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

A timestamp read from a string.

Returns the instant a string gives, by a pattern; null when it does not match or gives no time that exists.

```
parse_timestamp(*x*[, *pattern*[, *zone*]])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | string | no |
| `pattern` (literal, optional) | string | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** timestamp
- **Measure level:** continuous

### Notes

- pattern as parse_date's, but without it the ISO form for timestamps, the whole string read. A part the pattern leaves out is its least value: the day's midnight, the first of the month.
- A string with an offset is read at that offset; one without it, in zone. zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version.
- A fraction of a second past milliseconds is truncated.

---

## to_date

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The calendar day of a timestamp.

Returns the date of the day x falls on, in zone.

```
to_date(*x*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | timestamp | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** date
- **Measure level:** continuous

### Notes

- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version.

---

## to_timestamp

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The first instant of a date.

Returns the instant of x's midnight, in zone.

```
to_timestamp(*x*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** timestamp
- **Measure level:** continuous

### Notes

- zone, a literal, is the time zone x is read in: "UTC" (the default) or a fixed offset, "+HH:MM" or "-HH:MM" up to 18:00 (validation rule 12.10). Named zones with daylight-saving rules are not in this version.

---

## unix_seconds

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

A timestamp as seconds since the epoch.

Returns the seconds from 1970-01-01T00:00:00Z to x, with their fraction.

```
unix_seconds(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | timestamp | no |

### Returns

- **Type:** float64
- **Measure level:** continuous

### Notes

- SQL's UNIX_TIMESTAMP gives whole seconds, rounded down: floor(unix_seconds(x)).

---

## from_unix_seconds

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

The timestamp a number of seconds since the epoch is.

Returns the instant x seconds after 1970-01-01T00:00:00Z, rounded down to a millisecond.

```
from_unix_seconds(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** timestamp
- **Measure level:** continuous

---

## format_date

**Category:** datetime  ·  **Since:** 0.3  ·  **Null rule:** strict

A date or timestamp written as a string, by a pattern.

Returns x written by pattern, in the date pattern dialect (README.md, Dates and Times): each field as the dialect's table says it is written.

```
format_date(*x*, *pattern*[, *zone*])
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | date, timestamp | no |
| `pattern` (literal) | string | no |
| `zone` (literal, optional) | string | no |

### Returns

- **Type:** string
- **Measure level:** nominal

### Notes

- pattern, a literal, is in the date pattern dialect and not empty (validation rule 12.10).
- A timestamp is written as its calendar date and time in zone; a DATE is its day's midnight, and an offset field writes zone's offset.
- zone, a literal, as the other date functions': "UTC" (the default) or "+HH:MM" / "-HH:MM".
- SQL's DATE_FORMAT(x, pattern) and FROM_UNIXTIME(seconds, pattern) are it; a converter writes a date or timestamp cast to a string with the patterns its framework uses.

---

## erf

**Category:** distribution  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise error function.

Returns the elementwise Gauss error function of x.

```
erf(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## stdNormalPDF

**Category:** distribution  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise standard normal probability density.

Returns the elementwise probability density of the standard normal distribution at x.

```
stdNormalPDF(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

---

## stdNormalCDF

**Category:** distribution  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise standard normal cumulative probability.

Returns the elementwise cumulative probability of the standard normal distribution at x.

```
stdNormalCDF(*x*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |

### Returns

- **Type:** float_if_numeric(x)
- **Measure level:** continuous

### Notes

- The result is in the interval [0,1].

---

## stdNormalIDF

**Category:** distribution  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise standard normal inverse cumulative probability.

Returns the elementwise inverse cumulative probability of the standard normal distribution for p.

```
stdNormalIDF(*p*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `p` | numeric | no |

### Returns

- **Type:** float_if_numeric(p)
- **Measure level:** continuous

### Notes

- p must be in the open interval (0,1); p = 0 yields -infinity, p = 1 +infinity, and p outside [0, 1] null.

---

## normalPDF

**Category:** distribution  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise normal probability density.

Returns the elementwise probability density of the normal distribution with mean and standard deviation at x.

```
normalPDF(*x*, *mean*, *stddev*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |
| `mean` | numeric | no |
| `stddev` | numeric | no |

### Returns

- **Type:** float_if_numeric(args)
- **Measure level:** continuous

### Notes

- stddev must be greater than 0; otherwise the result is null.

---

## normalCDF

**Category:** distribution  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise normal cumulative probability.

Returns the elementwise cumulative probability of the normal distribution with mean and standard deviation at x.

```
normalCDF(*x*, *mean*, *stddev*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `x` | numeric | no |
| `mean` | numeric | no |
| `stddev` | numeric | no |

### Returns

- **Type:** float_if_numeric(args)
- **Measure level:** continuous

### Notes

- stddev must be greater than 0; otherwise the result is null.
- The result is in the interval [0,1].

---

## normalIDF

**Category:** distribution  ·  **Since:** 0.1  ·  **Null rule:** strict

Elementwise normal inverse cumulative probability.

Returns the elementwise inverse cumulative probability of the normal distribution with mean and standard deviation for p.

```
normalIDF(*p*, *mean*, *stddev*)
```

### Arguments

| Name | Kind(s) | Variadic |
|------|---------|----------|
| `p` | numeric | no |
| `mean` | numeric | no |
| `stddev` | numeric | no |

### Returns

- **Type:** float_if_numeric(args)
- **Measure level:** continuous

### Notes

- p must be in the open interval (0,1); p = 0 and p = 1 yield -infinity and +infinity, and p outside [0, 1] null.
- stddev must be greater than 0; otherwise the result is null.

---
