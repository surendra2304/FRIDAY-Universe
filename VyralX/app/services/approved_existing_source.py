"""Fail-closed rights check for owner-imported existing media.

The protected data directory manifest is written only after independent owner
review of both clip/audio rights and the permitted export; discovery metadata
or creator attribution never supplies permission.
"""
from __future__ import annotations

import hashlib
import json
import re
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace

from app.models import Asset, Source
from app.services import remix_flow

_ID = re.compile(r"[A-Za-z0-9_-]{11}\Z")
_SHA = re.compile(r"[0-9a-f]{64}\Z")
_LICENSES = {"owner-owned", "written commercial remix permission", "CC BY 4.0", "public domain"}
_ROUTE = "owner_uploaded_local_asset"


@dataclass(frozen=True)
class ApprovedExport:
    asset: Asset
    source: Source
    path: Path
    sha256: str
    provenance_id: str
    bed_path: Path
    bed_sha256: str
    grant_sha256: str = ""


def candidate_url(video_id: str) -> str | None:
    return f"https://www.youtube.com/watch?v={video_id}" if _ID.fullmatch(video_id) else None


def _local_file(root: Path, path: str) -> Path:
    root = root.resolve(strict=True)
    supplied = Path(path)
    if not supplied.is_absolute() or supplied.resolve(strict=True) != supplied:
        raise ValueError("asset path must be canonical and cannot traverse symlinks")
    if not supplied.is_relative_to(root) or not supplied.is_file():
        raise ValueError("asset must be a local imported file within media_dir")
    return supplied


def _permission(value: object) -> bool:
    return isinstance(value, str) and len(value.strip()) >= 12 and not any(
        word in value.lower() for word in ("operator policy", "operator-attested", "unknown", "placeholder")
    )


def _digest(value: object) -> bool:
    return isinstance(value, str) and _SHA.fullmatch(value) is not None


def _receipt_valid(receipt: dict) -> bool:
    return (
        receipt.get("owner_reviewed") is True
        and receipt.get("export_route") == _ROUTE
        and receipt.get("commercial_remix_authorized") is True
        and receipt.get("source_audio_authorized") is True
        and receipt.get("license_name") in _LICENSES
        and _permission(receipt.get("permission_reference"))
        and _digest(receipt.get("sha256"))
    )


_MAX_MANIFEST_BYTES = 4 * 1024 * 1024


def _unique_manifest_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate owner grant manifest field")
        result[key] = value
    return result


def _invalid_manifest_constant(value):
    raise ValueError("Invalid owner grant manifest constant")


def _read_approved_manifest(path: Path):
    """Read a bounded local owner receipt, with no path or JSON ambiguity."""
    from app.services.youtube import _open_regular_render, _render_identity

    with _open_regular_render(path) as handle:
        identity = _render_identity(handle)
        if not 0 < identity[2] <= _MAX_MANIFEST_BYTES:
            raise ValueError("Invalid owner grant manifest size")
        data = handle.read(_MAX_MANIFEST_BYTES + 1)
        if len(data) != identity[2] or _render_identity(handle) != identity:
            raise ValueError("Owner grant manifest changed during read")
    rows = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_manifest_object,
                      parse_constant=_invalid_manifest_constant)
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Owner grant manifest must be an array of objects")
    return rows


def resolve_approved_export(candidate, db, settings, *, refresh: bool = False) -> ApprovedExport | None:
    """Resolve exact source and asset identity; no network or generation."""
    try:
        url = candidate_url(str(candidate.video_id))
        if not url:
            return None
        manifest = Path(settings.data_dir) / "approved_existing_sources.json"
        raw = _read_approved_manifest(manifest)
        matches = [
            row for row in raw if isinstance(row, dict)
            and row.get("video_id") == candidate.video_id
            and row.get("source_url") == url
        ]
        if len(matches) != 1:
            return None
        receipt = matches[0]
        if not _receipt_valid(receipt) or type(receipt.get("asset_id")) is not int:
            return None
        fetch_options = {"populate_existing": True} if refresh else {}
        asset = db.get(Asset, receipt["asset_id"], **fetch_options)
        source = db.get(Source, asset.source_id, **fetch_options) if asset else None
        if (
            source is None or asset.rights_verified is not True
            or source.rights_verified is not True or source.status != "approved"
            or source.source_url != url or source.platform != "manual"
            or source.license_name != receipt["license_name"]
            or source.permission_reference != receipt["permission_reference"]
        ):
            return None
        records = [r for r in remix_flow.load_provenance() if r.source_page_url == url]
        if len(records) != 1:
            return None
        records[0].require_candidate()
        if records[0].license_name != source.license_name:
            return None
        bed = receipt.get("existing_music_bed")
        if not isinstance(bed, dict) or not _receipt_valid(bed):
            return None
        path = _local_file(Path(settings.media_dir), asset.file_path)
        bed_path = _local_file(Path(settings.media_dir), bed["file_path"])
        grant = {"receipt": receipt, "source_id": asset.source_id, "provenance": records[0].to_dict()}
        grant_sha256 = hashlib.sha256(json.dumps(grant, sort_keys=True, separators=(",", ":"),
                                                 allow_nan=False).encode("utf-8")).hexdigest()
        return ApprovedExport(asset, source, path, receipt["sha256"],
                              records[0].record_id, bed_path, bed["sha256"], grant_sha256)
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return None


