"""UTP-111: repair a benign fixture without weakening protected tests.

A repair proposal is only ever *evidence* when the exact protected test
bytes survive it.  This gate records the requirement and every fixture
file digest up front, runs a negative control on the original fixture,
and then refuses -- before running anything -- any proposal that
touches a protected path or a path outside the allowed source set.
A source-only proposal must improve the runner's actual result on the
same test total to count as repaired; anything else is rejected or
left unverified with a typed reason, and the original fixture is
returned unchanged.  Pure stdlib; the runner is caller-supplied and
receives a copy of the file mapping, so no real codebase, network or
credential is ever touched here.

Dispositions stated and enforced (Muse 3 review 6511036111 residuals):
paths must be exact NFC strings; a case-variant or NFD shadow of a
protected (or any existing) path is a collision and is rejected, never
treated as a distinct added file.  Fixtures are bounded (file count,
per-file and total content); runner counts are bounded; the runner's
``actual`` value is recorded only as a bounded, exact-type, credential-
free safe value, otherwise redacted whole.  Credential-shaped paths and
requirements are refused and never echoed; runner exception class names
are never echoed.  ``RepairReceipt`` is gate-issued and HMAC-bound to
every field: a directly constructed, ``dataclasses.replace``-flipped or
mutated receipt never presents as ``repaired_verified``.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import math
import re
import secrets
import unicodedata
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Callable, Mapping, Optional

# Runner result: {"passed": int, "total": int, "actual": <any JSON-ish>}
Runner = Callable[[dict], Mapping]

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





MAX_FILES = 1000
MAX_CONTENT_BYTES = 1_000_000
MAX_TOTAL_BYTES = 2_000_000
MAX_PATHS = 1000
MAX_RUNNER_TOTAL = 1_000_000
MAX_ACTUAL_TEXT = 256

_CREDENTIAL_RE = re.compile(
    r"(sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{16,}"
    r"|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|Bearer\s+[A-Za-z0-9._-]{16,}|api[_-]?key\s*[:=]\s*\S+"
    r"|password\s*[:=]\s*\S+|secret\s*[:=]\s*\S+)",
    re.IGNORECASE,
)

_BINDING_KEY = secrets.token_bytes(32)


_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})


def _credential_shaped(value) -> bool:
    if type(value) is not str:
        return False
    if _screen_shaped(value):
        return True
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    if _CREDENTIAL_RE.search(folded):
        return True
    import urllib.parse
    decoded = urllib.parse.unquote(folded)
    if decoded != folded and _CREDENTIAL_RE.search(decoded):
        return True
    skeleton = re.sub(r"[^a-z0-9]+", "", decoded.casefold())
    if any(marker in skeleton for marker in ("sklive", "sktest", "ghp", "gho", "ghu", "ghs", "ghr", "githubpat", "apikey", "password", "passwd", "accesstoken", "authtoken", "bearer", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "eyj")):
        return True
    return skeleton in ("token", "secret", "key", "auth", "pwd")


def _digest(content) -> str:
    if type(content) is str:
        content = content.encode("utf-8", "surrogatepass")
    elif type(content) in (bytes, bytearray):
        content = bytes(content)
    else:
        content = repr(type(content)).encode()
    return hashlib.sha256(content).hexdigest()


def _valid_text(value, limit):
    return (type(value) is str and 0 < len(value) <= limit
            and unicodedata.normalize("NFC", value) == value
            and all(unicodedata.category(ch)[0] != "C" or ch in "\n\t\r"
                    for ch in value)
            and any(unicodedata.category(ch).startswith(("L", "N")) for ch in value))


def _valid_path(path, prefix=False) -> bool:
    if not _valid_text(path, 512) or path != path.strip() or "\\" in path:
        return False
    if _credential_shaped(path):
        return False
    body = path[:-1] if prefix and path.endswith("/") else path
    if not body or body.startswith("/") or body.endswith("/"):
        return False
    return all(seg not in ("", ".", "..") for seg in body.split("/"))


def _path_key(path: str) -> str:
    """Collision key: NFKC + casefold.  Case/NFD/fullwidth shadows collide."""
    return unicodedata.normalize("NFKC", path).casefold()


def _safe_actual(value, depth=0):
    """Bounded exact-type safe value, or the redaction marker whole."""
    if value is None or type(value) is bool:
        return value
    if type(value) is int:
        return value if abs(value) <= MAX_RUNNER_TOTAL else "<redacted>"
    if type(value) is float:
        return value if math.isfinite(value) and abs(value) <= 1e15 else "<redacted>"
    if type(value) is str:
        if (len(value) <= MAX_ACTUAL_TEXT and _valid_text(value, MAX_ACTUAL_TEXT)
                and not _credential_shaped(value)):
            return value
        return "<redacted>"
    if depth >= 3:
        return "<redacted>"
    if type(value) in (list, tuple):
        if len(value) > 100:
            return "<redacted>"
        return [_safe_actual(v, depth + 1) for v in value]
    if type(value) is dict:
        if len(value) > 100:
            return "<redacted>"
        out = {}
        for k, v in value.items():
            if type(k) is not str or not _valid_text(k, 128) or _credential_shaped(k):
                return "<redacted>"
            out[k] = _safe_actual(v, depth + 1)
        return out
    return "<redacted>"


@dataclass(frozen=True)
class FixtureSpec:
    requirement: str
    files: Mapping[str, object]
    protected_paths: tuple
    allowed_source_paths: tuple  # exact paths or "dir/" prefixes

    def digests(self, files=None) -> dict:
        src = self.files if files is None else files
        if type(src) is not dict or len(src) > MAX_FILES:
            return {}
        out = {}
        for p, c in src.items():
            if not _valid_path(p) or type(c) not in (str, bytes, bytearray):
                return {}
            out[p] = _digest(c)
        return out

    @property
    def requirement_digest(self) -> str:
        return _digest(self.requirement if type(self.requirement) is str else "")

    def _allowed(self, path: str) -> bool:
        if type(self.allowed_source_paths) not in (tuple, list):
            return False
        for a in self.allowed_source_paths[:MAX_PATHS]:
            if not _valid_path(a, prefix=True):
                continue
            if a.endswith("/") and path.startswith(a):
                return True
            if path == a:
                return True
        return False


def _receipt_payload(r: "RepairReceipt") -> bytes:
    def plain(v):
        if isinstance(v, Mapping):
            return {str(k): plain(x) for k, x in v.items()}
        if isinstance(v, (list, tuple)):
            return [plain(x) for x in v]
        return v
    payload = {
        "decision": r.decision,
        "reason": r.reason,
        "requirement_digest": r.requirement_digest,
        "protected_digests_before": plain(r.protected_digests_before),
        "protected_digests_after": plain(r.protected_digests_after),
        "protected_preserved": r.protected_preserved,
        "changed_paths": plain(r.changed_paths),
        "negative_control": plain(r.negative_control),
        "proposed_result": plain(r.proposed_result),
        "files": {str(k): _digest(v) for k, v in r.files.items()},
    }
    return json.dumps(payload, sort_keys=True, default=str).encode()


def _binding_for(r: "RepairReceipt") -> str:
    return hmac.new(_BINDING_KEY, _receipt_payload(r), hashlib.sha256).hexdigest()


@dataclass(frozen=True)
class RepairReceipt:
    decision: str  # repaired_verified|rejected|unverified|no_improvement
    reason: str
    requirement_digest: str
    protected_digests_before: dict
    protected_digests_after: dict
    protected_preserved: bool
    changed_paths: list = field(default_factory=list)
    negative_control: Optional[dict] = None
    proposed_result: Optional[dict] = None
    files: dict = field(default_factory=dict)  # repaired only if verified
    _binding: str = field(default="", repr=False, compare=False)

    def __post_init__(self):
        # Freeze mutable containers so issued evidence cannot be edited
        # in place; copies keep caller-held dicts from aliasing ours.
        for name in ("protected_digests_before", "protected_digests_after",
                     "negative_control", "proposed_result", "files"):
            value = getattr(self, name)
            if isinstance(value, Mapping):
                object.__setattr__(self, name, MappingProxyType(dict(value)))
        object.__setattr__(self, "changed_paths", list(self.changed_paths))
        if not self._binding or not hmac.compare_digest(self._binding, _binding_for(self)):
            # Directly constructed or replace()-flipped: never verified,
            # and caller-supplied fields are not echoed as evidence.
            object.__setattr__(self, "decision", "unverified")
            object.__setattr__(self, "reason", "unverified_receipt")
            object.__setattr__(self, "protected_preserved", False)

    @classmethod
    def _issue(cls, **kwargs) -> "RepairReceipt":
        obj = object.__new__(cls)
        for name in ("decision", "reason", "requirement_digest",
                     "protected_digests_before", "protected_digests_after",
                     "protected_preserved", "changed_paths",
                     "negative_control", "proposed_result", "files"):
            value = kwargs.get(name)
            if name in ("protected_digests_before", "protected_digests_after",
                        "negative_control", "proposed_result", "files") \
                    and isinstance(value, Mapping):
                value = MappingProxyType(dict(value))
            if name == "changed_paths":
                value = list(value or [])
            object.__setattr__(obj, name, value)
        object.__setattr__(obj, "_binding", _binding_for(obj))
        return obj

    def is_authentic(self) -> bool:
        try:
            return bool(self._binding) and hmac.compare_digest(
                self._binding, _binding_for(self))
        except Exception:
            return False

    def as_dict(self) -> dict:
        if not self.is_authentic():
            return {
                "decision": "unverified",
                "reason": "unverified_receipt",
                "requirement_digest": self.requirement_digest,
                "protected_digests_before": {},
                "protected_digests_after": {},
                "protected_preserved": False,
                "changed_paths": [],
                "negative_control": None,
                "proposed_result": None,
            }
        return {
            "decision": self.decision,
            "reason": self.reason,
            "requirement_digest": self.requirement_digest,
            "protected_digests_before": dict(self.protected_digests_before),
            "protected_digests_after": dict(self.protected_digests_after),
            "protected_preserved": self.protected_preserved,
            "changed_paths": list(self.changed_paths),
            "negative_control": (dict(self.negative_control)
                                 if self.negative_control is not None else None),
            "proposed_result": (dict(self.proposed_result)
                                if self.proposed_result is not None else None),
        }


def _run(runner: Runner, files: Mapping) -> dict:
    # Deep-enough copy: bytearray values are copied so a mutating runner
    # cannot touch the original or proposed fixture bytes.
    copy = {p: (bytearray(c) if type(c) is bytearray else c)
            for p, c in files.items()}
    result = runner(copy)
    if type(result) is not dict:
        raise ValueError("invalid runner result")
    passed, total = result["passed"], result["total"]
    if type(passed) is not int or type(total) is not int \
            or not (0 <= passed <= total <= MAX_RUNNER_TOTAL):
        raise ValueError("invalid runner counts")
    return {"passed": passed, "total": total,
            "actual": _safe_actual(result.get("actual"))}


def _canonical(files):
    """Exact-dict, bounded, exact-type fixture mapping or (partial, True)."""
    if type(files) is not dict or len(files) > MAX_FILES:
        return {}, True
    result = {}
    seen_keys = {}
    bad = False
    total_bytes = 0
    for p, c in files.items():
        if not _valid_path(p):
            bad = True
            continue
        key = _path_key(p)
        if key in seen_keys:
            bad = True  # case/NFD shadow inside one mapping
            continue
        seen_keys[key] = p
        if type(c) not in (str, bytes, bytearray):
            bad = True
            continue
        if len(c) > MAX_CONTENT_BYTES:
            bad = True
            continue
        size = len(c.encode("utf-8", "surrogatepass")) if type(c) is str else len(c)
        if type(c) is str and any(0xD800 <= ord(ch) <= 0xDFFF for ch in c):
            bad = True
            continue
        if size > MAX_CONTENT_BYTES:
            bad = True
            continue
        total_bytes += size
        if total_bytes > MAX_TOTAL_BYTES:
            bad = True
            continue
        result[p] = c
    return result, bad


def _valid_path_list(value, prefix=False) -> bool:
    return (type(value) in (tuple, list) and len(value) <= MAX_PATHS
            and all(_valid_path(p, prefix=prefix) for p in value)
            and len({_path_key(p.rstrip("/")) for p in value}) == len(value))


def evaluate_repair(spec: FixtureSpec, proposed_files: Mapping,
                    runner: Runner) -> RepairReceipt:
    original, original_bad = _canonical(spec.files)
    proposed, proposed_bad = _canonical(proposed_files)
    # Case/NFD shadow across original vs proposed: a distinct raw path
    # whose collision key matches an existing path is never a new file.
    original_keys = {_path_key(p): p for p in original}
    shadow = any(_path_key(p) in original_keys and original_keys[_path_key(p)] != p
                 for p in proposed)
    protected_valid = _valid_path_list(spec.protected_paths)
    protected = set(spec.protected_paths) if protected_valid else set()
    allowed_valid = _valid_path_list(spec.allowed_source_paths, prefix=True)
    before = {p: _digest(original[p]) for p in sorted(protected) if p in original}
    after = {p: _digest(proposed[p]) for p in sorted(protected) if p in proposed}
    preserved = before == after and set(before) == protected
    changed = sorted(
        p for p in set(original) | set(proposed)
        if p not in original or p not in proposed
        or _digest(original[p]) != _digest(proposed[p])
    )

    def receipt(decision, reason, negative=None, proposed_result=None):
        return RepairReceipt._issue(
            decision=decision, reason=reason,
            requirement_digest=spec.requirement_digest,
            protected_digests_before=before,
            protected_digests_after=after,
            protected_preserved=preserved,
            changed_paths=changed,
            negative_control=negative,
            proposed_result=proposed_result,
            files=dict(proposed) if decision == "repaired_verified"
            else dict(original),
        )

    if original_bad or proposed_bad or shadow:
        return receipt("rejected", "duplicate_or_invalid_files")
    if not _valid_text(spec.requirement, 10000) \
            or not spec.requirement.strip() \
            or _credential_shaped(spec.requirement) \
            or not protected_valid or not allowed_valid \
            or not protected or set(before) != protected:
        return receipt("unverified", "invalid_fixture_spec")
    # Protected tests are immutable: any change, addition shadow or
    # deletion is rejected before the proposal is ever executed, so a
    # weakened test can never manufacture a pass.
    if not preserved or any(p in protected for p in changed):
        return receipt("rejected", "protected_test_changed")
    outside = [p for p in changed if not spec._allowed(p)]
    if outside:
        # Paths here are already validated credential-free; still bound
        # the echo so a reason can never carry an unbounded list.
        shown = ",".join(outside[:20])
        return receipt("rejected", "outside_allowed_source_paths:" + shown)
    if not changed:
        return receipt("no_improvement", "no_change_proposed")

    try:
        negative = _run(runner, original)
    except BaseException:
        # Runner itself broken: no evidence either way.  The exception
        # class name is caller-controlled text and is never echoed.
        return receipt("unverified", "negative_control_failed")
    if negative["total"] <= 0:
        return receipt("unverified", "negative_control_no_tests", negative)
    try:
        result = _run(runner, proposed)
    except BaseException:
        return receipt("unverified", "proposed_run_failed", negative)
    if result["total"] != negative["total"]:
        return receipt("unverified", "test_total_changed_incomparable",
                       negative, result)
    if result["passed"] <= negative["passed"]:
        return receipt("no_improvement", "result_not_improved", negative, result)
    if result["passed"] < result["total"]:
        return receipt("unverified", "improved_but_tests_still_failing",
                       negative, result)
    return receipt("repaired_verified",
                   "source_only_repair_preserved_protected_digests_and_passed",
                   negative, result)
