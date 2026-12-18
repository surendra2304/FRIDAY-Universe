"""Tests for VyralX Audience & Reach Reinforcement Learning Engine."""
from pathlib import Path
from app.services.audience_reach_learner import (
    AudienceReachLearner,
    calculate_optimal_post_time,
    find_cohort_for_topic
)


def test_find_cohort_for_topic():
    cohort_id, info = find_cohort_for_topic("extreme wealth and cash")
    assert cohort_id == "finance_and_wealth"
    assert "Finance" in info["name"]

    cohort_id, info = find_cohort_for_topic("satisfying molten metal")
    assert cohort_id == "satisfying_precision"

    cohort_id, info = find_cohort_for_topic("police interrogation drama")
    assert cohort_id == "psychology_and_tension"


def test_calculate_optimal_post_time():
    res = calculate_optimal_post_time("day trading profit surge")
    assert res["cohort_id"] == "finance_and_wealth"
    assert "optimal_post_time_utc" in res
    assert "optimal_post_time_ist" in res
    assert "optimal_post_time_est" in res
    assert "IST" in res["optimal_post_time_ist"]
    assert len(res["optimal_post_time_utc"]) == 20  # ISO format YYYY-MM-DDTHH:MM:SSZ


def test_audience_reach_learner_weights(tmp_path: Path):
    state_file = tmp_path / "learning_state.json"
    learner = AudienceReachLearner(state_file=state_file)

    catalog = [
        {"id": "1", "title": "Trading Crash", "topic": "stock market crash and trading"},
        {"id": "2", "title": "Laser Cutting", "topic": "satisfying precision cnc"},
    ]

    # Candidate selection on fresh state
    cand, weight = learner.select_weighted_candidate(catalog, set())
    assert cand is not None
    assert weight >= 1.0

    # Simulate processed candidate
    cand_filtered, _ = learner.select_weighted_candidate(catalog, {"mixkit_1"})
    assert cand_filtered is not None
    assert cand_filtered["id"] == "2"

    # Test draft record
    learner.record_draft_created("test_vid_123", "stock market crash and trading", {"target": "mock"})
    assert learner.state["total_drafts_created"] == 1
    assert len(learner.state["history"]) == 1

    # Reload from disk
    reloaded = AudienceReachLearner(state_file=state_file)
    assert reloaded.state["total_drafts_created"] == 1


def test_public_totals_are_stable_across_polls_and_partial_reads(tmp_path, monkeypatch):
    from app.services import audience_reach_learner as module

    learner = module.AudienceReachLearner(tmp_path / "state.json")
    manifest = [{"yt_id": key, "topic": "music"} for key in ("first01", "second2", "draft03")]
    def row(key, views, likes, privacy="public"):
        return dict(yt_id=key, views=views, likes=likes, comments=0, privacy=privacy,
                    engagement_rate=100 * likes / views)

    rows = [row("first01", 100, 10), row("second2", 900, 10),
            row("draft03", 99999, 99, "private"), row("unknown", 5000, 50)]
    monkeypatch.setattr(module, "fetch_live_youtube_telemetry", lambda ids: rows)
    learner.refresh_and_learn(manifest)
    expected = learner.state["topic_performance"]["music"].copy()
    assert expected["impressions_views"] == 1000
    assert expected["avg_engagement_rate"] == 2
    assert expected["drafts_count"] == 2
    assert list(learner.state["topic_performance"]) == ["music"]
    rows[:] = [rows[1], rows[0], rows[0]]
    learner.refresh_and_learn(manifest)
    assert learner.state["topic_performance"]["music"] == expected
    learner = module.AudienceReachLearner(tmp_path / "state.json")
    rows[:] = [row("second2", 800, 8)]
    learner.refresh_and_learn(manifest)
    assert learner.state["topic_performance"]["music"]["impressions_views"] == 900
    rows[:] = [row("first01", 100, 10, "unlisted")]
    learner.refresh_and_learn(manifest)
    assert learner.state["topic_performance"]["music"]["impressions_views"] == 800
    assert learner.get_summary()["coverage"] == {
        "requested": 3, "fresh_public": 0, "cached_public": 1,
        "unavailable_or_nonpublic": 2, "fresh_public_views": 0,
    }
    rows[:] = [row("second2", 900, 4)]
    summary = learner.refresh_and_learn(manifest)
    assert summary["coverage"]["fresh_public_views"] == 900
    assert summary["coverage"]["cached_public"] == 0


