"""Backfill tests: lane inference, plan derivation reusing the autopilot's
own tag/category logic, verbatim review title/description, honest thumbnail
reporting, and fail-closed retired mutations with zero writes."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import MagicMock

import pytest

_SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "backfill_public_metadata.py"
_spec = importlib.util.spec_from_file_location("backfill_public_metadata", _SCRIPT)
backfill = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(backfill)


def _current(**overrides):
    base = dict(
        id="dQw4w9WgXcQ",
        title="The $9,999,999 Michelin Restaurant 💀🧼 #Shorts",
        description="He dressed up for a 5-star dinner...\n\n#Shorts #Comedy",
        tags=[
            "comedy", "expensive restaurant", "fine dining", "funny",
            "luxury dinner", "michelin star", "parody", "relatable",
            "shorts", "soap bubbles", "trending shorts", "viral comedy",
            "viral shorts",
        ],
        categoryId="24",
        defaultLanguage="en",
        defaultAudioLanguage="",
        privacy="public",
    )
    base.update(overrides)
    return base


def test_infer_lane_comedy_from_own_tags():
    lane, signals = backfill.infer_lane(
        "The $9,999,999 Michelin Restaurant 💀🧼 #Shorts",
        ["comedy", "funny", "parody", "michelin star"],
    )
    assert lane == "COMEDY"
    assert "comedy" in signals and "parody" in signals


def test_infer_lane_sports_for_stunt():
    lane, signals = backfill.infer_lane(
        "Millimeter-Perfect Extreme Stunt That Shocked Millions 😱🔥 #Shorts",
        ["extreme", "insane", "one in a million", "precision", "shorts", "stunt", "viral"],
    )
    assert lane == "SPORTS"
    assert "stunt" in signals


def test_infer_lane_viral_fallback():
    lane, signals = backfill.infer_lane(
        "Wait For The Most Unexpected Plot Twist 😱🤯 #Shorts",
        ["plot twist", "shorts", "trending", "unexpected", "viral", "wait for it"],
    )
    assert lane == "VIRAL"
    assert signals == []


def test_plan_category_and_tags_reuse_autopilot_logic():
    plan = backfill.build_plan(_current())
    assert plan["lane"] == "COMEDY"
    assert plan["category"] == {"before": "24", "after": "23"}
    tags = plan["tags"]["after"]
    lowered = [t.casefold() for t in tags]
    # Channel anchors + lane base set from viral_remix._derive_tags.
    assert "shorts" in lowered and "vyralx" in lowered and "humor" in lowered
    # The video's own proven tags survive the re-derivation.
    assert "michelin star" in lowered and "soap bubbles" in lowered
    # YouTube headroom caps, same as the autopilot path.
    assert len(tags) <= 15
    assert sum(len(t) for t in tags) <= 450
    assert plan["metadata_changed"] is True


def test_plan_sports_gets_no_comedy_base_tags():
    plan = backfill.build_plan(_current(
        title="Millimeter-Perfect Extreme Stunt That Shocked Millions 😱🔥 #Shorts",
        tags=["extreme", "insane", "precision", "shorts", "stunt", "viral"],
        description="One inch to the left and this was a catastrophe.",
    ))
    assert plan["lane"] == "SPORTS"
    assert plan["category"]["after"] == "17"
    lowered = [t.casefold() for t in plan["tags"]["after"]]
    assert "comedy" not in lowered and "funny" not in lowered
    assert "skills" in lowered  # SPORTS base set


def test_plan_ignores_description_boilerplate_for_lane():
    # The subscribe boilerplate claims "comedy" on every manual-era
    # upload; a plot-twist clip must stay VIRAL (category 24).
    plan = backfill.build_plan(_current(
        title="Wait For The Most Unexpected Plot Twist 😱🤯 #Shorts",
        tags=["plot twist", "shorts", "trending", "unexpected", "viral", "wait for it"],
        description="Watch closely.\n\n🔔 SUBSCRIBE for daily unhinged comedy & viral moments!\n\n#Shorts #Comedy #Viral",
    ))
    assert plan["lane"] == "VIRAL"
    assert plan["category"] == {"before": "24", "after": "24"}


def test_plan_language_and_override():
    plan = backfill.build_plan(_current(), lane="VIRAL")
    assert plan["lane"] == "VIRAL" and plan["lane_source"] == "override"
    assert plan["category"]["after"] == "24"
    assert plan["defaultLanguage"] == {"before": "en", "after": "en"}
    assert plan["defaultAudioLanguage"] == {"before": "", "after": "en"}


def test_plan_thumbnail_honesty(tmp_path: Path):
    missing = backfill.build_plan(_current(), thumbnail_path=str(tmp_path / "nope.jpg"))
    assert missing["thumbnail"]["status"] == "missing_file"
    real = tmp_path / "thumb.jpg"
    real.write_bytes(b"\xff\xd8\xff" + b"x" * 10)
    ready = backfill.build_plan(_current(), thumbnail_path=str(real))
    assert ready["thumbnail"]["status"] == "ready"
    none = backfill.build_plan(_current())
    assert none["thumbnail"]["status"] == "none_provided"


def test_review_preserves_title_and_description_verbatim():
    current = _current()
    plan = backfill.build_plan(current)
    assert plan["title"] == current["title"]
    assert plan["description"] == current["description"]
    assert plan["metadata_apply_authorized"] is False


@pytest.mark.parametrize("changed", [True, False])
def test_direct_apply_retired_without_any_metadata_or_thumbnail_write(changed, tmp_path):
    service = MagicMock()
    local_thumbnail = tmp_path / "thumb.jpg"
    local_thumbnail.write_bytes(b"fake thumbnail fixture")
    plan = backfill.build_plan(_current(), thumbnail_path=str(local_thumbnail))
    plan["metadata_changed"] = changed
    assert plan["thumbnail"]["status"] == "ready"  # file exists, not approved
    with pytest.raises(RuntimeError, match="exact owner-reviewed digest"):
        backfill.apply_plan(service, plan)
    assert service.mock_calls == []
    assert not hasattr(backfill, "set_thumbnail")


def test_cli_apply_fails_before_settings_credentials_or_provider(monkeypatch, capsys):
    def forbidden(*args, **kwargs):
        raise AssertionError("retired apply must not load configuration or provider")

    monkeypatch.setattr(backfill, "youtube_service", forbidden)
    monkeypatch.setattr(backfill, "get_settings", forbidden)
    assert backfill.main(["--video-id", "fixture-id", "--apply"]) == 2
    assert "HELD" in capsys.readouterr().err


def test_cli_apply_subprocess_holds_without_app_dependencies(tmp_path):
    # Regression (PR #4957 fix): app imports must be lazy so --apply
    # reaches the HELD guard (exit 2) instead of tracebacking on missing
    # app dependencies before failing closed.
    run = subprocess.run(
        [sys.executable, str(_SCRIPT), "--video-id", "fixture-id", "--apply"],
        cwd=tmp_path, env={"HOME": str(tmp_path)},
        capture_output=True, text=True, timeout=10)
    assert run.returncode == 2
    assert "HELD" in run.stderr
    assert "Traceback" not in run.stderr
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("script", [
    "publish_clean_4k.py", "publish_master_4k.py", "publish_video2_draft.py",
    "publish_approved_videos.py", "create_first_video.py", "publish_motion_video.py",
    "reupload_first_video.py", "reupload_video1_8k.py", "upload_raw_viral_videos.py",
    "render_master_candidate.py",
])
def test_retired_upload_entrypoints_fail_closed_without_credentials(script, tmp_path):
    path = _SCRIPT.parent / script
    run = subprocess.run([sys.executable, str(path)], cwd=tmp_path,
                         env={"HOME": str(tmp_path)}, capture_output=True,
                         text=True, timeout=10)
    assert run.returncode == 2
    assert "HELD" in run.stderr and "exact-digest" in run.stderr
    assert "no upload or metadata write attempted" in run.stderr
    assert list(tmp_path.iterdir()) == []
    # Compatibility imports are also side-effect-free: no provider client,
    # filesystem operation, credential loader, or DB dependency is present.
    spec = importlib.util.spec_from_file_location(script, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert not hasattr(module, "youtube_service")
    assert not hasattr(module, "MediaFileUpload")
    assert module.main() == 2


def test_dry_run_performs_zero_writes(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture):
    service = MagicMock()
    service.videos().list().execute.return_value = {"items": [{
        "id": "dQw4w9WgXcQ",
        "snippet": {
            "title": _current()["title"], "description": _current()["description"],
            "tags": _current()["tags"], "categoryId": "24",
            "defaultLanguage": "en", "defaultAudioLanguage": "",
        },
        "status": {"privacyStatus": "public"},
    }]}
    service.videos().update.side_effect = AssertionError("write attempted in dry-run")
    monkeypatch.setattr(backfill, "youtube_service", lambda: service)
    service.videos().insert.side_effect = AssertionError("upload attempted in dry-run")
    service.thumbnails.side_effect = AssertionError("thumbnail write in dry-run")
    assert not hasattr(backfill, "set_thumbnail")
    rc = backfill.main(["--video-id", "dQw4w9WgXcQ"])
    assert rc == 0
    plan = json.loads(capsys.readouterr().out.strip().splitlines()[0])
    assert plan["mode"] == "dry-run"
    assert plan["category"]["after"] == "23"
    assert plan["metadata_apply_authorized"] is False
    service.videos().update.assert_not_called()
    service.videos().insert.assert_not_called()
    service.thumbnails.assert_not_called()


@pytest.mark.parametrize("script, func, arguments", [
    ("publish_approved_videos.py", "publish_all", ()),
    ("publish_motion_video.py", "publish", ()),
    ("upload_raw_viral_videos.py", "upload_all_raw", ()),
    ("reupload_video1_8k.py", "delete_old_video", (MagicMock(), "fake-video-id")),
    ("render_master_candidate.py", "render_and_draft_video", ("not-a-real-video", {})),
])
def test_imported_legacy_mutation_functions_fail_closed(script, func, arguments):
    path = _SCRIPT.parent / script
    spec = importlib.util.spec_from_file_location(script, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with pytest.raises(RuntimeError, match="HELD"):
        getattr(module, func)(*arguments)
    for arg in arguments:
        if isinstance(arg, MagicMock):
            assert arg.mock_calls == []


def test_explicit_fake_oauth_setup_cannot_trigger_publication(tmp_path, monkeypatch):
    path = _SCRIPT.parent / "authorize_youtube.py"
    spec = importlib.util.spec_from_file_location("authorize_youtube_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    fake_credentials = SimpleNamespace(to_json=lambda: '{"token":"fixture-only"}')
    fake_flow = MagicMock()
    fake_flow.run_local_server.return_value = fake_credentials
    fake_installed = MagicMock()
    fake_installed.from_client_secrets_file.return_value = fake_flow
    monkeypatch.setattr(module, "InstalledAppFlow", fake_installed)
    trap = SimpleNamespace(publish_all=MagicMock(
        side_effect=AssertionError("OAuth setup must never trigger a publication")))
    monkeypatch.setitem(sys.modules, "scripts.publish_approved_videos", trap)
    monkeypatch.chdir(tmp_path)
    secrets = tmp_path / "fake-client.json"
    secrets.write_text("{}")
    module.run_auth(str(secrets))
    fake_flow.run_local_server.assert_called_once()
    assert json.loads((tmp_path / "data/credentials/token.json").read_text()) == {"token":"fixture-only"}
    trap.publish_all.assert_not_called()
    assert not (tmp_path / "data/published_shorts_manifest.json").exists()


def test_x12_authorize_youtube_fails_closed_without_dependency(tmp_path):
    # Regression (PR #4963 NEEDS): top-level google_auth_oauthlib.flow
    # import tracebacked without the dependency instead of failing
    # closed cleanly like the other legacy scripts in that PR.
    path = _SCRIPT.parent / "authorize_youtube.py"
    run = subprocess.run([sys.executable, str(path)], cwd=tmp_path,
                         env={"HOME": str(tmp_path)},
                         capture_output=True, text=True, timeout=10)
    assert "Traceback" not in run.stderr
    assert list(tmp_path.iterdir()) == []
    if run.returncode == 2:
        assert "HELD" in run.stderr
    else:
        # Dependency present: missing secrets file is a clean error.
        assert run.returncode == 0
        assert "Secrets file not found" in run.stderr
    spec = importlib.util.spec_from_file_location(
        "authorize_youtube_x12", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # import never tracebacks
