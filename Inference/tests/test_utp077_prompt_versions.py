"""UTP-077: versioned prompts compared before a change is admitted."""

import json

import pytest

from app.inference_runtime.prompt_versions import (
    PromptExample,
    PromptRegistry,
    PromptVersion,
    PromptVersionError,
)

EXAMPLES = [
    PromptExample("sum-1", "fx-v1", "summary", {"text": "secret-marker"}, {"summary": "short", "tone": "plain"}),
    PromptExample("ext-1", "fx-v1", "extraction", {"text": "b"}, {"name": "Ada", "city": "Pune"}),
    PromptExample("act-1", "fx-v1", "no_action", {"text": "c"}, {"action": "none", "reason": "no-op"}),
    PromptExample("act-2", "fx-v1", "no_action", {"text": "d"}, {"action": "none", "reason": "done"}),
]


def stub(prompt, example):
    out = dict(example.expected)
    for name in list(out):
        if f"omit:{name}" in prompt.template:
            del out[name]
    return out


def registry():
    reg = PromptRegistry()
    reg.register(PromptVersion("assistant", "v1", "required fields"))
    reg.register(PromptVersion("assistant", "v2", "concise required fields"))
    reg.register(PromptVersion("assistant", "v3", "omit:action"))
    reg.set_live_default("assistant", "v1")
    return reg


def test_passing_candidate_is_evidence_only_and_default_unchanged():
    reg = registry()
    result = reg.compare("assistant", "v1", "v2", EXAMPLES, stub)
    assert result.decision == "evidence_candidate"
    assert result.promotable
    assert reg.live_default("assistant") == "v1"
    assert result.live_default_before == result.live_default_after == "v1"
    assert len(result.rows) == 2 * len(EXAMPLES)
    assert all(r.prompt_digest and r.fixture_version == "fx-v1" and r.grader_version for r in result.rows)


def test_breached_required_condition_blocks_promotion():
    reg = registry()
    result = reg.compare("assistant", "v1", "v3", EXAMPLES, stub)
    assert result.decision == "blocked"
    assert not result.promotable
    assert "action" in result.reason
    assert reg.live_default("assistant") == "v1"


def test_single_sample_never_chooses_a_winner():
    result = registry().compare("assistant", "v1", "v2", EXAMPLES[:1], stub)
    assert result.decision == "insufficient_data"
    assert not result.promotable


def test_mixed_fixture_versions_are_incomparable():
    mixed = EXAMPLES[:3] + [PromptExample("sum-1", "fx-v2", "summary", {}, {"summary": "x"})]
    result = registry().compare("assistant", "v1", "v2", mixed, stub)
    assert result.decision == "invalid_input"


def test_registered_version_is_immutable():
    reg = registry()
    with pytest.raises(PromptVersionError):
        reg.register(PromptVersion("assistant", "v1", "mutated"))
    # identical re-register is idempotent
    assert reg.register(PromptVersion("assistant", "v1", "required fields")).version == "v1"


def test_runner_failure_is_breached_not_passed():
    def boom(prompt, example):
        raise RuntimeError("stub down")

    result = registry().compare("assistant", "v1", "v2", EXAMPLES, boom)
    assert result.decision == "blocked"
    assert all(not r.passed for r in result.rows if r.prompt_version == "v2")


def test_record_is_redacted():
    result = registry().compare("assistant", "v1", "v2", EXAMPLES, stub)
    assert "secret-marker" not in json.dumps(result.to_record())


def test_explicit_promotion_is_separate_action():
    reg = registry()
    reg.compare("assistant", "v1", "v2", EXAMPLES, stub)
    assert reg.live_default("assistant") == "v1"
    reg.set_live_default("assistant", "v2")
    assert reg.live_default("assistant") == "v2"


def test_m16_min_floor_secret_and_identity():
    reg = registry()
    for bad in (1, True, float("nan")):
        assert reg.compare("assistant", "v1", "v2", EXAMPLES, stub,
                           min_examples=bad).decision == "invalid_input"

    def boom(prompt, example):
        raise RuntimeError("SECRET-VALUE")

    result = reg.compare("assistant", "v1", "v2", EXAMPLES, boom)
    assert "SECRET-VALUE" not in json.dumps(result.to_record())
    assert PromptVersion(" assistant ", " v9 ", "t").name == "assistant"
    with pytest.raises(PromptVersionError):
        PromptVersion("a", "v1", "t", required_fields="summary")
    with pytest.raises(PromptVersionError):
        PromptVersion("x" * 1000000, "v1", "t")


def test_m16_candidate_dropping_fields_and_mutation_blocked():
    reg = PromptRegistry()
    reg.register(PromptVersion("a", "v1", "t", ("summary",)))
    reg.register(PromptVersion("a", "v2", "t", ()))
    assert reg.compare("a", "v1", "v2", EXAMPLES, stub).decision == "blocked"

    def mutate(prompt, example):
        example.payload["text"] = "MUTATED"
        return dict(example.expected)

    reg2 = registry()
    assert reg2.compare("assistant", "v1", "v2", EXAMPLES, mutate).decision == "evidence_candidate"
    assert EXAMPLES[0].payload["text"] == "secret-marker"


