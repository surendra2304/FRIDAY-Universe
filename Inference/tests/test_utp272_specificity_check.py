"""UTP-272: deterministic specificity check."""

from app.providers.specificity_check import classify


def test_specific_categories_classified():
    assert classify("show fleet status")["category"] == "fleet_status"
    assert classify("remember this note")["category"] == "memory"
    assert classify("build the parser")["category"] == "build"
    assert classify("write a poem")["category"] == "content"


def test_specific_wins_over_incidental_shared_words():
    # "write" is shared with content; "write code" is specific to build.
    result = classify("write code for the status page")
    assert result["category"] == "build"
    assert result["scores"]["build"] > result["scores"]["content"]


def test_ambiguous_asks_clarification_no_dispatch():
    result = classify("status memory")
    assert result["status"] == "clarification_needed"
    assert result["category"] is None
    assert result["dispatched"] is False


def test_repeatable_typed_output():
    first = classify("recall memory of fleet status")
    second = classify("recall memory of fleet status")
    assert first == second
    assert first["dispatched"] is False


def test_m16_word_boundary_and_typed_input():
    assert classify("statusquo buildings")["status"] == "clarification_needed"
    assert classify("write  code")["category"] == "build"
    assert classify(None)["status"] == "clarification_needed"
    assert classify("do not remember this")["status"] == "clarification_needed"


def test_m16_surrogate_input_clarification():
    assert classify("fleet\ud800 status")["status"] == "clarification_needed"


def test_m16_padded_input_clarification():
    assert classify(" fleet status ")["status"] == "clarification_needed"


def test_m16_credential_input_clarification():
    assert classify("fleet status token abc")["status"] == "clarification_needed"


def test_credential_shaped_input_never_classified_or_echoed():
    shaped = [
        "fleet status sk-abc123xyz",
        "fleet status ghp_abc123xyz",
        "fleet status AKIAIOSFODNN7EXAMPLE",
        "fleet status bearer abc123",
        "fleet status sec ret abc",
        "fleet status s e c r e t",
        "fleet status api-key abc",
        "fleet status private key abc",
        "fleet status \uff54\uff4f\uff4b\uff45\uff4e abc",
        "fleet status password123",
    ]
    for text in shaped:
        result = classify(text)
        assert result["status"] == "clarification_needed", text
        assert result["category"] is None
        assert all(score == 0 for score in result["scores"].values())
        assert "abc" not in repr(result)


def test_benign_marker_containing_word_still_classifies():
    assert classify("secretary show fleet status")["category"] == "fleet_status"


def test_fullwidth_benign_text_classifies():
    assert classify("\uff46\uff4c\uff45\uff45\uff54 "
                    "\uff53\uff54\uff41\uff54\uff55\uff53")["category"] == "fleet_status"


def test_negation_variants_do_not_score():
    assert classify("dont build the parser")["status"] == "clarification_needed"
    assert classify("not remember this")["status"] == "clarification_needed"
    assert classify("no memory please")["status"] == "clarification_needed"
    assert classify("never write code")["status"] == "clarification_needed"


def test_negated_category_does_not_block_clear_winner():
    result = classify("fleet status not memory")
    assert result["category"] == "fleet_status"
    assert result["scores"]["memory"] == 0


def test_control_and_zero_width_refused():
    assert classify("fleet\u200bstatus")["status"] == "clarification_needed"
    assert classify("fleet\x00status")["status"] == "clarification_needed"
    assert classify("fleet\tstatus")["category"] == "fleet_status"


def test_hostile_subclass_and_non_str_never_invoked():
    class Hostile(str):
        def lower(self):
            raise RuntimeError("caller text must not echo")

        def strip(self):
            raise RuntimeError("caller text must not echo")

    assert classify(Hostile("fleet status"))["status"] == "clarification_needed"
    assert classify(b"fleet status")["status"] == "clarification_needed"
    assert classify(123)["status"] == "clarification_needed"
    assert classify("x" * 1000000)["status"] == "clarification_needed"


def test_word_boundaries_and_whitespace_normalised():
    assert classify("codebase memorystuff")["status"] == "clarification_needed"
    assert classify("draft contentment")["status"] == "clarification_needed"
    assert classify("fleet   status")["scores"]["fleet_status"] == 5
    assert classify("fleet-status")["scores"]["fleet_status"] == 5


def test_m16_split_shaped_prefixes_refused():
    for bad in ("s k_live_abc123 fleet status", "g h p abc123 fleet status"):
        result = classify(bad)
        assert result["status"] == "clarification_needed", bad
        assert all(score == 0 for score in result["scores"].values()), bad


def test_m16_negation_beyond_two_tokens_does_not_score():
    for text in ("not in any way fleet status", "do not ever fleet status"):
        result = classify(text)
        assert result["scores"]["fleet_status"] == 0, text


def test_muse11_residual_variants():
    for bad in ("auth-1 fleet status","key-1 fleet status","%73ecret-1 fleet status","akia123 fleet status","aiza123 fleet status"):
        assert classify(bad)["status"]=="clarification_needed"
    assert classify("secretary fleet status")["status"]=="classified"
