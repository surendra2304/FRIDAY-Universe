"""Offline coverage of cumulative public counters across all analytics writers."""

from datetime import timedelta
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import main
from app.database import get_db
from app.migrations import run_additive_migrations
from app.models import PublishJob, VideoMetric, VideoMetricRefresh, utcnow
from app.services import youtube_analytics as analytics


@pytest.fixture
def channel(monkeypatch):
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    for model in (PublishJob, VideoMetric, VideoMetricRefresh):
        model.__table__.create(engine)
    sessions = sessionmaker(bind=engine, autoflush=False)
    with sessions() as db:
        db.add_all(
            PublishJob(
                asset_id=1,
                render_job_id=1,
                title="Synthetic",
                status="uploaded",
                privacy_status="private",
                youtube_video_id=f"test-{i}",
            )
            for i in range(37)
        )
        # Legacy snapshots have no positive visibility evidence, even if recent.
        db.add_all(
            VideoMetric(publish_job_id=1, youtube_video_id="test-0", view_count=n)
            for n in (9999, 8888)
        )
        db.commit()

    def isolated_db():
        with sessions() as db:
            yield db

    monkeypatch.setitem(main.app.dependency_overrides, get_db, isolated_db)
    monkeypatch.setattr(main.settings, "youtube_analytics_enabled", True)
    monkeypatch.setattr(analytics, "configured_peers", lambda: {})
    fetch = Mock(return_value=[])
    monkeypatch.setattr(analytics, "fetch_video_metrics", fetch)
    try:
        yield TestClient(main.app), fetch, sessions
    finally:
        engine.dispose()


def observation(vid, views, privacy="public"):
    return dict(
        youtube_video_id=vid, privacy=privacy, view_count=views, like_count=0, comment_count=0
    )


def assert_unknown(summary):
    assert summary["data_status"] == "no_data"
    assert summary["total_videos_tracked"] == 0
    assert summary["coverage"]["fresh_public"] == 0
    for key in ("total_views", "total_likes", "total_comments", "aggregate_engagement_rate"):
        assert summary[key] is None
    assert sum(summary["cohorts"].values()) == 0
    assert summary["top_performers"] == summary["bottom_performers"] == []


@pytest.mark.parametrize(
    "route,count_key", [("refresh", "snapshots_saved"), ("sync", "synced_count")]
)
def test_repeat_then_all_37_unavailable(channel, route, count_key):
    client, fetch, _ = channel
    assert_unknown(client.get("/api/analytics/summary").json())
    for views in (100, 150):
        fetch.return_value = [observation("test-0", views)]
        result = client.post(f"/api/analytics/{route}").json()
        assert result[count_key] == 1
        assert result["coverage"]["requested"] == 37
        summary = client.get("/api/analytics/summary").json()
        assert summary["total_views"] == views
        assert summary["total_videos_tracked"] == len(summary["top_performers"]) == 1
        assert summary["data_status"] == "partial"
        assert sum(summary["cohorts"].values()) == 1

    fetch.return_value = []
    assert client.post(f"/api/analytics/{route}").json()[count_key] == 0
    assert len(fetch.call_args.args[0]) == 37
    summary = client.get("/api/analytics/summary").json()
    assert_unknown(summary)
    assert summary["coverage"]["unavailable_or_nonpublic"] == 37
    history = client.get("/api/analytics").json()
    assert len(history) == 2 and not any(row["current_public"] for row in history)
    assert history[0]["view_count"] == 150


def test_only_complete_public_observations_reach_feedback_and_expire(channel, monkeypatch):
    client, fetch, sessions = channel
    feedback = Mock()
    monkeypatch.setattr(analytics, "record_feedback_to_memora", feedback)
    fetch.return_value = [
        observation("test-0", 0),
        observation("test-0", 0),
        observation("test-1", 800, "private"),
        observation("test-2", 900, "unlisted"),
        observation("test-3", 700, "unknown"),
        observation("outside", 4000),
        {**observation("test-4", 500), "like_count": None},
    ]
    result = client.post(
        "/api/analytics/sync",
        json={"video_ids": ["test-0", "test-0", "test-1", "test-2", "test-3", "test-4", "outside"]},
    ).json()
    assert result["synced_count"] == result["feedback_dispatched"] == 1
    assert result["coverage"]["requested"] == 5
    assert "outside" not in fetch.call_args.args[0]
    feedback.assert_called_once()
    assert feedback.call_args.kwargs["youtube_video_id"] == "test-0"
    summary = client.get("/api/analytics/summary").json()
    assert summary["total_views"] == summary["total_likes"] == summary["total_comments"] == 0
    assert summary["coverage"]["fresh_public"] == 1
    assert summary["top_performers"][0]["view_count"] == 0
    with sessions() as db:
        assert len(db.scalars(select(VideoMetric)).all()) == 2
    later = utcnow() + timedelta(hours=7)
    monkeypatch.setattr(analytics, "utcnow", lambda: later)
    summary = client.get("/api/analytics/summary").json()
    assert_unknown(summary)
    assert summary["coverage"]["stale"] is True


def test_private_response_supersedes_public_even_when_job_says_public(channel):
    client, fetch, sessions = channel
    with sessions() as db:
        db.get(PublishJob, 1).privacy_status = "public"
        db.commit()
    fetch.return_value = [observation("test-0", 400)]
    assert client.post("/api/analytics/refresh").json()["snapshots_saved"] == 1
    fetch.return_value = [observation("test-0", 550, "private")]
    result = client.post("/api/analytics/sync").json()
    assert result["metrics"] == [] and result["feedback_dispatched"] == 0
    assert_unknown(client.get("/api/analytics/summary").json())
    assert client.get("/api/analytics").json()[0]["view_count"] == 400


def test_migration_does_not_infer_visibility_from_old_counters():
    engine = create_engine("sqlite://")
    with engine.begin() as conn:
        conn.execute(
            text("CREATE TABLE video_metrics (id INTEGER PRIMARY KEY, view_count INTEGER)")
        )
        conn.execute(text("INSERT INTO video_metrics VALUES (1, 900)"))
    run_additive_migrations(engine)
    run_additive_migrations(engine)
    with engine.connect() as conn:
        assert conn.execute(
            text("SELECT view_count, public_refresh_id FROM video_metrics")
        ).one() == (900, None)
    engine.dispose()
