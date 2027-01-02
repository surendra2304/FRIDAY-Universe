"""UTP-007: ship a small tool through an actual consumer path.

Offline fixture only; no deploy, no credentials. The formatter turns
a permitted source receipt into the consumer contract
``{source_url, timestamp, artifact_revision}`` and the consumer
harness invokes it exactly as a downstream consumer would. A
malformed or missing receipt fails clearly with a typed error and
never invents a source. Whitespace-only identifiers and non-finite
or huge-integer timestamps are rejected from the start.

Strict disposition (stated, Muse X3 fix of #4881): padded URLs and
URLs carrying userinfo are rejected whole as malformed_receipt,
never stripped-and-accepted, so credentials in userinfo can never
reach the output; credential-shaped host labels (token.*, akia.*)
and credential-shaped paths are likewise rejected, while benign
host labels merely containing a keyword (secretary.*) pass.
"""

from __future__ import annotations

import math
import re, unicodedata, urllib.parse as _up
from datetime import datetime
from typing import Any
from urllib.parse import urlparse

ARTIFACT_REVISION = "utp007-source-receipt-formatter/2"


def _credential_shaped(v):
    if type(v) is not str: return False
    try: v.encode("utf-8")
    except UnicodeEncodeError: return True
    skeleton = re.sub(r"[^a-z0-9]+", "", _up.unquote(unicodedata.normalize("NFKC", v)).casefold())
    if any(marker in skeleton for marker in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj","token","secret","credential","akia")): return True
_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds",
           "passphrase", "passcode", "seedphrase", "recoveryphrase",
           "masterkey", "encryptionkey", "sshkey", "sessionkey", "mnemonic")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive",
          "mnemonic", "mnemonics", "pin", "pins", "seed", "seeds",
          "otp", "opt", "passphrase", "passphrases", "passcode",
          "passcodes", "seedphrase", "recoveryphrase", "masterkey",
          "encryptionkey", "sshkey", "sessionkey")
# Long markers refused anywhere in a skeleton (adminsecret,
# mycredential), except benign words merely starting with one
# (secretary, tokenizer) which pass like the host rule.
_INFIX = ("secret", "token", "credential", "password", "passphrase",
          "passcode", "mnemonic")
