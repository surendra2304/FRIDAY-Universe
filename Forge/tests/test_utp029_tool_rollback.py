"""UTP-029 acceptance tests: disposable Forge tool rollback + scoped lesson.

Runnable under pytest or directly: python3 test_utp029_tool_rollback.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tool_rollback import (  # noqa: E402
    LessonStore,
    Receipt,
    RollbackBlocked,
    ScopeDenied,
    VersionedTool,
    restore_and_learn,
)

OWNER = "test-only-owner-identity"
UNRELATED = "test-only-unrelated-identity"
CONSUMER_INPUT = "synthetic-consumer-input"


def _tool_with_regression() -> VersionedTool:
    tool = VersionedTool(name="disposable-forge-tool")
    tool.publish("r1", lambda text: f"ok:{text}")
    tool.publish("r2", lambda text: (_ for _ in ()).throw(ValueError("regression")))
    return tool


def test_rollback_restores_prior_revision_and_consumer_passes():
    tool = _tool_with_regression()
    failing = tool.run_consumer(CONSUMER_INPUT)
    assert not failing.ok and failing.revision == "r2"
    store = LessonStore()
    passing, lesson = restore_and_learn(tool, CONSUMER_INPUT, failing, store, OWNER)
    assert tool.active == "r1"
    assert passing.ok and passing.revision == "r1"
    assert passing.output == f"ok:{CONSUMER_INPUT}"
    # Lesson references both revisions and both receipts, payload redacted.
    assert lesson.regressed_revision == "r2"
    assert lesson.restored_revision == "r1"
    assert lesson.failing_receipt_id == failing.receipt_id
    assert lesson.passing_receipt_id == passing.receipt_id
    assert CONSUMER_INPUT not in lesson.summary
    assert OWNER not in lesson.summary


def test_private_lesson_unreadable_by_unrelated_identity():
    tool = _tool_with_regression()
    failing = tool.run_consumer(CONSUMER_INPUT)
    store = LessonStore()
    _, lesson = restore_and_learn(tool, CONSUMER_INPUT, failing, store, OWNER)
    assert store.read(lesson.lesson_id, OWNER) is lesson
    try:
        store.read(lesson.lesson_id, UNRELATED)
    except ScopeDenied:
        pass
    else:
        raise AssertionError("unrelated identity read a private lesson")


def test_missing_prior_revision_blocks_without_restored_claim():
    tool = VersionedTool(name="disposable-forge-tool")
    tool.publish("r2", lambda text: (_ for _ in ()).throw(ValueError("regression")))
    failing = tool.run_consumer(CONSUMER_INPUT)
    assert not failing.ok
    store = LessonStore()
    try:
        restore_and_learn(tool, CONSUMER_INPUT, failing, store, OWNER)
    except RollbackBlocked as exc:
        assert "not restored" in str(exc)
    else:
        raise AssertionError("rollback claimed success with no prior revision")
    assert tool.active == "r2"  # unchanged; no restored-service claim
    assert store._lessons == {}


def test_mismatched_receipt_leaves_active_and_store_unchanged():
    tool = _tool_with_regression()
    failing = tool.run_consumer(CONSUMER_INPUT)
    assert not failing.ok
    variants = [
        # wrong tool
        Receipt(failing.receipt_id, "other-tool", failing.revision,
                failing.consumer_input, False, failing.output),
        # stale revision (not the current active revision)
        Receipt(failing.receipt_id, failing.tool, "r1",
                failing.consumer_input, False, failing.output),
        # different consumer input
        Receipt(failing.receipt_id, failing.tool, failing.revision,
                "other-input", False, failing.output),
        # passing receipt, not a failure
        Receipt(failing.receipt_id, failing.tool, failing.revision,
                failing.consumer_input, True, failing.output),
        # receipt id inconsistent with its fields
        Receipt("rcpt-stale", failing.tool, failing.revision,
                failing.consumer_input, False, failing.output),
    ]
    for bad in variants:
        store = LessonStore()
        try:
            restore_and_learn(tool, CONSUMER_INPUT, bad, store, OWNER)
        except RollbackBlocked as exc:
            assert "not restored" in str(exc)
        else:
            raise AssertionError(f"mismatched receipt accepted: {bad}")
        assert tool.active == "r2"  # unchanged
        assert store._lessons == {}  # no lesson written


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print(f"{len(tests)}/{len(tests)} passed")
