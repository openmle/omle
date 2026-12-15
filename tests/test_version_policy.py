"""The three version axes stay separate, and their sources stay single.

OMLE versions three things independently:

  * the schema      — ``omle.FORMAT_VERSION``, describing omle.proto
  * operator sets   — one version per namespace, declared in the registries
  * this package    — ``omle.__version__``, from setuptools-scm

The failure these tests exist to catch is not a wrong number but a duplicated
one: a second copy of the schema version that a bump forgets, or a namespace
version transcribed into a producer. Both have happened, and both are invisible
until a model is written with a version that never described it.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

import omle
from omle._format import (
    FORMAT_VERSION,
    is_supported_format,
    parse_format_version,
)
from omle.ir.verification import (
    ModelVerification,
    TensorRef,
    VerificationCase,
)
from omle.registry import namespace_versions

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "src" / "omle"


# ── The schema version has exactly one definition ────────────────────────────

def test_format_version_is_wellformed():
    assert parse_format_version(FORMAT_VERSION) is not None, FORMAT_VERSION


def test_metadata_default_comes_from_the_constant():
    # Not merely equal to "0.2.0": equal to whatever the constant now says, so
    # bumping the constant cannot leave the dataclass default behind.
    assert omle.ModelMetadata().format_version == FORMAT_VERSION
    assert omle.ModelMetadata.from_dict({}).format_version == FORMAT_VERSION


def test_no_hardcoded_schema_version_outside_the_constant():
    """No module re-states the schema version as a literal.

    A literal here is how the four copies this consolidated came about: the
    dataclass default, the from_dict fallback, the package docstring, and a
    fourth in omle-convert. Each was correct when written.
    """
    pattern = re.compile(r"""format_version\s*[=:]\s*["']\d+\.\d+""")
    offenders = []
    for path in sorted(SRC.rglob("*.py")):
        if path.name in {"_format.py", "_version.py"} or "proto/omle_pb2" in str(path):
            continue
        for lineno, line in enumerate(path.read_text().splitlines(), 1):
            if pattern.search(line):
                offenders.append(f"{path.relative_to(REPO)}:{lineno}: {line.strip()}")
    assert not offenders, (
        "schema version written as a literal; use omle.FORMAT_VERSION:\n  "
        + "\n  ".join(offenders)
    )


# ── Schema version is independent of the package version ─────────────────────

def test_schema_version_bump_is_deliberate():
    """A tripwire, not a property: the schema version is pinned here too.

    The point of separating the axes is that releasing this package never moves
    the schema version. Nothing else would notice if it did, so this asserts the
    literal — failing here means either a genuine schema change, in which case
    update this line and the sibling constants it guards, or an accident.
    """
    assert FORMAT_VERSION == "0.2.0"


def test_package_version_is_a_separate_axis():
    """The package version must not be the source of the schema version."""
    pkg = getattr(omle, "__version__", None)
    if pkg is None:  # a checkout with no generated _version.py
        pytest.skip("package version unavailable")
    # Parsed rather than grepped: the module's docstring names __version__ on
    # purpose, to explain the distinction. Only real imports count.
    import ast

    tree = ast.parse((SRC / "_format.py").read_text())
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)
    forbidden = {"importlib.metadata", "importlib", "setuptools_scm",
                 "omle", "omle._version"}
    assert not (imported & forbidden), (
        f"_format.py imports {sorted(imported & forbidden)}; the schema version "
        "must be a literal, not derived from the package version"
    )


# ── Operator-set versions come from the registries ───────────────────────────

def test_namespace_versions_cover_the_registry_namespaces():
    versions = namespace_versions()
    assert versions, "no namespace versions found; is the registry missing?"
    # Every namespace the operator registry knows about must have a version, or
    # a producer writing operator_imports has nothing to record.
    for ns in omle.registry.get_operator_registry().namespaces:
        assert ns in versions, f"{ns} has no declared version"
    for ns, ver in versions.items():
        assert parse_format_version(ver) is not None, f"{ns}: bad version {ver!r}"


def test_namespace_versions_match_the_registry_files():
    """The function reports what the JSON declares, not a transcription."""
    import json

    expected = {}
    for kind in ("operators", "functions"):
        ns_dir = REPO / "registries" / kind / "namespaces"
        for f in sorted(ns_dir.glob("*.json")):
            d = json.loads(f.read_text())
            expected[d["name"]] = str(d["version"])
    assert namespace_versions() == expected


# ── The compatibility rule the proto documents ───────────────────────────────

@pytest.mark.parametrize("version", ["0.2.0", "0.2", "0.2.9", "0.1.0", "0.0.1", ""])
def test_supported_versions(version):
    assert is_supported_format(version)


