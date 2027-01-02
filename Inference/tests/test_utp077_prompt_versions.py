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
    # example payloads are encapsulated: runner mutation is refused (breached
    # row) and the original example is unchanged
    assert reg2.compare("assistant", "v1", "v2", EXAMPLES, mutate).decision == "blocked"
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


def test_m16_compare_never_changes_live_default():
    reg = registry()
    result = reg.compare("assistant", "v1", "v3", EXAMPLES, stub)
    assert result.decision == "blocked"
    assert reg.live_default("assistant") == "v1"


def test_cp738_identity_normalized_everywhere():
    reg = registry()
    result = reg.compare(" Assistant ", " V1 ", "v1", EXAMPLES, stub)
    assert result.decision == "invalid_input" and not result.promotable
    result = reg.compare("ASSISTANT", " v1", "V2 ", EXAMPLES, stub)
    assert result.decision == "evidence_candidate"
    assert result.baseline_version == "v1" and result.candidate_version == "v2"
    assert len([r for r in result.rows if r.prompt_version == "v2"]) == len(EXAMPLES)
    assert reg.versions(" Assistant ") == ("v1", "v2", "v3")
    reg.set_live_default(" Assistant ", " V2 ")
    assert reg.live_default("assistant") == "v2"
    assert reg.live_default(" ASSISTANT") == "v2"


def test_cp738_credential_identities_refused_benign_kept():
    bad = ["secret-1", "token-1", "password123", "apikey-1", "auth-1",
           "bearer-1", "jwt-1", "key-1", "secretvalue", "tokenvalue",
           "mysecret-1", "secrets-1", "tokens-1", "s3cr3t-1", "t0ken-1",
           "user:pass@host", "admin:hunter2", "%73ecret-1", "ｓecret-1",
           "otpcode", "sessionid", "thesecret", "pin-code", "credential-1"]
    for value in bad:
        with pytest.raises(PromptVersionError):
            PromptVersion(value, "v1", "t")
        with pytest.raises(PromptVersionError):
            PromptVersion("a", value, "t")
        with pytest.raises(PromptVersionError):
            PromptExample(value, "fx-v1", "k", {}, {"summary": "x"})
        with pytest.raises(PromptVersionError):
            PromptExample("f", "fx-v1", "k", {}, {value: "x"})
    for value in ["secretary-1", "tokenizer-1", "monkey-1", "keyboard-1",
                  "author-1", "task-1", "passport-1"]:
        assert PromptVersion(value, "v1", "t").name == value


def test_cp738_hostile_bounds_encapsulation():
    reg = registry()
    with pytest.raises(PromptVersionError):
        reg.register(object())
    with pytest.raises(PromptVersionError):
        PromptVersion("́", "v1", "t")  # combining-only
    with pytest.raises(TypeError):
        EXAMPLES[0].payload["text"] = "x"
    assert reg.compare("assistant", "v1", "v2", EXAMPLES * 300, stub).decision == "invalid_input"

    def interrupt(prompt, example):
        raise KeyboardInterrupt

    result = reg.compare("assistant", "v1", "v2", EXAMPLES, interrupt)
    assert result.decision == "blocked" and not result.promotable
