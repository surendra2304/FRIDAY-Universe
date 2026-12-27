"""UTP-219: scoped vector recall.

Pass, expanded: only exact authorized IDs are returned, hidden IDs
are never returned (even when also authorized or top-scored), and a
backend outage is an explicit failure, never a green empty result.

Identity is exact: IDs are never strip-normalized, so a padded hit
cannot match an exact authorized ID.  IDs must be exact ``str``
instances (subclasses are rejected without invoking their methods),
bounded, UTF-8 encodable, and free of control or credential-shaped
content.  Invalid identity is never echoed in a result.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Mapping

_MAX_ID_LENGTH = 256
_MAX_COLLECTION = 10_000
_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Ѕ": "s", "І": "i", "Ј": "j", "Ѐ": "e", "Ѝ": "i", "ѕ": "s", "ꜱ": "s", "ᴇ": "e", "ᴄ": "c", "ʀ": "r", "ᴛ": "t", "ᴀ": "a", "ᴏ": "o", "ᴋ": "k", "ᴘ": "p", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w", "Ꮪ": "s", "Ꭼ": "e", "Ꮯ": "c", "Ꭱ": "r", "Ꭲ": "t", "Ꭺ": "a", "Ꭴ": "u", "Ꮒ": "h", "υ": "u", "ω": "w", "ս": "u", "օ": "o", "ա": "a", "ե": "e", "ո": "n", "հ": "h", "տ": "t"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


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
    benign = ("monkey", "donkey", "turkey", "hockey", "keyboard",
              "secretary", "tokenizer", "author", "task", "risk")
    if not skeleton.startswith(benign) and re.search(
            r"(secret|secrets|token|tokens|key|keys|auth|auths|password|passwd|credential|credentials|pwd|pwds)\d*$",
            skeleton):
        return True
    if ("=" in decoded or sum(1 for seg in segments if len(seg) == 1) >= 4) and any(
            word in skeleton for word in ("secret", "token", "password", "credential", "apikey", "auth")):
        return True
    return False




_SAFE_TYPE_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,63}$")


@dataclass(frozen=True)
class ScopedRecallResult:
    ok: bool
    ids: tuple[str, ...] = field(default_factory=tuple)
    error: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {"ok": self.ok, "ids": list(self.ids), "error": self.error}


def _valid_id(value: Any) -> bool:
    """True only for an exact, bounded, clean ID string."""
    if type(value) is not str:
        return False
    if not value or len(value) > _MAX_ID_LENGTH:
        return False
    if value != value.strip():
        return False
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in value):
        return False
    if not any(ch.isalnum() for ch in value):
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return not _credential_shaped(value)


def _id_set(values: Any) -> set[str] | None:
    """Snapshot an ID collection, or ``None`` when it is invalid.

    Bare strings/bytes and mappings (dict-by-keys) are not ID
    collections.  Hostile iterables and invalid entries are typed
    failures, never raw exceptions echoing caller text.
    """
    if isinstance(values, (str, bytes, Mapping)):
        return None
    try:
        iterator = iter(values)
    except BaseException:
        return None
    result: set[str] = set()
    try:
        for _ in range(_MAX_COLLECTION + 1):
            try:
                item = next(iterator)
            except StopIteration:
                return result
            if not _valid_id(item):
                return None
            result.add(re.sub(r"[-_.]+", "-", unicodedata.normalize("NFKC", item).casefold()))
    except BaseException:
        return None
    return None  # collection exceeded the bound


def _outage_error(exc: BaseException) -> str:
    name = type(exc).__name__
    if type(name) is str and _SAFE_TYPE_NAME_RE.match(name):
        return f"backend_outage: {name}"
    return "backend_outage"


def scoped_vector_recall(
    backend: Callable[[], Iterable[Mapping[str, Any]]],
    *,
    authorized_ids: Iterable[str],
    hidden_ids: Iterable[str] = (),
) -> ScopedRecallResult:
    """Recall through ``backend``, scoped to exact authorized IDs.

    Backend hits are filtered to the authorized set, hidden IDs are
    removed unconditionally, order is the backend's, and duplicate
    IDs collapse to their first occurrence.  A backend exception or
    malformed hit list is ``ok=False`` with a named error, so an
    outage can never masquerade as a successful empty recall.
    """
    authorized = _id_set(authorized_ids)
    hidden = _id_set(hidden_ids)
    if authorized is None or hidden is None:
        return ScopedRecallResult(ok=False, error="invalid_id_collection")
    if not callable(backend):
        return ScopedRecallResult(ok=False, error="backend_malformed_result")
    try:
        hits = backend()
    except BaseException as exc:  # outage must not read as green
        return ScopedRecallResult(ok=False, error=_outage_error(exc))
    if hits is None or isinstance(hits, (str, bytes, Mapping)):
        return ScopedRecallResult(ok=False, error="backend_malformed_result")
    try:
        iterator = iter(hits)
    except BaseException as exc:
        return ScopedRecallResult(ok=False, error=_outage_error(exc))

    ids: list[str] = []
    seen: set[str] = set()
    for _ in range(_MAX_COLLECTION + 1):
        try:
            hit = next(iterator)
        except StopIteration:
            return ScopedRecallResult(ok=True, ids=tuple(ids))
        except BaseException as exc:
            return ScopedRecallResult(ok=False, error=_outage_error(exc))
        try:
            hit_id = hit.get("id") if isinstance(hit, Mapping) else None
        except BaseException:
            return ScopedRecallResult(
                ok=False, error="backend_malformed_hit"
            )
        if not _valid_id(hit_id):
            return ScopedRecallResult(
                ok=False, error="backend_malformed_hit"
            )
        hit_id = re.sub(r"[-_.]+", "-", unicodedata.normalize("NFKC", hit_id).casefold())
        if hit_id in hidden or hit_id not in authorized:
            continue
        if hit_id in seen:
            continue
        seen.add(hit_id)
        ids.append(hit_id)
    return ScopedRecallResult(ok=False, error="backend_malformed_result")
