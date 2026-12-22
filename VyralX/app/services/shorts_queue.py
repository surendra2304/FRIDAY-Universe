"""Shared queue intake for manually and automatically selected existing Shorts."""
import json
import math
from pathlib import Path

from fastapi import HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.models import Asset, RenderJob, Source
from app.schemas import CaptionSegment
from app.services.media_digest import stream_sha256
from app.services.remix_caption_style import validate_remix_cues
from app.services.audio_mixer import RemixMusicMood
from app.services.rights import source_is_publishable
from app.services.viral_repurposer import youtube_video_id


class ExistingShortRemixRequest(BaseModel):
    video_id: str = Field(pattern=r"^[A-Za-z0-9_-]{11}$")
    asset_id: int = Field(gt=0)
    trim_start_seconds: float = Field(default=0, ge=0, allow_inf_nan=False)
    trim_end_seconds: float = Field(gt=0, allow_inf_nan=False)
    subtitle_segments: list[CaptionSegment] = Field(default_factory=list, max_length=100)
    bgm_mood: RemixMusicMood = "auto"


def enqueue_existing_short_remix(payload: ExistingShortRemixRequest, db: Session, settings, *, vetted_review=None):
    asset = db.get(Asset, payload.asset_id)
    if asset is None:
        raise HTTPException(404, "Import a permission-cleared copy before editing")
    source = db.get(Source, asset.source_id) if asset.source_id else None
    if (
        source is None or not asset.rights_verified or not source_is_publishable(source)
        or youtube_video_id(source.source_url) != payload.video_id
    ):
        raise HTTPException(403, "Verified reuse evidence must match this exact YouTube video")
    if not 0 < asset.width < asset.height or not 0 < asset.duration_seconds < 60:
        raise HTTPException(422, "The imported source must be a verified vertical clip under 60 seconds")
    length = payload.trim_end_seconds - payload.trim_start_seconds
    if (
        not 0 < length < 60 or length > settings.max_render_seconds
        or payload.trim_end_seconds > asset.duration_seconds + 0.05
    ):
        raise HTTPException(422, "The trim must fit the imported clip and configured render limit")
    previous_end = 0
    for cue in payload.subtitle_segments:
        if not math.isfinite(cue.start_seconds) or not math.isfinite(cue.end_seconds):
            raise HTTPException(422, "Caption times must be finite")
        start, end = round(cue.start_seconds * 100), round(cue.end_seconds * 100)
        if not cue.text.strip() or start < previous_end or end <= start or cue.end_seconds > length:
            raise HTTPException(422, "Captions must be nonblank, ordered, and fit the trimmed clip")
        previous_end = end
    if payload.subtitle_segments:
        try:
            validate_remix_cues([cue.model_dump(mode="json") for cue in payload.subtitle_segments])
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None
    input_path = Path(asset.file_path)
    try:
        if not 0 < input_path.stat().st_size <= settings.max_upload_mb * 1024 * 1024:
            raise ValueError("Source size is outside the upload limit")
        with input_path.open("rb") as stream:
            input_digest = stream_sha256(stream)
    except (OSError, ValueError):
        raise HTTPException(409, "The imported source cannot be verified; import the approved file again") from None
    if vetted_review is not None and input_digest != vetted_review["source_sha256"]:
        raise HTTPException(409, "Approved source bytes changed before queueing; review again")
    options = payload.model_dump(mode="json", exclude={"asset_id", "video_id"})
    options.update(remix_source_video_id=payload.video_id, source_video_id=payload.video_id,
                   remix_source_sha256=input_digest, edit_mode="subtitle_only", fit_mode="pad")
    if vetted_review is not None:
        options.update(remix_vetted_review=vetted_review, remix_preview_only=True)
    job = RenderJob(asset_id=asset.id, preset="shorts", status="queued", options_json=json.dumps(options))
    db.add(job)
    db.commit()
    db.refresh(job)
    return {"job_id": job.id, "status": job.status, "review_required": True, "uploaded": False}

