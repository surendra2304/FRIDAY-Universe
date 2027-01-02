"""UTP-064: interval coverage from observed outcomes only.

Coverage is computed exclusively from records that carry an observed
outcome. Unresolved records (observed is None) are excluded and never
scored; the forecast value is never substituted as its own observed
outcome. With zero eligible observations the report is
``insufficient_data`` — unknown coverage is never labelled as zero
observed misses or 0% coverage.

Validation: lower/upper/observed must be finite real numbers. Bool,
NaN, inf, malformed (str/list/dict/etc.) and oversized values are
invalid: the record is unresolved/excluded, never eligible, and never
crashes the report. Comparisons are exact: int/float/Decimal/Fraction
values are converted to ``Fraction`` without float rounding, so a
Decimal/Fraction outcome infinitesimally outside the interval is
never flipped to covered by float precision.

Alias semantics (explicit): ``observed``/``observed_value``,
``lower``/``range_lower`` and ``upper``/``range_upper`` are aliases.
If both spellings are present they must agree exactly; conflicting
aliases make the record unresolved — neither spelling silently
shadows the other. Identical aliases count once.

Duplicate semantics (explicit): each list entry is one observation
record. A repeated record is counted per occurrence; callers that
want deduplication must deduplicate before calling.

Provenance is a short human label, never a credential: credential-
shaped provenance (known key/token shapes or a long token-like
string) is refused as ``invalid_request`` and never echoed.
"""

from __future__ import annotations

import math
import re
import unicodedata
from decimal import Decimal
from fractions import Fraction
from typing import Any, Iterable, Mapping

_MAX_ABS = 10 ** 308
_MAX_FRACTION_BITS = 8192
_MAX_DECIMAL_DIGITS = 2000

_CREDENTIAL_PATTERNS = (
    re.compile(r"(secret|token|password|passwd|api[_-]?key|private[_-]?key|credential)", re.I),
    re.compile(r"\bsk[-_][A-Za-z0-9]"),
    re.compile(r"\b(sk_live_|rk_live_|pk_live_|whsec_)"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9]"),
    re.compile(r"\bAKIA[0-9A-Z]{12,}"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9]"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{10,}"),
    re.compile(r"\bBearer\s+\S+", re.I),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\."),
    # Long token-like run: 32+ chars of token alphabet with no spaces.
    re.compile(r"[A-Za-z0-9+/=_-]{32,}"),
)


def _exact_real(value: Any) -> Fraction | None:
    """Exact finite real as Fraction, or None if invalid/oversized."""
    if type(value) is int:
        if abs(value) > _MAX_ABS:
            return None
        return Fraction(value)
    if type(value) is float:
        if not math.isfinite(value) or abs(value) > 1e308:
            return None
        return Fraction(value)
    if type(value) is Decimal:
        if not value.is_finite():
            return None
        _sign, digits, exponent = value.as_tuple()
        if len(digits) > _MAX_DECIMAL_DIGITS:
            return None
        if value != 0 and value.adjusted() > 308:
            return None
        if isinstance(exponent, int) and exponent < -_MAX_DECIMAL_DIGITS:
            return None
        result = Fraction(value)
        return result if abs(result) <= _MAX_ABS else None
    if type(value) is Fraction:
        if (value.numerator.bit_length() > _MAX_FRACTION_BITS
                or value.denominator.bit_length() > _MAX_FRACTION_BITS):
            return None
        return value if abs(value) <= _MAX_ABS else None
    return None


def _provenance_ok(provenance: Any) -> bool:
    if type(provenance) is not str:
        return False
    if provenance != provenance.strip() or not provenance.strip():
        return False
    if len(provenance) > 512 or not provenance.isascii():
        return False
    if any(unicodedata.category(ch).startswith("C") for ch in provenance):
        return False
    try:
        provenance.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return not any(p.search(provenance) for p in _CREDENTIAL_PATTERNS)


def _aliased(record: dict, primary: str, alias: str) -> tuple[bool, Any]:
    """(ok, value): both spellings present must agree exactly."""
    has_primary = primary in record
    has_alias = alias in record
    if has_primary and has_alias:
        a, b = record[primary], record[alias]
        exact_a, exact_b = _exact_real(a), _exact_real(b)
        if exact_a is not None and exact_b is not None:
            return (exact_a == exact_b), a
        # Non-numeric on either side: agreement only if identical type
        # and value (e.g. both None = unresolved either way).
        if type(a) is type(b) and a == b:
            return True, a
        return False, None
    if has_primary:
        return True, record[primary]
    if has_alias:
        return True, record[alias]
    return True, None


def interval_coverage_report(
    records: Iterable[Mapping[str, Any]],
    *,
    interval_level_pct: float = 90,
    provenance: str = "observed_outcomes_only",
) -> dict[str, Any]:
    """Coverage report over forecast records.

    Each record: ``lower``, ``upper``, optional ``prediction``, and
    ``observed`` (None/missing = unresolved, excluded). Replay of the
    same inputs yields an identical report (pure function). Invalid
    records are unresolved/excluded and never crash the report.
    Alias and duplicate semantics are stated in the module docstring.
    """
    level_exact = _exact_real(interval_level_pct)
    if (level_exact is None or not 0 < level_exact < 100
            or not _provenance_ok(provenance)):
        return {"status": "invalid_request", "eligible_observed": 0,
                "covered": 0, "unresolved": 0, "coverage_fraction": None,
                "coverage_pct": None, "interval_level_pct": None,
                "provenance": None,
                "summary": "Invalid interval level or provenance."}
    level = float(level_exact)
    eligible = 0
    covered = 0
    unresolved = 0
    if type(records) is not list or len(records) > 100000:
        return {"status": "invalid_request", "eligible_observed": 0,
                "covered": 0, "unresolved": 0, "coverage_fraction": None,
                "coverage_pct": None, "interval_level_pct": None,
                "provenance": None, "summary": "Invalid records."}
    for record in records:
        if type(record) is not dict:
            unresolved += 1
            continue
        try:
            record = dict(record.items())
        except Exception:
            unresolved += 1
            continue
        ok_obs, observed_raw = _aliased(record, "observed", "observed_value")
        ok_lo, lower_raw = _aliased(record, "lower", "range_lower")
        ok_hi, upper_raw = _aliased(record, "upper", "range_upper")
        observed = _exact_real(observed_raw) if ok_obs else None
        lower = _exact_real(lower_raw) if ok_lo else None
        upper = _exact_real(upper_raw) if ok_hi else None
        if observed is None or lower is None or upper is None or lower > upper:
            unresolved += 1
            continue
        eligible += 1
        if lower <= observed <= upper:
            covered += 1
    if eligible == 0:
        return {
            "status": "insufficient_data",
            "eligible_observed": 0,
            "covered": 0,
            "unresolved": unresolved,
            "coverage_fraction": None,
            "coverage_pct": None,
            "interval_level_pct": level,
            "provenance": provenance,
            "summary": (
                "Insufficient data: no eligible observed outcomes, so "
                f"{level}% interval coverage is unknown "
                "(not zero observed misses)."
            ),
        }
    fraction = covered / eligible
    return {
        "status": "measured",
        "eligible_observed": eligible,
        "covered": covered,
        "unresolved": unresolved,
        "coverage_fraction": fraction,
        "coverage_pct": fraction * 100,
        "interval_level_pct": level,
        "provenance": provenance,
        "summary": (
            f"{covered} of {eligible} observed outcomes fell inside the "
            f"{level}% interval ({fraction * 100:.4g}% "
            f"coverage, provenance: {provenance})."
        ),
    }
