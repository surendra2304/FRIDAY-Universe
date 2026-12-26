"""Real FFmpeg regression for nonzero-offset highlight captions."""

from app.services import shorts_live_path as lp


def test_nonzero_clip_start_renders_visible_relative_captions(tmp_path):
    import subprocess

    source = tmp_path / "synthetic.mkv"
    ass = tmp_path / "clip.ass"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    "color=c=black:s=320x180:r=10:d=13", "-c:v", "ffv1", str(source)],
                   check=True, timeout=30)
    cues = lp.clip_subtitles([
        {"word": "leading", "start": 9.8, "end": 10.2},
        {"word": "middle", "start": 10.5, "end": 11.0},
        {"word": "trailing", "start": 11.8, "end": 12.5},
    ], 10.0, 12.0)
    lp.captions.write_ass(cues, ass)
    # Mirror the production renderer's input seek, output duration and
    # ASS filter ordering, using only a locally generated black fixture.
    pixels = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", "10",
                                     "-i", str(source), "-t", "2", "-vf",
                                     f"ass={ass}", "-pix_fmt", "rgb24",
                                     "-f", "rawvideo", "pipe:1"], timeout=30)
    assert len(pixels) == 20 * 320 * 180 * 3
    assert any(value > 30 for value in pixels), "captions absent after clip seek"
