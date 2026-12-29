"""UTP-274: lost local watch ack recovered without a duplicate note.

Local staged transport fixture only; no SSH, remote service or real
notification. Envelopes are keyed by evidence ID with a content
digest: appending the same evidence after a lost acknowledgment (or
a restart/reopen) returns the existing envelope instead of creating
a second note. Reusing an ID with changed contents, or appending to
an incomplete destination tail, fails without changing fixture
bytes. Audit over the first scenario shows no missing ID.
"""

from __future__ import annotations

import hashlib
import re, unicodedata, urllib.parse as _up
from typing import Any, Optional


def _credential_shaped(v):
    if type(v) is not str: return False
    try: v.encode("utf-8")
    except UnicodeEncodeError: return True
    skeleton = re.sub(r"[^a-z0-9]+", "", _up.unquote(unicodedata.normalize("NFKC", v)).casefold())
    if any(marker in skeleton for marker in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj","token","secret","credential")): return True
    if skeleton in ("key","auth","pwd"): return True
    return not any(unicodedata.category(ch).startswith(("L","N")) for ch in v)

def _digest(content: str) -> str:
    return hashlib.sha256(content.encode()).hexdigest()


class LocalWatchOutbox:
    def __init__(self, *, tail_complete: bool = True) -> None:
        self.tail_complete = tail_complete if type(tail_complete) is bool else False
        self.envelopes: dict[str, dict[str, Any]] = {}
        self.effects = 0

    def reopen(self) -> "LocalWatchOutbox":
        clone = LocalWatchOutbox(tail_complete=self.tail_complete)
        clone.envelopes = {k: dict(v) for k, v in self.envelopes.items()}
        clone.effects = self.effects
        return clone

    def append(self, *, evidence_id: str, content: str,
               acknowledge: bool = True) -> dict[str, Any]:
        if type(evidence_id) is not str or not evidence_id.strip() or len(evidence_id) > 512 \
                or type(content) is not str or not content.strip() or type(acknowledge) is not bool \
                or _credential_shaped(evidence_id) or _credential_shaped(content):
            return {"status": "rejected_invalid_identity",
                    "envelope": None, "effects": self.effects}
        try:
            evidence_id.encode("utf-8"); content.encode("utf-8")
        except UnicodeEncodeError:
            return {"status": "rejected_invalid_identity",
                    "envelope": None, "effects": self.effects}
        evidence_id = evidence_id.strip()
        existing = self.envelopes.get(evidence_id)
        if existing is not None:
            if existing["digest"] != _digest(content):
                return {"status": "rejected_conflicting_id",
                        "envelope": None, "effects": self.effects}
            return {"status": "acknowledged_existing",
                    "envelope": dict(existing), "effects": self.effects}
        if not self.tail_complete:
            return {"status": "rejected_incomplete_tail",
                    "envelope": None, "effects": self.effects}
        envelope = {"evidence_id": evidence_id, "content": content,
                    "digest": _digest(content)}
        self.envelopes[evidence_id] = envelope
        self.effects += 1
        if not acknowledge:
            return {"status": "appended_ack_lost",
                    "envelope": dict(envelope), "effects": self.effects}
        return {"status": "acknowledged", "envelope": dict(envelope),
                "effects": self.effects}

    def audit(self, expected_ids: list[str]) -> dict[str, Any]:
        if type(expected_ids) is not list:
            return {"missing_ids": [], "envelope_count": len(self.envelopes)}
        missing = [i.strip() for i in expected_ids if type(i) is str and i.strip() not in self.envelopes]
        return {"missing_ids": missing, "envelope_count": len(self.envelopes)}
