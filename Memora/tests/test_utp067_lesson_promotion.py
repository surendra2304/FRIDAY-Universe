"""UTP-067: automatically promote only eligible, supported lessons."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from memora_upgrade.lesson_promotion import LessonPromotionScheduler

ELIGIBLE = {
    "lesson_id": "lesson-1",
    "eligible": True,
    "supported": True,
    "source_ids": ["src-1", "src-2"],
    "intended_scope": "SHARED",
    "allowed_readers": ["agent-a", "agent-b"],
    "text": "Synthetic lesson text.",
}
INELIGIBLE = {
    "lesson_id": "lesson-2",
    "eligible": False,
    "supported": False,
    "source_ids": [],
    "intended_scope": "UNIVERSAL",
    "allowed_readers": ["everyone"],
    "text": "Ambiguous sample.",
}


def test_exactly_one_eligible_promotion_with_lineage_and_scope():
    sched = LessonPromotionScheduler()
    receipts = sched.sweep([ELIGIBLE, INELIGIBLE])
    promoted = [r for r in receipts if r["status"] == "promoted"]
    assert len(promoted) == 1
    assert promoted[0]["source_ids"] == ["src-1", "src-2"]
    assert promoted[0]["intended_scope"] == "SHARED"
    assert promoted[0]["text"] == "Synthetic lesson text."
    assert sched.allowed_readers("lesson-1") == ("agent-a", "agent-b")


def test_ineligible_neither_promotes_nor_broadens_visibility():
    sched = LessonPromotionScheduler()
    receipt = sched.sweep([INELIGIBLE])[0]
    assert receipt["status"] == "not_promoted"
    assert receipt["visibility_broadened"] is False
    assert sched.allowed_readers("lesson-2") == ()
    assert sched.snapshot()["promotion_count"] == 0


def test_replay_retains_single_receipt_no_fabricated_text():
    sched = LessonPromotionScheduler()
    first = sched.sweep([ELIGIBLE])[0]
    replay = sched.sweep([ELIGIBLE])[0]
    assert first["replayed"] is False and replay["replayed"] is True
    assert replay["text"] == first["text"] == "Synthetic lesson text."
    assert sched.snapshot()["promotion_count"] == 1


def test_unsupported_or_ambiguous_never_promotes():
    sched = LessonPromotionScheduler()
    for candidate in (
        {**ELIGIBLE, "lesson_id": "x1", "supported": False},
        {**ELIGIBLE, "lesson_id": "x2", "source_ids": []},
        {**ELIGIBLE, "lesson_id": "x3", "allowed_readers": []},
        {**ELIGIBLE, "lesson_id": "x4", "text": ""},
    ):
        assert sched.sweep([candidate])[0]["status"] == "not_promoted"
    assert sched.snapshot()["promotion_count"] == 0


def test_m16_credential_separator_variants_never_promoted():
    import json as _json
    for bad in ("sk.live_abc123", "ghp.abc123", "xoxb_abc123", "eyJabc.def.ghi", "\u0301\u0302"):
        cand = dict(ELIGIBLE, lesson_id=bad)
        result = LessonPromotionScheduler().sweep([cand])[0]
        assert result["status"] == "not_promoted", bad
        assert bad not in _json.dumps(result), bad
