"""UTP-124: scoped refusal with one attributable audit event."""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.scoped_refusal import ScopedRefusalGate

MARKER = "fake-credential-marker-xyz"


def test_denied_typed_refusal_one_audit_event_zero_executions():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    calls = []
    result = gate.run(
        identity="agent-b",
        credential_marker=MARKER,
        request_id="req-1",
        reason=f"out_of_scope presented {MARKER}",
        action=lambda: calls.append(1),
    )
    assert result["status"] == "refused"
    assert result["error_type"] == "scoped_refusal"
    assert result["executions"] == 0 and calls == [] and gate.executions == 0
    assert len(gate.audit_events) == 1
    event = gate.audit_events[0]
    assert event["event_type"] == "logical_denial"
    assert event["request_id"] == "req-1" and event["identity"] == "agent-b"
    assert event["correlation_id"] == result["audit_event"]["correlation_id"]
    # Reason retained, credential marker nowhere in audit output.
    assert "out_of_scope" in event["reason"]
    assert MARKER not in json.dumps(gate.audit_events)
    assert MARKER not in json.dumps(result)


def test_allowed_noop_executes_once_under_expected_identity():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    calls = []
    result = gate.run(
        identity="agent-a",
        credential_marker=MARKER,
        request_id="req-2",
        reason="in_scope",
        action=lambda: calls.append("noop") or "done",
    )
    assert result["status"] == "completed"
    assert result["identity"] == "agent-a"
    assert result["executions"] == 1 and calls == ["noop"]
    assert gate.audit_events == []


def test_m16_denied_replay_no_duplicate_audit_and_marker_redacted_everywhere():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    kwargs = dict(identity=f"agent-b-{MARKER}", credential_marker=MARKER,
                  request_id=f"req-{MARKER}", reason=f"denied {MARKER}",
                  action=lambda: 1)
    first = gate.run(**kwargs)
    second = gate.run(**kwargs)
    assert len(gate.audit_events) == 1
    assert first["audit_event"]["correlation_id"] == second["audit_event"]["correlation_id"]
    assert MARKER not in json.dumps(gate.audit_events)
    assert MARKER not in json.dumps(first)


def test_m16_surrogate_malformed_typed_refusal_and_reason_bounded():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    result = gate.run(identity="bad\ud800", credential_marker=None,
                      request_id="req", reason="x" * 1000000,
                      action=lambda: 1)
    assert result["status"] == "refused"
    assert len(result["reason"]) <= 512
    json.dumps(result)


def test_m16_action_failure_typed_no_secret_and_state_private():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    def boom():
        raise RuntimeError("SECRET-VALUE")
    result = gate.run(identity="agent-a", credential_marker=None,
                      request_id="req", reason="in_scope", action=boom)
    assert result["status"] == "failed"
    assert "SECRET-VALUE" not in json.dumps(result)
    gate.audit_events.append({"forged": True})
    assert gate.audit_events == []
    try:
        gate.executions = 99
    except AttributeError:
        pass
    assert gate.executions == 0


def test_m16_control_split_marker_not_reconstituted():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    result = gate.run(identity="agent-b", credential_marker="SECRET",
                      request_id="req", reason="SEC\x00RET leaked",
                      action=lambda: 1)
    assert "SECRET" not in json.dumps(result)
    assert "SECRET" not in json.dumps(gate.audit_events)


def test_m16_correlation_unambiguous_distinct_denials_audited():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    gate.run(identity="c", credential_marker=None, request_id="a:b",
             reason="denied", action=lambda: 1)
    gate.run(identity="b:c", credential_marker=None, request_id="a",
             reason="denied", action=lambda: 1)
    assert len(gate.audit_events) == 2


def test_m16_malformed_request_id_not_executed():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    calls = []
    for bad in (None, "", "bad\ud800", "x" * 600):
        result = gate.run(identity="agent-a", credential_marker=None,
                          request_id=bad, reason="in_scope",
                          action=lambda: calls.append(1))
        assert result["status"] == "refused"
    assert calls == [] and gate.executions == 0