def test_m16_registry_mutation_and_forged_result_blocked():
    from app.inference_runtime.prompt_versions import ComparisonResult
    reg = registry()

    def clear(prompt, example):
        reg._versions.clear()
        return dict(example.expected)

    assert reg.compare("assistant", "v1", "v2", EXAMPLES, clear).decision == "blocked"
    assert reg.versions("assistant")
    forged = ComparisonResult("evidence_candidate", "x", "v1", "v2")
    assert forged.promotable is False
    with pytest.raises(PromptVersionError):
        PromptExample("f", "v1", "k", {}, {"x": 1, " x ": 2})
    with pytest.raises(PromptVersionError):
        PromptExample("f", "v1", "k", {1: "a"}, {"x": 1})
    assert reg.get(" assistant ", " v1 ").version == "v1"


def test_padded_versions_row_accounting():
    reg = registry()
    both = reg.compare(" assistant ", " v1 ", " v2 ", EXAMPLES, stub)
    assert both.decision == "evidence_candidate" and both.promotable
    assert both.baseline_version == "v1" and both.candidate_version == "v2"
    assert f"{len(EXAMPLES)}/{len(EXAMPLES)}" in both.reason
    cand = reg.compare("assistant", "v1", " v2 ", EXAMPLES, stub)
    assert cand.decision == "evidence_candidate"
    same = reg.compare("assistant", " v1", "v1 ", EXAMPLES, stub)
    assert same.decision == "invalid_input" and not same.promotable


def test_replace_cannot_flip_blocked_to_promotable():
    import dataclasses
    reg = registry()
    blocked = reg.compare("assistant", "v1", "v3", EXAMPLES, stub)
    assert blocked.decision == "blocked"
    flipped = dataclasses.replace(blocked, decision="evidence_candidate")
    assert flipped.promotable is False
    good = reg.compare("assistant", "v1", "v2", EXAMPLES, stub)
    assert dataclasses.replace(good, rows=()).promotable is False
    assert dataclasses.replace(good, candidate_version="v3").promotable is False


def test_live_default_canonicalized():
    reg = registry()
    reg.set_live_default(" ASSISTANT ", " V2 ")
    assert reg.live_default("assistant") == "v2"
    assert reg.live_default(" Assistant ") == "v2"
    assert reg.versions(" assistant ") == ("v1", "v2", "v3")


def test_runner_prompt_and_other_default_mutation_blocked_restored():
    reg = registry()
    reg.register(PromptVersion("other", "v1", "t"))
    reg.register(PromptVersion("other", "v2", "t"))
    reg.set_live_default("other", "v1")

    def mutate_prompt(prompt, example):
        object.__setattr__(prompt, "template", "mutated")
        return dict(example.expected)

    result = reg.compare("assistant", "v1", "v2", EXAMPLES, mutate_prompt)
    assert result.decision == "blocked" and not result.promotable
    assert reg.get("assistant", "v1").template == "required fields"

    def mutate_other(prompt, example):
        reg.set_live_default("other", "v2")
        return dict(example.expected)

    result = reg.compare("assistant", "v1", "v2", EXAMPLES, mutate_other)
    assert result.decision == "blocked" and not result.promotable
    assert reg.live_default("other") == "v1"
    assert reg.live_default("assistant") == "v1"


def test_huge_output_typed_breach_not_raw_error():
    def huge(prompt, example):
        out = dict(example.expected)
        out["summary"] = 10 ** 5000
        return out

    result = registry().compare("assistant", "v1", "v2", EXAMPLES, huge)
    assert result.decision == "blocked" and not result.promotable
    assert all(r.error == "invalid_output" for r in result.rows)


def test_examples_bounded_before_runner_calls():
    calls = []

    def counting(prompt, example):
        calls.append(1)
        return dict(example.expected)

    many = [
        PromptExample(f"fx-{i}", "fx-v1", "summary", {}, {"summary": "x"})
        for i in range(1001)
    ]
    result = registry().compare("assistant", "v1", "v2", many, counting)
    assert result.decision == "invalid_input" and calls == []
    result = registry().compare("assistant", "v1", "v2", EXAMPLES, stub, min_examples=1001)
    assert result.decision == "invalid_input"


def test_m16_oversize_clean_rejected():
    from app.inference_runtime.prompt_versions import PromptVersionError, _clean

    with pytest.raises(PromptVersionError):
        _clean("x" * 100000, "name")


def test_muse11_residual_variants_shadow():
    for bad in ("auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","aiza123","xoxb.123"):
        with pytest.raises(PromptVersionError):
            PromptVersion(name=bad, version="v1", template="hi")
    assert PromptVersion(name="secretary-1", version="v1", template="hi").name=="secretary-1"
    reg=PromptRegistry()
    reg.register(PromptVersion(name="prompt-1", version="v1", template="hi"))
    with pytest.raises(PromptVersionError):
        reg.register(PromptVersion(name="prompt_1", version="v1", template="hi"))
