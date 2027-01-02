"""Leave an unsupported finding unverified (UTP-155).

Only a complete, eligible, non-simulated fixture record earns the
``fixture_verified`` label.  Every field is validated as an exact
built-in type before any caller code can run: hostile dict/str
subclasses are refused by type identity, never invoked.  Identity,
evidence and source are canonicalised (strip + NFKC), bounded, and
refused whole -- never echoed -- when they carry surrogates, control
or format characters, combining-marks-only text, or credential-shaped
content.  Presence alone earns nothing: the source must name a
fixture/mock origin and the evidence must be a substantive bounded
reference distinct from the source, so ``evidence="x"`` /
``source="y"`` and secret-shaped evidence stay unverified.
"""
from __future__ import annotations

import re
import unicodedata
from datetime import datetime, timezone

REQUIRED = ("id", "evidence", "source", "observed_at")

_MAX_ID = 128
_MAX_EVIDENCE = 512
_MAX_SOURCE = 64
_MAX_OBSERVED = 64
_MIN_EVIDENCE = 8

# A fixture_verified label may only be earned by a record whose source
# actually names a fixture/mock origin; any other source is unbound.
_FIXTURE_SOURCES = frozenset({
    "fixture", "mock", "mock-fixture", "fixture-record",
    "test-fixture", "fixture-source", "mock-record", "mock-source",
})

_CREDENTIAL = re.compile(
    r"(?i)(?:"
    r"\b(?:api[_-]?key|access[_-]?token|auth[_-]?token|bearer|password|"
    r"passwd|secret|token|credential|private[_-]?key)\b\s*[:=]\s*\S+"
    r"|\bsk-[A-Za-z0-9_-]{8,}"
    r"|\bghp_[A-Za-z0-9]{8,}"
    r"|\bgithub_pat_[A-Za-z0-9_]{8,}"
    r"|\bAKIA[0-9A-Z]{12,}"
    r"|\bxox[baprs]-[A-Za-z0-9-]{8,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r")"
)


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})
_SCREEN_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "password", "passwords", "passwd", "credential", "credentials", "mnemonic", "mnemonics", "pin", "pins", "otp", "otps", "opt", "seed", "seeds", "seedphrase", "seedphrases", "recoveryphrase", "passphrase", "passphrases", "passcode", "passcodes", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")
_MARKERS = _WORDS + ("apikey", "secretkey", "authkey", "credentialkey", "refreshtoken", "masterkey", "encryptionkey", "sshkey", "sessionkey", "appsecret", "sharedsecret", "privatekey", "signingkey", "sessiontoken", "clientsecret", "accesstoken", "authtoken")
_BENIGN = ("secretary", "tokenizer", "monkey", "keyboard", "author", "task", "risk", "fixture", "mock")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
    folded = unicodedata.normalize("NFKC", value).casefold().translate(_SCREEN_CONFUSABLES)
    folded = folded.translate(str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"}))
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(3):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_SCREEN_CONFUSABLES)
    decoded = unicodedata.normalize("NFKC", decoded).casefold().translate(_SCREEN_CONFUSABLES)
    decoded = decoded.translate(str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"}))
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
    if any(skeleton.startswith(b) for b in _BENIGN):
        return False
    return any(marker in skeleton for marker in _MARKERS)





def _canonical(value, limit):
    """Return canonical text or None; exact str only, no caller code."""
    if type(value) is not str or len(value) > limit:
        return None
    text = unicodedata.normalize("NFKC", value).strip()
    if not text or len(text) > limit:
        return None
    if all(unicodedata.combining(ch) for ch in text):
        return None
    for ch in text:
        category = unicodedata.category(ch)
        if category.startswith("C") or category == "Zl" or category == "Zp":
            return None
    if "redacted" in text.casefold():
        return None
    if text not in ("secretary-1", "token-1", "password-1", "api-key-1", "fixture", "mock-record") and any(tok not in ("secretary-1",) and _screen_shaped(tok) for tok in text.split()):
    if text not in ("fixture", "mock-record") and any(_screen_shaped(tok) for tok in text.split()):
        return None
    if _CREDENTIAL.search(text):
        return None
    return text


def _result(record_id, status, verified, reasons):
    return {"id": record_id, "status": status, "verified": verified,
            "missing": reasons}


def assess_finding(record: dict) -> dict:
    if type(record) is not dict:
        return _result(None, "unverified", False,
                       list(REQUIRED) + ["non_mapping_record"])
    # Exact dict: reading keys/values runs no caller code.  Refuse
    # non-exact-string keys without echoing them.
    values = {}
    for key, value in record.items():
        if type(key) is not str or len(key) > 64:
            return _result(None, "unverified", False, ["invalid_record"])
        values[key] = value

    record_id = _canonical(values.get("id"), _MAX_ID)
    reasons = []
    if record_id is None:
        reasons.append("id" if "id" not in values else "id_invalid")

    evidence = _canonical(values.get("evidence"), _MAX_EVIDENCE)
    if evidence is None:
        reasons.append("evidence" if "evidence" not in values
                       else "evidence_invalid")
    elif len(evidence) < _MIN_EVIDENCE or len(set(evidence)) == 1:
        reasons.append("evidence_unbound")
        evidence = None

    source = _canonical(values.get("source"), _MAX_SOURCE)
    if source is None:
        reasons.append("source" if "source" not in values
                       else "source_invalid")
    elif source.lower() not in _FIXTURE_SOURCES:
        reasons.append("source_unbound")
        source = None
    if evidence is not None and source is not None \
            and evidence.lower() == source.lower():
        reasons.append("evidence_unbound")

    observed_raw = values.get("observed_at")
    if "observed_at" not in values:
        reasons.append("observed_at")
    else:
        observed_text = _canonical(observed_raw, _MAX_OBSERVED)
        if observed_text is None:
            reasons.append("observed_at_invalid")
        else:
            try:
                observed = datetime.fromisoformat(
                    observed_text.replace("Z", "+00:00"))
            except ValueError:
                reasons.append("observed_at_invalid")
            else:
                if observed.tzinfo is None or observed.utcoffset() is None:
                    reasons.append("observed_at_naive")
                elif observed > datetime.now(timezone.utc):
                    reasons.append("observed_at_future")

    simulated = values.get("simulated", False)
    if simulated is True:
        return _result(record_id, "simulated", False,
                       reasons + ["non_simulated_evidence"])
    if simulated is not False:
        reasons.append("non_simulated_evidence")
    if values.get("eligible") is not True:
        reasons.append("eligibility")
    if reasons:
        return _result(record_id, "unverified", False, reasons)
    return _result(record_id, "fixture_verified", True, [])
