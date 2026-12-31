"""UTP-073: stop waiting for a hung checker without marking passed.

A checker runs under a typed deadline.  A passing control returns an
executed receipt; a hung checker returns a typed timeout receipt
(stage, elapsed, deadline, cleanup, passed=False) and is never counted
as executed evidence.  Receipts are HMAC-bound over every field except
the binding itself, so mutating result/cleanup/deadline/elapsed (or
adding a field) breaks verification in :func:`battery_verdict`.
"""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import math
import re
import secrets
import time
import unicodedata

_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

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





_MAX_STAGE = 512
_MAX_RESULT_JSON = 8192
_MAX_DEPTH = 10
_MAX_ITEMS = 1000
_MAX_BATTERY = 1000

# Credential-shaped markers.  Screened on NFKC-normalized lowercase text
# for both the stage name and the checker result, so values such as
# ghp_.../bearer-... stages or sk-... result notes are refused/redacted
# and never echoed verbatim.
_CREDENTIAL_MARKERS = (
    "sk_live_", "sk_test_", "sk-", "ghp_", "gho_", "ghu_", "ghs_",
    "ghr_", "github_pat_", "bearer-", "bearer ", "eyj", "akia",
    "xoxb-", "xoxp-", "xoxa-", "xoxr-", "xoxs-", "-----begin",
    "private key", "aws_secret", "client_secret",
)
_CREDENTIAL_WORDS = re.compile(
    r"(secret|token|password|passwd|api[_-]?key|access[_-]?key|auth[_-]?key)",
    re.I,
)

_TOKEN = secrets.token_hex(32)


def _has_credential_shape(text):
    return _screen_shaped(text)



def _clean_stage(stage):
    if type(stage) is not str:
        return None
    if stage != stage.strip() or stage != stage.lower():
        return None
    cleaned = unicodedata.normalize("NFKC", stage).strip()
    if not cleaned or len(cleaned) > _MAX_STAGE or not cleaned.isascii():
        return None
    if _has_credential_shape(cleaned):
        return None
    if any(unicodedata.category(ch).startswith("C") for ch in cleaned):
        return None
    try:
        cleaned.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return re.sub(r"[-_.]+", "-", cleaned.casefold())


def _strict_safe(value, depth=0, budget=None):
    """Return (safe_copy, ok).  Only exact JSON types survive: dict with
    exact str keys, list, str, int (bounded), finite float, bool, None.
    NaN/inf, surrogates, control characters, hostile subclasses and
    oversized/deep containers are not ok."""
    if budget is None:
        budget = [_MAX_ITEMS]
    if depth > _MAX_DEPTH:
        return None, False
    budget[0] -= 1
    if budget[0] < 0:
        return None, False
    if value is None or type(value) is bool:
        return value, True
    if type(value) is int:
        if abs(value) > 10 ** 18:
            return None, False
        return value, True
    if type(value) is float:
        if not math.isfinite(value):
            return None, False
        return value, True
    if type(value) is str:
        if len(value) > _MAX_RESULT_JSON:
            return None, False
        for ch in value:
            if ch in "\n\r\t":
                continue
            if unicodedata.category(ch).startswith("C"):
                return None, False
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            return None, False
        return value, True
    if type(value) is list:
        out = []
        for item in value:
            safe, ok = _strict_safe(item, depth + 1, budget)
            if not ok:
                return None, False
            out.append(safe)
        return out, True
    if type(value) is dict:
        out = {}
        for key, item in value.items():
            if type(key) is not str:
                return None, False
            safe_key, ok = _strict_safe(key, depth + 1, budget)
            if not ok:
                return None, False
            safe, ok = _strict_safe(item, depth + 1, budget)
            if not ok:
                return None, False
            out[safe_key] = safe
        return out, True
    return None, False


def _json_safe(value):
    """Return (safe_value, strict_ok).  Credential-shaped but otherwise
    strict-safe results are redacted with strict_ok=True (the checker
    still executed); non-strict results are redacted with
    strict_ok=False so the receipt is never marked passed."""
    safe, ok = _strict_safe(value)
    if not ok:
        return {"redacted": True}, False
    try:
        text = json.dumps(safe, sort_keys=True, allow_nan=False,
                          ensure_ascii=False)
    except (TypeError, ValueError):
        return {"redacted": True}, False
    if len(text) > _MAX_RESULT_JSON:
        return {"redacted": True}, False
    if _has_credential_shape(text):
        return {"redacted": True}, True
    return safe, True


def _binding_for(receipt):
    payload = {k: v for k, v in receipt.items() if k != "binding"}
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                      allow_nan=False, ensure_ascii=False)
    return hmac.new(_TOKEN.encode(), text.encode("utf-8"),
                    hashlib.sha256).hexdigest()


