"""Sentinel Fail-Closed Security Readiness Health Check.

UTP-066: liveness, readiness and simulated results are separate classes.
A process that answers is alive; it is ready only when every required
dependency is available, and each absent dependency carries a typed
reason. Neither a healthy response nor a simulated finding is security
assurance, and a simulated finding contributes zero verified findings.

Identity disposition: dependency names and finding origins/statuses are
canonicalized (NFKC, zero-width/control stripped, casefolded) before
classification, so fullwidth, zero-width and homoglyph shadows cannot
bypass the simulated/credential guards. Credential-shaped dependency
names are refused whole and never echoed; caller-supplied reason text
is never echoed either — only its presence marks a dependency
unavailable, with a generic typed reason.
"""

from __future__ import annotations

import math
import re
import time
import unicodedata
import urllib.parse
from dataclasses import dataclass, field
from typing import Any

_SCREEN_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret")
_WORDS = ("secret", "token", "auth", "key", "pwd", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(3):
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





#: A healthy/readiness response never claims security assurance.
SECURITY_ASSURANCE_NOT_CLAIMED = "not_claimed"
ASSURANCE_NOTE = (
    "Liveness/readiness only; this response is not security assurance "
    "and does not verify any finding."
)
EVIDENCE_CLASS = "local_readiness_checks"

_SIMULATED_ORIGINS = frozenset({
    "simulated", "synthetic", "simulated_demo_dataset", "demo",
    "demo_dataset", "simulation", "sim", "synthetic_data",
    "synthetic_dataset", "mock", "fixture", "test", "sample", "seeded",
})
# Cyrillic/Greek lookalikes folded to Latin for credential screening.
_CONFUSABLES = {
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0458": "j", "\u04bb": "h", "\u0455": "s", "\u043a": "k",
    "\u043c": "m", "\u043d": "h", "\u0442": "t", "\u0432": "b",
    "\u03b1": "a", "\u03b5": "e", "\u03bf": "o", "\u03c1": "p",
    "\u03c4": "t", "\u03bd": "v", "\u03ba": "k", "\u03c7": "x",
}
_CREDENTIAL_MARKERS = (
    "sklive", "sktest", "skproj", "ghp", "gho", "ghu", "ghs", "ghr",
    "githubpat", "apikey", "apitoken", "accesstoken", "authtoken", "xoxb", "xoxa",
    "xoxp", "xoxr", "xoxs", "eyj", "privatekey", "clientsecret",
)
_CREDENTIAL_TOKENS = frozenset({
    "secret", "secrets", "password", "passwd", "credential",
    "credentials", "pwd", "bearer",
})
_CREDENTIAL_EXACT = frozenset({"token", "key", "auth", "pwd"})
_MAX_NAME = 128
_MAX_CHECKS = 1000
_MAX_FINDINGS = 100000


def _canonical_text(value: Any) -> str:
    """Exact-str canonical form; hostile/non-str input becomes ''."""
    if type(value) is not str or len(value) > 512:
        return ""
    try:
        text = unicodedata.normalize("NFKC", value)
    except Exception:
        return ""
    text = "".join(
        _CONFUSABLES.get(ch, ch) for ch in text
        if unicodedata.category(ch) not in ("Cf", "Cc", "Cs")
    )
    return text.strip().casefold()


def _clean_name(name: Any) -> str | None:
    if type(name) is not str or not name or len(name) > _MAX_NAME:
        return None
    if name != name.strip():
        return None
    if _screen_shaped(name):
        return None
    cleaned = _canonical_text(name)
    if not cleaned or len(cleaned) > _MAX_NAME:
        return None
    if not any(unicodedata.category(ch).startswith(("L", "N")) for ch in cleaned):
        return None
    try:
        cleaned.encode("utf-8")
    except UnicodeEncodeError:
        return None
    skeleton = re.sub(r"[^a-z0-9]+", "", urllib.parse.unquote(cleaned))
    if any(marker in skeleton for marker in _CREDENTIAL_MARKERS):
        return None
    _decoded = "".join(ch for ch in unicodedata.normalize("NFD", urllib.parse.unquote(cleaned)) if unicodedata.category(ch) != "Mn")
    tokens = [t for t in re.split(r"[^a-z0-9]+", _decoded) if t]
    if any(token in _CREDENTIAL_TOKENS for token in tokens):
        return None
    if cleaned in _CREDENTIAL_EXACT:
        return None
    if re.match(r"(secret|auth|key|pwd|token|password|bearer|credential|passwd)(\d|$)", skeleton):
        return None
    return cleaned


def _unavailable(reason_code: str, reason: str) -> dict[str, Any]:
    return {"state": "unavailable", "required": True,
            "reason_code": reason_code, "reason": reason}


def dependency_report(
    checks: dict[str, bool],
    *,
    reasons: dict[str, str] | None = None,
) -> dict[str, dict[str, Any]]:
    """Typed per-dependency state for a readiness payload.

    Every check is a required dependency: available only when its probe
    passed (exact ``True``), otherwise unavailable with a typed
    ``reason_code``. Extra entries in ``reasons`` (e.g. a production
    database-backend mismatch) are additional unavailable required
    dependencies; caller reason text is never echoed.
    """
    if type(checks) is not dict or not checks or len(checks) > _MAX_CHECKS:
        return {"invalid": _unavailable(
            "invalid_checks", "checks must be a non-empty mapping")}
    extra: list[Any] = []
    if type(reasons) is dict and len(reasons) <= _MAX_CHECKS:
        extra = [name for name in reasons if name not in checks]
    report: dict[str, dict[str, Any]] = {}
    for name, ok in list(checks.items()) + [(name, False) for name in extra]:
        cleaned = _clean_name(name)
        if cleaned is None:
            report["invalid"] = _unavailable(
                "invalid_dependency_name", "invalid dependency name")
            continue
        canon = re.sub(r"[-_.]+", "-", cleaned)
        if any(re.sub(r"[-_.]+", "-", existing) == canon for existing in report):
            report[cleaned] = _unavailable(
                "duplicate_dependency", "duplicate dependency name")
            continue
        if ok is True:
            report[cleaned] = {
                "state": "available", "required": True,
                "reason_code": "ok", "reason": "dependency probe passed",
            }
        else:
            report[cleaned] = _unavailable(
                "dependency_unavailable",
                f"required dependency '{cleaned}' is unavailable")
    return report


def _finding_field(finding: Any, name: str) -> Any:
    try:
        if type(finding) is dict:
            return finding.get(name)
        if isinstance(finding, dict):
            return None
        return getattr(finding, name, None)
    except (KeyboardInterrupt, SystemExit):
        raise
    except BaseException:
        return None


def _origin_key(value: Any) -> str:
    return re.sub(r"[\s\-]+", "_", _canonical_text(value))


def _simulated_flag(value: Any) -> bool:
    # Exact-type only (hostile __eq__ never invoked); any present value
    # that is not an explicit false fails closed to simulated.
    if value is None or value is False:
        return False
    if value is True:
        return True
    if type(value) is int:
        return value != 0
    if type(value) is str:
        return _canonical_text(value) not in ("", "false", "no", "0")
    return True


def finding_evidence_class(finding: Any) -> str:
    """Classify one finding: simulated | verified | recorded_unverified.

    Simulated/synthetic origin (including fullwidth/zero-width shadows
    and synonyms) wins over every other label, including a ``verified``
    status. Verified requires BOTH an observed origin and a verified
    status; anything else is recorded but unverified. Hostile field
    access fails closed to recorded_unverified without echoing caller
    text.
    """
    origin = _origin_key(_finding_field(finding, "evidence_origin"))
    data_source = _origin_key(_finding_field(finding, "data_source"))
    if (
        origin in _SIMULATED_ORIGINS
        or data_source in _SIMULATED_ORIGINS
        or _simulated_flag(_finding_field(finding, "simulated"))
    ):
        return "simulated"
    status = _finding_field(finding, "status")
    if type(status) is not str:
        try:
            status = getattr(status, "value", None)
        except (KeyboardInterrupt, SystemExit):
            raise
        except BaseException:
            status = None
    if origin == "observed" and _canonical_text(status) == "verified":
        return "verified"
    return "recorded_unverified"


def finding_counts(findings: Any) -> dict[str, int]:
    """Status-level counts with simulated findings kept out of verified."""
    counts = {"total": 0, "verified": 0, "simulated": 0,
              "recorded_unverified": 0}
    if type(findings) not in (list, tuple) or len(findings) > _MAX_FINDINGS:
        return counts
    for finding in findings:
        counts["total"] += 1
        counts[finding_evidence_class(finding)] += 1
    return counts


@dataclass(frozen=True, slots=True)
class HealthReport:
    """Readiness receipt; every field is bound in ``__post_init__``.

    ``ok`` is recomputed from exact-True checks, ``checks`` is stored
    as a sanitized copy, ``dependency_reasons`` is recomputed (never
    caller-forged), and evidence class / assurance / timestamp cannot
    be forged into a verified-assurance claim.
    """

    ok: bool
    checks: dict[str, bool]
    generated_at: float
    dependency_reasons: dict[str, dict[str, Any]] = field(default_factory=dict)
    evidence_class: str = EVIDENCE_CLASS
    security_assurance: str = SECURITY_ASSURANCE_NOT_CLAIMED

    def __post_init__(self) -> None:
        checks: dict[str, bool] = {}
        if type(self.checks) is dict and len(self.checks) <= _MAX_CHECKS:
            for name, ok in self.checks.items():
                cleaned = _clean_name(name)
                if cleaned is not None and cleaned not in checks:
                    checks[cleaned] = ok is True
                elif cleaned is not None:
                    checks[cleaned] = False
        object.__setattr__(self, "checks", checks)
        object.__setattr__(self, "ok", bool(checks) and all(checks.values()))
        object.__setattr__(self, "dependency_reasons",
                           dependency_report(checks))
        object.__setattr__(self, "evidence_class", EVIDENCE_CLASS)
        object.__setattr__(self, "security_assurance",
                           SECURITY_ASSURANCE_NOT_CLAIMED)
        ts = self.generated_at
        if type(ts) not in (int, float) or not math.isfinite(ts) or ts < 0:
            object.__setattr__(self, "generated_at", time.time())


class FailClosedHealth:
    __slots__ = ()

    def check(
        self,
        *,
        audit_ok: bool,
        persistence_ok: bool,
        signing_key_ok: bool,
        policy_loaded: bool,
    ) -> HealthReport:
        checks = {
            "audit_integrity": audit_ok,
            "persistence": persistence_ok,
            "signing_key": signing_key_ok,
            "policy": policy_loaded,
        }
        return HealthReport(
            all(v is True for v in checks.values()),
            checks,
            time.time(),
        )
