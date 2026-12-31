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
from urllib.parse import unquote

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
    if _credential_shaped(text):
        raise ValueError(f"{what} must be non-empty text")
    return text


def _credential_shaped(text):
    # Percent-decoding + separator compaction: secret-abc,
    # auth-abcdefgh, key-abcdefgh, s.e.c.r.e.t-abcdefgh,
    # %73ecret-abcdefgh and text secret=abc are refused whole,
    # while benign token-1/secretary-1/tokenizer-1 keep working.
    variants = [text]
    current = text
    for _ in range(3):
        decoded = unquote(current)
        if decoded == current:
            break
        variants.append(decoded)
        current = decoded
    for variant in variants:
        if _CREDENTIAL_RE.search(variant):
            return True
        lowered = variant.casefold()
        compact = re.sub(r"[^a-z0-9:=]", "", lowered)
        if re.search(
                r"(?:secret|token|password|passwd|pwd|auth|key|apikey|"
                r"bearer|credential|credentials|privatekey|accesstoken|"
                r"authtoken|clientsecret)[:=]\S", compact):
            return True
        if re.fullmatch(
                r"(?:secret|auth|key|credential|credentials|privatekey|"
                r"apikey|accesstoken|authtoken|clientsecret)"
                r"[^a-z0-9]+[a-z0-9]+", lowered.strip()):
            return True
        if re.fullmatch(
                r"(?:s[^a-z0-9]+e[^a-z0-9]+c[^a-z0-9]+r[^a-z0-9]+e"
                r"[^a-z0-9]+t|a[^a-z0-9]+u[^a-z0-9]+t[^a-z0-9]+h|"
                r"k[^a-z0-9]+e[^a-z0-9]+y)"
                r"(?:[^a-z0-9]+[a-z0-9]+)?", lowered.strip()):
            return True
    return False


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
