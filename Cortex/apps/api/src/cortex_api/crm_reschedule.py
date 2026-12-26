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
exact, unpadded, bounded strings -- a padded identity is unresolved,
never canonicalized. Name matching is strip-normalized on both sides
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
from datetime import date, datetime
from typing import Any

MAX_IDENTITY = 256
MAX_NAME = 256
MAX_LEADS = 1000
MAX_PROCESSED = 1000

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
    lowered = value.lower()
    if lowered.startswith(_CREDENTIAL_PREFIXES):
        return True
    if "private key" in lowered:
        return True
    if keywords and any(word in lowered for word in _CREDENTIAL_KEYWORDS):
        return True
    if _JWT_RE.match(value):
        return True
    if _LONG_TOKEN_RE.match(value) and any(c.isdigit() for c in value) \
            and any(c.isalpha() for c in value):
        return True
    return False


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


class CrmRescheduleStore:
    def __init__(self) -> None:
        self._leads: dict[tuple[str, str], dict[str, Any]] = {}
        self._processed: dict[tuple[str, str], dict[str, Any]] = {}
        self._write_count = 0
        self._lock = threading.RLock()

    @property
    def write_count(self) -> int:
        return self._write_count

    def add_lead(self, tenant_id: str, lead_id: str, name: str,
                 follow_up_at: str) -> None:
        if not (_valid_identity(tenant_id) and _valid_identity(lead_id)
                and _valid_name(name) and _valid_time(follow_up_at)):
            raise ValueError("lead fields invalid")
        with self._lock:
            if (tenant_id, lead_id) in self._leads:
                raise ValueError("lead already exists")
            if len(self._leads) >= MAX_LEADS:
                raise ValueError("lead store full")
            self._leads[(tenant_id, lead_id)] = {
                "tenant_id": tenant_id, "lead_id": lead_id,
                "name": name.strip(), "follow_up_at": follow_up_at}

    def get_lead(self, tenant_id: str, lead_id: str) -> dict[str, Any] | None:
        if not (_valid_identity(tenant_id) and _valid_identity(lead_id)):
            return None
        with self._lock:
            lead = self._leads.get((tenant_id, lead_id))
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
        fingerprint = (name.strip(), lead_id, new_time)
        with self._lock:
            key = (tenant_id, request_id)
            prior = self._processed.get(key)
            if prior is not None:
                if prior.get("fingerprint") == fingerprint:
                    return {**prior["result"], "status": "duplicate",
                            "writes": 0}
                return {"status": "conflict", "writes": 0}
            candidates = [
                lead for (tid, lid), lead in self._leads.items()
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
            lead = self._leads.get((tenant_id, resolved))
            if lead is None or not _valid_record(lead, tenant_id, resolved) \
                    or lead["name"] != name.strip():
                return {"status": "unresolved", "writes": 0}
            if len(self._processed) >= MAX_PROCESSED:
                return {"status": "capacity_exceeded", "writes": 0}
            lead["follow_up_at"] = new_time
            self._write_count += 1
            result = {"status": "updated", "lead_id": resolved,
                      "follow_up_at": new_time, "writes": 1}
            self._processed[key] = {"fingerprint": fingerprint,
                                    "result": dict(result)}
            return dict(result)
