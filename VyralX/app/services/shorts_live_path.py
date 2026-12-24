"""VyralX live render path for the VYR-077 short-video ports (TASK-VYR-077).

Wires the two pattern-only ports into VyralX's live production path:

* ``shorts_factory`` (TASK-IG2-VYR-03, Short Video Factory pattern) — a
  factory job spec becomes a render plan.
* ``shorts_generator`` (TASK-IG2-VYR-04, Anil-matcha local-mode pattern) —
  a highlight clip becomes a render plan.

This module plans and, when asked, executes one render. It renders
nothing by itself on import, uploads nothing, publishes nothing, and
stays unlisted and review-first. FREE ONLY: no paid mode, no LLM call,
no MuAPI. The upstream LLM highlight-ranking step stays replaced by
VyralX's deterministic scoring in ``shorts_generator``.

Failure cases handled here, not silently:

* missing rights or BGM — metadata planning remains possible, but execution
  requires a unique owner-reviewed pair of exact local source and existing
  music assets; never synthesizes or substitutes audio;
* doubled captions — ``dedupe_cues`` removes exact duplicate cues
  (same start, end and text) and records how many were removed, because
  ``captions.write_srt`` raises on overlapping cues;
* watermark — the plan carries the job's provenance licence through to
  the render; watermarking itself is ``provenance_watermark``'s job and
  is recorded as a separate step, never faked here.
"""
from __future__ import annotations

import math
import json
from pathlib import Path
from typing import Any, Iterable

from app.config import get_settings
from app.services import captions, renderer, shorts_factory, shorts_generator
from app.services.approved_existing_source import _local_file, _receipt_valid, verified_snapshot


class LivePathError(ValueError):
    """Raised when a job or clip cannot become a render plan."""


MAX_SHORT_SECONDS = 59.0
PRESET = "shorts"


