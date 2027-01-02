"""OMLE model validator.

Structural rules (always checked):
  - Name uniqueness (inputs, features, node outputs, tensor entries, functions)
  - OutputSpec.name resolves to an input or node output
  - NameRange validity (start >= 0, end >= start, width >= 0)
  - Feature source references a declared InputSpec
  - No duplicate function names; no recursive function calls
  - No cycles in the node graph (DAG check)
  - Probability output binding alignment
  - (role, binding) uniqueness per node
  - Field references (8.9, 8.12, 11.17): a NameRef.field names one column of
    an [N, D] value; a composite's inputs are whole values; TakeSlots names
    are its inputs' column names
  - verification: TensorRef ids resolve to tensor_entries; inner tensor names
    match model inputs/outputs; tolerance atol/rtol >= 0
  - warmup: TensorRef ids resolve; repeat not negative
  - sample_inputs: TensorRef ids resolve; inner tensor names match model inputs

Registry rules (checked when registries are available):
  - Node domain+op exists in the imported namespace
  - Namespace is declared in operator_imports when domain is a standard namespace
  - Required node attributes are present
  - Enum-constrained attributes hold a valid value
  - Structured operators have the correct body field set
  - Split: num outputs == len(sections), all sections > 0
  - Impute: exactly one of fill_value or fill_tensor is present
  - OneHotEncode: K == len(categories) if output shape is declared
  - Apply.function names resolve against imported function namespaces
  - Apply argument count falls within the function's declared arity
  - map_values: at least one from/to pair after x
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from ._format import (
    FORMAT_VERSION,
    OLDEST_FORMAT_VERSION,
    is_readable_format,
    is_supported_format,
    parse_format_version,
)
from .ir.enums import OutputRole, PostTransform, TargetKind, TaskType
from .ir.expression import Apply, Expression
from .ir.function import DefineFunction
from .ir.model import OMLEModel
from .ir.node import Node
from .ir.schema import NameRange
from .ir.types import Scalar


@dataclass
class ValidationError:
    path: str
    message: str

    def __str__(self) -> str:
        return f"[{self.path}] {self.message}"


@dataclass
class ValidationResult:
    errors: list[ValidationError] = field(default_factory=list)
    # Advisories that do not make the model invalid. A schema version this
    # library does not implement is the motivating case: the document may be
    # perfectly good, and whether this consumer can execute it is settled at
    # load time by the model's own verification cases, not here.
    warnings: list[ValidationError] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0

    def error(self, path: str, msg: str) -> None:
        self.errors.append(ValidationError(path, msg))

    def warning(self, path: str, msg: str) -> None:
        self.warnings.append(ValidationError(path, msg))

    def __str__(self) -> str:
        lines = [f"  {e}" for e in self.errors]
        lines += [f"  warning: {w}" for w in self.warnings]
        if self.is_valid:
            return "Valid" if not self.warnings else "Valid\n" + "\n".join(lines)
        return "Validation failed:\n" + "\n".join(lines)


class ModelValidator:
    """Validates an OMLEModel against OMLE v1 rules."""

    def validate(self, model: OMLEModel, *,
                 use_registry: bool = True) -> ValidationResult:
        """Validate a model.

        Args:
            model: The model to validate.
            use_registry: When True (default) load the operator and function
                registries and run additional registry-aware checks. Pass
                False to skip registry checks (e.g. in offline environments
                where the registry files may not be present).
        """
        result = ValidationResult()
        self._check_metadata(model, result)
        self._check_inputs(model, result)
        self._check_name_ranges(model, result)
        self._check_features(model, result)
        self._check_outputs(model, result)
        self._check_nodes(model, result)
        self._check_field_refs(model, result)
        self._check_tensor_entries(model, result)
        self._check_functions(model, result)
        self._check_expression_text(model, result)
        self._check_verification(model, result)
        self._check_warmup(model, result)
        self._check_sample_inputs(model, result)

        if use_registry:
            try:
                from .registry import (
                    get_function_registry,
                    get_operator_registry,
                )
                op_reg = get_operator_registry()
                fn_reg = get_function_registry()
            except FileNotFoundError:
                result.error(
                    "registry",
                    "Registry files not found — skipping registry-based checks. "
                    "Pass use_registry=False to suppress this warning.",
                )
            else:
                imported_fn_ns = [imp.namespace for imp in model.function_imports]
                self._fn_import_versions = {imp.namespace: imp.version
                                            for imp in model.function_imports}
                self._check_operator_imports(model, op_reg, result)
                tensor_entry_map = {e.id: e for e in model.tensor_entries if e.id}
                # Composite nodes too: their operators are registry operators.
                for node_path, node in self._walk_nodes(model.nodes):
                    self._check_node_registry(node, node_path, op_reg, result,
                                              tensor_entry_map)
                self._check_expressions_registry(model, fn_reg, imported_fn_ns, result)

        return result

    # ── expression text (rule 12.12) ──────────────────────────────────────

    def _check_expression_text(self, model: OMLEModel, r: ValidationResult) -> None:
        """Each expression's text parsed (12.12)."""
        for path, node in self._walk_nodes(model.nodes):
            for attr in node.attributes:
                if attr._expr_error is not None:
                    r.error(f"{path}({node.name!r}).attrs[{attr.name!r}]",
                            f"{attr._expr_error} (rule 12.12)")
        for i, fn in enumerate(model.functions):
            if fn._body_error is not None:
                r.error(f"functions[{i}]({fn.name!r}).body", f"{fn._body_error} (rule 12.12)")

    # ── metadata ──────────────────────────────────────────────────────────────

    def _check_metadata(self, model: OMLEModel, r: ValidationResult) -> None:
        fv = model.metadata.format_version
        if not fv:
            r.error("metadata.format_version", "format_version must not be empty")
        elif parse_format_version(fv) is None:
            r.error("metadata.format_version",
                    f"format_version {fv!r} is not a MAJOR.MINOR.PATCH version")
        elif not is_readable_format(fv):
            # Older than the oldest format whose field numbers this one keeps,
            # or another MAJOR: this document was decoded against the wrong
            # field numbers, so nothing else about it can be trusted,
            # verification cases included.
            r.error("metadata.format_version",
                    f"format_version {fv} cannot be read by this library "
                    f"({FORMAT_VERSION}), which reads {OLDEST_FORMAT_VERSION} "
                    f"through {FORMAT_VERSION} (and newer MINORs of its MAJOR); "
                    f"re-export the model")
        elif not is_supported_format(fv) and not model.verification:
            # An advisory, not an error, and only when the model carries nothing
            # that could settle the question. A model with verification cases
            # states what its producer computed; a runtime that reproduces those
            # outputs has shown it executes the model correctly, whatever schema
            # version the document declares. That check belongs at load time,
            # so a static validator with no way to run it stays quiet.
            #
            # Without verification cases the version is the only evidence there
            # is, and a mismatch is worth saying out loud: unknown fields are
            # dropped silently, so a newer schema can change what an existing
            # node means and the only symptom is different numbers.
            r.warning("metadata.format_version",
                      f"format_version {fv} is not implemented by this library "
                      f"({FORMAT_VERSION}), and the model carries no "
                      f"verification cases to confirm a consumer reads it "
                      f"correctly")

    # ── inputs ────────────────────────────────────────────────────────────────

    def _check_inputs(self, model: OMLEModel, r: ValidationResult) -> None:
        seen: set[str] = set()
        for i, spec in enumerate(model.inputs):
            if not spec.name:
                r.error(f"inputs[{i}].name", "Input name must not be empty")
                continue
            if spec.name in seen:
                r.error(f"inputs[{i}].name", f"Duplicate input name: {spec.name!r}")
            seen.add(spec.name)

    # ── name ranges ───────────────────────────────────────────────────────────

    def _check_name_range(self, nr: NameRange, path: str, r: ValidationResult) -> None:
        if nr.start < 0:
            r.error(path, f"NameRange.start must be >= 0, got {nr.start}")
        if nr.end < nr.start:
            r.error(path, f"NameRange.end ({nr.end}) must be >= start ({nr.start})")
        if nr.width < 0:
            r.error(path, f"NameRange.width must be >= 0, got {nr.width}")

    def _check_name_ranges(self, model: OMLEModel, r: ValidationResult) -> None:
        for i, spec in enumerate(model.inputs):
            for j, feat in enumerate(spec.features):
                if feat.range is not None:
                    self._check_name_range(feat.range, f"inputs[{i}].features[{j}].range", r)
        for i, node in enumerate(model.nodes):
            for j, inp in enumerate(node.inputs):
                if inp.range is not None:
                    self._check_name_range(
                        inp.range, f"nodes[{i}].inputs[{j}].range", r
                    )

    # ── features ──────────────────────────────────────────────────────────────

    def _check_features(self, model: OMLEModel, r: ValidationResult) -> None:
        """Rules 4.1-4.3 (an input's features) and 4.6 (target names)."""
        for i, spec in enumerate(model.inputs):
            shape = spec.type.shape if spec.type is not None else []
            column = len(shape) <= 1
            width = shape[-1] if not column else 1
            if column and len(spec.features) > 1:
                r.error(f"inputs[{i}].features",
                        f"An [N] input has at most one feature, got {len(spec.features)}")
            seen: set[str] = set()
            for j, feat in enumerate(spec.features):
                path = f"inputs[{i}].features[{j}]"
                if column:
                    if feat.range is not None or feat.name:
                        r.error(path, f"The feature of [N] input {spec.name!r} sets no "
                                      "name or range: its name is the input's")
                    continue
                expanded = feat.expand_names()
                if not expanded:
                    r.error(path, "Feature has no name or range set")
                    continue
                for nm in expanded:
                    if nm in seen:
                        r.error(path, f"Duplicate feature name: {nm!r}")
                    seen.add(nm)
                if width > 0 and not (0 <= feat.index
                                      and feat.index + len(expanded) <= width):
                    r.error(f"{path}.index",
                            f"Feature columns {feat.index}..{feat.index + len(expanded) - 1} "
                            f"fall outside input {spec.name!r}'s {width} columns")
        seen_targets: set[str] = set()
        for i, tgt in enumerate(model.targets):
            if tgt.name in seen_targets:
                r.error(f"targets[{i}].name", f"Duplicate target name: {tgt.name!r}")
            seen_targets.add(tgt.name)

    # ── outputs ───────────────────────────────────────────────────────────────

    def _check_outputs(self, model: OMLEModel, r: ValidationResult) -> None:
        resolvable: set[str] = {spec.name for spec in model.inputs}
        for node in model.nodes:
            for out in node.outputs:
                resolvable.add(out.name)

        target_map = {tgt.name: tgt for tgt in model.targets}

        seen_output_names: set[str] = set()
        for i, spec in enumerate(model.outputs):
            if not spec.name:
                r.error(f"outputs[{i}].name", "Output name must not be empty")
                continue
            if spec.name in seen_output_names:
                r.error(f"outputs[{i}].name", f"Duplicate output name: {spec.name!r}")
            seen_output_names.add(spec.name)

            if spec.name not in resolvable:
                r.error(f"outputs[{i}].name",
                        f"Output name {spec.name!r} does not resolve to any input "
                        "or node output")

            # Probability binding check
            if spec.role == OutputRole.PROBABILITY and spec.binding:
                tgt_name = spec.binding.target_name
                if tgt_name and tgt_name in target_map:
                    tgt = target_map[tgt_name]
                    n_classes = len(tgt.class_labels)
                    n_bound_vals = len(spec.binding.values)
                    if tgt.kind in (TargetKind.BINARY, TargetKind.MULTICLASS):
                        if n_bound_vals > 1 and spec.type and spec.type.shape:
                            last_dim = spec.type.shape[-1]
                            if last_dim != n_classes:
                                r.error(
                                    f"outputs[{i}]",
                                    f"PROBABILITY output last dimension ({last_dim}) "
                                    f"must equal number of class labels ({n_classes}) "
                                    f"for target {tgt_name!r}",
                                )

    # ── nodes ─────────────────────────────────────────────────────────────────

    def _check_nodes(self, model: OMLEModel, r: ValidationResult) -> None:
        seen_node_names: set[str] = set()
        for i, node in enumerate(model.nodes):
            if not node.name:
                r.error(f"nodes[{i}].name", "Node name must not be empty")
            elif node.name in seen_node_names:
                r.error(f"nodes[{i}].name", f"Duplicate node name: {node.name!r}")
            seen_node_names.add(node.name)

            self._check_node_outputs_unique(node, i, r)
            self._check_tree_bodies(node, f"nodes[{i}]({node.name!r})", r)

        sources = {f.name for f in model.metadata.source_frameworks}
        for npath, node in self._walk_nodes(model.nodes):
            npath = f"{npath}({node.name!r})"
            self._check_task_types(node, npath, r)
            self._check_node_metadata(node, npath, sources, r)
        self._check_dag(model.nodes, r)

    # ── task types (rules 16.0.1, 16.3.5 - 16.3.7) ───────────────────────────

    _TRANSFORM_ROLES = (OutputRole.TRANSFORMED_VALUE, OutputRole.OUTPUT_ROLE_UNSPECIFIED)

    @staticmethod
    def _check_task_types(node: Node, path: str, r: ValidationResult) -> None:
        for key in ("tree", "tree_ensemble", "naive_bayes", "clustering", "svm",
                    "neural_network", "anomaly_detection"):
            body = getattr(node, key)
            if body is None:
                continue
            tasks = [(f"{path}.{key}", getattr(body, "task_type", None))]
            if key == "tree_ensemble":
                tasks += [(f"{path}.{key}.trees[{t}]", getattr(tree, "task_type", None))
                          for t, tree in enumerate(body.trees)]
            for bpath, task in tasks:
                if task == TaskType.TRANSFORM:
                    r.error(f"{bpath}.task_type",
                            "task_type TRANSFORM is defined for Linear only (rule 16.0.1)")
        lin = node.linear
        if lin is None:
            return
        lpath = f"{path}.linear"
        task = lin.task_type
        if task == TaskType.TASK_TYPE_UNSPECIFIED:
            r.error(f"{lpath}.task_type",
                    "a Linear's task_type must be set; a linear transform is TRANSFORM (rule 16.3.5)")
            return
        if task != TaskType.TRANSFORM:
            for k, out in enumerate(node.outputs):
                if out.role == OutputRole.TRANSFORMED_VALUE:
                    r.error(f"{path}.outputs[{k}].role",
                            f"a {lin.task_type.name} Linear gives no TRANSFORMED_VALUE output; "
                            "a linear transform has task_type TRANSFORM (rule 16.3.7)")
            return
        if len(node.outputs) != 1:
            r.error(f"{path}.outputs",
                    f"a TRANSFORM Linear gives exactly one output, not {len(node.outputs)} (rule 16.3.6)")
        for k, out in enumerate(node.outputs):
            if out.role not in ModelValidator._TRANSFORM_ROLES:
                r.error(f"{path}.outputs[{k}].role",
                        f"a TRANSFORM Linear's output has role TRANSFORMED_VALUE, not {out.role.name} "
                        "(rule 16.3.6)")
            b = out.binding
            if b is not None and (b.target_name or b.values or b.rank or b.attributes):
                r.error(f"{path}.outputs[{k}].binding",
                        "a TRANSFORM Linear's output has no binding (rule 16.3.6)")
        if lin.post_transform not in (PostTransform.POST_TRANSFORM_UNSPECIFIED, PostTransform.IDENTITY):
            r.error(f"{lpath}.post_transform",
                    f"a TRANSFORM Linear has no post_transform, not {lin.post_transform.name} (rule 16.3.6)")
        for fld in ("weight_covariances", "noise_precision"):
            if getattr(lin, fld) is not None:
                r.error(f"{lpath}.{fld}", f"a TRANSFORM Linear has no {fld} (rule 16.3.6)")

    # ── node metadata (rules 19.5, 19.6) ──────────────────────────────────────

    SOURCE_KEYS = ("omle.source.framework", "omle.source.class", "omle.source.step")

    @staticmethod
    def _check_node_metadata(node: Node, path: str, sources: set, r: ValidationResult) -> None:
        for key, value in node.metadata.items():
            if not key.startswith("omle."):
                continue
            if key not in ModelValidator.SOURCE_KEYS:
                r.warning(f"{path}.metadata[{key!r}]",
                          f"{key!r} is not a key the format defines; 'omle.' keys are reserved (rule 19.5)")
            elif not value:
                r.warning(f"{path}.metadata[{key!r}]", f"{key!r} is empty (rule 19.5)")
            elif key == "omle.source.framework" and value not in sources:
                r.warning(f"{path}.metadata[{key!r}]",
                          f"{value!r} is not one of metadata.source_frameworks (rule 19.6)")

    # ── field references (rules 8.9-8.12, 11.17, 12.1) ─────────────────────────

    @staticmethod
    def _input_columns(spec) -> "tuple[bool, int, list[str]]":
        """(is [N], width or -1, column names) of a model input."""
        shape = spec.type.shape if spec.type is not None else []
        if len(shape) <= 1:
            return True, 1, [spec.name]
        width = 1
        for d in shape[1:]:
            width = -1 if d < 0 or width < 0 else width * d
        names = [""] * max(width, 0)
        for feat in spec.features:
            for k, nm in enumerate(feat.expand_names()):
                col = feat.index + k
                if col >= len(names):
                    names.extend([""] * (col + 1 - len(names)))
                names[col] = nm
        return False, width, names

    @staticmethod
    def _output_columns(out) -> "tuple[bool | None, int, list[str]]":
        """(is [N] (None: undeclared), width or -1, field_names) of a NodeOutput."""
        if out.type is None:
            return None, -1, list(out.field_names)
        shape = out.type.shape
        if len(shape) <= 1:
            return True, 1, list(out.field_names)
        width = 1
        for d in shape[1:]:
            width = -1 if d < 0 or width < 0 else width * d
        return False, width, list(out.field_names)

    def _check_field_refs(self, model: OMLEModel, r: ValidationResult) -> None:
        """A field reference names one column of an [N, D] value that names its
        columns (8.9); a composite's inputs are whole values (11.17); TakeSlots
        names are its own inputs' column names. Only references with a field are
        resolved here: the names of whole values are not checked."""
        scope = {spec.name: self._input_columns(spec) for spec in model.inputs if spec.name}
        self._check_field_scope(model.nodes, scope, "nodes", r)

    def _check_field_scope(self, nodes, scope: dict, path: str, r: ValidationResult) -> None:
        from .ir.types import NameRef

        def check(ref, where: str) -> None:
            if not isinstance(ref, NameRef) or not ref.field:
                return
            label = f"{ref.value!r} field {ref.field!r}"
            if ref.value not in scope:
                r.error(where, f"Field reference {label}: no value {ref.value!r} "
                               "in this scope (rule 8.2)")
                return
            column, width, names = scope[ref.value]
            if column:
                r.error(where, f"Field reference {label}: {ref.value!r} is an [N] value, "
                               "which has no fields (rule 8.9)")
                return
            count = names.count(ref.field)
            if count != 1:
                r.error(where, f"Field reference {label}: "
                        + ("no column of that name" if count == 0 else
                           f"the name is given to {count} columns") + " (rule 8.9)")
                return
            if width >= 0 and names.index(ref.field) >= width:
                r.error(where, f"Field reference {label} is past the value's "
                               f"{width} columns (rule 8.9)")

        def walk_expr(e, where: str) -> None:
            if e is None:
                return
            check(e.ref, where)
            if e.apply is not None:
                for arg in e.apply.arguments:
                    walk_expr(arg, where)

        def walk_pred(p, where: str) -> None:
            if p is None:
                return
            if p.simple is not None:
                check(p.simple.column, where)
            if p.simple_set is not None:
                check(p.simple_set.column, where)
            if p.compound is not None:
                for child in p.compound.predicates:
                    walk_pred(child, where)

        for i, node in enumerate(nodes or []):
            npath = f"{path}[{i}]({node.name!r})"
            if node.composite is not None:
                local: dict = {}
                alias = {a.from_name: a.to_name for a in node.composite.input_aliases}
                for j, inp in enumerate(node.inputs):
                    if inp.name is None:
                        continue
                    if inp.name.field:
                        r.error(f"{npath}.inputs[{j}]",
                                f"A composite's input names field {inp.name.field!r} of "
                                f"{inp.name.value!r}: its inputs are whole values, and its "
                                "internal nodes read their fields (rule 11.17)")
                        continue
                    if inp.name.value in scope:
                        local[alias.get(inp.name.value, inp.name.value)] = scope[inp.name.value]
                self._check_field_scope(node.composite.nodes, local,
                                        f"{npath}.composite.nodes", r)
            else:
                for j, inp in enumerate(node.inputs):
                    check(inp.name, f"{npath}.inputs[{j}]")
                for attr in node.attributes:
                    walk_expr(attr.expr, f"{npath}.attributes[{attr.name!r}]")
                    walk_pred(attr.predicate, f"{npath}.attributes[{attr.name!r}]")
                trees = ([node.tree] if node.tree is not None else []) + (
                    list(node.tree_ensemble.trees) if node.tree_ensemble is not None else [])
                for t in trees:
                    for cp in t.complex_predicates:
                        walk_pred(cp.predicate, f"{npath}.complex_predicates")
                if node.op == "TakeSlots" and node.domain in ("", "omle.core"):
                    self._check_take_slot_names(node, scope, npath, r)
            for j, out in enumerate(node.outputs):
                if not out.name:
                    continue
                fn = [f for f in out.field_names if f]
                dups = sorted({f for f in fn if fn.count(f) > 1})
                if dups:
                    r.warning(f"{npath}.outputs[{j}].field_names",
                              f"Field names {dups} are given to more than one column, so "
                              "no reference can name them (rule 8.12)")
                scope[out.name] = self._output_columns(out)

    @staticmethod
    def _check_take_slot_names(node, scope: dict, npath: str, r: ValidationResult) -> None:
        """TakeSlots names: each must name exactly one column of its own inputs.
        Checked only when every input's columns are known."""
        names_attr = next((a for a in node.attributes if a.name == "names"), None)
        if names_attr is None or not names_attr.strings:
            return
        slots: list[str] = []
        for inp in node.inputs:
            if inp.name is None or inp.name.field or inp.name.value not in scope:
                return
            column, width, names = scope[inp.name.value]
            if column or width == 1:
                slots.append(names[0] if len(names) == 1 and names[0] else inp.name.value)
            elif width < 0 or len(names) != width:
                return
            else:
                slots.extend(names)
        for nm in names_attr.strings:
            count = slots.count(nm)
            if count != 1:
                r.error(f"{npath}.attributes['names']",
                        f"TakeSlots name {nm!r} names "
                        + ("no column" if count == 0 else f"{count} columns")
                        + " of its inputs")

    # ── tree structure (rules 16.1.4 - 16.1.6) ────────────────────────────────

    def _check_tree_bodies(self, node: Node, path: str, r: ValidationResult) -> None:
        if node.tree is not None:
            self._check_tree_walk(node.tree, f"{path}.tree", r)
        if node.tree_ensemble is not None:
            for t, tree in enumerate(node.tree_ensemble.trees):
                self._check_tree_walk(tree, f"{path}.tree_ensemble.trees[{t}]", r)
        if node.composite is not None:
            for j, inner in enumerate(node.composite.nodes):
                self._check_tree_bodies(inner, f"{path}.composite.nodes[{j}]({inner.name!r})", r)

    @staticmethod
    def _check_tree_walk(tree, path: str, r: ValidationResult) -> None:
        """Every walk from the root, node 0, must end at a leaf.

        A walk follows a branch node's children (16.1.4) and its default_child
        (16.1.6), the edge a missing value takes. Every index must be in range,
        no edge may lead back to a node on the current path (16.1.5: a walk
        would never end), and a branch node must have somewhere to go.
        """
        n = tree.num_nodes
        if n <= 0 or len(tree.node_kind) != n:
            return                        # array lengths are rule 16.1.1's concern
        from .ir.enums import TreeNodeKind
        has_offsets = len(tree.children_offset) == n and len(tree.children_count) == n
        has_default = len(tree.default_child) == n

        def edges(i: int):
            out = []
            if has_offsets:
                lo, cnt = tree.children_offset[i], tree.children_count[i]
                if lo < 0 or cnt < 0 or lo + cnt > len(tree.children_index):
                    r.error(path, f"node {i}: children slice [{lo}, {lo + cnt}) is outside "
                                  f"children_index (length {len(tree.children_index)})")
                    return out
                out += [("child", c) for c in tree.children_index[lo:lo + cnt]]
            if has_default:
                out.append(("default_child", tree.default_child[i]))
            return out

        state = [0] * n                    # 0 unvisited, 1 on the current path, 2 done
        stack = [(0, None)]
        state[0] = 1
        while stack:
            i, pending = stack[-1]
            if pending is None:
                if tree.node_kind[i] == TreeNodeKind.LEAF:
                    state[i] = 2
                    stack.pop()
                    continue
                pending = edges(i)
                if not pending:
                    r.error(path, f"node {i} is a branch with no children and no default_child: "
                                  f"a walk reaching it ends at no leaf (rule 16.1.5)")
                stack[-1] = (i, pending)
            if not pending:
                state[i] = 2
                stack.pop()
                continue
            kind, c = pending.pop(0)
            rule = "16.1.6" if kind == "default_child" else "16.1.4"
            if not 0 <= c < n:
                r.error(path, f"node {i}: {kind} {c} is outside [0, {n}) (rule {rule})")
                continue
            if state[c] == 1:
                r.error(path, f"node {i}: {kind} {c} leads back to node {c} on the path from "
                              f"the root, so a walk would never end (rule 16.1.5)")
                continue
            if state[c] == 0:
                state[c] = 1
                stack.append((c, None))

    def _check_node_outputs_unique(self, node: Node, node_idx: int,
                                    r: ValidationResult) -> None:
        seen_names: set[str] = set()
        seen_role_binding: set[tuple] = set()

        for j, out in enumerate(node.outputs):
            path = f"nodes[{node_idx}].outputs[{j}]"
            if not out.name:
                r.error(path + ".name", "NodeOutput name must not be empty")
                continue
            if out.name in seen_names:
                r.error(path + ".name",
                        f"Duplicate NodeOutput name {out.name!r} in node {node.name!r}")
            seen_names.add(out.name)

            # Only enforce (role, binding) uniqueness when a semantic role is set.
            # Outputs with unspecified roles (e.g. intermediate Split outputs) are
            # distinguished solely by name, not by role/binding.
            if out.role != OutputRole.OUTPUT_ROLE_UNSPECIFIED:
                binding_key = (
                    out.role.name,
                    out.binding.target_name if out.binding else "",
                    tuple(v.value for v in out.binding.values) if out.binding else (),
                )
                if binding_key in seen_role_binding:
                    r.error(path, f"Duplicate (role, binding) pair in node {node.name!r}")
                seen_role_binding.add(binding_key)

    def _check_dag(self, nodes: list[Node], r: ValidationResult) -> None:
        """Verify the top-level node graph is a DAG (no cycles)."""
        # Build dependency edges based on input/output names
        produces: dict[str, str] = {}  # output_name -> node_name
        for node in nodes:
            for out in node.outputs:
                if out.name:
                    produces[out.name] = node.name

        deps: dict[str, set[str]] = {node.name: set() for node in nodes}
        for node in nodes:
            for inp in node.inputs:
                if inp.name and inp.name in produces:
                    deps[node.name].add(produces[inp.name])

        # Topological sort (Kahn's algorithm)
        from collections import deque
        in_degree: dict[str, int] = {n: 0 for n in deps}
        for node_deps in deps.values():
            for dep in node_deps:
                if dep in in_degree:
                    in_degree[dep] += 1

        # Reverse: we need successors
        successors: dict[str, list[str]] = {n: [] for n in deps}
        for node_name, node_deps in deps.items():
            for dep in node_deps:
                if dep in successors:
                    successors[dep].append(node_name)

        in_degree_fwd: dict[str, int] = {n: 0 for n in deps}
        for node_name, node_deps in deps.items():
            in_degree_fwd[node_name] = len(node_deps)

        queue: deque[str] = deque(n for n, d in in_degree_fwd.items() if d == 0)
        processed = 0
        while queue:
            node_name = queue.popleft()
            processed += 1
            for succ in successors.get(node_name, []):
                in_degree_fwd[succ] -= 1
                if in_degree_fwd[succ] == 0:
                    queue.append(succ)

        if processed < len(deps):
            cycle_nodes = [n for n, d in in_degree_fwd.items() if d > 0]
            r.error("nodes", f"Graph contains a cycle involving nodes: {cycle_nodes}")

    # ── tensor entries ─────────────────────────────────────────────────────────

    def _check_tensor_entries(self, model: OMLEModel, r: ValidationResult) -> None:
        seen: set[str] = set()
        for i, entry in enumerate(model.tensor_entries):
            if not entry.id:
                r.error(f"tensor_entries[{i}].id", "TensorEntry id must not be empty")
                continue
            if entry.id in seen:
                r.error(f"tensor_entries[{i}].id",
                        f"Duplicate constant name: {entry.id!r}")
            seen.add(entry.id)

    # ── functions ─────────────────────────────────────────────────────────────

    def _check_functions(self, model: OMLEModel, r: ValidationResult) -> None:
        seen: set[str] = set()
        for i, fn in enumerate(model.functions):
            if not fn.name:
                r.error(f"functions[{i}].name", "Function name must not be empty")
                continue
            if fn.name in seen:
                r.error(f"functions[{i}].name",
                        f"Duplicate function name: {fn.name!r} (rule 13.1)")
            seen.add(fn.name)
            # Rule 13.2: not the name of a function of an imported namespace.
            try:
                from .registry import get_function_registry
                clash = [imp.namespace for imp in model.function_imports
                         if get_function_registry().get(imp.namespace, fn.name) is not None]
            except FileNotFoundError:
                clash = []
            if clash:
                r.error(f"functions[{i}].name",
                        f"Function {fn.name!r} is also a function of the imported namespace "
                        f"{clash[0]!r} (rule 13.2)")

            # Check parameter name uniqueness
            param_names: set[str] = set()
            for j, param in enumerate(fn.parameters):
                if not param.name:
                    r.error(f"functions[{i}].parameters[{j}].name",
                            "Parameter name must not be empty")
                elif param.name in param_names:
                    r.error(f"functions[{i}].parameters[{j}].name",
                            f"Duplicate parameter name {param.name!r} in function {fn.name!r} "
                            "(rule 13.3)")
                param_names.add(param.name)

            # Rule 13.5: the body reads its parameters only.
            def refs(e):
                if e is None:
                    return
                if e.ref is not None:
                    yield e.ref.value if hasattr(e.ref, "value") else e.ref
                if e.apply is not None:
                    for a in e.apply.arguments:
                        yield from refs(a)
            for name in sorted({n for n in refs(fn.body)} - param_names):
                r.error(f"functions[{i}]({fn.name!r}).body",
                        f"Function {fn.name!r} reads {name!r}, which is not one of its "
                        "parameters (rule 13.5)")

        # Check for recursion (self-calls and mutual recursion)
        self._check_function_recursion(model.functions, r)

    def _check_function_recursion(self, functions: list[DefineFunction],
                                   r: ValidationResult) -> None:

        fn_names = {fn.name for fn in functions}

        def collect_calls(expr: Optional["Expression"]) -> set[str]:
            if expr is None:
                return set()
            calls: set[str] = set()
            if expr.apply:
                calls.add(expr.apply.function)
                for arg in expr.apply.arguments:
                    calls |= collect_calls(arg)
            return calls & fn_names

        # Build call graph
        call_graph: dict[str, set[str]] = {}
        for fn in functions:
            call_graph[fn.name] = collect_calls(fn.body)

        # DFS cycle check
        def has_cycle(name: str, visiting: set[str], visited: set[str]) -> bool:
            if name in visiting:
                return True
            if name in visited:
                return False
            visiting.add(name)
            for callee in call_graph.get(name, set()):
                if has_cycle(callee, visiting, visited):
                    return True
            visiting.discard(name)
            visited.add(name)
            return False

        visited: set[str] = set()
        for fn in functions:
            if has_cycle(fn.name, set(), visited):
                r.error(f"functions[{fn.name}]",
                        f"Function {fn.name!r} is involved in a recursive call cycle (rule 13.7)")


    # ── verification / warmup / sample_inputs ────────────────────────────────

    def _tensor_entry_ids(self, model: OMLEModel) -> set[str]:
        return {e.id for e in model.tensor_entries if e.id}

    def _check_tensor_refs(self, refs, path: str, valid_ids: set[str],
                           valid_names: Optional[set[str]], label: str,
                           r: ValidationResult) -> None:
        """Validate a list of TensorRefs: ids must exist; inner tensor names must
        match *valid_names* when provided."""
        seen_names: set[str] = set()
        for k, ref in enumerate(refs):
            ref_path = f"{path}[{k}]"
            if not ref.id:
                r.error(ref_path, f"{label} TensorRef id must not be empty")
                continue
            if ref.id not in valid_ids:
                r.error(ref_path,
                        f"{label} TensorRef {ref.id!r} does not match any tensor_entry id")
                continue
            if valid_names is not None:
                # Resolve to the inner tensor name
                entry = next((e for e in self._model_entries if e.id == ref.id), None)
                if entry is not None:
                    tensor = entry.dense if entry.dense is not None else entry.sparse
                    inner_name = tensor.name if tensor is not None else ""
                    if inner_name not in valid_names:
                        r.error(ref_path,
                                f"{label} tensor {ref.id!r} has inner name {inner_name!r} "
                                f"which does not match any model {label.lower()} name")
                    if inner_name in seen_names:
                        r.error(ref_path,
                                f"{label} tensor name {inner_name!r} appears more than once "
                                "in the same case")
                    seen_names.add(inner_name)

    def _check_verification(self, model: OMLEModel, r: ValidationResult) -> None:
        if not model.verification:
            return
        self._model_entries = model.tensor_entries
        valid_ids = self._tensor_entry_ids(model)
        input_names = {s.name for s in model.inputs}
        output_names = {s.name for s in model.outputs}

        v = model.verification
        if v.tolerance:
            tol = v.tolerance
            for field in ("atol", "rtol"):
                scalar = getattr(tol, field)
                if scalar is None:
                    continue
                # Tolerances round-trip through proto as Scalar messages, but
                # hand-built models often set a plain float; accept both.
                value = scalar.value if isinstance(scalar, Scalar) else scalar
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    r.error(f"verification.tolerance.{field}",
                            f"{field} must be a numeric scalar, got {value!r}")
                elif value < 0:
                    r.error(f"verification.tolerance.{field}",
                            f"{field} must be >= 0, got {value}")

        for i, case in enumerate(v.cases):
            base = f"verification.cases[{i}]"
            self._check_tensor_refs(case.inputs, f"{base}.inputs",
                                    valid_ids, input_names, "Input", r)
            self._check_tensor_refs(case.expected_outputs, f"{base}.expected_outputs",
                                    valid_ids, output_names, "Output", r)

    def _check_warmup(self, model: OMLEModel, r: ValidationResult) -> None:
        if not model.warmup:
            return
        self._model_entries = model.tensor_entries
        valid_ids = self._tensor_entry_ids(model)
        input_names = {s.name for s in model.inputs}

        for i, case in enumerate(model.warmup.cases):
            base = f"warmup.cases[{i}]"
            # repeat == 0 means "use default (1)"; negative values are invalid
            if case.repeat < 0:
                r.error(f"{base}.repeat",
                        f"repeat must be >= 0 (0 = default 1), got {case.repeat}")
            self._check_tensor_refs(case.inputs, f"{base}.inputs",
                                    valid_ids, input_names, "Input", r)

    def _check_sample_inputs(self, model: OMLEModel, r: ValidationResult) -> None:
        if not model.sample_inputs:
            return
        self._model_entries = model.tensor_entries
        valid_ids = self._tensor_entry_ids(model)
        input_names = {s.name for s in model.inputs}

        for i, case in enumerate(model.sample_inputs.cases):
            self._check_tensor_refs(case.inputs, f"sample_inputs.cases[{i}].inputs",
                                    valid_ids, input_names, "Input", r)

    # ── registry: operator imports ────────────────────────────────────────────

    @staticmethod
    def _walk_nodes(nodes, path: str = "nodes"):
        """(path, node) for every node, those inside composites included."""
        for i, node in enumerate(nodes or []):
            p = f"{path}[{i}]"
            yield p, node
            if node.composite is not None:
                yield from ModelValidator._walk_nodes(node.composite.nodes,
                                                      f"{p}.composite.nodes")

    def _check_operator_imports(self, model: OMLEModel, op_reg, r: ValidationResult) -> None:
        """A node in a standard namespace, in a composite too, needs that
        namespace declared in operator_imports."""
        declared = {imp.namespace for imp in model.operator_imports}
        versions = {imp.namespace: imp.version for imp in model.operator_imports}
        for path, node in self._walk_nodes(model.nodes):
            if not node.domain:
                continue
            if op_reg.known_namespace(node.domain) and node.domain not in declared:
                r.error(
                    f"{path}.domain",
                    f"Node {node.name!r} uses namespace {node.domain!r} "
                    "which is not declared in operator_imports",
                )
            # Rule 17.8: on_unknown / on_missing came with omle.feature 0.5.
            if node.domain == "omle.feature":
                policies = [a.name for a in node.attributes if a.name in ("on_unknown", "on_missing")]
                imported = versions.get("omle.feature")
                if policies and imported and _version_key(imported) < _version_key("0.5"):
                    r.error(f"{path}.attrs[{policies[0]!r}]",
                            f"Node {node.name!r} sets {policies[0]}, which needs an import of "
                            f"omle.feature 0.5 or later; the model imports {imported} (rule 17.8)")

    # ── registry: per-node operator checks ───────────────────────────────────

    # Maps structured operator body_type → the attribute name on Node that should be set
    _BODY_TYPE_TO_FIELD: dict[str, str] = {
        "tree": "tree",
        "tree_ensemble": "tree_ensemble",
        "linear": "linear",
        "naive_bayes": "naive_bayes",
        "clustering": "clustering",
    }

    def _check_node_registry(self, node: Node, node_path: str,
                              op_reg, r: ValidationResult,
                              tensor_entry_map: dict | None = None) -> None:
        if not node.domain or not node.op:
            return
        if not op_reg.known_namespace(node.domain):
            return  # vendor/custom namespace — skip

        op_def = op_reg.get(node.domain, node.op)
        if op_def is None:
            r.error(
                f"{node_path}.op",
                f"Unknown operator {node.op!r} in namespace {node.domain!r}",
            )
            return

        path = f"{node_path}({node.name!r})"
        attr_map = {a.name: a for a in node.attributes}

        # Required attributes present
        for req in op_def.required_attrs():
            if req not in attr_map:
                r.error(path, f"Missing required attribute {req!r} for operator {node.op!r}")

        # Enum-constrained attribute values
        for attr_def in op_def.attributes:
            if not attr_def.enum_values:
                continue
            if attr_def.name not in attr_map:
                continue
            node_attr = attr_map[attr_def.name]
            val = node_attr.s  # enum attributes are always string-typed
            if val is not None and val not in attr_def.enum_values:
                r.error(
                    f"{path}.attributes[{attr_def.name!r}]",
                    f"Attribute {attr_def.name!r} value {val!r} is not a valid "
                    f"enum value; expected one of {attr_def.enum_values}",
                )

        # No more outputs than the operator declares (unless one is variadic).
        # An omle.feature operator given several inputs still writes one output.
        if op_def.max_outputs is not None and len(node.outputs) > op_def.max_outputs:
            r.error(
                path,
                f"Operator {node.op!r} has {op_def.max_outputs} output"
                f"{'' if op_def.max_outputs == 1 else 's'}; the node declares "
                f"{len(node.outputs)}",
            )
        # No fewer than its required outputs (rule 17.7).
        if len(node.outputs) < op_def.min_outputs:
            r.error(
                path,
                f"Operator {node.op!r} requires {op_def.min_outputs} output"
                f"{'' if op_def.min_outputs == 1 else 's'}; the node declares "
                f"{len(node.outputs)}",
            )

        # Structured operators: correct body field must be set
        if op_def.kind == "structured" and op_def.body_type:
            expected_field = self._BODY_TYPE_TO_FIELD.get(op_def.body_type)
            if expected_field and getattr(node, expected_field, None) is None:
                r.error(
                    path,
                    f"Operator {node.op!r} (kind=structured, body_type={op_def.body_type!r}) "
                    f"requires node.{expected_field} to be set",
                )

        # Operator-specific rules
        self._check_node_op_specific(node, node_path, op_def, attr_map, r,
                                     tensor_entry_map or {})

    def _check_node_op_specific(self, node: Node, node_path: str,
                                 op_def, attr_map: dict, r: ValidationResult,
                                 tensor_entry_map: dict | None = None) -> None:
        if tensor_entry_map is None:
            tensor_entry_map = {}
        path = f"{node_path}({node.name!r})"

        if op_def.name == "Split":
            sections_attr = attr_map.get("sections")
            if sections_attr is not None and sections_attr.ints is not None:
                sections = sections_attr.ints
                # Each section must be positive
                for k, s in enumerate(sections):
                    if s <= 0:
                        r.error(path, f"Split: sections[{k}] = {s} must be positive")
                # Number of outputs must equal len(sections)
                n_out = len(node.outputs)
                if n_out != len(sections):
                    r.error(
                        path,
                        f"Split: number of outputs ({n_out}) must equal "
                        f"len(sections) ({len(sections)})",
                    )

        elif op_def.name == "Cast" and node.domain == "omle.core":
            # One output per input, in order (omle.core 0.4). A NameRange
            # input names end - start inputs.
            n_in = sum(max(i.range.end - i.range.start, 0) if i.range is not None else 1
                       for i in node.inputs)
            if len(node.outputs) != n_in:
                r.error(
                    path,
                    f"Cast: one output per input; the node has {n_in} input"
                    f"{'' if n_in == 1 else 's'} and {len(node.outputs)} output"
                    f"{'' if len(node.outputs) == 1 else 's'}",
                )

        elif op_def.name == "Imputer":
            has_fill_value = "fill_value" in attr_map
            has_fill_tensor = "fill_tensor" in attr_map
            if has_fill_value and has_fill_tensor:
                r.error(path, "Imputer: only one of fill_value or fill_tensor may be set")
            elif not has_fill_value and not has_fill_tensor:
                r.error(path, "Imputer: exactly one of fill_value or fill_tensor must be provided")

        elif op_def.name == "OneHotEncoder":
            categories_attr = attr_map.get("categories")
            k = None
            if categories_attr is not None:
                if categories_attr.strings is not None:
                    k = len(categories_attr.strings)
                elif (categories_attr.tensor_ref is not None
                      and categories_attr.tensor_ref.id in tensor_entry_map):
                    entry = tensor_entry_map[categories_attr.tensor_ref.id]
                    if entry.dense is not None and entry.dense.string_data is not None:
                        k = len(entry.dense.string_data)
            if k is not None:
                # y holds every column's indicator block side by side, so it
                # is as wide as all the categories. Checked only when it
                # declares a matrix shape with a known width.
                out = node.outputs[0] if len(node.outputs) == 1 else None
                width = (out.type.shape[-1] if out is not None and out.type
                         and len(out.type.shape) >= 2 else None)
                if width is not None and width >= 0 and width != k:
                    r.error(
                        path,
                        f"OneHotEncoder: output last dimension ({width}) "
                        f"must equal len(categories) ({k})",
                    )

    # ── registry: expression / function checks ────────────────────────────────

    def _check_expressions_registry(self, model: OMLEModel, fn_reg,
                                     imported_fn_ns: list[str],
                                     r: ValidationResult) -> None:
        """Walk all expressions in the model and validate function references."""

        # Expressions appear in:
        #   1. Node attributes of type "expression", in composites too
        #   2. DefineFunction bodies
        # A call to one of the model's own functions needs no import (rule 2.2).
        self._local_fns = {fn.name for fn in model.functions}
        for path, node in self._walk_nodes(model.nodes):
            for attr in node.attributes:
                if attr.expr is not None:
                    self._check_expression(
                        attr.expr, f"{path}({node.name!r}).attrs[{attr.name!r}]",
                        fn_reg, imported_fn_ns, r,
                    )

        for i, fn in enumerate(model.functions):
            if fn.body is not None:
                self._check_expression(
                    fn.body, f"functions[{i}]({fn.name!r}).body",
                    fn_reg, imported_fn_ns, r,
                )

    def _check_expression(self, expr: Expression, path: str,
                           fn_reg, imported_fn_ns: list[str],
                           r: ValidationResult) -> None:
        if expr.apply is None:
            return
        self._check_apply(expr.apply, path, fn_reg, imported_fn_ns, r)

    @staticmethod
    def _check_literal_arguments(apply, fn_def, path, r) -> None:
        _check_literal_arguments_impl(apply, fn_def, path, r)

    def _check_apply(self, apply: Apply, path: str,
                     fn_reg, imported_fn_ns: list[str],
                     r: ValidationResult) -> None:
        fn_name = apply.function
        local = fn_name in getattr(self, "_local_fns", set())

        # Rule 2.2: the namespace of every function called must be imported,
        # unless the model defines the function. A qualified name used to
        # resolve whatever was imported, and with no imports nothing was
        # checked, so a model could call omle.functions without importing it.
        qualified_ns = next((fn_name.rsplit(sep, 1)[0] for sep in (".", "/")
                             if sep in fn_name), None)
        fn_def = fn_reg.resolve(fn_name, imported_fn_ns)

        if local:
            fn_def = None
        elif qualified_ns is not None and qualified_ns in fn_reg.namespaces:
            if qualified_ns not in imported_fn_ns:
                r.error(
                    path,
                    f"Function {fn_name!r} is in namespace {qualified_ns!r}, which "
                    "is not declared in function_imports",
                )
            elif fn_def is None:
                r.error(path, f"Function {fn_name!r} is not defined in {qualified_ns!r}")
        elif qualified_ns is None and fn_def is None:
            r.error(
                path,
                f"Function {fn_name!r} does not resolve in imported function "
                f"namespaces {imported_fn_ns}",
            )
        # The signature checks, for a qualified name too: they used to hang off
        # the chain above as its last branch, which a qualified name never
        # reached, so converters' calls (always qualified) went unchecked.
        if fn_def is not None and not local:
            # Validate argument count
            n_args = len(apply.arguments)
            min_a = fn_def.min_args
            max_a = fn_def.max_args  # None = unbounded

            if n_args < min_a:
                r.error(
                    path,
                    f"Function {fn_name!r} requires at least {min_a} argument(s), "
                    f"got {n_args}",
                )
            elif max_a is not None and n_args > max_a:
                r.error(
                    path,
                    f"Function {fn_name!r} accepts at most {max_a} argument(s), "
                    f"got {n_args}",
                )

            # Rule 12.14: case_when's condition/value pairs and default; a
            # literal condition must be a boolean one.
            if fn_def.name == "case_when":
                if n_args < 3 or n_args % 2 == 0:
                    r.error(path, f"case_when: needs condition/value pairs and a default, an "
                                  f"odd number of arguments (at least 3), got {n_args} "
                                  "(rule 12.13)")
                for k in range(0, n_args - 1, 2):
                    lit = apply.arguments[k].literal
                    if lit is not None and lit.bool_value is None:
                        r.error(f"{path}.args[{k}]", "case_when: a condition must be boolean "
                                                     "(rule 12.13)")

            # map_values: x, then from/to pairs, then optionally a default.
            if fn_def.name == "map_values" and n_args < 3:
                r.error(
                    path,
                    f"map_values: needs x and at least one from/to pair, got "
                    f"{n_args} argument(s)",
                )

            self._check_literal_arguments(apply, fn_def, path, r)

            # Rule 18.1: at a compatible version, the imported one having it.
            imported = getattr(self, "_fn_import_versions", {}).get(fn_def.namespace)
            if imported and _version_key(fn_def.since) > _version_key(imported):
                r.error(path, f"Function {fn_name!r} is in {fn_def.namespace!r} from version "
                        f"{fn_def.since}; the model imports {imported} (rule 18.1)")

        # Recurse into arguments
        for k, arg in enumerate(apply.arguments):
            self._check_expression(arg, f"{path}.args[{k}]", fn_reg, imported_fn_ns, r)


