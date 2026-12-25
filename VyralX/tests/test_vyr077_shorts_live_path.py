"""TASK-VYR-077: the shorts ports wired into VyralX's live render path.

Pins:

* a factory job spec becomes a render plan (shorts preset, 9:16,
  unlisted, pending review, never publishes);
* a generator clip becomes a render plan with its trim window, crop
  filter and subtitles sliced from the transcript;
* doubled captions are deduped and counted, not silently kept;
* missing authorization is named in the plan and execution fails closed;
* an over-long short is rejected, not trimmed;
* executing a plan is not tested here: it needs real media and ffmpeg,
  which the live trial on VyralX-Server proves instead.
On clean main this fails: app.services.shorts_live_path does not exist.
"""
from __future__ import annotations

import pytest

from app.services import shorts_factory as sf
from app.services import shorts_generator as sg
from app.services import shorts_live_path as lp

MATERIALS = [{
    "catalog_id": "L1-001", "title": "Apollo footage",
    "license_name": "Public Domain",
    "page_url": "https://images.nasa.gov/details/1",
}]
FACTS = ["Apollo 11 launched in July 1969.",
         "Armstrong stepped out on July 20."]


def _timed(text, wps=2.5):
    out, t = [], 0.0
    for w in text.split():
        out.append({"word": w, "start": round(t, 2), "end": round(t + 1 / wps, 2)})
        t += 1 / wps
    return out


TEXT = ("nobody tells you the hidden truth about this crater and wow "
        "you will be stunned because suddenly the floor drops then "
        "finally the whole valley changes forever in this amazing moment")
TR = {"duration_seconds": 24.0, "timed_words": _timed(TEXT * 3), "source": "long.mp4"}


def test_factory_job_becomes_render_plan():
    job = sf.build_job("Apollo 11", FACTS, MATERIALS, lane="history")
    plan = lp.build_factory_render_plan(
        job, source_path="story.mp4", output_dir="/tmp/vyr077",
        music_dir="/tmp/vyr077/no-such-music-dir")
    assert plan["status"] == "planned"
    assert plan["preset"] == "shorts"
    assert (plan["width"], plan["height"]) == (1080, 1920)
    assert plan["duration_seconds"] < 60
    assert plan["publish"] is False
    assert plan["privacy_if_published"] == "unlisted"
    assert plan["review"] == "pending_review"
    assert plan["render"] == "renderer.render_video"
    assert plan["subtitle_cues"], "subtitle cues must carry through"
    assert plan["bgm_fallback"] == "authorization_required"
    assert plan["bgm_path"] is None


def test_clip_becomes_render_plan_with_trim_and_crop():
    # Face tracking is on only when an off-peak face pass supplied a
    # centre: give every candidate window a centre so the ranked clip
    # is genuinely face-tracked (see the no-face-pass test below).
    face_track = {str(s): 0.5 for s in (0, 10, 20, 30)}
    res = sg.generate_shorts(TR, max_clips=3, face_track=face_track)
    clip = res["clips"][0]
    plan = lp.build_clip_render_plan(
        clip, TR["timed_words"], source_path="long.mp4",
        output_dir="/tmp/vyr077", music_dir="/tmp/vyr077/no-such-music-dir")
    assert plan["status"] == "planned"
    assert plan["preset"] == "shorts"
    assert plan["duration_seconds"] <= sg.MAX_CLIP_SECONDS
    assert plan["clip_start"] == clip["start"]
    assert plan["clip_end"] == clip["end"]
    assert plan["crop_filter"], "crop filter must carry through"
    assert plan["face_tracked"] is True
    assert plan["subtitle_cues"], "clip subtitles must come from the transcript"
    assert plan["publish"] is False
    assert plan["privacy_if_published"] == "unlisted"
    assert plan["bgm_fallback"] == "authorization_required"


def test_clip_without_face_pass_is_not_face_tracked():
    # No face pass was run, so the plan must honestly report False —
    # the live path carries the clip's flag, it never invents tracking.
    res = sg.generate_shorts(TR, max_clips=3)
    clip = res["clips"][0]
    plan = lp.build_clip_render_plan(
        clip, TR["timed_words"], source_path="long.mp4",
        output_dir="/tmp/vyr077", music_dir="/tmp/vyr077/no-such-music-dir")
    assert plan["face_tracked"] is False
    assert plan["crop_filter"], "centre-weighted crop still carries through"


