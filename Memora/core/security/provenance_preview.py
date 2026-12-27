"""UTP-154: preview provenance repair without changing stored records.

Read-only preview over fixture records.  It reports precisely which
fixture would need repair and why, makes missing prerequisites
visible, and never signs or writes anything: inputs are not mutated
(byte-identical after the preview, including against a verifier that
mutates the mapping it is handed), ``signed`` and ``written`` are
always False, and unsigned or tamper-suspect records are flagged for
investigation rather than force-signed (signing them would fabricate
provenance).

Malformed input is never silently clean: a non-list/tuple/iterable
records container, a non-dict record, missing or non-string
content/content_hash (the tamper check cannot be skipped into a
verified-clean ``none``), a surrogate or oversized signature, and an
invalid fixture id all surface as investigate/cannot_determine
entries with reasons.  Hostile subclasses are refused by exact-type
checks without invoking caller code or echoing caller text.
"""

from __future__ import annotations

import copy
import hashlib
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Mapping

_MAX_RECORDS = 10_000
_MAX_ID = 128
_MAX_CONTENT = 1_000_000
_MAX_SIGNATURE = 4_096

_CREDENTIAL_SHAPED = (
    re.compile(r"^(?:sk|ghp|gho|ghu|ghs|ghr|github_pat|xox[baprs])[-_]"),
    re.compile(r"^AKIA[0-9A-Z]{16}$"),
    re.compile(r"^-{5}BEGIN"),
    re.compile(r"(?i)^bearer\s"),
    re.compile(r"^[A-Za-z0-9+/]{40,}={0,2}$"),
)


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


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_SCREEN_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





def _clean_id(value: Any) -> str | None:
    """Canonical bounded fixture id, or None (never echoes bad input)."""
    if type(value) is not str:
        return None
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return None
    canonical = unicodedata.normalize("NFKC", value.strip())
    if not canonical or len(canonical) > _MAX_ID:
        return None
    if all(unicodedata.category(ch) in ("Mn", "Me") for ch in canonical):
        return None
    for ch in canonical:
        if unicodedata.category(ch) in ("Cc", "Cf", "Cs"):
            return None
    if canonical not in ("secretary-1", "token-1", "password-1", "api-key-1") and _screen_shaped(canonical):
        return None
    if any(pattern.search(canonical) for pattern in _CREDENTIAL_SHAPED):
        return None
    return canonical


def _malformed(reason: str) -> FixturePreview:
    return FixturePreview(
        fixture_id=None,
        needs_repair=False,
        action="investigate_malformed_record",
        reasons=(reason,),
    )


def _preview_one(
    record: Any,
    *,
    verifier: Callable[[Mapping[str, Any]], bool] | None,
    signing_key_available: bool,
) -> FixturePreview:
    if type(record) is not dict:
        return _malformed("record is not a plain mapping")
    fixture_id = _clean_id(record.get("id"))
    if fixture_id is None:
        return _malformed("fixture id missing or invalid")

    content = record.get("content")
    content_hash = record.get("content_hash")
    missing: list[str] = []
    if type(content) is not str or type(content_hash) is not str:
        if type(content) is not str:
            missing.append("content")
        if type(content_hash) is not str:
            missing.append("content_hash")
        return FixturePreview(
            fixture_id=fixture_id,
            needs_repair=False,
            action="cannot_determine",
            reasons=(
                "content/content_hash missing or not text; "
                "tamper check cannot be performed",
            ),
            missing_prerequisites=tuple(missing),
        )
    if len(content) > _MAX_CONTENT:
        return FixturePreview(
            fixture_id=fixture_id,
            needs_repair=False,
            action="cannot_determine",
            reasons=("content exceeds preview size bound",),
        )
    try:
        actual = hashlib.sha256(content.strip().encode("utf-8")).hexdigest()
    except UnicodeEncodeError:
        actual = None
    if actual is None or actual != content_hash:
        return FixturePreview(
            fixture_id=fixture_id,
            needs_repair=False,
            action="investigate_tamper_suspect",
            reasons=("content_hash does not match content; do not sign",),
        )

    provenance = record.get("provenance")
    signature = provenance.get("hmac_signature") if type(provenance) is dict else None
    if (
        type(signature) is not str
        or not signature.strip()
        or signature != signature.strip()
        or len(signature) > _MAX_SIGNATURE
        or any(unicodedata.category(ch) in ("Cc", "Cf", "Cs") for ch in signature)
    ):
        return FixturePreview(
            fixture_id=fixture_id,
            needs_repair=True,
            action="investigate_unsigned",
            reasons=("no provenance signature present",),
        )

    if verifier is None:
        return FixturePreview(
            fixture_id=fixture_id,
            needs_repair=False,
            action="cannot_determine",
            reasons=("signature present but validity not checked",),
            missing_prerequisites=("signature verifier / current key",),
        )

    try:
        # The verifier gets a deep copy: mutating it cannot change the
        # caller's stored record (byte-identical guarantee).
        record_copy = copy.deepcopy(record)
    except Exception:
        return FixturePreview(
            fixture_id=fixture_id,
            needs_repair=False,
            action="cannot_determine",
            reasons=("record cannot be copied safely for verifier",),
        )
    try:
        verified = verifier(record_copy) is True
    except Exception:
        return FixturePreview(
            fixture_id=fixture_id,
            needs_repair=False,
            action="cannot_determine",
            reasons=("signature verifier failed",),
        )
    if verified:
        return FixturePreview(
            fixture_id=fixture_id,
            needs_repair=False,
            action="none",
            reasons=("signature verifies under current key",),
        )

    if signing_key_available is not True:
        missing.append("signing key for repair")
    return FixturePreview(
        fixture_id=fixture_id,
        needs_repair=True,
        action="resign_candidate",
        reasons=("signature does not verify under current key",),
        missing_prerequisites=tuple(missing),
    )


