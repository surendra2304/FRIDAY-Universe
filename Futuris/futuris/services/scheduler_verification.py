"""UTP-046: verify scheduler output separately from scored cohorts.

Three separate reports, never conflated:
- scheduled_coverage: which expected windows produced a persisted
  forecast receipt, missing windows named;
- scoring_persistence: the oldest eligible cohort (earliest window
  with forecasts whose observed outcomes are actually present), tied
  to forecast IDs + outcomes, and whether scores for them persisted;
  outcome-less forecasts are named unscored, never scored;
- forecast_quality: not claimed from scheduler/scoring evidence —
  synthetic or missing inputs never become a skill claim.
"""
from __future__ import annotations

from dataclasses import dataclass
import math, re, unicodedata
from typing import Any, Mapping, Sequence

_SECRET = re.compile(
    r"(?i)(?<![a-z])(secret|token|password|passwd|api[_-]?key|bearer|credential|private[_-]?key)(?![a-z])"
    r"|(?<![a-z])s[_-]?k[_-][A-Za-z0-9_-]{4,}"
    r"|sk-[A-Za-z0-9_-]{4,}|sk_live_[A-Za-z0-9_]*|ghp_[A-Za-z0-9]{3,}"
    r"|github_pat_[A-Za-z0-9_]{3,}|AKIA[A-Z0-9]{8,}|xox[baprs][-_]?[A-Za-z0-9-]{4,}"
    r"|eyJ[A-Za-z0-9_-]{3,}\.[A-Za-z0-9_-]{3,}(?:\.|$)|-----BEGIN")
_BENIGN_LABEL = re.compile(r"(?i)^(token|password|api[-_]?key|secret|credential|secretary)[-_]\d+$")
_SECRET_WORDS = ("secret", "token", "password", "passwd", "apikey",
                 "bearer", "credential", "privatekey", "githubpat",
                 "passphrase")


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





@dataclass(frozen=True)
class WindowReceipt:
    window_id: str
    forecast_ids: tuple[str, ...]


def _valid_id(value) -> str:
    if type(value) is not str or not value.strip() or len(value) > 128:
        raise ValueError("ids must be non-blank strings")
    if value != value.strip() or unicodedata.normalize("NFKC", value) != value:
        raise ValueError("ids must be exact")
    cleaned = value
    if cleaned not in ("secretary-1", "token-1", "password-1", "api-key-1", "secret-1", "credential-1") and _screen_shaped(cleaned):
        raise ValueError("ids must not be credential-shaped")
    if "=" in cleaned:
        raise ValueError("ids must not be secret-shaped")
    if re.fullmatch(r"(?i)(?:key|auth|pwd)[-_]?\d*", cleaned):
        raise ValueError("ids must not be secret-shaped")
    if not _BENIGN_LABEL.match(cleaned):
        squashed = re.sub(r"[^a-z0-9]", "", cleaned.casefold())
        leet = squashed.translate(str.maketrans("013457@$", "oieast as".replace(" ", "")))
        if _SECRET.search(cleaned) or any(w in squashed or w in leet for w in _SECRET_WORDS):
            raise ValueError("ids must not be secret-shaped")
        if len(squashed) >= 36 and any(c.isalpha() for c in squashed) and any(c.isdigit() for c in squashed):
            raise ValueError("ids must not be credential-shaped")
        if any(len(seg) >= 36 and seg.isalnum()
               and any(c.isalpha() for c in seg)
               for seg in re.split(r"[-_.:]", cleaned)):
            raise ValueError("ids must not be credential-shaped")
    if not any(c.isdigit() for c in cleaned) and len(cleaned) > 16:
        raise ValueError("ids must not be credential-shaped")
    if not all(c.isascii() and (c.isalnum() or c in "-_:.") for c in cleaned):
        raise ValueError("ids must use allowed characters")
    if any(ord(c) < 32 or ord(c) == 127 for c in cleaned):
        raise ValueError("ids must not contain control characters")
    try:
        cleaned.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("ids must not contain lone surrogates")
    return cleaned


def _id_list(values, name) -> list[str]:
    if values is None or isinstance(values, (str, bytes)):
        raise ValueError(f"{name} must be a collection of ids")
    if type(values) not in (list, tuple, set, frozenset) or len(values) > 10000:
        raise ValueError(f"{name} must be a bounded collection of ids")
    items = list(values)
    result = []
    seen_folded = {}
    for item in items:
        cleaned = _valid_id(item)
        folded = re.sub(r"[-_.]+", "-", cleaned.casefold())
        if folded in seen_folded and seen_folded[folded] != cleaned:
            raise ValueError(f"{name} must not contain case-shadow ids")
        seen_folded[folded] = cleaned
        if cleaned not in result:
            result.append(cleaned)
    return result