def test_m16_str_subclass_marker_redacted():
    class Marker(str):
        pass
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    result = gate.run(identity="agent-b", credential_marker=Marker(MARKER),
                      request_id="req", reason=f"denied {MARKER}",
                      action=lambda: 1)
    assert MARKER not in json.dumps(result)


def test_m16_marker_variants_redacted():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    for marker in ("SEC\x00RET", " SECRET "):
        result = gate.run(identity="agent-b", credential_marker=marker,
                          request_id="req-v", reason="SECRET leaked",
                          action=lambda: None)
        assert "SECRET" not in result["reason"]
    result = gate.run(identity="agent-b", credential_marker="SECRET",
                      request_id="req-w", reason="ｓｅｃｒｅｔ leaked",
                      action=lambda: None)
    assert "ｓｅｃｒｅｔ" not in result["reason"]


def test_m16_redacted_identity_collision_distinct():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    for identity in ("SECRET", "[redacted]"):
        gate.run(identity=identity, credential_marker="SECRET",
                 request_id="req-c", reason="nope", action=lambda: None)
    assert len(gate.audit_events) == 2


def test_m16_evicted_denial_replay_still_exactly_one():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    gate.run(identity="agent-b", credential_marker=None,
             request_id="req-0", reason="first", action=lambda: None)
    for i in range(1025):
        gate.run(identity="agent-b", credential_marker=None,
                 request_id=f"req-{i + 1}", reason="filler",
                 action=lambda: None)
    before = len(gate.audit_events)
    gate.run(identity="agent-b", credential_marker=None,
             request_id="req-0", reason="first", action=lambda: None)
    assert len(gate.audit_events) == before


def test_m16_reentrant_action_own_count():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})

    def outer():
        return gate.run(identity="agent-a", credential_marker=None,
                        request_id="req-inner", reason="ok",
                        action=lambda: None)

    result = gate.run(identity="agent-a", credential_marker=None,
                      request_id="req-outer", reason="ok", action=outer)
    assert result["executions"] == 1
    assert gate.executions == 2


def test_m16_redacted_identity_cannot_authorize():
    gate = ScopedRefusalGate(allowed_identities={"[redacted]"})
    calls = []
    result = gate.run(identity="SECRET", credential_marker="SECRET",
                      request_id="req-b", reason="nope",
                      action=lambda: calls.append(1))
    assert result["status"] == "refused" and calls == []


def test_m16_casefold_and_nfd_shadows_redacted_cleanly():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    result = gate.run(identity="agent-b", credential_marker="SECRET",
                      request_id="req-s", reason="ßSECRET leaked",
                      action=lambda: None)
    assert result["reason"] == "ß[redacted] leaked"
    result = gate.run(identity="agent-b", credential_marker="SECRET",
                      request_id="req-n", reason="SE\u0301CRET leaked",
                      action=lambda: None)
    assert "CRET" not in result["reason"]


def test_m16_reason_whitespace_replay_exactly_one():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    for reason in ("no", " no "):
        gate.run(identity="agent-b", credential_marker=None,
                 request_id="req-r", reason=reason, action=lambda: None)
    assert len(gate.audit_events) == 1


def test_m16_allowed_identities_exact_container():
    gate = ScopedRefusalGate(allowed_identities={"agent-a": True})
    result = gate.run(
        identity="agent-a",
        credential_marker=MARKER,
        request_id="req-dict",
        reason="in_scope",
        action=lambda: 1,
    )
    assert result["status"] == "refused"


def test_m16_padded_allowed_identity_refused():
    gate = ScopedRefusalGate(allowed_identities={" agent-a "})
    calls = []
    result = gate.run(
        identity="agent-a",
        credential_marker=None,
        request_id="req-m16",
        reason="out_of_scope",
        action=lambda: calls.append(1),
    )
    assert result["status"] == "refused"
    assert calls == []


def test_x3_replay_marker_remediates_stored_audit():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    kwargs = dict(identity="agent-b", request_id="req-9",
                  reason=f"denied {MARKER}", action=lambda: 1)
    gate.run(credential_marker=None, **kwargs)
    assert MARKER in json.dumps(gate.audit_events)
    gate.run(credential_marker=MARKER, **kwargs)
    assert len(gate.audit_events) == 1
    assert MARKER not in json.dumps(gate.audit_events)


