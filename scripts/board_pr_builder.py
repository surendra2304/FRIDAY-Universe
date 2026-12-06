#!/usr/bin/env python3
"""Build a validated coordinator board PR from hub claims/completions.

TASK-REL-135 (Speed Round 3): hand-built board hunks are the top rework
source. This tool replaces them: it applies a list of board events
(claims, releases, flips, evidence appends, new records) to a board copy
using text-level edits -- minimal hunks, the file's exact style -- with
guardrails that refuse the known rework classes, then runs the real
validator (scripts/validate_collaboration.py) on the result and refuses
to emit a board that fails.

Two input modes:
  --events PATH   JSON list of board events (the deterministic path; the
                  watch run assembles these from hub posts, or --from-hub
                  derives them).
  --from-hub PATH JSON list of hub comments (GitHub API shape) -- the tool
                  parses CLAIM / COMPLETE / RELEASE posts in the standard
                  formats into events, reports what it parsed and what it
                  skipped, then applies them.

Guardrails (a violation aborts the run, no output is written):
  - status must be a valid board state; owner must be a roster id.
  - flipping to MERGED/DEPLOYED/VERIFIED requires a pr citation
    (TASK-REL-087); with --merged-prs the cited PR must be merged.
  - flipping to VERIFIED/CLOSED requires all five evidence_keys
    (TASK-REL-107 gate 1); new records require live_proof_route (gate 2).
  - evidence is only ever appended, never dropped; exact duplicates are
    skipped (reported, not an error).
  - task order is preserved; new records go at the end of the tasks list.

The output board is validated with the real validator in a scratch
registry tree (the same pattern as scripts/tests/test_validate_collaboration.py).
Exit 0 only when the validator reports VALID; otherwise exit 1 and print
the validator's error. A diff summary is printed for the watch run to
review before shipping -- the live-board-PR leg still needs board-route
clearance (WATCH352 §F).

Usage (from the repository root):
  python3 scripts/board_pr_builder.py --board docs/collaboration/WORK_BOARD.yaml \
      --events /tmp/board_events.json --out /tmp/WORK_BOARD.new.yaml
  python3 scripts/board_pr_builder.py --board docs/collaboration/WORK_BOARD.yaml \
      --from-hub /tmp/hub_comments.json --hub 2451 \
      --events-out /tmp/board_events.json --out /tmp/WORK_BOARD.new.yaml
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
COLLAB = ROOT / "docs" / "collaboration"
VALIDATOR = ROOT / "scripts" / "validate_collaboration.py"

# The validator's own constants, re-declared here so the tool's guardrails
# match the gates exactly (importing the validator module is also possible,
# but the tool must work standalone from any cwd).
ALLOWED_TASK_STATES = {
    "PROPOSED", "AVAILABLE", "CLAIMED", "IN_PROGRESS", "BLOCKED",
    "IN_REVIEW", "MERGED", "DEPLOYED", "VERIFIED", "CLOSED",
}
POST_MERGE_STATES = {"MERGED", "DEPLOYED", "VERIFIED"}
TERMINAL_STATES = {"VERIFIED", "CLOSED"}
EVIDENCE_KEYS = (
    "diff", "ci_link", "deploy_proof", "live_probe_output", "non_author_verdict",
)
MERGED_PR_RULE_EFFECTIVE = "2026-11-23"
EVIDENCE_GATE_EFFECTIVE = "2026-11-28"

# Registry files the validator reads (same list as
# scripts/tests/test_validate_collaboration.py build_tree).
REGISTRY_FILES = (
    "docs/MASTER_PLAN.md",
    "docs/handoff.md",
    "docs/ARCHITECTURE_AS_BUILT.md",
    "docs/collaboration/README.md",
    "docs/collaboration/TEAM_ROSTER.yaml",
    "docs/collaboration/WORK_BOARD.yaml",
    "docs/collaboration/FILE_OWNERSHIP.yaml",
    "docs/collaboration/ACTIVITY_LOG.md",
    "docs/collaboration/DECISIONS.md",
    "docs/collaboration/HANDOFFS.md",
    "docs/collaboration/TASK_TEMPLATE.yaml",
    "docs/collaboration/HANDOFF_TEMPLATE.md",
)

IST = timezone(timedelta(hours=5, minutes=30))

TASK_ID_RE = re.compile(r"TASK-[A-Z0-9]+(?:-[A-Z0-9]+)*")
WORKER_RE = re.compile(r"Muse\s+(TP)?\s*(\d+)", re.IGNORECASE)
BRANCH_RE = re.compile(r"Branch:\**\s*`([^`]+)`")
BRANCH_RE_PLAIN = re.compile(r"Branch:\**\s*(\S+)")
PR_RE = re.compile(r"PR #(\d+)")
MERGED_STATE_RE = re.compile(r"merged\s+(YES|NO)", re.IGNORECASE)


class BoardBuilderError(Exception):
    """A guardrail refusal or an unrecoverable input problem."""


def now_ist_iso() -> str:
    """Current time in the board's updated_at style (IST, +05:30)."""
    return datetime.now(IST).strftime("%Y-%m-%dT%H:%M:%S+05:30")


