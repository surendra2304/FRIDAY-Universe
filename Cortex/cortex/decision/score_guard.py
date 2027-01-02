"""UTP-275: malformed decision scores refused before mutation.

Local fixture matrix only. A score write is accepted only for a
known choice and criterion with a real finite numeric value (bool
and numeric strings are malformed). Malformed, non-finite and
unknown-criterion writes are refused before any mutation, so an
existing good measurement is never overwritten; a missing cell stays
missing. A complete finite matrix still returns the expected
recommendation (highest total, deterministic tiebreak).

Identities (choices/criteria) must be exact ``str`` values, bounded,
UTF-8 encodable, and free of control or credential-shaped text;
surrogate, oversized or credential-shaped identities are refused and
never echoed. Hostile collections, string subclasses and numeric
subclasses yield typed refusals, never raw exceptions carrying
caller text.
"""

from __future__ import annotations

import math
import re
import unicodedata
from typing import Any, Optional, Sequence

_MAX_IDENTITY = 256
_MAX_ITEMS = 1000
_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Ѕ": "s", "І": "i", "Ј": "j", "Ѐ": "e", "Ѝ": "i", "ѕ": "s", "ꜱ": "s", "ᴇ": "e", "ᴄ": "c", "ʀ": "r", "ᴛ": "t", "ᴀ": "a", "ᴏ": "o", "ᴋ": "k", "ᴘ": "p", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w", "Ꮪ": "s", "Ꭼ": "e", "Ꮯ": "c", "Ꭱ": "r", "Ꭲ": "t", "Ꭺ": "a", "Ꭴ": "u", "Ꮒ": "h", "υ": "u", "ω": "o", "ս": "u", "օ": "o", "ա": "a", "ե": "e", "ո": "n", "հ": "h", "տ": "t", "Ꮧ": "a", "ꭰ": "a", "Υ": "u", "υ": "u", "Ω": "o", "ω": "o"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds",
           "keystorevalue", "mfavalue", "logincode", "loginvalue", "sessionid", "sessionkey", "cookievalue", "privatevalue", "recoverycode", "recoverykey", "signingvalue", "masterkey", "vaultkey", "passkey", "secretvalue", "tokenvalue", "passwordvalue", "apikeyvalue", "keyvalue", "authvalue", "otpcode", "pincode", "thesecret", "mysecret")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive", "passphrase", "passcode", "seedphrase", "otp", "mnemonic", "pin", "recoveryphrase", "seed",
          "session", "sessions", "cookie", "cookies", "private", "recovery", "signing", "master", "vault", "bearer", "jwt", "passkey", "passkeys", "keystore", "keystores", "mfa", "2fa", "webauthn", "keycard", "keycards", "accesscard", "accesscards", "certificate", "certificates", "login", "logins")
_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"})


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
    # Credential-bearing userinfo / bare user:pass identities are
    # refused whole (a digits-only right side, e.g. a time, is not).
    if re.search(r"[^\s/:@]+:[^\s/@]+@", decoded):
        return True
    colon = re.search(r"([a-z0-9._%+-]+)\s*:\s*([^\s:]+)", decoded.casefold())
    if colon and not colon.group(2).isdigit():
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    leet_segments = [seg.translate(_LEET) for seg in segments]
    if any(seg in _WORDS for seg in leet_segments):
        return True
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    leet_skeleton = skeleton.translate(_LEET)
    if any(marker in leet_skeleton for marker in _STRONG):
        return True
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    if any(re.match(rf"{word}(\d|$)", skel) for word in _WORDS
           for skel in (skeleton, leet_skeleton)):
        return True
    if "=" in decoded:
        left = "".join(seg for seg in re.split(r"[^a-z0-9]+", decoded.split("=", 1)[0].casefold()) if seg)
        if re.search(r"(secret|token|key|auth|password|passwd|credential|pwd|passphrase|passcode|session|cookie|private|recovery|signing|master|vault|bearer|jwt|keystore|mfa|2fa|webauthn|keycard|accesscard|certificate|login)s?$", left.translate(_LEET)):
            return True
    if any(re.match(r"(credential|token|secret|password|passwd|auth|apikey|seedphrase|otp|mnemonic|pin|recoveryphrase|session|cookie|private|recovery|signing|master|vault|bearer|jwt|passkey|keystore|mfa|webauthn|keycard|accesscard|certificate|login)[a-z]", skel)
           and not skel.startswith(("tokenizer", "secretary", "author", "mastermind", "privateer", "cookbook"))
           for skel in (skeleton, leet_skeleton)):
        return True
    benign = ("monkey", "donkey", "turkey", "hockey", "keyboard",
              "secretary", "tokenizer", "author", "task", "risk")
    if any(not re.fullmatch(r"(monkey|donkey|turkey|hockey|keyboard|secretary|tokenizer|author|task|risk|passport|mastermind|privateer|cookbook)\d*", skel) and re.search(
            r"(secret|secrets|token|tokens|key|keys|auth|auths|password|passwd|credential|credentials|pwd|pwds|passphrase|passphrases|passcode|passcodes|seedphrase|seedphrases|otp|otps|mnemonic|mnemonics|pin|pins|recoveryphrase|seed|session|sessions|cookie|cookies|private|recovery|signing|master|vault|bearer|jwt|passkey|passkeys|keystore|keystores|mfa|2fa|webauthn|keycard|keycards|accesscard|accesscards|certificate|certificates|login|logins)\d*$",
            skel) for skel in (skeleton, leet_skeleton)):
        return True
    if ("=" in decoded or sum(1 for seg in segments if len(seg) == 1) >= 4) and any(
            word in leet_skeleton for word in ("secret", "token", "password", "credential", "apikey", "auth", "session", "cookie", "private", "recovery", "signing", "master")):
        return True
    return False





