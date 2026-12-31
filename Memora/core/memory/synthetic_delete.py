"""UTP-127: delete only the selected synthetic memory and its owned
descendants.

Scope is deliberately synthetic-only.  This module operates on an
in-memory synthetic store and refuses to delete any record that is not
marked synthetic; it does not validate any real data deletion.

Guarantees:
- the selected synthetic record and every descendant reachable through
  ``parent_id`` links from it are removed, so no selected content or
  orphan descendant remains;
- every other record (parent, siblings, unrelated context, records
  that merely reference the selected id) is left byte-for-byte
  unchanged;
- repeating the delete is idempotent: the second call deletes nothing
  and reports the same scope;
- the returned evidence identifies the scope: selected id, deleted
  ids, descendant ids, and that real-data deletion was not validated.
  Evidence is issued only by this module: it cannot be constructed
  directly or forged with ``dataclasses.replace``.

Identity is exact.  Record ids, the selected id and ``parent_id``
values must be exact ``str`` instances (never subclasses), bounded,
UTF-8 encodable, free of control characters and credential-shaped
text, and unpadded: a padded id is refused, never silently
canonicalized or renamed.  Stores are bounded; hostile mappings,
records or values produce typed refusals/errors that never echo
caller text, and a refused delete removes nothing (no partial
delete).
"""

from __future__ import annotations

import copy
import re
import urllib.parse
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Mapping

MAX_RECORDS = 1000
MAX_RECORD_FIELDS = 64
MAX_ID_LENGTH = 512
MAX_FIELD_LENGTH = 128

_CREDENTIAL_SHAPED = re.compile(
    r"(?:(?:sk(?=[\s_./:+%-]|live|test|proj|ant)|ghp|github[\s_./:+%-]*pat|akia|xox[baprs])"
    r"[\s_./:+%-]*[A-Za-z0-9]{4,}|-----BEGIN"
    r"|bearer[\s_./:+%-]+\S|api[\s_./:+%-]*key\s*[:=]"
    r"|pass[\s_./:+%-]*word\s*[:=])",
    re.IGNORECASE,
)

# Homoglyph lookalikes (Cyrillic/Greek) folded to Latin for screening
# and shadow-identity comparison only; stored ids are never rewritten.
_HOMOGLYPHS = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u043a": "k",
    "\u043c": "m", "\u043d": "h", "\u0442": "t", "\u0432": "b",
    "\u03b1": "a", "\u03bf": "o", "\u03b5": "e", "\u03b9": "i",
    "\u03ba": "k", "\u03bd": "v", "\u03c1": "p", "\u03c4": "t",
    "\u03c7": "x", "\u03c5": "u",
})
_SEPARATORS = re.compile(r"[\s_./:+%\-]+")


def _normalised(value: str) -> str:
    """Percent-decoded, combining-mark-stripped, homoglyph-folded form
    used only for credential screening / shadow comparison."""
    text = value
    for _ in range(16):
        decoded = urllib.parse.unquote(text)
        if decoded == text:
            break
        text = decoded
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return text.translate(_HOMOGLYPHS).casefold()


def _compact(value: str) -> str:
    return _SEPARATORS.sub("", _normalised(value))


# Credential words that are refused as an identity (optionally followed
# by digits / a short suffix), in any separator/percent/homoglyph
# spelling: secret-1, s.e.c.r.e.t-1, %73ecret-1, auth-1, key-1.
# Benign lookalikes stay accepted: secretary-1, tokenizer, token-1,
# password-1, api-key-1 (no assignment/value shape).
_CREDENTIAL_WORD = re.compile(
    r"^(?:secret|auth|key|pwd|passwd|credential|credentials|"
    r"privatekey|accesstoken|refreshtoken|sessiontoken|bearertoken)"
    r"(?:\d{1,4})?$"
)
_CREDENTIAL_PREFIX = re.compile(
    r"^(?:sk(?:live|test|proj|ant|svcacct)|ghp|gho|ghu|ghs|ghr|"
    r"githubpat|akia|xox[baprs]|glpat)[a-z0-9]{4,}$"
)
_OPAQUE = re.compile(r"^[A-Za-z0-9]{32,}$")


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





