"""UTP-143: short-lived local data write failure, no false freshness.

A failed request does not mark the item current or delivered, and a
failed rewrite marks any prior record stale (current/delivered
False via get). The clock is validated before any external write,
so an invalid clock never duplicates an external write on retry;
the record carries the successful attempt's timestamp. A
successful retry preserves exactly one record. Persistent failure
is typed with bounded retries, never a fake success.

Identity disposition: item_id must be a bounded, credential-free
string; credential-shaped ids/payload keys/payload values are
refused whole, never echoed or persisted, and transient reasons
are never echoed verbatim. Case, separator, accent and homoglyph
shadows of an item_id canonicalise to one record. Hostile
strip/deepcopy/__str__ inputs are typed refusals. Bounds:
max_retries <= 10, records <= 1024, item_id <= 128 chars, payload
bounded in nodes/items/depth/string length, timestamps finite,
non-negative and plausible.
"""

from __future__ import annotations

import builtins
import copy
import math
import re
import unicodedata
import urllib.parse
from typing import Any, Callable

MAX_RETRIES = 10
MAX_RECORDS = 1024
MAX_ITEM_ID = 128
MAX_TIMESTAMP = 4102444800.0
MAX_PAYLOAD_STRING = 4096
MAX_PAYLOAD_ITEMS = 1000
MAX_PAYLOAD_NODES = 10000
MAX_PAYLOAD_DEPTH = 20


_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "ꜱ": "s", "ᴇ": "e", "ᴄ": "c", "ʀ": "r", "ᴛ": "t", "ᴀ": "a", "ᴏ": "o", "ᴋ": "k", "ᴘ": "p", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w"})
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "sensitive", "passphrase", "passcode", "seedphrase", "otp", "totp", "mnemonic", "pin", "seed", "session", "sessions", "cookie", "cookies", "jwt", "vault", "vaults", "keystore", "keystores", "mfa", "private", "recovery", "signing", "master", "passkey", "passkeys", "bearer", "certificate", "certificates", "login", "logins")
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password", "passwd", "accesstoken", "authtoken", "bearer", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza")


def _fold(value):
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(32):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    return unicodedata.normalize("NFKC", decoded).translate(_CONFUSABLES)


