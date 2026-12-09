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

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    try:
        counts = validate(json.loads((args.root / "tasks.json").read_text(encoding="utf-8")),
                          (args.root / "index.csv").read_text(encoding="utf-8"))
    except (ValueError, OSError, csv.Error) as exc:
        print(f"Invalid task pool: {exc}", file=sys.stderr)
        return 1
    print(f"Validated {sum(counts.values())} tasks; index and dependencies match "
          f"({counts['redesign']} redesigns, {counts['new']} new).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