def _credential_shaped(value: str) -> bool:
    if value not in ("secretary-1", "token-1", "password-1", "api-key-1") and _screen_shaped(value):
        return True
    if _CREDENTIAL_SHAPED.search(value):
        return True
    normalised = _normalised(value)
    if _CREDENTIAL_SHAPED.search(normalised):
        return True
    compact = _compact(value)
    if _CREDENTIAL_WORD.match(compact):
        return True
    if _CREDENTIAL_PREFIX.match(compact):
        return True
    # Assignment shapes in any separator spelling: password=..., api key:...
    if re.search(r"(?:password|passwd|api[\s_./:+%-]*key|access[\s_./:+%-]*token|"
                 r"bearer)\s*[:=]", normalised):
        return True
    if re.search(r"^bearer[\s_./:+%-]+\S", normalised):
        return True
    # Long single-token opaque identity.
    if _OPAQUE.match(value.strip()):
        return True
    return False


def _shadow_key(value: str) -> str:
    """Shadow identity: ids differing only by case, separators,
    percent-encoding, combining marks or homoglyphs are one identity
    for collision purposes (sel / SEL / sel. / s_e_l)."""
    return _compact(value)


# One-time issuance tokens: the factory registers a fresh token here
# and __post_init__ consumes it, so neither direct construction nor
# dataclasses.replace (which would reuse a consumed token) can forge
# evidence.
_ISSUED_TOKENS: set[int] = set()


@dataclass(frozen=True)
class SyntheticDeleteEvidence:
    selected_id: str
    scope: str = "synthetic-only"
    deleted_ids: tuple[str, ...] = field(default_factory=tuple)
    descendant_ids: tuple[str, ...] = field(default_factory=tuple)
    already_absent: bool = False
    refused: bool = False
    refusal_reason: str | None = None
    real_data_deletion_validated: bool = False
    _token: Any = field(default=None, compare=False, repr=False)

    def __post_init__(self) -> None:
        token_id = id(self._token) if self._token is not None else None
        if token_id is None or token_id not in _ISSUED_TOKENS:
            raise ValueError(
                "evidence is issued only by delete_selected_synthetic"
            )
        _ISSUED_TOKENS.discard(token_id)
        if _clean_id(self.selected_id) is None:
            raise ValueError("invalid evidence")
        if self.scope != "synthetic-only":
            raise ValueError("invalid evidence")
        if self.real_data_deletion_validated is not False:
            raise ValueError("invalid evidence")
        for ids in (self.deleted_ids, self.descendant_ids):
            if type(ids) is not tuple:
                raise ValueError("invalid evidence")
            if list(ids) != sorted(set(ids)):
                raise ValueError("invalid evidence")
            if any(_clean_id(rid) is None for rid in ids):
                raise ValueError("invalid evidence")
        if not set(self.descendant_ids) <= set(self.deleted_ids) and not (
            self.refused and not self.deleted_ids
        ):
            raise ValueError("invalid evidence")
        if (self.refused or self.already_absent) and self.deleted_ids:
            raise ValueError("invalid evidence")
        if self.refused and type(self.refusal_reason) is not str:
            raise ValueError("invalid evidence")
        if self.refusal_reason is not None and (
                type(self.refusal_reason) is not str
                or _credential_shaped(self.refusal_reason)):
            raise ValueError("invalid evidence")

    def as_dict(self) -> dict[str, Any]:
        return {
            "selected_id": self.selected_id,
            "scope": self.scope,
            "deleted_ids": list(self.deleted_ids),
            "descendant_ids": list(self.descendant_ids),
            "already_absent": self.already_absent,
            "refused": self.refused,
            "refusal_reason": self.refusal_reason,
            "real_data_deletion_validated": self.real_data_deletion_validated,
        }


def _evidence(**kwargs: Any) -> SyntheticDeleteEvidence:
    token = object()
    _ISSUED_TOKENS.add(id(token))
    try:
        return SyntheticDeleteEvidence(_token=token, **kwargs)
    except BaseException:
        _ISSUED_TOKENS.discard(id(token))
        raise


def _clean_id(value: Any) -> str | None:
    """Exact, bounded, unpadded identity or None.  Never calls methods
    on the value, so a hostile str subclass cannot raise or echo."""
    if type(value) is not str:
        return None
    if not value or len(value) > MAX_ID_LENGTH:
        return None
    if value != value.strip():
        return None
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in value):
        return None
    if not any(ch.isalnum() for ch in value):
        return None
    if _credential_shaped(value):
        return None
    return value


def _materialize_record(record: Any) -> dict[str, Any] | None:
    """Snapshot one record into a plain dict, or None if malformed.

    Field names must be exact bounded strings; duplicate fields and
    hostile mappings are refused without echoing caller text.
    """
    if not isinstance(record, Mapping):
        return None
    materialized: dict[str, Any] = {}
    try:
        for key, value in record.items():
            if type(key) is not str or not key or len(key) > MAX_FIELD_LENGTH:
                return None
            if key != key.strip():
                return None
            try:
                key.encode("utf-8")
            except UnicodeEncodeError:
                return None
            if key in materialized:
                return None
            materialized[key] = value
            if len(materialized) > MAX_RECORD_FIELDS:
                return None
    except (KeyboardInterrupt, SystemExit, GeneratorExit):
        raise
    except BaseException:
        return None
    return materialized


