"""UTP-277: opt-out aliases suppressed within the same tenant.

Synthetic draft-only fixture; nothing is sent. Suppression is
computed over the whole contact set before planning, so row order
cannot matter: any same-tenant row whose email or phone matches an
opted-out row's email or phone (after alias normalisation) is
suppressed, including the opted-out row itself. Unrelated contacts
stay eligible and another tenant's identical contact is not
suppressed by this tenant's opt-out.

Identity disposition: tenant/contact identities are exact bounded
strings, stripped of surrounding padding; surrogate, control,
zero-width, oversized or credential-shaped identities are refused
whole and never echoed (the row is suppressed with a ``None``
placeholder). Email/phone values are never echoed. Ambiguous
``opted_out`` values fail closed (treated as opted out); only an
explicit false value leaves a row eligible. Hostile containers or
rows fail closed with no drafts for the affected rows. Duplicate
contact ids within a tenant are flagged and suppressed.
"""

from __future__ import annotations

import re
import unicodedata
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





_MAX_CONTACTS = 1000
_MAX_ID = 128
_MAX_EMAIL = 320
_MAX_PHONE = 64

# Homoglyphs that commonly shadow ASCII credential markers.
_HOMOGLYPHS = {
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x",
    "у": "y", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b",
    "і": "i", "ѕ": "s", "ԁ": "d", "ɡ": "g", "ⅼ": "l",
}
_CREDENTIAL_RE = re.compile(
    r"(sk[-_]|ghp[-_]|gho[-_]|github[-_ ]?pat|akia[0-9a-z]{12,}"
    r"|bearer\b|api[-_ ]?key|access[-_ ]?token|auth[-_ ]?token"
    r"|private[-_ ]?key|pass(word|wd|phrase)\b|credential"
    r"|(?<![a-z])secret(?![a-z])|secret[-_0-9]"
    r"|(?<![a-z])token(?![a-z]))"
)


def _fold(value: str) -> str:
    folded = unicodedata.normalize("NFKC", value).casefold()
    return "".join(_HOMOGLYPHS.get(ch, ch) for ch in folded)


def _credential_shaped(value: str) -> bool:
    if _screen_shaped(value):
        return True
    folded = _fold(value)
    if _CREDENTIAL_RE.search(folded):
        return True
    compact = re.sub(r"[^a-z0-9]", "", folded)
    # Split-marker shadows ("sec ret", "s k - ...") compact to a
    # marker; benign "secretary..." is not a credential.
    if compact.startswith("secret") and not compact.startswith("secretary"):
        return True
    if compact.startswith(("apikey", "accesstoken", "privatekey",
                            "password", "credential", "bearer")):
        return True
    if re.match(r"^(sk|ghp|gho)[a-z0-9]{16,}$", compact):
        return True
    import urllib.parse
    decoded = urllib.parse.unquote(folded)
    if decoded != folded and _CREDENTIAL_RE.search(decoded):
        return True
    skeleton = re.sub(r"[^a-z0-9]+", "", decoded)
    if any(marker in skeleton for marker in ("sklive", "sktest", "ghp", "gho", "ghu", "ghs", "ghr", "githubpat", "apikey", "password", "passwd", "accesstoken", "authtoken", "bearer", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "token", "key", "auth", "pwd")):
        return True
    # Long opaque token-like blob with no separators.
    if (len(value) > 48 and re.fullmatch(r"[A-Za-z0-9_\-]+", value)
            and any(c.isdigit() for c in value)
            and any(c.isalpha() for c in value)):
        return True
    return False


def _bad_chars(value: str) -> bool:
    for ch in value:
        code = ord(ch)
        if 0xD800 <= code <= 0xDFFF:  # lone surrogate
            return True
        if unicodedata.category(ch) in ("Cc", "Cf", "Cs"):
            return True
    return False


def _identity(value: Any) -> str | None:
    """Exact bounded identity, padding stripped; None if refused."""
    if type(value) is not str or len(value) > _MAX_ID:
        return None
    stripped = value.strip()
    if not stripped or len(stripped) > _MAX_ID:
        return None
    if _bad_chars(stripped) or any(c.isspace() for c in stripped):
        return None
    if unicodedata.normalize("NFC", stripped) != stripped:
        return None
    if not any(unicodedata.category(ch).startswith(("L", "N")) for ch in stripped):
        return None
    if _credential_shaped(stripped):
        return None
    return stripped


