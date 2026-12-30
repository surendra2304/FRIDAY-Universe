"""UTP-222: transformation traceable."""

from intelx.agents.transformation_trace import (
    trace_transformation, verify_digest)

STEPS = [
    {"name": "parse", "input_type": "text", "output_type": "record",
     "output": {"a": 1}},
    {"name": "score", "input_type": "record", "output_type": "number",
     "output": 0.5},
]


def test_variants_typed_and_digest_verifies():
    r = trace_transformation(STEPS)
    assert r["status"] == "complete" and r["result"] == 0.5
    assert [s["output_type"] for s in r["steps"]] == ["record", "number"]
    assert len(r["digest"]) == 64 and verify_digest(r) is True


def test_digest_changes_with_output():
    other = [dict(STEPS[0]), {**STEPS[1], "output": 0.6}]
    assert trace_transformation(other)["digest"] != \
        trace_transformation(STEPS)["digest"]


def test_tampered_trace_fails_digest():
    r = trace_transformation(STEPS)
    r["steps"][-1]["output"] = 9.9
    assert verify_digest(r) is False


def test_incomplete_no_guess():
    for steps in ([], [{**STEPS[0], "output_type": None}],
                  [{"name": "parse", "input_type": "text",
                    "output_type": "record"}],
                  [STEPS[0], {**STEPS[1], "input_type": "text"}]):
        r = trace_transformation(steps)
        assert r["status"] == "incomplete"
        assert r["result"] is None and r["digest"] is None


def test_unavailable_no_guess():
    r = trace_transformation([STEPS[0], {**STEPS[1], "available": False}])
    assert r["status"] == "unavailable"
    assert r["result"] is None and r["digest"] is None
    assert verify_digest(r) is False


def test_adversarial_steps_never_complete_no_crash():
    bad = [
        [{**STEPS[0], "name": "   "}],
        [{**STEPS[1], "output": "not-a-number"}],
        [{**STEPS[1], "output": True}],
        [{**STEPS[1], "output": float("nan")}],
        ["x"],
        "abc",
        None,
    ]
    for steps in bad:
        r = trace_transformation(steps)
        assert r["status"] == "incomplete"
        assert r["result"] is None and r["digest"] is None


def test_huge_number_and_nonstring_name_incomplete():
    for steps in ([{**STEPS[1], "output": 10**400}],
                  [{**STEPS[0], "name": 123}]):
        r = trace_transformation(steps)
        assert r["status"] == "incomplete" and r["result"] is None


def test_nested_non_finite_record_incomplete():
    steps = [{"name": "a", "input_type": "text",
              "output_type": "record", "output": {"x": float("nan")}}]
    r = trace_transformation(steps)
    assert r["status"] == "incomplete" and r["result"] is None


def test_m16_credential_name_never_complete():
    import json as _json
    for bad in ("sk.live_abc123", "sk%2Dlive_abc123", "ghp.abc123"):
        r = trace_transformation([{"name": bad, "input_type": "text", "output_type": "text", "output": "x"}])
        assert r["status"] != "complete", bad
        assert bad not in _json.dumps(r, default=str), bad