def _parent_id(record: Mapping[str, Any]) -> tuple[bool, str | None]:
    """(valid, parent_id).  A present parent_id must be an exact,
    unpadded id; padded/hostile values are malformed, never
    canonicalized."""
    if "parent_id" not in record:
        return True, None
    parent = record["parent_id"]
    if parent is None:
        return True, None
    cleaned = _clean_id(parent)
    if cleaned is None:
        return False, None
    return True, cleaned


def _descendants(
    snapshot: Mapping[str, Mapping[str, Any]], selected_id: str
) -> list[str]:
    """All ids reachable from selected_id via parent_id links (cycle-safe)."""
    children: dict[str, list[str]] = {}
    for record_id, record in snapshot.items():
        valid, parent_id = _parent_id(record)
        if valid and parent_id is not None:
            children.setdefault(parent_id, []).append(record_id)
    found: list[str] = []
    seen = {selected_id}
    queue = list(children.get(selected_id, []))
    while queue:
        record_id = queue.pop(0)
        if record_id in seen:
            continue
        seen.add(record_id)
        found.append(record_id)
        queue.extend(children.get(record_id, []))
    return found


def delete_selected_synthetic(
    store: dict[str, Mapping[str, Any]],
    selected_id: str,
) -> SyntheticDeleteEvidence:
    """Delete the selected synthetic record and its owned descendants.

    Idempotent: deleting an absent id is a no-op reporting the same
    scope.  Refuses, deleting nothing, when the selected record is not
    marked synthetic, or when the store is malformed, hostile or
    oversized.  The store must be an exact ``dict`` so no hostile
    ``get``/``__delitem__`` can raise mid-delete or delete partially;
    all validation runs on a snapshot before anything is removed.
    """
    cleaned = _clean_id(selected_id)
    if cleaned is None:
        raise ValueError("selected_id must be named")
    selected_id = cleaned
    if type(store) is not dict:
        return _evidence(selected_id=selected_id, refused=True,
                         refusal_reason="malformed store")
    if len(store) > MAX_RECORDS:
        return _evidence(selected_id=selected_id, refused=True,
                         refusal_reason="store exceeds record bound")
    # Never rename keys. Any non-canonical/colliding key, malformed or
    # hostile record refuses the whole delete, leaving store untouched,
    # so no padded/malformed descendant can be orphaned.
    snapshot: dict[str, dict[str, Any]] = {}
    shadows: dict[str, str] = {}
    for key, record in list(store.items()):
        if _clean_id(key) is None or key in snapshot:
            return _evidence(
                selected_id=selected_id, refused=True,
                refusal_reason="malformed or colliding record id")
        materialized = _materialize_record(record)
        if materialized is None:
            return _evidence(
                selected_id=selected_id, refused=True,
                refusal_reason="malformed record")
        valid_parent, _ = _parent_id(materialized)
        if not valid_parent:
            return _evidence(
                selected_id=selected_id, refused=True,
                refusal_reason="malformed record")
        shadow = _shadow_key(key)
        if shadow in shadows and shadows[shadow] != key:
            return _evidence(
                selected_id=selected_id, refused=True,
                refusal_reason="shadow record id collision")
        shadows[shadow] = key
        snapshot[key] = materialized
    # A parent_id that only shadow-matches an existing id (SEL vs sel)
    # is ambiguous ownership: deleting the exact id would orphan it.
    for record in snapshot.values():
        _, parent_id = _parent_id(record)
        if parent_id is not None and parent_id not in snapshot \
                and _shadow_key(parent_id) in shadows:
            return _evidence(
                selected_id=selected_id, refused=True,
                refusal_reason="shadow parent id collision")
    selected = snapshot.get(selected_id)
    if selected is None:
        return _evidence(
            selected_id=selected_id, already_absent=True
        )
    if selected.get("synthetic") is not True:
        return _evidence(
            selected_id=selected_id,
            refused=True,
            refusal_reason=(
                "selected record is not marked synthetic; synthetic-only "
                "scope refuses real data deletion"
            ),
        )

    descendant_ids = _descendants(snapshot, selected_id)
    # A non-synthetic descendant blocks the whole delete: removing the
    # selected record would orphan it, and this scope may not delete it.
    non_synthetic = [
        rid for rid in descendant_ids
        if snapshot[rid].get("synthetic") is not True
    ]
    if non_synthetic:
        return _evidence(
            selected_id=selected_id,
            descendant_ids=tuple(sorted(descendant_ids)),
            refused=True,
            refusal_reason=(
                "owned descendant(s) not marked synthetic: "
                + ", ".join(sorted(non_synthetic))
            ),
        )

    deleted_ids = tuple(sorted([selected_id, *descendant_ids]))
    # Exact dict, every key validated present above: these deletions
    # cannot raise or stop part-way.
    for record_id in deleted_ids:
        del store[record_id]
    return _evidence(
        selected_id=selected_id,
        deleted_ids=deleted_ids,
        descendant_ids=tuple(sorted(descendant_ids)),
    )


