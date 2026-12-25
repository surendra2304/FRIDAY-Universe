"""Producer-only rights acceptance: opaque fixture bytes, fake DB methods, no provider.

The separate cumulative review retains upload/approval/UI-route tests; this
current-main integration intentionally does not change those paths.
"""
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
    asset = SimpleNamespace(id=3, source_id=4, rights_verified=True, file_path=str(clip))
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


def _framed_review(s):
    save(s)
    approved = gate.resolve_approved_export(s.candidate, s.db, s.settings)
    assert approved is not None
    return SimpleNamespace(id=5, asset_id=3, status="completed", output_path=str(s.clip),
        options_json=json.dumps({"edit_mode":"subtitle_only","source_video_id":VID,
            "approved_grant_sha256":approved.grant_sha256,"approved_source_sha256":approved.sha256,
            "approved_music_sha256":approved.bed_sha256,"source_provenance_record_id":approved.provenance_id}))


@pytest.mark.parametrize("change", ["clip_revoked","bed_revoked","same_bytes_changed_grant","missing_manifest"])
def test_pending_framed_review_rechecks_current_source_and_audio_grant(scenario, change):
    s = scenario
    render = _framed_review(s)
    gate.require_current_framed_grant(render, s.db, s.settings)
    if change == "clip_revoked":
        s.row["commercial_remix_authorized"] = False
    elif change == "bed_revoked":
        s.row["existing_music_bed"]["owner_reviewed"] = False
    elif change == "same_bytes_changed_grant":
        s.row["existing_music_bed"]["permission_reference"] = "revised owner approval fixture 456"
    if change == "missing_manifest":
        s.path.unlink()
    else:
        save(s)
    with pytest.raises(ValueError, match="grant changed or is unavailable"):
        gate.require_current_framed_grant(render, s.db, s.settings)
    s.download.assert_not_called()


def test_legacy_framed_job_without_exact_grant_cannot_be_approved(scenario):
    render = _framed_review(scenario)
    options = json.loads(render.options_json)
    options.pop("approved_grant_sha256")
    render.options_json = json.dumps(options)
    with pytest.raises(ValueError, match="grant is missing"):
        gate.require_current_framed_grant(render, scenario.db, scenario.settings)
    generic = SimpleNamespace(options_json="{}", output_path="ordinary-render.mp4")
    gate.require_current_framed_grant(generic, scenario.db, scenario.settings)


@pytest.mark.parametrize("field,value", [
    ("allowed", "false"),
    ("allowed", 1),
    ("license_class", "cc_by_sa"),
    ("license_class", "public_domain"),
    ("license_class", "owner"),
    ("license_class", ["cc_by"]),
])
def test_exact_provenance_class_required_before_approved_existing_source_use(
    scenario, monkeypatch, field, value
):
    s = scenario
    save(s)
    # The valid existing-byte grant is usable before the stale/corrupt
    # provenance claim; no actual media decoding or rendering is performed.
    assert gate.resolve_approved_export(s.candidate, s.db, s.settings) is not None
    setattr(s.record, field, value)
    assert gate.resolve_approved_export(s.candidate, s.db, s.settings) is None
    with gate.authorized_audio_probe(s.candidate, s.db, s.settings, s.settings.media_dir) as result:
        assert result is None
    render = Mock()
    monkeypatch.setattr(viral_framing, "_produce_approved_framed_short", render)
    assert viral_framing.produce_framed_short(s.candidate, s.db)["status"] == "SKIPPED"
    render.assert_not_called()
    s.decode.assert_not_called()
    s.download.assert_not_called()


def test_later_share_alike_metadata_cannot_be_used_as_non_share_alike_source(scenario):
    s = scenario
    save(s)
    s.record.license_name = "CC BY-SA 4.0"
    s.record.license_url = "https://creativecommons.org/licenses/by-sa/4.0/"
    # The stored cc_by label is stale, regardless of the permitted licence.
    with pytest.raises(ValueError, match="licence class disagrees"):
        s.record.require_candidate()
    s.record.license_class = "cc_by_sa"
    s.record.require_candidate()
    # The old owner approval still names CC BY, not the changed licence.
    assert gate.resolve_approved_export(s.candidate, s.db, s.settings) is None
    s.download.assert_not_called()


