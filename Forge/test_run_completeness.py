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
import urllib.parse

_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("passphrase", "passcode", "secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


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
    leet = decoded.casefold().translate(str.maketrans({"0":"o","1":"i","3":"e","4":"a","5":"s","7":"t","@":"a","$":"s"}))
    if any(w in re.sub(r"[^a-z]+","",leet) for w in ("secret","token","password","passphrase","apikey","credential","accesstoken")):
        return True
    if len(re.sub(r"[^A-Za-z0-9]","",decoded)) >= 40:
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
        "discovered": discovered,
        "executed": executed,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
    }
    result = {
        "status": "INCOMPLETE",
        "certifies": False,
        "reason": "invalid_counts",
        "counts": counts,
        "exit_code": exit_code,
        "timeout_reason": None,
    }
    if not all(_exact_int(v) and v >= 0 for v in counts.values()):
        return result
    if not _exact_int(exit_code) or type(timed_out) is not bool:
        return result
    if executed > discovered or passed > executed or failed > executed:
        result["reason"] = "inconsistent_counts"
        return result
    if passed + failed + skipped > executed:
        result["reason"] = "inconsistent_counts"
        return result
    def _valid_suites(suites):
        if type(suites) not in (list, tuple) or len(suites) > 64:
            return False
        seen=set()
        for s in suites:
            if type(s) is not str or not s or s != s.strip() or len(s) > 128:
                return False
            if any(unicodedata.category(ch) in ("Cs","Cc","Cf") for ch in s):
                return False
            norm=s.casefold()
            if norm in seen or _screen_shaped(s):
                return False
            seen.add(norm)
        return True
    for suites in (expected_suites, reported_suites):
        if suites is not None and not _valid_suites(suites):
            result["reason"] = "invalid_suites"
            return result
    if discovered > 1000000:
        result["reason"] = "invalid_counts"
        return result

    if timed_out:
        result.update(
            status="TIMEOUT",
            reason="runner_timeout",
            timeout_reason=(
                timeout_reason.strip()[:200]
                if type(timeout_reason) is str and timeout_reason.strip() and not _screen_shaped(timeout_reason) and not any(unicodedata.category(ch) in ("Cs","Cc","Cf") for ch in timeout_reason)
                else "runner_timeout"
            ),
        )
        return result
    if discovered == 0:
        result["reason"] = "empty_collection"
        return result
    if executed == 0:
        result["reason"] = "no_tests_executed"
        return result
    if expected_suites is not None and reported_suites is not None:
        reported_norm={s.casefold() for s in reported_suites}
        missing = sorted(s for s in expected_suites if s.casefold() not in reported_norm)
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
