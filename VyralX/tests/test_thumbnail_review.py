from datetime import datetime, timezone
import json

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.models import PublishJob
from app.services.thumbnail_review import compare_uploads, save_review


@pytest.fixture
def db():
    engine = create_engine("sqlite://")
    PublishJob.__table__.create(engine)
    with Session(engine) as session:
        for i, name in enumerate(["a", "b", "unapproved"]):
            session.add(PublishJob(id=i+1, asset_id=i, render_job_id=i, title=name,
                                   youtube_video_id=name, status="uploaded",
                                   approved_at=datetime(2024, 1, 1, tzinfo=timezone.utc) if i < 2 else None))
        session.commit()
        yield session


@pytest.fixture
def rows():
    return [dict(youtube_video_id=name, published_at=f"2025-01-0{i}T00:00:00Z",
                 window_end=f"2025-01-0{i+1}T05:30:00+05:30", impressions=1000,
                 clicks=10*i, average_watch_seconds=12*i) for i, name in enumerate("ab", 1)]


def test_replay_and_reordered_rows(tmp_path, db, rows):
    source, target = tmp_path / "input.json", tmp_path / "result.json"
    source.write_text(json.dumps(rows[::-1]*5000))
    result = save_review(db, source, target)
    assert result == save_review(db, source, target)
    assert result == json.loads(target.read_text())
    assert result["status"] == "hypothesis_only"
    assert len(result["observations"]) == 2
    assert result["observations"]["b"]["ctr"] == .02
    assert result["observations"]["a"]["publish_job_id"] == 1
    assert not db.dirty


@pytest.mark.parametrize("patch", [
    {"impressions": 0, "clicks": 0}, {"impressions": None}, {"clicks": None},
    {"average_watch_seconds": None}, {"average_watch_seconds": 0}, {"clicks": 10},
])
def test_abstain(db, rows, patch):
    rows[1].update(patch)
    assert compare_uploads(db, rows)["proposal"] is None


@pytest.mark.parametrize("patch", [
    {"youtube_video_id": "unapproved"}, {"youtube_video_id": "a"},
    {"window_end": "2025-01-04T00:00:00Z"}, {"clicks": 1001}, {"clicks": True},
    {"clicks": -1}, {"average_watch_seconds": float("nan")}, {"published_at": "2025-01-02"},
])
def test_reject(db, rows, patch):
    rows[1].update(patch)
    with pytest.raises(ValueError):
        compare_uploads(db, rows)


def test_bad_input_preserves_prior_report(db, tmp_path, rows):
    source, target = tmp_path / "input", tmp_path / "report"
    source.write_text(json.dumps(rows))
    save_review(db, source, target)
    prior = target.read_bytes()
    source.write_text(json.dumps(rows + [dict(rows[0], clicks=1)]))
    with pytest.raises(ValueError, match="Conflicting"):
        save_review(db, source, target)
    assert target.read_bytes() == prior
