"""Rights gate: opaque fixture bytes only; no providers or media generation."""
import hashlib
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.models import Asset, Source
from app.services import approved_existing_source as gate, viral_framing, viral_remix

VID = "abcdefghijk"
URL = f"https://www.youtube.com/watch?v={VID}"


@pytest.fixture
def scenario(tmp_path, monkeypatch):
    media = tmp_path / "media"
    media.mkdir()
    clip, bed = media / "clip.mp4", media / "bed.wav"
    clip.write_bytes(b"opaque fixture clip bytes")
    bed.write_bytes(b"opaque fixture bed bytes")
    base = dict(owner_reviewed=True, export_route="owner_uploaded_local_asset",
                commercial_remix_authorized=True, source_audio_authorized=True,
                license_name="CC BY 4.0", permission_reference="owner review receipt test-123")
    row = dict(base, video_id=VID, source_url=URL, asset_id=3,
               sha256=hashlib.sha256(clip.read_bytes()).hexdigest(),
               existing_music_bed=dict(base, file_path=str(bed),
                   sha256=hashlib.sha256(bed.read_bytes()).hexdigest()))
    permission = row["permission_reference"]
    asset = SimpleNamespace(source_id=4, rights_verified=True, file_path=str(clip))
    source = SimpleNamespace(rights_verified=True, status="approved", source_url=URL,
                             platform="manual", license_name="CC BY 4.0",
                             permission_reference=permission)
    db = SimpleNamespace(get=Mock(side_effect=lambda cls, id, **kwargs: {(Asset, 3): asset, (Source, 4): source}.get((cls,id))))
    record = gate.remix_flow.ProvenanceRecord(platform="youtube", title="fixture", author="fixture author",
        source_page_url=URL, media_url="", license_name="CC BY 4.0", retrieved_at="fixture timestamp",
        license_class="cc_by", allowed=True)
    monkeypatch.setattr(gate.remix_flow, "load_provenance", lambda: [record])
    settings = SimpleNamespace(media_dir=media, data_dir=tmp_path)
    path = tmp_path / "approved_existing_sources.json"
    download = Mock(side_effect=AssertionError("unexpected media download"))
    monkeypatch.setattr(viral_remix, "download_audio_only", download)
    monkeypatch.setattr(viral_remix, "download_source_video", download)
    decode = Mock(side_effect=lambda p, d: d)
    monkeypatch.setattr(viral_remix, "_decode_to_wav", decode)
    monkeypatch.setattr(viral_framing, "get_settings", lambda: settings)
    return SimpleNamespace(row=row, path=path, db=db, settings=settings, candidate=SimpleNamespace(video_id=VID),
                           decode=decode, download=download, clip=clip, record=record)


def save(s, rows=None):
    s.path.write_text(json.dumps([s.row] if rows is None else rows))


@pytest.mark.parametrize("field,value", [
    ("owner_reviewed", "true"),
    ("commercial_remix_authorized", False),
    ("source_audio_authorized", False),
    ("license_name", "operator policy"),
    ("export_route", "yt-dlp"),
    ("permission_reference", "operator-attested clip"),
    ("sha256", ""),
    ("source_url", URL + "extra"),
    ("asset_id", True),
    ("existing_music_bed", None),
])
def test_rejects_missing_or_invalid_rights_without_download(scenario, field, value):
    s = scenario
    s.row[field] = value
    save(s)
    with gate.authorized_audio_probe(s.candidate, s.db, s.settings, s.settings.media_dir) as result:
        assert result is None
    assert viral_framing.produce_framed_short(s.candidate, s.db)["status"] == "SKIPPED"
    s.decode.assert_not_called()
    s.download.assert_not_called()


def test_missing_approval_and_substring_provenance(scenario):
    s = scenario
    assert gate.resolve_approved_export(s.candidate, s.db, s.settings) is None
    save(s)
    s.record.source_page_url = URL + "extra"
    assert gate.resolve_approved_export(s.candidate, s.db, s.settings) is None
    s.download.assert_not_called()


def test_duplicate_receipts_fail_closed(scenario):
    s = scenario
    save(s, [s.row, s.row])
    assert gate.resolve_approved_export(s.candidate, s.db, s.settings) is None
    s.download.assert_not_called()


def test_authorized_existing_bytes_are_bound_and_no_remote_download(scenario, monkeypatch):
    s = scenario
    save(s)
    with gate.authorized_audio_probe(s.candidate, s.db, s.settings, s.settings.media_dir) as p:
        assert p is not None
        snapshot = s.decode.call_args.args[0]
        assert snapshot.read_bytes() == s.clip.read_bytes()
        assert snapshot != s.clip
    assert not snapshot.exists()
    render = Mock(return_value={"status": "RENDERED"})
    monkeypatch.setattr(viral_framing, "_produce_approved_framed_short", render)
    assert viral_framing.produce_framed_short(s.candidate, s.db)["status"] == "RENDERED"
    assert render.call_count == 1
    s.download.assert_not_called()


def test_mutated_bytes_fail_before_decode_or_render(scenario, monkeypatch):
    s = scenario
    save(s)
    s.clip.write_bytes(b"unapproved replacement")
    with pytest.raises(ValueError, match="digest"):
        with gate.authorized_audio_probe(s.candidate, s.db, s.settings, s.settings.media_dir):
            pytest.fail("changed media reached decode")
    render = Mock()
    monkeypatch.setattr(viral_framing, "_produce_approved_framed_short", render)
    assert viral_framing.produce_framed_short(s.candidate, s.db)["reason"] == "approved_export_invalid"
    render.assert_not_called()
    s.decode.assert_not_called()
    s.download.assert_not_called()


def test_exact_grant_changes_even_when_media_bytes_do_not(scenario):
    s = scenario
    save(s)
    before = gate.resolve_approved_export(s.candidate, s.db, s.settings)
    assert before is not None and len(before.grant_sha256) == 64
    s.row["existing_music_bed"]["permission_reference"] = "revised owner review receipt 456"
    save(s)
    after = gate.resolve_approved_export(s.candidate, s.db, s.settings, refresh=True)
    assert after is not None
    assert (after.sha256, after.bed_sha256) == (before.sha256, before.bed_sha256)
    assert after.grant_sha256 != before.grant_sha256
    assert s.db.get.call_args_list[-2].kwargs == {"populate_existing": True}
    assert s.db.get.call_args_list[-1].kwargs == {"populate_existing": True}
    s.record.allowed = False
    assert gate.resolve_approved_export(s.candidate, s.db, s.settings, refresh=True) is None
