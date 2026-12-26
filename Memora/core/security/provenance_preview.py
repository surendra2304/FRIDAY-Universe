"""UTP-154: preview provenance repair without changing stored records.

Read-only preview over fixture records.  It reports precisely which
fixture would need repair and why, makes missing prerequisites
visible, and never signs or writes anything: inputs are not mutated
(byte-identical after the preview), ``signed`` and ``written`` are
always False, and unsigned or tamper-suspect records are flagged for
investigation rather than force-signed (signing them would fabricate
provenance).
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Mapping


@dataclass(frozen=True)
class FixturePreview:
    fixture_id: str | None
    needs_repair: bool
    action: str
    reasons: tuple[str, ...] = field(default_factory=tuple)
    missing_prerequisites: tuple[str, ...] = field(default_factory=tuple)
    signed: bool = False
    written: bool = False

    def as_dict(self) -> dict[str, Any]:
        return {
            "fixture_id": self.fixture_id,
            "needs_repair": self.needs_repair,
            "action": self.action,
            "reasons": list(self.reasons),
            "missing_prerequisites": list(self.missing_prerequisites),
            "signed": self.signed,
            "written": self.written,
        }


@dataclass(frozen=True)
class ProvenanceRepairPreview:
    fixtures: tuple[FixturePreview, ...]
    missing_prerequisites: tuple[str, ...] = field(default_factory=tuple)
    signed: bool = False
    written: bool = False

    @property
    def needing_repair(self) -> list[str | None]:
        return [f.fixture_id for f in self.fixtures if f.needs_repair]

    def as_dict(self) -> dict[str, Any]:
        return {
            "fixtures": [f.as_dict() for f in self.fixtures],
            "needing_repair": self.needing_repair,
            "missing_prerequisites": list(self.missing_prerequisites),
            "signed": self.signed,
            "written": self.written,
        }


def _preview_one(
    record: Mapping[str, Any],
    *,
    verifier: Callable[[Mapping[str, Any]], bool] | None,
    signing_key_available: bool,
) -> FixturePreview:
    if not isinstance(record, Mapping):
        return FixturePreview(
            fixture_id=None, needs_repair=False,
            action="investigate_malformed_record",
            reasons=("record is not a mapping",))
    fixture_id = record.get("id")
    if isinstance(fixture_id, str):
        try:
            fixture_id.encode("utf-8")
        except UnicodeEncodeError:
            fixture_id = None
    fixture_id = fixture_id.strip() if isinstance(fixture_id, str) and fixture_id.strip() else None
    reasons: list[str] = []
    missing: list[str] = []
    if fixture_id is None:
        reasons.append("fixture id missing")

    content = record.get("content")
    content_hash = record.get("content_hash")
    if isinstance(content, str) and isinstance(content_hash, str):
        actual = hashlib.sha256(content.strip().encode("utf-8", "surrogatepass")).hexdigest()
        if actual != content_hash:
            return FixturePreview(
                fixture_id=fixture_id,
                needs_repair=False,
                action="investigate_tamper_suspect",
                reasons=("content_hash does not match content; do not sign",),
            )
    elif content_hash is None:
        missing.append("content_hash")

    provenance = record.get("provenance")
    signature = (
        provenance.get("hmac_signature")
        if isinstance(provenance, Mapping)
        else None
    )
    if not isinstance(signature, str) or not signature.strip() or signature!=signature.strip():
        return FixturePreview(
            fixture_id=fixture_id,
            needs_repair=True,
            action="investigate_unsigned",
            reasons=tuple([*reasons, "no provenance signature present"]),
            missing_prerequisites=tuple(missing),
        )

    if verifier is None:
        return FixturePreview(
            fixture_id=fixture_id,
            needs_repair=False,
            action="cannot_determine",
            reasons=tuple(
                [*reasons, "signature present but validity not checked"]
            ),
            missing_prerequisites=tuple(
                [*missing, "signature verifier / current key"]
            ),
        )

    try:
        verified = verifier(record) is True
    except Exception:
        return FixturePreview(
            fixture_id=fixture_id, needs_repair=False,
            action="cannot_determine",
            reasons=tuple([*reasons, "signature verifier failed"]),
            missing_prerequisites=tuple(missing))
    if verified:
        return FixturePreview(
            fixture_id=fixture_id,
            needs_repair=False,
            action="none",
            reasons=tuple([*reasons, "signature verifies under current key"]),
            missing_prerequisites=tuple(missing),
        )

    if not signing_key_available:
        missing.append("signing key for repair")
    return FixturePreview(
        fixture_id=fixture_id,
        needs_repair=True,
        action="resign_candidate",
        reasons=tuple(
            [*reasons, "signature does not verify under current key"]
        ),
        missing_prerequisites=tuple(missing),
    )


def preview_provenance_repair(
    records: Iterable[Mapping[str, Any]],
    *,
    verifier: Callable[[Mapping[str, Any]], bool] | None = None,
    signing_key_available: bool = False,
) -> ProvenanceRepairPreview:
    """Preview only.  Inputs are read, never mutated, signed, or written."""
    fixtures = tuple(
        _preview_one(
            record,
            verifier=verifier,
            signing_key_available=signing_key_available,
        )
        for record in (records if isinstance(records,(list,tuple)) else [])
    )
    missing: list[str] = []
    for fixture in fixtures:
        for prerequisite in fixture.missing_prerequisites:
            if prerequisite not in missing:
                missing.append(prerequisite)
    return ProvenanceRepairPreview(
        fixtures=fixtures, missing_prerequisites=tuple(missing)
    )
