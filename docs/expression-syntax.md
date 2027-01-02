# Expression Syntax

Since format 0.8, an expression (a `Derive` node's `expr`, a
`DefineFunction`'s `body`) is stored as text in the syntax this document
defines. Its meaning is a tree of three kinds of node: a literal (`Scalar`),
a reference (`NameRef`) and a function call (section 10):

```text
field1 + field2 + field3 * field4
if(amount > 1000.0 AND country IN ('DE', 'FR'), log(amount), 0.0)
```

Every consumer parses the text, and every rule on expressions applies to the
tree it parses to (validation rule 12.12). Every expression has a text form,
and parsing it gives back the same tree.

## 1. Guarantees

**1.1 Round trip.** For every valid expression `e`, `parse(format(e))` is `e`:
the same node kinds, function names (resolved, section 5: a bare name of an
imported function reads back qualified), argument order, literal kinds and
values (bit for bit for floating-point literals, except that any NaN reads
back as NaN, its sign and payload not kept), and references.

**1.2 Canonical text.** `format` gives one text per tree. `parse` accepts more
than `format` writes (aliases, extra parentheses, any whitespace), so
`format(parse(s))` is `s` only when `s` is canonical.

**1.3 No semantics of its own.** An operator is a function call written
another way (section 4): the text adds no evaluation rules, types or
coercions. What `a + b` computes is what `omle.functions.add` is defined to
compute.

**1.4 Versioned with the format.** A new function needs no grammar change:
every function is callable by name (section 5). A new operator sign or
keyword is a syntax change, and so a format MINOR.

## 2. Lexical rules

**2.1 Whitespace** (space, tab, CR, LF) separates tokens and is otherwise
ignored. There are no comments.

**2.2 Keywords** are case-insensitive: `AND`, `OR`, `NOT`, `IN`, `TRUE`,
`FALSE`, `NAN`, `INFINITY`. `format` writes them in upper case. A keyword is
not a name; a value named like one is quoted (2.4).

**2.3 Bare names** match `[A-Za-z_][A-Za-z0-9_]*` and are case-sensitive.

**2.4 Quoted names** are enclosed in backticks, as in Spark SQL: any
characters, a backtick written as two (`` `odd``name` `` is ``odd`name``).
`format` quotes a name exactly when it is not a bare name or is a keyword.
Double quotes are not name quotes (Spark reads them as strings); a
double-quoted token is an error.

**2.5 String literals** are enclosed in single quotes, a single quote written
as two (`'it''s'`). No other escapes: a backslash is a backslash, and a
string may hold any character, a line break included. `format` writes the
string's characters as they are, except `'`.

**2.6 Number literals.**

| Text | Literal | Notes |
|---|---|---|
| `42`, `-7` | `int_value` | fits int64, else an error; no precision of its own (the `Scalar` rule) |
| `1.0`, `.5`, `2.`, `1e-3`, `3E8` | `double_value` | a `.` or an exponent makes it float64 |
| `1.0f`, `1e-3F`, `2f` | `float_value` | suffix `f`/`F`: float32, the nearest float32 to the decimal value |
| `NAN`, `INFINITY`, `-INFINITY` | `double_value` | with `f` suffix (`NANf`, `INFINITYf`) float32; number literals for 2.7 |

`format` writes a float64 in the fewest significant digits that read back to
the same double, and a float32 in the fewest that read back to the same float
(then `f`). With those digits d₁d₂…dₙ and the decimal exponent k (the value is
d₁.d₂…dₙ × 10^k), the layout is positional when −4 ≤ k < 16, with at least one
digit after the point (`0.001`, `300000000.0`, `1.0`), and otherwise
`d₁[.d₂…dₙ]e±kk`, the exponent with at least two digits (`1e-05`, `1e+16`,
`1.5e+300`, `5e-324`): Python's `repr` of a float. Zero is `0.0`, negative
zero `-0.0`.

**2.7 Signs.** A `-` followed by a number literal (whitespace between them
allowed), where an operand is expected, is part of the literal: `-1` is the literal −1, `a - 1` is
`sub(a, 1)` and `a * -1` is `mul(a, -1)`. A `-` before anything else is
`neg`. `neg` of a literal is written `-(1)`, so it reads back as `neg`, not as
the literal −1. There is no unary `+`.

**2.8 Booleans** are `TRUE` and `FALSE` (`bool_value`). There is no null
literal (`Scalar` has none); missing values are tested with `is_missing(x)`
and produced by the functions that produce them.

## 3. Grammar

```ebnf
expr        = or_expr ;
or_expr     = and_expr , { "OR" , and_expr } ;
and_expr    = not_expr , { "AND" , not_expr } ;
not_expr    = "NOT" , not_expr | comparison ;
comparison  = additive , [ comp_op , additive
                         | [ "NOT" ] , "IN" , "(" , expr , { "," , expr } , ")" ] ;
comp_op     = "=" | "==" | "!=" | "<>" | "<" | "<=" | ">" | ">=" ;
additive    = term , { ( "+" | "-" ) , term } ;
term        = unary , { ( "*" | "/" | "%" ) , unary } ;
unary       = "-" , unary | primary ;           (* 2.7: "-" before a number is the literal's *)
primary     = literal | call | reference | "(" , expr , ")" ;
call        = function_name , "(" , [ expr , { "," , expr } ] , ")" ;
function_name = name , { "." , name } ;         (* omle.functions.sqrt or sqrt *)
reference   = name , [ "." , name ] ;           (* value, or value.field *)
name        = bare_name | quoted_name ;
literal     = number | string | "TRUE" | "FALSE" ;
```

Precedence, lowest first: `OR`; `AND`; `NOT`; comparisons and `IN`;
`+ -`; `* / %`; unary `-`; primaries. `OR`, `AND`, `+ -` and `* / %` group
to the left (`a - b - c` is `sub(sub(a, b), c)`). Comparisons do not chain:
`a < b < c` is an error. A name followed by `(` is a call; otherwise it is a
reference.

## 4. Operators

Each operator is exactly one call. `format` writes the call with the operator
when the function is the one in the table, resolved as section 5 resolves it.

| Text | Call |
|---|---|
| `a + b` | `omle.functions.add(a, b)` |
| `a - b` | `omle.functions.sub(a, b)` |
| `a * b` | `omle.functions.mul(a, b)` |
| `a / b` | `omle.functions.div(a, b)` |
| `a % b` | `omle.functions.mod(a, b)` |
| `-a` | `omle.functions.neg(a)` |
| `a = b` (`a == b`) | `omle.functions.equal(a, b)` |
| `a != b` (`a <> b`) | `omle.functions.not_equal(a, b)` |
| `a < b`, `a <= b`, `a > b`, `a >= b` | `less_than`, `less_or_equal`, `greater_than`, `greater_or_equal` |
| `a AND b` | `omle.functions.and(a, b)` |
| `a OR b` | `omle.functions.or(a, b)` |
| `NOT a` | `omle.functions.not(a)` |
| `a IN (b, c, …)` | `omle.functions.in(a, b, c, …)` |
| `a NOT IN (b, c, …)` | `omle.functions.not_in(a, b, c, …)` |

Every other function is written as a call: `if(c, x, y)`, `pow(x, 2)`,
`concat(a, b)`, `cast(x, 'FLOAT64')`, `floordiv(a, b)`, `xor(p, q)`. In
particular:

- there is no `CASE`, `||`, `^`/`**`, `LIKE`, `BETWEEN` or `IS NULL` sugar:
  `case_when`, `concat`, `pow`, `like`, `between` and `is_missing` are
  written as calls;
- `a + b + c` is two calls, because `add` takes two arguments.

**Parentheses.** `format` writes one only where the tree would otherwise read
back differently: around an operand of lower precedence, around a right
operand of equal precedence (`a - (b - c)`, `a / (b * c)`), around a
comparison that is an operand of a comparison, and around a `neg` operand
that is not a primary (`-(a + b)`, `-(1)`).

## 5. Function names

**5.1 Stored names.** In a model, `Apply.function` is a qualified name
(`omle.functions.sqrt`) for a function of an imported namespace, and the
function's own name for a `DefineFunction` of `OMLEModel.functions` (rule
13.2 keeps the two apart).

**5.2 Parsing.** A qualified name in the text is stored as written. A bare
name `f` resolves, in order, to:

1. `f` of `OMLEModel.functions`, if the model defines it;
2. `ns.f` for the one imported function namespace `ns` that has `f`.

No match, or more than one namespace with `f`, is an error that names the
candidates; the text then qualifies the name. Parsing therefore needs the
model's function imports and definitions (or, without a model, the
`omle.functions` registry alone).

