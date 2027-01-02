"""Independent local client event loops without stranding a job (UTP-142).

Identity disposition: job_id/client names must be bounded,
combining-free-of-standalone-marks, credential-free strings;
invalid identities are never echoed or persisted. Case, separator,
accent and homoglyph shadows of a job_id canonicalise to one job
(replay, never a second execution). Receipts always carry the
client's current name after a rename. Result values are screened
and bounded before retention: credential-shaped or oversized
strings/containers are refused typed, never retained verbatim.
"""
from __future__ import annotations
import copy
import builtins
import re
import unicodedata
import urllib.parse

MAX_RETAINED_JOBS = 1024
MAX_RESULT_STRING = 4096
MAX_RESULT_ITEMS = 1000
MAX_RESULT_NODES = 10000
MAX_RESULT_DEPTH = 20

_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "ꜱ": "s", "ᴇ": "e", "ᴄ": "c", "ʀ": "r", "ᴛ": "t", "ᴀ": "a", "ᴏ": "o", "ᴋ": "k", "ᴘ": "p", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w"})
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "sensitive", "passphrase", "passcode", "seedphrase", "otp", "totp", "mnemonic", "pin", "seed", "session", "sessions", "cookie", "cookies", "jwt", "vault", "vaults", "keystore", "keystores", "mfa", "private", "recovery", "signing", "master", "passkey", "passkeys", "bearer")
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
                   "pineapple", "seedling"):
        scrubbed = scrubbed.replace(benign, "")
    if any(m in scrubbed for m in (
            "session", "cookie", "private", "recovery", "signing",
            "master", "mnemonic", "seedphrase", "passkey", "jwt",
            "vault", "keystore", "auth", "token", "secret",
            "credential", "totp", "password", "passwd",
            "passphrase", "passcode", "key", "otp", "pin", "seed",
            "mfa", "certificate", "login")):
        return True
    return False


def _shadow(value):
    return re.sub(r"[^a-z0-9]+", "", _fold(value).casefold())


def _result_refused(value):
    """True if a result value is credential-shaped or unbounded.

    Only exact builtin containers/strings are walked; other objects
    pass to the deepcopy gate untouched (no hostile __str__/iter).
    """
    stack = [(value, 0)]
    nodes = 0
    while stack:
        item, depth = stack.pop()
        nodes += 1
        if nodes > MAX_RESULT_NODES or depth > MAX_RESULT_DEPTH:
            return True
        if type(item) is str:
            if len(item) > MAX_RESULT_STRING or _credential_shaped(item):
                return True
        elif type(item) in (list, tuple, set, frozenset):
            if len(item) > MAX_RESULT_ITEMS:
                return True
            stack.extend((child, depth + 1) for child in item)
        elif type(item) is dict:
            if len(item) > MAX_RESULT_ITEMS:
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

def _safe_deepcopy(value):
    # Result-copy failure is typed even for BaseException (e.g. a
    # hostile __deepcopy__ raising KeyboardInterrupt with secret
    # text): the execution is recorded once, never re-run on retry
    # as if unrecorded, and no secret text is echoed.
    try:
        return True, copy.deepcopy(value)
    except BaseException:
        return False, None

def _error_label(exc):
    # Allowlist: only builtin exception class names are echoed;
    # custom/secret-shaped class names become a generic label.
    cls = type(exc)
    if cls.__module__ == "builtins" and getattr(builtins, cls.__name__, None) is cls:
        return cls.__name__
    return "work_failed"

