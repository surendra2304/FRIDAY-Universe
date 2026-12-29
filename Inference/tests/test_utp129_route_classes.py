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


def _row(**over):
    row = {"request_id": "r1", "request_class": "a",
           "selected_route": "x", "served_route": "x",
           "fallback": False, "timeout": False,
           "deadline_ms": 1000, "total_elapsed_ms": 55,
           "hops": [{"name": "gateway", "elapsed_ms": 5},
                    {"name": "provider", "elapsed_ms": 50}]}
    row.update(over)
    return row


def test_m16_hop_names_cleaned_surrogate_oversize():
    for name in ["gate\ud800way", "g" * 1000000, "gate\x00way"]:
        out = route_class_report(
            [_row(hops=[{"name": name, "elapsed_ms": 5},
                        {"name": "provider", "elapsed_ms": 50}])],
            mandatory_hops=["gateway", "provider"])
        assert out["status"] == "incomplete"
        assert name not in str(out)


def test_m16_hostile_hop_mapping_no_secret_echo():
    from collections.abc import Mapping
    class Hostile(Mapping):
        def __getitem__(self, key):
            raise RuntimeError("secret-text")
        def __iter__(self):
            raise RuntimeError("secret-text")
        def __len__(self):
            return 1
        def items(self):
            raise RuntimeError("secret-text")
    out = route_class_report([_row(hops=[Hostile()])],
                             mandatory_hops=["gateway"])
    assert out["status"] == "incomplete"
    assert "secret-text" not in str(out)


def test_m16_contradictory_receipts_incomplete():
    cases = [
        _row(timeout=True),  # timeout but deadline met / elapsed 55
        _row(fallback=True),  # fallback but served == selected
        _row(deadline_met=False),  # elapsed 55 <= deadline 1000
        _row(total_elapsed_ms=10),  # hop sum 55 > total 10
    ]
    for row in cases:
        out = route_class_report([row],
                                 mandatory_hops=["gateway", "provider"])
        assert out["status"] == "incomplete", row
        assert any(r.startswith("contradictory_")
                   for r in out["incomplete_reasons"]), out


def test_m16_exact_numeric_deadline():
    class HostileFloat(float):
        def __float__(self):
            raise RuntimeError("caller text")

    row = dict(RECEIPTS[0], deadline_ms=HostileFloat(1000))
    report = route_class_report([row], mandatory_hops=["gateway", "provider"])
    assert report["status"] == "incomplete"


def test_m16_exact_bool_deadline_met():
    row = dict(RECEIPTS[0], deadline_met=1)
    report = route_class_report([row], mandatory_hops=["gateway", "provider"])
    assert report["status"] == "incomplete"


def test_m16_credential_names_never_complete_or_echoed():
    bad = "sk-" + "A" * 24
    jwt = ".".join(['eyJhbGciOiJIUzI1NiJ9', 'eyJzdWIiOiIxMjM0NTY3ODkwIn0', 'signaturepart'])  # assembled: fake fixture, not a credential
    for value in [bad, jwt, "api%2Dkey%3Dvalue", "\u0301\u0302"]:
        for field in ["request_id", "request_class"]:
            out = route_class_report([_row(**{field: value})],
                                     mandatory_hops=["gateway", "provider"])
            assert out["status"] == "incomplete"
            assert value not in str(out)
        out = route_class_report(
            [_row(hops=[{"name": value, "elapsed_ms": 5},
                        {"name": "provider", "elapsed_ms": 50}])],
            mandatory_hops=["gateway", "provider"])
        assert out["status"] == "incomplete"
        assert value not in str(out)


def test_mandatory_none_padded_replay_and_bounds():
    # Muse X3 fix claim 8091227736 (Muse 8 NEEDS WORK 8091047946 residuals).
    assert route_class_report(RECEIPTS, mandatory_hops=None)["status"] == "incomplete"
    padded = dict(RECEIPTS[0], hops=[{"name": " gateway ", "elapsed_ms": 5},
                                     {"name": "provider", "elapsed_ms": 50}])
    report = route_class_report([RECEIPTS[0], padded],
                                mandatory_hops=["gateway", "provider"])
    assert report["status"] == "complete"
    many = [dict(RECEIPTS[0], request_id=f"r{i}") for i in range(10001)]
    bounded = route_class_report(many, mandatory_hops=["gateway", "provider"])
    assert bounded["status"] == "incomplete"
    assert bounded["distinct_receipts"] == 10000
    assert "receipts_truncated" in bounded["incomplete_reasons"]


def test_m16_secret_variants_incomplete_benign_labels_complete():
    for bad in ("secret-1", "s.e.c.r.e.t-1", "%73ecret-1", "token-1", "auth-1", "key-1", "a1" * 15 + "b"):
        out = route_class_report([_row(request_id=bad)], mandatory_hops=["gateway", "provider"])
        assert out["status"] == "incomplete" and bad not in repr(out)
    for good in ("password-1", "api-key-1", "access-token-1", "secretary-1"):
        out = route_class_report([_row(request_id=good)], mandatory_hops=["gateway", "provider"])
        assert out["status"] == "complete"


def test_muse11_residual_variants_shadow_hostile():
    def row(rid): return {"request_id":rid,"request_class":"chat","selected_route":"r1","served_route":"r1","deadline_ms":100,"total_elapsed_ms":50,"hops":[{"name":"hop1","elapsed_ms":10}]}
    for bad in ("akia123","aiza123","xoxb.123"):
        out=route_class_report([row(bad)])
        assert out["distinct_receipts"]==0 and bad not in str(out)
    assert route_class_report([row("secretary-1")])["distinct_receipts"]==1
    assert route_class_report([row("req-1"),row("req_1")])["distinct_receipts"]==1
    def hostile():
        yield row("req-1")
        raise KeyboardInterrupt
    assert route_class_report(hostile())["status"]=="incomplete"
