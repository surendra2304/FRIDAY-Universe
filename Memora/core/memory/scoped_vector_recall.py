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
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Mapping

_MAX_ID_LENGTH = 256
_MAX_COLLECTION = 10_000
_CREDENTIAL_RE = re.compile(
    r"(?i)(?:(?:s[\s_./:+%-]*k|g[\s_./:+%-]*h[\s_./:+%-]*p|github[\s_./:+%-]*pat|akia|xox[baprs])"
    r"[\s_./:+%-]*[A-Za-z0-9]{4,}|-----BEGIN"
    r"|bearer[\s_./:+%-]+\S"
    r"|(?:api[\s_./:+%-]*key|pass[\s_./:+%-]*word|passwd|secret|token)"
    r"\s*[:=]|eyJ[A-Za-z0-9_-]{8,})"
)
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
    return _CREDENTIAL_RE.search(value) is None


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
    except Exception:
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
            result.add(item)
    except Exception:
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
    except Exception as exc:  # outage must not read as green
        return ScopedRecallResult(ok=False, error=_outage_error(exc))
    if hits is None or isinstance(hits, (str, bytes, Mapping)):
        return ScopedRecallResult(ok=False, error="backend_malformed_result")
    try:
        iterator = iter(hits)
    except Exception as exc:
        return ScopedRecallResult(ok=False, error=_outage_error(exc))

    ids: list[str] = []
    seen: set[str] = set()
    for _ in range(_MAX_COLLECTION + 1):
        try:
            hit = next(iterator)
        except StopIteration:
            return ScopedRecallResult(ok=True, ids=tuple(ids))
        except Exception as exc:
            return ScopedRecallResult(ok=False, error=_outage_error(exc))
        try:
            hit_id = hit.get("id") if isinstance(hit, Mapping) else None
        except Exception:
            return ScopedRecallResult(
                ok=False, error="backend_malformed_hit"
            )
        if not _valid_id(hit_id):
            return ScopedRecallResult(
                ok=False, error="backend_malformed_hit"
            )
        if hit_id in hidden or hit_id not in authorized:
            continue
        if hit_id in seen:
            continue
        seen.add(hit_id)
        ids.append(hit_id)
    return ScopedRecallResult(ok=False, error="backend_malformed_result")