**5.3 Formatting.** `format` writes a function by its bare name when parsing
that bare name gives back the same stored name (5.2), and qualified
otherwise. Operators (section 4) follow the same check.

**5.4 Literal arguments.** Some arguments must be literals (the registry's
`"literal": true`: a date pattern, a regex, a style). The text writes them as
literals, like any other argument; that they must be literals is checked by
validation, as for a tree built any other way.

## 6. References

`x` is `NameRef{value: "x"}`: a value in the node's namespace (an input, an
upstream output, a `DefineFunction` parameter). `x.f` is `NameRef{value: "x",
field: "f"}`: one named field of a matrix-like value. A name that holds a dot
is quoted: `` `a.b` `` is the value `a.b`, `` `a.b`.c `` its field `c`.
Three or more parts (`a.b.c`) not followed by `(` are an error.

## 7. Errors

`parse` reports the first error with its position (line and column, counted
from 1, columns in code points) and what was expected, for example
`1:14: expected ')' to close '(' at 1:5`. A text that parses but names an
unknown function is an error of section 5; other problems (types, arity,
literal arguments) are left to validation, which reports them on the tree.

## 8. APIs

| SDK | Parse | Format |
|---|---|---|
| Python (`omle`) | `Expression.parse(text, model=None)` | `Expression.to_text(model=None)` |
| JavaScript (`omle.js`) | `parseExpression(text, model?)` | `formatExpression(expr, model?)` |
| omle-runtime | at load | — |