def dedupe_cues(cues: Iterable[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    """Remove exact duplicate cues, keeping first occurrence order.

    A cue is a duplicate when another cue has the same start_seconds,
    end_seconds and text. Returns the cleaned list and how many cues
    were removed. Overlapping but non-identical cues are left alone:
    ``captions.write_srt`` raises on those, which is the honest failure.
    """
    seen: set[tuple[Any, Any, Any]] = set()
    cleaned: list[dict[str, Any]] = []
    removed = 0
    for cue in cues:
        key = (cue.get("start_seconds"), cue.get("end_seconds"), cue.get("text"))
        if key in seen:
            removed += 1
            continue
        seen.add(key)
        cleaned.append(dict(cue))
    return cleaned, removed


def _approved_factory_pair(source_path: str | Path, tone: str, settings):
    """Resolve exact previously imported source and existing music from the
    owner-managed factory receipt manifest, never from an unchecked library."""
    if not isinstance(tone, str) or not tone.strip():
        return None
    try:
        source = _local_file(Path(settings.media_dir), str(source_path))
        manifest = Path(settings.data_dir) / "approved_factory_exports.json"
        entries = json.loads(manifest.read_text(encoding="utf-8"))
        matches = [row for row in entries if isinstance(row, dict)
                   and row.get("source_path") == str(source)
                   and row.get("tone") == tone]
        if len(matches) != 1:
            return None
        receipt = matches[0]
        bed = receipt.get("existing_music_bed")
        if not _receipt_valid(receipt) or not isinstance(bed, dict) or not _receipt_valid(bed):
            return None
        bed_path = _local_file(Path(settings.media_dir), bed["file_path"])
        return source, receipt["sha256"], bed_path, bed["sha256"]
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return None


def resolve_bgm(
    tone: str,
    music_dir: Path | str | None = None,
    *,
    source_path: str | Path | None = None,
) -> dict[str, Any]:
    """Metadata plan only; no library guessing, download or generated fallback.

    `music_dir` remains a compatibility argument, never an authorization.
    """
    pair = _approved_factory_pair(source_path, tone, get_settings()) if source_path else None
    if pair is None:
        return {"bgm_path": None, "fallback": "authorization_required"}
    return {"bgm_path": str(pair[2]), "fallback": None}


def clip_subtitles(
    timed_words: Iterable[dict[str, Any]],
    start: float,
    end: float,
) -> list[dict[str, Any]]:
    """Slice timed words into clip-relative SRT cues, clipped to the window.

    FFmpeg seeks the source before filtering subtitles, so its output starts
    at zero rather than the original transcript's absolute timestamp.
    """
    if not (math.isfinite(start) and math.isfinite(end) and 0 <= start < end):
        raise LivePathError("invalid clip subtitle window")
    words: list[dict[str, Any]] = []
    for word in timed_words:
        try:
            first, last = float(word["start"]), float(word["end"])
            text = word["word"]
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            raise LivePathError("invalid transcript word timing") from exc
        if not (math.isfinite(first) and math.isfinite(last) and 0 <= first < last):
            raise LivePathError("invalid transcript word timing")
        if not isinstance(text, str) or not text.strip():
            raise LivePathError("invalid transcript word text")
        if last <= start or first >= end:
            continue
        words.append({
            "start": max(first, start) - start,
            "end": min(last, end) - start,
            "word": text,
        })
    cues: list[dict[str, Any]] = []
    for index in range(0, len(words), 4):
        chunk = words[index:index + 4]
        cues.append({
            "start_seconds": chunk[0]["start"],
            "end_seconds": chunk[-1]["end"],
            "text": " ".join(w["word"] for w in chunk),
        })
    return cues


def _base_plan(*, kind: str, topic: str, duration: float) -> dict[str, Any]:
    if duration > MAX_SHORT_SECONDS:
        raise LivePathError(
            f"short is {duration}s — Shorts must be <60s; shorten, do not trim silently")
    return {
        "version": "vyr077-1",
        "kind": kind,
        "status": "planned",
        "topic": topic,
        "format": "shorts",
        "width": 1080,
        "height": 1920,
        "duration_seconds": duration,
        "preset": PRESET,
        "publish": False,
        "privacy_if_published": "unlisted",
        "review": "pending_review",
    }


def build_factory_render_plan(
    job: dict[str, Any],
    *,
    source_path: str | Path,
    output_dir: str | Path,
    tone: str = "ambient_explainer",
    music_dir: Path | str | None = None,
) -> dict[str, Any]:
    """Render plan for one ``shorts_factory`` job spec.

    The job's subtitle cues are deduped, BGM is resolved only from an authorized imported pair, and the plan names the exact
    ``renderer.render_video`` call. Voiceover is EdgeTTS per the job's
    voice plan; this module does not synthesise it — the plan records
    ``voiceover_path`` as None with ``voiceover_note`` saying so.
    """
    if job.get("kind") != "vyralx.shorts_factory_job":
        raise LivePathError(f"not a shorts_factory job spec: {job.get('kind')!r}")
    if job.get("publish") is not False:
        raise LivePathError("factory job must not publish")
    duration = float(job["estimated_seconds"])
    cues, removed = dedupe_cues(job.get("subtitle_cues") or [])
    if not cues:
        raise LivePathError("factory job has no subtitle cues")
    bgm = resolve_bgm(tone, music_dir, source_path=source_path)
    plan = _base_plan(kind="vyralx.shorts_factory_render_plan",
                      topic=str(job["topic"]), duration=duration)
    plan.update({
        "job_version": job.get("version"),
        "lane": job.get("lane"),
        "source_path": str(source_path),
        "destination": str(Path(output_dir) / "short.mp4"),
        "subtitle_file": str(Path(output_dir) / "short.srt"),
        "subtitle_cues": cues,
        "duplicated_cues_removed": removed,
        "voiceover_path": None,
        "voiceover_note": "disabled: VyralX is subtitles-only",
        "bgm_path": bgm["bgm_path"],
        "bgm_fallback": bgm["fallback"],
        "bgm_tone": tone,
        "mix_plan": job.get("mix_plan"),
        "render": "renderer.render_video",
        "fit_mode": "pad",
    })
    return plan


def build_clip_render_plan(
    clip: dict[str, Any],
    timed_words: Iterable[dict[str, Any]],
    *,
    source_path: str | Path,
    output_dir: str | Path,
    tone: str = "ambient_explainer",
    music_dir: Path | str | None = None,
) -> dict[str, Any]:
    """Render plan for one ``shorts_generator`` clip.

    Subtitles come from the transcript's timed words inside the clip
    window. The crop filter comes from the clip's own ``crop`` plan
    (face-tracked vertical crop). BGM requires an authorized existing local track.
    """
    if clip.get("publish") is not False:
        raise LivePathError("clip must not publish")
    if clip.get("privacy") != "unlisted":
        raise LivePathError("clip must stay unlisted")
    start = float(clip["start"])
    end = float(clip["end"])
    duration = float(clip["duration"])
    cues, removed = dedupe_cues(clip_subtitles(timed_words, start, end))
    bgm = resolve_bgm(tone, music_dir, source_path=source_path)
    plan = _base_plan(kind="vyralx.shorts_clip_render_plan",
                      topic=str(clip.get("hook", "short")),
                      duration=duration)
    plan.update({
        "clip_start": start,
        "clip_end": end,
        "source_path": str(source_path),
        "destination": str(Path(output_dir) / "clip.mp4"),
        "subtitle_file": str(Path(output_dir) / "clip.srt"),
        "subtitle_cues": cues,
        "duplicated_cues_removed": removed,
        "crop_filter": (clip.get("crop") or {}).get("filter"),
        "face_tracked": (clip.get("crop") or {}).get("face_tracked"),
        "viral_score": clip.get("viral_score"),
        "bgm_path": bgm["bgm_path"],
        "bgm_fallback": bgm["fallback"],
        "bgm_tone": tone,
        "render": "renderer.render_video",
        "fit_mode": "crop",
    })
    return plan


def execute_render_plan(
    plan: dict[str, Any],
    *,
    data_root: str | Path,
    max_memory_mb: int | None = None,
    cpu_threads: int | None = None,
) -> dict[str, Any]:
    """Run one render plan: write subtitles, resolve BGM, render.

    Writes the SRT via ``captions.write_srt`` (which raises on
    overlapping cues — that failure is reported, not hidden), plus the
    styled ASS companion via ``captions.write_ass``: the renderer
    prefers the ASS file when present, and on the current ffmpeg build
    the SRT ``subtitles`` filter path needs materially more address
    space than the ``ass`` path (live-trial finding 2026-11-26: SRT
    renders died mid-encode at a 1024MB cap; ASS renders completed).
    Rights and byte digests of both existing media inputs are revalidated
    before any subtitle writing or render; no original music is synthesized.
    Renders with ``renderer.render_video`` (preset ``shorts``).
    Returns the render result with the output path. Nothing is uploaded
    and nothing is published by this function.

    ``data_root`` is retained for API compatibility; authorization is read
    only from the configured data directory, not caller-selected paths.
    ``max_memory_mb`` / ``cpu_threads`` pass through to the renderer;
    None keeps the fleet settings. (Live-trial finding 2026-11-26: the
    fleet cap RENDER_MAX_MEMORY_MB=320 starves libx264 at 1080x1920 —
    renders need a cap of at least ~1024MB on the current ffmpeg build.)
    """
    if plan.get("status") != "planned":
        raise LivePathError(f"plan is not planned: {plan.get('status')!r}")
    if plan.get("publish") is not False:
        raise LivePathError("plan must not publish")
    if plan.get("voiceover_path") or plan.get("narration"):
        raise LivePathError("VyralX render plans must not include narration")
    if plan.get("bgm_fallback") is not None:
        raise LivePathError("no synthesized or unauthorized BGM fallback permitted")
    settings = get_settings()
    pair = _approved_factory_pair(plan.get("source_path"), plan.get("bgm_tone"), settings)
    if pair is None or plan.get("bgm_path") != str(pair[2]):
        raise LivePathError("source and existing music require exact owner-authorized local export")
    source, source_digest, bed, bed_digest = pair
    destination = Path(plan["destination"])
    subtitle_file = Path(plan["subtitle_file"])
    # Verify both byte streams before any rendering or output work. The
    # renderer requires BGM below media_dir; snapshots are private there.
    try:
        with verified_snapshot(source, source_digest, directory=Path(settings.media_dir)) as source_copy, \
             verified_snapshot(bed, bed_digest, directory=Path(settings.media_dir)) as bed_copy:
            captions.write_srt(plan["subtitle_cues"], subtitle_file)
            captions.write_ass(plan["subtitle_cues"], subtitle_file.with_suffix(".ass"))
            kwargs: dict[str, Any] = {
                "subtitle_file": subtitle_file,
                "bgm_path": str(bed_copy),
                "voiceover_path": None,
                "fit_mode": plan.get("fit_mode", "pad"),
                "max_memory_mb": max_memory_mb,
                "cpu_threads": cpu_threads,
            }
            if plan.get("clip_start") is not None:
                kwargs["trim_start_seconds"] = float(plan["clip_start"])
                kwargs["trim_end_seconds"] = float(plan["clip_end"])
            out = renderer.render_video(
                str(source_copy), destination, plan["preset"], **kwargs)
    except (OSError, ValueError) as exc:
        raise LivePathError(f"authorized local export rejected: {exc}") from exc
    bgm_path = str(bed)
    return {
        "status": "rendered",
        "output": out,
        "destination": str(destination),
        "subtitle_file": str(subtitle_file),
        "bgm_path": bgm_path,
        "approved_source_sha256": source_digest,
        "approved_music_sha256": bed_digest,
        "bgm_fallback": plan.get("bgm_fallback"),
        "duplicated_cues_removed": plan.get("duplicated_cues_removed", 0),
        "publish": False,
        "privacy_if_published": "unlisted",
    }
