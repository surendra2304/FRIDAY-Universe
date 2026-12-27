"""Research freshness from persisted receipts only (UTP-070).

Gap this closes: freshness metadata could be read as "recent" from an
attempted write or a health signal, with no persisted writer/consumer
receipt tying the public timestamp to the stored current item.

Here freshness is derived only from successful persistence: a failed
write attempt records ``last_attempted_processing_at`` separately and
never advances ``last_successfully_persisted_at`` or the delivered
timestamp. Source observation time, authoring revision and consumer
correlation read back from the one stored record. Isolated/synthetic
only; no production writer is inferred and no service state changes.
"""

from __future__ import annotations

import re
import unicodedata
import weakref
from datetime import datetime, timezone


_BENIGN_LABEL_RE = re.compile(r"(?:secretary(?:[-_ ]?\d+)?|(?:token|password|api[-_ ]?key|secret|credential)[-_ ]?\d+)")

def _benign_label(value: object) -> bool:
    return type(value) is str and _BENIGN_LABEL_RE.fullmatch(value.lower()) is not None

def _inline_credential(value: str) -> bool:
    if _benign_label(value):
        return False
    return re.search(r"(sk_live_|eyj|secret|token|password|api[ _./\\-]?key|s[ ._/\\-]e[ ._/\\-]c[ ._/\\-]r[ ._/\\-]e[ ._/\\-]t|a[ ._/\\-]p[ ._/\\-]i[ ._/\\-]k[ ._/\\-]e[ ._/\\-]y|pass[ ._/\\-]word|tok[ ._/\\-]en)", unicodedata.normalize("NFKC", value), re.I) is not None

def _credential_shaped(value: str) -> bool:
    import urllib.parse
    text = value
    for _ in range(16):
        decoded = urllib.parse.unquote(text)
        if decoded == text:
            break
        text = decoded
    if _benign_label(value):
        return False
    if _screen_shaped(value):
        return True
    skeleton = re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKC", text).lower())
    if any(marker in skeleton for marker in ("sklive", "sktest", "ghp", "gho", "ghu", "ghs", "ghr", "githubpat", "apikey", "password", "passwd", "accesstoken", "authtoken", "bearer", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "redacted")):
        return True
    if re.search(r"(?i)(?<![a-z0-9])sk-[a-z0-9_-]{4,}", text):
        return True
    if any(marker in skeleton for marker in ("secret", "token", "credential")) and skeleton not in ("secretary",) and not skeleton.startswith("secretary"):
        return True
    if skeleton in ("token", "key", "auth", "pwd") or re.fullmatch(r"(?:key|auth|pwd)\d+", skeleton):
        return True
    if not any(unicodedata.category(ch).startswith(("L", "N")) for ch in value):
        return True
    return False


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





_STATE: "weakref.WeakKeyDictionary" = weakref.WeakKeyDictionary()


