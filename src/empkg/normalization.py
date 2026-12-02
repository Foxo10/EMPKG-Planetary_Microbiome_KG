"""P2: interpret source values without generating RDF or resource IRIs.

Input contract: TSV values are strings (read with dtype=str and
keep_default_na=False); BIOM taxonomy is a decoded sequence of seven strings.
Unexpected values raise ValueError instead of silently becoming missing.
"""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import json
from typing import Sequence

MISSING_MARKERS = frozenset({"", "nan", "unknown", "missing: not provided"})
TAXON_MISSING_MARKERS = MISSING_MARKERS | {"unclassified"}
PREFIXES = ("k__", "p__", "c__", "o__", "f__", "g__", "s__")


def is_missing(value: str | None) -> bool:
    """Detect documented absence markers, without treating zero as absent."""
    return value is None or value.strip().casefold() in MISSING_MARKERS


def optional_text(value: str | None) -> str | None:
    """Keep the original nonmissing label, including its case and whitespace."""
    return None if is_missing(value) else value


def parse_decimal(value: str | None) -> Decimal | None:
    """Parse finite decimals without converting through a binary float."""
    if is_missing(value):
        return None
    try:
        number = Decimal(value.strip())
    except InvalidOperation as exc:
        raise ValueError(f"Invalid decimal: {value!r}") from exc
    if not number.is_finite():
        raise ValueError(f"Non-finite decimal: {value!r}")
    return number


def parse_read_count(value) -> int:
    """A stored positive BIOM count must be exactly an integer > 0."""
    try:
        number = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f"Invalid count: {value!r}") from exc
    if not number.is_finite() or number <= 0 or number != number.to_integral_value():
        raise ValueError(f"Expected a positive integer count: {value!r}")
    return int(number)


@dataclass(frozen=True)
class ParsedTaxonomy:
    raw: tuple[str, ...]
    path: tuple[str, ...]
    # Positions (0=kingdom) and labels after the first missing rank.
    discarded: tuple[tuple[int, str], ...]

    @property
    def raw_json(self) -> str:
        return json.dumps(self.raw, ensure_ascii=False, separators=(",", ":"))


def parse_taxonomy(values: Sequence[str]) -> ParsedTaxonomy:
    """Validate all seven positions, then keep the contiguous known prefix.

    Standalone 'Unclassified', empty values and rank-only prefixes are valid
    missing markers. A known value beyond the first gap is logged via discarded.
    Labels are source concepts, not verified biological identifications.
    """
    raw = tuple(values)
    if len(raw) > len(PREFIXES) or any(not isinstance(v, str) for v in raw):
        raise ValueError("Expected up to seven decoded taxonomy strings")
    # Restore trailing empty ranks removed by biom-format.
    raw += ("",) * (len(PREFIXES) - len(raw))
    names = []
    for value, prefix in zip(raw, PREFIXES):
        if value.strip().casefold() in TAXON_MISSING_MARKERS:
            names.append(None)
            continue
        if not value.startswith(prefix):
            raise ValueError(f"Expected prefix {prefix!r}, found {value!r}")
        name = value[len(prefix):].strip()
        names.append(None if name.casefold() in TAXON_MISSING_MARKERS else name)
    cutoff = names.index(None) if None in names else len(names)
    discarded = tuple((i, name) for i, name in enumerate(names) if i >= cutoff and name is not None)
    return ParsedTaxonomy(raw, tuple(names[:cutoff]), discarded)
