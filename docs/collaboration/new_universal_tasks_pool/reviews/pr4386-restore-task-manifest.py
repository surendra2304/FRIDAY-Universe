"""Restore the #4386 task manifest from a known-good base and the PR's intact index.

From the repository, rerun only after verifying this is still the intended repair:
  git show 43f031687438e04937ee1a5c71a397db47f0c0c6:docs/collaboration/new_universal_tasks_pool/tasks.json > /tmp/4386-base.json
  python pr4386-restore-task-manifest.py /tmp/4386-base.json docs/collaboration/new_universal_tasks_pool/index.csv > /tmp/4386-restored.json
Review the result before replacing tasks.json. Nothing is written in place.
"""
import csv
import json
import sys


def main(base_path, index_path):
    with open(base_path, encoding="utf-8") as source:
        manifest = json.load(source)
    with open(index_path, encoding="utf-8", newline="") as source:
        index = list(csv.DictReader(source))
    tasks = manifest["tasks"]
    ids = [row["id"] for row in tasks]
    if len(ids) != 278 or len(set(ids)) != 278 or ids != [row["id"] for row in index]:
        raise SystemExit("Task index does not match the 278 unique base IDs in order")
    expected_changes = {
        "UTP-003", "UTP-008", "UTP-012", "UTP-035", "UTP-036", "UTP-039",
        "UTP-040", "UTP-041", "UTP-218", "UTP-224", "UTP-235", "UTP-244",
        "UTP-249", "UTP-255", "UTP-257",
    }
    changes = set()
    for task, row in zip(tasks, index):
        if any(task[key] != row[key] for key in ("title", "lane", "origin")):
            raise SystemExit(f"Task index changed a definition: {task['id']}")
        if task["status"] != row["status"]:
            if row["status"] != "implemented":
                raise SystemExit(f"Unexpected status transition: {task['id']}")
            changes.add(task["id"])
            task["status"] = row["status"]
    if changes != expected_changes:
        raise SystemExit("Status deltas differ from the reviewed PR head")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(*sys.argv[1:])
