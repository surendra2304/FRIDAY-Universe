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


def test_m16_credential_variant_clarification():
    for bad in ("sk.live_abc123 fleet status", "sk%2Dlive_abc123 fleet status", "ghp.abc123 fleet status"):
        result = classify(bad)
        assert result["status"] == "clarification_needed", bad
        assert result["category"] is None, bad
        assert result["dispatched"] is False, bad
