from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from app.schemas import PublishApprovalRequest
from app.services import youtube as yt


@pytest.fixture
def review(monkeypatch):
    settings = SimpleNamespace(youtube_owner_key="k" * 40, api_key="a" * 40,
                               youtube_upload_enabled=True, youtube_category_id="28")
    monkeypatch.setattr(yt, "get_settings", lambda: settings)
    monkeypatch.setattr(yt, "_active_approval", lambda *_: True)
    credentials = Mock(side_effect=AssertionError("mock OAuth boundary"))
    monkeypatch.setattr(yt, "youtube_credentials", credentials)
    monkeypatch.setattr(yt, "load_upload_session_checkpoint", lambda *_: None)
    monkeypatch.setattr(yt, "upload_session_checkpoint_exists", lambda *_: False)
    job = SimpleNamespace(id=7, attempts=0, title="reviewed", description="text", tags_json="[]",
                          privacy_status="private", category_id="", scheduled_at="")
    render = SimpleNamespace(output_path=__file__)
    args = dict(file_path=__file__, title=job.title, description=job.description, tags=[],
                privacy_status="private", category_id="28", publish_job_id=7, upload_attempt=1,
                approval=yt.sign_review(settings, job, render))
    return settings, credentials, args


@pytest.mark.parametrize("value", [1, "yes", "true", None, [], {}])
def test_confirmation_requires_boolean(value):
    with pytest.raises(ValidationError):
        PublishApprovalRequest(confirm_review=value)


@pytest.mark.parametrize("key", ["", " ", "short", "a" * 40, "x" * 40])
def test_missing_shared_or_rotated_key(review, key):
    settings, credentials, args = review
    settings.youtube_owner_key = key
    with pytest.raises(PermissionError):
        yt.upload_video(**args)
    credentials.assert_not_called()


def test_only_approved_upload_reaches_mock_oauth(review):
    _, credentials, args = review
    with pytest.raises(AssertionError, match="mock OAuth"):
        yt.upload_video(**args)
    credentials.assert_called_once()


def test_parallel_bypass_attempts(review):
    _, credentials, args = review
    changes = [
        dict(approval=None), dict(approval="0" * 64), dict(upload_attempt=2),
        dict(publish_job_id=8), dict(title="changed"), dict(tags=["new"]),
        dict(description="changed"), dict(category_id="24"), dict(privacy_status="public"),
        dict(privacy_status="unlisted"), dict(scheduled_at="2099-01-01T00:00:00Z"),
        dict(file_path=str(Path(yt.__file__))), dict(publish_job_id=None, upload_attempt=None),
    ]

    def deny(change):
        with pytest.raises(PermissionError):
            yt.upload_video(**(args | change))

    with ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(deny, changes * 100))
    credentials.assert_not_called()


def test_replay_after_completion(review, monkeypatch):
    _, credentials, args = review
    monkeypatch.setattr(yt, "_active_approval", lambda *_: False)
    with pytest.raises(PermissionError, match="no longer active"):
        yt.upload_video(**args)
    credentials.assert_not_called()


def test_render_changes_during_transfer_cannot_change_approved_bytes(tmp_path):
    video = tmp_path / "reviewed.mp4"
    original = b"a" * (1024 * 1024 + 1)
    video.write_bytes(original)
    digest = yt._file_sha256(video)
    with yt._approved_snapshot(video, digest, len(original)) as transfer:
        video.write_bytes(b"b" * len(original))
        assert transfer.read() == original
        transfer.seek(100)
        assert transfer.read() == original[100:]
    assert transfer.closed
    with pytest.raises(PermissionError):
        with yt._approved_snapshot(video, digest, len(original)):
            pytest.fail("Unapproved replacement reached transport")
