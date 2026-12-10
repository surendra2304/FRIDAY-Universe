#!/usr/bin/env python3
"""Generate the non-executable holds index from the verified source ledgers."""
import argparse
import io
import csv
from collections import Counter
from pathlib import Path

SOURCE_REVIEW = {
    "blocked_authoritative_source", "hold_authoritative_source",
    "hold_inactive_pending_lineage", "hold_conflicting_original_dispositions",
    "hold_named_self_upgrade_evidence", "hold_ambiguous_disposition",
    "hold_authoritative_scope_delta", "hold_bundle_missing_member_contracts",
    "hold_historical_contract_scope", "hold_successor_binding",
}
HISTORICAL_PROOF = {
    "hold_historical_ci_evidence", "hold_historical_regression_dataset",
    "hold_historical_checkpoint_evidence", "hold_historical_incident_evidence",
}
DEMO_RESEARCH = {
    "hold_demo_research_scope", "hold_demo_production_scope", "hold_demo_evidence_scope",
    "hold_demo_pricing_scope",
}
EXCLUDED = {
    "hold_outside_ten_agent_execution", "hold_safety_scope",
}
NAMES = {
    "recover_original_contract": SOURCE_REVIEW,
    "recover_existing_proof": HISTORICAL_PROOF,
    "demo_only_research_or_receipts": DEMO_RESEARCH,
    "exclude_from_active_execution": EXCLUDED,
}

def render(root: Path) -> tuple[str, Counter]:
    hits = []
    for p in sorted(root.glob("review-batch-*-sources.csv")):
        with p.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                status = row.get("queue_disposition", row.get("disposition", ""))
                if not status.startswith(("hold_", "blocked_")):
                    continue
                group = next((k for k, known in NAMES.items() if status in known),
                             "verify_current_scope_and_authority")
                related = next((row.get(k) for k in ("queue_tasks", "queue_task",
                             "related_queue_tasks", "related_not_substitute") if row.get(k)), "")
                unblocking = next((row.get(k) for k in ("next_step", "retained_scope",
                                 "scope_note", "historical_gap", "retained_variant") if row.get(k)), "")
                if row.get("historical_gap") and row["historical_gap"] != unblocking:
                    unblocking += " " + row["historical_gap"]
                if not unblocking.strip():
                    raise ValueError(f"{row['assignment_id']}: hold requires a reason")
                hits.append((row["assignment_id"], row["lane"], status, group,
                             p.name, row["legacy_id"], row["source_location"],
                             related, unblocking))
    if len({r[0] for r in hits}) != len(hits):
        raise ValueError("duplicate holds assignment")
    output = io.StringIO(newline="")
    w = csv.writer(output, lineterminator="\n")
    w.writerow(("assignment_id","lane","disposition","next_action_group","decision_ledger",
                "legacy_id","source_location","related_tasks_not_substitutes","reason_or_next_evidence"))
    w.writerows(sorted(hits))

    return output.getvalue(), Counter(r[3] for r in hits)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--check", action="store_true", help="compare without changing the index")
    args = parser.parse_args()
    generated, counts = render(args.root)
    path = args.root / "holds-index.csv"
    if args.check:
        if not path.exists() or path.read_bytes() != generated.encode("utf-8"):
            parser.exit(1, "holds-index.csv does not match the source ledgers\n")
    else:
        path.write_bytes(generated.encode("utf-8"))
    print(f"{sum(counts.values())} held records: " +
          ", ".join(f"{name}={count}" for name, count in counts.most_common()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
