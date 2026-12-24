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


def test_pending_approval_rejects_revoked_grant_before_status_write(scenario, monkeypatch):
    from fastapi import HTTPException
    from app import main
    from app.models import PublishJob, RenderJob

    s = scenario
    render = _framed_review(s)
    s.row["existing_music_bed"]["commercial_remix_authorized"] = False
    save(s)
    job = SimpleNamespace(id=6, asset_id=3, render_job_id=5, status="pending_approval")
    class FakeSession:
        def get(self, cls, ident, **kwargs):
            if cls is PublishJob:
                return job
            if cls is RenderJob:
                return render
            return s.db.get(cls, ident, **kwargs)
        execute = Mock(side_effect=AssertionError("revoked grant must not approve any job"))
        commit = Mock(side_effect=AssertionError("revoked grant must not write"))
    s.settings.youtube_upload_enabled = True
    monkeypatch.setattr(main, "settings", s.settings)
    monkeypatch.setattr(main, "source_is_publishable", lambda source: True)
    store = FakeSession()
    with pytest.raises(HTTPException) as err:
        main.execute_publish(job.id, SimpleNamespace(confirm_review=True), store)
    assert err.value.status_code == 403
    assert "grant changed or is unavailable" in err.value.detail
    assert job.status == "pending_approval"
    store.execute.assert_not_called()
    store.commit.assert_not_called()


@pytest.mark.parametrize("existing_session", [False, True])
def test_worker_rechecks_grant_after_local_checks_before_external_boundary(scenario, monkeypatch, existing_session):
    from datetime import datetime, timezone
    from app import worker
    from app.models import PublishJob, RenderJob

    s = scenario
    render = _framed_review(s)
    job = SimpleNamespace(id=6, asset_id=3, render_job_id=5, status="uploading",
        approved_at=datetime.now(timezone.utc), attempts=1, youtube_video_id="", title="fixture",
        description="", privacy_status="unlisted", error="", completed_at=None)
    class FakeSession:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass
        def get(self, cls, ident, **kwargs):
            if cls is PublishJob:
                return job
            if cls is RenderJob:
                return render
            return s.db.get(cls, ident, **kwargs)
        def execute(self, statement):
            return SimpleNamespace(first=lambda: (job.status,job.approved_at,job.attempts,job.youtube_video_id))
        commit = Mock()
        rollback = Mock()
    store = FakeSession()
    monkeypatch.setattr(worker, "SessionLocal", lambda: store)
    monkeypatch.setattr(worker, "settings", s.settings)
    s.settings.sentinel_required_for_publish = False
    monkeypatch.setattr(worker, "source_is_publishable", lambda source: True)
    monkeypatch.setattr(worker, "verified_render_sources", lambda *a: [])
    monkeypatch.setattr(worker, "find_repeat_use_blockers", lambda *a, **kw: [])
    monkeypatch.setattr(worker, "append_stock_attribution", lambda description, sources: description)
    monkeypatch.setattr(worker, "_heartbeat", lambda *a: None)
    monkeypatch.setattr(worker, "upload_session_checkpoint_exists", lambda *a: existing_session)
    monkeypatch.setattr(worker, "load_upload_success_checkpoint", lambda *a: None)
    forbidden = Mock(side_effect=AssertionError("no external provider operation"))
    monkeypatch.setattr(worker, "upload_video", forbidden)
    monkeypatch.setattr(worker, "post_peer_json", forbidden)
    def revoke_during_probe(*args):
        s.row["existing_music_bed"]["owner_reviewed"] = False
        save(s)
        return {"duration_seconds":0,"audio_stream_count":0}
    monkeypatch.setattr(worker, "probe_media", revoke_during_probe)
    worker.process_publish_job(job.id)
    forbidden.assert_not_called()
    assert job.status == ("uncertain" if existing_session else "failed")
    assert "grant changed or is unavailable" in job.error
    assert job.youtube_video_id == ""
    store.commit.assert_called_once()


@pytest.mark.parametrize("mode", ["unchanged", "replaced_after_snapshot", "revoked_before",
    "revoked_during_snapshot", "symlink", "outside"])
