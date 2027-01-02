"""UTP-019: forecasting accuracy measured apart from scoring-job success.

Versioned synthetic holdout fixture only. A scoring job that merely
ran is not predictive quality: with no eligible observed outcomes the
report is insufficient_evidence with unknown scores. Eligible binary
forecasts are scored per horizon with Brier score and delta to the
fixed reference forecast; unresolved and invalid records are excluded
from scores and counted in coverage. An unresolved record later
resolved with identical forecast fields is superseded by the resolved
record. Duplicate forecast IDs with conflicting values invalidate the
report instead of being scored.

Identity fields (holdout version, forecast ID, horizon) must be exact
bounded strings that are UTF-8 encodable and free of control or
secret-shaped text; invalid identities are never echoed. Hostile
iterables, mappings, and string subclasses produce typed reports or
invalid-record counts, never raw exceptions; KeyboardInterrupt and
other BaseExceptions propagate, never swallowed into a typed report.
"""

from __future__ import annotations

import math
import re
import unicodedata
from typing import Any, Iterable, Mapping

MIN_SKILL_SAMPLE = 5
MAX_VERSION_LENGTH = 256
MAX_ID_LENGTH = 256
MAX_HORIZON_LENGTH = 64
MAX_RECORDS = 100_000

_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Ѕ": "s", "І": "i", "Ј": "j", "Ѐ": "e", "Ѝ": "i", "ѕ": "s", "ꜱ": "s", "ᴇ": "e", "ᴄ": "c", "ʀ": "r", "ᴛ": "t", "ᴀ": "a", "ᴏ": "o", "ᴋ": "k", "ᴘ": "p", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w", "Ꮪ": "s", "Ꭼ": "e", "Ꮯ": "c", "Ꭱ": "r", "Ꭲ": "t", "Ꭺ": "a", "Ꭴ": "u", "Ꮒ": "h", "υ": "u", "ω": "w", "ս": "u", "օ": "o", "ա": "a", "ե": "e", "ո": "n", "հ": "h", "տ": "t", "Ꮧ": "a", "ꭰ": "a", "Υ": "u", "υ": "u", "Ω": "o", "ω": "o"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive", "passphrase", "passcode", "seedphrase", "otp", "mnemonic", "pin", "recoveryphrase", "seed", "session", "sessions", "cookie", "cookies", "jwt", "vault", "vaults", "keystore", "keystores", "mfa", "private", "recovery", "signing", "master", "passkey", "passkeys", "accesskey", "accesskeys", "hmac", "salt", "salts", "nonce", "nonces", "sso", "cert", "certs", "certificate", "certificates", "login", "logins", "username", "usernames", "pass", "cipher", "ciphers", "encryption", "kerberos", "saml", "gpg")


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
    # userinfo / colon credential identities, never echoed; digit:digit
    # (time-like) stays benign.
    if re.search(r"[^\s/@:]+:[^\s/@]+@", decoded):
        return True
    if re.search(r"(?<![0-9])[a-z0-9._%+-]+:(?![0-9](?:[^0-9]|$))[^\s:]+", decoded.casefold()):
        return True
    # leet-fold for screening only (s3cret, p455word, t0ken)
    decoded = decoded.translate(str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "8": "b", "@": "a", "$": "s"}))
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
    if "=" in decoded:
        left = "".join(seg for seg in re.split(r"[^a-z0-9]+", decoded.split("=", 1)[0].casefold()) if seg)
        if re.search(r"(secret|token|key|auth|password|passwd|credential|pwd|passphrase|passcode)s?$", left):
            return True
    if re.match(r"(credential|token|secret|password|passwd|auth|apikey|seedphrase|otp|mnemonic|pin|recoveryphrase|session|cookie|jwt|vault|keystore|mfa|private|recovery|signing|master|passkey)[a-z]", skeleton) and not skeleton.startswith(("tokenizer", "secretary", "author", "mastermind", "passport")):
        return True
    benign = ("monkey", "donkey", "turkey", "hockey", "keyboard",
              "secretary", "tokenizer", "author", "task", "risk")
    if not skeleton.startswith(benign) and re.search(
            r"(secret|secrets|token|tokens|key|keys|auth|auths|password|passwd|credential|credentials|pwd|pwds|passphrase|passphrases|passcode|passcodes|seedphrase|seedphrases|otp|otps|mnemonic|mnemonics|pin|pins|recoveryphrase|seed|session|sessions|cookie|cookies|jwt|vault|vaults|keystore|keystores|mfa|private|recovery|signing|master|passkey|passkeys)\d*$",
            skeleton):
        return True
    if ("=" in decoded or sum(1 for seg in segments if len(seg) == 1) >= 4) and any(
            word in skeleton for word in ("secret", "token", "password", "credential", "apikey", "auth", "session", "cookie", "jwt", "vault", "keystore", "mfa")):
        return True
    # Affixed credential forms (mysession-1, xsessiony-1, totp-1,
    # 2fa-1) refused whole; benign lookalikes scrubbed first so
    # secretary/tokenizer/monkey/keyboard/author/task/risk stay kept.
    if any(seg in ("totp", "2fa") for seg in
           re.split(r"[^a-z0-9]+", decoded.casefold())):
        return True
    scrubbed = skeleton
    for benign_word in ("secretary", "tokenizer", "monkey", "donkey",
                        "turkey", "hockey", "keyboard", "author",
                        "mastermind", "passport", "task", "risk"):
        scrubbed = scrubbed.replace(benign_word, "")
    if any(marker in scrubbed for marker in (
            "session", "cookie", "private", "recovery", "signing",
            "master", "mnemonic", "seedphrase", "passkey", "jwt",
            "vault", "keystore", "auth", "token", "secret",
            "credential", "totp", "password", "passwd",
            "passphrase", "passcode", "accesskey", "hmac",
            "nonce", "certificate", "login", "username",
            "cipher", "encryption", "kerberos", "saml")):
        return True
    return False