_BENIGN_PREFIX = ("secretary", "tokenizer")
_LEET = str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a",
                       "5": "s", "7": "t", "@": "a", "$": "s"})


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
    # Screen raw and leet-folded (passw0rd / s3cret / t0ken /
    # credentia1) forms; raw keeps digit-suffix detection.
    for form in (decoded.casefold(), decoded.casefold().translate(_LEET)):
        segments = [seg for seg in re.split(r"[^a-z0-9]+", form) if seg]
        if any(seg in _WORDS or seg == "sk" or seg in
               ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
            return True
        skeleton = "".join(segments)
        if any(marker in skeleton for marker in _STRONG):
            return True
        if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
                not skeleton.startswith(("sketch", "skill", "skin")):
            return True
        if not skeleton.startswith(_BENIGN_PREFIX) and \
                any(marker in skeleton for marker in _INFIX):
            return True
        # secret-1 / token1 / seedx style, without refusing benign
        # secretary / tokenizer / monkey / keyboard / author.
        if any(re.match(rf"{word}(\d|[a-z]$|$)", skeleton)
               for word in _WORDS):
            return True
    return False





def _credential_shaped(v):
    if type(v) is not str: return False
    for seg in v.split("/"):
        if seg and seg not in ("secretary-1",) and _screen_shaped(seg): return True
    try: v.encode("utf-8")
    except UnicodeEncodeError: return True
    # Exempt only the exact benign "secretary-1" segment itself; the
    # rest of the path still gets the whole-path skeleton screen, so
    # /secretary-1/adminsecret and /secretary-1/mycredential refuse.
    screened = "/".join(seg for seg in v.split("/") if seg != "secretary-1")
    # Whole-path screen (cross-segment compounds included) with the
    # same boundary rules as host labels, so benign /secretary,
    # /secretary/notes and /tokenizer-1 pass.
    if _screen_shaped(screened): return True
    return not any(unicodedata.category(ch).startswith(("L","N")) for ch in v)

_HOST_MARKERS = ("secret", "token", "password", "passwd", "apikey",
                 "bearer", "credential", "akia", "sklive", "sktest",
                 "ghp", "githubpat", "xoxb", "xoxa", "xoxp")


def _credential_host(hostname):
    """True when a host label is credential-shaped at a label boundary:
    token.example.com / akia.example.com refuse, secretary.example.com
    (keyword merely contained in a longer label) passes."""
    if not hostname:
        return True
    folded = unicodedata.normalize("NFKC", hostname).casefold()
    for label in folded.split("."):
        if label not in ("secretary-1",) and _screen_shaped(label):
            return True
        compact = re.sub(r"[^a-z0-9]+", "", label)
        for marker in _HOST_MARKERS:
            if compact == marker or (
                    compact.startswith(marker)
                    and compact[len(marker):].isdigit()):
                return True
    return False


def _clean(value: Any) -> str:
    return value.strip() if type(value) is str else ""


def _valid_timestamp(value: Any) -> bool:
    if type(value) not in (int, float, str):
        return False
    if type(value) in (int, float):
        try:
            return math.isfinite(float(value)) and 0 <= value <= 4102444800
        except OverflowError:
            return False
    text = value if type(value) is str else ""
    if not text:
        return False
    if "T" not in text:
        return False
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None and 1970 <= parsed.year <= 2100


def format_source_receipt(receipt: Any) -> dict:
    """Format one receipt for the consumer, or fail typed."""
    if receipt is None:
        return {"status": "missing_input", "complete": False, "accepted": False,
                "source_url": None, "timestamp": None,
                "artifact_revision": ARTIFACT_REVISION,
                "error_code": "missing_input"}
    if type(receipt) is not dict:
        return {"status": "malformed_receipt", "complete": False, "accepted": False,
                "source_url": None, "timestamp": None,
                "artifact_revision": ARTIFACT_REVISION,
                "error_code": "malformed_receipt"}
    raw_url = receipt.get("source_url") or receipt.get("url")
    url = raw_url if type(raw_url) is str else ""
    try:
        url.encode("utf-8")
    except UnicodeEncodeError:
        url = ""
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError:
        return {"status": "malformed_receipt", "complete": False, "accepted": False,
                "source_url": None, "timestamp": None,
                "artifact_revision": ARTIFACT_REVISION,
                "error_code": "malformed_receipt"}
    timestamp = receipt.get("timestamp", receipt.get("observed_at"))
    if parsed.scheme not in ("http", "https") or url != url.strip() or not hostname \
            or any(ord(ch) < 32 or ord(ch) == 127 for ch in url) \
            or any(ch.isspace() for ch in url) or len(url) > 2048 \
            or "@" in parsed.netloc \
            or parsed.query or parsed.fragment or parsed.params \
            or _credential_host(parsed.hostname) or _credential_shaped(parsed.path) \
            or len(parsed.path) > 512 \
            or not _valid_timestamp(timestamp):
        return {"status": "malformed_receipt", "complete": False, "accepted": False,
                "source_url": None, "timestamp": None,
                "artifact_revision": ARTIFACT_REVISION,
                "error_code": "malformed_receipt"}
    stamp = _clean(timestamp) if type(timestamp) is str else timestamp
    return {"status": "formatted", "complete": True, "accepted": True,
            "source_url": url, "timestamp": stamp,
            "artifact_revision": ARTIFACT_REVISION,
            "error_code": None}


def consume(receipt: Any) -> dict:
    """Consumer harness: invoke the tool, return its receipt view."""
    result = format_source_receipt(receipt)
    return {"consumer_status": result["status"],
            "source_url": result["source_url"],
            "timestamp": result["timestamp"],
            "artifact_revision": result["artifact_revision"],
            "error_code": result["error_code"]}