def utc_to_ist_iso(value: str) -> str:
    """Convert a UTC ISO timestamp (e.g. a hub comment created_at) to IST.

    Falls back to the raw value when it cannot be parsed.
    """
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.astimezone(IST).strftime("%Y-%m-%dT%H:%M:%S+05:30")
    except ValueError:
        return value


def sq(value: str) -> str:
    """Render a string as a YAML single-quoted scalar ('' escapes ')."""
    return "'" + value.replace("'", "''") + "'"


def dq(value: str) -> str:
    """Render a string as a YAML double-quoted scalar (JSON escaping)."""
    return json.dumps(value, ensure_ascii=False)


def render_scalar(value: Any) -> str:
    """Render a board scalar the way the file does.

    Plain style (bare) for simple identifiers -- status, owner, branch,
    priority -- matching the board's convention (status: CLAIMED,
    owner: muse_4, branch: muse14/task-x). Single-quoted for everything
    else (dates, titles, next_action), which the file also quotes.
    """
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    text = str(value)
    if _PLAIN_SAFE.match(text) and text.lower() not in _RESERVED_WORDS:
        return text
    return sq(text)


_PLAIN_SAFE = re.compile(r"^[A-Za-z_][A-Za-z0-9_./-]*$")
_RESERVED_WORDS = {
    "null", "true", "false", "yes", "no", "on", "off", "y", "n",
}