`model` supplies the function imports and definitions for section 5; without
it only `omle.functions` resolves. Every implementation runs the same test
vectors, in this repository's `tests/expression_syntax/cases.json` (text,
tree, canonical text, or the expected error), so they agree on every case.

## 9. Examples

| Text | Tree |
|---|---|
| `field1 + field2 + (field3 * field4)` | `add(add(field1, field2), mul(field3, field4))`; canonical text without the parentheses |
| `func1(field, field2)` | `func1(field, field2)`, `func1` a `DefineFunction` |
| `a - -1` | `sub(a, -1)`: the literal −1 |
| `a - -b` | `sub(a, neg(b))`; canonical `a - -b` |
| `-(a + b) * 2.0f` | `mul(neg(add(a, b)), 2.0f)` |
| `NOT x > 0 AND y IN ('a', 'b')` | `and(not(greater_than(x, 0)), in(y, 'a', 'b'))` |
| `` `total amount` / count `` | `div(NameRef("total amount"), count)` |
| `features.age >= 18` | `greater_or_equal(NameRef{features, age}, 18)` |
| `a < b < c` | error: comparisons do not chain |

## 10. The tree

The tree a text parses to has three kinds of node:

- a **literal**: one `Scalar` of `omle.proto` (`bool_value`, `int_value`,
  `float_value`, `double_value` or `string_value`);
- a **reference**: a `NameRef`, the value's name and, for one field of it,
  the field's name;
- a **call**: a function name (qualified for a function of an imported
  namespace, section 5) and its arguments, in order, each a node.

Validation rules name them `Expression.literal`, `Expression.ref` and `Apply`
(its `function` and `arguments`). The test vectors write a tree as JSON:
`{"literal": {"double_value": 1.0}}`, `{"ref": "x"}` or
`{"ref": {"value": "x", "field": "f"}}`, and
`{"apply": {"function": "omle.functions.add", "arguments": [...]}}`, an empty
argument list left out; a float that JSON cannot write is a string, as in
protobuf's JSON: `"NaN"`, `"Infinity"`, `"-Infinity"`, `"-0"`.