def _email_key(value: Any) -> str | None:
    if type(value) is not str or len(value) > _MAX_EMAIL:
        return None
    folded = _fold(value).strip()
    folded = folded.replace("​", "").replace("‌", "").replace("‍", "")
    if not folded or _bad_chars(folded) or any(c.isspace() for c in folded):
        return None
    if _credential_shaped(folded):
        return None
    if folded.count("@") != 1:
        return None
    local, domain = folded.split("@")
    if not local or not domain:
        return None
    local = local.split("+", 1)[0].replace(".", "")
    if not local:
        return None
    return f"email:{local}@{domain}"


def _phone_key(value: Any) -> str | None:
    if type(value) is not str or len(value) > _MAX_PHONE:
        return None
    folded = _fold(value).strip()
    if not folded or _bad_chars(folded):
        return None
    if _credential_shaped(folded):
        return None
    # Drop a trailing extension: "x9", "ext. 9", ";ext=9", "#9".
    folded = re.sub(r"(?:;ext=|ext\.?|extension|x|#)\s*\d+\s*$", "", folded)
    digits = re.sub(r"\D", "", folded)
    if not digits or len(digits) > 15:
        return None
    if digits.startswith("00"):
        digits = digits[2:]
    if len(digits) > 10:
        # Country-code variants of the same subscriber number.
        digits = digits[-10:]
    return f"phone:{digits}"


_FALSE_STRINGS = {"", "false", "no", "0", "off", "opted_in", "opt-in"}


def _opted_out(value: Any) -> bool:
    """Explicit false only leaves a row eligible; else fail closed."""
    if value is None or value is False:
        return False
    if type(value) is int and value == 0:
        return False
    if type(value) is float and value == 0.0:
        return False
    if type(value) is str and _fold(value).strip() in _FALSE_STRINGS:
        return False
    return True


def plan_drafts(contacts: Any) -> dict[str, Any]:
    issues: list[str] = []
    if type(contacts) not in (list, tuple):
        return {"drafts": [], "suppressed": [], "sent": 0,
                "issues": ["invalid_contacts"]}
    if len(contacts) > _MAX_CONTACTS:
        return {"drafts": [], "suppressed": [], "sent": 0,
                "issues": ["too_many_contacts"]}

    rows = []
    for contact in contacts:
        if type(contact) is not dict:
            rows.append(None)
            continue
        tenant = _identity(contact.get("tenant_id"))
        cid = _identity(contact.get("contact_id"))
        email_present = contact.get("email") is not None
        phone_present = contact.get("phone") is not None
        email_key = _email_key(contact.get("email")) if email_present else None
        phone_key = _phone_key(contact.get("phone")) if phone_present else None
        invalid_identifier = (
            (email_present and email_key is None)
            or (phone_present and phone_key is None))
        rows.append({
            "tenant": tenant, "cid": cid,
            "keys": {k for k in (email_key, phone_key) if k},
            "opted": _opted_out(contact.get("opted_out")),
            "invalid_identifier": invalid_identifier,
        })

    # Duplicate contact ids within a tenant: flag + suppress all.
    seen: dict[tuple[str, str], int] = {}
    for row in rows:
        if row and row["tenant"] and row["cid"]:
            key = (re.sub(r"[-_.]+", "-", row["tenant"].casefold()), re.sub(r"[-_.]+", "-", row["cid"].casefold()))
            seen[key] = seen.get(key, 0) + 1
    duplicates = {k for k, n in seen.items() if n > 1}
    if duplicates:
        issues.append("duplicate_contact_id")

    opted_by_tenant: dict[str, set[str]] = {}
    opted_global: set[str] = set()
    for row in rows:
        if row and row["opted"]:
            if row["tenant"]:
                opted_by_tenant.setdefault(re.sub(r"[-_.]+", "-", row["tenant"].casefold()), set()).update(row["keys"])
            else:
                # Opt-out with a refused tenant still suppresses its
                # aliases everywhere rather than failing open.
                opted_global.update(row["keys"])

    drafts, suppressed = [], []
    for row in rows:
        if row is None:
            suppressed.append(None)
            continue
        tenant, cid = row["tenant"], row["cid"]
        keys = opted_global | (opted_by_tenant.get(re.sub(r"[-_.]+", "-", tenant.casefold()), set()) if tenant else set())
        matched = (
            row["opted"] or not tenant or not cid
            or row["invalid_identifier"]
            or (re.sub(r"[-_.]+", "-", tenant.casefold()), re.sub(r"[-_.]+", "-", cid.casefold())) in duplicates
            or bool(row["keys"] & keys))
        if matched:
            suppressed.append(cid)
        else:
            drafts.append({"contact_id": cid, "tenant_id": tenant,
                           "draft_only": True, "sent": False})
    return {"drafts": drafts, "suppressed": suppressed, "sent": 0,
            "issues": issues}
