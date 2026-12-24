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
        receipt = {"run_id": run_id, "owner": owner,
                   "revision": revision, "outcome": outcome,
                   "digest": _digest(artifact), "artifact": artifact}
        self._receipts[run_id] = receipt
        return {k: v for k, v in receipt.items() if k != "artifact"}

    def share_lesson(self, *, recipient: str, summary: str):
        self._lesson = {"recipient": recipient, "summary": summary,
                        "revoked": False}

    def revoke_lesson(self):
        if self._lesson:
            self._lesson["revoked"] = True
            self._lesson["summary"] = None

    def read_receipt(self, run_id: str, *, requester: str) -> dict:
        receipt = self._receipts.get(run_id)
        if receipt is None or receipt["owner"] != requester:
            return {"status": "not_available", "run_id": run_id}
        return {"status": "ok", **receipt}

    def read_lesson(self, *, requester: str) -> dict:
        if (self._lesson is None or self._lesson["revoked"]
                or self._lesson["recipient"] != requester):
            return {"status": "not_available"}
        return {"status": "ok", "summary": self._lesson["summary"]}
