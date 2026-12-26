"""UTP-004 fixture: CRM/AI/demo-market events, CRM replayed once."""
from intelx.research.cited_delivery import CitedResearchRouter


def _router():
    r = CitedResearchRouter()
    r.subscribe("friday", ["ai", "crm"])
    r.subscribe("futuris", ["crm", "ai", "demo-market"])
    r.subscribe("forge", ["demo-market"])
    return r


def _event(eid, topic, **kw):
    base = {"event_id": eid, "topic": topic, "source": "fixture-feed",
            "observed_at": 1766620800.0, "correlation_id": f"corr-{eid}",
            "source_supported": True, "source_available": True,
            "payload": {"headline": topic}}
    base.update(kw)
    return base


def test_exactly_once_relevant_consumers_with_citation():
    r = _router()
    assert r.ingest(_event("crm-1", "crm"))["delivered_to"] == ["friday", "futuris"]
    assert r.ingest(_event("ai-1", "ai"))["delivered_to"] == ["friday", "futuris"]
    assert r.ingest(_event("mkt-1", "demo-market"))["delivered_to"] == ["forge", "futuris"]
    replay = r.ingest(_event("crm-1", "crm"))
    assert replay == {"accepted": True, "duplicate": True, "delivered_to": []}
    ai = r.retrieve("friday", "ai")
    assert len(ai) == 1
    assert ai[0]["source"] == "fixture-feed"
    assert ai[0]["observed_at"] == 1766620800.0
    assert ai[0]["correlation_id"] == "corr-ai-1"
    assert [i["event_id"] for i in r.trace("futuris")] == ["crm-1", "ai-1", "mkt-1"]
    assert [i["event_id"] for i in r.retrieve("forge")] == ["mkt-1"]


def test_unsupported_or_unavailable_source_unverified_never_delivered():
    r = _router()
    out = r.ingest(_event("bad-1", "ai", source_supported=False))
    assert out["verified"] is False and out["label"] == "unverified"
    out = r.ingest(_event("bad-2", "ai", source_available=False))
    assert out["verified"] is False and out["delivered_to"] == []
    assert r.retrieve("friday") == []
    assert [u["event_id"] for u in r.unverified()] == ["bad-1", "bad-2"]


def test_malformed_input_typed_rejection_no_crash():
    r = _router()
    assert r.ingest([])["reason"] == "invalid_event"
    assert r.ingest(_event([], "ai"))["reason"] == "invalid_event_id"
    assert r.ingest(_event("x-1", {}))["reason"] == "invalid_topic"
    assert r.ingest(_event("x-2", "ai", observed_at=float("nan")))["reason"] == "invalid_observed_at"
    assert r.ingest(_event("x-3", "ai", observed_at=10**400))["reason"] == "invalid_observed_at"
    assert r.subscribe([], ["ai"])["reason"] == "invalid_consumer"
    assert r.subscribe("friday", [[]])["reason"] == "invalid_topics"

def test_whitespace_ids_and_observed_bounds_rejected():
    r = _router()
    assert r.ingest(_event(" ", "ai"))["reason"] == "invalid_event_id"
    assert r.ingest(_event("w-1", "ai", source=" "))["reason"] == "invalid_source"
    assert r.ingest(_event("w-2", "ai", correlation_id=" "))["reason"] == "invalid_correlation_id"
    assert r.ingest(_event("w-3", " "))["reason"] == "invalid_topic"
    assert r.ingest(_event("w-4", "ai", observed_at=-5))["reason"] == "invalid_observed_at"
    assert r.ingest(_event("w-5", "ai", observed_at=9999999999))["reason"] == "invalid_observed_at"
    assert r.retrieve("friday") == []


def test_m16_unverified_first_does_not_poison_id():
    r = CitedResearchRouter()
    r.subscribe("c", ["t"])
    base = {"event_id": "e1", "topic": "t", "source": "s", "observed_at": 1, "correlation_id": "k"}
    assert r.ingest({**base, "source_supported": False, "source_available": True})["verified"] is False
    out = r.ingest({**base, "source_supported": True, "source_available": True})
    assert out["verified"] is True and out["delivered_to"] == ["c"]


