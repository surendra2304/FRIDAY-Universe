"""UTP-021 supervised pre-render candidate admission checks."""
from __future__ import annotations

from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.services.candidate_admission import (
    POLICY_REVISION,
    supervise_candidate_feed,
)


SETTINGS = SimpleNamespace(
    render_audio_loudness_min_lufs=-24.0,
    render_audio_loudness_max_lufs=-10.0,
)


def candidate(candidate_id="eligible-1"):
    return {
        "candidate_id": candidate_id,
        "video_id": candidate_id,
        "candidate_class": "subtitle_short",
        "permission": {
            "verified": True,
            "reference": "fixture-rights-001",
            "license_name": "fixture-license",
            "repeat_use_allowed": True,
        },
        "format_metadata": {"container": "mp4", "audio_codec": "aac"},
        "gate_observations": {
            "caption_track_count": 1,
            "bgm_present": True,
            "watermark_verified": True,
            "integrated_loudness_lufs": -14.0,
            "true_peak_dbfs": -2.0,
        },
    }


def test_ranked_feed_records_every_gate_and_admits_each_id_once():
    good = candidate()
    duplicate = deepcopy(good)
    multiple_captions = candidate("multiple-captions")
    multiple_captions["gate_observations"]["caption_track_count"] = 2
    absent_bgm = candidate("absent-bgm")
    absent_bgm["gate_observations"]["bgm_present"] = False
    no_watermark = candidate("no-watermark")
    no_watermark["gate_observations"]["watermark_verified"] = False
    too_quiet = candidate("too-quiet")
    too_quiet["gate_observations"]["integrated_loudness_lufs"] = -30.0
    no_rights = candidate("no-rights")
    no_rights["permission"] = {}
    incomplete = candidate("incomplete")
    del incomplete["gate_observations"]["true_peak_dbfs"]

    queue = Mock()
    feed = [
        good,
        duplicate,
        multiple_captions,
        absent_bgm,
        no_watermark,
        too_quiet,
        no_rights,
        incomplete,
    ]
    receipts = supervise_candidate_feed(feed, queue, settings=SETTINGS)

    assert [r["candidate_id"] for r in receipts] == [
        item["candidate_id"] for item in feed
    ]
    assert all(r["policy_revision"] == POLICY_REVISION for r in receipts)
    assert receipts[0]["eligible"] is True
    assert receipts[1]["rationale"] == "blocked:duplicate"
    assert receipts[2]["gates"]["captions"]["passed"] is False
    assert receipts[3]["gates"]["bgm"]["passed"] is False
    assert receipts[4]["gates"]["watermark"]["passed"] is False
    assert receipts[5]["gates"]["loudness"]["passed"] is False
    assert receipts[6]["gates"]["permission"]["passed"] is False
    assert receipts[7]["gates"]["measurements"]["passed"] is False

    queue.assert_called_once()
    payload = queue.call_args.args[0]
    assert payload["candidate_id"] == "eligible-1"
    assert payload["permission"] == good["permission"]
    assert payload["format_metadata"] == good["format_metadata"]


def test_completely_ineligible_pool_yields_zero_admissions():
    missing_rights = candidate("missing-rights")
    missing_rights["permission"] = {}
    missing_measurement = candidate("missing-measurement")
    del missing_measurement["gate_observations"]["caption_track_count"]
    queue = Mock()

    receipts = supervise_candidate_feed(
        [missing_rights, missing_measurement], queue, settings=SETTINGS
    )

    assert len(receipts) == 2
    assert not any(receipt["eligible"] for receipt in receipts)
    queue.assert_not_called()


def test_authored_audio_preserves_permission_and_format_without_new_layers():
    authored = candidate("authored-1")
    authored["candidate_class"] = "authored_audio"
    authored["permission"]["original_audio_reference"] = "fixture-audio-rights"
    authored["gate_observations"].update({
        "caption_track_count": 0,
        "bgm_present": False,
        "existing_audio": True,
        "narration_added": False,
        "burned_in_subtitle_overlay": False,
    })
    queue = Mock()

    receipt = supervise_candidate_feed([authored], queue, settings=SETTINGS)[0]

    assert receipt["eligible"] is True
    assert receipt["gates"]["authored_audio"]["reason"] == (
        "authored_audio_metadata_preserved"
    )
    queued = queue.call_args.args[0]
    assert queued["permission"]["original_audio_reference"] == (
        "fixture-audio-rights"
    )
    assert queued["format_metadata"] == {"container": "mp4", "audio_codec": "aac"}

    narrated = deepcopy(authored)
    narrated["candidate_id"] = narrated["video_id"] = "authored-narrated"
    narrated["gate_observations"]["narration_added"] = True
    assert supervise_candidate_feed(
        [narrated], Mock(), settings=SETTINGS
    )[0]["eligible"] is False


def test_repurposer_blocks_before_download_or_render(monkeypatch):
    from app.services import viral_repurposer

    download = Mock()
    monkeypatch.setattr(viral_repurposer, "download_youtube_short", download)

    with pytest.raises(ValueError, match="blocked before download/render"):
        viral_repurposer.process_and_repurpose_video(
            {"video_id": "unmeasured"}, db=None, publish=False
        )

    download.assert_not_called()
