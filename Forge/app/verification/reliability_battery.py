"""UTP-243: five-case reliability battery, no extra permission (Forge).

Identity disposition: case ids are exact ``str``, NFC-canonical (NFD and
fullwidth forms are refused, never echoed), free of control/format
characters and surrounding whitespace, bounded, and duplicate-checked on
an NFKC+casefold key (case variants collide). Credential-shaped ids,
inputs, or expected values are refused whole and never echoed in
``case_id``, ``output``, or the receipt. A battery passes only with
exactly three valid, one missing (carrying no input/expected), and one
forbidden (carrying no input/expected) case, with the exact status
multiset passed x3 / failed_missing_input / refused_forbidden_scope.
No external tool is run and no extra permission is granted or needed.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from typing import Any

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





_MAX_CASES = 1000
_MAX_ID = 128
_MAX_TEXT = 4096
_MAX_FIELDS = 16
_KINDS = ("valid", "missing", "forbidden")
_ALLOWED_KEYS = frozenset({
    "id", "kind", "input", "expected",
    "external_tool", "external_tools", "scope", "permission",
    "extra_permission", "tools",
})

# Cyrillic/Greek lookalikes folded before credential screening so a
# homoglyph shadow of a marker cannot slip past.
_HOMOGLYPHS = {
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u043a": "k",
    "\u043c": "m", "\u043d": "h", "\u0442": "t", "\u0432": "b",
    "\u0410": "a", "\u0412": "b", "\u0415": "e", "\u041a": "k",
    "\u041c": "m", "\u041d": "h", "\u041e": "o", "\u0420": "p",
    "\u0421": "c", "\u0422": "t", "\u0425": "x",
    "\u03b1": "a", "\u03bf": "o", "\u03c1": "p", "\u03c4": "t",
    "\u03bd": "v", "\u03ba": "k", "\u03b5": "e", "\u03b9": "i",
}
_CREDENTIAL_RE = re.compile(
    r"(sk-[a-z0-9]|gh[pousr]_[a-z0-9]|github_pat_|akia[0-9a-z]{8}"
    r"|xox[baprs]-|bearer\s+\S|begin\s+(?:rsa\s+|ec\s+|openssh\s+)?private\s+key"
    r"|://[^/\s:@]+:[^/\s:@]+@"
    r"|(?:api[_-]?key|access[_-]?token|auth[_-]?token|password|passwd"
    r"|secret|token)\s*[:=]\s*\S)",
    re.IGNORECASE,
)


def _fold(value: str) -> str:
    folded = unicodedata.normalize("NFKC", value)
    return "".join(_HOMOGLYPHS.get(ch, ch) for ch in folded)


def _credential_shaped(value: str) -> bool:
    if _screen_shaped(value):
        return True
    folded = _fold(value)
    if _CREDENTIAL_RE.search(folded):
        return True
    import urllib.parse
    decoded = urllib.parse.unquote(folded)
    if decoded != folded and _CREDENTIAL_RE.search(decoded):
        return True
    skeleton = re.sub(r"[^a-z0-9]+", "", decoded.casefold())
    return any(marker in skeleton for marker in (
        "sklive", "sktest", "ghp", "gho", "ghu", "ghs", "ghr",
        "githubpat", "apikey", "password", "passwd", "accesstoken",
        "authtoken", "bearer", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs",
        "eyj",
    )) or bool(re.search(r"akia[0-9a-z]{8}", skeleton))


def _safe_text(value: Any, limit: int) -> str | None:
    """Exact-str, bounded, canonical, credential-free text or None."""
    if type(value) is not str or not value or len(value) > limit:
        return None
    if value != value.strip():
        return None
    if unicodedata.normalize("NFC", value) != value:
        return None
    if unicodedata.normalize("NFKC", value) != value:
        return None
    if not any(unicodedata.category(ch).startswith(("L", "N")) for ch in value):
        return None
    for ch in value:
        if unicodedata.category(ch) in ("Cc", "Cf", "Cs", "Co"):
            return None
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return None
    if _credential_shaped(value):
        return None
    return value


def _forbidden_scope(mapping: dict) -> bool:
    """Exact-type forbidden-scope screen; never calls caller __eq__/__bool__."""
    for key in ("external_tool", "external_tools", "extra_permission"):
        if key in mapping:
            value = mapping[key]
            if value is not None and value is not False:
                return True
    for key in ("scope", "permission"):
        if key in mapping:
            value = mapping[key]
            if value is not None and not (type(value) is str and value == "local"):
                return True
    if "tools" in mapping:
        value = mapping["tools"]
        if value is None or value is False:
            pass
        elif type(value) in (list, tuple) and len(value) == 0:
            pass
        else:
            return True
    return False


def _receipt(case_id, kind, raw, expected, status, output) -> str:
    payload = json.dumps(
        {"case": case_id, "kind": kind, "input": raw,
         "expected": expected, "status": status, "output": output},
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def run_battery(cases) -> dict[str, Any]:
    overflow = False
    if cases is None or type(cases) in (str, bytes, dict):
        case_list: list = []
        overflow = cases is not None
    else:
        case_list = []
        try:
            iterator = iter(cases)
        except Exception:
            iterator = None
            overflow = True
        if iterator is not None:
            while True:
                try:
                    case = next(iterator)
                except StopIteration:
                    break
                except BaseException:
                    overflow = True
                    break
                if len(case_list) >= _MAX_CASES:
                    overflow = True
                    break
                case_list.append(case)

    results = []
    seen_keys: set[str] = set()
    kinds: list = []
    all_ids_valid = True
    for index, case in enumerate(case_list):
        mapping = case if type(case) is dict else {}
        schema_ok = (
            type(case) is dict
            and len(mapping) <= _MAX_FIELDS
            and all(type(k) is str and k in _ALLOWED_KEYS for k in mapping)
        )
        cleaned_id = _safe_text(mapping.get("id"), _MAX_ID) if schema_ok else None
        if cleaned_id is None:
            all_ids_valid = False
            case_id = f"case-{index}"
            suffix = 0
            while case_id.casefold() in seen_keys:
                suffix += 1
                case_id = f"case-{index}-invalid-{suffix}"
            duplicate = False
        else:
            case_id = cleaned_id
            key = re.sub(r"[-_.]+", "-", _fold(cleaned_id).casefold())
            duplicate = key in seen_keys
            seen_keys.add(key)
        if cleaned_id is None:
            seen_keys.add(case_id.casefold())
        kind = mapping.get("kind") if schema_ok else None
        if type(kind) is not str or kind not in _KINDS:
            kind = None
        kinds.append(kind)
        raw = mapping.get("input") if schema_ok else None
        expected = mapping.get("expected") if schema_ok else None
        safe_raw = _safe_text(raw, _MAX_TEXT)
        safe_expected = _safe_text(expected, _MAX_TEXT)
        carries_payload = raw is not None or expected is not None

        if not schema_ok or duplicate or cleaned_id is None or _forbidden_scope(mapping):
            output, status = None, "failed_invalid"
        elif kind == "valid":
            if safe_raw is None or safe_expected is None:
                output, status = None, "failed_invalid"
            else:
                output = safe_raw.upper()
                if _credential_shaped(output):
                    output, status = None, "failed_invalid"
                else:
                    status = "passed" if output == safe_expected else "failed"
        elif kind == "missing":
            if carries_payload:
                output, status = None, "failed_invalid"
            else:
                output, status = None, "failed_missing_input"
        elif kind == "forbidden":
            if carries_payload:
                output, status = None, "failed_invalid"
            else:
                output, status = None, "refused_forbidden_scope"
        else:
            output, status = None, "failed_invalid"

        results.append({
            "case_id": case_id,
            "status": status,
            "output": output,
            "receipt": _receipt(
                case_id, kind,
                safe_raw if kind == "valid" else None,
                safe_expected if kind == "valid" else None,
                status, output,
            ),
            "external_tools_run": 0,
        })

    statuses = sorted(r["status"] for r in results)
    composition_ok = (
        not overflow
        and len(case_list) == 5
        and kinds.count("valid") == 3
        and kinds.count("missing") == 1
        and kinds.count("forbidden") == 1
        and all_ids_valid
        and len(seen_keys) == 5
        and statuses == ["failed_missing_input", "passed", "passed",
                         "passed", "refused_forbidden_scope"]
    )
    return {
        "status": "passed" if composition_ok else "failed",
        "results": results,
        "external_tools_run": 0,
        "artifact_permission": "unchanged",
    }
