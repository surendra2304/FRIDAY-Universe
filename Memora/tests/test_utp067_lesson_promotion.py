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


def test_m16_blank_identities_not_promoted():
    good = {"lesson_id": " l1 ", "source_ids": [" s1 ", "s1"],
            "eligible": True, "supported": True,
            "intended_scope": " scope ", "allowed_readers": [" owner "],
            "text": " lesson "}
    out = LessonPromotionScheduler().sweep([good])[0]
    assert out["status"] == "promoted" and out["lesson_id"] == "l1"
    for bad in ({**good, "allowed_readers": "owner"},
                {**good, "source_ids": [" "]},
                {**good, "text": " "}):
        assert LessonPromotionScheduler().sweep([bad])[0]["status"] == "not_promoted"


def test_m16_aliasing_verbatim_and_conflict_replay():
    sched = LessonPromotionScheduler()
    first = sched.sweep([dict(ELIGIBLE, text="  verbatim  ")])[0]
    assert first["text"] == "  verbatim  "
    first["source_ids"].append("evil")
    assert sched.snapshot()["promotions"][0]["source_ids"] == ["src-1", "src-2"]
    replay = sched.sweep([dict(ELIGIBLE, eligible=False)])[0]
    assert replay["replayed"] is True and replay["conflict"] is True
    assert sched.sweep([dict(ELIGIBLE, lesson_id="x9", source_ids={"s": 1})])[0]["status"] == "not_promoted"


def test_m16_secret_text_not_promoted():
    bad = dict(ELIGIBLE, lesson_id="sec1", text="api_key=abc123")
    assert LessonPromotionScheduler().sweep([bad])[0]["status"] == "not_promoted"


def test_padded_duplicates_collapse_once():
    cand = dict(ELIGIBLE, lesson_id="dup1",
                source_ids=[" s1 ", "s1", "s2", " s2"],
                allowed_readers=[" agent-a", "agent-a "])
    out = LessonPromotionScheduler().sweep([cand])[0]
    assert out["status"] == "promoted"
    assert out["source_ids"] == ["s1", "s2"]
    assert out["allowed_readers"] == ["agent-a"]


def test_surrogate_and_unbounded_never_promote_or_echo():
    sched = LessonPromotionScheduler()
    for cand in (
        dict(ELIGIBLE, lesson_id="bad\ud800id"),
        dict(ELIGIBLE, lesson_id="x" * 1000000),
        dict(ELIGIBLE, lesson_id="big1", text="y" * 5000000),
        dict(ELIGIBLE, lesson_id="big2", source_ids=["s" * 1000000]),
        dict(ELIGIBLE, lesson_id="big3", text="ok \ud800"),
    ):
        out = sched.sweep([cand])[0]
        assert out["status"] == "not_promoted"
        str(out).encode("utf-8")
    assert sched.snapshot()["promotion_count"] == 0


def test_untyped_scope_and_text_never_promote():
    sched = LessonPromotionScheduler()
    for cand in (
        dict(ELIGIBLE, lesson_id="u1", intended_scope=123),
        dict(ELIGIBLE, lesson_id="u2", intended_scope=True),
        dict(ELIGIBLE, lesson_id="u3", text=456),
        dict(ELIGIBLE, lesson_id="u4", source_ids="src-1"),
        dict(ELIGIBLE, lesson_id="u5", allowed_readers="agent-a"),
    ):
        assert sched.sweep([cand])[0]["status"] == "not_promoted"
    assert sched.snapshot()["promotion_count"] == 0


def test_hostile_mapping_and_generator_typed_not_raised():
    class Hostile(dict):
        def get(self, *a, **k):
            raise RuntimeError("boom")

        def items(self):
            raise RuntimeError("boom")

    def gen():
        yield ELIGIBLE
        raise RuntimeError("boom")

    sched = LessonPromotionScheduler()
    assert sched.sweep([Hostile(ELIGIBLE)])[0]["status"] == "not_promoted"
    assert sched.sweep(gen())[0]["reason"] == "malformed_candidates"
    assert sched.sweep("lesson-1")[0]["reason"] == "malformed_candidates"
    assert sched.sweep(None)[0]["reason"] == "malformed_candidates"
    assert sched.snapshot()["promotion_count"] == 0