def test_render_review_download_is_exact_and_current_grant(scenario, monkeypatch, mode):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from app import main
    from app.models import RenderJob

    s = scenario
    render = _framed_review(s)
    render.id = 5
    render_dir = s.settings.data_dir / "renders"
    render_dir.mkdir()
    artifact = render_dir / "framed-fixture.mp4"
    original = b"opaque approved render fixture"
    artifact.write_bytes(original)
    render.output_path = str(artifact)
    s.settings.render_dir = render_dir
    outside = s.settings.data_dir / "outside.bin"
    outside.write_bytes(b"outside opaque fixture")
    if mode == "symlink":
        artifact.unlink()
        artifact.symlink_to(outside)
    elif mode == "outside":
        render.output_path = str(outside)
    elif mode == "revoked_before":
        s.row["owner_reviewed"] = False
        save(s)

    class FakeSession:
        def get(self, cls, ident, **kwargs):
            return render if cls is RenderJob and ident == 5 else s.db.get(cls, ident, **kwargs)

    monkeypatch.setattr(main, "settings", s.settings)
    actual_snapshot = main._verified_media_snapshot
    snapshots = []
    from contextlib import contextmanager
    @contextmanager
    def instrumented(*args):
        with actual_snapshot(*args) as snapshot:
            snapshots.append(snapshot)
            if mode == "replaced_after_snapshot":
                artifact.write_bytes(b"different bytes after snapshot")
            elif mode == "revoked_during_snapshot":
                s.row["owner_reviewed"] = False
                save(s)
            yield snapshot
    monkeypatch.setattr(main, "_verified_media_snapshot", instrumented)

    app = FastAPI()
    @app.get("/review")
    def review():
        return main.download_render(5, FakeSession())
    with TestClient(app) as client:
        response = client.get("/review")
    if mode in ("unchanged", "replaced_after_snapshot"):
        assert response.status_code == 200
        assert response.content == original
        assert response.headers["x-render-sha256"] == hashlib.sha256(original).hexdigest()
        assert response.headers["cache-control"] == "no-store"
        assert len(snapshots) == 1 and snapshots[0].closed
    else:
        assert response.status_code == (403 if mode.startswith("revoked") else 404)
        assert all(snapshot.closed for snapshot in snapshots)
        assert original not in response.content
    s.download.assert_not_called()