@pytest.mark.parametrize("version", ["0.3.0", "1.0.0", "2.0.0"])
def test_unsupported_versions(version):
    # A newer MINOR may carry fields this library cannot see; another MAJOR is
    # not compatible.
    assert not is_supported_format(version)


@pytest.mark.parametrize("version", ["abc", "0.1.x", "0..1", "0.1.", ".1", "0.1.2.3"])
def test_malformed_versions_are_unsupported(version):
    assert parse_format_version(version) is None
    assert not is_supported_format(version)


def _model(fv, verification=None):
    return omle.OMLEModel(
        metadata=omle.ModelMetadata(format_version=fv, name="m"),
        inputs=[omle.InputSpec(
            name="X",
            type=omle.TensorType(dtype=omle.DataType.FLOAT32, shape=[-1, 1]))],
        outputs=[omle.OutputSpec(name="y", role=omle.OutputRole.PREDICTION)],
        verification=verification,
    )


def _fv(kind, fv, **kw):
    res = omle.validate(_model(fv, **kw))
    return [x for x in getattr(res, kind) if "format_version" in str(x)]


def test_unsupported_version_is_an_advisory_not_an_error():
    """An unreadable schema version does not make the document invalid.

    Whether a consumer can execute the model is settled at load time by its
    verification cases. A static validator cannot run those, so it says what it
    knows and leaves is_valid alone.
    """
    assert not _fv("errors", "0.3.0")
    assert _fv("warnings", "0.3.0"), "a newer MINOR should be flagged while pre-1.0"
    assert not _fv("warnings", "0.1.0"), "an older MINOR is read with its meaning"
    assert _fv("warnings", "9.0.0"), "an unknown MAJOR should be flagged"
    # The advisory must not change validity at all. Comparing the error lists
    # for a supported and an unsupported version is the precise claim; asserting
    # is_valid would instead depend on the rest of this stub model being sound.
    assert ([str(e) for e in omle.validate(_model("0.3.0")).errors]
            == [str(e) for e in omle.validate(_model(FORMAT_VERSION)).errors]), (
        "the declared version must not add or remove validation errors"
    )


def test_verification_cases_silence_the_version_advisory():
    """A model that can prove itself at load time is not second-guessed here."""
    verif = ModelVerification(cases=[VerificationCase(
        inputs=[TensorRef(id="in")],
        expected_outputs=[TensorRef(id="out")],
    )])
    assert not _fv("warnings", "0.3.0", verification=verif)
    assert not _fv("errors", "0.3.0", verification=verif)


def test_malformed_and_missing_versions_stay_errors():
    """Well-formedness is this validator's job, and it is unambiguous."""
    assert _fv("errors", "nonsense"), "a malformed version is a schema violation"
    assert _fv("errors", ""), "an empty version is a schema violation"
    # Even with verification cases: the field itself is invalid.
    verif = ModelVerification(cases=[VerificationCase(
        inputs=[TensorRef(id="in")],
        expected_outputs=[TensorRef(id="out")],
    )])
    assert _fv("errors", "nonsense", verification=verif)


def test_supported_version_is_clean():
    assert not _fv("errors", FORMAT_VERSION)
    assert not _fv("warnings", FORMAT_VERSION)


# ── The C++ runtime carries the same numbers ─────────────────────────────────

def test_runtime_takes_the_version_from_the_proto():
    """omle-runtime reads the version from omle.proto's header at build time
    (CMake generates omle_format_version.h); it must not write one down.
    Skipped when the sibling checkout is absent."""
    loader = REPO.parent / "omle-runtime" / "src" / "graph_loader.cpp"
    if not loader.is_file():
        pytest.skip("omle-runtime checkout not present")
    text = loader.read_text()
    assert "constexpr int kFormatMajor = OMLE_FORMAT_VERSION_MAJOR;" in text
    assert "constexpr int kFormatMinor = OMLE_FORMAT_VERSION_MINOR;" in text
    assert not re.search(r"kFormatM(ajor|inor) = \d", text)


def test_proto_header_states_the_format_version():
    """omle.proto writes its version once, in its header; it must be this one."""
    import re
    from pathlib import Path
    proto = Path(__file__).resolve().parents[1] / "protobuf" / "omle.proto"
    text = proto.read_text(encoding="utf-8")
    found = re.findall(r"^// Format version: (\S+)$", text, re.M)
    assert found == [FORMAT_VERSION], found
    # and nowhere else: no "v0.2"-style mentions to drift out of date
    assert not re.search(r"\bv\d+\.\d+\b", text)