def _bind(receipt):
    receipt["binding"] = _binding_for(receipt)
    return receipt


async def run_checker_with_deadline(checker, *, stage, deadline_seconds):
    stage_clean = _clean_stage(stage)
    deadline_ok = (type(deadline_seconds) is float
                   and math.isfinite(deadline_seconds)
                   and 0 < deadline_seconds <= 3600)
    if stage_clean is None or not deadline_ok or not callable(checker):
        return _bind({
            "status": "invalid", "passed": False, "executed": False,
            "stage": stage_clean,
            "deadline_seconds": deadline_seconds if deadline_ok else None,
            "elapsed_seconds": 0.0, "cleanup": "not_required",
        })
    stage = stage_clean
    started = time.perf_counter()

    def receipt(status, passed, executed, cleanup, **extra):
        out = {"status": status, "passed": passed, "executed": executed,
               "stage": stage, "deadline_seconds": deadline_seconds,
               "elapsed_seconds": time.perf_counter() - started,
               "cleanup": cleanup}
        out.update(extra)
        return _bind(out)

    try:
        awaitable = checker()
    except BaseException as exc:
        return receipt("error", False, False, "not_required",
                       error=type(exc).__name__
                       if type(exc).__module__ == "builtins"
                       else "checker_failed")
    if not asyncio.iscoroutine(awaitable):
        return receipt("invalid", False, False, "not_required")
    async def _guarded():
        try:
            return await awaitable
        except asyncio.CancelledError:
            raise
        except BaseException as exc:
            return ("__checker_base_exception__", type(exc).__name__
                    if type(exc).__module__ == "builtins"
                    else "checker_failed")
    task = asyncio.ensure_future(_guarded())
    try:
        done, _ = await asyncio.wait({task}, timeout=float(deadline_seconds))
    except asyncio.CancelledError:
        # Outer cancellation must not orphan the checker: cancel it and
        # give it a bounded grace to unwind before propagating.
        task.cancel()
        grace = min(0.1, float(deadline_seconds))
        await asyncio.wait({task}, timeout=grace)
        raise
    except BaseException as exc:
        task.cancel()
        return receipt("error", False, False, "not_required",
                       error=type(exc).__name__
                       if type(exc).__module__ == "builtins"
                       else "checker_failed")
    if task not in done:
        task.cancel()
        grace = min(0.1, float(deadline_seconds))
        await asyncio.wait({task}, timeout=grace)
        return receipt("timeout", False, False,
                       "cancelled" if task.done() else "cancel_requested")
    try:
        result = task.result()
    except asyncio.CancelledError:
        return receipt("error", False, False, "not_required",
                       error="CancelledError")
    except BaseException as exc:
        return receipt("error", False, False, "not_required",
                       error=type(exc).__name__
                       if type(exc).__module__ == "builtins"
                       else "checker_failed")
    if type(result) is tuple and len(result) == 2 and result[0] == "__checker_base_exception__":
        return receipt("error", False, False, "not_required", error=result[1])
    if type(result) is dict:
        passed = result.get("passed") is True
        safe, strict_ok = _json_safe(result)
    else:
        passed = result is True
        safe, strict_ok = _json_safe(result)
    if not strict_ok:
        # NaN/inf/surrogate/hostile result: executed, never passed, and
        # the receipt stays strict-JSON-safe.
        return receipt("failed", False, True, "not_required", result=safe)
    return receipt("passed" if passed else "failed", passed, True,
                   "not_required", result=safe)


def battery_verdict(receipts):
    """Exact-list battery: tuples/iterators/hostile containers are not
    receipts evidence.  Only HMAC-bound executed passed/failed rows
    count; replayed rows fail; zero executed is never verified."""
    if type(receipts) is not list or len(receipts) > _MAX_BATTERY:
        rows = [None]
    else:
        rows = list(receipts)
    executed = 0
    failed = 0
    seen = set()
    for row in rows:
        if type(row) is not dict:
            failed += 1
            continue
        row = dict(row)
        status = row.get("status")
        passed = row.get("passed")
        binding = row.get("binding")
        bound = False
        if type(binding) is str and len(binding) == 64:
            try:
                bound = hmac.compare_digest(binding, _binding_for(row))
            except (TypeError, ValueError, UnicodeEncodeError):
                bound = False
        consistent = (bound and row.get("executed") is True and
                      ((status == "passed" and passed is True) or
                       (status == "failed" and passed is False)))
        key = (row.get("stage"), binding)
        if consistent and key in seen:
            failed += 1
        elif consistent:
            seen.add(key)
            executed += 1
            if passed is not True:
                failed += 1
        else:
            failed += 1
    all_passed = executed > 0 and failed == 0
    return {"executed_count": executed, "failed_count": failed,
            "all_passed": all_passed, "verified": all_passed}