@pytest.mark.parametrize("mode,decision,expected_status", [
    ("valid", "uploaded", 200),
    ("valid", "not_uploaded", 409),
    ("wrong_video", "uploaded", 409),
    ("wrong_attempt", "uploaded", 409),
    ("wrong_attempt", "not_uploaded", 409),
    ("wrong_job", "uploaded", 409),
    ("malformed", "uploaded", 409),
    ("malformed", "not_uploaded", 409),
    ("duplicate_keys", "uploaded", 409),
    ("missing_timestamp", "uploaded", 409),
    ("future_timestamp", "uploaded", 409),
    ("future_timestamp", "not_uploaded", 409),
    ("oversized", "uploaded", 409),
    ("symlink", "uploaded", 409),
    ("symlink", "not_uploaded", 409),
    ("symlink_parent", "uploaded", 409),
    ("symlink_parent", "not_uploaded", 409),
    ("dangling_parent", "not_uploaded", 409),
    ("missing_parent", "not_uploaded", 200),
    ("missing", "uploaded", 409),
    ("missing", "not_uploaded", 200),
    ("resumable", "not_uploaded", 409),
    ("provider_id_conflict", "uploaded", 409),
    ("cas_conflict", "uploaded", 409),
])
def test_uncertain_upload_resolution_requires_exact_receipt_and_preserves_evidence(
    tmp_path, monkeypatch, mode, decision, expected_status
):
    """Actual route handler with fake state transition and opaque JSON receipts."""
    from fastapi import Depends, FastAPI
    from fastapi.testclient import TestClient
    from app import main
    from app.models import PublishJob
    from app.services import youtube as yt

    token_file = tmp_path / "secrets" / "youtube-token.json"
    monkeypatch.setattr(yt, "get_settings", lambda: SimpleNamespace(youtube_token_file=token_file))
    job = SimpleNamespace(id=42, attempts=3, status="uncertain", youtube_video_id="")
    path = token_file.parent / "upload-checkpoints" / "42.json"
    path.parent.mkdir(parents=True)
    session_path = path.with_name("42.session.json")
    if mode not in {"missing","resumable","dangling_parent","missing_parent"}:
        # This is only a synthetic captured-provider receipt, never an upload.
        assert yt.write_upload_success_checkpoint(42, 3, VID)
        record = json.loads(path.read_text())
        if mode == "wrong_attempt":
            record["upload_attempt"] = 2
            path.write_text(json.dumps(record))
        elif mode == "wrong_job":
            record["publish_job_id"] = 41
            path.write_text(json.dumps(record))
        elif mode == "malformed":
            path.write_text("{malformed")
        elif mode == "duplicate_keys":
            path.write_text(path.read_text().rstrip("}") + ',"video_id":"different11"}')
        elif mode == "missing_timestamp":
            record.pop("recorded_at")
            path.write_text(json.dumps(record))
        elif mode == "future_timestamp":
            from datetime import datetime, timezone, timedelta
            record["recorded_at"] = (datetime.now(timezone.utc) + timedelta(days=365)).isoformat()
            path.write_text(json.dumps(record))
        elif mode == "oversized":
            path.write_text(json.dumps(dict(record, extra="x" * 9000)))
        elif mode == "symlink_parent":
            target = path.parent.with_name("other-receipts")
            path.parent.rename(target)
            path.parent.symlink_to(target, target_is_directory=True)
        elif mode == "symlink":
            target = path.with_name("other-receipt.json")
            path.rename(target)
            path.symlink_to(target)
        elif mode == "provider_id_conflict":
            job.youtube_video_id = "different11"
    if mode == "resumable":
        session_path.write_text("opaque synthetic resumable evidence")
    if mode in {"dangling_parent", "missing_parent"}:
        path.parent.rmdir()
        if mode == "dangling_parent":
            path.parent.symlink_to(path.parent.with_name("absent-receipts"), target_is_directory=True)

    preserved = {p: p.read_bytes() for p in (path, session_path) if p.exists()}
    db = SimpleNamespace(
        get=Mock(side_effect=lambda cls, ident: job if cls is PublishJob and ident == job.id else None),
        execute=Mock(return_value=SimpleNamespace(rowcount=0 if mode == "cas_conflict" else 1)),
        commit=Mock(), rollback=Mock(),
    )
    # Use deployed route registration/handler without running the app lifespan
    # or using a real DB/provider. Same dependency overrides as other fixtures.
    app = FastAPI()
    app.add_api_route("/api/jobs/publish/{job_id}/resolve", main.resolve_uncertain_publish,
                      methods=["POST"], dependencies=[Depends(main.require_api_key)])
    app.dependency_overrides[main.get_db] = lambda: db
    app.dependency_overrides[main.require_api_key] = lambda: True
    with TestClient(app) as client:
        requested_id = "different11" if mode == "wrong_video" else VID
        payload = {"decision":decision, "youtube_video_id":requested_id if decision == "uploaded" else ""}
        response = client.post("/api/jobs/publish/42/resolve", json=payload)
    assert response.status_code == expected_status, response.text
    assert job.status == "uncertain"  # fake persistence never mutates production object
    for artifact, raw in preserved.items():
        assert artifact.exists() and artifact.read_bytes() == raw
    if expected_status == 200:
        db.commit.assert_called_once()
        db.rollback.assert_not_called()
        statement = db.execute.call_args.args[0]
        params = statement.compile().params
        assert 42 in params.values() and 3 in params.values() and "uncertain" in params.values()
        result = response.json()
        assert result["fresh_provider_verification"] is False
        if decision == "uploaded":
            assert result["status"] == params["status"] == "uploaded"
            assert result["youtube_video_id"] == params["youtube_video_id"] == VID
            assert result["resolution_basis"] == "recorded_provider_success_receipt"
        else:
            assert result["status"] == params["status"] == "pending_approval"
            assert result["resolution_basis"] == "operator_declared_not_uploaded"
            assert params["approved_at"] is None and "not independently verified" in params["error"]
    else:
        db.commit.assert_not_called()
        if mode == "cas_conflict":
            db.rollback.assert_called_once()
        else:
            db.execute.assert_not_called()
    if mode == "resumable":
        assert "retry blocked" in response.text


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