def load_roster_ids(roster_path: Path) -> set[str]:
    """Roster ids from TEAM_ROSTER.yaml (the owner whitelist)."""
    try:
        roster = yaml.safe_load(roster_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise BoardBuilderError(f"Roster not found: {roster_path}") from exc
    collaborators = roster.get("collaborators") if isinstance(roster, dict) else None
    if not isinstance(collaborators, list):
        raise BoardBuilderError(f"{roster_path}: collaborators must be a list")
    ids = set()
    for person in collaborators:
        if isinstance(person, dict) and isinstance(person.get("id"), str):
            ids.add(person["id"])
    if not ids:
        raise BoardBuilderError(f"{roster_path}: no collaborator ids found")
    return ids


def load_merged_prs(path: Path) -> set[int]:
    """One merged PR number per line; blanks and '#' comments ignored."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError as exc:
        raise BoardBuilderError(f"Merged-PR list not found: {path}") from exc
    numbers: set[int] = set()
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            numbers.add(int(line))
        except ValueError as exc:
            raise BoardBuilderError(
                f"Merged-PR list {path}: not a PR number: {line!r}"
            ) from exc
    if not numbers:
        raise BoardBuilderError(
            f"Merged-PR list {path} is empty; cannot verify PR citations "
            "against an empty merged set (refusing to fail every citation)"
        )
    return numbers


# ---------------------------------------------------------------------------
# Board text model (node-tree positions, text-level edits)
# ---------------------------------------------------------------------------


class BoardText:
    """A board file as text plus the yaml.compose node tree over it.

    All edits are text-level (line spans from the node marks), so the
    output keeps the file's exact style and the diff is minimal hunks.
    Edits are collected and applied bottom-up so line numbers never shift.
    """

    def __init__(self, text: str):
        self.lines: list[str] = text.splitlines(keepends=True)
        self.root = yaml.compose(text)
        if not isinstance(self.root, yaml.MappingNode):
            raise BoardBuilderError("Board file must contain a YAML mapping")
        self.tasks_node = self._find_tasks_node()
        # task_id -> (record MappingNode, {field: (key_node, value_node)})
        self.records: dict[str, dict[str, Any]] = {}
        for task_node in self.tasks_node.value:
            if not isinstance(task_node, yaml.MappingNode):
                continue
            fields: dict[str, Any] = {}
            task_id: str | None = None
            for key_node, value_node in task_node.value:
                if isinstance(key_node, yaml.ScalarNode):
                    fields[key_node.value] = (key_node, value_node)
                    if key_node.value == "id" and isinstance(value_node, yaml.ScalarNode):
                        task_id = value_node.value
            if task_id is not None:
                self.records[task_id] = {"node": task_node, "fields": fields}
        self._edits: list[tuple[int, int, list[str]]] = []
        self.changes: list[str] = []

    def _find_tasks_node(self) -> yaml.SequenceNode:
        for key_node, value_node in self.root.value:
            if isinstance(key_node, yaml.ScalarNode) and key_node.value == "tasks":
                if not isinstance(value_node, yaml.SequenceNode):
                    raise BoardBuilderError("Board 'tasks' must be a sequence")
                return value_node
        raise BoardBuilderError("Board has no 'tasks' key")

    def _record_segment(self, task_id: str) -> tuple[int, int]:
        """Line span (0-indexed, end-exclusive) of one task record."""
        node = self.records[task_id]["node"]
        start = node.start_mark.line
        end = node.end_mark.line + 1
        return start, end

    def _field_span(self, task_id: str, field: str) -> tuple[int, int] | None:
        """Line span of a field's value node, or None when absent."""
        fields = self.records[task_id]["fields"]
        if field not in fields:
            return None
        _, value_node = fields[field]
        return value_node.start_mark.line, value_node.end_mark.line + 1

    def _field_line(self, task_id: str, field: str) -> int | None:
        """Line of a field's key node, or None when absent."""
        fields = self.records[task_id]["fields"]
        if field not in fields:
            return None
        key_node, _ = fields[field]
        return key_node.start_mark.line

    def _edit(self, start: int, end: int, new_lines: list[str]) -> None:
        """Queue a line-span replacement (applied bottom-up at flush)."""
        self._edits.append((start, end, new_lines))

    def set_field(self, task_id: str, field: str, value: Any) -> None:
        """Replace one scalar field's line (or insert it after pr:)."""
        rendered = f"    {field}: {render_scalar(value)}\n"
        span = self._field_span(task_id, field)
        if span is not None:
            self._edit(span[0], span[1], [rendered])
            return
        # Field absent: insert after the pr: line (the validator tests'
        # convention for evidence_keys / live_proof_route).
        anchor = self._field_line(task_id, "pr")
        if anchor is None:
            raise BoardBuilderError(
                f"{task_id}: cannot insert {field} (no pr: anchor line)"
            )
        self._edit(anchor + 1, anchor + 1, [rendered])

    def set_evidence_keys(self, task_id: str, keys: dict[str, str]) -> None:
        """Set (or merge into) the record's evidence_keys mapping."""
        fields = self.records[task_id]["fields"]
        if "evidence_keys" in fields:
            _, value_node = fields["evidence_keys"]
            existing: dict[str, Any] = {}
            if isinstance(value_node, yaml.MappingNode):
                for k, v in value_node.value:
                    if isinstance(k, yaml.ScalarNode) and isinstance(v, yaml.ScalarNode):
                        existing[k.value] = v.value
            merged = {**existing, **keys}
            lines = ["    evidence_keys:\n"] + [
                f"      {k}: {dq(v)}\n" for k, v in merged.items()
            ]
            span = (value_node.start_mark.line, value_node.end_mark.line + 1)
            # Replace from the key line, not just the value span.
            key_line = fields["evidence_keys"][0].start_mark.line
            self._edit(key_line, span[1], lines)
            return
        lines = ["    evidence_keys:\n"] + [
            f"      {k}: {dq(v)}\n" for k, v in keys.items()
        ]
        anchor = self._field_line(task_id, "pr")
        if anchor is None:
            raise BoardBuilderError(
                f"{task_id}: cannot insert evidence_keys (no pr: anchor line)"
            )
        self._edit(anchor + 1, anchor + 1, lines)

    def append_evidence(self, task_id: str, items: list[str]) -> list[str]:
        """Append evidence items; exact duplicates are skipped (returned)."""
        fields = self.records[task_id]["fields"]
        if "evidence" not in fields:
            raise BoardBuilderError(f"{task_id}: record has no evidence: field")
        _, value_node = fields["evidence"]
        existing: list[str] = []
        if isinstance(value_node, yaml.SequenceNode):
            for item in value_node.value:
                if isinstance(item, yaml.ScalarNode):
                    existing.append(item.value)
        appended: list[str] = []
        skipped: list[str] = []
        for item in items:
            if item in existing:
                skipped.append(item)
            else:
                appended.append(item)
                existing.append(item)
        if not appended:
            return skipped
        if isinstance(value_node, yaml.SequenceNode) and value_node.value:
            # Indentation of the existing items (read from the first one).
            first_line = self.lines[value_node.value[0].start_mark.line]
            indent = first_line[: len(first_line) - len(first_line.lstrip())]
            last_end = value_node.value[-1].end_mark.line + 1
            new_lines = [f"{indent}- {sq(item)}\n" for item in appended]
            self._edit(last_end, last_end, new_lines)
        else:
            # evidence: [] -- replace the flow-style empty list with a block.
            key_line = fields["evidence"][0].start_mark.line
            new_lines = ["    evidence:\n"] + [
                f"    - {sq(item)}\n" for item in appended
            ]
            self._edit(key_line, key_line + 1, new_lines)
        return skipped

    def insert_record(self, record_text: str) -> None:
        """Insert a new record at the end of the tasks list.

        The record goes just before the first top-level key after
        'tasks' (e.g. task_id_warnings:), so task order is preserved.
        """
        tasks_index = None
        for index, (key_node, _) in enumerate(self.root.value):
            if isinstance(key_node, yaml.ScalarNode) and key_node.value == "tasks":
                tasks_index = index
                break
        if tasks_index is None or tasks_index + 1 >= len(self.root.value):
            # No key after tasks: append at end of file.
            insert_at = len(self.lines)
        else:
            insert_at = self.root.value[tasks_index + 1][0].start_mark.line
        # Keep exactly one blank line before the following top-level key.
        lines = record_text.splitlines(keepends=True)
        if not lines[-1].endswith("\n"):
            lines[-1] += "\n"
        self._edit(insert_at, insert_at, lines)

    def flush(self) -> str:
        """Apply all queued edits bottom-up and return the new text."""
        for start, end, new_lines in sorted(self._edits, key=lambda e: e[0], reverse=True):
            self.lines[start:end] = new_lines
        self._edits = []
        return "".join(self.lines)


# ---------------------------------------------------------------------------
# Events
# ---------------------------------------------------------------------------


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise BoardBuilderError(message)


def _event_updated_at(event: dict[str, Any], default: str) -> str:
    value = event.get("updated_at") or default
    if not isinstance(value, str) or not value.strip():
        return default
    return value


def _check_pr_citation(
    task_id: str, status: str, pr: Any, merged_prs: set[int] | None
) -> None:
    """TASK-REL-087: post-merge states must cite a merged PR."""
    if status not in POST_MERGE_STATES:
        return
    _require(
        isinstance(pr, int) and not isinstance(pr, bool) and pr > 0,
        f"{task_id}: status {status} with null/invalid pr citation "
        "(must cite the merged PR number)",
    )
    if merged_prs is not None and pr not in merged_prs:
        raise BoardBuilderError(
            f"{task_id}: cites PR #{pr} which is not in the merged-PR list"
        )


def _check_evidence_keys(
    task_id: str, status: str, keys: dict[str, str] | None, existing: Any
) -> None:
    """TASK-REL-107 gate 1: terminal flips need all five evidence keys."""
    if status not in TERMINAL_STATES:
        return
    merged: dict[str, Any] = {}
    if isinstance(existing, dict):
        merged.update(existing)
    if isinstance(keys, dict):
        merged.update(keys)
    missing = [
        key
        for key in EVIDENCE_KEYS
        if not isinstance(merged.get(key), str) or not merged[key].strip()
    ]
    _require(
        not missing,
        f"{task_id}: status {status} missing evidence keys: " + ", ".join(missing),
    )


def render_record(event: dict[str, Any], now_iso: str) -> str:
    """Render a new board record in the file's exact style."""
    task_id = event["task_id"]
    title = event["title"]
    status = event.get("status", "AVAILABLE")
    owner = event.get("owner")
    branch = event.get("branch")
    pr = event.get("pr")
    priority = event.get("priority", "P2")
    created_at = event.get("created_at") or now_iso[:10]
    updated_at = _event_updated_at(event, now_iso)
    files = event.get("files") or []
    acceptance = event.get("acceptance") or []
    evidence = event.get("evidence") or []
    if isinstance(evidence, str):
        evidence = [evidence]
    route = event.get("live_proof_route")
    blockers = event.get("blockers") or []
    next_action = event["next_action"]
    lines = [
        f"  - id: {task_id}\n",
        f"    title: {sq(str(title))}\n",
        f"    status: {status}\n",
        f"    owner: {render_scalar(owner)}\n",
        f"    branch: {render_scalar(branch)}\n",
        f"    pr: {render_scalar(pr)}\n",
        "    contributors: []\n",
        f"    priority: {priority}\n",
        f"    created_at: {sq(str(created_at))}\n",
        f"    updated_at: {sq(str(updated_at))}\n",
    ]
    if files:
        lines.append("    files:\n")
        lines += [f"    - {item}\n" for item in files]
    else:
        lines.append("    files: []\n")
    if acceptance:
        lines.append("    acceptance:\n")
        lines += [f"    - {sq(str(item))}\n" for item in acceptance]
    else:
        lines.append("    acceptance: []\n")
    if evidence:
        lines.append("    evidence:\n")
        lines += [f"    - {sq(str(item))}\n" for item in evidence]
    else:
        lines.append("    evidence: []\n")
    if route:
        lines.append(f"    live_proof_route: {sq(str(route))}\n")
    if event.get("evidence_keys"):
        lines.append("    evidence_keys:\n")
        for key in EVIDENCE_KEYS:
            if key in event["evidence_keys"]:
                lines.append(f"      {key}: {dq(str(event['evidence_keys'][key]))}\n")
    if blockers:
        lines.append("    blockers:\n")
        lines += [f"    - {sq(str(item))}\n" for item in blockers]
    else:
        lines.append("    blockers: []\n")
    lines.append(f"    next_action: {sq(str(next_action))}\n")
    return "".join(lines)


def apply_events(
    board_text: str,
    events: list[dict[str, Any]],
    roster_ids: set[str],
    merged_prs: set[int] | None = None,
    now_iso: str | None = None,
) -> tuple[str, list[str]]:
    """Apply events to a board copy; return (new_text, change_summary).

    Raises BoardBuilderError on any guardrail violation; nothing is
    written on failure (the caller writes only on success).
    """
    now_iso = now_iso or now_ist_iso()
    board = BoardText(board_text)
    parsed = yaml.safe_load(board_text)
    by_id: dict[str, dict[str, Any]] = {
        t["id"]: t for t in parsed.get("tasks", []) if isinstance(t, dict)
    }
    summary: list[str] = []
    for index, event in enumerate(events):
        if not isinstance(event, dict):
            raise BoardBuilderError(f"event {index}: must be a mapping")
        task_id = event.get("task_id")
        action = event.get("action")
        _require(
            isinstance(task_id, str) and task_id.strip(),
            f"event {index}: missing task_id",
        )
        _require(
            action in ("claim", "release", "flip", "evidence", "new"),
            f"{task_id}: unknown action {action!r} "
            "(claim | release | flip | evidence | new)",
        )
        updated_at = _event_updated_at(event, now_iso)
        if action == "new":
            _require(
                task_id not in by_id,
                f"{task_id}: 'new' but the id already exists on the board",
            )
            _require(
                isinstance(event.get("title"), str) and event["title"].strip(),
                f"{task_id}: new record needs a non-empty title",
            )
            _require(
                isinstance(event.get("next_action"), str) and event["next_action"].strip(),
                f"{task_id}: new record needs a non-empty next_action",
            )
            _require(
                isinstance(event.get("live_proof_route"), str)
                and event["live_proof_route"].strip(),
                f"{task_id}: new record needs a non-empty live_proof_route "
                "(TASK-REL-107 gate 2)",
            )
            status = event.get("status", "AVAILABLE")
            _require(
                status in ALLOWED_TASK_STATES,
                f"{task_id}: invalid status {status!r}",
            )
            owner = event.get("owner")
            _require(
                owner is None or owner in roster_ids,
                f"{task_id}: owner {owner!r} is not registered",
            )
            _check_pr_citation(task_id, status, event.get("pr"), merged_prs)
            _check_evidence_keys(task_id, status, event.get("evidence_keys"), None)
            board.insert_record(render_record(event, now_iso))
            by_id[task_id] = {"status": status}
            summary.append(f"{task_id}: NEW record (status {status})")
            continue
        _require(
            task_id in by_id,
            f"{task_id}: not on the board (use action 'new' to add it)",
        )
        record = by_id[task_id]
        old_status = record.get("status")
        if action == "claim":
            status = "CLAIMED"
            owner = event.get("owner")
            branch = event.get("branch")
            _require(
                isinstance(owner, str) and owner in roster_ids,
                f"{task_id}: claim needs a registered owner (got {owner!r})",
            )
            _require(
                isinstance(branch, str) and branch.strip(),
                f"{task_id}: claim needs a branch name",
            )
            _check_pr_citation(task_id, status, event.get("pr"), merged_prs)
            board.set_field(task_id, "status", status)
            board.set_field(task_id, "owner", owner)
            board.set_field(task_id, "branch", branch)
            board.set_field(task_id, "pr", event.get("pr"))
            summary.append(
                f"{task_id}: {old_status} -> CLAIMED (owner {owner}, branch {branch})"
            )
        elif action == "release":
            status = "AVAILABLE"
            board.set_field(task_id, "status", status)
            board.set_field(task_id, "owner", None)
            board.set_field(task_id, "branch", None)
            summary.append(f"{task_id}: {old_status} -> AVAILABLE (released)")
        elif action == "flip":
            status = event.get("status", old_status)
            _require(
                status in ALLOWED_TASK_STATES,
                f"{task_id}: invalid status {status!r}",
            )
            owner = event.get("owner", record.get("owner"))
            if "owner" in event:
                _require(
                    owner is None or owner in roster_ids,
                    f"{task_id}: owner {owner!r} is not registered",
                )
            _check_pr_citation(task_id, status, event.get("pr", record.get("pr")), merged_prs)
            _check_evidence_keys(
                task_id, status, event.get("evidence_keys"), record.get("evidence_keys")
            )
            for field in ("status", "owner", "branch", "pr", "next_action", "live_proof_route"):
                if field in event:
                    board.set_field(task_id, field, event[field])
            if event.get("evidence_keys"):
                board.set_evidence_keys(task_id, event["evidence_keys"])
            summary.append(
                f"{task_id}: {old_status} -> {status}"
                + (f" (pr #{event['pr']})" if "pr" in event and event["pr"] else "")
                + (f" (owner {event['owner']})" if "owner" in event else "")
            )
        elif action == "evidence":
            pass  # evidence-only below; no status change.
        evidence = event.get("evidence")
        if evidence:
            items = [evidence] if isinstance(evidence, str) else list(evidence)
            items = [str(item) for item in items if isinstance(item, str) and item.strip()]
            _require(items, f"{task_id}: evidence must be non-empty string(s)")
            skipped = board.append_evidence(task_id, items)
            for item in items:
                if item not in skipped:
                    summary.append(f"{task_id}: evidence + {item[:100]}")
            for item in skipped:
                summary.append(f"{task_id}: evidence already present (skipped): {item[:100]}")
        if action in ("claim", "release", "flip"):
            if "next_action" in event:
                board.set_field(task_id, "next_action", event["next_action"])
        board.set_field(task_id, "updated_at", updated_at)
    return board.flush(), summary


# ---------------------------------------------------------------------------
# Hub parsing (--from-hub)
# ---------------------------------------------------------------------------


def worker_name_to_roster_id(header: str, roster_ids: set[str]) -> str | None:
    """Map a hub post's worker name ('Muse 14', 'Muse TP8') to a roster id.

    Returns None when the header names no worker the roster knows.
    """
    match = WORKER_RE.search(header)
    if not match:
        return None
    candidate = "muse_" + ("tp" if match.group(1) else "") + match.group(2)
    return candidate if candidate in roster_ids else None


def _work_pr_state(body: str) -> tuple[int | None, bool | None]:
    """The work PR and its merged state from a COMPLETE post.

    Prefers the 'work PR #N' mention (header or body) and the state word
    attached to that PR itself ('open' / 'MERGED'). The five-states
    line's 'merged YES/NO' is only a fallback: it can name a different
    PR (e.g. a merged evidence leg while the work PR is still open), so
    it must never override the PR's own state word. Returns
    (pr, merged) with merged None when the state cannot be told.
    """
    work = re.search(r"work PR #(\d+)", body, re.IGNORECASE)
    match = work or PR_RE.search(body)
    if not match:
        return None, None
    pr = int(match.group(1))
    after = body[match.end():]
    next_pr = re.search(r"PR #\d+", after)
    window = after[: next_pr.start()] if next_pr else after[:25]
    if re.search(r"\bopen\b", window, re.IGNORECASE):
        return pr, False
    if re.search(r"\bMERGED\b", window, re.IGNORECASE):
        return pr, True
    merged_match = MERGED_STATE_RE.search(body)
    if merged_match:
        return pr, merged_match.group(1).upper() == "YES"
    return pr, None


def _hub_date(created_at: Any) -> str:
    """A hub comment's created_at reduced to YYYY-MM-DD (for citations)."""
    if isinstance(created_at, str) and len(created_at) >= 10:
        return created_at[:10]
    return "unknown date"


def parse_hub_comments(
    comments: list[dict[str, Any]],
    hub: int,
    roster_ids: set[str],
) -> tuple[list[dict[str, Any]], list[str]]:
    """Parse hub comments into board events (conservative; reports skips).

    Understands the standard worker post formats:
      CLAIM   -- header 'CLAIM — TASK-XXX' + a 'Branch:' line -> claim.
      COMPLETE -- header 'TASK-XXX COMPLETE' + 'PR #N' + a 'merged YES/NO'
                  states line -> MERGED (pr N) or IN_REVIEW (pr N).
      RELEASE -- header 'TASK-XXX ... RELEASE(D)' -> AVAILABLE, owner null.
    WATCH / BE / verdict / free posts carry no board change and are
    skipped. Anything the parser cannot pin down is skipped with a
    reason -- the watch run reviews the report and supplies events for
    the skipped posts by hand. Returns (events, report_lines).
    """
    events: list[dict[str, Any]] = []
    report: list[str] = []
    for comment in comments:
        if not isinstance(comment, dict):
            continue
        comment_id = comment.get("id")
        body = comment.get("body") or ""
        if not isinstance(body, str) or not body.strip():
            continue
        header = body.splitlines()[0] if body.splitlines() else ""
        created = comment.get("created_at") or ""
        updated_at = utc_to_ist_iso(created) if isinstance(created, str) else now_ist_iso()
        date = _hub_date(created)
        task_match = TASK_ID_RE.search(header)
        # CLAIM: header names a task AND the body pushes a branch.
        if "CLAIM" in header and task_match and "Branch:" in body:
            task_id = task_match.group(0)
            owner = worker_name_to_roster_id(header, roster_ids)
            if owner is None:
                report.append(
                    f"comment {comment_id}: CLAIM {task_id} skipped -- "
                    "worker name not in roster"
                )
                continue
            branch_match = BRANCH_RE.search(body) or BRANCH_RE_PLAIN.search(body)
            if not branch_match:
                report.append(
                    f"comment {comment_id}: CLAIM {task_id} skipped -- "
                    "no branch name found"
                )
                continue
            branch = branch_match.group(1).strip()
            scope = ""
            scope_match = re.search(r"Scope:\**\s*(.+)", body)
            if scope_match:
                scope = scope_match.group(1).strip().splitlines()[0][:160]
            events.append(
                {
                    "task_id": task_id,
                    "action": "claim",
                    "owner": owner,
                    "branch": branch,
                    "pr": None,
                    "evidence": (
                        f"Claimed {date} (hub #{hub} comment {comment_id}); "
                        f"branch {branch}."
                    ),
                    "next_action": scope
                    or f"Claimed by {owner} (hub #{hub} comment {comment_id}); work in progress.",
                    "updated_at": updated_at,
                    "source": f"hub #{hub} comment {comment_id}",
                }
            )
            report.append(
                f"comment {comment_id}: CLAIM {task_id} -> {owner} / {branch}"
            )
            continue
        # COMPLETE: header names a task; the work PR + its own state decide.
        if "COMPLETE" in header and task_match:
            task_id = task_match.group(0)
            owner = worker_name_to_roster_id(header, roster_ids)
            pr, merged = _work_pr_state(body)
            if pr is None:
                report.append(
                    f"comment {comment_id}: COMPLETE {task_id} skipped -- "
                    "no PR number found"
                )
                continue
            if merged is None:
                report.append(
                    f"comment {comment_id}: COMPLETE {task_id} skipped -- "
                    "cannot tell merged from open (no states line)"
                )
                continue
            status = "MERGED" if merged else "IN_REVIEW"
            events.append(
                {
                    "task_id": task_id,
                    "action": "flip",
                    "status": status,
                    "owner": owner,
                    "pr": pr,
                    "evidence": (
                        f"Worker COMPLETE post (hub #{hub} comment {comment_id}); "
                        f"work PR #{pr} {'merged' if merged else 'open'}."
                    ),
                    "next_action": (
                        f"MERGED via PR #{pr} (hub #{hub} comment {comment_id})."
                        if merged
                        else f"Work PR #{pr} open; paired verdict + coordinator merge owed."
                    ),
                    "updated_at": updated_at,
                    "source": f"hub #{hub} comment {comment_id}",
                }
            )
            report.append(
                f"comment {comment_id}: COMPLETE {task_id} -> {status} (PR #{pr})"
            )
            continue
        # RELEASE: header names a task and says RELEASE(D).
        if task_match and ("RELEASED" in header or "RELEASE" in header):
            task_id = task_match.group(0)
            events.append(
                {
                    "task_id": task_id,
                    "action": "release",
                    "evidence": (
                        f"Released to the pool {date} "
                        f"(hub #{hub} comment {comment_id})."
                    ),
                    "next_action": (
                        "Returned to the pool; claim via hub "
                        f"#{hub} + branch push."
                    ),
                    "updated_at": updated_at,
                    "source": f"hub #{hub} comment {comment_id}",
                }
            )
            report.append(f"comment {comment_id}: RELEASE {task_id} -> AVAILABLE")
            continue
        report.append(
            f"comment {comment_id}: skipped (no board change recognised)"
        )
    return events, report


# ---------------------------------------------------------------------------
# Validation (real validator, scratch registry tree)
# ---------------------------------------------------------------------------


def validate_board_text(
    board_text: str,
    merged_prs: set[int] | None = None,
) -> tuple[bool, str]:
    """Run the real validator on a scratch registry holding this board.

    Returns (valid, validator_output). The scratch tree is the same shape
    as scripts/tests/test_validate_collaboration.py build_tree.
    """
    with tempfile.TemporaryDirectory(prefix="board-pr-builder-") as tmp:
        tree = Path(tmp)
        for rel in REGISTRY_FILES:
            src = ROOT / rel
            dst = tree / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        validator_dst = tree / "scripts" / "validate_collaboration.py"
        validator_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(VALIDATOR, validator_dst)
        (tree / "docs" / "collaboration" / "WORK_BOARD.yaml").write_text(
            board_text, encoding="utf-8"
        )
        args: list[str] = []
        if merged_prs is not None:
            prs_file = tree / "merged_prs.txt"
            prs_file.write_text(
                "\n".join(str(n) for n in sorted(merged_prs)) + "\n",
                encoding="utf-8",
            )
            args = ["--merged-prs", "merged_prs.txt"]
        result = subprocess.run(
            [sys.executable, "scripts/validate_collaboration.py", *args],
            cwd=tree,
            capture_output=True,
            text=True,
            timeout=300,
        )
        output = (result.stdout + result.stderr).strip()
        return result.returncode == 0, output


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build a validated coordinator board PR from hub "
        "claims/completions (TASK-REL-135)."
    )
    parser.add_argument(
        "--board",
        type=Path,
        default=COLLAB / "WORK_BOARD.yaml",
        help="Input board file (default: docs/collaboration/WORK_BOARD.yaml).",
    )
    parser.add_argument(
        "--events",
        type=Path,
        default=None,
        help="JSON list of board events to apply.",
    )
    parser.add_argument(
        "--from-hub",
        type=Path,
        default=None,
        dest="from_hub",
        help="JSON list of hub comments (GitHub API shape) to parse into events.",
    )
    parser.add_argument(
        "--hub",
        type=int,
        default=2451,
        help="Hub issue number, for citations (default: 2451).",
    )
    parser.add_argument(
        "--events-out",
        type=Path,
        default=None,
        help="Where to write the derived events JSON (--from-hub only).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output board file (default: <board>.new next to the input).",
    )
    parser.add_argument(
        "--merged-prs",
        type=Path,
        default=None,
        help="File with one merged PR number per line (TASK-REL-087 check).",
    )
    parser.add_argument(
        "--roster",
        type=Path,
        default=COLLAB / "TEAM_ROSTER.yaml",
        help="Roster file for owner validation.",
    )
    parser.add_argument(
        "--now",
        default=None,
        help="updated_at fallback, ISO with +05:30 (default: current IST).",
    )
    parser.add_argument(
        "--no-validate",
        action="store_true",
        help="Skip the validator run on the output (not recommended).",
    )
    args = parser.parse_args(argv)

    try:
        board_text = args.board.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"Board not found: {args.board}", file=sys.stderr)
        return 2
    roster_ids = load_roster_ids(args.roster)
    merged_prs = load_merged_prs(args.merged_prs) if args.merged_prs else None
    now_iso = args.now or now_ist_iso()

    try:
        if args.from_hub is not None:
            try:
                comments = json.loads(args.from_hub.read_text(encoding="utf-8"))
            except (FileNotFoundError, json.JSONDecodeError) as exc:
                print(f"Cannot read hub comments: {exc}", file=sys.stderr)
                return 2
            if not isinstance(comments, list):
                print("--from-hub file must contain a JSON list", file=sys.stderr)
                return 2
            events, report = parse_hub_comments(comments, args.hub, roster_ids)
            for line in report:
                print(f"hub: {line}")
            if args.events_out is not None:
                args.events_out.write_text(
                    json.dumps(events, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )
                print(f"events: wrote {len(events)} events to {args.events_out}")
            if not events:
                print("hub: no events derived; nothing to apply", file=sys.stderr)
                return 2
        elif args.events is not None:
            try:
                events = json.loads(args.events.read_text(encoding="utf-8"))
            except (FileNotFoundError, json.JSONDecodeError) as exc:
                print(f"Cannot read events: {exc}", file=sys.stderr)
                return 2
            if not isinstance(events, list):
                print("--events file must contain a JSON list", file=sys.stderr)
                return 2
        else:
            print("One of --events or --from-hub is required", file=sys.stderr)
            return 2
        new_text, summary = apply_events(
            board_text, events, roster_ids, merged_prs, now_iso
        )
    except BoardBuilderError as exc:
        print(f"BOARD PR BUILDER REFUSED: {exc}", file=sys.stderr)
        return 1

    out_path = args.out or args.board.with_suffix(".yaml.new")
    out_path.write_text(new_text, encoding="utf-8")
    print(f"board: wrote {out_path} ({len(summary)} change(s))")
    for line in summary:
        print(f"  {line}")

    if args.no_validate:
        print("validate: skipped (--no-validate); board NOT verified")
        return 0
    valid, output = validate_board_text(new_text, merged_prs)
    print(output)
    if not valid:
        print(
            "VALIDATION FAILED -- do not ship this board; fix the events "
            "and re-run.",
            file=sys.stderr,
        )
        return 1
    print("VALIDATION PASSED -- board is shippable (watch run reviews the diff).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
