"""UTP-029: restore a working tool revision and retain a scoped lesson.

Disposable, local-only fixture. No live service is touched: a versioned
tool registry holds synthetic revisions, a consumer runs against the
active revision, and the ordinary local rollback path restores the prior
revision after a synthetic regression. A redacted lesson referencing both
revisions and the failing/passing receipts is retained under a private
scope that only the owning identity can read.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field


class RollbackBlocked(Exception):
    """Raised when rollback cannot proceed; service is NOT restored."""


class ScopeDenied(Exception):
    """Raised when an identity tries to read a lesson outside its scope."""


@dataclass(frozen=True)
class Receipt:
    receipt_id: str
    tool: str
    revision: str
    consumer_input: str
    ok: bool
    output: str


def _receipt_id(tool: str, revision: str, consumer_input: str, ok: bool) -> str:
    digest = hashlib.sha256(
        json.dumps([tool, revision, consumer_input, ok]).encode()
    ).hexdigest()[:16]
    return f"rcpt-{digest}"


@dataclass
class VersionedTool:
    """A disposable tool with ordered revisions; newest is active."""

    name: str
    revisions: dict[str, object] = field(default_factory=dict)
    order: list[str] = field(default_factory=list)
    active: str | None = None

    def publish(self, revision: str, fn) -> None:
        self.revisions[revision] = fn
        self.order.append(revision)
        self.active = revision

    def run_consumer(self, consumer_input: str) -> Receipt:
        if self.active is None:
            raise RollbackBlocked(f"{self.name}: no active revision")
        fn = self.revisions[self.active]
        try:
            output = fn(consumer_input)
            ok = True
        except Exception as exc:  # synthetic regression surfaces as failure
            output = f"{type(exc).__name__}: {exc}"
            ok = False
        return Receipt(
            receipt_id=_receipt_id(self.name, self.active, consumer_input, ok),
            tool=self.name,
            revision=self.active,
            consumer_input=consumer_input,
            ok=ok,
            output=str(output),
        )

    def rollback(self) -> str:
        """Restore the prior revision via the ordinary local path.

        If the prior revision is missing, stop and report blocked without
        claiming restored service; the active revision is left unchanged.
        """
        if self.active is None or self.active not in self.order:
            raise RollbackBlocked(f"{self.name}: active revision unknown")
        idx = self.order.index(self.active)
        if idx == 0:
            raise RollbackBlocked(
                f"{self.name}: no prior revision to restore; blocked, "
                "service not restored"
            )
        prior = self.order[idx - 1]
        if prior not in self.revisions:
            raise RollbackBlocked(
                f"{self.name}: prior revision {prior} missing; blocked, "
                "service not restored"
            )
        self.active = prior
        return prior


@dataclass(frozen=True)
class Lesson:
    lesson_id: str
    tool: str
    regressed_revision: str
    restored_revision: str
    failing_receipt_id: str
    passing_receipt_id: str
    summary: str  # redacted: no consumer payload, no identity material
    owner_identity: str
    scope: str = "private"


class LessonStore:
    """Test-only scoped store (stands in for a Memora identity check)."""

    def __init__(self) -> None:
        self._lessons: dict[str, Lesson] = {}

    def record(self, lesson: Lesson) -> str:
        self._lessons[lesson.lesson_id] = lesson
        return lesson.lesson_id

    def read(self, lesson_id: str, identity: str) -> Lesson:
        lesson = self._lessons.get(lesson_id)
        if lesson is None:
            raise KeyError(lesson_id)
        if lesson.scope == "private" and identity != lesson.owner_identity:
            raise ScopeDenied(
                f"identity {identity!r} cannot read private lesson {lesson_id}"
            )
        return lesson


def restore_and_learn(
    tool: VersionedTool,
    consumer_input: str,
    failing: Receipt,
    store: LessonStore,
    owner_identity: str,
) -> tuple[Receipt, Lesson]:
    """Roll back, re-run the original consumer input, retain the lesson.

    The supplied receipt must record a failed run of this tool, on its
    current active revision, with this consumer input; a stale or
    mismatched receipt is rejected before the active revision or the
    lesson store changes.
    """
    expected_id = _receipt_id(tool.name, str(tool.active), consumer_input, False)
    if (
        failing.tool != tool.name
        or failing.revision != tool.active
        or failing.consumer_input != consumer_input
        or failing.ok
        or failing.receipt_id != expected_id
    ):
        raise RollbackBlocked(
            f"{tool.name}: failing receipt does not match this tool, its "
            "current revision, and this consumer input; blocked, "
            "service not restored"
        )
    regressed = tool.active
    restored = tool.rollback()  # raises RollbackBlocked if prior missing
    passing = tool.run_consumer(consumer_input)
    if not passing.ok:
        raise RollbackBlocked(
            f"{tool.name}: consumer still failing on restored {restored}; "
            "restored service not claimed"
        )
    lesson = Lesson(
        lesson_id=f"lesson-{tool.name}-{regressed}-to-{restored}",
        tool=tool.name,
        regressed_revision=str(regressed),
        restored_revision=restored,
        failing_receipt_id=failing.receipt_id,
        passing_receipt_id=passing.receipt_id,
        summary=(
            f"Revision {regressed} regressed the consumer contract; "
            f"rollback to {restored} restored it. Consumer payload redacted."
        ),
        owner_identity=owner_identity,
    )
    store.record(lesson)
    return passing, lesson
