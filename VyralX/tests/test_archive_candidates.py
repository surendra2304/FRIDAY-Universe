from unittest.mock import Mock

from app.services.youtube_api_discovery import popular_archive_candidates


def test_only_unused_matched_footage_from_source_channel():
    service = Mock()
    service.search.return_value.list.return_value.execute.return_value = {
        "items": [{"id": {"videoId": k}} for k in "abcdefg"]
    }
    service.videos.return_value.list.return_value.execute.return_value = {
        "items": [
            {
                "id": k,
                "snippet": {"channelId": "other" if k == "c" else "source"},
                "statistics": {"viewCount": str(i)},
                "contentDetails": {"duration": "PT2S" if k == "g" else "PT3M"},
            }
            for i, k in enumerate("abcdefg", 1)
        ]
    }
    matches = {k: "asset-" + k for k in "abcdeg"}
    hits = popular_archive_candidates(service, "source", matches, {"e"})
    assert [h["archive_id"] for h in hits] == ["asset-d", "asset-b", "asset-a"]
    assert service.search.return_value.list.call_args.kwargs["order"] == "viewCount"
    assert popular_archive_candidates(service, "source", {}, set()) == []


def test_chart_rejects_old_hits_and_prioritizes_velocity():
    from datetime import datetime, timezone
    from app.services.youtube_api_discovery import chart_opportunities

    service = Mock()
    service.videos.return_value.list.return_value.execute.return_value = {"items": [
        {"id": k, "snippet": {"publishedAt": f"2026-12-{day}T00:00:00Z"},
         "statistics": {"viewCount": views}}
        for k, day, views in [("old", 10, 900000), ("fast", 17, 800), ("slow", 16, 900)]
    ]}
    hits = chart_opportunities(service, "IN", set(), now=datetime(2026, 12, 18, tzinfo=timezone.utc))
    assert [h["video_id"] for h in hits] == ["fast", "slow"]
    assert all(h["rights_review_required"] for h in hits)


def test_active_word_follows_speech(tmp_path):
    from app.services.captions import write_ass

    doc = write_ass([dict(start_seconds=0, end_seconds=2, text="Watch this",
                          words=[dict(word="Watch", start=0), dict(word="this", start=1.25)])],
                    tmp_path / "test.ass", style="CapCutViral").read_text()
    assert doc.count("Dialogue:") == 2
    assert doc.count("0:00:01.25") == 2
    assert "52F1BD&}this" in doc


def test_excerpt_retains_measured_word_offsets(tmp_path):
    from app.services import viral_framing as framing, viral_remix as remix

    source = remix._cues_from_words([
        dict(text="Watch", start=12.1, end=12.5),
        dict(text="this", start=12.7, end=13.0),
    ])
    cues = framing.framed_cues(source, excerpt_start=12, excerpt_seconds=3,
                               hook="", hook_seconds=0, payoff="", payoff_seconds=0)
    doc = remix._write_ass(cues, tmp_path / "cut.ass").read_text()
    assert doc.count("Dialogue:") == 1
    assert r"\t(600,630," in doc
    assert source[0]["words"][1]["start"] == 12.7


def test_source_word_times_survive_to_final_ass(tmp_path):
    from types import SimpleNamespace as Obj
    from app.services import source_analysis, viral_framing, viral_remix

    segment = Obj(text="Wait for it now", start=8, end=11, words=[
        Obj(word=" " + word, start=a, end=b)
        for word, a, b in [("Wait", 8, 8.4), ("for", 9, 9.2),
                           ("it", 9.2, 9.5), ("now", 10, 11)]
    ])
    source = source_analysis.cues_from_segments([segment])
    cues = viral_framing.framed_cues(source, excerpt_start=7, excerpt_seconds=5,
                                     hook="", hook_seconds=0, payoff="", payoff_seconds=0)
    doc = viral_remix._write_ass(cues, tmp_path / "final.ass").read_text()
    assert r"\t(1000,1030," in doc
    assert doc.count("Dialogue:") == 2
    segment.words[1].start = 8.1
    assert "words" not in source_analysis.cues_from_segments([segment])[0]


def test_recent_chart_hit_beats_old_hit_at_audition_without_displacing_reddit():
    from datetime import datetime, timezone
    from dataclasses import replace
    from app.services.viral_discovery import candidates_from_api, rank_for_audition
    from app.services.viral_trending import _candidate_from_chart_item

    now = datetime(2026, 12, 18, tzinfo=timezone.utc)
    old, fast = candidates_from_api([
        dict(video_id="old", score=100, view_count=90000000, published_at="2022-01-01T00:00:00Z"),
        dict(video_id="fast", score=1, view_count=900000, published_at="2026-12-17T23:00:00Z"),
    ])
    chart = _candidate_from_chart_item({
        "id": "chart", "statistics": {"viewCount": 2000000},
        "snippet": {"publishedAt": "2026-12-17T00:00:00Z"},
        "contentDetails": {"duration": "PT22S"},
    }, "VIRAL")
    reddit = replace(old, video_id="reddit", source_platform="reddit", score=50)
    pool = [old, fast, replace(chart, score=2), reddit]
    assert [v.video_id for v in rank_for_audition(pool, now=now)] == [
        "fast", "reddit", "chart", "old",
    ]


