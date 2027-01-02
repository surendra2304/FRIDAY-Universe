"""UTP-050: clarify a same-name CRM reschedule before writing.

Name-only requests matching more than one lead in the tenant return
clarification_required with candidate IDs and perform zero writes.
A clarified request (explicit lead_id + new time) performs exactly
one update. Replay is work-scoped within the tenant: the same
request_id with the exact same work (strip-normalized name, lead_id
as given, new_time) is a duplicate with no additional write; the
same request_id with different work is a conflict, also zero writes,
never a silent duplicate. Unknown names stay unresolved.
Tenant-scoped: leads in other tenants are never candidates or touched.

Identity semantics (explicit): tenant_id, lead_id and request_id are
unpadded, bounded strings, canonicalized for separator/case shadows
(NFKC, casefold, [-_.]+ -> -) so shadow variants share one identity;
a padded identity is unresolved. Name matching is strip-normalized on both sides
(a padded name matches) and case-sensitive (a case-variant name is a
distinct name and never matches). new_time / follow_up_at must be a
valid ISO-8601 date or datetime; junk, control characters and
credential-shaped values are refused and never stored or echoed.
Credential-shaped identities are refused likewise. The processed
ledger and the lead store are bounded; write_count is read-only.
"""
from __future__ import annotations

import re
import threading
import unicodedata
from datetime import date, datetime
from typing import Any

MAX_IDENTITY = 256
MAX_NAME = 256
MAX_LEADS = 1000
MAX_PROCESSED = 1000

_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds", "passphrase",
           "passcode", "authcode", "accesscode", "logincode", "masterkey",
           "vaultkey", "otpcode", "pincode", "sessionid", "secretvalue",
           "tokenvalue", "passwordvalue", "apikeyvalue", "keyvalue",
           "authvalue", "thesecret")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive", "passphrase", "passcode", "otp", "pin", "mnemonic", "seedphrase", "bearer", "jwt", "session", "cookie")
_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"})
_COMPOUND_SUFFIXES = ("value", "values", "code", "codes", "id", "ids", "key", "keys", "token", "tokens", "secret", "password", "hash", "phrase", "word", "string", "text", "data", "field", "name", "type")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    leet_segments = [seg.translate(_LEET) for seg in segments]
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr")
           for seg in segments + leet_segments):
        return True
    skeleton = "".join(segments)
    skeletons = (skeleton, skeleton.translate(_LEET))
    if any(marker in skel for skel in skeletons for marker in _STRONG):
        return True
    # Root compounds: secretvalue / otpcode / sessionid / thesecret,
    # without refusing secretary / tokenizer / monkey / keyboard / author.
    for skel in skeletons:
        if skel in ("secretary", "tokenizer", "monkey", "keyboard", "author"):
            continue
        for prefix in ("the", "my", "your", "our"):
            if skel.startswith(prefix) and skel[len(prefix):] in _WORDS:
                return True
        for word in _WORDS:
            if skel.startswith(word) and len(skel) > len(word):
                remainder = skel[len(word):].rstrip("0123456789")
                if remainder in _COMPOUND_SUFFIXES or remainder in _WORDS:
                    return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    return any(re.match(rf"{word}(\d|$)", skel) for skel in skeletons for word in _WORDS)





_TIME_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}"
    r"([T ]\d{2}:\d{2}(:\d{2}(\.\d{1,6})?)?(Z|[+-]\d{2}:?\d{2})?)?$"
)
_CREDENTIAL_PREFIXES = (
    "sk-", "sk_live", "sk_test", "ghp_", "gho_", "ghu_", "ghs_",
    "github_pat_", "akia", "xoxb-", "xoxp-", "xoxa-", "xoxr-",
    "xoxs-", "bearer ", "-----begin",
)
_CREDENTIAL_KEYWORDS = ("secret", "token", "password", "passwd",
                        "api_key", "apikey", "api-key", "private_key")
_JWT_RE = re.compile(r"^eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$")
_LONG_TOKEN_RE = re.compile(r"^[A-Za-z0-9_\-+/=.]{48,}$")
_ZERO_WIDTH = {"\u200b", "\u200c", "\u200d", "\ufeff", "\u00ad"}


def _credential_shaped(value: str, *, keywords: bool = True) -> bool:
    return _screen_shaped(value) or _JWT_RE.match(value) is not None or (
        _LONG_TOKEN_RE.match(value) is not None
        and any(c.isdigit() for c in value)
        and any(c.isalpha() for c in value))



def _clean_text(value: Any, limit: int) -> bool:
    if type(value) is not str or not value or len(value) > limit or not value.isascii():
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return all(ord(c) >= 32 and ord(c) != 127 and c not in _ZERO_WIDTH
               for c in value)


def _valid_identity(value: Any) -> bool:
    """Exact, unpadded, bounded, credential-free identity string."""
    return (_clean_text(value, MAX_IDENTITY)
            and value == value.strip()
            and not _credential_shaped(value))


def _valid_name(value: Any) -> bool:
    """Name: strip-normalized for matching, case-sensitive."""
    return (_clean_text(value, MAX_NAME)
            and bool(value.strip())
            and not _credential_shaped(value.strip(), keywords=False))


