"""UTP-010: render one reviewable subtitle-first short.

Two layers, labelled honestly:

1. ``render_subtitle_first_short`` -- an offline *fixture* (marker-delimited
   byte bundle, NOT a playable video) covering rights gating, caption
   timing review, original-audio identity and the mock publisher.
2. ``render_playable_short`` -- a real, playable MP4 built from synthetic
   footage (ffmpeg test source + synthetic original soundtrack): captions
   burned in and embedded as a subtitle track, original audio stream-copied
   (no narration, no replacement, no mix-in), verified by decoding the
   output and comparing source/output audio stream hashes.

Subtitle-first means the captions carry the message: no narration track is
added. Export to the (mock) publishing stage is blocked when the rights
reference is missing, and the mock publisher accepts only the exact
reviewed file (by SHA-256), rejecting any substitute. No real publication
and no account credentials are involved.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field

AUDIO_MARKER = b"\n--ORIGINAL-AUDIO--\n"
RENDER_HEADER = b"UTP010-SUBTITLE-FIRST-RENDER v1\n"


class RightsMissingError(ValueError):
    """Raised when export is attempted without a rights reference."""


@dataclass(frozen=True)
class RightsReference:
    clip_id: str
    licence: str
    soundtrack_licence: str

    def validate(self) -> None:
        if not (self.clip_id and self.licence and self.soundtrack_licence):
            raise RightsMissingError("rights reference incomplete")


@dataclass(frozen=True)
class Caption:
    start_s: float
    end_s: float
    text: str


@dataclass
class RenderResult:
    render_bytes: bytes
    render_sha256: str
    rights: RightsReference
    caption_review: list[dict]
    audio_comparison: dict
    narration_added: bool = False

    def evidence(self) -> dict:
        return {
            "render_sha256": self.render_sha256,
            "render_bytes": len(self.render_bytes),
            "rights_reference": {
                "clip_id": self.rights.clip_id,
                "licence": self.rights.licence,
                "soundtrack_licence": self.rights.soundtrack_licence,
            },
            "caption_timing_review": self.caption_review,
            "audio_comparison": self.audio_comparison,
            "narration_added": self.narration_added,
        }


def extract_original_audio(clip_bytes: bytes) -> bytes:
    if AUDIO_MARKER not in clip_bytes:
        raise ValueError("fixture clip has no original-audio segment")
    return clip_bytes.split(AUDIO_MARKER, 1)[1]


def review_caption_timing(captions: list[Caption], duration_s: float) -> list[dict]:
    """Per-caption timing review: bounds, ordering, overlap, readability."""
    review = []
    prev_end = 0.0
    for i, cap in enumerate(captions):
        issues = []
        if cap.start_s < 0 or cap.end_s > duration_s:
            issues.append("outside_clip_duration")
        if cap.end_s <= cap.start_s:
            issues.append("non_positive_duration")
        if cap.start_s < prev_end:
            issues.append("overlaps_previous_caption")
        if cap.text.strip() == "":
            issues.append("empty_text")
        cps = len(cap.text) / max(cap.end_s - cap.start_s, 0.001)
        if cps > 25:
            issues.append("reading_speed_over_25_cps")
        review.append({
            "index": i, "start_s": cap.start_s, "end_s": cap.end_s,
            "text": cap.text, "chars_per_second": round(cps, 2),
            "issues": issues, "ok": not issues,
        })
        prev_end = max(prev_end, cap.end_s)
    return review


def _srt(captions: list[Caption]) -> str:
    def ts(s: float) -> str:
        ms = int(round(s * 1000))
        return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
    return "\n".join(
        f"{i+1}\n{ts(c.start_s)} --> {ts(c.end_s)}\n{c.text}\n"
        for i, c in enumerate(captions))


def render_subtitle_first_short(
    clip_bytes: bytes,
    duration_s: float,
    captions: list[Caption],
    rights: RightsReference | None,
) -> RenderResult:
    """Render the reviewable short. Missing rights blocks export entirely."""
    if rights is None:
        raise RightsMissingError("missing rights reference: export blocked")
    rights.validate()
    if not captions:
        raise ValueError("subtitle-first render requires captions")
    review = review_caption_timing(captions, duration_s)
    bad = [r for r in review if not r["ok"]]
    if bad:
        raise ValueError(f"caption timing review failed: {bad}")
    original_audio = extract_original_audio(clip_bytes)
    # Render = header + untouched clip (original audio intact) + caption track.
    # No narration segment is generated or mixed in.
    render = (RENDER_HEADER + clip_bytes + b"\n--CAPTION-TRACK--\n"
              + _srt(captions).encode())
    rendered_audio = extract_original_audio(render.split(b"\n--CAPTION-TRACK--\n")[0]
                                            .removeprefix(RENDER_HEADER))
    comparison = {
        "original_audio_sha256": hashlib.sha256(original_audio).hexdigest(),
        "rendered_audio_sha256": hashlib.sha256(rendered_audio).hexdigest(),
        "identical": original_audio == rendered_audio,
        "narration_added": False,
        "audio_replaced_or_mixed": False,
    }
    assert comparison["identical"], "original audio changed during render"
    return RenderResult(
        render_bytes=render,
        render_sha256=hashlib.sha256(render).hexdigest(),
        rights=rights, caption_review=review,
        audio_comparison=comparison, narration_added=False)


@dataclass
class MockPublisher:
    """Offline publishing sink: accepts only the exact reviewed file."""
    reviewed_sha256: str
    accepted: list[str] = field(default_factory=list)

    def publish(self, render_bytes: bytes) -> dict:
        digest = hashlib.sha256(render_bytes).hexdigest()
        if digest != self.reviewed_sha256:
            return {"accepted": False, "reason": "substitute_file_rejected",
                    "submitted_sha256": digest}
        self.accepted.append(digest)
        return {"accepted": True, "sha256": digest, "mock": True}


def export_to_mock_publisher(result: RenderResult, publisher: MockPublisher) -> dict:
    result.rights.validate()  # missing rights blocks the publishing stage
    return publisher.publish(result.render_bytes)


def evidence_json(result: RenderResult) -> str:
    return json.dumps(result.evidence(), indent=2, sort_keys=True)


# ---------------------------------------------------------------------------
# Playable render (real MP4 from synthetic footage; review finding 7733331566)
# ---------------------------------------------------------------------------

def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=180)


def _audio_streamhash(path: str) -> str:
    """Hash of the actual audio stream packets (stream-copy proof)."""
    r = _run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0",
              "-c", "copy", "-f", "streamhash", "-hash", "sha256", "-"])
    if r.returncode != 0:
        raise RuntimeError(f"audio streamhash failed for {path}: {r.stderr[:300]}")
    for line in r.stdout.splitlines():
        if "SHA256=" in line:
            return line.split("SHA256=", 1)[1].strip()
    raise RuntimeError(f"no streamhash in ffmpeg output: {r.stdout[:200]}")


def _probe(path: str) -> dict:
    r = _run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
              "-of", "json", path])
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe failed for {path}: {r.stderr[:300]}")
    return json.loads(r.stdout)


def verify_playable(path: str, captions: list[Caption]) -> dict:
    """Decode the whole file, check streams, extract embedded captions."""
    probe = _probe(path)
    kinds = [s.get("codec_type") for s in probe.get("streams", [])]
    dec = _run(["ffmpeg", "-v", "error", "-i", path, "-f", "null", "-"])
    with tempfile.TemporaryDirectory() as td:
        srt_out = os.path.join(td, "subs.srt")
        ext = _run(["ffmpeg", "-v", "error", "-y", "-i", path,
                    "-map", "0:s:0", srt_out])
        extracted = ""
        if ext.returncode == 0 and os.path.exists(srt_out):
            extracted = open(srt_out, encoding="utf-8", errors="replace").read()
    return {
        "playable_decode_ok": dec.returncode == 0,
        "stream_types": kinds,
        "duration_s": float(probe.get("format", {}).get("duration", 0)),
        "embedded_captions_readable": all(c.text in extracted for c in captions),
        "extracted_caption_text": extracted.strip()[:500],
    }


def render_playable_short(
    out_path: str,
    captions: list[Caption],
    rights: RightsReference | None,
    duration_s: float = 5.0,
) -> dict:
    """Render a playable subtitle-first MP4 from synthetic footage.

    Source: ffmpeg testsrc2 video + a synthetic two-tone soundtrack standing
    in for the permitted original dance/music audio. The render burns the
    captions into the video, embeds them as a mov_text track, and
    stream-copies the original audio untouched (no narration added, no
    replacement, no mix-in -- proven by identical audio stream hashes).
    Missing rights blocks the render. Publisher stays mocked; nothing is
    uploaded.
    """
    if rights is None:
        raise RightsMissingError("missing rights reference: export blocked")
    rights.validate()
    if not captions:
        raise ValueError("subtitle-first render requires captions")
    review = review_caption_timing(captions, duration_s)
    bad = [r for r in review if not r["ok"]]
    if bad:
        raise ValueError(f"caption timing review failed: {bad}")
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        raise RuntimeError("ffmpeg/ffprobe required for playable render")

    with tempfile.TemporaryDirectory() as td:
        source = os.path.join(td, "source.mp4")
        srt = os.path.join(td, "captions.srt")
        with open(srt, "w", encoding="utf-8") as f:
            f.write(_srt(captions))
        # Synthetic permitted footage + synthetic original soundtrack.
        r = _run([
            "ffmpeg", "-v", "error", "-y",
            "-f", "lavfi", "-i",
            f"testsrc2=size=720x1280:rate=30:duration={duration_s}",
            "-f", "lavfi", "-i",
            f"sine=frequency=440:sample_rate=48000:duration={duration_s}",
            "-f", "lavfi", "-i",
            f"sine=frequency=660:sample_rate=48000:duration={duration_s}",
            "-filter_complex", "[1:a][2:a]amix=inputs=2:duration=first[a]",
            "-map", "0:v", "-map", "[a]",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
            "-shortest", source])
        if r.returncode != 0:
            raise RuntimeError(f"source generation failed: {r.stderr[:300]}")
        source_audio_hash = _audio_streamhash(source)
        # Burn captions in, embed them, stream-copy original audio as-is.
        r = _run([
            "ffmpeg", "-v", "error", "-y", "-i", source, "-i", srt,
            "-filter_complex",
            f"[0:v]subtitles='{srt}':force_style="
            "'FontSize=28,PrimaryColour=&HFFFFFF,Outline=2'[v]",
            "-map", "[v]", "-map", "0:a", "-map", "1:s",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-c:s", "mov_text",
            "-metadata:s:s:0", "language=eng", out_path])
        if r.returncode != 0:
            raise RuntimeError(f"playable render failed: {r.stderr[:300]}")
        output_audio_hash = _audio_streamhash(out_path)

    check = verify_playable(out_path, captions)
    data = open(out_path, "rb").read()
    evidence = {
        "playable_mp4": True,
        "render_path": out_path,
        "render_bytes": len(data),
        "render_sha256": hashlib.sha256(data).hexdigest(),
        "rights_reference": {
            "clip_id": rights.clip_id,
            "licence": rights.licence,
            "soundtrack_licence": rights.soundtrack_licence,
        },
        "caption_timing_review": review,
        "captions_burned_in": True,
        "audio_comparison": {
            "source_audio_stream_sha256": source_audio_hash,
            "output_audio_stream_sha256": output_audio_hash,
            "identical": source_audio_hash == output_audio_hash,
            "narration_added": False,
            "audio_replaced_or_mixed": False,
            "method": "ffmpeg streamhash (sha256) of actual audio packets; "
                      "audio stream-copied, never re-encoded",
        },
        "narration_added": False,
        "verification": check,
    }
    assert evidence["audio_comparison"]["identical"], "audio stream changed"
    assert check["playable_decode_ok"], "render does not decode/play"
    assert check["embedded_captions_readable"], "captions not readable"
    return evidence
