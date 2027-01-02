"""Independent experiment evidence when shared lesson revoked (UTP-167).

Gap this closes: revoking a shared lesson could delete or expose the
independent experiment receipts behind it.

Here original receipts stay separately readable only by authorized
owners with exact revision/outcome/digest; recipient sees allowed
summary before revocation and neither text nor private artifact
after; uncoupled run unchanged.
"""

from __future__ import annotations

import hashlib


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


class EvidenceStore:
    def __init__(self):
        self._receipts = {}
        self._lesson = None

    def record(self, *, run_id: str, owner: str, revision: str,
               outcome: str, artifact: str) -> dict:
        fields = (run_id, owner, revision, outcome, artifact)
        if not all(isinstance(v, str) and v.strip() for v in fields):
            return {"status": "invalid", "run_id": run_id}
        try:
            artifact.encode()
        except UnicodeEncodeError:
            return {"status": "invalid", "run_id": run_id}
        receipt = {"run_id": run_id.strip(), "owner": owner.strip(),
                   "revision": revision.strip(),
                   "outcome": outcome.strip(),
                   "digest": _digest(artifact), "artifact": artifact}
        existing = self._receipts.get(receipt["run_id"])
        if existing is not None:
            if existing == receipt:
                return {k: v for k, v in existing.items()
                        if k != "artifact"}
            return {"status": "conflict", "run_id": receipt["run_id"]}
        self._receipts[receipt["run_id"]] = receipt
        return {k: v for k, v in receipt.items() if k != "artifact"}

    def share_lesson(self, *, recipient: str, summary: str) -> dict:
        if not all(isinstance(v, str) and v.strip()
                   for v in (recipient, summary)):
            return {"status": "invalid"}
        self._lesson = {"recipient": recipient.strip(),
                        "summary": summary.strip(), "revoked": False}
        return {"status": "ok"}

    def revoke_lesson(self):
        if self._lesson:
            self._lesson["revoked"] = True
            self._lesson["summary"] = None

    def read_receipt(self, run_id: str, *, requester: str) -> dict:
        if not isinstance(run_id, str):
            return {"status": "not_available", "run_id": run_id}
        receipt = self._receipts.get(run_id.strip())
        if receipt is None or receipt["owner"] != requester.strip() if isinstance(requester,str) else True:
            return {"status": "not_available", "run_id": run_id}
        return {"status": "ok", **receipt}

    def read_lesson(self, *, requester: str) -> dict:
        if (self._lesson is None or self._lesson["revoked"]
                or not isinstance(requester, str)
                or self._lesson["recipient"] != requester.strip()):
            return {"status": "not_available"}
        return {"status": "ok", "summary": self._lesson["summary"]}