def _clean_identity(value: Any, max_length: int) -> str | None:
    """Return a normalized identity, or None if it must not be used/echoed."""
    if type(value) is not str:
        return None
    try:
        cleaned = value.strip()
        if not cleaned or len(cleaned) > max_length:
            return None
        cleaned.encode("utf-8")
    except Exception:
        return None
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in cleaned):
        return None
    if not any(unicodedata.category(ch).startswith(("L", "N")) for ch in cleaned):
        return None
    if _credential_shaped(cleaned):
        return None
    return cleaned


def _probability(value: Any) -> float | None:
    if type(value) not in (int, float):
        return None
    try:
        number = float(value)
    except Exception:
        return None
    if not math.isfinite(number) or not 0.0 <= number <= 1.0:
        return None
    return number


def _report(status: str, version: str | None, **extra: Any) -> dict[str, Any]:
    report: dict[str, Any] = {
        "status": status,
        "holdout_version": version,
        "sample_count": 0,
        "unresolved_count": 0,
        "invalid_count": 0,
        "duplicate_count": 0,
        "superseded_count": 0,
        "coverage": None,
        "skill_claimed": False,
        "horizons": {},
    }
    report.update(extra)
    return report


def score_holdout(records: Iterable[Any], *,
                  holdout_version: str = "fixture-v1") -> dict[str, Any]:
    """Score a versioned binary-forecast holdout by horizon."""
    version = _clean_identity(holdout_version, MAX_VERSION_LENGTH)
    if version is None:
        return _report("invalid_holdout_version", None)

    if records is None or type(records) in (str, bytes) \
            or isinstance(records, Mapping):
        return _report("invalid_records", version, invalid_count=1)
    else:
        try:
            iterator = iter(records)
        except Exception:
            return _report("invalid_records", version, invalid_count=1)

    seen: dict[str, tuple[Any, ...]] = {}
    eligible: list[dict[str, Any]] = []
    unresolved = 0
    invalid = 0
    duplicates = 0
    superseded = 0
    processed = 0

    while True:
        try:
            record = next(iterator)
        except StopIteration:
            break
        except Exception:
            return _report(
                "invalid_records", version,
                unresolved_count=unresolved,
                invalid_count=invalid + 1,
                duplicate_count=duplicates,
                superseded_count=superseded,
            )
        processed += 1
        if processed > MAX_RECORDS:
            return _report(
                "invalid_records", version,
                unresolved_count=unresolved,
                invalid_count=invalid + 1,
                duplicate_count=duplicates,
                superseded_count=superseded,
            )
        if not isinstance(record, Mapping):
            invalid += 1
            continue
        try:
            raw_id = record.get("forecast_id")
            raw_horizon = record.get("horizon")
            raw_probability = record.get("probability")
            raw_reference = record.get("reference_probability")
            outcome = record.get("outcome")
        except Exception:
            invalid += 1
            continue
        forecast_id = _clean_identity(raw_id, MAX_ID_LENGTH)
        _horizon = _clean_identity(raw_horizon, MAX_HORIZON_LENGTH)
        horizon = (re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKC", _horizon).translate(_CONFUSABLES).casefold())
                   if _horizon is not None else None) or None
        probability = _probability(raw_probability)
        reference = _probability(raw_reference)
        if forecast_id is None or horizon is None \
                or probability is None or reference is None \
                or not (outcome is None or type(outcome) is int
                        and outcome in (0, 1)):
            invalid += 1
            continue

        signature = (horizon, probability, reference, outcome)
        # Compact/separated shadow canonicalises to one identity:
        # ab1 = a-b1 = a_b1 = a.b1, accent shadows fold too.
        _shadow_src = "".join(
            ch for ch in unicodedata.normalize(
                "NFKD", unicodedata.normalize("NFKC", forecast_id)
                .translate(_CONFUSABLES))
            if not unicodedata.combining(ch))
        shadow_id = re.sub(r"[^a-z0-9]+", "", _shadow_src.casefold())
        prior = seen.get(shadow_id)
        if prior is not None:
            if prior == signature:
                duplicates += 1
                continue
            # Supersession: identical forecast, unresolved -> resolved.
            if prior[:3] == signature[:3] and prior[3] is None \
                    and outcome is not None:
                seen[shadow_id] = signature
                unresolved -= 1
                superseded += 1
                eligible.append({
                    "horizon": horizon,
                    "probability": probability,
                    "reference_probability": reference,
                    "outcome": outcome,
                })
                continue
            # A stale unresolved replay after resolution is a duplicate,
            # never a reason to un-resolve or invalidate the forecast.
            if prior[:3] == signature[:3] and prior[3] is not None \
                    and outcome is None:
                duplicates += 1
                continue
            return _report(
                "invalid_duplicate", version,
                forecast_id=forecast_id,
                unresolved_count=unresolved,
                invalid_count=invalid,
                duplicate_count=duplicates,
                superseded_count=superseded,
            )
        seen[shadow_id] = signature
        if outcome is None:
            unresolved += 1
            continue
        eligible.append({
            "horizon": horizon,
            "probability": probability,
            "reference_probability": reference,
            "outcome": outcome,
        })

    total_valid = len(eligible) + unresolved
    coverage = (len(eligible) / total_valid) if total_valid else None
    if not eligible:
        return _report(
            "insufficient_evidence", version,
            unresolved_count=unresolved,
            invalid_count=invalid,
            duplicate_count=duplicates,
            superseded_count=superseded,
            coverage=coverage,
        )

    horizons: dict[str, dict[str, Any]] = {}
    for horizon in sorted({r["horizon"] for r in eligible}):
        rows = [r for r in eligible if r["horizon"] == horizon]
        brier = sum((r["probability"] - r["outcome"]) ** 2
                    for r in rows) / len(rows)
        reference_brier = sum(
            (r["reference_probability"] - r["outcome"]) ** 2
            for r in rows) / len(rows)
        delta = reference_brier - brier
        horizons[horizon] = {
            "sample_count": len(rows),
            "brier_score": brier,
            "reference_brier_score": reference_brier,
            "delta_to_baseline": delta,
            "skill_sample_minimum": MIN_SKILL_SAMPLE,
            "skill_claimed": delta > 0
            and len(rows) >= MIN_SKILL_SAMPLE,
        }
    return _report(
        "measured", version,
        sample_count=len(eligible),
        unresolved_count=unresolved,
        invalid_count=invalid,
        duplicate_count=duplicates,
        superseded_count=superseded,
        coverage=coverage,
        skill_claimed=all(h["skill_claimed"] for h in horizons.values()),
        horizons=horizons,
    )