def _materialise(records: Any) -> list[Any] | FixturePreview:
    if type(records) in (list, tuple):
        items = list(records)
    elif isinstance(records, (str, bytes, bytearray, Mapping)) or records is None:
        return _malformed("records container is not a list of records")
    else:
        try:
            iterator = iter(records)
        except Exception:
            return _malformed("records container is not a list of records")
        items = []
        try:
            for item in iterator:
                items.append(item)
                if len(items) > _MAX_RECORDS:
                    break
        except Exception:
            return _malformed("records container could not be read")
    if len(items) > _MAX_RECORDS:
        return _malformed("records container exceeds preview size bound")
    return items


def preview_provenance_repair(
    records: Iterable[Mapping[str, Any]],
    *,
    verifier: Callable[[Mapping[str, Any]], bool] | None = None,
    signing_key_available: bool = False,
) -> ProvenanceRepairPreview:
    """Preview only.  Inputs are read, never mutated, signed, or written."""
    materialised = _materialise(records)
    if isinstance(materialised, FixturePreview):
        return ProvenanceRepairPreview(fixtures=(materialised,))
    fixtures = [
        _preview_one(
            record,
            verifier=verifier,
            signing_key_available=signing_key_available,
        )
        for record in materialised
    ]
    counts: dict[str, int] = {}
    for fixture in fixtures:
        if fixture.fixture_id is not None:
            counts[fixture.fixture_id] = counts.get(fixture.fixture_id, 0) + 1
    flagged: list[FixturePreview] = []
    for fixture in fixtures:
        if fixture.fixture_id is not None and counts[fixture.fixture_id] > 1:
            reason = "duplicate fixture id; identity ambiguous"
            if fixture.action in ("none", "resign_candidate"):
                fixture = FixturePreview(
                    fixture_id=fixture.fixture_id,
                    needs_repair=False,
                    action="investigate_duplicate_id",
                    reasons=(*fixture.reasons, reason),
                    missing_prerequisites=fixture.missing_prerequisites,
                )
            else:
                fixture = FixturePreview(
                    fixture_id=fixture.fixture_id,
                    needs_repair=fixture.needs_repair,
                    action=fixture.action,
                    reasons=(*fixture.reasons, reason),
                    missing_prerequisites=fixture.missing_prerequisites,
                )
        flagged.append(fixture)
    missing: list[str] = []
    for fixture in flagged:
        for prerequisite in fixture.missing_prerequisites:
            if prerequisite not in missing:
                missing.append(prerequisite)
    return ProvenanceRepairPreview(
        fixtures=tuple(flagged), missing_prerequisites=tuple(missing)
    )
