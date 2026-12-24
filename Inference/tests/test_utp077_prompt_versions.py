"""UTP-077: compare versioned prompts before admitting a change."""
from app.inference_runtime.prompt_versions import PromptRegistry, compare_versions

EXAMPLES = [{"id": "summary", "required_field": "summary"},
            {"id": "extraction", "required_field": "summary"},
            {"id": "tool-plan", "required_field": "summary"}]


def _registry():
    reg = PromptRegistry(live_default="v1")
    reg.register("v1", "Summarize: {text} [field:summary]")
    reg.register("v2", "Summarize briefly: {text} [field:summary]")
    reg.register("v3-bad", "Summarize: {text} [field:headline]")
    return reg


def _grader(prompt, example):
    return f"[field:{example['required_field']}]" in prompt


def test_pass_evidence_candidate_live_default_unchanged():
    reg = _registry()
    report = compare_versions(reg, baseline="v1", candidate="v2",
                              examples=EXAMPLES, fixture_version="fixtures-v1",
                              grader=_grader)
    assert len(report["results"]) == 6
    assert all(r["fixture_version"] == "fixtures-v1" for r in report["results"])
    assert report["promotion"] == "evidence_candidate"
    assert reg.live_default == "v1" and report["live_default_changed"] is False


def test_breached_required_field_blocks_promotion():
    reg = _registry()
    report = compare_versions(reg, baseline="v1", candidate="v3-bad",
                              examples=EXAMPLES, fixture_version="fixtures-v1",
                              grader=_grader)
    assert report["promotion"] == "blocked"
    assert reg.live_default == "v1"
