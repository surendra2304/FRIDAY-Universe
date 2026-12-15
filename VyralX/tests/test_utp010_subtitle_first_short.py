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
