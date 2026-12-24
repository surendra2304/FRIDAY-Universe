"""UTP-110: enforce synthesis prompt budget without losing provenance.

Accepted prompts are serialized within the declared configured limit
and retain every source link/ID. Oversized inputs or a missing
budget policy return a typed limited result instead of silently
dropping necessary evidence or truncating provenance away.
"""
from __future__ import annotations

from typing import Any, Sequence


def build_synthesis_prompt(*, question: str,
                           sources: Sequence[dict[str, Any]],
                           limit_chars: int | None) -> dict[str, Any]:
    if limit_chars is None or limit_chars <= 0:
        return {"status": "limited", "reason": "missing_budget_policy",
                "prompt": None, "source_ids": [s["source_id"] for s in sources]}
    lines = [f"Question: {question}", "Sources:"]
    for source in sources:
        lines.append(f"[{source['source_id']}] {source['url']}\n{source['excerpt']}")
    prompt = "\n".join(lines)
    if len(prompt) > limit_chars:
        return {"status": "limited", "reason": "prompt_budget_exceeded",
                "prompt": None, "serialized_length": len(prompt),
                "limit_chars": limit_chars,
                "source_ids": [s["source_id"] for s in sources]}
    return {"status": "accepted", "prompt": prompt,
            "serialized_length": len(prompt), "limit_chars": limit_chars,
            "source_ids": [s["source_id"] for s in sources],
            "source_urls": [s["url"] for s in sources]}
