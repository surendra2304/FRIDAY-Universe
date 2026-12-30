"""UTP-215: endpoint reachability is not worker proof."""

from app.providers.worker_readiness import assess

BASE = dict(intended_worker="worker-1", intended_revision="rev-2", now=1000)


def _resp(**over):
    data = {"http_ok": True, "worker_id": "worker-1", "revision": "rev-2",
            "observed_at": 990, "resource_state": "ready"}
    data.update(over)
    return data


def test_only_fresh_matching_worker_ready():
    assert assess(**BASE, response=_resp())["intended_ready"] is True
    sub = assess(**BASE, response=_resp(worker_id="worker-2"))
    assert sub["reachable"] is True and sub["intended_ready"] is False
    assert sub["reason"] == "substitute_worker"
    wrong = assess(**BASE, response=_resp(revision="rev-1"))
    assert wrong["intended_ready"] is False
    stale = assess(**BASE, response=_resp(observed_at=100))
    assert stale["intended_ready"] is False
    assert stale["reason"] == "stale_observation"


def test_unknown_stays_unknown_no_exception_leak():
    result = assess(**BASE, response=None)
    assert result["resource_state"] == "unknown"
    assert result["intended_ready"] is False
    assert "Traceback" not in str(result)


def test_future_and_non_numeric_observed_never_ready():
    import math
    future = assess(**BASE, response=_resp(observed_at=2000))
    assert future["intended_ready"] is False
    assert future["reason"] == "future_observation"
    for bad in ("990", None, True, math.nan, math.inf, [990], 10 ** 400):
        result = assess(**BASE, response=_resp(observed_at=bad))
        assert result["intended_ready"] is False
        assert result["reason"] == "invalid_observation"


def test_http_ok_string_false_not_reachable():
    for bad in ("false", "true", 1, "yes"):
        result = assess(**BASE, response=_resp(http_ok=bad))
        assert result["reachable"] is False
        assert result["intended_ready"] is False


def test_invalid_max_age_never_ready():
    import math
    for bad in (-1, math.nan, math.inf, "60", True, None, 10 ** 400):
        result = assess(**{**BASE, "max_age_seconds": bad}, response=_resp())
        assert result["intended_ready"] is False


def test_blank_identity_and_non_dict_never_ready_or_crash():
    for bad in (None, "x", 1, ["x"], True):
        assert assess(**BASE, response=bad)["intended_ready"] is False
    assert assess(**{**BASE, "intended_worker": "  "}, response=_resp(worker_id="  "))["intended_ready"] is False
    assert assess(**{**BASE, "intended_revision": ""}, response=_resp(revision=""))["intended_ready"] is False
