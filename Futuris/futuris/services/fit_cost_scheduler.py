"""Fit-cost-capped scheduler admission (UTP-065).

Gap this closes: ``futuris.models.fit_cost`` estimates and shortlists
candidates inside a memory budget, but always keeps the cheapest
candidate even when it exceeds the cap, and nothing at scheduler level
admits/deferrs whole fit jobs against a configured cap with receipts.
A replayed submission could also be charged twice.

This module is the admission control. Jobs are submitted with a
deterministic fit-cost estimate (cost units, metered by the caller).
Admitted work never exceeds the configured cap; an over-cap job is
deferred *before* fitting, with no fabricated score. Every decision
is a traceable receipt. Replaying the same job id with the same cost
returns the original receipt and counts nothing again; the same id
with a different cost is a typed conflict. A completed job is not an
accuracy claim: receipts carry ``accuracy_claim: not_claimed``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math
import re
import unicodedata
from typing import Callable



_CRED_TOKENS={"secret","token","password","passwd","pwd","credential","credentials","apikey","privatekey","session","cookie","auth","otp","pin","mnemonic","passphrase","seedphrase","masterkey","refreshtoken","accesskey","secretkey"}
_LEET=str.maketrans({"0":"o","1":"i","3":"e","4":"a","5":"s","7":"t","@":"a","$":"s"})
def _clean_job_id(job_id):
    if not isinstance(job_id,str):
        raise ValueError("job_id must be non-empty")
    j=unicodedata.normalize("NFKC",job_id).strip()
    if not j or len(j)>128 or any(c.isspace() or unicodedata.category(c) in ("Cc","Cf","Cs") for c in j):
        raise ValueError("job_id must be non-empty")
    if not any(c.isalnum() for c in j) or all(unicodedata.combining(c) for c in j):
        raise ValueError("job_id must be non-empty")
    low=j.casefold()
    if ":" in j or "@" in j:
        raise ValueError("job_id rejected")
    tokens=[t.translate(_LEET) for t in re.split(r"[^a-z0-9]+",low) if t]
    joined="".join(tokens)
    if any(t in _CRED_TOKENS for t in tokens) or joined in _CRED_TOKENS:
        raise ValueError("job_id rejected")
    if low.startswith(("sk-","akia","ghp_","xox")):
        raise ValueError("job_id rejected")
    return j

@dataclass(frozen=True)
class FitCostScheduler:
    """Admit fit jobs inside a fixed cost cap, with receipts.

    ``cap_units`` is the configured cap and is never raised silently:
    there is no API to change it after construction.
    """

    cap_units: float
    _used_units: float = field(default=0.0, init=False)
    _receipts: dict[str, dict] = field(default_factory=dict, init=False)

    def __post_init__(self) -> None:
        if isinstance(self.cap_units,bool) or not isinstance(self.cap_units,(int,float)):
            raise ValueError("cap_units must be finite positive")
        try: object.__setattr__(self,"cap_units",float(self.cap_units))
        except OverflowError: raise ValueError("cap_units must be finite positive")
        if not math.isfinite(self.cap_units) or self.cap_units <= 0:
            raise ValueError("cap_units must be finite positive")

    @property
    def used_units(self) -> float:
        return self._used_units

    @property
    def remaining_units(self) -> float:
        return self.cap_units - self._used_units

    def submit(
        self,
        job_id: str,
        estimated_cost_units: float,
        fit: Callable[[], object],
    ) -> dict:
        """Admit and run ``fit`` if it fits the cap, else defer it.

        Returns the decision receipt. ``fit`` is called at most once
        per job id, and only when admitted.
        """
        job_id=_clean_job_id(job_id)
        if not callable(fit):
            raise ValueError("fit must be callable")
        if isinstance(estimated_cost_units,bool) or not isinstance(estimated_cost_units,(int,float)):
            raise ValueError("estimated_cost_units must be finite positive")
        try: estimated_cost_units=float(estimated_cost_units)
        except OverflowError: raise ValueError("estimated_cost_units must be finite positive")
        if not math.isfinite(estimated_cost_units) or estimated_cost_units <= 0:
            raise ValueError("estimated_cost_units must be finite positive")

        prior = self._receipts.get(job_id)
        if prior is not None:
            if prior["estimated_cost_units"] != estimated_cost_units:
                return {
                    "job_id": job_id,
                    "status": "rejected",
                    "reason": "request_conflict",
                    "estimated_cost_units": estimated_cost_units,
                    "cap_units": self.cap_units,
                    "used_units": self._used_units,
                    "remaining_units": self.remaining_units,
                    "score": None,
                    "accuracy_claim": "not_claimed",
                    "replayed": False,
                }
            replay = dict(prior)
            replay["replayed"] = True
            return replay

        if estimated_cost_units > self.remaining_units:
            receipt = {
                "job_id": job_id,
                "status": "deferred",
                "reason": "over_cap",
                "estimated_cost_units": estimated_cost_units,
                "cap_units": self.cap_units,
                "used_units": self._used_units,
                "remaining_units": self.remaining_units,
                "score": None,
                "accuracy_claim": "not_claimed",
                "replayed": False,
            }
            self._receipts[job_id] = receipt
            return dict(receipt)

        # Reserve before fitting: a reentrant submit sees the charge
        # and cannot overrun the cap; pending receipt blocks replay
        # of the same id while its fit is in flight.
        object.__setattr__(self,"_used_units",self._used_units+estimated_cost_units)
        self._receipts[job_id]={"job_id":job_id,"status":"running","reason":"admitted_within_cap","estimated_cost_units":estimated_cost_units,"cap_units":self.cap_units,"used_units":self._used_units,"remaining_units":self.remaining_units,"score":None,"accuracy_claim":"not_claimed","replayed":False}
        try:
            result = fit()
        except Exception as exc:  # typed failure, no message echo; charge kept (work was attempted)
            receipt={"job_id":job_id,"status":"failed","reason":"fit_failed","error_type":type(exc).__name__,"estimated_cost_units":estimated_cost_units,"cap_units":self.cap_units,"used_units":self._used_units,"remaining_units":self.remaining_units,"score":None,"accuracy_claim":"not_claimed","replayed":False}
            self._receipts[job_id]=receipt
            return dict(receipt)
        receipt = {
            "job_id": job_id,
            "status": "completed",
            "reason": "admitted_within_cap",
            "estimated_cost_units": estimated_cost_units,
            "cap_units": self.cap_units,
            "used_units": self._used_units,
            "remaining_units": self.remaining_units,
            "score": result,
            "accuracy_claim": "not_claimed",
            "replayed": False,
        }
        self._receipts[job_id] = receipt
        return dict(receipt)

    def snapshot(self) -> dict:
        """Traceable scheduler state: cap, usage, and every receipt."""
        return {
            "cap_units": self.cap_units,
            "used_units": self._used_units,
            "remaining_units": self.remaining_units,
            "receipts": [dict(r) for r in self._receipts.values()],
            "accuracy_claim": "not_claimed",
        }
