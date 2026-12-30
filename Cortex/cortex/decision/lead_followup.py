"""UTP-009: tenant-scoped lead follow-up, exactly once.

Offline fixture only; no real CRM accounts or messages. Creating a
lead and scheduling its follow-up is idempotent per (tenant,
event_id): replaying the same event yields exactly one follow-up,
read back only by the intended tenant. An unrelated tenant sees no
lead and no follow-up. A spoken name matching two fixture leads
changes nothing until clarification.

Identity disposition: tenant, lead, and event identifiers and spoken
names must be exact ``str`` values (subclasses are never invoked),
bounded, free of control/zero-width/surrogate characters, and not
credential-shaped; anything else is refused whole with a typed
result and the supplied value is never echoed. Spoken names compare
after NFKC normalization, case folding, and whitespace collapsing,
so fullwidth and combining-accent spellings of one name are the
same name for ambiguity purposes. A replay whose lead, spoken
name, or due time conflicts with the recorded follow-up is
signalled as a conflict and changes nothing; supplying both a
lead_id and a spoken name that belong to different leads is also a
conflict. Whitespace-only identifiers and non-finite/huge-integer
schedule times are rejected typed.
"""

from __future__ import annotations

import math
import re
import unicodedata
import urllib.parse as _up
from typing import Any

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





_MAX_ID = 128
_MAX_NAME = 128
_MAX_TENANTS = 1000
_MAX_LEADS_PER_TENANT = 1000
_MAX_FOLLOWUPS = 1000

# Credential-shaped values are refused whole and never echoed.
# Matching runs on a folded, separator-stripped form so split-marker
# shadows (``s k - ...``, fullwidth markers) are caught, while benign
# words such as "secretary" do not trip the screen.
_CREDENTIAL_COMPACT = re.compile(
    r"(sk|ghp|gho|ghu|ghs|ghr|githubpat|xox[baprs]|akia|asia|"
    r"AIza|ya29|glpat|hf)[a-z0-9]{16,}"
    r"|(password|passwd|secretkey|apikey|accesstoken|authtoken|"
    r"privatekey|clientsecret|bearertoken)[a-z0-9]{4,}"
)
_CREDENTIAL_WORDS = {
    "password", "passwd", "secret", "token", "api_key", "apikey",
    "private_key", "access_token", "auth_token", "bearer", "key", "auth", "pwd",
}
_LONG_BLOB = re.compile(r"[A-Za-z0-9+/=_-]{48,}")


_HOMOGLYPHS = {"\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i", "\u0458": "j", "\u04bb": "h", "\u0455": "s", "\u043a": "k", "\u043c": "m", "\u043d": "h", "\u0442": "t", "\u0432": "b", "\u03b1": "a", "\u03b5": "e", "\u03bf": "o", "\u03c1": "p", "\u03c4": "t", "\u03bd": "v", "\u03ba": "k", "\u03c7": "x"}


def _fold(value: str) -> str:
    folded = unicodedata.normalize("NFKC", value).casefold()
    folded = "".join(_HOMOGLYPHS.get(ch, ch) for ch in folded)
    return "".join(ch for ch in unicodedata.normalize("NFD", folded) if unicodedata.category(ch) != "Mn")


def _credential_shaped(value: str) -> bool:
    if _screen_shaped(value):
        return True
    if not any(unicodedata.category(ch).startswith(("L", "N")) for ch in value):
        return True
    folded = _fold(_up.unquote(_up.unquote(value)))
    words = {w for w in re.split(r"[^a-z0-9_]+", folded) if w}
    if words & _CREDENTIAL_WORDS:
        return True
    compact = re.sub(r"[^a-z0-9]", "", folded)
    if any(marker in compact for marker in ("sklive", "sktest", "ghp", "githubpat", "apikey", "password", "accesstoken", "authtoken", "xoxb", "xoxa", "xoxp", "eyj")):
        return True
    if _CREDENTIAL_COMPACT.search(compact):
        return True
    if re.match(r"(secret|token|auth|key|pwd|password|bearer|credential|passwd)(\d|$)", compact):
        return True
    for blob in _LONG_BLOB.findall(value):
        if any(c.isdigit() for c in blob) and any(c.isalpha() for c in blob):
            return True
    return False


def _clean(value: Any, limit: int) -> str:
    """Exact bounded string or "" (typed refusal by caller)."""
    if type(value) is not str:
        return ""
    if len(value) > limit:
        return ""
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return ""
    for ch in value:
        cat = unicodedata.category(ch)
        if cat in ("Cc", "Cf", "Cs") and ch not in ("\t", "\n"):
            return ""
    cleaned = " ".join(value.split())
    if not cleaned or len(cleaned) > limit:
        return ""
    if _credential_shaped(cleaned):
        return ""
    return cleaned


