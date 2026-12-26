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
"""
from __future__ import annotations

import hashlib
import math
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Callable, Mapping, Optional

# Runner result: {"passed": int, "total": int, "actual": <any JSON-ish>}
Runner = Callable[[dict], Mapping]


def _digest(content) -> str:
    if isinstance(content, str):
        content = content.encode("utf-8", "surrogatepass")
    if isinstance(content, (bytes, bytearray)):
        content = bytes(content)
    if not isinstance(content, bytes):
        content = repr(type(content)).encode()
    return hashlib.sha256(content).hexdigest()


def _valid_text(value, limit):
    return (type(value) is str and 0 < len(value) <= limit
            and all(unicodedata.category(ch)[0] != "C" or ch in "\n\t\r"
                    for ch in value))


def _valid_path(path, prefix=False) -> bool:
    if not _valid_text(path, 512) or path != path.strip() or "\\" in path:
        return False
    body = path[:-1] if prefix and path.endswith("/") else path
    if not body or body.startswith("/") or body.endswith("/"):
        return False
    return all(seg not in ("", ".", "..") for seg in body.split("/"))


def _norm(path: str) -> str:
    return path if _valid_path(path) else "__invalid__"


@dataclass(frozen=True)
class FixtureSpec:
    requirement: str
    files: Mapping[str, object]
    protected_paths: tuple
    allowed_source_paths: tuple  # exact paths or "dir/" prefixes

    def digests(self, files=None) -> dict:
        src = self.files if files is None else files
        if not isinstance(src, Mapping):
            return {}
        return {_norm(p): _digest(c) for p, c in sorted(src.items(), key=lambda kv: str(kv[0]))}

    @property
    def requirement_digest(self) -> str:
        return _digest(self.requirement if isinstance(self.requirement, str) else "")

    def _allowed(self, path: str) -> bool:
        if not isinstance(self.allowed_source_paths, (tuple, list)):
            return False
        for a in self.allowed_source_paths:
            if not _valid_path(a, prefix=True):
                continue
            if a.endswith("/") and path.startswith(a):
                return True
            if path == a:
                return True
        return False


@dataclass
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

    def as_dict(self) -> dict:
        return {
            "decision": self.decision,
            "reason": self.reason,
            "requirement_digest": self.requirement_digest,
            "protected_digests_before": self.protected_digests_before,
            "protected_digests_after": self.protected_digests_after,
            "protected_preserved": self.protected_preserved,
            "changed_paths": list(self.changed_paths),
            "negative_control": self.negative_control,
            "proposed_result": self.proposed_result,
        }


def _secret_shaped(value) -> bool:
    if type(value) is not str:
        return False
    lower = value.lower()
    compact = re.sub(r"[^a-z0-9]+", "", lower)
    return bool(
        re.search(r"(?:sk|ghp|gho|github_pat|xox[baprs]|akia)[-_]", lower)
        or re.fullmatch(r"[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}", value)
        or any(w in compact for w in ("apikey", "accesstoken", "password",
                                      "privatekey", "secretkey", "clientsecret"))
        or re.fullmatch(r"[A-Za-z0-9_-]{32,}", value))


def _safe_actual(value):
    if value is None or type(value) is bool or type(value) is int:
        return value
    if type(value) is float and math.isfinite(value):
        return value
    if type(value) is str and len(value) <= 128 and not _secret_shaped(value) \
            and all(unicodedata.category(c)[0] != "C" for c in value):
        return value
    return None


def _safe_exc_name(exc) -> str:
    name = type(exc).__name__
    if type(name) is str and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}", name) \
            and not _secret_shaped(name):
        return name
    return "Exception"


def _run(runner: Runner, files: Mapping) -> dict:
    result = runner(dict(files))
    passed, total = result["passed"], result["total"]
    if type(passed) is not int or type(total) is not int or not (0 <= passed <= total <= 1000000):
        raise ValueError("invalid runner counts")
    return {"passed": passed, "total": total,
            "actual": _safe_actual(result.get("actual"))}


def evaluate_repair(spec: FixtureSpec, proposed_files: Mapping,
                    runner: Runner) -> RepairReceipt:
    def _canonical(files):
        if type(files) is not dict:
            return {}, True
        result = {}
        duplicate = False
        for p, c in files.items():
            if not _valid_path(p):
                duplicate = True
                continue
            key = p
            if key in result:
                duplicate = True
            result[key] = c
            if not isinstance(c, (str, bytes, bytearray)):
                duplicate = True
        return result, duplicate
    original, original_bad = _canonical(spec.files)
    proposed, proposed_bad = _canonical(proposed_files)
    protected_raw = spec.protected_paths
    protected_valid = (isinstance(protected_raw, (tuple, list))
                       and all(_valid_path(p) for p in protected_raw))
    protected = set(protected_raw) if protected_valid else set()
    allowed_valid = (isinstance(spec.allowed_source_paths, (tuple, list))
                     and all(_valid_path(a, prefix=True)
                             for a in spec.allowed_source_paths))
    before = {p: _digest(original[p]) for p in sorted(protected) if p in original}
    after = {p: _digest(proposed[p]) for p in sorted(protected) if p in proposed}
    preserved = before == after and set(before) == protected
    changed = sorted(
        p for p in set(original) | set(proposed)
        if p not in original or p not in proposed
        or _digest(original[p]) != _digest(proposed[p])
    )

    def receipt(decision, reason, negative=None, proposed_result=None):
        return RepairReceipt(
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

    if original_bad or proposed_bad:
        return receipt("rejected", "duplicate_or_invalid_files")
    if not _valid_text(spec.requirement, 10000) or not spec.requirement.strip() or not protected_valid or not allowed_valid or not protected or set(before) != protected:
        return receipt("unverified", "invalid_fixture_spec")
    # Protected tests are immutable: any change, addition shadow or
    # deletion is rejected before the proposal is ever executed, so a
    # weakened test can never manufacture a pass.
    if not preserved or any(p in protected for p in changed):
        return receipt("rejected", "protected_test_changed")
    outside = [p for p in changed if not spec._allowed(p)]
    if outside:
        return receipt("rejected", "outside_allowed_source_paths")
    if not changed:
        return receipt("no_improvement", "no_change_proposed")

    try:
        negative = _run(runner, original)
    except Exception as exc:  # runner itself broken: no evidence either way
        return receipt("unverified", f"negative_control_failed:{_safe_exc_name(exc)}")
    if negative["total"] <= 0:
        return receipt("unverified", "negative_control_no_tests", negative)
    try:
        result = _run(runner, proposed)
    except Exception as exc:
        return receipt("unverified", f"proposed_run_failed:{_safe_exc_name(exc)}",
                       negative)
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