def test_x3_credential_shaped_identity_never_executes_or_echoes():
    bad = "sk-" + "A" * 24
    gate = ScopedRefusalGate(allowed_identities={bad, "agent-a"})
    calls = []
    result = gate.run(identity=bad, credential_marker=None,
                      request_id="req-10", reason="in_scope",
                      action=lambda: calls.append(1))
    assert result["status"] == "refused" and calls == []
    assert bad not in json.dumps(result)
    assert bad not in json.dumps(gate.audit_events)


def test_x3_marker_variants_not_echoed():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    variants = [MARKER.replace("-", "%2D"), MARKER.replace("-", "_"),
                MARKER.replace("a", "\u0430", 1)]
    for i, variant in enumerate(variants):
        result = gate.run(identity="agent-b", credential_marker=MARKER,
                          request_id=f"req-v{i}", reason=f"denied {variant}",
                          action=lambda: 1)
        assert variant not in json.dumps(result)
        assert variant not in json.dumps(gate.audit_events)


def test_x3_marker_beyond_pretruncate_and_correlation_distinct():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    base = "x" * 5000
    r1 = gate.run(identity="agent-b", credential_marker=MARKER,
                  request_id="req-11", reason=base + " tail-one",
                  action=lambda: 1)
    r2 = gate.run(identity="agent-b", credential_marker=MARKER,
                  request_id="req-11", reason=base + " tail-two",
                  action=lambda: 1)
    assert r1["audit_event"]["correlation_id"] != r2["audit_event"]["correlation_id"]
    r3 = gate.run(identity="agent-b", credential_marker=MARKER,
                  request_id="req-12", reason=base + MARKER,
                  action=lambda: 1)
    assert MARKER not in json.dumps(r3)
    assert MARKER not in json.dumps(gate.audit_events)


def test_x3_separator_variant_credential_identity_refused_not_echoed():
    calls = []
    for bad in ("s.e.c.r.e.t-1", "s/e/c/r/e/t-1", "s_e_c_r_e_t-1",
                "t.o.k.e.n-1", "p.a.s.s.w.o.r.d-1"):
        gate = ScopedRefusalGate(allowed_identities={bad, "agent-a"})
        result = gate.run(identity=bad, credential_marker=None,
                          request_id="req-sep", reason="in_scope",
                          action=lambda: calls.append(1))
        assert result["status"] == "refused", bad
        assert bad not in json.dumps(result)
        assert bad not in json.dumps(gate.audit_events)
    assert calls == []
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    result = gate.run(identity="agent-b", credential_marker=MARKER,
                      request_id="req-sep2",
                      reason=f"denied s.e.c.r.e.t=hunter2value {MARKER}",
                      action=lambda: 1)
    assert "hunter2value" not in json.dumps(result)
    assert "s.e.c.r.e.t" not in json.dumps(result)
    assert "hunter2value" not in json.dumps(gate.audit_events)


def test_x3_benign_token_password_labels_allowed():
    for label in ("token-1", "password-1", "secretary-1"):
        gate = ScopedRefusalGate(allowed_identities={label})
        calls = []
        result = gate.run(identity=label, credential_marker=None,
                          request_id="req-benign", reason="in_scope",
                          action=lambda: calls.append(1) or "done")
        assert result["status"] == "completed", label
        assert result["identity"] == label and calls == [1]


def test_x3_homoglyph_ze_marker_variant_not_echoed():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    variant = MARKER.replace("z", "\u0437")
    result = gate.run(identity="agent-b", credential_marker=MARKER,
                      request_id="req-ze", reason=f"denied {variant}",
                      action=lambda: 1)
    assert variant not in json.dumps(result)
    assert variant not in json.dumps(gate.audit_events)