def _credential_shaped(value):
    decoded = _fold(value)
    if re.search(r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)", decoded, re.IGNORECASE):
        return True
    if re.search(r"[^\s/@:]+:[^\s/@]+@", decoded):
        return True
    if re.search(r"(?<![0-9])[a-z0-9._%+-]+:(?![0-9](?:[^0-9]|$))[^\s:]+", decoded.casefold()):
        return True
    decoded = decoded.translate(str.maketrans(
        {"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t",
         "8": "b", "@": "a", "$": "s"}))
    segments = [s for s in re.split(r"[^a-z0-9]+", decoded.casefold()) if s]
    if any(s in _WORDS or s in ("sk", "ghp", "gho", "ghu", "ghs", "ghr", "2fa")
           for s in segments):
        return True
    skeleton = "".join(segments)
    if any(m in skeleton for m in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    if any(re.match(rf"{w}(\d|$)", skeleton) for w in _WORDS):
        return True
    scrubbed = skeleton
    for benign in ("secretary", "tokenizer", "monkey", "donkey", "turkey",
                   "hockey", "keyboard", "author", "mastermind",
                   "passport", "task", "risk", "shipping", "opinion",
                   "pineapple", "seedling", "seedlings"):
        scrubbed = scrubbed.replace(benign, "")
    if any(m in scrubbed for m in (
            "session", "cookie", "private", "recovery", "signing",
            "master", "mnemonic", "seedphrase", "passkey", "jwt",
            "vault", "keystore", "auth", "token", "secret",
            "credential", "totp", "password", "passwd",
            "passphrase", "passcode", "key", "certificate",
            "login", "otp", "pin", "seed", "mfa")):
        return True
    return False


def _shadow(value):
    return re.sub(r"[^a-z0-9]+", "", _fold(value).casefold())


def _payload_refused(value):
    """True if a result value is credential-shaped or unbounded.

    Only exact builtin containers/strings are walked; other objects
    pass to the deepcopy gate untouched (no hostile __str__/iter).
    """
    stack = [(value, 0)]
    nodes = 0
    while stack:
        item, depth = stack.pop()
        nodes += 1
        if nodes > MAX_PAYLOAD_NODES or depth > MAX_PAYLOAD_DEPTH:
            return True
        if type(item) is str:
            if len(item) > MAX_PAYLOAD_STRING or _credential_shaped(item):
                return True
        elif type(item) in (list, tuple, set, frozenset):
            if len(item) > MAX_PAYLOAD_ITEMS:
                return True
            stack.extend((child, depth + 1) for child in item)
        elif type(item) is dict:
            if len(item) > MAX_PAYLOAD_ITEMS:
                return True
            for k, v in item.items():
                stack.append((k, depth + 1))
                stack.append((v, depth + 1))
    return False

def _clean(value, limit=512):
    if type(value) is not str:
        return None
    v = value.strip()
    if not v or len(v) > limit:
        return None
    if any(unicodedata.category(c).startswith("C") for c in v):
        return None
    if not any(unicodedata.category(c).startswith(("L", "N")) for c in v):
        return None
    if _credential_shaped(v):
        return None
    try:
        v.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return v

def _error_label(exc):
    # Allowlist: only builtin exception class names are echoed;
    # custom/secret-shaped class names become a generic label.
    cls = type(exc)
    if cls.__module__ == "builtins" and getattr(builtins, cls.__name__, None) is cls:
        return cls.__name__
    return "work_failed"


class TransientWriteError(Exception):
    pass


def _valid_timestamp(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        ts = float(value)
    except (OverflowError, ValueError):
        return False
    return math.isfinite(ts) and 0 <= ts <= MAX_TIMESTAMP


class LocalWriteStore:
    def __init__(self, *, max_retries: int = 3) -> None:
        if isinstance(max_retries, bool) or not isinstance(max_retries, int) \
                or not 1 <= max_retries <= MAX_RETRIES:
            raise ValueError("max_retries must be a bounded positive int")
        self.max_retries = max_retries
        self._records: dict[str, dict[str, Any]] = {}

    def _fail(self, error_type, item_id, attempts, reason, key=None):
        if key is not None and key in self._records:
            stale = self._records[key]
            stale["current"] = False
            stale["delivered"] = False
        return {"status": "failed", "error_type": error_type,
                "item_id": item_id, "current": False,
                "delivered": False, "attempts": attempts,
                "reason": reason}

    def write(self, item_id, payload, *, writer, clock):
        cleaned = _clean(item_id, MAX_ITEM_ID)
        if cleaned is None:
            return self._fail("invalid_item_id", None, 0,
                              "item_id must be bounded and credential-free")
        key = _shadow(cleaned)
        if _payload_refused(payload):
            return self._fail("invalid_payload", cleaned, 0,
                              "payload must be bounded and credential-free",
                              key)
        try:
            safe_payload = copy.deepcopy(payload)
        except Exception:
            return self._fail("invalid_payload", cleaned, 0,
                              "payload could not be copied", key)
        if key not in self._records and len(self._records) >= MAX_RECORDS:
            return self._fail("capacity_exceeded", cleaned, 0,
                              "record capacity exceeded")
        # Clock validated before any external write: an invalid
        # clock can never leave a delivered-but-unrecorded write
        # that a retry would duplicate.
        try:
            pre_timestamp = clock()
        except Exception:
            pre_timestamp = None
        if not _valid_timestamp(pre_timestamp):
            return self._fail("invalid_clock", cleaned, 0,
                              "clock must be finite, non-negative, plausible",
                              key)
        attempts = 0
        while attempts < self.max_retries:
            attempts += 1
            try:
                writer(cleaned, copy.deepcopy(safe_payload))
            except TransientWriteError:
                continue
            except Exception as exc:
                return self._fail("non_transient_write_failure", cleaned,
                                  attempts, _error_label(exc), key)
            try:
                timestamp = clock()
            except Exception:
                timestamp = None
            if not _valid_timestamp(timestamp):
                timestamp = pre_timestamp
            record = {"item_id": cleaned,
                      "payload": copy.deepcopy(safe_payload),
                      "timestamp": timestamp, "current": True,
                      "delivered": True, "attempts": attempts}
            self._records[key] = copy.deepcopy(record)
            return {"status": "written", **copy.deepcopy(record)}
        return self._fail("persistent_write_failure", cleaned, attempts,
                          "transient_write_failure", key)

    def get(self, item_id):
        cleaned = _clean(item_id, MAX_ITEM_ID)
        if cleaned is None:
            return None
        record = self._records.get(_shadow(cleaned))
        return copy.deepcopy(record) if record else None

    def count(self) -> int:
        return len(self._records)