def _clean_identity(value: Any) -> Optional[str]:
    """Return the stripped identity, or None if it is not acceptable.

    Only exact ``str`` is accepted, so a hostile subclass ``strip()``
    is never invoked. The raw and stripped forms are bounded, must
    encode as UTF-8 (lone surrogates refused), and must not carry
    control characters or credential-shaped text.
    """
    if type(value) is not str or len(value) > _MAX_IDENTITY:
        return None
    cleaned = unicodedata.normalize("NFKC", value).strip()
    if not any(ch.isalnum() for ch in cleaned):
        return None
    if not cleaned or len(cleaned) > _MAX_IDENTITY:
        return None
    try:
        cleaned.encode("utf-8")
    except UnicodeEncodeError:
        return None
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in cleaned):
        return None
    if _credential_shaped(cleaned):
        return None
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", cleaned)
                     if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "-", folded.casefold()).strip("-")


class DecisionMatrix:
    __slots__ = ("_DecisionMatrix__choices", "_DecisionMatrix__criteria",
                 "_DecisionMatrix__cells")

    def __init__(self, *, choices: Sequence[str],
                 criteria: Sequence[str]) -> None:
        self.__choices = tuple(self._validated(choices, "choices"))
        self.__criteria = tuple(self._validated(criteria, "criteria"))
        self.__cells: dict[tuple[str, str], float] = {}

    @property
    def choices(self):
        return list(self.__choices)

    @property
    def criteria(self):
        return list(self.__criteria)

    @property
    def cells(self):
        return dict(self.__cells)

    @staticmethod
    def _validated(values, name):
        if values is None or isinstance(values, (str, bytes, dict)):
            raise ValueError(f"{name} must be a collection of non-blank strings")
        items = []
        try:
            for item in values:
                items.append(item)
                if len(items) > _MAX_ITEMS:
                    raise ValueError(
                        f"{name} must not exceed {_MAX_ITEMS} entries")
        except ValueError:
            raise
        except Exception:
            raise ValueError(
                f"{name} must be a collection of non-blank strings") from None
        result = []
        for item in items:
            cleaned = _clean_identity(item)
            if cleaned is None:
                raise ValueError(f"{name} must be non-blank strings")
            if cleaned not in result:
                result.append(cleaned)
        if not result:
            raise ValueError(f"{name} must not be empty")
        return result

    def set_score(self, *, choice: str, criterion: str,
                  value: Any) -> dict[str, Any]:
        clean_choice = _clean_identity(choice)
        if clean_choice is None or clean_choice not in self.__choices:
            return {"accepted": False, "reason": "unknown_choice"}
        clean_criterion = _clean_identity(criterion)
        if clean_criterion is None or clean_criterion not in self.__criteria:
            return {"accepted": False, "reason": "unknown_criterion"}
        # Exact int/float only: bool and numeric subclasses (whose
        # __float__ may raise raw caller text) are malformed.
        if type(value) not in (int, float):
            return {"accepted": False, "reason": "malformed_score"}
        try:
            numeric = float(value)
        except OverflowError:
            return {"accepted": False, "reason": "non_finite_score"}
        if not math.isfinite(numeric):
            return {"accepted": False, "reason": "non_finite_score"}
        self.__cells[(clean_choice, clean_criterion)] = numeric
        return {"accepted": True, "reason": "stored",
                "choice": clean_choice, "criterion": clean_criterion,
                "value": numeric}

    def get_score(self, choice: str, criterion: str) -> Optional[float]:
        clean_choice = _clean_identity(choice)
        clean_criterion = _clean_identity(criterion)
        if clean_choice is None or clean_criterion is None:
            return None
        return self.__cells.get((clean_choice, clean_criterion))

    def recommend(self) -> dict[str, Any]:
        missing = [(c, k) for c in self.__choices for k in self.__criteria
                   if (c, k) not in self.__cells]
        if missing:
            return {"status": "incomplete", "choice": None,
                    "missing": missing}
        totals = {c: sum(self.__cells[(c, k)] for k in self.__criteria)
                  for c in self.__choices}
        if not all(math.isfinite(t) for t in totals.values()):
            return {"status": "incomplete", "choice": None,
                    "reason": "non_finite_total", "totals": None}
        best = min(totals, key=lambda c: (-totals[c], c))
        return {"status": "recommended", "choice": best,
                "totals": totals}
