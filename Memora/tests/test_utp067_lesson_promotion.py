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
    try:
        LessonPromotionScheduler().sweep([good])
        raise AssertionError("padded identity accepted")
    except ValueError:
        pass
    good = {"lesson_id": "l1", "source_ids": ["s1"],
            "eligible": True, "supported": True,
            "intended_scope": "scope", "allowed_readers": ["owner"],
            "text": "lesson"}
    out = LessonPromotionScheduler().sweep([good])[0]
    assert out["status"] == "promoted" and out["lesson_id"] == "l1"
    for bad in ({**good, "allowed_readers": "owner"},
                {**good, "source_ids": [" "]},
                {**good, "text": " "}):
        assert LessonPromotionScheduler().sweep([bad])[0]["status"] == "not_promoted"


def test_m16_aliasing_verbatim_and_conflict_replay():
    sched = LessonPromotionScheduler()
    assert sched.sweep([dict(ELIGIBLE, lesson_id="pad1", text="  verbatim  ")])[0]["status"] == "not_promoted"
    first = sched.sweep([ELIGIBLE])[0]
    assert first["text"] == "Synthetic lesson text."
    first["source_ids"].append("evil")
    assert sched.snapshot()["promotions"][0]["source_ids"] == ["src-1", "src-2"]
    replay = sched.sweep([dict(ELIGIBLE, eligible=False)])[0]
    assert replay["replayed"] is True and replay["conflict"] is True
    assert sched.sweep([dict(ELIGIBLE, lesson_id="x9", source_ids={"s": 1})])[0]["status"] == "not_promoted"


def test_m16_secret_text_not_promoted():
    bad = dict(ELIGIBLE, lesson_id="sec1", text="api_key=abc123")
    assert LessonPromotionScheduler().sweep([bad])[0]["status"] == "not_promoted"


def test_m16_exact_candidate_and_padded_text():
    assert LessonPromotionScheduler().sweep([{**ELIGIBLE, "text": " padded "}])[0]["status"] == "not_promoted"


def test_m16_padded_lesson_id_not_promoted():
    try:
        LessonPromotionScheduler().sweep([{**ELIGIBLE, "lesson_id": " lesson-1 "}])
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_m16_credential_prefix_lesson_not_promoted():
    try:
        LessonPromotionScheduler().sweep([{**ELIGIBLE, "lesson_id": "sk_live_abc"}])
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_m16_credential_prefix_text_not_promoted():
    assert LessonPromotionScheduler().sweep([{**ELIGIBLE, "text": "sk_live_abc lesson"}])[0]["status"] == "not_promoted"


def test_m16_sweep_invalid_later_candidate_no_partial_promotion():
    import pytest
    from memora_upgrade.lesson_promotion import LessonPromotionScheduler

    scheduler = LessonPromotionScheduler()
    good = {"lesson_id": "lesson-1", "source_ids": ["src-1"], "eligible": True,
            "supported": True, "intended_scope": "team", "allowed_readers": ["reader-1"],
            "text": "lesson text"}
    with pytest.raises(ValueError):
        scheduler.sweep([good, {"lesson_id": "  "}])
    assert scheduler.snapshot()["promotion_count"] == 0


def test_m16_fullwidth_lesson_id_rejected():
    import pytest
    from memora_upgrade.lesson_promotion import LessonPromotionScheduler

    scheduler = LessonPromotionScheduler()
    with pytest.raises(ValueError):
        scheduler.sweep([{"lesson_id": "ｌesson-1", "source_ids": ["src-1"],
                          "eligible": True, "supported": True,
                          "intended_scope": "team", "allowed_readers": ["reader-1"],
                          "text": "lesson text"}])
    assert scheduler.snapshot()["promotion_count"] == 0


def test_m16_fullwidth_text_not_promoted():
    from memora_upgrade.lesson_promotion import LessonPromotionScheduler

    scheduler = LessonPromotionScheduler()
    result = scheduler.sweep([{"lesson_id": "lesson-1", "source_ids": ["src-1"],
                               "eligible": True, "supported": True,
                               "intended_scope": "team", "allowed_readers": ["reader-1"],
                               "text": "ｌesson text"}])[0]
    assert result["status"] == "not_promoted"
    assert scheduler.snapshot()["promotion_count"] == 0


