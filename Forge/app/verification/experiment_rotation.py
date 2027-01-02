"""UTP-180: rotate idle experiment selection from completed work.

Selection is driven by completed ledger rows only. Skipped rows spend
no quota and rotate no counters. A discarded mutation is not retried
for identical context, but a materially changed context is separately
recorded and eligible. When a different eligible spec exists it is
preferred over a same-spec runner-up.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable
import math


@dataclass(frozen=True)
class Candidate:
    spec: str
    mutation: str
    rank: float


@dataclass(frozen=True)
class LedgerRow:
    spec: str
    mutation: str
    status: str  # completed | skipped | discarded
    context: str


def select_next(candidates: Iterable[Candidate],
                ledger: Iterable[LedgerRow], *, context: str) -> dict[str, Any]:
    try:
        rows = [r for r in ledger if isinstance(r, LedgerRow)
                and isinstance(r.spec, str) and r.spec.strip()
                and isinstance(r.mutation, str) and r.mutation.strip()
                and isinstance(r.context, str)]
    except TypeError:
        rows = []
    context = context.strip() if isinstance(context, str) else context
    completed = [row for row in rows if row.status == "completed"]
    skipped = [row for row in rows if row.status == "skipped"]
    discarded_same = {(row.spec.strip(), row.mutation.strip()) for row in rows
                      if row.status == "discarded" and row.context.strip() == context}
    last_completed_spec = completed[-1].spec.strip() if completed else None
    def _finite_rank(v):
        try:
            return math.isfinite(float(v))
        except OverflowError:
            return False
    def _valid(c):
        return (isinstance(c, Candidate)
                and isinstance(c.spec, str) and c.spec.strip()
                and isinstance(c.mutation, str) and c.mutation.strip()
                and not isinstance(c.rank, bool)
                and isinstance(c.rank, (int, float))
                and _finite_rank(c.rank))
    try:
        cand_list = list(candidates)
    except TypeError:
        cand_list = []
    eligible = [candidate for candidate in cand_list
                if _valid(candidate)
                and (candidate.spec.strip(), candidate.mutation.strip()) not in discarded_same]
    eligible.sort(key=lambda candidate: -candidate.rank)
    selected = None
    for candidate in eligible:
        if candidate.spec.strip() != last_completed_spec:
            selected = candidate
            break
    if selected is None and eligible:
        selected = eligible[0]
    return {
        "selected": ({"spec": selected.spec.strip(), "mutation": selected.mutation.strip()}
                     if selected else None),
        "context": context,
        "quota_spent": len(completed),
        "rotation_counter": len(completed),
        "skipped_rows": len(skipped),
        "skipped_quota_spent": 0,
    }
