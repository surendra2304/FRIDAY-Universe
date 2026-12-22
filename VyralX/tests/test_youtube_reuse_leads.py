from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from app.services import youtube_api_discovery as discovery


def _video(vid, *, age_days=3, duration="PT29S", views=150000,
           likes=4200, title="Funny cat surprise", channel="Creator"):
    return {
        "id": vid,
        "snippet": {
            "title": title, "channelTitle": channel, "channelId": "UCcreator",
            "publishedAt": (datetime.now(timezone.utc) - timedelta(days=age_days)).isoformat(),
        },
        "statistics": {"viewCount": str(views), "likeCount": str(likes), "commentCount": "101"},
        "contentDetails": {"duration": duration},
    }


class FakeYouTube:
    def __init__(self, items, *, fail=False):
        self.items = items
        self.calls = []
        self.fail = fail

    def _endpoint(self, name):
        def invoke(**kwargs):
            self.calls.append((name, kwargs))
            def execute():
                if self.fail:
                    raise RuntimeError("quota exceeded")
                if name == "search":
                    return {"items": [{"id": {"videoId": row["id"]}} for row in self.items]}
                if name == "videos":
                    requested = set(kwargs["id"].split(","))
                    return {"items": [row for row in self.items if row["id"] in requested]}
                return {"items": [{"snippet": {"resourceId": {"videoId": row["id"]}}}
                                  for row in self.items]}
            return SimpleNamespace(execute=execute)
        return SimpleNamespace(list=invoke)

    def search(self):
        return self._endpoint("search")

    def videos(self):
        return self._endpoint("videos")

    def playlistItems(self):
        return self._endpoint("playlistItems")


def _setup(monkeypatch, api, policy="reuse_licensed"):
    import app.config
    from app.services import youtube
    monkeypatch.setattr(app.config, "get_settings",
                        lambda: SimpleNamespace(viral_source_policy=policy))
    monkeypatch.setattr(youtube, "youtube_service", lambda: api)


def test_strict_producer_remains_closed_without_verified_file(monkeypatch):
    api = FakeYouTube([_video("abcdefghijk")])
    _setup(monkeypatch, api)
    assert discovery.discover_via_api(exclude_published=False, use_search=True) == []
    assert api.calls == []


def test_discovery_only_uses_cc_filter_and_safe_lead_shape(monkeypatch):
    api = FakeYouTube([_video("abcdefghijk", age_days=4, views=500000),
                       _video("bcdefghijkl", age_days=1, views=200000)])
    _setup(monkeypatch, api)
    rows = discovery.discover_via_api(discovery_only=True, min_views=100000,
                                     exclude_published=False)
    assert [r["youtube_video_id"] for r in rows] == ["bcdefghijkl", "abcdefghijk"]
    assert all(not r["rights_verified"] and not r["renderable"] and
               r["media_url"] is None and "video_id" not in r and
               "license" not in r and "velocity" not in r for r in rows)
    assert all(r["average_views_per_day"] > 0 for r in rows)
    calls = [params for name, params in api.calls if name == "search"]
    assert len(calls) == 3
    assert all(params["videoLicense"] == "creativeCommon" and
               params["videoDuration"] == "short" for params in calls)
    cutoff = datetime.fromisoformat(calls[0]["publishedAfter"].replace("Z", "+00:00"))
    assert 29.99 < (datetime.now(timezone.utc) - cutoff).total_seconds() / 86400 < 30.01


def test_reject_stale_short_long_low_views_duplicate_future_and_compilation(monkeypatch):
    good = _video("abcdefghijk")
    items = [
        good, good,
        _video("bcdefghijkl", age_days=31),
        _video("cdefghijklm", age_days=-1),
        _video("defghijklmn", duration="PT14S"),
        _video("efghijklmno", duration="PT61S"),
        _video("fghijklmnop", views=99999),
        _video("ghijklmnopq", title="Compilation of funny clips"),
        _video("hijklmnopqr", channel=""),
        _video("ijklmnopqrs"),
        _video("bad", views=9000000),
    ]
    api = FakeYouTube(items)
    _setup(monkeypatch, api)
    rows = discovery.discover_via_api(discovery_only=True, min_views=100000,
                                     exclude_ids={"ijklmnopqrs"}, exclude_published=False)
    assert [r["youtube_video_id"] for r in rows] == ["abcdefghijk"]


def test_quota_failure_returns_no_leads(monkeypatch):
    api = FakeYouTube([], fail=True)
    _setup(monkeypatch, api)
    assert discovery.discover_via_api(discovery_only=True, exclude_published=False) == []


def test_existing_non_strict_discovery_uses_normal_candidate_shape(monkeypatch):
    api = FakeYouTube([_video("abcdefghijk")])
    _setup(monkeypatch, api, "transformative")
    rows = discovery.discover_via_api(seeds=["UC" + "a" * 22],
                                     min_views=100000, exclude_published=False)
    assert [r["video_id"] for r in rows] == ["abcdefghijk"]
    assert "youtube_video_id" not in rows[0]
    assert not [call for call in api.calls if call[0] == "search"]