def test_m16_surrogate_payload_dropped():
    r = CitedResearchRouter()
    r.subscribe("c", ["t"])
    out = r.ingest({"event_id": "e2", "topic": "t", "source": "s", "observed_at": 1, "correlation_id": "k", "source_supported": True, "source_available": True, "payload": "\ud800"})
    assert out["verified"] is True
    assert r.retrieve("c")[0]["payload"] is None


def test_m16_bool_observed_rejected():
    r = CitedResearchRouter()
    out = r.ingest({"event_id": "e3", "topic": "t", "source": "s", "observed_at": True, "correlation_id": "k", "source_supported": True, "source_available": True})
    assert out["accepted"] is False


def test_m16_credential_identity_rejected():
    r = CitedResearchRouter()
    out = r.ingest({"event_id": "token-abc", "topic": "t", "source": "s", "observed_at": 1, "correlation_id": "k", "source_supported": True, "source_available": True})
    assert out["accepted"] is False


def test_m16_padded_correlation_rejected():
    r = CitedResearchRouter()
    out = r.ingest({"event_id": "e", "topic": "t", "source": "s", "observed_at": 1, "correlation_id": " k ", "source_supported": True, "source_available": True})
    assert out["accepted"] is False


def test_m16_padded_identity_rejected():
    r = CitedResearchRouter()
    out = r.ingest({"event_id": " e ", "topic": "t", "source": "s", "observed_at": 1, "correlation_id": "k", "source_supported": True, "source_available": True})
    assert out["accepted"] is False


def test_m16_padded_consumer_rejected():
    r = CitedResearchRouter()
    assert r.subscribe(" c ", ["t"])["accepted"] is False


def test_m16_padded_retrieve_rejected():
    r = CitedResearchRouter()
    assert r.retrieve(" c ") == []


def test_m16_credential_payload_dropped():
    r = CitedResearchRouter()
    r.subscribe("c", ["t"])
    r.ingest({"event_id": "e", "topic": "t", "source": "s", "observed_at": 1, "correlation_id": "k", "source_supported": True, "source_available": True, "payload": {"note": "token-abc"}})
    assert r.retrieve("c")[0]["payload"]["note"] is None


def test_m16_credential_payload_key_dropped():
    r = CitedResearchRouter()
    r.subscribe("c", ["t"])
    r.ingest({"event_id": "e", "topic": "t", "source": "s", "observed_at": 1, "correlation_id": "k", "source_supported": True, "source_available": True, "payload": {"api_key": "x"}})
    assert "api_key" not in r.retrieve("c")[0]["payload"]


def test_m16_credential_prefix_payload_dropped():
    r = CitedResearchRouter()
    r.subscribe("c", ["t"])
    r.ingest({"event_id": "e", "topic": "t", "source": "s", "observed_at": 1, "correlation_id": "k", "source_supported": True, "source_available": True, "payload": "sk_live_x"})
    assert r.retrieve("c")[0]["payload"] is None


def test_m16_non_ascii_consumer_rejected():
    r = CitedResearchRouter()
    out = r.subscribe("c1é", ["t"])
    assert out["accepted"] is False
    assert out["reason"] == "invalid_consumer"


def test_m16_non_ascii_topic_rejected():
    r = CitedResearchRouter()
    out = r.subscribe("c1", ["té"])
    assert out["accepted"] is False
    assert out["reason"] == "invalid_topics"


def test_m16_nonascii_event_id_rejected():
    r = CitedResearchRouter()
    out = r.ingest({"event_id": "ｅ1", "topic": "t", "source": "s", "observed_at": 1, "correlation_id": "c"})
    assert out["accepted"] is False


def test_m16_credential_variants_never_accepted():
    import json as _json
    for bad in ("sk.live_abc123", "sk%2Dlive_abc123", "ghp.abc123", "\u0301\u0302"):
        router = CitedResearchRouter()
        result = router.ingest({"event_id": bad, "topic": "t", "source": "s", "observed_at": 1000, "correlation_id": "c1", "source_supported": True, "source_available": True})
        assert result["accepted"] is False, bad
        assert bad not in _json.dumps(result), bad
