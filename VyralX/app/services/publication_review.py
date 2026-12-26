"""Owner review proofs for the exact bytes, metadata and source grants.

Receipts live in the shared, service-private data directory. The approval
timestamp is the immutable attempt key; no database schema change is needed.
A missing, malformed or stale receipt can never authorize a network upload.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import hmac
import io
import json
import os
from pathlib import Path
import re
import stat
import tempfile


class ReviewBindingError(ValueError):
    """A review cannot authorize this exact media and metadata."""


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def _digest(value):
    return hashlib.sha256(_canonical(value)).hexdigest()


def _sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


@contextmanager
def _open_directory(path: Path):
    """Do not follow a symlink in any component of a publication path."""
    path = path.absolute()
    if ".." in path.parts or not hasattr(os, "O_NOFOLLOW") or os.open not in os.supports_dir_fd:
        raise ReviewBindingError("Safe publication file open unavailable")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(path.anchor, flags)
    try:
        for component in path.parts[1:]:
            child = os.open(component, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


@contextmanager
def _regular_file(path: Path):
    if not path.name or ".." in path.parts:
        raise ReviewBindingError("Invalid publication path")
    try:
        with _open_directory(path.parent) as directory:
            fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                         dir_fd=directory)
            with os.fdopen(fd, "rb") as handle:
                if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
                    raise ReviewBindingError("Publication input is not a regular file")
                yield handle
    except OSError as exc:
        raise ReviewBindingError("Publication input is unsafe or unreadable") from exc


def _identity(handle):
    s = os.fstat(handle.fileno())
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns


def _read_exact(path: Path, target=None, *, max_bytes=None):
    with _regular_file(path) as handle:
        identity = _identity(handle)
        if identity[2] <= 0:
            raise ReviewBindingError("Publication input is empty")
        if max_bytes is not None and identity[2] > max_bytes:
            raise ReviewBindingError("Review image exceeds the size limit")
        digest = hashlib.sha256()
        size = 0
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            size += len(chunk)
            if size > identity[2]:
                raise ReviewBindingError("Publication input changed while reading")
            digest.update(chunk)
            if target is not None:
                target.write(chunk)
        if size != identity[2] or _identity(handle) != identity:
            raise ReviewBindingError("Publication input changed while reading")
        return digest.hexdigest(), size


def _time(value):
    if value is None:
        return ""
    if not isinstance(value, datetime):
        raise ReviewBindingError("Approval or source review time is ambiguous")
    if value.tzinfo is None or value.utcoffset() is None:
        raise ReviewBindingError("Approval or source review time is ambiguous")
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds")


def reviewed_thumbnail_bytes(job, settings, expected_sha256=None):
    """Read only a bounded, regular thumbnail beneath VyralX's render directory."""
    value = str(getattr(job, "thumbnail_path", "") or "").strip()
    if not value:
        return None, None
    path = Path(value).absolute()
    root = Path(settings.render_dir).absolute()
    if root not in path.parents or path.suffix.lower() not in {".jpg", ".jpeg"}:
        raise ReviewBindingError("Thumbnail is outside the review media directory or not JPEG")
    buffer = io.BytesIO()
    digest, _ = _read_exact(path, buffer, max_bytes=2 * 1024 * 1024)
    body = buffer.getvalue()
    if not body.startswith(b"\xff\xd8"):
        raise ReviewBindingError("Review thumbnail is not JPEG")
    if expected_sha256 is not None and (
        not _sha(expected_sha256) or not hmac.compare_digest(expected_sha256, digest)
    ):
        raise ReviewBindingError("Thumbnail bytes changed after review")
    return body, digest


def review_descriptor(job, render, render_sources, settings):
    if not render or render.status != "completed" or render.asset_id != job.asset_id or render.id != job.render_job_id:
        raise ReviewBindingError("Selected completed render is unavailable")
    path = Path(render.output_path).absolute()
    root = Path(settings.render_dir).absolute()
    if root not in path.parents or ".." in path.parts:
        raise ReviewBindingError("Selected render is outside the review media directory")
    file_sha256, file_size = _read_exact(path)
    try:
        tags = json.loads(job.tags_json or "[]")
        options = json.loads(render.options_json or "{}")
    except (TypeError, ValueError) as exc:
        raise ReviewBindingError("Malformed publish metadata or render options") from exc
    if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags) or not isinstance(options, dict):
        raise ReviewBindingError("Malformed publish metadata or render options")
    options = dict(options)
    options.pop("public_publish_qa", None)  # generated by worker after review, never user input
    _, thumb_sha = reviewed_thumbnail_bytes(job, settings)
    metadata = {
        "title": job.title,
        "description": job.description or "",
        "tags": tags,
        "privacy_status": job.privacy_status,
        "category_id": getattr(job, "category_id", "") or settings.youtube_category_id,
        "scheduled_at": job.scheduled_at or "",
        "default_language": str(getattr(settings, "youtube_default_language", "") or "").strip(),
        "thumbnail_sha256": thumb_sha,
    }
    grants = []
    for asset, source in render_sources:
        if not asset.rights_verified or not source.rights_verified:
            raise ReviewBindingError("Source rights are no longer verified")
        grants.append({
            "asset_id": asset.id, "source_id": source.id, "source_url": source.source_url,
            "platform": source.platform, "creator": source.creator, "title": source.title,
            "license": source.license_name, "permission_reference": source.permission_reference,
            "rights_notes": source.notes, "source_status": source.status,
            "repeat_use_allowed": bool(source.repeat_use_allowed),
            "repeat_use_reviewed_at": _time(source.repeat_use_reviewed_at),
            "repeat_use_review_notes": source.repeat_use_review_notes,
        })
    if not grants:
        raise ReviewBindingError("No verified source grants")
    descriptor = {
        "version": 1, "job_id": job.id, "render_job_id": render.id,
        "asset_id": job.asset_id, "file_sha256": file_sha256, "file_size": file_size,
        "metadata": metadata, "source_grants": grants, "render_options_sha256": _digest(options),
    }
    descriptor["review_sha256"] = _digest(descriptor)
    return descriptor