def test_x3_private_state_not_forgeable_via_mangled_names():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    for attr, value in (("_ScopedRefusalGate__allowed", {"agent-b"}),
                        ("_ScopedRefusalGate__audit_events", []),
                        ("_ScopedRefusalGate__executions", 99)):
        try:
            setattr(gate, attr, value)
        except AttributeError:
            pass
        else:
            raise AssertionError(f"mangled attribute settable: {attr}")
    for attr in ("_ScopedRefusalGate__allowed",
                 "_ScopedRefusalGate__audit_events"):
        try:
            getattr(gate, attr)
        except AttributeError:
            pass
        else:
            raise AssertionError(f"mangled attribute readable: {attr}")
    calls = []
    result = gate.run(identity="agent-b", credential_marker=None,
                      request_id="req-forge", reason="denied",
                      action=lambda: calls.append(1))
    assert result["status"] == "refused" and calls == []
    assert len(gate.audit_events) == 1
    assert gate.audit_events[0]["event_type"] == "logical_denial"
    assert gate.executions == 0


def test_x3_distinct_malformed_identities_distinct_correlations():
    class Hostile(str):
        pass
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    malformed = ["bad\ud800", "\u0301", " agent-b ", 123, Hostile("agent-b")]
    correlations = []
    for identity in malformed:
        result = gate.run(identity=identity, credential_marker=None,
                          request_id="req-mal", reason="denied",
                          action=lambda: 1)
        assert result["status"] == "refused"
        assert result["identity"] is None
        correlations.append(result["audit_event"]["correlation_id"])
    assert len(set(correlations)) == len(malformed)
    assert len(gate.audit_events) == len(malformed)
    # Exact replay of one malformed denial still dedupes.
    gate.run(identity="bad\ud800", credential_marker=None,
             request_id="req-mal", reason="denied", action=lambda: 1)
    assert len(gate.audit_events) == len(malformed)


def test_x12_strict_identity_auth_key_credential_refused_benign_ok():
    calls = []
    for bad in ("auth-1", "key-1", "credential-1", "credentials-1",
                "privatekey-1"):
        gate = ScopedRefusalGate(allowed_identities={bad, "agent-a"})
        result = gate.run(identity=bad, credential_marker=None,
                          request_id="req-strict", reason="in_scope",
                          action=lambda: calls.append(1))
        assert result["status"] == "refused", bad
        assert bad not in json.dumps(result)
        assert bad not in json.dumps(gate.audit_events)
    assert calls == []
    for label in ("token-1", "password-1", "secretary-1", "author-1"):
        gate = ScopedRefusalGate(allowed_identities={label})
        result = gate.run(identity=label, credential_marker=None,
                          request_id="req-benign2", reason="in_scope",
                          action=lambda: "done")
        assert result["status"] == "completed", label


def test_x12_reason_assignments_not_retained():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    for i, assignment in enumerate((
            "token=hunter2value", "auth=hunter2value",
            "credential=hunter2value", "privatekey=hunter2value",
            "secret=hunter2value")):
        result = gate.run(identity="agent-b", credential_marker=None,
                          request_id=f"req-assign{i}",
                          reason=f"denied {assignment}",
                          action=lambda: 1)
        assert result["reason"] == "refused", assignment
        assert "hunter2value" not in json.dumps(result)
        assert "hunter2value" not in json.dumps(gate.audit_events)


def test_x12_huge_reason_bounded_and_not_retained():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    huge = "x" * 2_000_000 + " token=hunter2value"
    result = gate.run(identity="agent-b", credential_marker=MARKER,
                      request_id="req-huge", reason=huge,
                      action=lambda: 1)
    assert result["status"] == "refused"
    assert len(result["reason"]) <= 512
    assert "hunter2value" not in json.dumps(result)
    assert "hunter2value" not in json.dumps(gate.audit_events)
    # Distinct huge reasons with distinct tails stay distinct.
    r2 = gate.run(identity="agent-b", credential_marker=MARKER,
                  request_id="req-huge", reason=huge + " tail-two",
                  action=lambda: 1)
    assert r2["audit_event"]["correlation_id"] != result["audit_event"]["correlation_id"]


def test_m16_shaped_prefix_identity_refused():
    for bad in ("akia123", "aiza123"):
        gate = ScopedRefusalGate(allowed_identities={"agent-a"})
        result = gate.run(identity=bad, credential_marker=MARKER, request_id=bad, reason="x", action=lambda: 1)
        assert result["status"] == "refused", bad
        assert bad not in json.dumps(result)
        assert bad not in json.dumps(gate.audit_events)
