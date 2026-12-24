"""UTP-077: compare versioned prompts before admitting a change.

Baseline and candidate run the same examples with the same
deterministic grader; every result ties to prompt version, fixture
version and grader outcome. A breached required condition blocks
promotion. A pass is only an evidence candidate — the live default
never changes silently here. No provider spend, no deployment.
"""
from __future__ import annotations

from typing import Any, Callable, Sequence


class PromptRegistry:
    def __init__(self, *, live_default: str) -> None:
        self.live_default = live_default
        self._prompts: dict[str, str] = {}

    def register(self, version: str, prompt: str) -> None:
        self._prompts[version] = prompt

    def get(self, version: str) -> str:
        return self._prompts[version]


def compare_versions(registry: PromptRegistry, *, baseline: str,
                     candidate: str, examples: Sequence[dict[str, Any]],
                     fixture_version: str,
                     grader: Callable[[str, dict[str, Any]], bool]
                     ) -> dict[str, Any]:
    if not examples:
        return {"promotion": "blocked", "reason": "no_examples",
                "results": [], "live_default": registry.live_default}
    results = []
    for version in (baseline, candidate):
        prompt = registry.get(version)
        for example in examples:
            results.append({
                "prompt_version": version,
                "fixture_version": fixture_version,
                "example_id": example.get("id"),
                "passed": bool(grader(prompt, example)),
            })
    candidate_results = [r for r in results
                         if r["prompt_version"] == candidate]
    blocked = not all(r["passed"] for r in candidate_results)
    return {
        "promotion": "blocked" if blocked else "evidence_candidate",
        "baseline": baseline, "candidate": candidate,
        "fixture_version": fixture_version,
        "results": results,
        "live_default": registry.live_default,
        "live_default_changed": False,
    }
