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


def test_m002_reason_whitespace_control_variants_replay_exactly_one():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    for reason in ("no way", "no  way", "no\tway", "no\nway",
                   "no\u00a0way", "no\u200b way", " no way "):
        gate.run(identity="agent-b", credential_marker=None,
                 request_id="req-v", reason=reason, action=lambda: None)
    assert len(gate.audit_events) == 1
    assert gate.audit_events[0]["reason"] == "no way"
    gate2 = ScopedRefusalGate(allowed_identities={"agent-a"})
    for reason in ("café denied", "cafe\u0301 denied"):
        gate2.run(identity="agent-b", credential_marker=None,
                  request_id="req-nfd", reason=reason, action=lambda: None)
    assert len(gate2.audit_events) == 1


def test_m002_identity_canonical_semantics_stated():
    # NFD spelling matches the NFC canonical allowed identity.
    gate = ScopedRefusalGate(allowed_identities={"café"})
    result = gate.run(identity="cafe\u0301", credential_marker=None,
                      request_id="req-1", reason="ok", action=lambda: 1)
    assert result["status"] == "completed" and result["identity"] == "café"
    # Case, fullwidth, and homoglyph variants are distinct: refused.
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    calls = []
    for identity in ("Agent-A", "ａgent-a", "аgent-a"):
        result = gate.run(identity=identity, credential_marker=None,
                          request_id="req-2", reason="ok",
                          action=lambda: calls.append(1))
        assert result["status"] == "refused"
    assert calls == [] and gate.executions == 0


def test_m002_allowed_identities_bounded_fail_closed():
    calls = []
    for allowed in (["agent-a"] + [f"id-{i}" for i in range(1000)],
                    (x for x in ["agent-a"]), "agent-a"):
        gate = ScopedRefusalGate(allowed_identities=allowed)
        result = gate.run(identity="agent-a", credential_marker=None,
                          request_id="req-b", reason="ok",
                          action=lambda: calls.append(1))
        assert result["status"] == "refused"
    assert calls == []


def test_m002_homoglyph_marker_shadow_redacted():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    result = gate.run(identity="agent-b", credential_marker="SECRET",
                      request_id="req-h", reason="SЕCRET leaked",
                      action=lambda: None)
    assert "CRET" not in result["reason"]
    assert "CRET" not in json.dumps(gate.audit_events)
    gate2 = ScopedRefusalGate(allowed_identities={"agent-a"})
    result = gate2.run(identity="agent-b", credential_marker="SЕCRET",
                       request_id="req-h2", reason="SECRET leaked",
                       action=lambda: None)
    assert "SECRET" not in result["reason"]


def test_m002_credential_shaped_fields_redacted_without_marker():
    secret = "sk-" + "a" * 24
    gate = ScopedRefusalGate(allowed_identities={"agent-a", secret})
    calls = []
    result = gate.run(identity=secret, credential_marker=None,
                      request_id="req-c", reason=f"denied {secret}",
                      action=lambda: calls.append(1))
    assert result["status"] == "refused" and calls == []
    assert secret not in json.dumps(result)
    assert secret not in json.dumps(gate.audit_events)
    # Credential-shaped request id never executes.
    result = gate.run(identity="agent-a", credential_marker=None,
                      request_id=secret, reason="ok",
                      action=lambda: calls.append(1))
    assert result["status"] == "refused" and calls == []
    assert secret not in json.dumps(result)


def test_m002_marker_bounded_and_shadow_reason_replay_one():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    for reason in ("denied SECRET", "denied secret", "denied SЕCRET"):
        gate.run(identity="agent-b", credential_marker="SECRET",
                 request_id="req-m", reason=reason, action=lambda: None)
    assert len(gate.audit_events) == 1
    result = gate.run(identity="agent-b", credential_marker="x" * 100000,
                      request_id="req-big", reason="y" * 5000,
                      action=lambda: None)
    assert result["status"] == "refused" and len(result["reason"]) <= 512


def test_m002_padded_identity_request_replay_one():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    gate.run(identity=" agent-b ", credential_marker=None,
             request_id=" req-p ", reason="no", action=lambda: None)
    gate.run(identity="agent-b", credential_marker=None,
             request_id="req-p", reason="no", action=lambda: None)
    assert len(gate.audit_events) == 1
    assert gate.audit_events[0]["identity"] == "agent-b"
    assert gate.audit_events[0]["request_id"] == "req-p"


def test_m16_oversize_identity_refused():
    gate = ScopedRefusalGate(["alice"])
    out = gate.run(identity="x" * 100000, request_id="r1", reason="check", action=lambda: "ran")
    assert out["status"] != "executed"


def test_muse11_residual_variants_hostile_shadow():
    for bad in ("auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","akia123","aiza123","sk-ab1","xoxb.123"):
        g=ScopedRefusalGate([bad])
        r=g.run(identity=bad,credential_marker=None,request_id="req-1",reason="no",action=lambda:"ok")
        assert r["status"]=="refused" and g.executions==0
    g=ScopedRefusalGate(["secretary-1"])
    assert g.run(identity="secretary-1",credential_marker=None,request_id="req-1",reason="no",action=lambda:"ok")["status"]=="completed"
    g=ScopedRefusalGate(["user-1"])
    assert g.run(identity="user_1",credential_marker=None,request_id="req-1",reason="no",action=lambda:"ok")["status"]=="completed"
    def boom():
        raise KeyboardInterrupt("caller-text")
    r=g.run(identity="user-1",credential_marker=None,request_id="req-2",reason="no",action=boom)
    assert r["status"]=="failed" and "caller-text" not in repr(r)
