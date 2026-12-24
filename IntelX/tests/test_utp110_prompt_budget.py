"""UTP-110: synthesis prompt budget without losing provenance."""
from intelx.agents.prompt_budget import build_synthesis_prompt

SRC = [{"source_id": "src-1", "url": "https://example.test/a",
        "excerpt": "short evidence"}]


def test_accepted_within_limit_provenance_retained():
    result = build_synthesis_prompt(question="What?", sources=SRC, limit_chars=500)
    assert result["status"] == "accepted"
    assert result["serialized_length"] <= 500
    assert "https://example.test/a" in result["prompt"]
    assert result["source_ids"] == ["src-1"]


def test_oversized_and_missing_policy_typed_limited():
    big = [{"source_id": "src-2", "url": "https://example.test/b",
            "excerpt": "x" * 2000}]
    over = build_synthesis_prompt(question="What?", sources=big, limit_chars=500)
    assert over["status"] == "limited"
    assert over["reason"] == "prompt_budget_exceeded" and over["prompt"] is None
    unknown = build_synthesis_prompt(question="What?", sources=SRC, limit_chars=None)
    assert unknown["status"] == "limited"
    assert unknown["reason"] == "missing_budget_policy"
