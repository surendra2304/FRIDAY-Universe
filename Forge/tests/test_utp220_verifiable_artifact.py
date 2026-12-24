"""UTP-220: requester-verifiable artifact handoff."""

from app.verification.verifiable_artifact import digest_of, handoff

ARTIFACT = b"upper-transformer-v1"
DIGEST = digest_of(ARTIFACT)


def _run():
    return "HELLO"


def test_same_artifact_known_output_accepted_not_published():
    result = handoff(artifact=ARTIFACT, builder_digest=DIGEST,
                     consumer_digest=DIGEST, run=_run,
                     expected_output="HELLO", verification_passed=True)
    assert result["useful"] is True
    assert result["accepted"] is True
    assert result["published"] is False
    assert result["builder_digest"] == result["consumer_digest"] == DIGEST


def test_wrong_and_failed_honest_no_acceptance():
    wrong = handoff(artifact=b"lookalike", builder_digest=DIGEST,
                    consumer_digest=DIGEST, run=_run,
                    expected_output="HELLO", verification_passed=True)
    assert wrong["useful"] is False and wrong["accepted"] is False
    failed = handoff(artifact=ARTIFACT, builder_digest=DIGEST,
                     consumer_digest=DIGEST, run=_run,
                     expected_output="HELLO", verification_passed=False)
    assert failed["reason"] == "verification_failed"
    assert failed["accepted"] is False and failed["published"] is False
    none = handoff(artifact=None, builder_digest=None,
                   consumer_digest=None, run=_run,
                   expected_output="HELLO", verification_passed=True)
    assert none["reason"] == "no_artifact"
