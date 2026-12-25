"""UTP-267: disposable test state before revising an acceptance verdict.

Local fixture only. A verdict revision is accepted only from a run
that derives from current inputs in an isolated disposable store --
a green inherited from stale task status in a contaminated store is
refused as unjustified. Prior failure receipts stay attributed to
their original head and result and are never reassigned to the new
revision. Resetting touches only the disposable fixture state; real
pipeline state is never read or reused.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence


def revise_verdict(
    *,
    current_head: str,
    current_inputs: Sequence[str],
    store: Mapping[str, Any],
    fresh_result: Optional[str],
    prior_receipts: Sequence[Mapping[str, Any]] = (),
) -> dict[str, Any]:
    receipts = [dict(r) for r in prior_receipts]
    if not store.get("disposable") or not store.get("isolated"):
        return {"accepted": False, "verdict": None,
                "reason": "store_not_disposable_isolated",
                "head": current_head, "prior_receipts": receipts}
    if store.get("inherited_status"):
        return {"accepted": False, "verdict": None,
                "reason": "inherited_stale_status",
                "head": current_head, "prior_receipts": receipts}
    if not current_inputs or fresh_result not in {"passed", "failed"}:
        return {"accepted": False, "verdict": None,
                "reason": "no_fresh_run_from_current_inputs",
                "head": current_head, "prior_receipts": receipts}
    return {"accepted": True, "verdict": fresh_result,
            "reason": "fresh_disposable_run",
            "head": current_head,
            "inputs": list(current_inputs),
            "prior_receipts": receipts}
