"""UTP-064: interval coverage from observed outcomes only.

Coverage is computed exclusively from records that carry an observed
outcome. Unresolved records (observed is None) are excluded and never
scored; the forecast value is never substituted as its own observed
outcome. With zero eligible observations the report is
``insufficient_data`` — unknown coverage is never labelled as zero
observed misses or 0% coverage.

Validation: lower/upper/observed must be finite real numbers. Bool,
NaN, inf, malformed (str/list/dict/etc.) and oversized values are
invalid: the record is unresolved/excluded, never eligible, and never
crashes the report. Comparisons are exact: int/float/Decimal/Fraction
values are converted to ``Fraction`` without float rounding, so a
Decimal/Fraction outcome infinitesimally outside the interval is
never flipped to covered by float precision.

Alias semantics (explicit): ``observed``/``observed_value``,
``lower``/``range_lower`` and ``upper``/``range_upper`` are aliases.
If both spellings are present they must agree exactly; conflicting
aliases make the record unresolved — neither spelling silently
shadows the other. Identical aliases count once.

Duplicate semantics (explicit): each list entry is one observation
record. A repeated record is counted per occurrence; callers that
want deduplication must deduplicate before calling.

Provenance is a short human label, never a credential: credential-
shaped provenance (known key/token shapes or a long token-like
string) is refused as ``invalid_request`` and never echoed.
"""

from __future__ import annotations

import math
import re
import unicodedata
from decimal import Decimal
from fractions import Fraction
from typing import Any, Iterable, Mapping

_MAX_ABS = 10 ** 308
_MAX_FRACTION_BITS = 8192
_MAX_DECIMAL_DIGITS = 2000

_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Ѕ": "s", "І": "i", "Ј": "j", "Ѐ": "e", "Ѝ": "i", "ѕ": "s", "ꜱ": "s", "ᴇ": "e", "ᴄ": "c", "ʀ": "r", "ᴛ": "t", "ᴀ": "a", "ᴏ": "o", "ᴋ": "k", "ᴘ": "p", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w", "Ꮪ": "s", "Ꭼ": "e", "Ꮯ": "c", "Ꭱ": "r", "Ꭲ": "t", "Ꭺ": "a", "Ꭴ": "u", "Ꮒ": "h", "υ": "u", "ω": "o", "ս": "u", "օ": "o", "ա": "a", "ե": "e", "ո": "n", "հ": "h", "տ": "t"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive", "redacted", "passphrase", "passcode")


def _credential_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(32):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    # Userinfo / bare colon credential identities (admin:hunter2,
    # https://user:pass@host/x, spaced/percent/fullwidth variants
    # already decoded/NFKC-folded above) must never be echoed.
    probe = decoded.strip()
    if re.search(r"[^\s/@:]+:[^\s/@]+@", probe):
        return True
    if re.fullmatch(r"[^\s:/@]+\s*:\s*[^\s:/@]+", probe):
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
    if any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS):
        return True
    # Compact suffix compounds: refreshtoken-1, masterkey-1,
    # appsecret-1, sessionkey-1 etc. Benign -key words excluded.
    if "=" in decoded:
        left = "".join(seg for seg in re.split(r"[^a-z0-9]+", decoded.split("=", 1)[0].casefold()) if seg)
        if re.search(r"(secret|token|key|auth|password|passwd|credential|pwd|passphrase|passcode)s?$", left):
            return True
    benign = ("monkey", "donkey", "turkey", "hockey", "keyboard",
              "secretary", "tokenizer", "author", "task", "risk")
    if not re.fullmatch(r"(monkey|donkey|turkey|hockey|keyboard|secretary|tokenizer|author|task|risk)\d*", skeleton) and re.search(
            r"(secret|secrets|token|tokens|key|keys|auth|auths|password|passwd|credential|credentials|pwd|pwds|passphrase|passphrases|passcode|passcodes)\d*$",
            skeleton):
        return True
    # Spaced-letter / split-token assignments: s e c r e t = ...
    if ("=" in decoded or sum(1 for seg in segments if len(seg) == 1) >= 4) and any(
            word in skeleton for word in ("secret", "token", "password", "credential", "apikey", "auth")):
        return True
    return False





def _exact_real(value: Any) -> Fraction | None:
    """Exact finite real as Fraction, or None if invalid/oversized."""
    if type(value) is int:
        if abs(value) > _MAX_ABS:
            return None
        return Fraction(value)
    if type(value) is float:
        if not math.isfinite(value) or abs(value) > 1e308:
            return None
        return Fraction(value)
    if type(value) is Decimal:
        if not value.is_finite():
            return None
        _sign, digits, exponent = value.as_tuple()
        if len(digits) > _MAX_DECIMAL_DIGITS:
            return None
        if value != 0 and value.adjusted() > 308:
            return None
        if isinstance(exponent, int) and exponent < -_MAX_DECIMAL_DIGITS:
            return None
        result = Fraction(value)
        return result if abs(result) <= _MAX_ABS else None
    if type(value) is Fraction:
        if (value.numerator.bit_length() > _MAX_FRACTION_BITS
                or value.denominator.bit_length() > _MAX_FRACTION_BITS):
            return None
        return value if abs(value) <= _MAX_ABS else None
    return None