def test_x3_credential_combining_case_shadow_universal():
    sched = LessonPromotionScheduler()
    for field, bad in (("text", "bearer abcdefgh12345678"),
                       ("intended_scope", "AKIA1234567890ABCDEF"),
                       ("allowed_readers", ["ghp_12345678abcd"]),
                       ("source_ids", ["\u0301\u0302"]),
                       ("intended_scope", "\u0301")):
        out = sched.sweep([dict(ELIGIBLE, lesson_id="bad1", **{field: bad})])[0]
        assert out["status"] == "not_promoted" and str(bad) not in str(out), (field, out)
    assert sched.sweep([dict(ELIGIBLE, lesson_id="uni1", intended_scope="UNIVERSAL")])[0]["status"] == "not_promoted"
    assert sched.sweep([dict(ELIGIBLE, lesson_id="uni2", allowed_readers=["everyone"])])[0]["status"] == "not_promoted"
    for i, reader in enumerate(("everyone/team", "Everyone/Team", "*")):
        out = sched.sweep([dict(ELIGIBLE, lesson_id=f"uni{i + 3}",
                                allowed_readers=[reader])])[0]
        assert out["status"] == "not_promoted", (reader, out)
        assert out["visibility_broadened"] is False
    first = sched.sweep([ELIGIBLE])[0]
    shadow = sched.sweep([dict(ELIGIBLE, lesson_id="LESSON-1")])[0]
    assert first["status"] == "promoted" and shadow["replayed"] is True
    assert sched.snapshot()["promotion_count"] == 1
    assert not hasattr(sched, "_promotions")

def test_x3_muse1_residuals_homoglyph_longtoken_broadens_invalid():
    sched = LessonPromotionScheduler()
    # Cyrillic lookalike + combining-accent identities refused (raise)
    for bad_id in ("\u0430dmin-1", "cafe\u0301-1", "x" * 40, "key", "auth-1", "pwd-1"):
        try:
            sched.sweep([dict(ELIGIBLE, lesson_id=bad_id)])
            raise AssertionError(bad_id)
        except ValueError:
            pass
    for i, kw in enumerate(({"intended_scope": "universal/sub"},
                            {"intended_scope": "public"},
                            {"allowed_readers": ["team/*"]},
                            {"allowed_readers": ["all"]},
                            {"allowed_readers": ["public"]},
                            {"source_ids": ["\u0430-src"]},
                            {"allowed_readers": ["cafe\u0301"]})):
        r = sched.sweep([dict(ELIGIBLE, lesson_id=f"m1-{i}", **kw)])[0]
        assert r["status"] == "not_promoted", kw
    r = sched.sweep([dict(ELIGIBLE, lesson_id="m1-inv", source_ids="nope")])[0]
    assert r["reason"] == "invalid_fields" and r["invalid_fields"] == ["source_ids"]
    r = sched.sweep([dict(ELIGIBLE, lesson_id="m1-inv2", allowed_readers=[123])])[0]
    assert "allowed_readers" in r["invalid_fields"]
    assert sched.sweep([dict(ELIGIBLE, lesson_id="m1-ok")])[0]["status"] == "promoted"


def test_muse11_residual_variants_shadow():
    import pytest
    base = dict(ELIGIBLE)
    for bad in ("akia123", "aiza123", "sk-ab1"):
        with pytest.raises(ValueError):
            LessonPromotionScheduler().sweep([dict(base, lesson_id=bad)])
    assert LessonPromotionScheduler().sweep([dict(base, lesson_id="secretary-1")])[0]["status"] == "promoted"
    sched = LessonPromotionScheduler()
    assert sched.sweep([dict(base, lesson_id="lesson-1")])[0]["status"] == "promoted"
    assert sched.sweep([dict(base, lesson_id="lesson_1")])[0]["replayed"] is True


def test_muse11_text_variant_shadow_readers():
    base = dict(ELIGIBLE)
    out = LessonPromotionScheduler().sweep([dict(base, text="akia123 lesson")])[0]
    assert out["status"] == "not_promoted"
    out = LessonPromotionScheduler().sweep([dict(base, allowed_readers=["agent-1", "agent_1"])])[0]
    assert out["allowed_readers"] == ["agent-1"]