def test_doubled_captions_deduped_and_counted():
    cues = [
        {"start_seconds": 0.0, "end_seconds": 1.0, "text": "hello world"},
        {"start_seconds": 0.0, "end_seconds": 1.0, "text": "hello world"},
        {"start_seconds": 1.0, "end_seconds": 2.0, "text": "next line"},
        {"start_seconds": 0.0, "end_seconds": 1.0, "text": "hello world"},
    ]
    cleaned, removed = lp.dedupe_cues(cues)
    assert removed == 2
    assert len(cleaned) == 2
    assert cleaned[0]["text"] == "hello world"
    assert cleaned[1]["text"] == "next line"


def test_missing_bgm_is_named_authorization_requirement():
    resolved = lp.resolve_bgm("ambient_explainer", "/tmp/vyr077/no-such-music-dir")
    assert resolved == {"bgm_path": None, "fallback": "authorization_required"}


def test_overlong_short_rejected_not_trimmed():
    with pytest.raises(lp.LivePathError):
        lp._base_plan(kind="x", topic="Too long", duration=61.0)


def test_wrong_kind_rejected():
    with pytest.raises(lp.LivePathError):
        lp.build_factory_render_plan(
            {"kind": "something-else"}, source_path="a.mp4", output_dir="/tmp/vyr077")


def test_empty_clip_window_has_no_cues():
    assert lp.clip_subtitles([], 0.0, 10.0) == []
    assert lp.clip_subtitles(_timed("hello world"), 100.0, 110.0) == []


@pytest.fixture
def approved_factory(monkeypatch, tmp_path):
    """Opaque local bytes and mocked renderer: no media decoding or generation."""
    import hashlib
    import json
    from pathlib import Path
    from types import SimpleNamespace
    from unittest.mock import Mock
    from app.services import audio_mixer

    media = tmp_path / "media"
    media.mkdir()
    source = media / "source.mp4"
    bed = media / "bed.wav"
    source.write_bytes(b"opaque source bytes")
    bed.write_bytes(b"opaque existing music bytes")
    common = dict(owner_reviewed=True, export_route="owner_uploaded_local_asset",
                  commercial_remix_authorized=True, source_audio_authorized=True,
                  license_name="CC BY 4.0", permission_reference="owner receipt test-42")
    row = dict(common, source_path=str(source), tone="ambient_explainer",
               sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
               existing_music_bed=dict(common, file_path=str(bed),
                   sha256=hashlib.sha256(bed.read_bytes()).hexdigest()))
    manifest = tmp_path / "approved_factory_exports.json"
    def save():
        manifest.write_text(json.dumps([row]))
    save()
    renders = tmp_path / "renders"
    renders.mkdir()
    settings = SimpleNamespace(media_dir=media, data_dir=tmp_path, render_dir=renders)
    monkeypatch.setattr(lp, "get_settings", lambda: settings)
    writes = Mock(side_effect=lambda cues, path: Path(path).write_text("synthetic captions", encoding="utf-8"))
    synth = Mock(side_effect=AssertionError("generation must not run"))
    def synthetic_render(source, destination, preset, **kwargs):
        Path(destination).write_bytes(b"opaque local review fixture")
        return str(destination)
    render = Mock(side_effect=synthetic_render)
    monkeypatch.setattr(lp.captions, "write_srt", writes)
    monkeypatch.setattr(lp.captions, "write_ass", writes)
    monkeypatch.setattr(audio_mixer, "synthesize_ambient_pad_bgm", synth)
    monkeypatch.setattr(lp.renderer, "render_video", render)
    plan = lp.build_factory_render_plan(
        sf.build_job("Apollo 11", FACTS, MATERIALS, lane="history"),
        source_path=source, output_dir=renders / "new-review")
    return SimpleNamespace(source=source, bed=bed, plan=plan, root=tmp_path,
                           row=row, save=save, manifest=manifest, writes=writes, renders=renders,
                           render=render, synth=synth)


