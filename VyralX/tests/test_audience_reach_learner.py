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


def test_partial_oauth_statistics_does_not_replace_cached_count(tmp_path, monkeypatch):
    import sys
    from types import SimpleNamespace

    statistics = {"viewCount": "125", "likeCount": "3", "commentCount": "1"}
    status = {"privacyStatus": "public"}
    item = {"id": "fixture01", "status": status, "statistics": statistics}
    response = SimpleNamespace(execute=lambda: {"items": [item]})
    client = SimpleNamespace(videos=lambda: SimpleNamespace(list=lambda **_: response))
    monkeypatch.setitem(sys.modules, "app.services.youtube", SimpleNamespace(youtube_service=lambda: client))

    learner = AudienceReachLearner(tmp_path / "cached.json")
    manifest = [{"yt_id": "fixture01", "topic": "music"}]
    learner.refresh_and_learn(manifest)
    statistics.clear()
    summary = learner.refresh_and_learn(manifest)
    assert summary["coverage"]["cached_public"] == 1
    assert learner.state["topic_performance"]["music"]["impressions_views"] == 125

    statistics["viewCount"] = "0"
    summary = learner.refresh_and_learn(manifest)
    assert summary["coverage"]["fresh_public"] == 1
    assert learner.state["topic_performance"]["music"]["impressions_views"] == 0

    statistics.clear()
    status["privacyStatus"] = "private"
    summary = learner.refresh_and_learn(manifest)
    assert summary["coverage"]["unavailable_or_nonpublic"] == 1
    assert "music" not in learner.state["topic_performance"]


def test_partial_api_key_statistics_does_not_replace_cached_count(tmp_path, monkeypatch):
    import sys
    from types import SimpleNamespace

    def unavailable():
        raise RuntimeError("fixture OAuth unavailable")

    record = {"youtube_video_id": "fixture01", "privacy": "public",
              "view_count": 125, "view_count_reported": True, "like_count": 3, "comment_count": 1}
    monkeypatch.setitem(sys.modules, "app.services.youtube", SimpleNamespace(youtube_service=unavailable))
    monkeypatch.setitem(sys.modules, "app.services.youtube_analytics",
                        SimpleNamespace(fetch_video_metrics=lambda _: [record]))

    learner = AudienceReachLearner(tmp_path / "cached.json")
    manifest = [{"yt_id": "fixture01", "topic": "music"}]
    learner.refresh_and_learn(manifest)
    record.update(view_count=0, view_count_reported=False)
    summary = learner.refresh_and_learn(manifest)
    assert summary["coverage"]["cached_public"] == 1
    assert learner.state["topic_performance"]["music"]["impressions_views"] == 125