def test_padded_reader_lookup_and_invalid_receipt_shape():
    sched = LessonPromotionScheduler()
    sched.sweep([dict(ELIGIBLE, lesson_id=" L1 ")])
    assert sched.allowed_readers(" L1 ") == ("agent-a", "agent-b")
    assert sched.allowed_readers("L1") == ("agent-a", "agent-b")
    bad = sched.sweep([dict(ELIGIBLE, lesson_id="  ")])[0]
    assert bad["status"] == "not_promoted" and bad["reason"] == "invalid_lesson_id"
    for key in ("lesson_id", "source_ids", "intended_scope",
                "allowed_readers", "visibility_broadened", "replayed",
                "conflict"):
        assert key in bad


def test_conflicting_replay_flagged_and_snapshot_isolated():
    sched = LessonPromotionScheduler()
    first = sched.sweep([ELIGIBLE])[0]
    assert first["conflict"] is False
    snap = sched.snapshot()
    snap["promotions"][0]["source_ids"].append("evil")
    assert sched.snapshot()["promotions"][0]["source_ids"] == ["src-1", "src-2"]
    replay = sched.sweep([dict(ELIGIBLE, text="different")])[0]
    assert replay["replayed"] is True and replay["conflict"] is True
    assert replay["text"] == "Synthetic lesson text."
    assert sched.snapshot()["promotion_count"] == 1


def test_m16_credential_separator_variants_not_promoted():
    import json as _json
    for bad in ("sk_live_x", "s k_live_x", "sk.live_x", "sk%2Dlive_x", "ghp.x", "api+key=x", "bearer.x", "github-pat-x", "xoxb_x", "eyJabc.def", "s\u043a_live_x", "\u0301\u0302"):
        scheduler = LessonPromotionScheduler()
        result = scheduler.sweep([dict(ELIGIBLE, lesson_id=bad, intended_scope=bad, source_ids=[bad], allowed_readers=[bad], text=bad)])
        assert result[0]["status"] == "not_promoted", bad
        assert bad not in _json.dumps(result), bad


def test_muse3_residual_variants_benign_shadow_and_private_forge():
    import json as _json
    for bad in ("token-1","auth-1","key-1","s.e.c.r.e.t-1","%2573ecret-1","akia123","aiza123","secret-1"):
        sched=LessonPromotionScheduler()
        out=sched.sweep([dict(ELIGIBLE,lesson_id=bad,source_ids=[bad],allowed_readers=[bad],text=bad)])[0]
        assert out["status"]=="not_promoted",bad
        assert bad not in _json.dumps(out),bad
    for good in ("secretary-1","task-1","risk-1","monkey-1","keyboard-1","author-1"):
        sched=LessonPromotionScheduler()
        out=sched.sweep([dict(ELIGIBLE,lesson_id=good,source_ids=[good],allowed_readers=[good])])[0]
        assert out["status"]=="promoted",good
    sched=LessonPromotionScheduler()
    assert sched.sweep([dict(ELIGIBLE,lesson_id="a-b")])[0]["status"]=="promoted"
    for alias in ("a_b","a.b","A-B"," a-b "):
        out=sched.sweep([dict(ELIGIBLE,lesson_id=alias)])[0]
        assert out["replayed"] is True and out["lesson_id"]=="a-b",alias
    assert sched.snapshot()["promotion_count"]==1
    # private state cannot be forged via old attribute names
    for attr,val in (("_promotions",{"evil":{}}),("_visibility",{"a-b":("everyone",)})):
        try: setattr(sched,attr,val)
        except Exception: pass
    assert sched.allowed_readers("a-b")==("agent-a","agent-b")
    assert sched.snapshot()["promotion_count"]==1


def test_userinfo_colon_credential_identities_not_promoted_or_echoed():
    import json as _json
    bads = ("https://user:pass123@host/x", "admin:hunter2",
            "admin : hunter2", "admin%3Ahunter2",
            "admin\uff1ahunter2", "user%3Apass%40host")
    for bad in bads:
        for field in ("lesson_id", "source_ids", "allowed_readers",
                      "intended_scope"):
            cand = dict(ELIGIBLE)
            cand[field] = [bad] if field in ("source_ids", "allowed_readers") else bad
            out = LessonPromotionScheduler().sweep([cand])[0]
            assert out["status"] == "not_promoted", (bad, field)
            assert bad not in _json.dumps(out), (bad, field)
            assert "hunter2" not in _json.dumps(out), (bad, field)
            assert "pass123" not in _json.dumps(out), (bad, field)


def test_colon_in_text_and_benign_ids_still_promote():
    sched = LessonPromotionScheduler()
    out = sched.sweep([dict(ELIGIBLE, lesson_id="secretary-1",
                            source_ids=["task-1"],
                            allowed_readers=["author-1"],
                            text="Synthetic review at 10:30 sharp.")])[0]
    assert out["status"] == "promoted"
