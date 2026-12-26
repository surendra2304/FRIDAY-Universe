"""Leave an unsupported finding unverified (UTP-155).

Only a complete, eligible, non-simulated fixture record earns the
``fixture_verified`` label.  Every field is validated as an exact
built-in type before any caller code can run: hostile dict/str
subclasses are refused by type identity, never invoked.  Identity,
evidence and source are canonicalised (strip + NFKC), bounded, and
refused whole -- never echoed -- when they carry surrogates, control
or format characters, combining-marks-only text, or credential-shaped
content.  Presence alone earns nothing: the source must name a
fixture/mock origin and the evidence must be a substantive bounded
reference distinct from the source, so ``evidence="x"`` /
``source="y"`` and secret-shaped evidence stay unverified.
"""
from __future__ import annotations

import re
import unicodedata
from datetime import datetime, timezone

REQUIRED = ("id", "evidence", "source", "observed_at")

_MAX_ID = 128
_MAX_EVIDENCE = 512
_MAX_SOURCE = 64
_MAX_OBSERVED = 64
_MIN_EVIDENCE = 8

# A fixture_verified label may only be earned by a record whose source
# actually names a fixture/mock origin; any other source is unbound.
_FIXTURE_SOURCES = frozenset({
    "fixture", "mock", "mock-fixture", "fixture-record",
    "test-fixture", "fixture-source", "mock-record", "mock-source",
})

_CREDENTIAL = re.compile(
    r"(?i)(?:"
    r"\b(?:api[_-]?key|access[_-]?token|auth[_-]?token|bearer|password|"
    r"passwd|secret|token|credential|private[_-]?key)\b\s*[:=]\s*\S+"
    r"|\bsk-[A-Za-z0-9_-]{8,}"
    r"|\bghp_[A-Za-z0-9]{8,}"
    r"|\bgithub_pat_[A-Za-z0-9_]{8,}"
    r"|\bAKIA[0-9A-Z]{12,}"
    r"|\bxox[baprs]-[A-Za-z0-9-]{8,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r")"
)


def _canonical(value, limit):
    """Return canonical text or None; exact str only, no caller code."""
    if type(value) is not str or len(value) > limit:
        return None
    text = unicodedata.normalize("NFKC", value).strip()
    if not text or len(text) > limit:
        return None
    if all(unicodedata.combining(ch) for ch in text):
        return None
    for ch in text:
        category = unicodedata.category(ch)
        if category.startswith("C") or category == "Zl" or category == "Zp":
            return None
    if _CREDENTIAL.search(text):
        return None
    return text


def _result(record_id, status, verified, reasons):
    return {"id": record_id, "status": status, "verified": verified,
            "missing": reasons}


def assess_finding(record: dict) -> dict:
    if type(record) is not dict:
        return _result(None, "unverified", False,
                       list(REQUIRED) + ["non_mapping_record"])
    # Exact dict: reading keys/values runs no caller code.  Refuse
    # non-exact-string keys without echoing them.
    values = {}
    for key, value in record.items():
        if type(key) is not str or len(key) > 64:
            return _result(None, "unverified", False, ["invalid_record"])
        values[key] = value

    record_id = _canonical(values.get("id"), _MAX_ID)
    reasons = []
    if record_id is None:
        reasons.append("id" if "id" not in values else "id_invalid")

    evidence = _canonical(values.get("evidence"), _MAX_EVIDENCE)
    if evidence is None:
        reasons.append("evidence" if "evidence" not in values
                       else "evidence_invalid")
    elif len(evidence) < _MIN_EVIDENCE or len(set(evidence)) == 1:
        reasons.append("evidence_unbound")
        evidence = None

    source = _canonical(values.get("source"), _MAX_SOURCE)
    if source is None:
        reasons.append("source" if "source" not in values
                       else "source_invalid")
    elif source.lower() not in _FIXTURE_SOURCES:
        reasons.append("source_unbound")
        source = None
    if evidence is not None and source is not None \
            and evidence.lower() == source.lower():
        reasons.append("evidence_unbound")

    observed_raw = values.get("observed_at")
    if "observed_at" not in values:
        reasons.append("observed_at")
    else:
        observed_text = _canonical(observed_raw, _MAX_OBSERVED)
        if observed_text is None:
            reasons.append("observed_at_invalid")
        else:
            try:
                observed = datetime.fromisoformat(
                    observed_text.replace("Z", "+00:00"))
            except ValueError:
                reasons.append("observed_at_invalid")
            else:
                if observed.tzinfo is None or observed.utcoffset() is None:
                    reasons.append("observed_at_naive")
                elif observed > datetime.now(timezone.utc):
                    reasons.append("observed_at_future")

    simulated = values.get("simulated", False)
    if simulated is True:
        return _result(record_id, "simulated", False,
                       reasons + ["non_simulated_evidence"])
    if simulated is not False:
        reasons.append("non_simulated_evidence")
    if values.get("eligible") is not True:
        reasons.append("eligibility")
    if reasons:
        return _result(record_id, "unverified", False, reasons)
    return _result(record_id, "fixture_verified", True, [])
