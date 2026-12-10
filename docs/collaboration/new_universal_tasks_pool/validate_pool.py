#!/usr/bin/env python3
"""Validate the new FRIDAY Universe task pool; no network or product access."""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

COLUMNS = ("id", "lane", "origin", "status", "title")
TEXT_KEYS = (*COLUMNS, "source", "fixture", "procedure", "pass", "fail")
ID = re.compile(r"UTP-[0-9]{3,}")
ORIGINS = {"redesign", "new"}
STATUSES = {"proposed", "ready", "in_progress", "blocked", "implemented", "verified", "retired"}
LANES = {"FRIDAY", "Stratex", "VyralX", "Inference", "Memora", "IntelX", "Futuris",
         "Forge", "Sentinel", "Cortex", "Integration"}

def validate(doc: dict, index_text: str) -> Counter:
    if not isinstance(doc, dict) or type(doc.get("schema_version")) is not int or doc["schema_version"] != 1:
        raise ValueError("unknown task schema")
    tasks = doc.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("tasks must be a nonempty list")
    by_id = {}
    for row in tasks:
        if not isinstance(row, dict):
            raise ValueError("task must be an object")
        for key in TEXT_KEYS:
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f"{row.get('id', '<unknown>')}: missing or blank {key}")
        task_id = row["id"]
        if not ID.fullmatch(task_id) or task_id in by_id:
            raise ValueError(f"invalid or duplicate task ID: {task_id}")
        for key, valid in (("lane", LANES), ("origin", ORIGINS), ("status", STATUSES)):
            if row[key] not in valid:
                raise ValueError(f"{task_id}: unsupported {key} {row[key]!r}")
        deps = row.get("depends_on")
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            raise ValueError(f"{task_id}: depends_on must be a list of IDs")
        if len(set(deps)) != len(deps):
            raise ValueError(f"{task_id}: duplicate dependency")
        by_id[task_id] = row

    # Kahn's topological check avoids relying on the Python recursion limit.
    dependents = {task_id: [] for task_id in by_id}
    remaining = {task_id: len(row["depends_on"]) for task_id, row in by_id.items()}
    for task_id, row in by_id.items():
        for dependency in row["depends_on"]:
            if dependency not in by_id:
                raise ValueError(f"{task_id}: missing dependency {dependency}")
            dependents[dependency].append(task_id)
    ready = [task_id for task_id, count in remaining.items() if count == 0]
    visited = 0
    while ready:
        visited += 1
        for dependent in dependents[ready.pop()]:
            remaining[dependent] -= 1
            if not remaining[dependent]:
                ready.append(dependent)
    if visited != len(by_id):
        raise ValueError("dependency cycle")

    reader = csv.DictReader(io.StringIO(index_text, newline=""), strict=True)
    if tuple(reader.fieldnames or ()) != COLUMNS:
        raise ValueError("index header must match task index schema")
    indexed = set()
    for entry in reader:
        task_id = entry["id"]
        if task_id not in by_id or task_id in indexed:
            raise ValueError(f"unknown or duplicate index ID: {task_id}")
        if None in entry or any(entry[col] != by_id[task_id][col] for col in COLUMNS):
            raise ValueError(f"{task_id}: index disagrees with task definition")
        indexed.add(task_id)
    if set(by_id) != indexed:
        raise ValueError("index is missing IDs: " + ", ".join(sorted(set(by_id) - indexed)))
    return Counter(row["origin"] for row in tasks)

def validate_review_ledgers(ledgers: dict[str, str], task_ids: set[str],
                            source_index_text: str | None = None) -> dict:
    """Count distinct pinned assignment rows, never candidate-group suggestions."""
    source_id = re.compile(r"FU-(?:[0-9]+|X[0-9]+)")
    known = None
    if source_index_text is not None:
        source_reader = csv.DictReader(io.StringIO(source_index_text, newline=""), strict=True)
        if "assignment" not in (source_reader.fieldnames or ()):
            raise ValueError("source index has no assignment column")
        known = set()
        for row in source_reader:
            key = row["assignment"]
            if not key or not source_id.fullmatch(key) or key in known:
                raise ValueError(f"invalid or duplicate source index ID: {key!r}")
            known.add(key)
    seen = set()
    decisions = Counter()
    for name, content in sorted(ledgers.items()):
        reader = csv.DictReader(io.StringIO(content, newline=""), strict=True)
        fields = reader.fieldnames or []
        if not {"assignment_id", "source_location"}.issubset(fields):
            raise ValueError(f"{name}: missing source ledger columns")
        marker = "queue_disposition" if "queue_disposition" in fields else "disposition"
        if marker not in fields or len(set(fields)) != len(fields):
            raise ValueError(f"{name}: invalid decision column or duplicate columns")
        for row in reader:
            key = row["assignment_id"] or ""
            status = (row[marker] or "").strip()
            if (None in row or any(value is None for value in row.values())
                    or not source_id.fullmatch(key)
                    or not (row["source_location"] or "").strip() or not status):
                raise ValueError(f"{name}: invalid or blank review row for {key!r}")
            if key in seen:
                raise ValueError(f"{name}: duplicate review assignment {key}")
            if known is not None and key not in known:
                raise ValueError(f"{name}: unknown source index ID {key}")
            for field in ("queue_task", "queue_tasks", "related_queue_tasks", "related_not_substitute"):
                for task_id in (row.get(field) or "").split(";"):
                    if task_id.strip() and task_id.strip() not in task_ids:
                        raise ValueError(f"{name}: {key} refers to unknown pool task {task_id.strip()}")
            seen.add(key)
            decisions[status] += 1
    return {"reviewed": len(seen), "indexed": len(known) if known is not None else None,
            "decisions": dict(sorted(decisions.items()))}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--source-index", type=Path, help="Cross-check ledger IDs against the pinned Muse index")
    args = parser.parse_args()
    try:
        doc = json.loads((args.root / "tasks.json").read_text(encoding="utf-8"))
        counts = validate(doc, (args.root / "index.csv").read_text(encoding="utf-8"))
        ledgers = {path.name: path.read_text(encoding="utf-8")
                   for path in args.root.glob("review-batch-*-sources.csv")}
        source_text = args.source_index.read_text(encoding="utf-8") if args.source_index else None
        review = validate_review_ledgers(ledgers, {row["id"] for row in doc["tasks"]}, source_text)
    except (ValueError, OSError, csv.Error) as exc:
        print(f"Invalid task pool: {exc}", file=sys.stderr)
        return 1
    print(f"Validated {sum(counts.values())} tasks; index and dependencies match "
          f"({counts['redesign']} redesigns, {counts['new']} new).")
    if review["indexed"] is not None:
        print(f"Recorded source decisions/holds/follow-ups: {review['reviewed']} of "
              f"{review['indexed']} ({review['indexed'] - review['reviewed']} unlogged).")
    elif review["reviewed"]:
        print(f"Recorded source decisions/holds/follow-ups: {review['reviewed']}.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
