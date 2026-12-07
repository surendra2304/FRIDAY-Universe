"""Public framed uploads must pass all measured VyralX machine-QA gates."""

import pytest

from app import worker


def test_public_framed_render_requires_all_held_render_gates(monkeypatch, tmp_path):
    render = tmp_path / "framed.mp4"
    render.write_bytes(b"fixture")
    seen = {}

    monkeypatch.setattr(
        worker, "probe_media",
        lambda path: {"duration_seconds": 24.0, "audio_stream_count": 1},
    )

    def qa(path, **kwargs):
        seen["path"] = path
        seen.update(kwargs)
        return {"passed": True, "failed_gates": []}

    monkeypatch.setattr("app.services.held_render_qa.run_held_render_qa", qa)
    result = worker._public_framed_render_qa(render, {"edit_mode": "framed"}, "public")

    assert result == {"passed": True, "failed_gates": []}
    assert seen["path"] == render
    assert seen["duration"] == 24.0
    assert seen["audio_stream_count"] == 1


def test_public_framed_render_fails_closed_when_a_gate_fails(monkeypatch, tmp_path):
    render = tmp_path / "framed.mp4"
    render.write_bytes(b"fixture")
    monkeypatch.setattr(
        worker, "probe_media",
        lambda path: {"duration_seconds": 24.0, "audio_stream_count": 1},
    )
    monkeypatch.setattr(
        "app.services.held_render_qa.run_held_render_qa",
        lambda *args, **kwargs: {
            "passed": False,
            "failed_gates": ["bgm", "watermark"],
        },
    )

    with pytest.raises(ValueError, match="bgm, watermark"):
        worker._public_framed_render_qa(render, {"edit_mode": "framed"}, "public")


def test_nonpublic_or_nonframed_render_skips_public_excerpt_gate(monkeypatch, tmp_path):
    monkeypatch.setattr(
        worker, "probe_media",
        lambda path: pytest.fail("non-public and non-framed jobs must not probe here"),
    )

    assert worker._public_framed_render_qa("render.mp4", {"edit_mode": "framed"}, "unlisted") is None
    assert worker._public_framed_render_qa("render.mp4", {"edit_mode": "montage"}, "public") is None
