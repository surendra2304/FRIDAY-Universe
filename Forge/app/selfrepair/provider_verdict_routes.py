"""UTP-179: one provider verdict across every task-read route.

Synthetic fixture only; no webhook traffic leaves the fixture. All
read routes (both detail registrations, poll, and the captured
terminal delivery payload) build their view through the same verdict
function, so a legacy alias cannot omit a present degraded/mock stamp
and no route can display mock or fallback work as clean real work.
Missing proof never borrows a clean result.

Hostile-input hardening (Muse 3 verdict 8076182555): identity,
stamp and status values must be exact ``str`` (never a subclass),
bounded, UTF-8 encodable and free of control / secret-shaped text
before they may be echoed; anything else is replaced by a typed
label. Hostile containers and undeepcopyable records return typed
results instead of raising raw errors that echo caller text.
"""

from __future__ import annotations

import copy
import re
import unicodedata
from typing import Any, Mapping

_MAX_ID = 256
_MAX_STAMP = 256
_MAX_STATUS = 64
_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza")
_WORDS = ("secret", "token", "auth", "key")


def _credential_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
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
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)


def _safe_get(record: Any, key: str) -> Any:
    """Mapping.get that never raises and never echoes caller text."""
    try:
        if not isinstance(record, Mapping):
            return None
        return record.get(key)
    except BaseException:
        return None


def _clean_text(value: Any, limit: int) -> str | None:
    """Exact-str, bounded, UTF-8, control/secret-free text or None."""
    if type(value) is not str:
        return None
    try:
        text = value.strip()
        if not text or len(text) > limit:
            return None
        text.encode("utf-8")  # lone surrogates raise here
    except Exception:
        return None
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        return None
    if not any(unicodedata.category(ch).startswith(("L", "N")) for ch in text):
        return None
    if _credential_shaped(text):
        return None
    return text


def _stamp(record: Any) -> str | None:
    raw = _safe_get(record, "degraded_stamp")
    if raw is None:
        return None
    if type(raw) is str and not raw.strip():
        return None  # blank stamp is no stamp
    cleaned = _clean_text(raw, _MAX_STAMP)
    # Present but invalid (surrogate, oversized, hostile subclass,
    # non-string, secret-shaped): still blocks clean, never echoed.
    return cleaned if cleaned is not None else "degraded_stamp_present"


def provider_verdict(record: Any) -> dict[str, Any]:
    """Typed provider verdict for one synthetic task record."""
    if not isinstance(record, Mapping):
        return {"provider_verdict": "unknown_missing_proof",
                "degraded_stamp": "unknown_record",
                "real_provider": False, "clean": False}
    kind_raw = _clean_text(_safe_get(record, "provider_kind"), 64)
    kind = kind_raw.lower() if kind_raw is not None else None
    stamp = _stamp(record)
    proof = _safe_get(record, "proof")
    audit_ok = _safe_get(proof, "audit_event") is True
    graph_ok = _safe_get(proof, "graph_result") is True
    if kind == "mock":
        return {"provider_verdict": "mock_not_real",
                "degraded_stamp": stamp or "mock_provider",
                "real_provider": False, "clean": False}
    if kind == "fallback":
        return {"provider_verdict": "real_fallback_degraded",
                "degraded_stamp": stamp or "fallback_provider",
                "real_provider": True, "clean": False}
    if stamp is not None:
        # A present degraded stamp blocks clean on every route and
        # stays marked; it is never omitted or laundered.
        return {"provider_verdict": "real_degraded_stamped",
                "degraded_stamp": stamp,
                "real_provider": kind == "clean", "clean": False}
    if kind == "clean" and audit_ok and graph_ok:
        return {"provider_verdict": "real_clean",
                "degraded_stamp": None,
                "real_provider": True, "clean": True}
    missing = []
    if kind != "clean":
        missing.append("provider_kind")
    if not audit_ok:
        missing.append("audit_event")
    if not graph_ok:
        missing.append("graph_result")
    return {"provider_verdict": "unknown_missing_proof",
            "degraded_stamp": "missing_proof:" + ",".join(missing),
            "real_provider": False, "clean": False}


class ProviderVerdictFixture:
    """Local task store with four read routes over one verdict."""

    def __init__(self) -> None:
        self._tasks: dict[str, Mapping[str, Any]] = {}
        self.webhook_sink: list[dict[str, Any]] = []

    def add(self, record: Mapping[str, Any]) -> dict[str, Any]:
        task_id = _clean_text(_safe_get(record, "task_id"), _MAX_ID)
        if task_id is None:
            return {"accepted": False, "reason": "invalid_task_id"}
        task_id = re.sub(r"[-_.]+", "-", task_id.casefold())
        if task_id in self._tasks:
            return {"accepted": False, "reason": "duplicate_task"}
        try:
            stored = copy.deepcopy(dict(record))
        except Exception:
            # Undeepcopyable extra (e.g. threading.Lock) or hostile
            # Mapping iteration: typed rejection, no raw raise.
            return {"accepted": False, "reason": "invalid_record"}
        self._tasks[task_id] = stored
        return {"accepted": True, "task_id": task_id}

    def _view(self, task_id: Any, route: str) -> dict[str, Any]:
        cleaned = _clean_text(task_id, _MAX_ID)
        # Echo the caller's spelling only when it is valid text;
        # surrogate/oversized/hostile ids are never echoed.
        key = (re.sub(r"[-_.]+", "-", cleaned.casefold())
               if cleaned is not None else None)
        shown_id = key
        record = self._tasks.get(key) if key is not None else None
        if record is None:
            return {"route": route, "task_id": shown_id,
                    "status": "unknown_task",
                    **provider_verdict(None)}
        try:
            has_status = "status" in record
        except Exception:
            has_status = True
        if not has_status:
            status = "terminal"
        else:
            status = _clean_text(_safe_get(record, "status"), _MAX_STATUS)
        return {"route": route, "task_id": shown_id,
                "status": status if status is not None else "unknown_status",
                **provider_verdict(record)}

    def detail(self, task_id: Any) -> dict[str, Any]:
        return self._view(task_id, "detail")

    def detail_legacy_alias(self, task_id: Any) -> dict[str, Any]:
        return self._view(task_id, "detail_legacy_alias")

    def poll(self, task_id: Any) -> dict[str, Any]:
        return self._view(task_id, "poll")

    def terminal_delivery(self, task_id: Any) -> dict[str, Any]:
        payload = self._view(task_id, "terminal_delivery")
        self.webhook_sink.append(dict(payload))
        return payload

    def all_routes(self, task_id: Any) -> dict[str, dict[str, Any]]:
        return {
            "detail": self.detail(task_id),
            "detail_legacy_alias": self.detail_legacy_alias(task_id),
            "poll": self.poll(task_id),
            "terminal_delivery": self.terminal_delivery(task_id),
        }