class FreshnessStore:
    """Isolated writer/store/consumer with persisted receipts.

    State lives in a WeakKeyDictionary keyed by instance identity, so
    private-state forging by attribute assignment cannot fabricate a
    persisted record (assignment to the private names raises).
    """

    __slots__ = ("__weakref__",)

    def __init__(self) -> None:
        _STATE[self] = {"current": None, "persisted": None,
                        "delivered": None, "attempted": None}

    def _st(self) -> dict:
        try:
            return _STATE[self]
        except KeyError:
            raise ValueError("state invalid") from None

    @property
    def _current(self):
        cur = self._st()["current"]
        return dict(cur) if cur else None

    @property
    def _last_persisted_at(self):
        return self._st()["persisted"]

    @property
    def _last_delivered_at(self):
        return self._st()["delivered"]

    @property
    def _last_attempted_at(self):
        return self._st()["attempted"]

    @staticmethod
    def _parse_ts(value: str) -> datetime:
        if type(value) is not str or value != value.strip() or len(value) > 64:
            raise ValueError("state invalid")
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError("timestamp must be ISO")
        if parsed.tzinfo is None:
            raise ValueError("timestamp must be timezone-aware")
        if parsed > datetime(2027,1,1,tzinfo=timezone.utc) or parsed < datetime(2020,1,1,tzinfo=timezone.utc):
            raise ValueError("timestamp implausibly in future")
        return parsed

    def write(self, *, source: str, observed_at: str, revision: str,
              attempted_at: str, fail: bool = False) -> dict:
        """Attempt a write; only success advances persisted freshness."""
        st = self._st()
        if type(fail) is not bool:
            raise ValueError("fail must be bool")
        for idx, v in enumerate((source,observed_at,revision,attempted_at)):
            if type(v) is not str or not v.strip() or (idx in (0, 2) and (v != v.lower() or unicodedata.normalize("NFKC", v) != v or not v.isascii())) or len(v) > 256 or (":" in v and idx in (0, 2)):
                raise ValueError("fields invalid")
            if any(unicodedata.category(ch).startswith("C") for ch in v):
                raise ValueError("fields invalid")
            try:
                v.encode("utf-8")
            except UnicodeEncodeError:
                raise ValueError("fields must not contain lone surrogates")
        if any(_inline_credential(v) for v in (source, revision)):
            raise ValueError("fields invalid")
        if any(_credential_shaped(v) for v in (source, revision)):
            raise ValueError("fields invalid")
        if any(v != v.strip() for v in (source,observed_at,revision,attempted_at)):
            raise ValueError("write fields must be exact")
        observed_dt = self._parse_ts(observed_at)
        attempted_dt = self._parse_ts(attempted_at)
        if attempted_dt < observed_dt:
            raise ValueError("attempted_at before observed_at")
        if st["persisted"] is not None and attempted_dt < self._parse_ts(st["persisted"]):
            raise ValueError("stale write would regress persisted freshness")
        if st["attempted"] is not None and attempted_dt < self._parse_ts(st["attempted"]):
            raise ValueError("attempted_at would regress")
        if st["delivered"] is not None and attempted_dt < self._parse_ts(st["delivered"]):
            raise ValueError("attempted_at before delivered_at")
        if st["current"] is not None and observed_dt < self._parse_ts(st["current"]["source_observed_at"]):
            raise ValueError("stale write would regress observed freshness")
        if st["current"] is not None and observed_dt == self._parse_ts(st["current"]["source_observed_at"]) and (
                source != st["current"]["source"] or revision != st["current"]["authoring_revision"]):
            raise ValueError("equal observation conflict")
        st["attempted"] = attempted_at
        if fail is True:
            return {
                "status": "write_failed",
                "source": source,
                "source_observed_at": observed_at,
                "authoring_revision": revision,
                "last_attempted_processing_at": attempted_at,
                "last_successfully_persisted_at": st["persisted"],
                "last_delivered_at": st["delivered"],
            }
        st["current"] = {
            "source": source,
            "source_observed_at": observed_at,
            "authoring_revision": revision,
        }
        st["persisted"] = attempted_at
        return {
            "status": "persisted",
            **st["current"],
            "last_attempted_processing_at": attempted_at,
            "last_successfully_persisted_at": st["persisted"],
            "last_delivered_at": st["delivered"],
        }

    def consume(self, *, consumer: str, delivered_at: str) -> dict:
        """Consumer readback correlated to the stored current item."""
        st = self._st()
        if type(consumer) is not str or not consumer.strip() or len(delivered_at) > 64 if type(delivered_at) is str else False: raise ValueError("consumer fields invalid")
        if type(consumer) is not str or not consumer.strip() or len(consumer) > 256 or ":" in consumer or type(delivered_at) is not str or not delivered_at.strip():
            raise ValueError("consumer fields invalid")
        try:
            consumer.encode("utf-8")
        except UnicodeEncodeError:
            raise ValueError("consumer invalid") from None
        if _credential_shaped(consumer) or _inline_credential(consumer) or any(unicodedata.category(ch).startswith("C") for ch in consumer):
            raise ValueError("consumer invalid")
        if consumer != consumer.strip() or consumer != consumer.lower() or delivered_at != delivered_at.strip():
            raise ValueError("consume fields must be exact")
        delivered_dt = self._parse_ts(delivered_at)
        if st["persisted"] is not None and delivered_dt < self._parse_ts(st["persisted"]):
            raise ValueError("delivered_at before persisted_at")
        if st["delivered"] is not None and delivered_dt < self._parse_ts(st["delivered"]):
            raise ValueError("delivered_at would regress")
        if st["attempted"] is not None and delivered_dt < self._parse_ts(st["attempted"]):
            raise ValueError("delivered_at before attempted_at")
        if st["current"] is None:
            st["delivered"] = delivered_at
            return {
                "status": "missing_evidence",
                "consumer": consumer,
                "record": None,
                "last_successfully_persisted_at": None,
                "last_delivered_at": st["delivered"],
                "last_attempted_processing_at": st["attempted"],
            }
        st["delivered"] = delivered_at
        return {
            "status": "delivered",
            "consumer": consumer,
            "record": dict(st["current"]),
            "consumer_correlation": (
                f"{consumer}:{st['current']['source']}:"
                f"{st['current']['authoring_revision']}"
            ),
            "source_observed_at": st["current"]["source_observed_at"],
            "last_successfully_persisted_at": st["persisted"],
            "last_delivered_at": st["delivered"],
            "last_attempted_processing_at": st["attempted"],
        }

    def freshness(self) -> dict:
        """Public freshness metadata, observation vs attempt separate."""
        st = self._st()
        if st["current"] is not None:
            if type(st["current"]) is not dict or set(st["current"]) != {"source","source_observed_at","authoring_revision"} or st["persisted"] is None:
                raise ValueError("state invalid")
            for v in (st["current"]["source"], st["current"]["authoring_revision"]):
                if type(v) is not str or v != v.strip() or v != v.lower() or not v or len(v) > 256 or ":" in v or _inline_credential(v) or any(unicodedata.category(ch).startswith("C") for ch in v):
                    raise ValueError("state invalid")
            observed_dt = self._parse_ts(st["current"]["source_observed_at"])
            persisted_dt = self._parse_ts(st["persisted"])
            if persisted_dt < observed_dt:
                raise ValueError("state invalid")
            if st["delivered"] is not None:
                if self._parse_ts(st["delivered"]) < persisted_dt:
                    raise ValueError("state invalid")
            if st["attempted"] is not None:
                if self._parse_ts(st["attempted"]) < persisted_dt:
                    raise ValueError("state invalid")
        else:
            _dts = {}
            for _k, v in (("p", st["persisted"]), ("d", st["delivered"]), ("a", st["attempted"])):
                if v is not None:
                    _dts[_k] = self._parse_ts(v)
            if "d" in _dts and "a" in _dts and _dts["d"] < _dts["a"]:
                raise ValueError("state invalid")
            if "p" in _dts and "d" in _dts and _dts["d"] < _dts["p"]:
                raise ValueError("state invalid")
            if "p" in _dts and "a" in _dts and _dts["a"] < _dts["p"]:
                raise ValueError("state invalid")
        return {
            "source": st["current"]["source"] if st["current"] else None,
            "authoring_revision": (
                st["current"]["authoring_revision"] if st["current"] else None),
            "record": dict(st["current"]) if st["current"] else None,
            "source_observed_at": (
                st["current"]["source_observed_at"] if st["current"] else None
            ),
            "last_successfully_persisted_at": st["persisted"],
            "last_delivered_at": st["delivered"],
            "last_attempted_processing_at": st["attempted"],
        }
