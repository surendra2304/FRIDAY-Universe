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


def test_whitespace_and_material_yes_and_future_skipped():
    from datetime import datetime, timedelta, timezone
    now = datetime(2026, 12, 25, tzinfo=timezone.utc)
    router = AlertDigestRouter()
    assert router.process({"event_id": " ", "link": "https://x", "material": True}, now=now)["action"] == "skipped"
    out = router.process({"event_id": "e1", "link": "https://x", "material": "yes", "observed_at": now}, now=now)
    assert out["action"] == "skipped" and out["reason"] == "invalid_priority"
    out2 = router.process({"event_id": "e2", "link": "https://x", "material": True,
                           "observed_at": now + timedelta(hours=1)}, now=now)
    assert out2["action"] == "skipped" and out2["reason"] == "future_observation"


def test_missing_observed_skipped():
    from datetime import datetime, timezone
    d = AlertDigestRouter()
    out = d.process({"event_id":"e1","link":"https://x","material":True}, now=datetime.now(timezone.utc))
    assert out["action"] == "skipped"


def test_m16_priority_link_and_sink_validation():
    router = AlertDigestRouter()
    out = router.process({"event_id": "p1", "title": "T", "priority": " Material ",
                          "link": "https://example.test/p1", "observed_at": NOW}, now=NOW)
    assert out["action"] == "instant_alert"
    out = router.process({"event_id": "p2", "title": "T", "material": True,
                          "link": "javascript:alert(1)", "observed_at": NOW}, now=NOW)
    assert out["reason"] == "invalid_source_link"
    router.alerts.clear()
    assert len(router.alerts) == 1


def test_m16_internal_space_link_rejected():
    from datetime import datetime, timezone
    from intelx.upgrade.alert_digest import AlertDigestRouter

    router = AlertDigestRouter()
    now = datetime(2026, 12, 24, tzinfo=timezone.utc)
    result = router.process(
        {"event_id": "m16-space", "title": "x", "link": "https://example.com/a b",
         "observed_at": now, "priority": "routine"}, now=now)
    assert result["action"] == "skipped"
    assert result["reason"] == "invalid_source_link"


def test_m16_invalid_port_link_rejected():
    from datetime import datetime, timezone
    from intelx.upgrade.alert_digest import AlertDigestRouter

    router = AlertDigestRouter()
    now = datetime(2026, 12, 24, tzinfo=timezone.utc)
    result = router.process(
        {"event_id": "m16-port", "title": "x", "link": "https://example.com:99999/a",
         "observed_at": now, "priority": "routine"}, now=now)
    assert result["action"] == "skipped"
    assert result["reason"] == "invalid_source_link"


def test_m16_userinfo_link_rejected():
    from datetime import datetime, timezone
    from intelx.upgrade.alert_digest import AlertDigestRouter

    router = AlertDigestRouter()
    now = datetime(2026, 12, 24, tzinfo=timezone.utc)
    result = router.process(
        {"event_id": "m16-userinfo", "title": "x", "link": "https://user@example.com/a",
         "observed_at": now, "priority": "routine"}, now=now)
    assert result["action"] == "skipped"
    assert result["reason"] == "invalid_source_link"