def test_execute_authorized_existing_pair_writes_ass_passes_resources(approved_factory):
    from pathlib import Path
    s = approved_factory
    seen = {}
    def fake_render(source, destination, preset, **kw):
        source_copy, bed_copy = Path(source), Path(kw["bgm_path"])
        assert source_copy != s.source and bed_copy != s.bed
        assert source_copy.read_bytes() == s.source.read_bytes()
        assert bed_copy.read_bytes() == s.bed.read_bytes()
        seen.update(source=source_copy, bed=bed_copy, kw=kw)
        Path(destination).write_bytes(b"opaque local review fixture")
        return str(destination)
    s.render.side_effect = fake_render
    result = lp.execute_render_plan(s.plan, data_root=s.root, max_memory_mb=1024, cpu_threads=2)
    assert result["status"] == "rendered"
    import hashlib, json
    output = Path(result["output"])
    receipt = json.loads(Path(result["review_receipt"]).read_text())
    assert output == Path(s.plan["destination"]) and output.read_bytes() == b"opaque local review fixture"
    assert receipt["artifact"] == result["artifact"] == {"sha256": hashlib.sha256(output.read_bytes()).hexdigest(), "bytes": output.stat().st_size}
    assert receipt["status"] == "pending_review" and receipt["published"] is False and receipt["quality_verified"] is False
    assert lp.verify_factory_review_artifact(result["review_receipt"], expected_receipt_sha256=result["review_receipt_sha256"])["artifact"] == result["artifact"]
    assert result["review_status"] == "pending_review" and result["publish"] is False
    assert not list(s.renders.glob(".vyralx-review-*"))
    assert result["bgm_path"] == str(s.bed)
    assert result["approved_source_sha256"] == s.row["sha256"]
    assert s.writes.call_count == 2
    assert str(s.writes.call_args_list[-1].args[1]).endswith(".ass")
    assert seen["kw"]["max_memory_mb"] == 1024
    assert seen["kw"]["cpu_threads"] == 2
    assert not seen["source"].exists() and not seen["bed"].exists()
    s.synth.assert_not_called()


@pytest.mark.parametrize("mode", ["fallback", "missing", "wrong_bgm", "wrong_source",
                                  "revoked", "bed_revoked", "mutated_source", "mutated_bed"])
def test_execute_rejects_unauthorized_factory_inputs_before_output(approved_factory, mode):
    s = approved_factory
    if mode == "fallback":
        s.plan["bgm_fallback"] = "ambient_pad"
    elif mode == "missing":
        s.manifest.unlink()
    elif mode == "wrong_bgm":
        s.plan["bgm_path"] = str(s.source)
    elif mode == "wrong_source":
        s.plan["source_path"] = str(s.bed)
    elif mode == "revoked":
        s.row["owner_reviewed"] = False
        s.save()
    elif mode == "bed_revoked":
        s.row["existing_music_bed"]["source_audio_authorized"] = False
        s.save()
    elif mode == "mutated_source":
        s.source.write_bytes(b"unapproved new bytes")
    elif mode == "mutated_bed":
        s.bed.write_bytes(b"unapproved replacement bytes")
    with pytest.raises(lp.LivePathError):
        lp.execute_render_plan(s.plan, data_root=s.root)
    s.synth.assert_not_called()
    s.render.assert_not_called()
    s.writes.assert_not_called()


def test_clip_subtitles_rebase_and_clamp_both_edges():
    words = [
        {"word": "before", "start": 8.0, "end": 9.0},
        {"word": "leading", "start": 9.8, "end": 10.2},
        {"word": "middle", "start": 10.5, "end": 11.0},
        {"word": "trailing", "start": 11.8, "end": 12.5},
        {"word": "after", "start": 12.5, "end": 13.0},
    ]
    clip = {"start": 10.0, "end": 12.0, "duration": 2.0,
            "publish": False, "privacy": "unlisted"}
    plan = lp.build_clip_render_plan(clip, words, source_path="owned.mp4",
                                     output_dir="/tmp/vyr077",
                                     music_dir="/tmp/vyr077/no-such-music-dir")
    assert plan["subtitle_cues"] == [{
        "start_seconds": 0.0, "end_seconds": 2.0,
        "text": "leading middle trailing",
    }]
    assert plan["clip_start"] == 10.0 and plan["clip_end"] == 12.0
    assert plan["publish"] is False


def test_clip_subtitles_preserve_zero_start_and_four_word_groups():
    words = [{"word": str(i), "start": float(i), "end": float(i + 1)}
             for i in range(5)]
    assert lp.clip_subtitles(words, 0.0, 5.0) == [
        {"start_seconds": 0.0, "end_seconds": 4.0, "text": "0 1 2 3"},
        {"start_seconds": 4.0, "end_seconds": 5.0, "text": "4"},
    ]


@pytest.mark.parametrize(("start", "end"), [(float("nan"), 2.0), (0.0, float("inf")), (2.0, 2.0), (-1.0, 2.0)])
def test_clip_subtitles_invalid_window_fails_closed(start, end):
    with pytest.raises(lp.LivePathError):
        lp.clip_subtitles([], start, end)


