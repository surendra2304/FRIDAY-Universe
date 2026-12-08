from app.services.zero_trust_enforcer import ZeroTrustEnforcer


def test_access_without_registered_device_health_is_challenged():
    enforcer = ZeroTrustEnforcer()
    identity = enforcer.verify_identity(
        "user-1",
        device_id="unregistered-device",
        authentication_level=0.95,
    )

    decision = enforcer.evaluate_access(identity.identity_id, "secrets", "read")

    assert decision.decision == "challenge"
    assert "Require Device Health" in decision.policy_rules


def test_healthy_registered_device_can_pass_device_gate():
    enforcer = ZeroTrustEnforcer()
    enforcer.register_device("healthy-device")
    identity = enforcer.verify_identity(
        "user-2", device_id="healthy-device", authentication_level=0.95
    )

    decision = enforcer.evaluate_access(identity.identity_id, "secrets", "read")

    assert decision.decision == "allow"
