"""UTP-010: render one reviewable subtitle-first short (offline fixture).

Subtitle-first means the captions carry the message: no narration track is
added, and the clip's original audio (dance/music) is carried through
byte-for-byte -- no replacement, no mix-in. Export to the (mock) publishing
stage is blocked when the rights reference is missing, and the mock
publisher accepts only the exact reviewed file (by SHA-256), rejecting any
substitute. No real publication and no account credentials are involved.
"""
from __future__ import annotations

import hashlib
import json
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