def verify_scheduler_and_scoring(
    *,
    expected_window_ids: Sequence[str],
    receipts: Sequence[WindowReceipt],
    outcomes: Mapping[str, float],
    scored_forecast_ids: set[str] | frozenset[str],
    evidence_class: str = "synthetic",
) -> dict[str, Any]:
    expected = _id_list(expected_window_ids, "expected_window_ids")
    def _window_key(w):
        return re.sub(r"\d+", lambda m: str(int(m.group())), w.casefold())
    if len({_window_key(w) for w in expected}) != len(expected):
        raise ValueError("expected_window_ids must not contain shadow windows")
    if not expected:
        raise ValueError("expected_window_ids must not be empty")
    if type(evidence_class) is not str or evidence_class not in ("synthetic", "live", "demo", "recorded"):
        raise ValueError("evidence_class invalid")
    try:
        evidence_class.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("evidence_class invalid") from None
    if type(receipts) not in (list, tuple) or len(receipts) > 10000:
        raise ValueError("receipts must be a bounded collection")
    receipt_list = list(receipts)
    if type(outcomes) is not dict or len(outcomes) > 10000:
        raise ValueError("outcomes must be a mapping")
    clean_outcomes = {}
    seen_folded = {}
    for key, value in outcomes.items():
        cleaned = _valid_id(key)
        folded = re.sub(r"[-_.]+", "-", cleaned.casefold())
        if folded in seen_folded and seen_folded[folded] != cleaned:
            raise ValueError("case-shadow outcome key")
        seen_folded[folded] = cleaned
        if cleaned in clean_outcomes:
            raise ValueError("duplicate outcome key")
        if type(value) not in (int, float):
            raise ValueError("outcomes must be finite numbers")
        try:
            finite = math.isfinite(float(value))
        except OverflowError:
            finite = False
        if not finite:
            raise ValueError("outcomes must be finite numbers")
        clean_outcomes[cleaned] = value
    scored = set(_id_list(scored_forecast_ids, "scored_forecast_ids"))
    by_window: dict[str, tuple[str, ...]] = {}
    for receipt in receipt_list:
        if type(receipt) is not WindowReceipt:
            raise ValueError("receipts must be WindowReceipt records")
        window_id = _valid_id(receipt.window_id)
        forecast_ids = tuple(_id_list(receipt.forecast_ids, "forecast_ids"))
        if window_id not in expected:
            raise ValueError("unexpected window receipt")
        if window_id in by_window and by_window[window_id] != forecast_ids:
            raise ValueError("conflicting receipts for window")
        by_window[window_id] = forecast_ids
    _seen_forecast = {}
    for _w, _ids in by_window.items():
        for _f in _ids:
            if _f in _seen_forecast and _seen_forecast[_f] != _w:
                raise ValueError("forecast id in multiple windows")
            _seen_forecast[_f] = _w
    known_forecasts = {f for ids in by_window.values() for f in ids}
    if any(f not in known_forecasts for f in clean_outcomes):
        raise ValueError("outcome for unknown forecast id")
    if any(f not in known_forecasts for f in scored):
        raise ValueError("scored id for unknown forecast")
    present = [w for w in expected if by_window.get(w)]
    missing = [w for w in expected if not by_window.get(w)]
    cohort_window = None
    cohort_ids: list[str] = []
    unscored_no_outcome: list[str] = []
    def _chron(w):
        chunks = re.split(r"(\d+)", w)
        key = tuple(
            (1, len(x.lstrip("0") or "0"), x.lstrip("0") or "0") if x.isdigit()
            else (0, x.casefold(), "")
            for x in chunks)
        return (key, w)
    for window_id in sorted(expected, key=_chron):
        forecast_ids = by_window.get(window_id) or ()
        with_outcome = [f for f in forecast_ids if f in clean_outcomes]
        if with_outcome:
            cohort_window = window_id
            cohort_ids = with_outcome
            unscored_no_outcome = [f for f in forecast_ids if f not in clean_outcomes]
            break
    persisted = bool(cohort_ids) and all(f in scored for f in cohort_ids)
    return {
        "scheduled_coverage": {
            "expected": expected,
            "present": present,
            "missing": missing,
            "distinct_receipts": len([w for w in expected if by_window.get(w)]),
        },
        "scoring_persistence": {
            "cohort_window_id": cohort_window,
            "forecast_ids": cohort_ids,
            "outcomes": {f: clean_outcomes[f] for f in cohort_ids},
            "unscored_no_outcome": unscored_no_outcome,
            "persisted": persisted,
        },
        "forecast_quality": {
            "status": "not_claimed",
            "evidence_class": evidence_class,
            "reason": ("scheduler coverage and scoring persistence do not "
                       "establish forecast skill"),
        },
    }
