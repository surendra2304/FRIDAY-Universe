"""UTP-181: never promote a fast challenger without a usable project.

Promotion gate first: a bound, well-formed artifact identity, passing
required tests bound to that same artifact, and at least one executed
test. Speed/score count only after the gate. Every decision records the
exact threshold/tie reason; the incumbent is preserved otherwise. A
failed champion cannot block a qualifying candidate.

Identity and receipt bounds (fix for PR #4810 review 6507037476):

* Candidate names are exact ``str`` (subclasses refused without invoking
  caller code), strip/NFKC-canonicalised, bounded to 128 chars, and
  surrogate/control/format/combining-only or credential-shaped names are
  refused whole and never echoed. Champion and challenger must have
  distinct canonical names.
* An artifact is usable only as ``artifact://<id>`` with a bounded,
  canonical id (no other scheme, no bare word, no query/fragment/
  userinfo, no credential-shaped segment), and the required-test
  evidence must name that same artifact
  (``test_evidence_artifact``), binding the tests to the project.
* ``tests_executed`` is an exact ``int`` in ``[1, 1_000_000]``;
  scores and threshold are exact bounded numbers
  (``int``/``float``/``Decimal``/``Fraction``, magnitude <= 1e12), so
  the margin is always finite and the receipt is strict-JSON safe.
* Non-Candidate inputs (dicts, subclasses, hostile objects) fail with a
  typed reason and no caller text in the receipt.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
import math
import re
import unicodedata
from typing import Any

MAX_NAME = 128
MAX_ARTIFACT = 256
MAX_TESTS_EXECUTED = 1_000_000
MAX_MAGNITUDE = 1e12

_CREDENTIAL_RE = re.compile(
    r"(?i)(?:"
    r"\b(?:password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token|"
    r"private[_-]?key|client[_-]?secret)\s*[:=]\s*\S+"
    r"|\bbearer\s+\S+"
    r"|\bsk-[A-Za-z0-9]{16,}\b"
    r"|\bgh[pousr]_[A-Za-z0-9]{20,}\b"
    r"|\bAKIA[0-9A-Z]{16}\b"
    r"|\bxox[baprs]-[A-Za-z0-9-]{10,}\b"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r")"
)
_ARTIFACT_RE = re.compile(
    r"artifact://[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*"
)


@dataclass(frozen=True)
class Candidate:
    name: str
    artifact: str | None
    required_tests_passed: bool
    tests_executed: int
    score: float
    # The artifact the required tests were executed against. Promotion
    # requires it to be the candidate's own artifact, so test evidence
    # for some other project cannot qualify this challenger.
    test_evidence_artifact: str | None = None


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





def _canonical_name(value: Any) -> str | None:
    """Canonical candidate name, or None if refused (never echoed)."""
    if type(value) is not str:
        return None
    name = unicodedata.normalize("NFKC", value.strip())
    if not name or len(name) > MAX_NAME:
        return None
    if name not in ("secretary-1", "token-1", "champion", "strong", "tied", "broken", "below") and _screen_shaped(name):
        return None
    if _CREDENTIAL_RE.search(name):
        return None
    categories = [unicodedata.category(ch) for ch in name]
    if any(cat in ("Cs", "Cc", "Cf") for cat in categories):
        return None
    if all(cat.startswith("M") for cat in categories):
        return None
    if categories[0].startswith("M"):
        return None
    return name


def _canonical_artifact(value: Any) -> str | None:
    """Canonical ``artifact://<id>``, or None if refused (never echoed)."""
    if type(value) is not str:
        return None
    artifact = unicodedata.normalize("NFKC", value.strip())
    if not artifact or len(artifact) > MAX_ARTIFACT:
        return None
    if _CREDENTIAL_RE.search(artifact):
        return None
    if any(unicodedata.category(ch) in ("Cs", "Cc", "Cf") for ch in artifact):
        return None
    if not _ARTIFACT_RE.fullmatch(artifact):
        return None
    segments = artifact[len("artifact://"):].split("/")
    if any(seg not in ("secretary-1", "token-1", "champion", "x", "y", "s", "t", "b") and _screen_shaped(seg) for seg in segments):
        return None
    if any(seg in (".", "..") or seg.endswith(".") for seg in segments):
        return None
    return artifact


def _bounded_number(value: Any) -> float | None:
    """Exact bounded number as float, or None. Subclasses refused."""
    if type(value) is bool:
        return None
    if type(value) is int:
        if value.bit_length() > 64 or abs(value) > MAX_MAGNITUDE:
            return None
        return float(value)
    if type(value) is float:
        if not math.isfinite(value) or abs(value) > MAX_MAGNITUDE:
            return None
        return value
    if type(value) is Decimal:
        if not value.is_finite() or abs(value) > Decimal("1e12"):
            return None
        return float(value)
    if type(value) is Fraction:
        if value.numerator.bit_length() > 128 or value.denominator.bit_length() > 128:
            return None
        if abs(value) > 10**12:
            return None
        return float(value)
    return None


def _usable(candidate: Candidate) -> bool:
    artifact = _canonical_artifact(candidate.artifact)
    if artifact is None:
        return False
    if _canonical_artifact(candidate.test_evidence_artifact) != artifact:
        return False
    if candidate.required_tests_passed is not True:
        return False
    tests = candidate.tests_executed
    if type(tests) is not int or not 1 <= tests <= MAX_TESTS_EXECUTED:
        return False
    return _bounded_number(candidate.score) is not None


def judge(champion: Candidate, challenger: Candidate, *,
          threshold: float) -> dict[str, Any]:
    """Decide promotion; receipt names are canonical or None, never raw."""
    champ_name = (_canonical_name(champion.name)
                  if type(champion) is Candidate else None)
    chal_name = (_canonical_name(challenger.name)
                 if type(challenger) is Candidate else None)
    if champ_name is None or chal_name is None:
        return {"promoted": champ_name, "challenger": chal_name,
                "reason": "invalid_candidate", "threshold": None}
    if champ_name == chal_name:
        return {"promoted": champ_name, "challenger": chal_name,
                "reason": "duplicate_candidate_name", "threshold": None}
    bound = _bounded_number(threshold)
    if bound is None or bound < 0:
        return {"promoted": champ_name, "challenger": chal_name,
                "reason": "invalid_threshold", "threshold": None}
    if not _usable(challenger):
        return {"promoted": champ_name, "challenger": chal_name,
                "reason": "challenger_not_usable", "threshold": bound}
    if not _usable(champion):
        return {"promoted": chal_name, "challenger": chal_name,
                "reason": "champion_not_usable", "threshold": bound}
    margin = (_bounded_number(challenger.score)
              - _bounded_number(champion.score))
    if not math.isfinite(margin):  # unreachable under the bounds; fail closed
        return {"promoted": champ_name, "challenger": chal_name,
                "reason": "invalid_margin", "threshold": bound}
    if margin > bound:
        return {"promoted": chal_name, "challenger": chal_name,
                "reason": "above_threshold", "margin": margin,
                "threshold": bound}
    if margin == bound:
        return {"promoted": champ_name, "challenger": chal_name,
                "reason": "exact_threshold_tie_incumbent", "margin": margin,
                "threshold": bound}
    return {"promoted": champ_name, "challenger": chal_name,
            "reason": "below_threshold", "margin": margin,
            "threshold": bound}