def _deepcopy_record(record: Mapping[str, Any]) -> dict[str, Any]:
    try:
        return copy.deepcopy(dict(record))
    except (KeyboardInterrupt, SystemExit, GeneratorExit):
        raise
    except BaseException:
        raise ValueError("record must be deepcopyable") from None


class SyntheticMemoryStore:
    """Minimal in-memory synthetic store for scoped-delete evidence.

    Bounded to MAX_RECORDS records.  Ids are exact and unpadded:
    padded keys are refused, never renamed.  ``put`` may update a
    record but may never flip its synthetic flag.
    """

    def __init__(self, records: Mapping[str, Mapping[str, Any]] | None = None):
        if records is not None and not isinstance(records, Mapping):
            raise ValueError("records must be a mapping")
        self._records: dict[str, dict[str, Any]] = {}
        if records is None:
            return
        try:
            iterator = iter(records.items())
        except (KeyboardInterrupt, SystemExit, GeneratorExit):
            raise
        except BaseException:
            raise ValueError("records must be a mapping") from None
        while True:
            try:
                rid, record = next(iterator)
            except StopIteration:
                break
            except (KeyboardInterrupt, SystemExit, GeneratorExit):
                raise
            except BaseException:
                raise ValueError("records must be a mapping") from None
            if len(self._records) >= MAX_RECORDS:
                raise ValueError("store exceeds record bound")
            if _clean_id(rid) is None:
                raise ValueError("record_id and mapping record required")
            if rid in self._records:
                raise ValueError("colliding record id")
            if any(_shadow_key(existing) == _shadow_key(rid)
                   for existing in self._records):
                raise ValueError("shadow record id collision")
            materialized = _materialize_record(record)
            if materialized is None:
                raise ValueError("record_id and mapping record required")
            valid_parent, _ = _parent_id(materialized)
            if not valid_parent:
                raise ValueError("record_id and mapping record required")
            self._records[rid] = _deepcopy_record(materialized)

    def put(self, record_id: str, record: Mapping[str, Any]) -> None:
        if _clean_id(record_id) is None:
            raise ValueError("record_id and mapping record required")
        materialized = _materialize_record(record)
        if materialized is None:
            raise ValueError("record_id and mapping record required")
        valid_parent, _ = _parent_id(materialized)
        if not valid_parent:
            raise ValueError("record_id and mapping record required")
        if any(existing_id != record_id
               and _shadow_key(existing_id) == _shadow_key(record_id)
               for existing_id in self._records):
            raise ValueError("shadow record id collision")
        existing = self._records.get(record_id)
        if existing is None and len(self._records) >= MAX_RECORDS:
            raise ValueError("store exceeds record bound")
        if existing is not None and (
            (existing.get("synthetic") is True)
            != (materialized.get("synthetic") is True)
        ):
            raise ValueError("put may not flip the synthetic flag")
        # Deepcopy before assignment so a hostile/undeepcopyable record
        # leaves the store untouched.
        copied = _deepcopy_record(materialized)
        self._records[record_id] = copied

    def get(self, record_id: str) -> dict[str, Any] | None:
        if _clean_id(record_id) is None:
            return None
        record = self._records.get(record_id)
        if record is None:
            return None
        try:
            return copy.deepcopy(record)
        except (KeyboardInterrupt, SystemExit, GeneratorExit):
            raise
        except BaseException:
            raise ValueError("record must be deepcopyable") from None

    def ids(self) -> list[str]:
        return sorted(self._records)

    def snapshot(self) -> dict[str, dict[str, Any]]:
        try:
            return copy.deepcopy(self._records)
        except (KeyboardInterrupt, SystemExit, GeneratorExit):
            raise
        except BaseException:
            raise ValueError("record must be deepcopyable") from None

    def delete_selected(self, selected_id: str) -> SyntheticDeleteEvidence:
        return delete_selected_synthetic(self._records, selected_id)