def test_discovery_compares_observed_growth_after_restart():
    import json
    from datetime import datetime, timedelta, timezone
    from dataclasses import replace
    from app.services.viral_discovery import candidates_from_api, rank_for_audition

    now = datetime(2026, 12, 18, tzinfo=timezone.utc)
    stalled, growing = candidates_from_api([
        dict(video_id="stalled", score=100, view_count=900000, published_at="2026-12-17T23:00:00Z"),
        dict(video_id="growing", score=1, view_count=100000, published_at="2026-12-17T23:00:00Z"),
    ])
    other = replace(stalled, video_id="other", source_platform="reddit", score=50)
    state = {}
    pool = [stalled, other, growing]
    assert rank_for_audition(pool, now=now, state=state) == pool
    state = json.loads(json.dumps(state))
    rank_for_audition(pool, now=now+timedelta(minutes=10), state=state)
    rising = replace(growing, view_count=120000)
    later = now + timedelta(minutes=20)
    assert rank_for_audition([stalled, other, rising], now=later, state=state) == [rising, other, stalled]
    assert state["observed_views_per_hour"] == {"stalled": 0, "growing": 60000}
    assert "other" not in state["youtube_observations"]
    rank_for_audition(pool, now=later+timedelta(hours=1), state=state)
    assert "growing" not in state["observed_views_per_hour"]
    rank_for_audition(pool, now=later+timedelta(days=2), state=state)
    assert not state["observed_views_per_hour"]


def test_growth_samples_bounded_and_tolerate_malformed_history():
    from datetime import datetime, timedelta, timezone
    from app.services.viral_discovery import candidates_from_api, rank_for_audition

    now = datetime(2026, 12, 18, tzinfo=timezone.utc)
    state = {"youtube_observations": {"bad": None, "future": {"at": now.timestamp()+1, "views": 42}}}
    pool = candidates_from_api([
        dict(video_id=str(i), score=100, view_count=70000, published_at="2026-12-17T23:00:00Z")
        for i in range(1000)
    ])
    rank_for_audition(pool, now=now, state=state)
    assert len(state["youtube_observations"]) == 512
    rank_for_audition([], now=now+timedelta(days=2), state=state)
    assert state["youtube_observations"] == {}


def test_regional_topics_never_sum_global_counts_or_grant_rights():
    from datetime import datetime, timezone
    from app.services.youtube_api_discovery import regional_chart_topics

    service = Mock()
    row = {"id": "one", "snippet": {"title": "Topic", "publishedAt": "2026-12-19T00:00:00Z"},
           "status": {"license": "creativeCommon"}, "statistics": {"viewCount": "1200"}}
    service.videos.return_value.list.return_value.execute.side_effect = [
        {"items": [None, dict(row, id=[]), dict(row, statistics=True), row,
                   dict(row, id="used"), dict(row, id="bad", statistics={"viewCount": True})]},
        {"items": [dict(row, statistics={"viewCount": "1000"})]},
    ]
    hits = regional_chart_topics(service, ["US", "IN", "IN"], {"used"},
                                 now=datetime(2026, 12, 19, 2, tzinfo=timezone.utc))
    assert hits == [{"video_id": "one", "title": "Topic", "regions": ["IN", "US"],
                     "average_views_per_hour": 600, "rights_review_required": True}]
    assert service.videos.call_count == 2


def test_chart_distinguishes_observed_growth_from_initial_averages():
    import json
    from datetime import datetime, timedelta, timezone
    from app.services.youtube_api_discovery import regional_chart_topics

    start = datetime(2026, 12, 19, 2, tzinfo=timezone.utc)
    service = Mock()

    def hit(key, views):
        return {"id": key, "snippet": {"title": key, "publishedAt": "2026-12-19T00:00:00Z"},
                "statistics": {"viewCount": views}}

    def sample(state, minutes, *rows):
        service.videos.return_value.list.return_value.execute.side_effect = [
            {"items": list(rows)}, {"items": [hit("rising", 90)]},
        ]
        return regional_chart_topics(service, ["US", "IN"], set(),
                                     now=start+timedelta(minutes=minutes), state=state)

    state = {}
    first = sample(state, 0, hit("flat", 10000), hit("rising", 100))
    assert first[0]["observed_views_per_hour"] is None
    state = json.loads(json.dumps(state))
    sample(state, 5, hit("flat", 10000), hit("rising", 150))
    hits = sample(state, 30, hit("flat", 10000), hit("rising", 300), hit("fresh", 50))
    assert [h["video_id"] for h in hits] == ["rising", "fresh", "flat"]
    assert [h["observed_views_per_hour"] for h in hits] == [400, None, 0]
    assert hits[0]["average_views_per_hour"] == 120
    assert all(h["rights_review_required"] for h in hits)
    for minutes, views in [(60, 100), (1600, 200)]:
        assert sample(state, minutes, hit("rising", views))[0]["observed_views_per_hour"] is None


def test_chart_history_cli_survives_restart_and_failed_sample(tmp_path):
    import pytest
    from datetime import datetime, timedelta, timezone
    from scripts.chart_topics import collect

    service = Mock()
    call = service.videos.return_value.list.return_value.execute
    start = datetime(2026, 12, 19, 2, tzinfo=timezone.utc)
    row = {"id": "v", "snippet": {"title": "Title", "publishedAt": start.isoformat()},
           "statistics": {"viewCount": "500"}}
    call.return_value = {"items": [row]}
    assert collect(service, ["US"], set(), tmp_path, now=start)[0]["observed_views_per_hour"] is None
    history = tmp_path / "chart-observations.json"
    before = history.read_bytes()
    call.side_effect = TimeoutError
    with pytest.raises(TimeoutError):
        collect(service, ["US"], set(), tmp_path, now=start+timedelta(hours=1))
    assert history.read_bytes() == before
    call.side_effect = None
    row["statistics"]["viewCount"] = "600"
    assert collect(service, ["US"], set(), tmp_path, now=start+timedelta(hours=2))[0]["observed_views_per_hour"] == 50
    history.write_text("[]")
    with pytest.raises(ValueError):
        collect(service, ["IN"], set(), tmp_path, now=start)
    assert history.read_text() == "[]"