# The regular-expression functions: the pattern argument's position, and for
# regex_extract the group's (rule 12.9).
_REGEX_PATTERN = {"regex_matches": 1, "regex_replace": 1, "regex_extract": 1,
                  "regex_split_part": 1, "regex_count": 1, "regex_find": 1}
_REGEX_GROUP = {"regex_extract": 2}
# Rule 12.10: the date functions' literal arguments, by name.
_DATE_ARGUMENTS = ("zone", "pattern", "unit", "style")
# number_to_string's styles (rule 12.10).
_NUMBER_STYLES = ("java_double", "java_float")


def _version_key(version: str) -> tuple:
    try:
        return tuple(int(p) for p in str(version).split("."))
    except ValueError:
        return ()


def _literal_value(expr):
    """An Expression literal's Python value, or None when it is not a literal."""
    lit = getattr(expr, "literal", None)
    if lit is None or getattr(expr, "apply", None) is not None or getattr(expr, "ref", None):
        return None
    for name in ("string_value", "int_value", "double_value", "float_value", "bool_value"):
        v = getattr(lit, name, None)
        if v is not None:
            return v
    return None


def _check_literal_arguments_impl(apply, fn_def, path, r) -> None:
    """Rules 12.8 (an argument the registry marks literal is an Expression
    literal), 12.9 (a regular-expression pattern in the OMLE dialect, and
    regex_extract's group at most its number of groups) and 12.10 (a date
    function's zone, pattern and unit)."""
    from ._regex import RegexError, check
    _check_date_arguments(apply, fn_def, path, r)
    # Arguments past the declared ones (a variadic tail) are not marked literal.
    for k, (arg, spec) in enumerate(zip(apply.arguments, fn_def.positional_args, strict=False)):
        if spec.literal and _literal_value(arg) is None:
            r.error(f"{path}.args[{k}]",
                    f"{fn_def.name}: argument {spec.name!r} must be a literal (rule 12.8)")
    k = _REGEX_PATTERN.get(fn_def.name)
    if k is None or k >= len(apply.arguments):
        return
    pattern = _literal_value(apply.arguments[k])
    if not isinstance(pattern, str):
        return                                   # 12.8 reported it
    try:
        groups = check(pattern)
    except RegexError as e:
        r.error(f"{path}.args[{k}]", f"{fn_def.name}: {e} (rule 12.9)")
        return
    g = _REGEX_GROUP.get(fn_def.name)
    if g is not None and g < len(apply.arguments):
        group = _literal_value(apply.arguments[g])
        if isinstance(group, int) and not 0 <= group <= groups:
            r.error(f"{path}.args[{g}]", f"{fn_def.name}: group {group}, but the pattern has "
                    f"{groups} group(s) (rule 12.9)")


