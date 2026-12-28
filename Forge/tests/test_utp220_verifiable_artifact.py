"""UTP-220: requester-verifiable artifact handoff (hardened)."""

import pytest

from app.verification.verifiable_artifact import digest_of, handoff

ARTIFACT = b"upper-transformer-v1"
DIGEST = digest_of(ARTIFACT)


def _run():
    return "HELLO"


def _handoff(**overrides):
    kwargs = dict(artifact=ARTIFACT, builder_digest=DIGEST,
                  consumer_digest=DIGEST, run=_run,
                  expected_output="HELLO", verification_passed=True)
    kwargs.update(overrides)
    return handoff(**kwargs)


def test_same_artifact_known_output_accepted_not_published():
    result = _handoff()
    assert result["useful"] is True
    assert result["accepted"] is True
    assert result["published"] is False
    assert result["builder_digest"] == result["consumer_digest"] == DIGEST


def test_wrong_and_failed_honest_no_acceptance():
    wrong = _handoff(artifact=b"lookalike")
    assert wrong["useful"] is False and wrong["accepted"] is False
    assert wrong["reason"] == "wrong_artifact"
    failed = _handoff(verification_passed=False)
    assert failed["reason"] == "verification_failed"
    assert failed["accepted"] is False and failed["published"] is False
    none = _handoff(artifact=None, builder_digest=None,
                    consumer_digest=None)
    assert none["reason"] == "no_artifact"
    assert _handoff(artifact=b"")["reason"] == "no_artifact"


def test_verification_must_be_exactly_true():
    for value in ("false", "true", 1, 1.0, [True], object()):
        result = _handoff(verification_passed=value)
        assert result["reason"] == "verification_failed", value
        assert result["useful"] is False and result["accepted"] is False


def test_invalid_artifact_typed_no_crash():
    for artifact in ("text", bytearray(ARTIFACT), memoryview(ARTIFACT),
                     42, ["x"]):
        result = _handoff(artifact=artifact)
        assert result["reason"] == "invalid_artifact", artifact
        assert result["accepted"] is False
    with pytest.raises(ValueError):
        digest_of("text")  # type: ignore[arg-type]


def test_invalid_digest_typed_never_echoed():
    secret = "***REDACTED***"
    for digest in (secret, DIGEST.upper(), " " + DIGEST, DIGEST + " ",
                   123, None):
        result = _handoff(consumer_digest=digest)
        assert result["reason"] == "invalid_digest", digest
        assert secret not in repr(result)
    result = _handoff(builder_digest=secret)
    assert result["reason"] == "invalid_digest"
    assert secret not in repr(result)


def test_run_failures_typed_no_echo():
    def boom():
        raise RuntimeError("secret-boom-detail")

    result = _handoff(run=boom)
    assert result["reason"] == "run_failed"
    assert "secret-boom-detail" not in repr(result)
    assert _handoff(run=42)["reason"] == "run_failed"


def test_output_equality_strict_type_and_value():
    assert _handoff(run=lambda: True,
                    expected_output=1)["reason"] == "output_mismatch"
    assert _handoff(run=lambda: 1,
                    expected_output=True)["reason"] == "output_mismatch"
    assert _handoff(run=lambda: 1.0,
                    expected_output=1)["reason"] == "output_mismatch"
    assert _handoff(run=lambda: [1],
                    expected_output=(1,))["reason"] == "output_mismatch"
    assert _handoff(run=lambda: float("nan"),
                    expected_output=float("nan"))["reason"] == \
        "output_mismatch"
    ok = _handoff(run=lambda: {"a": [1, True]},
                  expected_output={"a": [1, True]})
    assert ok["reason"] == "verified"


def test_output_deep_copied_not_aliased():
    out = {"x": [1]}
    result = _handoff(run=lambda: out, expected_output={"x": [1]})
    out["x"].append(2)
    assert result["output"] == {"x": [1]}


def test_mismatch_does_not_echo_output():
    result = _handoff(run=lambda: "secret-output-value")
    assert result["reason"] == "output_mismatch"
    assert "secret-output-value" not in repr(result)


def test_run_not_called_on_early_rejection():
    calls = []

    def counting():
        calls.append(1)
        return "HELLO"

    _handoff(artifact=b"lookalike", run=counting)
    _handoff(verification_passed="false", run=counting)
    _handoff(consumer_digest="bad", run=counting)
    assert calls == []


def test_muse11_credential_output_not_accepted():
    for bad in ("akia123", "aiza123", "sk-ab1", "secrets-1"):
        result = _handoff(run=lambda bad=bad: bad, expected_output=bad)
        assert result["accepted"] is False and bad not in str(result)


def test_credential_synonym_output_not_accepted():
    for bad in ("mnemonic-1", "mnemonics-1", "pin-1", "seedphrase-1",
                "otp-1", "recoveryphrase-1", "seed-1", "passphrase-1",
                "passcode-1", "keyvalue", "keydata", "pwdvalue",
                "seedvalue"):
        result = _handoff(run=lambda bad=bad: bad, expected_output=bad)
        assert result["accepted"] is False and bad not in str(result)
