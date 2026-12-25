"""UTP-129: route outcomes by request class, distinct receipts only."""

from app.providers.route_class_report import route_class_report

RECEIPTS = [
    {"request_id": "s1", "request_class": "simple",
     "selected_route": "local", "served_route": "local",
     "fallback": False, "timeout": False, "deadline_ms": 1000, "total_elapsed_ms": 55,
     "hops": [{"name": "gateway", "elapsed_ms": 5},
              {"name": "provider", "elapsed_ms": 50}]},
    {"request_id": "c1", "request_class": "complex",
     "selected_route": "primary", "served_route": "fallback",
     "fallback": True, "timeout": False, "deadline_ms": 1000, "total_elapsed_ms": 905,
     "hops": [{"name": "gateway", "elapsed_ms": 5},
              {"name": "provider", "elapsed_ms": 900}]},
    {"request_id": "u1", "request_class": "complex",
     "selected_route": "primary", "served_route": None,
     "fallback": False, "timeout": True, "deadline_ms": 1000, "total_elapsed_ms": 2005,
     "hops": [{"name": "gateway", "elapsed_ms": 5},
              {"name": "provider", "elapsed_ms": 2000}]},
]


def test_per_class_counts_replay_deduped():
    report = route_class_report(RECEIPTS + [RECEIPTS[0]],
                                mandatory_hops=["gateway", "provider"])
    assert report["status"] == "complete"
    assert report["distinct_receipts"] == 3
    simple = report["classes"]["simple"]
    assert simple["denominator"] == 1
    assert simple["fallback_rate"] == 0
    complex_ = report["classes"]["complex"]
    assert complex_["denominator"] == 2
    assert complex_["fallback_count"] == 1
    assert complex_["timeout_count"] == 1
    assert complex_["hop_request_ids"]["provider"] == ["c1", "u1"]


def test_missing_hop_or_class_is_incomplete_not_zero():
    broken = [dict(RECEIPTS[0], hops=[{"name": "gateway", "elapsed_ms": 5}]),
              {"request_id": "x1", "selected_route": "local",
               "served_route": "local", "hops": []}]
    report = route_class_report(broken, mandatory_hops=["gateway", "provider"])
    assert report["status"] == "incomplete"
    assert report["classes"]["simple"]["status"] == "incomplete"
    assert any("missing_hop" in r for r in report["incomplete_reasons"])
    assert any("missing_class" in r for r in report["incomplete_reasons"])


def test_nan_elapsed_incomplete():
    out = route_class_report([{"request_id":"r1","request_class":"c","hops":[{"name":"a","elapsed_ms":float("nan")}]}])
    assert out["status"] == "incomplete"


def test_m16_blank_identities_and_mandatory_string():
    out = route_class_report(
        [{"request_id": " ", "request_class": "x", "selected_route": "r", "hops": []}],
        mandatory_hops="gateway")
    assert out["status"] == "incomplete"
    out = route_class_report(
        [{"request_id": "a", "request_class": "x", "selected_route": "r",
          "served_route": "r", "fallback": False, "timeout": False,
          "deadline_ms": 100, "total_elapsed_ms": 1,
          "hops": [{"name": " gateway ", "elapsed_ms": 1}]}],
        mandatory_hops=["gateway"])
    assert out["status"] == "complete"


def test_m16_deadline_and_missing():
    row = {"request_id": "r1", "request_class": "a", "selected_route": "x",
           "served_route": "x", "fallback": False, "timeout": False,
           "deadline_ms": 10, "total_elapsed_ms": 5000,
           "hops": [{"name": "h", "elapsed_ms": 1}]}
    r = route_class_report([row], mandatory_hops=["h"])
    assert r["classes"]["a"]["deadline_missed_count"] == 1
    assert route_class_report(None)["status"] == "incomplete"
    assert route_class_report([])["status"] == "incomplete"
