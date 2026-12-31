"""The OMLE schema version, and the compatibility rule for reading it.

This is the one place the schema version is written down. It is deliberately a
literal rather than the package version: the two track different things, and
coupling them is the mistake this module exists to prevent.

  * ``FORMAT_VERSION`` describes ``omle.proto`` — the wire format. It moves when
    the schema changes, and stays put through any number of releases that only
    touch Python code.

  * The package version (``omle.__version__``, from setuptools-scm) describes
    this library, and belongs in ``ModelMetadata.producer_version``.

  * Operator sets are versioned separately again, per namespace, in the
    registries. See ``omle.registry.namespace_versions()``.

A leaf module with no omle imports, so ``ir.metadata`` and ``validation`` can
both use it without an import cycle.
"""

from __future__ import annotations

from typing import Optional, Tuple

# The schema version this library reads and writes. Bump on omle.proto changes
# only: MAJOR for wire-incompatible ones, MINOR for additive fields, PATCH for
# clarifications. Adding an operator bumps its namespace in the registry
# instead, leaving this alone.
# The header of omle.proto ("// Format version: X") states the same value;
# tests/test_version_policy.py keeps the two equal.
FORMAT_VERSION = "0.7.0"


def parse_format_version(value: str) -> Optional[Tuple[int, int, int]]:
    """Return ``(major, minor, patch)``, or None if *value* is not parseable.

    Trailing components may be omitted, so "0.1" reads as (0, 1, 0). Anything
    that is not a dotted run of integers returns None rather than raising: the
    caller decides whether an unreadable version is an error, and for a
    validator that is a diagnostic rather than a crash.
    """
    if not value:
        return None
    parts = value.strip().split(".")
    if len(parts) > 3:
        return None
    nums = []
    for p in parts:
        if not p.isdigit():
            return None
        nums.append(int(p))
    while len(nums) < 3:
        nums.append(0)
    return (nums[0], nums[1], nums[2])


# The oldest format whose field numbers this one keeps. Before 1.0 a MINOR may
# renumber fields, and 0.6 did (it removed ModelSchema and renumbered Feature),
# so a document older than this decodes into the wrong fields without an error.
OLDEST_FORMAT_VERSION = "0.6.0"


def _versions(value: str):
    v = parse_format_version(value)
    cur = parse_format_version(FORMAT_VERSION)
    oldest = parse_format_version(OLDEST_FORMAT_VERSION)
    assert cur is not None and oldest is not None, "format constants must be parseable"
    return v, cur, oldest


def is_readable_format(value: str) -> bool:
    """Whether this library may read a model declaring *value* at all.

    The rule omle.proto states: the same MAJOR, and a MINOR no older than
    ``OLDEST_FORMAT_VERSION``'s, whose field numbers this format keeps. An
    older MINOR, back to that one, is read with the meaning it gave; a newer
    MINOR is readable too, but may use fields this library cannot see (see
    :func:`is_supported_format`). A document older than the floor, of another
    MAJOR, or with a malformed version is not.

    An empty version is accepted. Models built by hand and by the runtime's own
    tests carry no metadata at all, and refusing those would turn a missing
    descriptive field into a load failure.
    """
    if not value:
        return True
    v, cur, oldest = _versions(value)
    if v is None:
        return False
    return v[0] == cur[0] and v[:2] >= oldest[:2]


def is_supported_format(value: str) -> bool:
    """Whether this library implements the version a model declares: readable
    (:func:`is_readable_format`) and a MINOR no newer than this library's.

    A readable model this library does not implement is of a newer MINOR: it
    may use fields this library cannot see, so a consumer says so unless the
    model's verification cases show it is read correctly.
    """
    if not is_readable_format(value):
        return False
    if not value:
        return True
    v, cur, _ = _versions(value)
    return v[1] <= cur[1]
