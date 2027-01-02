"""The date functions' literal arguments (validation rule 12.10): a time zone,
a date pattern in the OMLE dialect, and date_trunc's unit. docs/README.md,
"Dates and Times", defines them; omle-runtime and omle.js read the same.
"""

from __future__ import annotations

import re


class DateArgumentError(ValueError):
    """A zone, pattern or unit outside what the spec allows."""


#: date_trunc's units.
UNITS = ("year", "quarter", "month", "week", "day", "hour", "minute", "second")

_OFFSET = re.compile(r"([+-])(\d\d):(\d\d)")


def zone_offset_minutes(zone: str) -> int:
    """The offset from UTC, in minutes, of a zone argument: "UTC", or
    "+HH:MM" / "-HH:MM" up to 18:00."""
    if zone == "UTC":
        return 0
    m = _OFFSET.fullmatch(zone)
    if not m:
        raise DateArgumentError(f'zone {zone!r}: not "UTC" or an offset "+HH:MM" / "-HH:MM"')
    hours, minutes = int(m.group(2)), int(m.group(3))
    if minutes > 59 or hours * 60 + minutes > 18 * 60:
        raise DateArgumentError(f"zone {zone!r}: an offset is at most 18:00")
    return (-1 if m.group(1) == "-" else 1) * (hours * 60 + minutes)


# Each field letter, with the numbers of letters it may be written with.
_FIELDS = {"y": (2, 4), "M": (1, 2), "d": (1, 2), "H": (1, 2), "m": (1, 2), "s": (1, 2),
           "S": tuple(range(1, 10)), "X": (2, 3)}


def pattern_tokens(pattern: str) -> list[tuple[str, str | int]]:
    """A date pattern's pieces: ("text", text) or (letter, count). Raises
    DateArgumentError for one outside the dialect."""
    out: list[tuple[str, str | int]] = []
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if c == "'":
            if pattern[i + 1:i + 2] == "'":                  # '' is a quote
                out.append(("text", "'"))
                i += 2
                continue
            # Quoted text, where a doubled quote is one quote: 'o''clock'.
            start, text, i = i, "", i + 1
            while True:
                if i >= len(pattern):
                    raise DateArgumentError(f"pattern {pattern!r}: a quote at {start} is not "
                                            "closed")
                if pattern[i] == "'":
                    if pattern[i + 1:i + 2] == "'":
                        text, i = text + "'", i + 2
                        continue
                    i += 1
                    break
                text, i = text + pattern[i], i + 1
            out.append(("text", text))
        elif "a" <= c <= "z" or "A" <= c <= "Z":
            n = 1
            while pattern[i + n:i + n + 1] == c:
                n += 1
            if c not in _FIELDS:
                raise DateArgumentError(f"pattern {pattern!r}: the letter {c!r} at {i} is not "
                                        "in the dialect (quote it to read it as text)")
            if n not in _FIELDS[c]:
                raise DateArgumentError(f"pattern {pattern!r}: {c * n!r} at {i} is not in the "
                                        f"dialect (it takes {c!r} "
                                        f"{' or '.join(map(str, _FIELDS[c]))} times)")
            out.append((c, n))
            i += n
        else:
            out.append(("text", c))
            i += 1
    return out


def check_unit(unit: str) -> None:
    if unit not in UNITS:
        raise DateArgumentError(f"unit {unit!r}: not one of {', '.join(UNITS)}")
