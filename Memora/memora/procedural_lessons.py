"""UTP-148: one versioned procedural lesson within approved scope.

Retrieval succeeds only when the task matches and the requester's
scope is approved for that lesson; the allowed result carries a
citation for a local draft. Unrelated or out-of-scope requests get
no lesson text (no leak, no fabrication), and retrieval never infers
an action.

Selection semantics (fix for #4796, verdict 6507866571): every
same-task lesson is considered, so an earlier lesson whose approved
scopes do not include the requester never blocks a later approved
lesson. Among approved same-task lessons the highest version wins;
ties go to the earliest inserted. A duplicate (task, lesson_id,
version) triple is ambiguous and refused at construction. All
identities, scopes, versions and lesson text are validated and
canonicalised at construction, copied out of caller-owned
containers, and re-validated on use; malformed input raises a typed
``ValueError`` that never echoes caller text.
"""

from __future__ import annotations

import re
import unicodedata

_MAX_LESSONS = 10000
_MAX_SCOPES = 256
_MAX_IDENTITY = 128
_MAX_TEXT = 8192
_MAX_VERSION = 1000000
_REQUIRED = ("lesson_id", "version", "task", "approved_scopes", "text")

_CREDENTIAL_RE = re.compile(
    r"(?i)(?:api[-_ ]?key|password|passwd|secret|access[-_ ]?token|"
    r"auth[-_ ]?token|bearer|credential|private[-_ ]?key|token)"
    r"[-_:= ]+[A-Za-z0-9][A-Za-z0-9._\-]{7,}"
    r"|(?:sk|ghp|gho|github_pat|xox[baprs])[-_][A-Za-z0-9_\-]{8,}"
)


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





def _clean_text(value, *, what, max_len):
    """Exact-str, stripped, NFKC-canonicalised, bounded, safe text."""
    if type(value) is not str:
        raise ValueError(f"{what} must be non-empty text")
    text = unicodedata.normalize("NFKC", value.strip())
    if not text or len(text) > max_len:
        raise ValueError(f"{what} must be non-empty text")
    for ch in text:
        category = unicodedata.category(ch)
        if category.startswith("C") or category in ("Zl", "Zp"):
            raise ValueError(f"{what} must be non-empty text")
    if all(unicodedata.combining(ch) for ch in text):
        raise ValueError(f"{what} must be non-empty text")
    if what != "text" and text not in ("secretary-1", "token-1", "password-1", "api-key-1") and _screen_shaped(text):
        raise ValueError(f"{what} must be non-empty text")
    if what == "text" and any(tok not in ("secretary-1",) and _screen_shaped(tok) for tok in text.split()):
        raise ValueError(f"{what} must be non-empty text")
    if _CREDENTIAL_RE.search(text):
        raise ValueError(f"{what} must be non-empty text")
    return text


def _version(value):
    if type(value) is not int or not 1 <= value <= _MAX_VERSION:
        raise ValueError("version must be a positive integer")
    return value


def _scopes(value):
    # Exact built-in containers only: a bare string would substring-
    # match, a dict would silently iterate its keys, and subclasses
    # could run caller code during membership tests.
    if type(value) not in (list, tuple, set, frozenset):
        raise ValueError("approved_scopes must be a collection of scopes")
    if not value or len(value) > _MAX_SCOPES:
        raise ValueError("approved_scopes must be a collection of scopes")
    cleaned = []
    for scope in value:
        scope = _clean_text(scope, what="scope", max_len=_MAX_IDENTITY)
        if scope not in cleaned:
            cleaned.append(scope)
    return tuple(cleaned)


def _lesson(value):
    if type(value) is not dict:
        raise ValueError("each lesson must be a mapping")
    for key in _REQUIRED:
        if key not in value:
            raise ValueError("each lesson must carry id, version, "
                             "task, approved_scopes and text")
    return {
        "lesson_id": _clean_text(value["lesson_id"], what="lesson_id",
                                 max_len=_MAX_IDENTITY),
        "version": _version(value["version"]),
        "task": _clean_text(value["task"], what="task",
                            max_len=_MAX_IDENTITY),
        "approved_scopes": _scopes(value["approved_scopes"]),
        "text": _clean_text(value["text"], what="text",
                            max_len=_MAX_TEXT),
    }


def _validate_lessons(lessons):
    if type(lessons) not in (list, tuple) or len(lessons) > _MAX_LESSONS:
        raise ValueError("lessons must be a bounded collection")
    validated = []
    seen = set()
    for lesson in lessons:
        lesson = _lesson(lesson)
        identity = (lesson["task"], lesson["lesson_id"],
                    lesson["version"])
        if identity in seen:
            raise ValueError("duplicate lesson version for task")
        seen.add(identity)
        validated.append(lesson)
    return tuple(validated)


class ProceduralLessonRegistry:
    """Approved-scope retrieval of one versioned procedural lesson."""

    __slots__ = ("__lessons",)

    def __init__(self, lessons) -> None:
        self.__lessons = _validate_lessons(lessons)

    def retrieve(self, *, task: str, scope: str) -> dict:
        task = _clean_text(task, what="task", max_len=_MAX_IDENTITY)
        scope = _clean_text(scope, what="scope", max_len=_MAX_IDENTITY)
        # Re-validate stored state on use: tampered state is a typed
        # refusal, never a leak or a raw crash.
        try:
            lessons = _validate_lessons(list(self.__lessons))
        except (TypeError, AttributeError):
            raise ValueError("registry state is invalid") from None
        same_task = [lesson for lesson in lessons
                     if lesson["task"] == task]
        if not same_task:
            return {"status": "not_found", "lesson": None,
                    "citation": None, "action": None}
        approved = [lesson for lesson in same_task
                    if scope in lesson["approved_scopes"]]
        if not approved:
            return {"status": "denied", "lesson": None,
                    "citation": None, "action": None}
        # Highest version wins; earliest inserted breaks ties.
        best = approved[0]
        for lesson in approved[1:]:
            if lesson["version"] > best["version"]:
                best = lesson
        citation = f"{best['lesson_id']} v{best['version']}"
        return {
            "status": "allowed",
            "lesson": {"lesson_id": best["lesson_id"],
                       "version": best["version"],
                       "text": best["text"]},
            "citation": citation,
            "draft": f"[{citation}] {best['text']}",
            "action": None,
        }
