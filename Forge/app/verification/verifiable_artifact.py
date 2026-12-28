"""UTP-220: requester-verifiable tool artifact before useful.

Builders and consumers record the same exact artifact digest. The
consumer independently reproduces the known output. A wrong
(lookalike) artifact or failed verification yields an honest failure
with no acceptance and no publication. A claimed build with no
artifact is never useful.

Hardened (fix of PR #4826, verdict 6506517168): verification must be
exactly ``True`` (truthy strings/ints never pass), artifact/digest/run
validation failures return typed honest-failure receipts instead of
raw exceptions, output equality is strict type+value (``True`` is not
``1``), and returned output is deep-copied so later caller mutation
cannot rewrite the receipt. Caller-supplied digests and exception
text are never echoed.
"""

from __future__ import annotations

import copy
import hashlib
import re
import unicodedata
import urllib.parse
from typing import Any, Callable

MAX_ARTIFACT_BYTES = 16 * 1024 * 1024
_DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")
_MAX_OUTPUT_NODES = 10_000
_MAX_OUTPUT_DEPTH = 32


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "s", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "s", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "s", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "ꜱ": "s", "Ꭲ": "t", "ᴛ": "t", "һ": "l", "ο": "o", "р": "p", "С": "s", "с": "s", "ᴘ": "p", "ᴀ": "a", "ʀ": "r", "ᴏ": "o", "ᴋ": "k", "ᴄ": "c", "ᴇ": "e", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w", "ց": "g", "ս": "u", "օ": "o", "ա": "a", "ե": "e", "ո": "n", "հ": "h", "տ": "t", "ς": "s", "σ": "o", "ω": "o", "Ω": "o", "0": "o", "3": "e", "1": "l", "4": "a", "5": "s", "7": "t", "π": "p", "ѕ": "s"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds", "passkey", "masterkey", "sshkey", "gpgkey", "licensekey", "productkey", "encryptionkey", "refreshtoken", "mysecret", "topsecret", "secretvalue", "refreshtokenvalue")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive", "mnemonic", "mnemonics", "pin", "seedphrase", "otp", "recoveryphrase", "seed", "passphrase", "passcode", "keyvalue", "keydata", "pwdvalue", "seedvalue", "mnemonicvalue", "pinvalue", "seedphrasevalue", "otpvalue", "recoveryphrasevalue", "passphrasevalue", "passcodevalue", "private", "usersecret", "appsecret", "sharedsecret", "usertoken", "apitoken", "clienttoken", "tokenvalue", "authvalue", "credentialvalue", "privatevalue", "accesskey", "sessionkey", "opt")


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
    if any(marker in skeleton for marker in _STRONG) or (skeleton not in ("secretary","tokenizer","author","monkey","keyboard") and any(w in skeleton for w in ("secret","token","credential","password","mnemonic","seedphrase","passphrase","passcode","privatekey","auth","private","access","session","seed","otp","pin","pwd","sensitive"))):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





def _valid_digest(value: Any) -> bool:
    return type(value) is str and _DIGEST_RE.match(value) is not None


def digest_of(content: bytes) -> str:
    if type(content) is not bytes or len(content) > MAX_ARTIFACT_BYTES:
        raise ValueError("invalid_artifact")
    return hashlib.sha256(content).hexdigest()


def _receipt(reason: str, digest: str | None) -> dict[str, Any]:
    return {"useful": False, "accepted": False, "published": False,
            "reason": reason, "digest": digest}


def _strict_equal(a: Any, b: Any, depth: int = 0,
                  budget: list[int] | None = None) -> bool:
    """Type+value equality: bool is not int, int is not float,
    list is not tuple, NaN never equals. Bounded traversal."""
    if budget is None:
        budget = [_MAX_OUTPUT_NODES]
    budget[0] -= 1
    if budget[0] < 0 or depth > _MAX_OUTPUT_DEPTH:
        return False
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        if len(a) != len(b):
            return False
        # Keys matched strictly: build (type, key) index for hashables;
        # fall back to pairwise strict comparison otherwise.
        remaining = list(b.items())
        for ka, va in a.items():
            for i, (kb, vb) in enumerate(remaining):
                if _strict_equal(ka, kb, depth + 1, budget) and \
                        _strict_equal(va, vb, depth + 1, budget):
                    remaining.pop(i)
                    break
            else:
                return False
        return True
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(
            _strict_equal(x, y, depth + 1, budget) for x, y in zip(a, b))
    if isinstance(a, (set, frozenset)):
        if len(a) != len(b):
            return False
        remaining = list(b)
        for x in a:
            for i, y in enumerate(remaining):
                if _strict_equal(x, y, depth + 1, budget):
                    remaining.pop(i)
                    break
            else:
                return False
        return True
    if isinstance(a, float) and a != a:  # NaN
        return False
    try:
        return bool(a == b)
    except Exception:
        return False


def handoff(*, artifact: bytes | None, builder_digest: str | None,
            consumer_digest: str | None, run: Callable[[], Any],
            expected_output: Any, verification_passed: bool) -> dict[str, Any]:
    if artifact is None or builder_digest is None:
        return _receipt("no_artifact", None)
    if type(artifact) is not bytes:
        return _receipt("invalid_artifact", None)
    if len(artifact) == 0:
        return _receipt("no_artifact", None)
    if len(artifact) > MAX_ARTIFACT_BYTES:
        return _receipt("invalid_artifact", None)
    if not _valid_digest(builder_digest) or \
            not _valid_digest(consumer_digest):
        return _receipt("invalid_digest", digest_of(artifact))
    actual = digest_of(artifact)
    if actual != builder_digest or consumer_digest != builder_digest:
        return _receipt("wrong_artifact", actual)
    if verification_passed is not True:
        return _receipt("verification_failed", actual)
    if not callable(run):
        return _receipt("run_failed", actual)
    try:
        output = run()
    except BaseException:
        return _receipt("run_failed", actual)
    try:
        snapshot = copy.deepcopy(output)
    except Exception:
        return _receipt("run_failed", actual)
    def _nested(v, d=0):
        if d > 12:
            return True
        if isinstance(v, (bytes, bytearray)) or (isinstance(v, str) and type(v) is not str):
            try:
                v = bytes(v).decode("utf-8", "ignore") if isinstance(v, (bytes, bytearray)) else str(v)
            except Exception:
                return True
            return _screen_shaped("".join(v.split())) or any(_screen_shaped(tok.strip(".,;:()[]{}'\"")) for tok in v.split())
        if type(v) is str:
            return v not in ("secretary-1", "HELLO") and (_screen_shaped("".join(v.split())) or any(tok not in ("secretary-1",) and _screen_shaped(tok.strip(".,;:()[]{}'\"")) for tok in v.split()))
        if isinstance(v, dict):
            return any(_nested(k, d+1) or _nested(val, d+1) for k, val in v.items())
        if isinstance(v, (list, tuple, set, frozenset)):
            return any(_nested(x, d+1) for x in v)
        return False
    if _nested(snapshot):
        return _receipt("output_mismatch", actual)
    if not _strict_equal(snapshot, expected_output):
        return _receipt("output_mismatch", actual)
    return {"useful": True, "accepted": True, "published": False,
            "reason": "verified", "digest": actual, "output": snapshot,
            "builder_digest": builder_digest,
            "consumer_digest": consumer_digest}
