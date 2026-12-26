"""UTP-010 acceptance battery (offline fixture, no publication/credentials)."""
import hashlib
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from VyralX.subtitle_first_short import (  # noqa: E402
    AUDIO_MARKER, Caption, MockPublisher, RightsMissingError,
    RightsReference, export_to_mock_publisher, render_subtitle_first_short)

AUDIO = b"ORIGINAL-DANCE-TRACK-BYTES" * 8
CLIP = b"PERMITTED-LOCAL-CLIP-FRAMES" + AUDIO_MARKER + AUDIO
RIGHTS = RightsReference("fixture-clip-001", "permitted-local-fixture",
                         "permitted-soundtrack-fixture")
CAPTIONS = [Caption(0.0, 2.0, "Subtitle first."), Caption(2.0, 4.5, "No narration needed.")]


def _render():
    return render_subtitle_first_short(CLIP, 5.0, CAPTIONS, RIGHTS)


def test_render_returns_rights_captions_and_no_narration():
    r = _render()
    ev = r.evidence()
    assert ev["rights_reference"]["clip_id"] == "fixture-clip-001"
    assert all(c["ok"] for c in ev["caption_timing_review"])
    assert ev["narration_added"] is False
    assert r.render_sha256 == hashlib.sha256(r.render_bytes).hexdigest()


def test_original_audio_identical_no_replacement_or_mix():
    cmp_ = _render().audio_comparison
    assert cmp_["identical"] is True
    assert cmp_["original_audio_sha256"] == hashlib.sha256(AUDIO).hexdigest()
    assert cmp_["rendered_audio_sha256"] == cmp_["original_audio_sha256"]
    assert cmp_["audio_replaced_or_mixed"] is False


def test_mock_publisher_accepts_exact_reviewed_file_only():
    r = _render()
    pub = MockPublisher(reviewed_sha256=r.render_sha256)
    assert export_to_mock_publisher(r, pub)["accepted"] is True
    substitute = pub.publish(r.render_bytes + b"tampered")
    assert substitute["accepted"] is False
    assert substitute["reason"] == "substitute_file_rejected"
    assert pub.accepted == [r.render_sha256]


def test_missing_rights_blocks_export():
    with pytest.raises(RightsMissingError):
        render_subtitle_first_short(CLIP, 5.0, CAPTIONS, None)
    with pytest.raises(RightsMissingError):
        render_subtitle_first_short(CLIP, 5.0, CAPTIONS,
                                    RightsReference("x", "", "y"))


def test_caption_timing_review_catches_overlap_and_overflow():
    with pytest.raises(ValueError):
        render_subtitle_first_short(
            CLIP, 5.0, [Caption(0.0, 3.0, "a"), Caption(2.0, 9.0, "b")], RIGHTS)


def test_playable_mp4_captions_and_audio_stream_preserved(tmp_path):
    """Review finding 7733331566: real playable MP4, not just the fixture."""
    import shutil

    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        pytest.skip("ffmpeg/ffprobe unavailable")
    from VyralX.subtitle_first_short import render_playable_short

    out = str(tmp_path / "utp010_short.mp4")
    ev = render_playable_short(out, CAPTIONS, RIGHTS,
                               duration_s=5.0)
    assert ev["playable_mp4"] is True and ev["render_bytes"] > 0
    assert ev["narration_added"] is False
    assert ev["audio_comparison"]["identical"] is True
    assert ev["audio_comparison"]["audio_replaced_or_mixed"] is False
    v = ev["verification"]
    assert v["playable_decode_ok"] is True
    assert v["stream_types"] == ["video", "audio", "subtitle"]
    assert v["embedded_captions_readable"] is True
    assert 4.0 < v["duration_s"] < 6.5
    # Mock publisher still accepts only the exact reviewed playable file.
    data = open(out, "rb").read()
    pub = MockPublisher(reviewed_sha256=ev["render_sha256"])
    assert pub.publish(data)["accepted"] is True
    assert pub.publish(data + b"substitute")["accepted"] is False


def test_playable_render_missing_rights_blocks(tmp_path):
    from VyralX.subtitle_first_short import render_playable_short

    with pytest.raises(RightsMissingError):
        render_playable_short(str(tmp_path / "x.mp4"), CAPTIONS, None)