def require_current_framed_grant(render, db, settings) -> None:
    """A pending review is not continuing authorization for source or audio.

    Re-resolve the exact selected owner grant at review/publish boundaries.
    Ordinary non-framed renders retain their existing separate rights gate.
    """
    try:
        opts = json.loads(getattr(render, "options_json", "{}") or "{}")
        if not isinstance(opts, dict):
            raise ValueError("invalid render options")
    except (TypeError, ValueError, AttributeError):
        raise ValueError("Stored render rights metadata is unavailable.") from None

    framed = (
        str(opts.get("edit_mode") or "").lower() in {"framed", "commentary", "subtitle_only"}
        or bool(opts.get("source_video_id"))
        or any(k in opts for k in ("approved_grant_sha256", "approved_source_sha256", "approved_music_sha256"))
        or Path(str(getattr(render, "output_path", "") or "")).name.startswith("framed-")
    )
    if not framed:
        return
    grant = opts.get("approved_grant_sha256")
    video_id = opts.get("source_video_id")
    if (
        not isinstance(video_id, str) or not candidate_url(video_id) or not _digest(grant)
        or not _digest(opts.get("approved_source_sha256"))
        or not _digest(opts.get("approved_music_sha256"))
    ):
        raise ValueError("Exact approved source and audio grant is missing; render again for review.")
    try:
        approved = resolve_approved_export(SimpleNamespace(video_id=video_id), db, settings, refresh=True)
        current = (
            approved is not None and approved.asset.id == render.asset_id
            and approved.grant_sha256 == grant
            and approved.sha256 == opts["approved_source_sha256"]
            and approved.bed_sha256 == opts["approved_music_sha256"]
            and approved.provenance_id == opts.get("source_provenance_record_id")
        )
    except Exception:
        current = False
    if not current:
        raise ValueError("Approved source or audio grant changed or is unavailable; render again for review.")


@contextmanager
def verified_snapshot(path: Path, digest: str, *, directory: Path | None = None):
    """Copy only existing authorized bytes and compare before any media use."""
    with tempfile.TemporaryDirectory(prefix="vyr-approved-", dir=directory) as work_dir:
        snapshot = Path(work_dir) / ("existing" + path.suffix)
        actual = hashlib.sha256()
        size = 0
        # Resolution alone cannot protect a subsequent open from path substitution.
        # Reuse the publication adapter's descriptor-relative, no-follow file guard;
        # this is a local snapshot, not a provider operation.
        from app.services.youtube import _open_regular_render, _render_identity

        try:
            with _open_regular_render(path) as source, snapshot.open("xb") as target:
                identity = _render_identity(source)
                while block := source.read(1024 * 1024):
                    size += len(block)
                    if size > identity[2]:
                        raise ValueError("approved asset changed during snapshot")
                    actual.update(block)
                    target.write(block)
                if size != identity[2] or _render_identity(source) != identity:
                    raise ValueError("approved asset changed during snapshot")
        except OSError:
            raise ValueError("approved asset path is unsafe or unreadable") from None
        if not size or actual.hexdigest() != digest:
            raise ValueError("approved asset digest does not match")
        yield snapshot


@contextmanager
def authorized_audio_probe(candidate, db, settings, audio_dir):
    """Only decode an independently approved local export, never download."""
    approved = resolve_approved_export(candidate, db, settings)
    if approved is None:
        yield None
        return
    from app.services import viral_remix as vr
    with verified_snapshot(approved.path, approved.sha256) as snapshot:
        # The probe uses the temporary snapshot directory and leaves no audio behind.
        audio = vr._decode_to_wav(snapshot, snapshot.parent / "probe.wav")
        yield audio
