"""UTP-071: priority alerts and routine digest without replay duplicates."""

from datetime import datetime, timedelta, timezone

from intelx.upgrade.alert_digest import AlertDigestRouter

NOW = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)
MATERIAL = {"event_id": "m1", "title": "Material", "material": True,
            "link": "https://example.test/m1", "observed_at": NOW}
ROUTINE = [
    {"event_id": "r1", "title": "Routine 1",
     "link": "https://example.test/r1", "observed_at": NOW},
    {"event_id": "r2", "title": "Routine 2",
     "link": "https://example.test/r2", "observed_at": NOW},
]


def test_routing_replay_and_stale():
    router = AlertDigestRouter()
    assert router.process(MATERIAL, now=NOW)["action"] == "instant_alert"
    for item in ROUTINE:
        assert router.process(item, now=NOW)["action"] == "queued_for_digest"
    # Replay + stale: no additional sends, each skip has a reason.
    assert router.process(MATERIAL, now=NOW)["reason"] == "replay_duplicate"
    stale = {"event_id": "s1", "title": "Stale",
             "link": "https://example.test/s1",
             "observed_at": NOW - timedelta(days=3)}
    assert router.process(stale, now=NOW)["reason"] == "stale"
    assert len(router.alerts) == 1
    assert router.alerts[0]["link"] == MATERIAL["link"]
    digest = router.flush_digest(now=NOW + timedelta(hours=1))
    assert digest is not None
    assert [i["event_id"] for i in digest["items"]] == ["r1", "r2"]
    assert all(i["link"] and i["observed_at"] for i in digest["items"])
    assert len(router.digests) == 1
    assert router.flush_digest(now=NOW) is None


def test_missing_link_never_invented():
    router = AlertDigestRouter()
    result = router.process(
        {"event_id": "x1", "material": True, "observed_at": NOW}, now=NOW)
    assert result["reason"] == "missing_source_link"
    assert router.alerts == []