class LoopClient:
    """Private state is name-mangled (private by convention, not a
    security boundary against code with attribute access) and
    receipts carry an internal integrity token; forged plain
    _jobs/_closed attributes are ignored. Retained receipts are
    bounded to MAX_RETAINED_JOBS, oldest evicted first; replay of
    an evicted job re-executes."""

    def __init__(self, name: str):
        cleaned = _clean(name)
        if cleaned is None:
            raise ValueError("client name must be non-blank, bounded, utf-8")
        self._name = cleaned
        self.__closed = False
        self.__jobs = {}
        self.__executions = {}
        self.__in_flight = set()
        self.__token = object()

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        cleaned = _clean(value)
        if cleaned is None:
            raise ValueError("client name must be non-blank, bounded, utf-8")
        self._name = cleaned

    @property
    def closed(self):
        return self.__closed

    def __valid_receipts(self):
        return {k: v[1] for k, v in self.__jobs.items()
                if isinstance(v, tuple) and len(v) == 2
                and v[0] is self.__token and isinstance(v[1], dict)}

    @property
    def jobs(self):
        receipts = self.__valid_receipts()
        ok, copied = _safe_deepcopy(receipts)
        if ok:
            # Receipts carry the client's current name after rename,
            # keyed by the original job_id, not its shadow.
            return {v.get("job_id"): {**v, "client": self._name}
                    for v in copied.values()}
        return {v.get("job_id"): {"status": v.get("status"),
                    "job_id": v.get("job_id"),
                    "client": self._name, "executions": v.get("executions", 0)}
                for v in receipts.values()}

    def close(self):
        self.__closed = True

    def _receipt(self, status, job_id, executions, **extra):
        result = {"status": status, "job_id": job_id, "client": self._name,
                  "executions": executions}
        result.update(extra)
        return result

    def __store(self, key, receipt):
        self.__jobs[key] = (self.__token, receipt)
        while len(self.__jobs) > MAX_RETAINED_JOBS:
            oldest = next(iter(self.__jobs))
            del self.__jobs[oldest]
            self.__executions.pop(oldest, None)

    def run(self, job_id: str, work) -> dict:
        cleaned = _clean(job_id)
        if cleaned is None or not callable(work):
            return self._receipt("failed", None, 0, error="invalid_job")
        job_id = cleaned
        key = _shadow(job_id)
        if key in self.__in_flight:
            return self._receipt(
                "failed", job_id, self.__executions.get(key, 0),
                error="reentrant_job")
        cached = self.__valid_receipts().get(key)
        if cached is not None:
            if cached["status"] == "completed":
                # Replay is by job_id, not callable identity.
                ok, copied = _safe_deepcopy(cached)
                if ok:
                    copied["client"] = self._name
                    return copied
                return self._receipt(
                    "failed", job_id, self.__executions.get(key, 0),
                    error="result_copy_failed")
            if cached["status"] == "unavailable" and self.__closed:
                ok, copied = _safe_deepcopy(cached)
                if ok:
                    copied["client"] = self._name
                return copied if ok else self._receipt(
                    "unavailable", job_id,
                    self.__executions.get(key, 0), reason="loop_closed")
            # failed/unavailable retry re-executes, replacement callable ok
        if self.__closed:
            result = self._receipt(
                "unavailable", job_id, self.__executions.get(key, 0),
                reason="loop_closed")
            self.__store(key, dict(result))
            return dict(result)
        self.__in_flight.add(key)
        self.__executions[key] = self.__executions.get(key, 0) + 1
        executions = self.__executions[key]
        try:
            value = work()
        except Exception as exc:
            # BaseException from work() propagates; never swallowed.
            result = self._receipt("failed", job_id, executions,
                                   error=_error_label(exc))
            self.__store(key, dict(result))
            return dict(result)
        finally:
            self.__in_flight.discard(key)
        if self.__closed:
            result = self._receipt("unavailable", job_id, executions,
                                   reason="closed_during_work")
            self.__store(key, dict(result))
            return dict(result)
        if _result_refused(value):
            result = self._receipt("failed", job_id, executions,
                                   error="result_value_refused")
            self.__store(key, dict(result))
            return dict(result)
        ok_stored, stored_value = _safe_deepcopy(value)
        ok_returned, returned_value = _safe_deepcopy(value) if ok_stored \
            else (False, None)
        if not (ok_stored and ok_returned):
            result = self._receipt("failed", job_id, executions,
                                   error="result_copy_failed")
            self.__store(key, dict(result))
            return dict(result)
        self.__store(key, self._receipt(
            "completed", job_id, executions, value=stored_value))
        return self._receipt("completed", job_id, executions,
                             value=returned_value)