def test_partial_statistics_do_not_become_zero_views(monkeypatch):
    from unittest.mock import MagicMock
    from app.services import youtube, youtube_analytics as analytics
    from app.services.audience_reach_learner import fetch_live_youtube_telemetry

    items = [
        {"id": "partial", "status": {"privacyStatus": "public"}, "statistics": {"likeCount": "2"}},
        {"id": "hidden", "status": {"privacyStatus": "private"}},
        {"id": "actual", "status": {"privacyStatus": "public"},
         "statistics": {"viewCount": "0", "likeCount": "0", "commentCount": "0"}},
    ]
    ids = [i["id"] for i in items]
    oauth = MagicMock()
    oauth.videos.return_value.list.return_value.execute.return_value = {"items": items}
    monkeypatch.setattr(youtube, "youtube_service", lambda: oauth)
    http = MagicMock()
    http.return_value.__enter__.return_value.get.return_value.json.return_value = {"items": items}
    monkeypatch.setattr(analytics.httpx, "Client", http)
    monkeypatch.setattr(analytics, "get_settings", lambda: MagicMock(youtube_data_api_key="test"))
    for available in (True, False):
        if not available:
            monkeypatch.setattr(youtube, "youtube_service", MagicMock(side_effect=RuntimeError))
        rows = fetch_live_youtube_telemetry(ids)
        assert [(r["yt_id"], r["privacy"], r.get("views")) for r in rows] == [
            ("hidden", "private", None), ("actual", "public", 0)]
    assert [m["youtube_video_id"] for m in analytics.fetch_video_metrics(ids)] == ["actual"]


def test_interrupted_save_preserves_last_complete_learning_state(tmp_path, monkeypatch):
    import os
    import pytest

    path = tmp_path / "metrics.json"
    learner = AudienceReachLearner(path)
    learner.record_draft_created("first", "space", {})
    before = path.read_bytes()

    def disk_full(fd):
        raise OSError("simulated full disk")

    with monkeypatch.context() as patch:
        patch.setattr(os, "fsync", disk_full)
        with pytest.raises(OSError, match="full disk"):
            learner.record_draft_created("second", "science", {})
    assert learner.state["total_drafts_created"] == 1
    assert path.read_bytes() == before
    assert list(tmp_path.iterdir()) == [path]
    resumed = AudienceReachLearner(path)
    assert resumed.state["total_drafts_created"] == 1
    resumed.record_draft_created("second", "science", {})
    assert AudienceReachLearner(path).state["total_drafts_created"] == 2


def test_legacy_nonfinite_schedule_does_not_block_next_draft(tmp_path):
    import json
    import math

    path = tmp_path / "learning_state.json"
    # The previous writer used Python's default JSON encoder, which writes NaN.
    legacy = {
        "total_drafts_created": 1,
        "history": [
            {
                "video_id": "previous",
                "topic": "science",
                "target_schedule": {"optional_score": float("nan")},
            }
        ],
    }
    path.write_text(json.dumps(legacy, indent=2), encoding="utf-8")

    learner = AudienceReachLearner(path)
    learner.record_draft_created("next", "science", {})
    resumed = AudienceReachLearner(path)
    assert resumed.state["total_drafts_created"] == 2
    assert [item["video_id"] for item in resumed.state["history"]] == ["previous", "next"]
    assert math.isnan(resumed.state["history"][0]["target_schedule"]["optional_score"])