@pytest.mark.parametrize("word", [
    {"start": float("nan"), "end": 2.0, "word": "invalid"},
    {"start": 1.0, "end": float("inf"), "word": "invalid"},
    {"start": 1.0, "end": 1.0, "word": "invalid"},
    {"start": 1.0, "end": 2.0, "word": None},
    {"start": 1.0, "word": "invalid"},
])
def test_clip_subtitles_invalid_word_fails_closed(word):
    with pytest.raises(lp.LivePathError):
        lp.clip_subtitles([word], 0.0, 3.0)


@pytest.mark.parametrize("mode", ["overwrite_source", "outside", "mismatch", "existing", "symlink_parent", "old_receipt"])
def test_factory_output_scope_refuses_unsafe_paths_before_render(approved_factory, mode):
    from pathlib import Path
    s = approved_factory
    dest = Path(s.plan["destination"])
    if mode == "overwrite_source":
        dest = s.source
    elif mode == "outside":
        dest = s.root / "outside.mp4"
    elif mode == "mismatch":
        s.plan["subtitle_file"] = str(s.root / "outside.srt")
    elif mode == "existing":
        dest.parent.mkdir()
        dest.write_bytes(b"prior review")
    elif mode == "old_receipt":
        dest.parent.mkdir()
        dest.with_suffix(".review.json").write_bytes(b"prior receipt")
    elif mode == "symlink_parent":
        (s.renders / "link").symlink_to(s.root, target_is_directory=True)
        dest = s.renders / "link" / "bad.mp4"
    s.plan["destination"] = str(dest)
    if mode != "mismatch":
        s.plan["subtitle_file"] = str(dest.with_suffix(".srt"))
    with pytest.raises(lp.LivePathError):
        lp.execute_render_plan(s.plan, data_root=s.root)
    s.render.assert_not_called()
    s.writes.assert_not_called()
    s.synth.assert_not_called()
    assert s.source.read_bytes() == b"opaque source bytes"
    assert s.bed.read_bytes() == b"opaque existing music bytes"
    if mode == "existing":
        assert dest.read_bytes() == b"prior review"
    if mode == "old_receipt":
        assert dest.with_suffix(".review.json").read_bytes() == b"prior receipt"


@pytest.mark.parametrize("mode", ["missing", "empty", "other_path", "symlink", "renderer_error", "collision"])
def test_failed_or_conflicting_render_never_issues_review_receipt(approved_factory, mode):
    from pathlib import Path
    s = approved_factory
    final = Path(s.plan["destination"])
    def fake_render(source, destination, preset, **kwargs):
        destination = Path(destination)
        if mode == "missing":
            return str(destination)
        if mode == "empty":
            destination.touch()
        elif mode == "symlink":
            destination.symlink_to(s.source)
        elif mode == "other_path":
            return str(s.source)
        else:
            destination.write_bytes(b"opaque local fixture")
            if mode == "renderer_error":
                raise RuntimeError("fixture render failed mid-output")
            if mode == "collision":
                final.parent.mkdir()
                final.write_bytes(b"other review created during render")
        return str(destination)
    s.render.side_effect = fake_render
    with pytest.raises(lp.LivePathError):
        lp.execute_render_plan(s.plan, data_root=s.root)
    s.synth.assert_not_called()
    assert not final.with_suffix(".review.json").exists()
    assert not final.with_suffix(".srt").exists()
    assert not final.with_suffix(".ass").exists()
    assert not list(s.renders.glob(".vyralx-review-*"))
    if mode == "collision":
        assert final.read_bytes() == b"other review created during render"
    else:
        assert not final.exists()
    assert s.source.read_bytes() == b"opaque source bytes"
    assert s.bed.read_bytes() == b"opaque existing music bytes"


@pytest.mark.parametrize("changed", ["artifact", "subtitle", "receipt"])
def test_review_recheck_rejects_changed_bytes_against_original_receipt(approved_factory, changed):
    from pathlib import Path
    s = approved_factory
    result = lp.execute_render_plan(s.plan, data_root=s.root)
    if changed == "artifact":
        target = Path(result["output"])
    elif changed == "subtitle":
        target = Path(result["subtitle_file"])
    else:
        target = Path(result["review_receipt"])
    target.write_bytes(b"changed synthetic review data")
    with pytest.raises(lp.LivePathError):
        lp.verify_factory_review_artifact(result["review_receipt"], expected_receipt_sha256=result["review_receipt_sha256"])