def test_invalid_provenance_never_enters_discovery_candidates_or_download(scenario, monkeypatch):
    from dataclasses import replace
    from app.services import remix_flow

    s = scenario
    good = s.record
    wrong = replace(good, source_page_url=URL + "-wrong", license_class="public_domain")
    malformed = replace(good, source_page_url=URL + "-malformed", allowed="false")
    registry = s.settings.data_dir / "fixture-provenance.jsonl"
    monkeypatch.setitem(remix_flow._ADAPTERS, "fixture", lambda _q, _n: [good, wrong, malformed])
    assert remix_flow.discover_candidates("synthetic", sources=("fixture",), registry_path=registry) == [good]
    records = [json.loads(line) for line in registry.read_text(encoding="utf-8").splitlines()]
    assert len(records) == 3
    assert records[1]["license_class"] == "public_domain"  # preserve adverse evidence unchanged
    assert records[2]["allowed"] == "false"
    unexpected_network = Mock(side_effect=AssertionError("network must not be reached"))
    monkeypatch.setattr(remix_flow.httpx, "Client", unexpected_network)
    for record in (wrong, malformed):
        with pytest.raises(ValueError):
            remix_flow.download_media(record, s.settings.media_dir / "must-not-create")
    assert not (s.settings.media_dir / "must-not-create").exists()
    unexpected_network.assert_not_called()


@pytest.mark.parametrize("mode", ["leaf_symlink", "parent_symlink", "fifo", "changed_identity"])
def test_approved_snapshot_rejects_unsafe_substitution_before_decode(scenario, monkeypatch, mode):
    import os
    from app.services import youtube

    s = scenario
    save(s)
    approved = gate.resolve_approved_export(s.candidate, s.db, s.settings)
    assert approved is not None
    # Resolve first, then change the path before the snapshot opens it.
    monkeypatch.setattr(gate, "resolve_approved_export", lambda *args, **kwargs: approved)
    if mode == "leaf_symlink":
        replacement = s.path.parent / "same-bytes"
        s.clip.rename(replacement)
        s.clip.symlink_to(replacement)
    elif mode == "parent_symlink":
        replacement = s.path.parent / "relocated"
        s.settings.media_dir.rename(replacement)
        s.settings.media_dir.symlink_to(replacement, target_is_directory=True)
    elif mode == "fifo":
        s.clip.unlink()
        os.mkfifo(s.clip)
    else:
        identity = youtube._render_identity
        calls = 0
        def altered(source):
            nonlocal calls
            calls += 1
            value = identity(source)
            return value if calls == 1 else (*value[:-1], value[-1] + 1)
        monkeypatch.setattr(youtube, "_render_identity", altered)
    with pytest.raises(ValueError, match="unsafe or unreadable|changed during snapshot"):
        with gate.authorized_audio_probe(s.candidate, s.db, s.settings, s.settings.media_dir):
            pytest.fail("unsafe source reached decode")
    s.decode.assert_not_called()
    s.download.assert_not_called()


