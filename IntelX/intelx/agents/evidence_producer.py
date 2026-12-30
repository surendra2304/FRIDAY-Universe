"""UTP-200: attribute stored evidence to its declared producer.

Attribution is verified only when the record carries a bounded,
well-formed evidence ID, one declared producer, and an event writer
permitted for that producer. Missing, malformed, or conflicting
producer/writer/ID information is ``unknown`` and cannot be verified.
The payload is never copied into the attribution result, and malformed
identity values are never echoed back.

Hardening (fix for PR #4893, verdict 8074060167): surrogate or
secret-shaped producer/writer values never verify or echo; evidence IDs
are bounded exact strings or bounded integers (NaN, tuple, bytes, huge
integers, and over-long strings are invalid); hostile Mapping access
returns a typed ``unknown`` result instead of raising; padded duplicate
permitted-writer entries collapse instead of false-invalidating; a dict
is not accepted as a permitted-writer collection by its keys.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any, Collection, Iterable, Mapping

_MAX_ID_LEN = 256
_MAX_NAME_LEN = 256
_MAX_DECLARATIONS = 100
_MAX_PERMITTED = 1000
_MAX_BATCH = 10000
_MAX_INT_ID = 2**63 - 1

_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Ѕ": "s", "І": "i", "Ј": "j", "Ѐ": "e", "Ѝ": "i", "ѕ": "s", "ꜱ": "s", "ᴇ": "e", "ᴄ": "c", "ʀ": "r", "ᴛ": "t", "ᴀ": "a", "ᴏ": "o", "ᴋ": "k", "ᴘ": "p", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w", "Ꮪ": "s", "Ꭼ": "e", "Ꮯ": "c", "Ꭱ": "r", "Ꭲ": "t", "Ꭺ": "a", "Ꭴ": "u", "Ꮒ": "h", "υ": "u", "ω": "o", "ս": "u", "օ": "o", "ա": "a", "ե": "e", "ո": "n", "հ": "h", "տ": "t", "Ꮧ": "a", "ꭰ": "a", "Υ": "u", "υ": "u", "Ω": "o", "ω": "o", "ꪰ": "a"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza")
_WORDS = ("secret", "token", "auth", "key", "passphrase", "passcode", "seedphrase", "otp", "mnemonic", "pin", "recoveryphrase", "seed")


def _credential_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(32):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_CONFUSABLES)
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
    if any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS):
        return True
    if "=" in decoded:
        left = "".join(seg for seg in re.split(r"[^a-z0-9]+", decoded.split("=", 1)[0].casefold()) if seg)
        if re.search(r"(secret|token|key|auth|password|passwd|credential|pwd|passphrase|passcode)s?$", left):
            return True
    if re.match(r"(credential|token|secret|password|passwd|auth|apikey|seedphrase|otp|mnemonic|pin|recoveryphrase)[a-z]", skeleton) and not skeleton.startswith(("tokenizer", "secretary", "author")):
        return True
    benign = ("monkey", "donkey", "turkey", "hockey", "keyboard",
              "secretary", "tokenizer", "author", "task", "risk")
    if not re.fullmatch(r"(monkey|donkey|turkey|hockey|keyboard|secretary|tokenizer|author|task|risk)\d*", skeleton) and re.search(
            r"(secret|secrets|token|tokens|key|keys|auth|auths|password|passwd|credential|credentials|pwd|pwds|passphrase|passphrases|passcode|passcodes|seedphrase|seedphrases|otp|otps|mnemonic|mnemonics|pin|pins|recoveryphrase|seed)\d*$",
            skeleton):
        return True
    if ("=" in decoded or sum(1 for seg in segments if len(seg) == 1) >= 4) and any(
            word in skeleton for word in ("secret", "token", "password", "credential", "apikey", "auth")):
        return True
    return False



_MISSING = object()
_HOSTILE = object()


def _unknown(evidence_id, reason):
    return {"evidence_id": evidence_id, "producer": "unknown",
            "status": "unknown", "verified": False, "reason": reason,
            "payload_included": False}


def _safe_get(mapping, key):
    """mapping.get that never raises; _HOSTILE on any failure."""
    try:
        return mapping.get(key)
    except BaseException:
        return _HOSTILE


def _is_mapping(value):
    try:
        return isinstance(value, Mapping)
    except Exception:
        return False


def _clean_name(value):
    """Return stripped plain name, '' if blank, None if malformed.

    Exact ``str`` only: subclasses (whose strip/eq/hash may be hostile)
    are malformed. Surrogates, control characters, over-long, and
    secret-shaped values are malformed and never echoed.
    """
    if type(value) is not str:
        return None
    try:
        cleaned = value.strip()
        cleaned.encode("utf-8")
    except Exception:
        return None
    if not cleaned:
        return ""
    if len(cleaned) > _MAX_NAME_LEN:
        return None
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in cleaned):
        return None
    if not any(unicodedata.category(ch).startswith(("L", "N")) for ch in cleaned):
        return None
    if _credential_shaped(cleaned):
        return None
    return re.sub(r"[^a-z0-9]+", "-", cleaned.casefold())


def _clean_evidence_id(value):
    """Return (id, state): state is 'ok', 'missing', or 'invalid'."""
    if value is None:
        return None, "missing"
    if type(value) is str:
        cleaned = _clean_name(value)
        if cleaned is None:
            return None, "invalid"
        if cleaned == "":
            return None, "missing"
        return cleaned, "ok"
    if type(value) is int:  # exact int; bool is a subclass, excluded
        if abs(value) > _MAX_INT_ID:
            return None, "invalid"
        return value, "ok"
    # float (incl. NaN), tuple, bytes, bool, subclasses, everything else
    return None, "invalid"


def _declared_producers(record):
    """Return (set_of_producers, error_reason_or_None)."""
    declared = set()
    candidates = []
    for key in ("declared_producer", "producer"):
        value = _safe_get(record, key)
        if value is _HOSTILE:
            return None, "invalid_record"
        candidates.append(value)
    declarations = _safe_get(record, "declarations")
    if declarations is _HOSTILE:
        return None, "invalid_record"
    if declarations is not None:
        if type(declarations) not in (list, tuple):
            return None, "invalid_declarations"
        if len(declarations) > _MAX_DECLARATIONS:
            return None, "invalid_declarations"
        for extra in declarations:
            if _is_mapping(extra):
                value = _safe_get(extra, "producer")
                if value is _HOSTILE:
                    return None, "invalid_declarations"
                candidates.append(value)
            else:
                candidates.append(extra)
    for candidate in candidates:
        if candidate is None:
            continue
        cleaned = _clean_name(candidate)
        if cleaned is None:
            return None, "invalid_declared_producer"
        if cleaned:
            declared.add(cleaned)
    return declared, None


def _permitted_set(permitted_writers, producer):
    """Return (set_or_None, error_reason_or_None)."""
    permitted = _safe_get(permitted_writers, producer)
    if permitted is None:
        try:
            for _k in list(permitted_writers.keys()):
                if type(_k) is str and re.sub(r"[^a-z0-9]+", "-", _k.strip().casefold()) == producer:
                    permitted = _safe_get(permitted_writers, _k); break
        except BaseException:
            return None, "invalid_permitted_writers"
    if permitted is _HOSTILE:
        return None, "invalid_permitted_writers"
    if permitted is None:
        return set(), None
    # A dict/mapping is not a writer collection; bare strings neither.
    # Only plain list/tuple/set/frozenset are iterated, so hostile
    # Collection subclasses cannot raise during iteration.
    if type(permitted) not in (list, tuple, set, frozenset):
        return None, "invalid_permitted_writers"
    if len(permitted) > _MAX_PERMITTED:
        return None, "invalid_permitted_writers"
    cleaned_set = set()
    for entry in permitted:
        cleaned = _clean_name(entry)
        if not cleaned:  # malformed or blank entry
            return None, "invalid_permitted_writers"
        cleaned_set.add(cleaned)  # padded duplicates collapse
    return cleaned_set, None


def attribute_evidence(record: Mapping[str, Any],
                       permitted_writers: Mapping[str, Collection[str]]):
    if not _is_mapping(record):
        return _unknown(None, "invalid_record")
    if not _is_mapping(permitted_writers):
        return _unknown(None, "invalid_permitted_writers")

    raw_id = _safe_get(record, "evidence_id")
    if raw_id is _HOSTILE:
        return _unknown(None, "invalid_record")
    if raw_id is None:
        raw_id = _safe_get(record, "id")
        if raw_id is _HOSTILE:
            return _unknown(None, "invalid_record")
    evidence_id, state = _clean_evidence_id(raw_id)
    if state == "missing":
        return _unknown(None, "missing_evidence_id")
    if state == "invalid":
        return _unknown(None, "invalid_evidence_id")

    declared, error = _declared_producers(record)
    if error:
        return _unknown(evidence_id, error)
    if not declared:
        return _unknown(evidence_id, "missing_declared_producer")
    if len(declared) > 1:
        return _unknown(evidence_id, "conflicting_declared_producer")
    producer = next(iter(declared))

    raw_writer = _safe_get(record, "event_writer")
    if raw_writer is _HOSTILE:
        return _unknown(evidence_id, "invalid_record")
    if raw_writer is None:
        raw_writer = _safe_get(record, "writer")
        if raw_writer is _HOSTILE:
            return _unknown(evidence_id, "invalid_record")
    if raw_writer is None:
        return _unknown(evidence_id, "missing_event_writer")
    writer = _clean_name(raw_writer)
    if writer is None:
        return _unknown(evidence_id, "invalid_event_writer")
    if not writer:
        return _unknown(evidence_id, "missing_event_writer")

    permitted_set, error = _permitted_set(permitted_writers, producer)
    if error:
        return _unknown(evidence_id, error)
    if writer not in permitted_set:
        return _unknown(evidence_id, "event_writer_not_permitted")

    return {"evidence_id": evidence_id, "producer": producer,
            "status": "verified", "verified": True,
            "reason": "permitted_event_writer",
            "event_writer": writer, "payload_included": False}


def attribute_batch(records: Iterable[Mapping[str, Any]],
                    permitted_writers: Mapping[str, Collection[str]]):
    if isinstance(records, (str, bytes)) or not isinstance(records, Iterable):
        return [_unknown(None, "invalid_records")]
    rows = []
    try:
        for record in records:
            rows.append(record)
            if len(rows) > _MAX_BATCH:
                return [_unknown(None, "invalid_records")]
    except BaseException:
        return [_unknown(None, "invalid_records")]

    producers_by_id: dict[Any, set] = {}
    for record in rows:
        if not _is_mapping(record):
            continue
        raw_id = _safe_get(record, "evidence_id")
        if raw_id is None:
            raw_id = _safe_get(record, "id")
        if raw_id is _HOSTILE:
            continue
        evidence_id, state = _clean_evidence_id(raw_id)
        if state != "ok":
            continue
        declared, error = _declared_producers(record)
        if error or not declared:
            continue
        producers_by_id.setdefault(str(evidence_id), set()).update(declared)

    results = []
    for record in rows:
        if not _is_mapping(record):
            results.append(_unknown(None, "invalid_record"))
            continue
        raw_id = _safe_get(record, "evidence_id")
        if raw_id is None:
            raw_id = _safe_get(record, "id")
        if raw_id is _HOSTILE:
            results.append(_unknown(None, "invalid_record"))
            continue
        evidence_id, state = _clean_evidence_id(raw_id)
        if state == "ok" and len(producers_by_id.get(str(evidence_id), ())) > 1:
            results.append(
                _unknown(evidence_id, "conflicting_declared_producer"))
        else:
            results.append(attribute_evidence(record, permitted_writers))
    return results