def test_docs_and_registries_do_not_restate_the_version():
    """Docs and registry text say "this version"; only the proto header and the
    registries' own version fields carry numbers."""
    import re
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    files = [root / "README.md", root / "CONTRIBUTING.md", *root.glob("docs/**/*.md"),
             *root.glob("registries/**/*.json")]
    hits = [f"{p.relative_to(root)}: {m.group(0)}" for p in files
            for m in re.finditer(r"\bv\d+\.\d+\b", p.read_text(encoding="utf-8"))]
    assert not hits, hits


# ── Older documents keep their meaning ───────────────────────────────────────

def _gmm_0_1(cov_type, covariances, k=2):
    from omle.ir.bodies import Clustering, GaussianMixtureClustering
    from omle.ir.enums import CovarianceType

    def tv(values, shape):
        return omle.TensorValue(tensor=omle.Tensor(
            type=omle.TensorType(dtype=omle.DataType.FLOAT64, shape=shape),
            float64_data=list(values)))
    node = omle.Node(name="gmm", domain="omle.ml", op="Clustering",
                     clustering=Clustering(gaussian_mixture=GaussianMixtureClustering(
                         weights=tv([0.5] * k, [k]), means=tv([0.0] * (k * 2), [k, 2]),
                         covariances=covariances, covariance_type=getattr(CovarianceType, cov_type))))
    return omle.OMLEModel(metadata=omle.ModelMetadata(format_version="0.1.0", name="m"), nodes=[node])


def test_upgrade_leaves_a_current_document_alone():
    m = _gmm_0_1("FULL", None)
    m.metadata.format_version = FORMAT_VERSION
    assert omle.upgrade_model(m) is m


def test_upgrade_0_1_full_mixture_moves_the_precision_factors():
    """0.1 files held the precision Cholesky factors in covariances."""
    factors = omle.TensorValue(tensor_ref=TensorRef(id="prec"))
    m = _gmm_0_1("FULL", factors)
    up = omle.upgrade_model(m)
    gm = up.nodes[0].clustering.gaussian_mixture
    assert gm.precisions_cholesky == factors and gm.covariances is None
    assert m.nodes[0].clustering.gaussian_mixture.covariances == factors, "input unchanged"
    assert up.metadata.format_version == "0.1.0", "still declares its version"


def test_upgrade_0_1_spherical_mixture_untiles_the_variances():
    tiled = omle.TensorValue(tensor=omle.Tensor(
        type=omle.TensorType(dtype=omle.DataType.FLOAT64, shape=[2, 2]),
        float64_data=[3.0, 3.0, 5.0, 5.0]))
    gm = omle.upgrade_model(_gmm_0_1("SPHERICAL", tiled)).nodes[0].clustering.gaussian_mixture
    assert gm.covariances.tensor.float64_data == [3.0, 5.0]
    assert gm.covariances.tensor.type.shape == [2]


def test_upgrade_0_1_hashing_gets_the_0_1_hash():
    node = omle.Node(name="h", domain="omle.text", op="HashingVectorizer",
                     attributes=[omle.Attribute(name="num_features", i=16)])
    m = omle.OMLEModel(metadata=omle.ModelMetadata(format_version="0.1.0", name="m"), nodes=[node])
    attrs = {a.name: a for a in omle.upgrade_model(m).nodes[0].attributes}
    assert (attrs["hash_function"].s, attrs["seed"].i, attrs["index_rule"].s) == (
        "murmurhash3", 42, "non_negative_mod")


def _hashing_model(version):
    node = omle.Node(name="h", domain="omle.text", op="HashingVectorizer",
                     inputs=[omle.NodeInput(name="t")], outputs=[omle.NodeOutput(name="y")],
                     attributes=[omle.Attribute(name="num_features", i=16)])
    return omle.OMLEModel(
        metadata=omle.ModelMetadata(format_version=version, name="m"),
        operator_imports=[omle.NamespaceImport(namespace="omle.text",
                                               version=version.rsplit(".", 1)[0])],
        inputs=[omle.InputSpec(name="t", type=omle.TensorType(dtype=omle.DataType.STRING,
                                                              shape=[-1, -1]))],
        outputs=[omle.OutputSpec(name="y")], nodes=[node])


def test_a_0_1_document_validates_as_its_upgraded_form():
    """hash_function became required in 0.2; a 0.1 model without it is valid
    (it means the 0.1 hash), and a current one without it is not."""
    old = omle.validate(_hashing_model("0.1.0"))
    assert old.is_valid and not old.warnings, (old.errors, old.warnings)
    cur = omle.validate(_hashing_model(FORMAT_VERSION))
    assert any("hash_function" in str(e) for e in cur.errors)