@contextmanager
def _receipt_directory(settings, *, create=False):
    try:
        with _open_directory(Path(settings.data_dir)) as base:
            if create:
                try:
                    os.mkdir("publish-review-receipts", 0o700, dir_fd=base)
                except FileExistsError:
                    pass
            fd = os.open("publish-review-receipts", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                         dir_fd=base)
            try:
                info = os.fstat(fd)
                if info.st_uid != os.geteuid() or info.st_mode & 0o077:
                    raise ReviewBindingError("Approval receipt directory is not service-private")
                yield fd
            finally:
                os.close(fd)
    except OSError as exc:
        raise ReviewBindingError("Approval receipt storage unavailable") from exc


def _receipt_name(job_id, approved_at):
    if isinstance(job_id, bool) or not isinstance(job_id, int) or job_id <= 0 or approved_at is None:
        raise ReviewBindingError("Missing explicit owner approval")
    return f"{job_id}-{_digest(_time(approved_at))}.json"


def _validate_descriptor_digest(descriptor):
    if not isinstance(descriptor, dict):
        raise ReviewBindingError("Missing exact owner review descriptor")
    payload = dict(descriptor)
    digest = payload.pop("review_sha256", None)
    try:
        canonical_digest = _digest(payload)
    except (TypeError, ValueError) as exc:
        raise ReviewBindingError("Invalid owner review descriptor") from exc
    if not _sha(digest) or not hmac.compare_digest(canonical_digest, digest):
        raise ReviewBindingError("Owner review descriptor digest mismatch")
    job_id = descriptor.get("job_id")
    if isinstance(job_id, bool) or not isinstance(job_id, int) or job_id <= 0:
        raise ReviewBindingError("Invalid owner review descriptor")


def record_approval(settings, descriptor, approved_at):
    """Write once before committing the database approval CAS."""
    _validate_descriptor_digest(descriptor)
    name = _receipt_name(descriptor["job_id"], approved_at)
    payload = _canonical({
        "version": 1, "job_id": descriptor["job_id"], "approved_at": _time(approved_at),
        "review_sha256": descriptor["review_sha256"],
    })
    with _receipt_directory(settings, create=True) as directory:
        try:
            fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o600, dir_fd=directory)
        except FileExistsError as exc:
            raise ReviewBindingError(
                "Approval receipt already recorded for this attempt") from exc
        except OSError as exc:
            raise ReviewBindingError(
                "Approval receipt storage unavailable") from exc
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.fsync(directory)


def validate_approval(settings, descriptor, approved_at):
    _validate_descriptor_digest(descriptor)
    name = _receipt_name(descriptor["job_id"], approved_at)
    expected = _canonical({
        "version": 1, "job_id": descriptor["job_id"], "approved_at": _time(approved_at),
        "review_sha256": descriptor["review_sha256"],
    })
    with _receipt_directory(settings) as directory:
        try:
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        except OSError as exc:
            raise ReviewBindingError(
                "Reviewed media, metadata or source grants changed") from exc
        with os.fdopen(fd, "rb") as handle:
            info = os.fstat(handle.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
                raise ReviewBindingError("Approval receipt is not service-private")
            payload = handle.read(4096)
    if not hmac.compare_digest(expected, payload):
        raise ReviewBindingError("Reviewed media, metadata or source grants changed")


@contextmanager
def verified_media_snapshot(path, expected_sha256, *, named=False):
    """Stream the approved bytes into a private file before QA or any network call."""
    if not _sha(expected_sha256):
        raise ReviewBindingError("Exact owner-reviewed media digest is required")
    with tempfile.TemporaryDirectory(prefix="vyralx-reviewed-") as stage:
        filename = Path(stage) / ("render" + (Path(path).suffix.lower() or ".bin"))
        with filename.open("x+b") as handle:
            digest, size = _read_exact(Path(path), handle)
            if not hmac.compare_digest(digest, expected_sha256):
                raise ReviewBindingError("Render bytes do not match owner review")
            handle.flush()
            handle.seek(0)
            yield str(filename) if named else handle
