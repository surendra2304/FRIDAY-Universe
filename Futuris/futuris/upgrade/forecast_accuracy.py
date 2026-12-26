"""UTP-019: forecasting accuracy measured apart from scoring-job success.

Versioned synthetic holdout fixture only. A scoring job that merely
ran is not predictive quality: with no eligible observed outcomes the
report is insufficient_evidence with unknown scores. Eligible binary
forecasts are scored per horizon with Brier score and delta to the
fixed reference forecast; unresolved and invalid records are excluded
from scores and counted in coverage. An unresolved record later
resolved with identical forecast fields is superseded by the resolved
record. Duplicate forecast IDs with conflicting values invalidate the
report instead of being scored.

Identity fields (holdout version, forecast ID, horizon) must be exact
bounded strings that are UTF-8 encodable and free of control or
secret-shaped text; invalid identities are never echoed. Hostile
iterables, mappings, and string subclasses produce typed reports or
invalid-record counts, never raw exceptions.
"""

from __future__ import annotations

import math
import re
import unicodedata
from typing import Any, Iterable, Mapping

MIN_SKILL_SAMPLE = 5
MAX_VERSION_LENGTH = 256
MAX_ID_LENGTH = 256
MAX_HORIZON_LENGTH = 64
MAX_RECORDS = 100_000

_SECRET_SHAPED = re.compile(
    r"(?i)(sk-[A-Za-z0-9_-]{8,}|gh[pousr]_[A-Za-z0-9_]{8,}|"
    r"AKIA[0-9A-Z]{16}|bearer\s+\S+|password\s*[:=]|"
    r"api[_-]?key\s*[:=]|secret\s*[:=]|token\s*[:=])"
)


_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})


def _credential_shaped(value: str) -> bool:
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    if _SECRET_SHAPED.search(folded):
        return True
    import urllib.parse
    decoded = urllib.parse.unquote(folded)
    if decoded != folded and _SECRET_SHAPED.search(decoded):
        return True
    skeleton = re.sub(r"[^a-z0-9]+", "", decoded.casefold())
    return any(marker in skeleton for marker in ("sklive", "sktest", "ghp", "gho", "ghu", "ghs", "ghr", "githubpat", "apikey", "password", "passwd", "accesstoken", "authtoken", "bearer", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "token", "key", "auth", "pwd"))


def _clean_identity(value: Any, max_length: int) -> str | None:
    """Return a normalized identity, or None if it must not be used/echoed."""
    if type(value) is not str:
        return None
    try:
        cleaned = value.strip()
        if not cleaned or len(cleaned) > max_length:
            return None
        cleaned.encode("utf-8")
    except Exception:
        return None
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in cleaned):
        return None
    if not any(unicodedata.category(ch).startswith(("L", "N")) for ch in cleaned):
        return None
    if _credential_shaped(cleaned):
        return None
    return cleaned


def _probability(value: Any) -> float | None:
    if type(value) not in (int, float):
        return None
    try:
        number = float(value)
    except Exception:
        return None
    if not math.isfinite(number) or not 0.0 <= number <= 1.0:
        return None
    return number


def _report(status: str, version: str | None, **extra: Any) -> dict[str, Any]:
    report: dict[str, Any] = {
        "status": status,
        "holdout_version": version,
        "sample_count": 0,
        "unresolved_count": 0,
        "invalid_count": 0,
        "duplicate_count": 0,
        "superseded_count": 0,
        "coverage": None,
        "skill_claimed": False,
        "horizons": {},
    }
    report.update(extra)
    return report