def _id_key(value: str) -> str:
    return re.sub(r"[-_.]+", "-", value.casefold())


def _name_key(name: str) -> str:
    return " ".join(_fold(name).split())


def _valid_time(value: Any) -> bool:
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(float(value)) and 0 <= value <= 4102444800
    except OverflowError:
        return False


class LeadFollowupStore:
    """Tenant-isolated synthetic leads and follow-ups."""

    def __init__(self) -> None:
        self._leads: dict[str, dict[str, dict]] = {}
        self._followups: dict[tuple[str, str], dict] = {}

    def create_lead(self, *, tenant_id: Any, lead_id: Any,
                    spoken_name: Any) -> dict:
        tenant = _clean(tenant_id, _MAX_ID)
        lead = _clean(lead_id, _MAX_ID)
        name = _clean(spoken_name, _MAX_NAME)
        if not (tenant and lead and name):
            return {"status": "invalid_request", "complete": False}
        tenant_key, lead_key = _id_key(tenant), _id_key(lead)
        if tenant_key not in self._leads and len(self._leads) >= _MAX_TENANTS:
            return {"status": "invalid_request", "complete": False}
        leads = self._leads.setdefault(tenant_key, {})
        if lead_key in leads:
            if _name_key(leads[lead_key]["spoken_name"]) != _name_key(name):
                return {"status": "conflict", "complete": False}
            return {"status": "created", "complete": True,
                    "tenant_id": tenant, "lead_id": lead}
        if len(leads) >= _MAX_LEADS_PER_TENANT:
            return {"status": "invalid_request", "complete": False}
        leads[lead_key] = {"lead_id": lead, "spoken_name": name}
        return {"status": "created", "complete": True,
                "tenant_id": tenant, "lead_id": lead}

    def schedule_followup(self, *, tenant_id: Any, event_id: Any,
                          spoken_name: Any = None, lead_id: Any = None,
                          due_at: Any = None) -> dict:
        tenant, event = _clean(tenant_id, _MAX_ID), _clean(event_id, _MAX_ID)
        if not (tenant and event) or not _valid_time(due_at):
            return {"status": "invalid_request", "complete": False}
        # Supplied-but-invalid optional fields fail closed, never
        # silently fall through to the other selector.
        lead = ""
        if lead_id is not None:
            lead = _clean(lead_id, _MAX_ID)
            if not lead:
                return {"status": "invalid_request", "complete": False}
        name = ""
        if spoken_name is not None:
            name = _clean(spoken_name, _MAX_NAME)
            if not name:
                return {"status": "invalid_request", "complete": False}
        if not lead and not name:
            return {"status": "invalid_request", "complete": False}
        leads = self._leads.get(_id_key(tenant), {})
        if lead:
            if _id_key(lead) not in leads:
                return {"status": "lead_not_found", "complete": False}
            lead = leads[_id_key(lead)]["lead_id"]
            if name and _name_key(leads[_id_key(lead)]["spoken_name"]) != _name_key(name):
                return {"status": "conflict", "complete": False}
        else:
            matches = [rec["lead_id"] for lid, rec in leads.items()
                       if _name_key(rec["spoken_name"]) == _name_key(name)]
            if len(matches) > 1:
                return {"status": "clarification_required",
                        "complete": False, "matches": len(matches)}
            if not matches:
                return {"status": "lead_not_found", "complete": False}
            lead = matches[0]
        key = (_id_key(tenant), _id_key(event))
        if key in self._followups:
            existing = self._followups[key]
            if (existing["lead_id"] != lead
                    or existing["due_at"] != due_at):
                return {"status": "conflict", "complete": False}
            return {**existing, "replayed": True}
        if len(self._followups) >= _MAX_FOLLOWUPS:
            return {"status": "invalid_request", "complete": False}
        record = {"status": "scheduled", "complete": True,
                  "tenant_id": tenant, "event_id": event,
                  "lead_id": lead, "due_at": due_at, "replayed": False}
        self._followups[key] = record
        return dict(record)

    def read_back(self, *, tenant_id: Any) -> dict:
        tenant = _clean(tenant_id, _MAX_ID)
        if not tenant:
            return {"status": "invalid_request", "leads": [],
                    "followups": []}
        return {"status": "ok",
                "leads": sorted(rec["lead_id"] for rec in self._leads.get(_id_key(tenant), {}).values()),
                "followups": [dict(rec) for (t, _), rec
                              in sorted(self._followups.items())
                              if t == _id_key(tenant)]}