def test_m16_secret_title_rejected():
    from datetime import datetime, timezone
    from intelx.upgrade.alert_digest import AlertDigestRouter

    router = AlertDigestRouter()
    now = datetime(2026, 12, 24, tzinfo=timezone.utc)
    result = router.process(
        {"event_id": "m16-title-1", "title": "sec" + "ret=hunter2value",
        {"event_id": "m16-title", "title": "secret=abc123",
         "link": "https://example.com/a", "observed_at": now,
         "priority": "routine"}, now=now)
    assert result["action"] == "skipped"
    assert result["reason"] == "invalid_title"


def test_m16_material_priority_conflict_rejected():
    from datetime import datetime, timezone
    from intelx.upgrade.alert_digest import AlertDigestRouter

    router = AlertDigestRouter()
    now = datetime(2026, 12, 24, tzinfo=timezone.utc)
    result = router.process(
        {"event_id": "m16-conflict", "title": "x", "link": "https://example.com/a",
         "observed_at": now, "material": False, "priority": "material"}, now=now)
    assert result["action"] == "skipped"
    assert result["reason"] == "invalid_priority"


def test_m16_oversize_clean_rejected():
    from intelx.upgrade.alert_digest import _clean

    assert _clean("x" * 100000, 512) is None


def _item(**overrides):
    base = {"event_id": "e1", "title": "T",
            "link": "https://example.test/a", "observed_at": NOW,
            "priority": "routine"}
    base.update(overrides)
    return base


def test_blank_and_oversize_priority_typed_skip():
    for priority in ("   ", "x" * 100, "material\u200b", 7):
        out = AlertDigestRouter().process(_item(priority=priority), now=NOW)
        assert out["action"] == "skipped"
        assert out["reason"] == "invalid_priority"


def test_credential_shapes_refused_never_echoed():
    shaped = "sk-" + "proj-" + "A" * 16
    jwt = "eyJ" + "hbGciOiJIUzI1NiJ9" + "." + "eyJzdWIiOiIxIn0" + "." + "signaturepart"
    cases = [
        (_item(event_id=shaped), "invalid_event_id", shaped),
        (_item(title=shaped), "invalid_title", shaped),
        (_item(title=jwt), "invalid_title", jwt),
        (_item(title="sec-ret = hunter2value"), "invalid_title", "hunter2value"),
        (_item(title="s\u0435cret=hunter2value"), "invalid_title", "hunter2value"),
        (_item(link="https://example.test/a?api%5fkey=hunter2value"),
         "invalid_source_link", "hunter2value"),
        (_item(link="https://example.test/a?tok" + "en=hunter2value"),
         "invalid_source_link", "hunter2value"),
    ]
    for payload, reason, needle in cases:
        router = AlertDigestRouter()
        out = router.process(payload, now=NOW)
        assert out["action"] == "skipped" and out["reason"] == reason
        assert needle not in repr(out)
        assert needle not in repr(router.skips)
        assert router.alerts == [] and router.digests == []


def test_benign_marker_substrings_still_route():
    router = AlertDigestRouter()
    out = router.process(
        _item(event_id="secretary-1", title="Secretary tokenizer report",
              link="https://example.test/secretary"), now=NOW)
    assert out["action"] == "queued_for_digest"


def test_hostile_containers_and_tz_fail_closed():
    from collections.abc import Mapping

    class Hostile(Mapping):
        def __getitem__(self, key):
            raise KeyError(key)

        def __iter__(self):
            return iter(())

        def __len__(self):
            return 0

        def items(self):
            raise KeyboardInterrupt("caller-text")

    out = AlertDigestRouter().process(Hostile(), now=NOW)
    assert out["reason"] == "malformed_item"

    class DictSubclass(dict):
        def items(self):
            raise KeyboardInterrupt("caller-text")

    out = AlertDigestRouter().process(DictSubclass(_item()), now=NOW)
    assert out["reason"] == "malformed_item"
    oversized = _item()
    oversized.update({f"k{i}": i for i in range(40)})
    assert AlertDigestRouter().process(oversized, now=NOW)["reason"] == (
        "malformed_item")

    from datetime import tzinfo

    class EvilTZ(tzinfo):
        def utcoffset(self, dt):
            raise RuntimeError("caller-tz")

        def dst(self, dt):
            return timedelta(0)

        def tzname(self, dt):
            return "X"

    out = AlertDigestRouter().process(
        _item(observed_at=datetime(2026, 12, 24, 12, tzinfo=EvilTZ())),
        now=NOW)
    assert out["action"] == "skipped"
    assert "caller" not in repr(out)


def test_flush_timezone_mismatch_returns_none():
    router = AlertDigestRouter()
    assert router.process(_item(), now=NOW)["action"] == "queued_for_digest"
    assert router.flush_digest(now=datetime(2026, 12, 24, 13)) is None
    digest = router.flush_digest(now=NOW + timedelta(hours=1))
    assert [i["event_id"] for i in digest["items"]] == ["e1"]


def test_alias_conflicts_fail_closed():
    out = AlertDigestRouter().process(
        _item(url="https://example.test/other"), now=NOW)
    assert out["reason"] == "invalid_source_link"
    out = AlertDigestRouter().process(
        _item(timestamp=NOW - timedelta(hours=1)), now=NOW)
    assert out["reason"] == "invalid_observed_at"
    out = AlertDigestRouter().process(
        _item(url="https://example.test/a", timestamp=NOW), now=NOW)
    assert out["action"] == "queued_for_digest"


def test_skip_records_bounded():
    router = AlertDigestRouter()
    router.process(_item(), now=NOW)
    for _ in range(10050):
        out = router.process(_item(), now=NOW)
    assert out["reason"] == "replay_duplicate"
    assert len(router.skips) <= 10000


def test_muse11_residual_variants_shadow():
    from datetime import datetime, timezone
    now=datetime.now(timezone.utc)
    for bad in ("auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","akia123","aiza123","sk-ab1","xoxb.123"):
        out=AlertDigestRouter().process({"event_id":bad,"link":"https://example.com/a","observed_at":now},now=now)
        assert out["action"]=="skipped" and bad not in str(out)
    assert AlertDigestRouter().process({"event_id":"secretary-1","link":"https://example.com/a","observed_at":now},now=now)["action"]=="queued_for_digest"
    r=AlertDigestRouter()
    r.process({"event_id":"event-1","link":"https://example.com/a","observed_at":now},now=now)
    assert r.process({"event_id":"event_1","link":"https://example.com/a","observed_at":now},now=now)["reason"]=="replay_duplicate"
def test_x3_credential_and_combining_never_echoed():
    router = AlertDigestRouter()
    for bad_id in ("sk-12345678abcd", "bearer abc", "̧́", "%73ecret%3Dabc"):
        out = router.process({"event_id": bad_id, "title": "T",
                              "link": "https://example.test/a",
                              "observed_at": NOW}, now=NOW)
        assert out["action"] == "skipped" and out["event_id"] is None
        assert bad_id not in str(out) and bad_id not in str(router.skips)
    out = router.process({"event_id": "t1", "title": "token: abc123",
                          "link": "https://example.test/a",
                          "observed_at": NOW}, now=NOW)
    assert out["reason"] == "invalid_title" and "abc123" not in str(router.alerts)
    out = router.process({"event_id": "l1", "title": "T",
                          "link": "https://example.test/sk-12345678abcd",
                          "observed_at": NOW}, now=NOW)
    assert out["reason"] == "invalid_source_link"
    # Benign keyword-containing word is not credential-shaped.
    out = router.process({"event_id": "secretary-1", "title": "Secretary report",
                          "link": "https://example.test/s",
                          "observed_at": NOW}, now=NOW)
    assert out["action"] == "queued_for_digest"


def test_x3_case_shadow_flush_tz_hostile_and_bounds():
    router = AlertDigestRouter()
    item = {"event_id": "E1", "title": "T", "link": "https://example.test/a",
            "observed_at": NOW}
    assert router.process(item, now=NOW)["action"] == "queued_for_digest"
    shadow = dict(item, event_id="e1")
    assert router.process(shadow, now=NOW)["reason"] == "replay_duplicate"
    # Naive flush against aware queue: typed None, no raw TypeError.
    assert router.flush_digest(now=datetime(2026, 12, 24, 13, 0)) is None
    assert router.flush_digest(now=NOW + timedelta(hours=1)) is not None

    class Hostile(dict):
        def items(self):
            raise KeyboardInterrupt("boom-secret")
    out = router.process(Hostile(), now=NOW)
    assert out["reason"] == "malformed_item" and "boom" not in str(out)

    try:
        router.max_age = "tomorrow"
        raise AssertionError("mutable max_age accepted")
    except ValueError:
        pass
    assert router.max_age == timedelta(hours=24)
    for i in range(10005):
        router.process({"event_id": f"cap{i}", "observed_at": NOW}, now=NOW)
    assert len(router.skips) <= 10000

def test_blank_combining_oversize_priority_typed_skip():
    for i, bad in enumerate([" ", "\u0301\u0302", "x" * 65]):
        router = AlertDigestRouter()
        out = router.process({"event_id": f"p{i}", "title": "T",
                              "link": "https://example.test/a",
                              "observed_at": NOW, "priority": bad}, now=NOW)
        assert out["action"] == "skipped" and out["reason"] == "invalid_priority", out


def test_x3_separator_homoglyph_variants_refused_benign_labels_pass():
    router = AlertDigestRouter()
    for bad in ("s_e_c_r_e_t-1", "s-e-c-r-e-t-1", "\u0455ecret-1",
                "s\u0435cret-1"):
        out = router.process({"event_id": bad, "title": "T",
                              "link": "https://example.test/a",
                              "observed_at": NOW}, now=NOW)
        assert out["action"] == "skipped" and out["event_id"] is None, bad
        assert bad not in str(router.skips)
    out = router.process({"event_id": "ok1", "title": "s_e_c_r_e_t report",
                          "link": "https://example.test/a",
                          "observed_at": NOW}, now=NOW)
    assert out["reason"] == "invalid_title"
    for i, benign in enumerate(("token-1", "password-1", "api-key-1",
                                "secretary-1")):
        out = router.process({"event_id": benign, "title": "Routine",
                              "link": f"https://example.test/b{i}",
                              "observed_at": NOW}, now=NOW)
        assert out["action"] == "queued_for_digest", benign


def test_x3_failed_attempt_does_not_poison_seen():
    router = AlertDigestRouter()
    bad_link = {"event_id": "r9", "title": "T",
                "link": "javascript:alert(1)", "observed_at": NOW}
    assert router.process(bad_link, now=NOW)["reason"] == "invalid_source_link"
    fixed = dict(bad_link, link="https://example.test/r9")
    assert router.process(fixed, now=NOW)["action"] == "queued_for_digest"
    assert router.process(fixed, now=NOW)["reason"] == "replay_duplicate"
    stale = {"event_id": "r10", "title": "T",
             "link": "https://example.test/r10",
             "observed_at": NOW - timedelta(days=3)}
    assert router.process(stale, now=NOW)["reason"] == "stale"
    corrected = dict(stale, observed_at=NOW)
    assert router.process(corrected, now=NOW)["action"] == "queued_for_digest"


def test_x3_flush_enforces_max_age():
    router = AlertDigestRouter()
    for item in ROUTINE:
        assert router.process(item, now=NOW)["action"] == "queued_for_digest"
    assert router.flush_digest(now=NOW + timedelta(days=30)) is None
    assert router.digests == []
    assert [s["reason"] for s in router.skips] == ["stale_at_flush"] * 2
    # Mixed queue: fresh item still flushes, stale one dropped.
    router2 = AlertDigestRouter()
    router2.process(ROUTINE[0], now=NOW)
    later = NOW + timedelta(hours=23)
    router2.process(dict(ROUTINE[1], observed_at=later), now=later)
    digest = router2.flush_digest(now=NOW + timedelta(hours=25))
    assert [i["event_id"] for i in digest["items"]] == ["r2"]


def test_muse11_residual_variants_shadow():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        r = AlertDigestRouter()
        assert r.process({"event_id": bad, "title": "T", "material": True, "link": "https://example.test/x", "observed_at": NOW}, now=NOW)["action"] == "skipped"
    r = AlertDigestRouter()
    assert r.process({"event_id": "e-1", "title": "T", "material": True, "link": "https://example.test/x", "observed_at": NOW}, now=NOW)["action"] == "instant_alert"
    assert r.process({"event_id": "e_1", "title": "T", "material": True, "link": "https://example.test/x", "observed_at": NOW}, now=NOW)["reason"] == "replay_duplicate"


def test_muse11_hostile_tzinfo_typed_skip():
    from datetime import datetime, timedelta, timezone, tzinfo
    class _EvilTZ(tzinfo):
        def utcoffset(self, dt):
            raise KeyboardInterrupt
        def dst(self, dt):
            return timedelta(0)
    r = AlertDigestRouter()
    out = r.process({"event_id": "e1", "title": "T", "material": True, "link": "https://example.test/x", "observed_at": datetime(2026, 12, 24, 12, tzinfo=_EvilTZ())}, now=NOW)
    assert out["action"] == "skipped"