def _check_date_arguments(apply, fn_def, path, r) -> None:
    """Rule 12.10, for the functions of the datetime category."""
    from ._datetime import (
        DateArgumentError,
        check_unit,
        pattern_tokens,
        zone_offset_minutes,
    )
    if fn_def.name in _REGEX_PATTERN:
        return
    for k, (arg, spec) in enumerate(zip(apply.arguments, fn_def.positional_args, strict=False)):
        if not spec.literal or spec.name not in _DATE_ARGUMENTS:
            continue
        value = _literal_value(arg)
        if not isinstance(value, str):
            continue                             # 12.8 reported it
        try:
            if spec.name == "zone":
                zone_offset_minutes(value)
            elif spec.name == "pattern":
                if not value and fn_def.name == "format_date":
                    raise DateArgumentError("the pattern is empty (only parsing has the ISO form)")
                pattern_tokens(value)
            elif spec.name == "style":
                if value not in _NUMBER_STYLES:
                    raise DateArgumentError(f"style {value!r}: not one of "
                                            f"{', '.join(_NUMBER_STYLES)}")
            else:
                check_unit(value)
        except DateArgumentError as e:
            r.error(f"{path}.args[{k}]", f"{fn_def.name}: {e} (rule 12.10)")


def validate(model: OMLEModel, *, use_registry: bool = True) -> ValidationResult:
    """Validate an OMLEModel and return a ValidationResult."""
    return ModelValidator().validate(model, use_registry=use_registry)


def assert_valid(model: OMLEModel, *, use_registry: bool = True) -> None:
    """Validate a model and raise ValueError if invalid."""
    result = validate(model, use_registry=use_registry)
    if not result.is_valid:
        raise ValueError(str(result))