@pytest.mark.parametrize("mode", [
    "duplicate_owner_review", "duplicate_nested_review", "nonobject_row",
    "nonfinite_constant", "symlink_manifest", "fifo_manifest", "oversized_manifest",
])
def test_ambiguous_or_unsafe_owner_grant_manifest_rejected_before_access(scenario, mode):
    import os

    s = scenario
    save(s)
    text = s.path.read_text()
    if mode == "duplicate_owner_review":
        s.path.write_text(text.replace('{"owner_reviewed": true', '{"owner_reviewed": false, "owner_reviewed": true', 1))
    elif mode == "duplicate_nested_review":
        needle = '"existing_music_bed": {"owner_reviewed": true'
        assert needle in text
        s.path.write_text(text.replace(needle, '"existing_music_bed": {"owner_reviewed": false, "owner_reviewed": true', 1))
    elif mode == "nonobject_row":
        s.path.write_text(text[:-1] + ", 42]")
    elif mode == "nonfinite_constant":
        s.path.write_text(text[:-1] + ', {"extra": NaN}]')
    elif mode == "symlink_manifest":
        replacement = s.path.parent / "other-manifest"
        s.path.rename(replacement)
        s.path.symlink_to(replacement)
    elif mode == "fifo_manifest":
        s.path.unlink()
        os.mkfifo(s.path)
    else:
        s.path.write_bytes(b" " * (gate._MAX_MANIFEST_BYTES + 1))
    with gate.authorized_audio_probe(s.candidate, s.db, s.settings, s.settings.media_dir) as result:
        assert result is None
    assert viral_framing.produce_framed_short(s.candidate, s.db)["status"] == "SKIPPED"
    s.db.get.assert_not_called()
    s.decode.assert_not_called()
    s.download.assert_not_called()


@pytest.mark.parametrize("approved", [False, True])
def test_actual_loop_routes_only_exact_owner_local_grant_without_download(scenario, monkeypatch, approved):
    """Exercise the real loop, exact parser and producer boundary with opaque fixtures."""
    from app.services import viral_loop
    s = scenario
    s.candidate.duration = 30.0
    s.candidate.category = "SPORTS"
    s.candidate.score = 10.0
    s.settings.viral_loop_enabled = True
    s.settings.youtube_cookies_file = s.path.parent / "fixture-cookies"
    s.settings.youtube_cookies_file.write_text("# inert fixture, no network", encoding="utf-8")
    if approved:
        save(s)
    monkeypatch.setattr(viral_loop, "get_settings", lambda: s.settings)
    monkeypatch.setattr(viral_loop, "_used_source_ids", lambda db: set())
    monkeypatch.setattr(viral_loop, "trending_candidates", lambda **kwargs: [s.candidate])
    monkeypatch.setattr(viral_loop, "discover_candidates_api", lambda **kwargs: [])
    monkeypatch.setattr(viral_loop, "discover_reddit_candidates", lambda *args, **kwargs: [])
    monkeypatch.setattr(viral_loop.scene_analysis, "wait_for_vision_pacing", lambda *args: 0)
    monkeypatch.setattr(viral_loop.viral_bgm, "library_status",
                        lambda settings: {"policy": "growth", "tracks_available": 0, "phonk_tracks": 0})
    audition = Mock(return_value=(SimpleNamespace(has_speech=True, cues=[{"text": "fixture"}]),
                                  {"pass2": None, "disagreement": False}))
    monkeypatch.setattr(viral_loop, "_routing_audition", audition)
    producer_boundary = Mock(return_value={"status": "SKIPPED", "reason": "fixture_no_render"})
    monkeypatch.setattr(viral_framing, "_produce_approved_framed_short", producer_boundary)
    summary = viral_loop.run_viral_loop_cycle(s.db)
    assert summary["status"] == "COMPLETED" and summary["attempts"] == 1
    assert summary["produced"] == 0 and summary["held_publish_jobs"] == []
    assert "no generated fallback is used" in " ".join(summary["warnings"])
    s.download.assert_not_called()
    if approved:
        assert summary["skips"] == {"fixture_no_render": 1}
        s.decode.assert_called_once()
        audition.assert_called_once()
        producer_boundary.assert_called_once()
        assert producer_boundary.call_args.kwargs["publish"] is True
    else:
        assert summary["skips"] == {"provenance_missing_or_ineligible": 1}
        s.decode.assert_not_called()
        audition.assert_not_called()
        producer_boundary.assert_not_called()
        s.db.get.assert_not_called()
