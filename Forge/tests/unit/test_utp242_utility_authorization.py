"""UTP-242: separate inspect authorization from adapt permission.

Pass: only a permitted local utility may produce the known output
artifact and matching digest. Ref-only and unknown license cases
remain read-only and traceable, with zero transfer or activation.
"""

import hashlib

from app.delivery.utility_authorization import evaluate_utility


def _utility(license_state):
    return {
        "id": "local-util-1",
        "license": license_state,
        "known_output": "known artifact bytes",
    }


def test_permitted_with_adapt_authorization_produces_artifact_and_digest():
    decision = evaluate_utility(
        _utility("permitted"), inspect_authorized=True, adapt_authorized=True
    )
    assert decision.adapted is True
    assert decision.artifact == "known artifact bytes"
    assert decision.digest == hashlib.sha256(
        b"known artifact bytes"
    ).hexdigest()
    assert decision.transferred is False
    assert decision.activated is False


def test_inspect_authorization_alone_is_read_only():
    decision = evaluate_utility(
        _utility("permitted"), inspect_authorized=True, adapt_authorized=False
    )
    assert decision.inspected is True
    assert decision.adapted is False
    assert decision.read_only is True
    assert decision.artifact is None
    assert decision.digest is None


def test_ref_only_and_unknown_remain_read_only_traceable_no_transfer():
    for license_state in ("ref_only", "unknown", None):
        decision = evaluate_utility(
            _utility(license_state),
            inspect_authorized=True,
            adapt_authorized=True,
        )
        assert decision.inspected is True
        assert decision.adapted is False
        assert decision.read_only is True
        assert decision.artifact is None
        assert decision.transferred is False
        assert decision.activated is False
        assert decision.trace

    decision = evaluate_utility(
        _utility("permitted"), inspect_authorized=False, adapt_authorized=True
    )
    assert decision.inspected is False
    assert decision.adapted is False
