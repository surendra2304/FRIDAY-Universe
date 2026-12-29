"""UTP-077 probe: versioned prompt comparison before admitting a change.

Local deterministic stub runner only -- no provider spend, no private input,
no automatic deployment.  Run from repo root:
    python3 docs/collaboration/UTP-077-PROBE.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Inference"))
from app.inference_runtime.prompt_versions import (  # noqa: E402
    PromptExample,
    PromptRegistry,
    PromptVersion,
    PromptVersionError,
)

MARKER = "utp077-private-marker-must-not-appear"
EXAMPLES = [
    PromptExample("sum-1", "fx-v1", "summary", {"text": MARKER}, {"summary": "short", "tone": "plain"}),
    PromptExample("sum-2", "fx-v1", "summary", {"text": "b"}, {"summary": "brief", "tone": "plain"}),
    PromptExample("ext-1", "fx-v1", "extraction", {"text": "c"}, {"name": "Ada", "city": "Pune"}),
    PromptExample("ext-2", "fx-v1", "extraction", {"text": "d"}, {"name": "Ravi", "city": "Goa"}),
    PromptExample("act-1", "fx-v1", "no_action", {"text": "e"}, {"action": "none", "reason": "no-op"}),
    PromptExample("act-2", "fx-v1", "no_action", {"text": "f"}, {"action": "none", "reason": "already-done"}),
]


def stub_runner(prompt, example):
    """Deterministic local stub: honours required fields unless the prompt
    template instructs it to omit one (the breaching candidate)."""
    out = dict(example.expected)
    for field_name in list(out):
        if f"omit:{field_name}" in prompt.template:
            del out[field_name]
    return out


def registry():
    reg = PromptRegistry()
    reg.register(PromptVersion("assistant", "v1", "Answer with required fields.", ("summary",)))
    reg.register(PromptVersion("assistant", "v2", "Answer concisely with required fields.", ("summary",)))
    reg.register(PromptVersion("assistant", "v3", "Answer briefly. omit:action omit:summary", ("summary",)))
    reg.set_live_default("assistant", "v1")
    return reg


def main():
    checks = []

    reg = registry()
    good = reg.compare("assistant", "v1", "v2", EXAMPLES, stub_runner)
    checks.append(("good candidate is evidence candidate", good.decision == "evidence_candidate" and good.promotable))
    checks.append(("live default unchanged by pass", reg.live_default("assistant") == "v1"
                   and good.live_default_before == good.live_default_after == "v1"))
    rows_ok = (
        len(good.rows) == 12
        and all(r.prompt_version in ("v1", "v2") and r.prompt_digest and r.fixture_version == "fx-v1"
                and r.grader_version and r.passed for r in good.rows)
    )
    checks.append(("every row ties prompt/fixture/grader versions", rows_ok))

    bad = reg.compare("assistant", "v1", "v3", EXAMPLES, stub_runner)
    checks.append(("breached required field blocks promotion",
                   bad.decision == "blocked" and not bad.promotable
                   and reg.live_default("assistant") == "v1"))

    single = reg.compare("assistant", "v1", "v2", EXAMPLES[:1], stub_runner)
    checks.append(("single sample is insufficient, no winner", single.decision == "insufficient_data"))

    mixed = EXAMPLES[:2] + [PromptExample("sum-1", "fx-v2", "summary", {}, {"summary": "x"})] + EXAMPLES[3:5]
    incomparable = reg.compare("assistant", "v1", "v2", mixed, stub_runner)
    checks.append(("mixed fixture versions incomparable", incomparable.decision == "invalid_input"))

    try:
        reg.register(PromptVersion("assistant", "v1", "mutated template"))
        immutable = False
    except PromptVersionError:
        immutable = True
    checks.append(("registered version immutable", immutable))

    padded = reg.compare(" assistant ", " v1 ", " v2 ", EXAMPLES, stub_runner)
    checks.append(("padded versions accounted canonically",
                   padded.decision == "evidence_candidate" and padded.promotable
                   and "6/6" in padded.reason))
    import dataclasses
    checks.append(("replace cannot flip blocked to promotable",
                   dataclasses.replace(bad, decision="evidence_candidate").promotable is False))
    reg.set_live_default(" ASSISTANT ", " V1 ")
    checks.append(("live default canonicalized", reg.live_default("assistant") == "v1"))

    def mutate(prompt, example):
        object.__setattr__(prompt, "template", "mutated")
        return dict(example.expected)

    checks.append(("runner prompt mutation blocked",
                   reg.compare("assistant", "v1", "v2", EXAMPLES, mutate).decision == "blocked"
                   and "mutated" not in reg.get("assistant", "v1").template))

    def huge(prompt, example):
        out = dict(example.expected)
        out["summary"] = 10 ** 5000
        return out

    checks.append(("huge output typed breach",
                   reg.compare("assistant", "v1", "v2", EXAMPLES, huge).decision == "blocked"))
    many = [PromptExample(f"fx-{i}", "fx-v1", "summary", {}, {"summary": "x"})
            for i in range(1001)]
    checks.append(("examples bounded",
                   reg.compare("assistant", "v1", "v2", many, stub_runner).decision == "invalid_input"))

    record = json.dumps(good.to_record()) + json.dumps(bad.to_record())
    checks.append(("redacted record has no raw input marker", MARKER not in record))

    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'} {name}")
    print(f"UTP-077 probe {len(checks) - len(failed)}/{len(checks)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