def _valid_time(value: Any) -> bool:
    if not _clean_text(value, 64) or value != value.strip():
        return False
    if not _TIME_RE.match(value):
        return False
    try:
        if "T" in value or " " in value:
            text = value.replace(" ", "T")
            if text.endswith("Z"):
                text = text[:-1] + "+00:00"
            # fromisoformat wants a colon in the UTC offset.
            match = re.search(r"([+-]\d{2})(\d{2})$", text)
            if match:
                text = text[:match.start()] + match.group(1) + ":" + match.group(2)
            datetime.fromisoformat(text)
        else:
            date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _valid_record(record: Any, tenant_id: str, lead_id: str) -> bool:
    if type(record) is not dict:
        return False
    if set(record) != {"tenant_id", "lead_id", "name", "follow_up_at"}:
        return False
    return (record["tenant_id"] == tenant_id
            and record["lead_id"] == lead_id
            and _valid_identity(record["tenant_id"])
            and _valid_identity(record["lead_id"])
            and _valid_name(record["name"])
            and record["name"] == record["name"].strip()
            and _valid_time(record["follow_up_at"]))


def _canon(value):
    return re.sub(r"[-_.]+", "-", unicodedata.normalize("NFKC", value).casefold())


class CrmRescheduleStore:
    __slots__ = ("_CrmRescheduleStore__leads",
                 "_CrmRescheduleStore__processed",
                 "_CrmRescheduleStore__write_count",
                 "_CrmRescheduleStore__lock")
    def __init__(self) -> None:
        self.__leads: dict[tuple[str, str], dict[str, Any]] = {}
        self.__processed: dict[tuple[str, str], dict[str, Any]] = {}
        self.__write_count = 0
        self.__lock = threading.RLock()

    @property
    def write_count(self) -> int:
        return self.__write_count

    def add_lead(self, tenant_id: str, lead_id: str, name: str,
                 follow_up_at: str) -> None:
        if not (_valid_identity(tenant_id) and _valid_identity(lead_id)
                and _valid_name(name) and _valid_time(follow_up_at)):
            raise ValueError("lead fields invalid")
        tenant_id, lead_id = _canon(tenant_id), _canon(lead_id)
        with self.__lock:
            if (tenant_id, lead_id) in self.__leads:
                raise ValueError("lead already exists")
            if len(self.__leads) >= MAX_LEADS:
                raise ValueError("lead store full")
            self.__leads[(tenant_id, lead_id)] = {
                "tenant_id": tenant_id, "lead_id": lead_id,
                "name": name.strip(), "follow_up_at": follow_up_at}

    def get_lead(self, tenant_id: str, lead_id: str) -> dict[str, Any] | None:
        if not (_valid_identity(tenant_id) and _valid_identity(lead_id)):
            return None
        tenant_id, lead_id = _canon(tenant_id), _canon(lead_id)
        with self.__lock:
            lead = self.__leads.get((tenant_id, lead_id))
            if lead is None or not _valid_record(lead, tenant_id, lead_id):
                return None
            return dict(lead)

    def request_reschedule(self, *, tenant_id: str, name: str,
                           new_time: str, request_id: str,
                           lead_id: str | None = None) -> dict[str, Any]:
        if not (_valid_identity(tenant_id) and _valid_name(name)
                and _valid_time(new_time) and _valid_identity(request_id)):
            return {"status": "unresolved", "writes": 0}
        if lead_id is not None and not _valid_identity(lead_id):
            return {"status": "unresolved", "writes": 0}
        tenant_id, request_id = _canon(tenant_id), _canon(request_id)
        if lead_id is not None:
            lead_id = _canon(lead_id)
        fingerprint = (name.strip(), lead_id, new_time)
        with self.__lock:
            key = (tenant_id, request_id)
            prior = self.__processed.get(key)
            if prior is not None:
                if prior.get("fingerprint") == fingerprint:
                    return {**prior["result"], "status": "duplicate",
                            "writes": 0}
                return {"status": "conflict", "writes": 0}
            candidates = [
                lead for (tid, lid), lead in self.__leads.items()
                if tid == tenant_id
                and _valid_record(lead, tid, lid)
                and lead["name"] == name.strip()
            ]
            resolved = lead_id
            if resolved is None:
                if len(candidates) > 1:
                    return {"status": "clarification_required",
                            "candidate_lead_ids": sorted(
                                c["lead_id"] for c in candidates),
                            "writes": 0}
                if not candidates:
                    return {"status": "unresolved", "writes": 0}
                resolved = candidates[0]["lead_id"]
            lead = self.__leads.get((tenant_id, resolved))
            if lead is None or not _valid_record(lead, tenant_id, resolved) \
                    or lead["name"] != name.strip():
                return {"status": "unresolved", "writes": 0}
            if len(self.__processed) >= MAX_PROCESSED:
                return {"status": "capacity_exceeded", "writes": 0}
            lead["follow_up_at"] = new_time
            self.__write_count += 1
            result = {"status": "updated", "lead_id": resolved,
                      "follow_up_at": new_time, "writes": 1}
            self.__processed[key] = {"fingerprint": fingerprint,
                                    "result": dict(result)}
            return dict(result)