@pytest.mark.parametrize("mode", ["source_revoked", "bed_revoked", "grant_changed", "manifest_removed",
                                   "source_permission_replaced", "bed_permission_replaced", "license_replaced"])
def test_factory_revoked_in_flight_never_issues_review_artifact(approved_factory, mode):
    import hashlib
    import json
    from pathlib import Path
    s = approved_factory
    final = Path(s.plan["destination"])

    def render_then_change_approval(source, destination, preset, **kwargs):
        destination = Path(destination)
        destination.write_bytes(b"opaque render fixture")
        if mode == "source_revoked":
            s.row["owner_reviewed"] = False
            s.save()
        elif mode == "bed_revoked":
            s.row["existing_music_bed"]["source_audio_authorized"] = False
            s.save()
        elif mode == "grant_changed":
            s.row["sha256"] = "0" * 64
            s.save()
        elif mode == "source_permission_replaced":
            s.row["permission_reference"] = "replacement owner source permission 456"
            s.save()
        elif mode == "bed_permission_replaced":
            s.row["existing_music_bed"]["permission_reference"] = "replacement owner audio permission 456"
            s.save()
        elif mode == "license_replaced":
            s.row["license_name"] = "public domain"
            s.save()
        else:
            s.manifest.unlink()
        return str(destination)

    s.render.side_effect = render_then_change_approval
    with pytest.raises(lp.LivePathError, match="no review receipt issued"):
        lp.execute_render_plan(s.plan, data_root=s.root)
    assert s.render.call_count == 1
    s.synth.assert_not_called()
    assert not final.exists()
    assert not final.with_suffix(".srt").exists()
    assert not final.with_suffix(".ass").exists()
    assert not final.with_suffix(".review.json").exists()
    assert not list(s.renders.glob(".vyralx-review-*"))
    if mode in {"source_permission_replaced", "bed_permission_replaced", "license_replaced"}:
        # The new valid grant is not permanently denied; it requires a new
        # review render, and its own exact receipt.
        result = lp.execute_render_plan(s.plan, data_root=s.root)
        proof = lp.verify_factory_review_artifact(
            result["review_receipt"], expected_receipt_sha256=result["review_receipt_sha256"])
        expected_grant = hashlib.sha256(json.dumps(s.row, sort_keys=True,
            separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()
        assert result["approved_grant_sha256"] == proof["grant_sha256"] == expected_grant
        assert result["review_status"] == "pending_review" and result["publish"] is False



@pytest.mark.parametrize("phase", ["artifact_hash", "receipt_link", "directory_fsync"])
def test_factory_grant_changed_at_local_commit_boundary(approved_factory, monkeypatch, phase):
    """A review grant cannot change between completed render and receipt persistence."""
    import os
    import stat
    from pathlib import Path
    s = approved_factory
    final = Path(s.plan["destination"])
    real_receipt, real_link, real_fsync = lp._file_receipt, os.link, os.fsync
    changed = False

    def replace_grant():
        nonlocal changed
        if not changed:
            changed = True
            # Same exact source and bed bytes, valid replacement authorization.
            s.row["permission_reference"] = "replacement exact approval during commit 789"
            s.save()

    def hash_then_replace(path):
        result = real_receipt(path)
        if phase == "artifact_hash" and Path(path).suffix == ".mp4":
            replace_grant()
        return result

    def link_then_replace(source, target, *args, **kwargs):
        result = real_link(source, target, *args, **kwargs)
        if phase == "receipt_link" and str(target).endswith(".review.json"):
            replace_grant()
        return result

    def fsync_then_replace(fd):
        result = real_fsync(fd)
        if phase == "directory_fsync" and stat.S_ISDIR(os.fstat(fd).st_mode):
            replace_grant()
        return result

    monkeypatch.setattr(lp, "_file_receipt", hash_then_replace)
    monkeypatch.setattr(os, "link", link_then_replace)
    monkeypatch.setattr(os, "fsync", fsync_then_replace)
    with pytest.raises(lp.LivePathError, match="no review receipt issued"):
        lp.execute_render_plan(s.plan, data_root=s.root)
    assert changed
    assert s.render.call_count == 1
    s.synth.assert_not_called()
    for suffix in (".mp4", ".srt", ".ass", ".review.json"):
        assert not final.with_suffix(suffix).exists()
    assert not list(s.renders.glob(".vyralx-review-*"))
    assert s.source.read_bytes() == b"opaque source bytes"
    assert s.bed.read_bytes() == b"opaque existing music bytes"