def score_holdout(records: Iterable[Any], *,
                  holdout_version: str = "fixture-v1") -> dict[str, Any]:
    """Score a versioned binary-forecast holdout by horizon."""
    version = _clean_identity(holdout_version, MAX_VERSION_LENGTH)
    if version is None:
        return _report("invalid_holdout_version", None)

    if records is None or type(records) in (str, bytes):
        iterator = iter(())
    else:
        try:
            iterator = iter(records)
        except BaseException:
            return _report("invalid_records", version, invalid_count=1)

    seen: dict[str, tuple[Any, ...]] = {}
    eligible: list[dict[str, Any]] = []
    unresolved = 0
    invalid = 0
    duplicates = 0
    superseded = 0
    processed = 0

    while True:
        try:
            record = next(iterator)
        except StopIteration:
            break
        except BaseException:
            return _report(
                "invalid_records", version,
                unresolved_count=unresolved,
                invalid_count=invalid + 1,
                duplicate_count=duplicates,
                superseded_count=superseded,
            )
        processed += 1
        if processed > MAX_RECORDS:
            return _report(
                "invalid_records", version,
                unresolved_count=unresolved,
                invalid_count=invalid + 1,
                duplicate_count=duplicates,
                superseded_count=superseded,
            )
        if not isinstance(record, Mapping):
            invalid += 1
            continue
        try:
            raw_id = record.get("forecast_id")
            raw_horizon = record.get("horizon")
            raw_probability = record.get("probability")
            raw_reference = record.get("reference_probability")
            outcome = record.get("outcome")
        except BaseException:
            invalid += 1
            continue
        forecast_id = _clean_identity(raw_id, MAX_ID_LENGTH)
        horizon = _clean_identity(raw_horizon, MAX_HORIZON_LENGTH)
        probability = _probability(raw_probability)
        reference = _probability(raw_reference)
        if forecast_id is None or horizon is None \
                or probability is None or reference is None \
                or not (outcome is None or type(outcome) is int
                        and outcome in (0, 1)):
            invalid += 1
            continue

        signature = (horizon, probability, reference, outcome)
        shadow_id = unicodedata.normalize("NFC", unicodedata.normalize("NFKC", forecast_id).casefold())
        prior = seen.get(shadow_id)
        if prior is not None:
            if prior == signature:
                duplicates += 1
                continue
            # Supersession: identical forecast, unresolved -> resolved.
            if prior[:3] == signature[:3] and prior[3] is None \
                    and outcome is not None:
                seen[shadow_id] = signature
                unresolved -= 1
                superseded += 1
                eligible.append({
                    "horizon": horizon,
                    "probability": probability,
                    "reference_probability": reference,
                    "outcome": outcome,
                })
                continue
            # A stale unresolved replay after resolution is a duplicate,
            # never a reason to un-resolve or invalidate the forecast.
            if prior[:3] == signature[:3] and prior[3] is not None \
                    and outcome is None:
                duplicates += 1
                continue
            return _report(
                "invalid_duplicate", version,
                forecast_id=forecast_id,
                unresolved_count=unresolved,
                invalid_count=invalid,
                duplicate_count=duplicates,
                superseded_count=superseded,
            )
        seen[shadow_id] = signature
        if outcome is None:
            unresolved += 1
            continue
        eligible.append({
            "horizon": horizon,
            "probability": probability,
            "reference_probability": reference,
            "outcome": outcome,
        })

    total_valid = len(eligible) + unresolved
    coverage = (len(eligible) / total_valid) if total_valid else None
    if not eligible:
        return _report(
            "insufficient_evidence", version,
            unresolved_count=unresolved,
            invalid_count=invalid,
            duplicate_count=duplicates,
            superseded_count=superseded,
            coverage=coverage,
        )

    horizons: dict[str, dict[str, Any]] = {}
    for horizon in sorted({r["horizon"] for r in eligible}):
        rows = [r for r in eligible if r["horizon"] == horizon]
        brier = sum((r["probability"] - r["outcome"]) ** 2
                    for r in rows) / len(rows)
        reference_brier = sum(
            (r["reference_probability"] - r["outcome"]) ** 2
            for r in rows) / len(rows)
        delta = reference_brier - brier
        horizons[horizon] = {
            "sample_count": len(rows),
            "brier_score": brier,
            "reference_brier_score": reference_brier,
            "delta_to_baseline": delta,
            "skill_sample_minimum": MIN_SKILL_SAMPLE,
            "skill_claimed": delta > 0
            and len(rows) >= MIN_SKILL_SAMPLE,
        }
    return _report(
        "measured", version,
        sample_count=len(eligible),
        unresolved_count=unresolved,
        invalid_count=invalid,
        duplicate_count=duplicates,
        superseded_count=superseded,
        coverage=coverage,
        skill_claimed=all(h["skill_claimed"] for h in horizons.values()),
        horizons=horizons,
    )
