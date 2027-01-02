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
    # Exact-identity semantics: padded identities/text never promote.
    try:
        LessonPromotionScheduler().sweep([good])
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
    for bad in ({**ELIGIBLE, "lesson_id": "x1", "allowed_readers": "owner"},
                {**ELIGIBLE, "lesson_id": "x2", "source_ids": [" "]},
                {**ELIGIBLE, "lesson_id": "x3", "text": " "}):
        assert LessonPromotionScheduler().sweep([bad])[0]["status"] == "not_promoted"


def test_m16_aliasing_verbatim_and_conflict_replay():
    sched = LessonPromotionScheduler()
    # Padded text is not promoted under exact semantics.
    assert sched.sweep([dict(ELIGIBLE, text="  verbatim  ")])[0]["status"] == "not_promoted"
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


def test_m16_ineligible_never_promoted():
    sched = LessonPromotionScheduler()
    assert sched.sweep([INELIGIBLE])[0]["status"] == "not_promoted"
    assert sched.snapshot()["promotion_count"] == 0


def test_tp7_credential_synonym_leet_and_shadow_identities_refused():
    bad_ids=["mnemonic-1","passphrase-1","seed-1","otp-1","pin-1","masterkey-1","passkey-1","passcode-1","seedphrase-1","recoveryphrase-1","privatekey-1","accesskey-1","authkey-1","credential-1","passwd-1","pwd-1","s3cret-1","t0ken-1","passw0rd-1","admin:hunter2","https://user:pass@host/x","café-1","lеsson-1"]
    for bad in bad_ids:
        try:
            LessonPromotionScheduler().sweep([{**ELIGIBLE,"lesson_id":bad}])
            raise AssertionError(bad)
        except ValueError:
            pass
    for field in ("source_ids","allowed_readers"):
        receipt=LessonPromotionScheduler().sweep([{**ELIGIBLE,field:["mnemonic-1"]}])[0]
        assert receipt["status"]=="not_promoted" and "mnemonic-1" not in str(receipt)
    receipt=LessonPromotionScheduler().sweep([{**ELIGIBLE,"intended_scope":"credential-1"}])[0]
    assert receipt["status"]=="not_promoted" and "credential-1" not in str(receipt)

def test_tp7_benign_lookalikes_and_bounds():
    for good in ("secretary-1","tokenizer-1","monkey-1","keyboard-1","author-1","task-1"):
        assert LessonPromotionScheduler().sweep([{**ELIGIBLE,"lesson_id":good}])[0]["status"]=="promoted"
    assert LessonPromotionScheduler().sweep([{**ELIGIBLE,"text":"Secretary tokenizer notes at 10:30."}])[0]["status"]=="promoted"
    assert LessonPromotionScheduler().sweep([{**ELIGIBLE,"text":"mnemonic phrase lesson"}])[0]["status"]=="not_promoted"
    try:
        LessonPromotionScheduler().sweep([ELIGIBLE]*101)
        raise AssertionError("bounds")
    except ValueError:
        pass
    assert LessonPromotionScheduler().sweep([{**ELIGIBLE,"text":"x"*10001}])[0]["status"]=="not_promoted"


def test_tp14_credential_compound_plural_bearer_key_forms_refused():
    bad=["key-1","bearer-1","jwt-1","secretvalue","tokenvalue","password123","mysecret-1","secrets-1","tokens-1","passwords-1"]
    for b in bad:
        try:
            LessonPromotionScheduler().sweep([{**ELIGIBLE,"lesson_id":b}])
            raise AssertionError(b)
        except ValueError:
            pass
        for field in ("source_ids","allowed_readers"):
            r=LessonPromotionScheduler().sweep([{**ELIGIBLE,field:[b]}])[0]
            assert r["status"]=="not_promoted" and b not in str(r)
        r=LessonPromotionScheduler().sweep([{**ELIGIBLE,"intended_scope":b}])[0]
        assert r["status"]=="not_promoted" and b not in str(r)
        r=LessonPromotionScheduler().sweep([{**ELIGIBLE,"text":f"lesson {b} notes"}])[0]
        assert r["status"]=="not_promoted" and b not in str(r)
    for good in ("secretary-1","tokenizer-1","monkey-1","keyboard-1","author-1","task-1"):
        assert LessonPromotionScheduler().sweep([{**ELIGIBLE,"lesson_id":good}])[0]["status"]=="promoted"

def test_tp14_case_shadow_lesson_id_refused():
    sched=LessonPromotionScheduler()
    assert sched.sweep([ELIGIBLE])[0]["status"]=="promoted"
    shadow=sched.sweep([{**ELIGIBLE,"lesson_id":"Lesson-1","allowed_readers":["agent-c"]}])[0]
    assert shadow["status"]=="not_promoted" and shadow["reason"]=="case_shadow_lesson_id"
    assert sched.allowed_readers("Lesson-1")==()
    assert sched.snapshot()["promotion_count"]==1
