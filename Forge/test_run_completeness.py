"""UTP-085: missing or timed-out test runs are visibly incomplete.

Only an actually executed, nonempty, fully passing suite may report PASS
(and certify). Empty collection is INCOMPLETE, a timed-out run is a typed
TIMEOUT, and a zero-test exit code or a partially ignored suite can never
certify a task. Counts are recorded exactly as observed; hostile or
malformed counts fail closed as INCOMPLETE instead of crashing or passing.
"""

from __future__ import annotations

import re
import unicodedata
from urllib.parse import unquote

_MAX_COUNT = 10**9
_MAX_REASON = 200
_MAX_SUITES = 100
_MAX_SUITE_NAME = 128

_CRED_ROOTS = {
    "secret", "token", "password", "passwd", "pwd", "credential",
    "credentials", "auth", "apikey", "key", "bearer", "jwt",
    "session", "cookie", "private", "recovery", "signing", "master",
    "mnemonic", "seedphrase", "passphrase", "passcode", "otp", "pin",
    "vault", "login",
}
_CRED_SUFFIXES = (
    "value", "code", "id", "key", "token", "secret", "hash", "s",
)
_CRED_PREFIXES = ("the", "my", "your", "our")
_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s",
                       "7": "t", "@": "a", "$": "s", "!": "i"})
_HOMOGLYPH = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0455": "s", "\u04bb": "h", "\u03b1": "a", "\u03bf": "o",
    "\u03b5": "e", "\u03b9": "i", "\u03ba": "k", "\u03bd": "v",
    "\u03c1": "p", "\u03c4": "t", "\u03c7": "x",
})


def _screen_text(value: str) -> str:
    text = value
    for _ in range(3):
        decoded = unquote(text)
        if decoded == text:
            break
        text = decoded
    text = unicodedata.normalize("NFKC", text)
    return text.translate(_HOMOGLYPH).casefold()


def _token_is_credential(token: str) -> bool:
    token = token.translate(_LEET)
    if token in _CRED_ROOTS:
        return True
    for prefix in _CRED_PREFIXES:
        if token.startswith(prefix) and token[len(prefix):] in _CRED_ROOTS:
            return True
    for root in _CRED_ROOTS:
        if token.startswith(root) and token[len(root):] in _CRED_SUFFIXES:
            return True
        if token.endswith(root) and token[:-len(root)] in _CRED_ROOTS:
            return True
    return False


def _is_credential_shaped(value) -> bool:
    if type(value) is not str:
        return True
    text = _screen_text(value)
    if re.search(r"[^\s/:@]+:[^\s/@]+@", text):
        return True
    if re.search(r"[a-z][a-z0-9_-]*:[a-z0-9][^\s]*", text):
        return True
    tokens = re.findall(r"[a-z0-9@$!]+", text)
    if any(_token_is_credential(t) for t in tokens):
        return True
    joined = "".join(tokens)
    return _token_is_credential(joined) if len(tokens) > 1 else False


def _clean_reason(value):
    if type(value) is not str or not value.strip():
        return "runner_timeout"
    if len(value) > _MAX_REASON or _is_credential_shaped(value):
        return "runner_timeout"
    return value


def _safe_count(value):
    return value if _exact_int(value) and 0 <= value <= _MAX_COUNT else None


def _exact_int(value) -> bool:
    return type(value) is int


def assess_test_run(
    *,
    discovered,
    executed,
    passed,
    failed=0,
    skipped=0,
    exit_code=0,
    timed_out=False,
    timeout_reason=None,
    expected_suites=None,
    reported_suites=None,
) -> dict:
    counts = {
        "discovered": _safe_count(discovered),
        "executed": _safe_count(executed),
        "passed": _safe_count(passed),
        "failed": _safe_count(failed),
        "skipped": _safe_count(skipped),
    }
    result = {
        "status": "INCOMPLETE",
        "certifies": False,
        "reason": "invalid_counts",
        "counts": counts,
        "exit_code": exit_code if _exact_int(exit_code) and abs(exit_code) <= _MAX_COUNT else None,
        "timeout_reason": None,
    }
    if not all(_exact_int(v) and 0 <= v <= _MAX_COUNT for v in (discovered, executed, passed, failed, skipped)):
        return result
    if not _exact_int(exit_code) or type(timed_out) is not bool:
        return result
    if executed > discovered or passed > executed or failed > executed:
        result["reason"] = "inconsistent_counts"
        return result
    if passed + failed + skipped > executed:
        result["reason"] = "inconsistent_counts"
        return result
    for suites in (expected_suites, reported_suites):
        if suites is not None and not (
            type(suites) in (list, tuple)
            and len(suites) <= _MAX_SUITES
            and all(
                type(s) is str and s.strip() and len(s) <= _MAX_SUITE_NAME
                and not _is_credential_shaped(s)
                for s in suites
            )
        ):
            result["reason"] = "invalid_suites"
            return result
    if (expected_suites is None) != (reported_suites is None) or (
        expected_suites is not None
        and (not expected_suites or not reported_suites)
    ):
        result["reason"] = "suite_lists_incomplete"
        return result

    if timed_out:
        result.update(
            status="TIMEOUT",
            reason="runner_timeout",
            timeout_reason=_clean_reason(timeout_reason),
        )
        return result
    if discovered == 0:
        result["reason"] = "empty_collection"
        return result
    if executed == 0:
        result["reason"] = "no_tests_executed"
        return result
    if expected_suites is not None and reported_suites is not None:
        missing = sorted(set(expected_suites) - set(reported_suites))
        if missing:
            result["reason"] = "suite_ignored"
            result["missing_suites"] = missing
            return result
    if executed < discovered:
        result["reason"] = "partial_execution"
        return result
    if skipped:
        result["reason"] = "skipped_tests"
        return result
    if failed or passed < executed:
        result.update(status="FAIL", reason="test_failures")
        return result
    if exit_code != 0:
        result.update(status="FAIL", reason="nonzero_exit_code")
        return result
    result.update(status="PASS", certifies=True, reason="all_executed_passed")
    return result
