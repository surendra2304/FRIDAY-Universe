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
import hashlib
import os
import stat
import tempfile
from pathlib import Path
from typing import Any, Callable, Iterable

from app.config import get_settings
from app.services import captions, renderer, shorts_factory, shorts_generator
from app.services.approved_existing_source import (
    _local_file, _read_approved_manifest, _receipt_valid, verified_snapshot,
)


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
        entries = _read_approved_manifest(manifest)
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
        # Exact grant metadata matters even when the approved byte streams
        # stay identical (permission references and licence obligations may change).
        grant_sha256 = hashlib.sha256(json.dumps(
            receipt, sort_keys=True, separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")).hexdigest()
        return source, receipt["sha256"], bed_path, bed["sha256"], grant_sha256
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


def _review_paths(plan: dict[str, Any], render_root: Path) -> tuple[Path, Path, Path, Path]:
    """Only new, matching output files below the configured render root."""
    try:
        destination = Path(plan["destination"]).absolute()
        subtitle = Path(plan["subtitle_file"]).absolute()
        if destination.suffix.lower() != ".mp4" or subtitle != destination.with_suffix(".srt"):
            raise ValueError("review output/sidecar names do not match")
        paths = (destination, subtitle, subtitle.with_suffix(".ass"), destination.with_suffix(".review.json"))
        for path in paths:
            if render_root not in path.resolve().parents:
                raise ValueError("review output escapes configured render directory")
            if os.path.lexists(path):
                raise ValueError("review output already exists; select a new output")
            # Never follow a caller-selected symlink for a writable output.
            parent = path.parent
            while parent != render_root and render_root in parent.resolve().parents:
                if parent.is_symlink():
                    raise ValueError("review output parent is a symlink")
                parent = parent.parent
            if path != path.resolve():
                raise ValueError("review output path is not canonical")
        return paths
    except (KeyError, TypeError, OSError, ValueError, RuntimeError) as exc:
        raise LivePathError("invalid or existing local review destination") from exc


def _file_receipt(path: Path) -> dict[str, Any]:
    """Seal a nonempty regular file using the shared no-follow identity guard."""
    from app.services.youtube import _hash_render_identity

    digest, identity = _hash_render_identity(path)
    if identity[2] <= 0:
        raise ValueError("review artifact is missing or empty")
    return {"sha256": digest, "bytes": identity[2]}


def _commit_review_files(
    staged: tuple[Path, ...], final: tuple[Path, ...], *, render_root: Path,
    validate_grant: Callable[[], None] | None = None,
) -> None:
    """No-clobber installation with the review receipt linked last.

    Failed attempts remove only links this attempt created, preserving
    earlier files or any replacement. A crash before the final receipt is
    not a completed review export and a repeated name is refused.
    """
    from app.services.youtube import _open_parent_nofollow

    parent = final[0].parent
    relative = parent.relative_to(render_root)
    if ".." in relative.parts or any(target.parent != parent for target in final):
        raise ValueError("review destination parent changed")
    # Create/open nested destination directories relative to retained
    # no-follow directory descriptors, never through caller pathnames.
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with _open_parent_nofollow(render_root / ".review-root") as root_fd:
        directory = os.dup(root_fd)
    installed = []
    try:
        for part in relative.parts:
            try:
                os.mkdir(part, mode=0o700, dir_fd=directory)
            except FileExistsError:
                pass
            child = os.open(part, flags, dir_fd=directory)
            os.close(directory)
            directory = child
        for source, target in zip(staged, final):
            # The review receipt is last. A valid grant at render completion
            # is not continuing authority during later hash/fsync work.
            if target == final[-1] and validate_grant is not None:
                validate_grant()
            with _open_parent_nofollow(source) as source_dir:
                original = os.stat(source.name, dir_fd=source_dir, follow_symlinks=False)
                if not stat.S_ISREG(original.st_mode):
                    raise ValueError("review staging file is not regular")
                os.link(source.name, target.name, src_dir_fd=source_dir,
                        dst_dir_fd=directory, follow_symlinks=False)
                installed.append((target.name, original.st_dev, original.st_ino))
        # The held descriptor may have been renamed away from its canonical
        # path. Do not report a review destination that no longer points to it.
        with _open_parent_nofollow(final[0]) as observed:
            actual = os.fstat(directory)
            named = os.fstat(observed)
            if (actual.st_dev, actual.st_ino) != (named.st_dev, named.st_ino):
                raise ValueError("review destination directory changed")
        os.fsync(directory)
        if validate_grant is not None:
            # Recheck after persistence while attempt-owned rollback is still
            # possible. This proves only the observed review boundary, not
            # continuing authorization or publication approval.
            validate_grant()
    except BaseException:
        for name, device, inode in reversed(installed):
            try:
                current = os.stat(name, dir_fd=directory, follow_symlinks=False)
                if (current.st_dev, current.st_ino) == (device, inode):
                    os.unlink(name, dir_fd=directory)
            except OSError:
                pass
        try:
            os.fsync(directory)
        except OSError:
            pass
        raise
    finally:
        os.close(directory)


def verify_factory_review_artifact(
    receipt_path: str | Path, *, expected_receipt_sha256: str,
) -> dict[str, Any]:
    """Recheck a previously returned byte receipt before human review.

    This is local byte integrity only, not visual/audio quality, approval
    or publish authorization. The expected receipt digest must come from
    the original render result rather than the mutable receipt itself.
    """
    try:
        root = Path(get_settings().render_dir).resolve()
        path = Path(receipt_path).absolute()
        if (
            root not in path.resolve().parents or path != path.resolve()
            or not path.name.endswith(".review.json")
            or not isinstance(expected_receipt_sha256, str)
            or len(expected_receipt_sha256) != 64
            or any(ch not in "0123456789abcdef" for ch in expected_receipt_sha256)
        ):
            raise ValueError("invalid review receipt")
        # Read once via a non-following descriptor, hash the exact bounded
        # bytes that will be parsed, never reopen a mutable receipt.
        from app.services.youtube import _open_regular_render, _render_identity

        with _open_regular_render(path) as stream:
            identity = _render_identity(stream)
            if not 0 < identity[2] <= 8192:
                raise ValueError("invalid receipt file")
            raw = stream.read(8193)
            if (len(raw) != identity[2] or len(raw) > 8192
                    or _render_identity(stream) != identity
                    or hashlib.sha256(raw).hexdigest() != expected_receipt_sha256):
                raise ValueError("receipt bytes changed")
            data = json.loads(raw)
        if (
            not isinstance(data, dict) or data.get("version") != 2
            or not isinstance(data.get("grant_sha256"), str)
            or len(data["grant_sha256"]) != 64
            or any(ch not in "0123456789abcdef" for ch in data["grant_sha256"])
            or data.get("status") != "pending_review"
            or data.get("published") is not False or data.get("quality_verified") is not False
        ):
            raise ValueError("invalid review receipt")
        stem = path.name[:-len(".review.json")]
        for key, extension in (("artifact", ".mp4"), ("subtitle_srt", ".srt"), ("subtitle_ass", ".ass")):
            payload = path.with_name(stem + extension)
            if root not in payload.resolve().parents or payload != payload.resolve():
                raise ValueError("review artifact path changed")
            if _file_receipt(payload) != data.get(key):
                raise ValueError("review artifact changed")
        return {"status": "pending_review", "artifact": data["artifact"],
                "grant_sha256": data["grant_sha256"],
                "quality_verified": False, "published": False}
    except (OSError, ValueError, RuntimeError, TypeError, KeyError) as exc:
        raise LivePathError("review receipt or local artifact bytes are unavailable or changed") from exc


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
    source, source_digest, bed, bed_digest, grant_digest = pair
    render_root = Path(settings.render_dir).resolve()
    destination, subtitle_file, ass_file, receipt_file = _review_paths(plan, render_root)
    # Verify both byte streams before any rendering or output work. Stage
    # privately; never hand caller-selected final paths to captions or FFmpeg.
    try:
        with verified_snapshot(source, source_digest, directory=Path(settings.media_dir)) as source_copy, \
             verified_snapshot(bed, bed_digest, directory=Path(settings.media_dir)) as bed_copy:
            render_root.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix=".vyralx-review-", dir=render_root) as staging:
                stage = Path(staging)
                staged_video = stage / destination.name
                staged_srt = stage / subtitle_file.name
                staged_ass = stage / ass_file.name
                staged_receipt = stage / receipt_file.name
                captions.write_srt(plan["subtitle_cues"], staged_srt)
                captions.write_ass(plan["subtitle_cues"], staged_ass)
                kwargs: dict[str, Any] = {
                    "subtitle_file": staged_srt,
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
                    str(source_copy), staged_video, plan["preset"], **kwargs)
                if Path(out).absolute() != staged_video:
                    raise ValueError("renderer returned a different artifact")
                # A review render may take minutes. Do not issue a receipt if
                # the owner revoked or replaced the exact source/bed grant meanwhile.
                def validate_grant():
                    if _approved_factory_pair(plan.get("source_path"), plan.get("bgm_tone"), settings) != pair:
                        raise ValueError("owner-approved source or music authorization changed during local review")
                validate_grant()
                artifact = _file_receipt(staged_video)
                receipt = {
                    "version": 2,
                    "status": "pending_review",
                    "artifact": artifact,
                    "subtitle_srt": _file_receipt(staged_srt),
                    "subtitle_ass": _file_receipt(staged_ass),
                    "source_sha256": source_digest,
                    "music_sha256": bed_digest,
                    "grant_sha256": grant_digest,
                    "quality_verified": False,
                    "published": False,
                }
                staged_receipt.write_text(json.dumps(receipt, sort_keys=True), encoding="utf-8")
                receipt_sha256 = _file_receipt(staged_receipt)["sha256"]
                for staged_file in (staged_srt, staged_ass, staged_video, staged_receipt):
                    staged_file.chmod(0o600)
                    with staged_file.open("rb") as persisted:
                        os.fsync(persisted.fileno())
                _commit_review_files(
                    (staged_srt, staged_ass, staged_video, staged_receipt),
                    (subtitle_file, ass_file, destination, receipt_file),
                    render_root=render_root, validate_grant=validate_grant,
                )
    except (OSError, ValueError, RuntimeError, TypeError) as exc:
        raise LivePathError("authorized local export failed; no review receipt issued") from exc
    bgm_path = str(bed)
    return {
        "status": "rendered",
        "output": str(destination),
        "artifact": artifact,
        "review_receipt": str(receipt_file),
        "review_receipt_sha256": receipt_sha256,
        "review_status": "pending_review",
        "quality_verified": False,
        "destination": str(destination),
        "subtitle_file": str(subtitle_file),
        "bgm_path": bgm_path,
        "approved_source_sha256": source_digest,
        "approved_music_sha256": bed_digest,
        "approved_grant_sha256": grant_digest,
        "bgm_fallback": plan.get("bgm_fallback"),
        "duplicated_cues_removed": plan.get("duplicated_cues_removed", 0),
        "publish": False,
        "privacy_if_published": "unlisted",
    }
