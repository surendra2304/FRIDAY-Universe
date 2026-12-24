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


def resolve_approved_export(candidate, db, settings, *, refresh: bool = False) -> ApprovedExport | None:
    """Resolve exact source and asset identity; no network or generation."""
    try:
        url = candidate_url(str(candidate.video_id))
        if not url:
            return None
        manifest = Path(settings.data_dir) / "approved_existing_sources.json"
        raw = json.loads(manifest.read_text(encoding="utf-8"))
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


@contextmanager
def verified_snapshot(path: Path, digest: str, *, directory: Path | None = None):
    """Copy only existing authorized bytes and compare before any media use."""
    with tempfile.TemporaryDirectory(prefix="vyr-approved-", dir=directory) as work_dir:
        snapshot = Path(work_dir) / ("existing" + path.suffix)
        actual = hashlib.sha256()
        size = 0
        with path.open("rb") as source, snapshot.open("xb") as target:
            while block := source.read(1024 * 1024):
                actual.update(block)
                size += len(block)
                target.write(block)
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