def _provenance_ok(provenance: Any) -> bool:
    if type(provenance) is not str:
        return False
    if provenance != provenance.strip() or not provenance.strip():
        return False
    if len(provenance) > 512 or not provenance.isascii():
        return False
    if any(unicodedata.category(ch).startswith("C") for ch in provenance):
        return False
    try:
        provenance.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return not _credential_shaped(provenance) and not re.search(r"[A-Za-z0-9+/=_-]{32,}", provenance)


def _aliased(record: dict, primary: str, alias: str) -> tuple[bool, Any]:
    """(ok, value): both spellings present must agree exactly."""
    has_primary = primary in record
    has_alias = alias in record
    if has_primary and has_alias:
        a, b = record[primary], record[alias]
        exact_a, exact_b = _exact_real(a), _exact_real(b)
        if exact_a is not None and exact_b is not None:
            return (exact_a == exact_b), a
        # Non-numeric on either side: agreement only if identical type
        # and value (e.g. both None = unresolved either way).
        if type(a) is type(b) and type(a) in (str, bytes, bool, type(None)):
            return (a == b), a
        return False, None
    if has_primary:
        return True, record[primary]
    if has_alias:
        return True, record[alias]
    return True, None


def interval_coverage_report(
    records: Iterable[Mapping[str, Any]],
    *,
    interval_level_pct: float = 90,
    provenance: str = "observed_outcomes_only",
) -> dict[str, Any]:
    """Coverage report over forecast records.

    Each record: ``lower``, ``upper``, optional ``prediction``, and
    ``observed`` (None/missing = unresolved, excluded). Replay of the
    same inputs yields an identical report (pure function). Invalid
    records are unresolved/excluded and never crash the report.
    Alias and duplicate semantics are stated in the module docstring.
    """
    level_exact = _exact_real(interval_level_pct)
    if (level_exact is None or not 0 < level_exact < 100
            or not _provenance_ok(provenance)):
        return {"status": "invalid_request", "eligible_observed": 0,
                "covered": 0, "unresolved": 0, "coverage_fraction": None,
                "coverage_pct": None, "interval_level_pct": None,
                "provenance": None,
                "summary": "Invalid interval level or provenance."}
    provenance = re.sub(r"[-_.]+", "-", unicodedata.normalize("NFKC", provenance).casefold())
    level = float(level_exact)
    eligible = 0
    covered = 0
    unresolved = 0
    if type(records) is not list or len(records) > 100000:
        return {"status": "invalid_request", "eligible_observed": 0,
                "covered": 0, "unresolved": 0, "coverage_fraction": None,
                "coverage_pct": None, "interval_level_pct": None,
                "provenance": None, "summary": "Invalid records."}
    for record in records:
        if type(record) is not dict:
            unresolved += 1
            continue
        try:
            record = dict(record.items())
        except BaseException:
            unresolved += 1
            continue
        ok_obs, observed_raw = _aliased(record, "observed", "observed_value")
        ok_lo, lower_raw = _aliased(record, "lower", "range_lower")
        ok_hi, upper_raw = _aliased(record, "upper", "range_upper")
        observed = _exact_real(observed_raw) if ok_obs else None
        lower = _exact_real(lower_raw) if ok_lo else None
        upper = _exact_real(upper_raw) if ok_hi else None
        if observed is None or lower is None or upper is None or lower > upper:
            unresolved += 1
            continue
        eligible += 1
        if lower <= observed <= upper:
            covered += 1
    if eligible == 0:
        return {
            "status": "insufficient_data",
            "eligible_observed": 0,
            "covered": 0,
            "unresolved": unresolved,
            "coverage_fraction": None,
            "coverage_pct": None,
            "interval_level_pct": level,
            "provenance": provenance,
            "summary": (
                "Insufficient data: no eligible observed outcomes, so "
                f"{level}% interval coverage is unknown "
                "(not zero observed misses)."
            ),
        }
    fraction = covered / eligible
    return {
        "status": "measured",
        "eligible_observed": eligible,
        "covered": covered,
        "unresolved": unresolved,
        "coverage_fraction": fraction,
        "coverage_pct": fraction * 100,
        "interval_level_pct": level,
        "provenance": provenance,
        "summary": (
            f"{covered} of {eligible} observed outcomes fell inside the "
            f"{level}% interval ({fraction * 100:.4g}% "
            f"coverage, provenance: {provenance})."
        ),
    }
