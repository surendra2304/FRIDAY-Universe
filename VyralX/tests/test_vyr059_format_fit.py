"""TASK-VYR-059 step 0: format-fit guard — music-driven performances never
get a commentary voice-over.

Owner ruling 2026-12-03 ~00:03 IST (after uNYeSioHPBY — a dance clip
published with commentary voiceover; the video STAYS public by his
decision, the fix is for all future videos): dance/music/performance
clips keep their ORIGINAL audio, commentary/narration only where it
belongs, and format-fit is a publish gate alongside the held_render_qa
gates. Step 0 lands first: a content-type classifier in viral_remix
(title + channel + scene-record beat summaries/actions) leans
music_driven, and produce_viral_short SKIPs a music_driven candidate
with reason format_fit_music_driven immediately after the
visual-defects gate — before any editorial, TTS, or render work.

Behaviour pinned here:

* tonight's case — a voiceless road-dance candidate (title, channel,
  or beats alone) classifies music_driven and is SKIPPED at the
  guard; generate_editorial is never called;
* carve-outs — stunt / skate / parkour / BMX / gymnastics classify
  commentary_ok and pass the guard (the channel's main format);
* mixed evidence resolves music_driven (fail-closed direction);
* anything else is unknown and passes the guard (step 2's QA gate
  fails closed on unknown provenance at publish time instead);
* word boundaries hold — "rising" is not "sing", "failed" is not
  "fails".

Offline: the audition, vision record, and quality gates are stubbed;
no network, no TTS, no ffmpeg. Every test fails on pristine base
code (no classifier, no guard — the dance candidate sails through to
editorial).

TASK-VYR-115 (owner order 2026-12-03 — video 2 verdict: worst video ever,
"no meaning at all"): the meaning gate + end-to-end watch gate. A clip
reaches the publish queue only with a meaning assessment that passes and
a watch attestation that the final render was watched whole; a missing
assessment/attestation holds the publish job in pending_approval (never
queued), and a meaning REJECT skips the candidate outright. The gates are
pure functions (meaning_gate / watch_gate) tested directly, plus
produce_viral_short wiring tests: PASS+watched queues, REJECT skips,
unassessed/unwatched/failed-watch holds. Every VYR-115 test fails on
pristine base code (no gates, no gate wiring — an unassessed render
queues for publish).
"""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from app.services import viral_remix as vr


# --------------------------------------------------------------------------- #
# fixtures
# --------------------------------------------------------------------------- #
def _dance_record():
    """Tonight's case: a voiceless road-dance clip (uNYeSioHPBY class)."""
    return {
        "beats": [
            {
                "summary": "A young woman dancing on an empty road to loud music",
                "setting": "road",
                "subjects": [{"action": "dancing and spinning", "posture": "moving"}],
                "objects": ["road"],
            },
            {
                "summary": "She keeps dancing as the music builds",
                "setting": "road",
                "subjects": [{"action": "dancing", "posture": "moving"}],
                "objects": [],
            },
            {
                "summary": "Final dance pose on the road",
                "setting": "road",
                "subjects": [{"action": "posing after dancing", "posture": "still"}],
                "objects": [],
            },
        ],
        "event_arc": "dance builds to a final pose",
        "static": False,
    }


def _skate_record():
    return {
        "beats": [
            {
                "summary": "A skateboarder lands a clean trick down a stair set",
                "setting": "street",
                "subjects": [{"action": "skateboarding down stairs", "posture": "crouched"}],
                "objects": ["skateboard"],
            },
            {
                "summary": "The crowd reacts as he rolls away clean",
                "setting": "street",
                "subjects": [{"action": "cheering", "posture": "standing"}],
                "objects": [],
            },
            {
                "summary": "Slow-motion replay of the landing",
                "setting": "street",
                "subjects": [{"action": "watching the replay", "posture": "standing"}],
                "objects": [],
            },
        ],
        "event_arc": "trick lands clean",
        "static": False,
    }


def _plain_record():
    return {
        "beats": [
            {
                "summary": "A man walks down a street and points at a shop",
                "setting": "street",
                "subjects": [{"action": "walking and pointing", "posture": "moving"}],
                "objects": ["shop"],
            },
            {
                "summary": "He stops and looks at the window display",
                "setting": "street",
                "subjects": [{"action": "looking", "posture": "standing"}],
                "objects": ["window"],
            },
            {
                "summary": "He walks on past the shop",
                "setting": "street",
                "subjects": [{"action": "walking", "posture": "moving"}],
                "objects": [],
            },
        ],
        "event_arc": "walk and point",
        "static": False,
    }


# --------------------------------------------------------------------------- #
# classifier: music_driven
# --------------------------------------------------------------------------- #
def test_tonights_case_road_dance_is_music_driven():
    assert (
        vr.classify_content_type(
            "Girl dancing on road", "Dance Vibes", _dance_record()
        )
        == "music_driven"
    )


def test_title_alone_can_flag_music_driven():
    assert vr.classify_content_type("Ballet performance in the park", "", None) == "music_driven"
    assert vr.classify_content_type("She sings the chorus live", "", None) == "music_driven"
    assert vr.classify_content_type("Best music video of the year", "", None) == "music_driven"


def test_beats_alone_can_flag_music_driven():
    record = {
        "beats": [
            {
                "summary": "A singer performs on a small stage",
                "setting": "stage",
                "subjects": [{"action": "singing into a microphone", "posture": "standing"}],
                "objects": ["microphone"],
            }
        ],
        "event_arc": "song builds",
        "static": False,
    }
    assert vr.classify_content_type("Watch this", "", record) == "music_driven"


def test_channel_alone_can_flag_music_driven():
    assert vr.classify_content_type("Watch this", "Dance Shorts", None) == "music_driven"


# --------------------------------------------------------------------------- #
# classifier: commentary_ok carve-outs + mixed + unknown
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "title,record",
    [
        ("Insane stunt jump over a car", None),
        ("Skateboarder lands impossible trick", None),
        ("Parkour across the rooftops", None),
        ("BMX rider clears the gap", None),
        ("Gymnast sticks the landing", None),
        ("Insane skateboard trick down 10 stairs", _skate_record()),
    ],
)
def test_carveouts_are_commentary_ok(title, record):
    assert vr.classify_content_type(title, "Street Clips", record) == "commentary_ok"


def test_mixed_evidence_resolves_music_driven():
    assert (
        vr.classify_content_type("Skateboarder dancing to music", "", _skate_record())
        == "music_driven"
    )
    assert (
        vr.classify_content_type("Stunt show with live music", "", None) == "music_driven"
    )


def test_unknown_passes_through():
    assert vr.classify_content_type("Watch this", "", _plain_record()) == "unknown"
    assert vr.classify_content_type("", "", None) == "unknown"


def test_word_boundaries_hold():
    # "rising" contains "sing" as a substring — it must not fire.
    assert vr.classify_content_type("Rising star stuns crowd", "", None) == "unknown"
    # "failed" is not "fails" — a story about a failure is not a fail clip.
    assert vr.classify_content_type("His business failed", "", None) == "unknown"
    # ...while the real words still fire.
    assert vr.classify_content_type("The singer stuns the crowd", "", None) == "music_driven"
    assert vr.classify_content_type("Epic fails compilation", "", None) == "commentary_ok"


# --------------------------------------------------------------------------- #
# guard inside produce_viral_short
# --------------------------------------------------------------------------- #
def _candidate(**overrides):
    base = dict(
        video_id="uNYeSioHPBY",
        title="Girl dancing on road",
        channel="Dance Vibes",
        category="VIRAL",
        hook="WAIT FOR IT",
        duration=20.0,
        view_count=1000,
        license="",
    )
    base.update(overrides)
    return SimpleNamespace(**base)


def _wire(monkeypatch, tmp_path, record):
    """Stub everything produce_viral_short touches before the guard."""
    render_dir = tmp_path / "renders"
    media_dir = tmp_path / "media"
    settings = SimpleNamespace(
        render_dir=render_dir,
        media_dir=media_dir,
        ffmpeg_bin="ffmpeg",
        viral_quality_gates_enabled=True,
    )
    settings.prepare_directories = lambda: (
        render_dir.mkdir(parents=True, exist_ok=True),
        media_dir.mkdir(parents=True, exist_ok=True),
    )
    monkeypatch.setattr(vr, "get_settings", lambda: settings)
    monkeypatch.setattr(vr, "download_audio_only", lambda *a: tmp_path / "probe.mp3")
    monkeypatch.setattr(
        vr,
        "detect_speech",
        lambda path: SimpleNamespace(has_speech=False, speech_seconds=0.0, text=""),
    )
    monkeypatch.setattr(vr, "download_source_video", lambda *a: tmp_path / "source.mp4")
    monkeypatch.setattr(
        vr,
        "probe_media",
        lambda path: SimpleNamespace(duration=20.0, has_audio=True, width=1080, height=1920),
    )
    monkeypatch.setattr(vr, "existing_upload_titles", lambda db: set())
    monkeypatch.setattr(
        vr.viral_quality,
        "measure_event_arc",
        lambda *a, **k: SimpleNamespace(
            mean_change=0.5, max_change=0.9, static_ratio=0.1, peak_position=0.5
        ),
    )
    monkeypatch.setattr(vr.viral_quality, "arc_gate", lambda arc: (True, "ok"))
    monkeypatch.setattr(vr, "analyze_scene", lambda *a: record)
    monkeypatch.setattr(vr, "record_visual_defects", lambda record: [])
    calls = []

    def fake_editorial(*args, **kwargs):
        calls.append({"args": args, "kwargs": kwargs})
        raise RuntimeError("guard-passed: editorial reached")

    monkeypatch.setattr(vr, "generate_editorial", fake_editorial)
    return calls


def test_guard_skips_road_dance_before_editorial(monkeypatch, tmp_path):
    calls = _wire(monkeypatch, tmp_path, _dance_record())
    result = vr.produce_viral_short(_candidate(), None)
    assert result["status"] == "SKIPPED"
    assert result["reason"] == "format_fit_music_driven"
    assert result["content_type"] == "music_driven"
    assert result["video_id"] == "uNYeSioHPBY"
    assert calls == []  # no editorial, no TTS, no render work


def test_guard_passes_skate_carveout(monkeypatch, tmp_path):
    calls = _wire(monkeypatch, tmp_path, _skate_record())
    candidate = _candidate(
        title="Insane skateboard trick down 10 stairs", channel="Street Clips"
    )
    with pytest.raises(RuntimeError, match="guard-passed"):
        vr.produce_viral_short(candidate, None)
    assert len(calls) == 1  # the guard let it through to editorial


def test_guard_passes_unknown(monkeypatch, tmp_path):
    calls = _wire(monkeypatch, tmp_path, _plain_record())
    candidate = _candidate(title="Watch this", channel="Random Clips")
    with pytest.raises(RuntimeError, match="guard-passed"):
        vr.produce_viral_short(candidate, None)
    assert len(calls) == 1


# --------------------------------------------------------------------------- #
# TASK-VYR-115: meaning gate + end-to-end watch gate (publish gates).
#
# Owner order 2026-12-03 ~03:15 IST (video 2 verdict: worst video ever,
# "no meaning at all"): PUBLISHING IS PAUSED until these gates exist.
# The fixture is a 21-second dog-steals-the-blanket clip whose vision
# record holds the whole point: the dog steals the blanket from the
# sleeping cat, drags it across the room, and the cat gives up. The PASS
# assessment states that point with a payoff the record grounds; the
# REJECT assessments are the exact packages video 2 was — a payoff the
# footage does not hold, and a point carried only by commentary.
# --------------------------------------------------------------------------- #


def _dog_record() -> dict:
    return {
        "beats": [
            {
                "summary": "A dog steals the blanket from the sleeping cat",
                "setting": "living room",
                "subjects": [
                    {"action": "stealing the blanket", "posture": "moving"}
                ],
                "objects": ["blanket"],
            },
            {
                "summary": "The dog drags the blanket across the room while the cat watches",
                "setting": "living room",
                "subjects": [
                    {"action": "dragging the blanket", "posture": "moving"}
                ],
                "objects": ["blanket"],
            },
            {
                "summary": "The cat gives up and curls on the floor",
                "setting": "living room",
                "subjects": [
                    {"action": "curling on the floor", "posture": "still"}
                ],
                "objects": [],
            },
        ],
        "event_arc": "blanket stolen and dragged",
        "static": False,
    }


_DOG_DURATION = 21.0


def _pass_assessment(**overrides) -> dict:
    base = {
        "point": "The dog steals the blanket and the cat lets him keep it",
        "payoff": "The dog drags the blanket across the room",
        "payoff_at_seconds": 14.5,
        "point_source": "footage",
    }
    base.update(overrides)
    return base


def _pass_attestation(render_path, **overrides) -> dict:
    base = {
        "render_path": str(render_path),
        "watched_whole": True,
        "watched_seconds": _DOG_DURATION,
        "narration_matches_visuals": True,
        "makes_sense_whole": True,
    }
    base.update(overrides)
    return base


def test_dog_fixture_passes_format_fit_guard():
    # The VYR-115 fixture must reach the publish gates, not the VYR-059
    # guard: "Dog steals the blanket" / "Pet Clips" matches no music
    # pattern and no commentary-ok pattern, so it is "unknown".
    assert (
        vr.classify_content_type(
            "Dog steals the blanket", "Pet Clips", _dog_record()
        )
        == "unknown"
    )


def test_meaning_gate_passes_grounded_footage_point():
    verdict, reason, details = vr.meaning_gate(
        _pass_assessment(), _dog_record(), duration=_DOG_DURATION
    )
    assert verdict == "PASS"
    assert reason == "meaning_gate_pass"
    assert details["payoff_at_seconds"] == 14.5


def test_meaning_gate_pending_without_assessment():
    assert vr.meaning_gate(None, _dog_record(), duration=_DOG_DURATION) == (
        "PENDING",
        "meaning_gate_unassessed",
        {},
    )


def test_meaning_gate_rejects_missing_point():
    assert vr.meaning_gate(
        _pass_assessment(point=""), _dog_record(), duration=_DOG_DURATION
    )[1] == "meaning_gate_no_point"


def test_meaning_gate_rejects_point_too_short():
    # Two words is not a point a stranger gets in 3 seconds.
    assert vr.meaning_gate(
        _pass_assessment(point="Funny dog"), _dog_record(), duration=_DOG_DURATION
    )[1] == "meaning_gate_point_too_short"


def test_meaning_gate_rejects_point_too_long():
    assert vr.meaning_gate(
        _pass_assessment(point=" ".join(["word"] * 31)),
        _dog_record(),
        duration=_DOG_DURATION,
    )[1] == "meaning_gate_point_too_long"


@pytest.mark.parametrize("point", ["Wait for it", "Watch this", "Funny video"])
def test_meaning_gate_rejects_boilerplate_point(point):
    assert vr.meaning_gate(
        _pass_assessment(point=point), _dog_record(), duration=_DOG_DURATION
    )[1] == "meaning_gate_boilerplate_point"


def test_meaning_gate_rejects_missing_payoff():
    assert vr.meaning_gate(
        _pass_assessment(payoff=""), _dog_record(), duration=_DOG_DURATION
    )[1] == "meaning_gate_no_payoff"


@pytest.mark.parametrize("payoff_at_seconds", [0, 99.0, "soon"])
def test_meaning_gate_rejects_payoff_outside_clip(payoff_at_seconds):
    assert vr.meaning_gate(
        _pass_assessment(payoff_at_seconds=payoff_at_seconds),
        _dog_record(),
        duration=_DOG_DURATION,
    )[1] == "meaning_gate_payoff_outside_clip"


def test_meaning_gate_rejects_commentary_bolt_on():
    # The video-2 package: a random clip with the point carried only by
    # bolted-on commentary is rejected, however good the commentary is.
    assert vr.meaning_gate(
        _pass_assessment(point_source="commentary"),
        _dog_record(),
        duration=_DOG_DURATION,
    )[1] == "meaning_gate_commentary_bolt_on"


@pytest.mark.parametrize("point_source", ["title", "caption", ""])
def test_meaning_gate_rejects_point_not_in_footage(point_source):
    assert vr.meaning_gate(
        _pass_assessment(point_source=point_source),
        _dog_record(),
        duration=_DOG_DURATION,
    )[1] == "meaning_gate_point_not_in_footage"


def test_meaning_gate_rejects_ungrounded_payoff():
    # The payoff names things the footage does not hold.
    assert vr.meaning_gate(
        _pass_assessment(payoff="An elephant trumpets at sunrise"),
        _dog_record(),
        duration=_DOG_DURATION,
    )[1] == "meaning_gate_payoff_ungrounded"


def test_meaning_gate_rejects_unverifiable_without_record():
    assert vr.meaning_gate(
        _pass_assessment(), None, duration=_DOG_DURATION
    )[1] == "meaning_gate_unverifiable"


def test_meaning_gate_rejects_malformed_assessment():
    assert vr.meaning_gate("not a dict", _dog_record(), duration=_DOG_DURATION) == (
        "REJECT",
        "meaning_gate_malformed",
        {},
    )


def test_watch_gate_passes_full_attestation(tmp_path):
    render = tmp_path / "viral-dogblanket01-a1b2c3.mp4"
    verdict, reason, details = vr.watch_gate(
        _pass_attestation(render), render_path=render, duration=_DOG_DURATION
    )
    assert verdict == "PASS"
    assert reason == "watch_gate_pass"
    assert details["duration"] == _DOG_DURATION


def test_watch_gate_pending_without_attestation(tmp_path):
    render = tmp_path / "viral-dogblanket01-a1b2c3.mp4"
    assert vr.watch_gate(None, render_path=render, duration=_DOG_DURATION) == (
        "PENDING",
        "watch_gate_unwatched",
        {},
    )


def test_watch_gate_rejects_render_mismatch(tmp_path):
    render = tmp_path / "viral-dogblanket01-a1b2c3.mp4"
    assert vr.watch_gate(
        _pass_attestation(tmp_path / "other.mp4"),
        render_path=render,
        duration=_DOG_DURATION,
    )[1] == "watch_gate_render_mismatch"


def test_watch_gate_rejects_not_watched_whole(tmp_path):
    render = tmp_path / "viral-dogblanket01-a1b2c3.mp4"
    assert vr.watch_gate(
        _pass_attestation(render, watched_whole=False),
        render_path=render,
        duration=_DOG_DURATION,
    )[1] == "watch_gate_not_watched_whole"


def test_watch_gate_rejects_unmeasured_watch(tmp_path):
    render = tmp_path / "viral-dogblanket01-a1b2c3.mp4"
    attestation = _pass_attestation(render)
    del attestation["watched_seconds"]
    assert vr.watch_gate(attestation, render_path=render, duration=_DOG_DURATION)[1] == (
        "watch_gate_unmeasured"
    )


def test_watch_gate_rejects_partial_watch(tmp_path):
    render = tmp_path / "viral-dogblanket01-a1b2c3.mp4"
    assert vr.watch_gate(
        _pass_attestation(render, watched_seconds=10.0),
        render_path=render,
        duration=_DOG_DURATION,
    )[1] == "watch_gate_partial_watch"


def test_watch_gate_rejects_narration_mismatch(tmp_path):
    render = tmp_path / "viral-dogblanket01-a1b2c3.mp4"
    assert vr.watch_gate(
        _pass_attestation(render, narration_matches_visuals=False),
        render_path=render,
        duration=_DOG_DURATION,
    )[1] == "watch_gate_narration_mismatch"


def test_watch_gate_rejects_no_sense(tmp_path):
    render = tmp_path / "viral-dogblanket01-a1b2c3.mp4"
    assert vr.watch_gate(
        _pass_attestation(render, makes_sense_whole=False),
        render_path=render,
        duration=_DOG_DURATION,
    )[1] == "watch_gate_no_sense"


def test_watch_gate_rejects_malformed_attestation(tmp_path):
    render = tmp_path / "viral-dogblanket01-a1b2c3.mp4"
    assert vr.watch_gate("not a dict", render_path=render, duration=_DOG_DURATION) == (
        "REJECT",
        "watch_gate_malformed",
        {},
    )


# --------------------------------------------------------------------------- #
# produce_viral_short wiring: the gates hold or release the publish job.
# --------------------------------------------------------------------------- #


class _FakeSession115:
    """Records added rows; commit() flushes so ids are assigned (VYR-045)."""

    def __init__(self):
        self.added = []
        self._next = 1

    def add(self, obj):
        self.added.append(obj)

    def flush(self):
        for obj in self.added:
            if getattr(obj, "id", None) is None:
                obj.id = self._next
                self._next += 1

    def commit(self):
        self.flush()

    def query(self, *args, **kwargs):
        raise AssertionError("no queries in the stubbed path")


def _vyr115_candidate(**overrides):
    base = dict(
        video_id="dogblanket01",
        title="Dog steals the blanket",
        channel="Pet Clips",
        category="VIRAL",
        hook="WAIT FOR IT",
        duration=_DOG_DURATION,
        view_count=1000,
        license="",
    )
    base.update(overrides)
    return SimpleNamespace(**base)


def _wire_vyr115(monkeypatch, tmp_path, record):
    """Stub everything produce_viral_short calls up to the gates, plus
    render/caption/persist — so these tests isolate the VYR-115 gates.
    Editorial/narration gates are covered by test_vyr014 / test_vyr045.
    Returns the exact render path the run will produce (the project key
    carries a random suffix, so uuid is pinned to a fixed hex)."""
    render_dir = tmp_path / "renders"
    media_dir = tmp_path / "media"
    settings = SimpleNamespace(
        render_dir=render_dir,
        media_dir=media_dir,
        ffmpeg_bin="ffmpeg",
        viral_quality_gates_enabled=True,
        viral_music_bed_enabled=True,
        autonomous_publish_privacy="unlisted",
        crosspost_export_enabled=False,
    )
    settings.prepare_directories = lambda: (
        render_dir.mkdir(parents=True, exist_ok=True),
        media_dir.mkdir(parents=True, exist_ok=True),
    )
    monkeypatch.setattr(vr, "get_settings", lambda: settings)
    monkeypatch.setattr(vr, "download_audio_only", lambda *a: tmp_path / "probe.mp3")
    monkeypatch.setattr(
        vr,
        "detect_speech",
        lambda path: SimpleNamespace(has_speech=False, speech_seconds=0.0, text=""),
    )
    monkeypatch.setattr(vr, "download_source_video", lambda *a: tmp_path / "source.mp4")
    monkeypatch.setattr(
        vr,
        "probe_media",
        lambda path: SimpleNamespace(duration=21.0, has_audio=True, width=1080, height=1920),
    )
    monkeypatch.setattr(vr, "existing_upload_titles", lambda db: set())
    monkeypatch.setattr(
        vr.viral_quality,
        "measure_event_arc",
        lambda *a, **k: SimpleNamespace(
            mean_change=0.5, max_change=0.9, static_ratio=0.1, peak_position=0.5
        ),
    )
    monkeypatch.setattr(vr.viral_quality, "arc_gate", lambda arc: (True, "ok"))
    monkeypatch.setattr(vr, "analyze_scene", lambda *a: record)
    monkeypatch.setattr(vr, "record_visual_defects", lambda record: [])
    monkeypatch.setattr(
        vr,
        "generate_editorial",
        lambda *a, **k: {
            "commentary": "The dog steals the blanket while the cat watches.",
            "title": "Dog Steals The Blanket",
            "description": "A dog steals the blanket and the cat lets him keep it.",
            "hashtags": "",
        },
    )
    monkeypatch.setattr(vr.viral_quality, "check_consistency", lambda **k: [])
    monkeypatch.setattr(vr.viral_quality, "check_structure", lambda **k: [])
    monkeypatch.setattr(vr.viral_quality, "check_script_length", lambda **k: [])
    monkeypatch.setattr(vr.viral_quality, "evaluate_narration_fit", lambda **k: [])
    monkeypatch.setattr(
        vr,
        "build_scene_tracks",
        lambda *a, **k: {
            "total_seconds": 21.0,
            "narration_path": tmp_path / "narration.wav",
            "beats": [],
        },
    )
    monkeypatch.setattr(vr, "_last_sentence_coverage", lambda *a, **k: 1.0)
    monkeypatch.setattr(
        vr,
        "build_commentary_cues",
        lambda tracks, script: [
            {"start": 0.0, "end": 2.0, "text": "The dog steals the blanket"}
        ],
    )
    monkeypatch.setattr(
        "app.services.viral_bgm.prepare_music_bed",
        lambda *a, **k: (tmp_path / "bed.wav", "synth-bed"),
    )

    def _fake_render(*args, **kwargs):
        out = Path(args[1])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.touch()
        return out

    monkeypatch.setattr(vr, "render_scene_timed", _fake_render)
    monkeypatch.setattr(
        vr,
        "check_render_caption_tracks",
        lambda *a, **k: (
            True,
            "single_caption_track",
            [{"y": 0.85, "start": 0.0, "end": 1.0, "text": "hello"}],
        ),
    )
    monkeypatch.setattr(
        vr,
        "build_metadata",
        lambda *a, **k: {"title": "T", "description": "D", "tags": [], "category_id": ""},
    )
    monkeypatch.setattr(
        vr.uuid, "uuid4", lambda: SimpleNamespace(hex="a1b2c3d4e5f6")
    )
    return render_dir / "viral-dogblanket01-a1b2c3.mp4"


def _publish_jobs(session):
    return [o for o in session.added if type(o).__name__ == "PublishJob"]


def test_produce_queues_when_meaning_passes_and_render_watched(monkeypatch, tmp_path):
    render_path = _wire_vyr115(monkeypatch, tmp_path, _dog_record())
    session = _FakeSession115()
    result = vr.produce_viral_short(
        _vyr115_candidate(),
        session,
        publish=True,
        meaning_assessment=_pass_assessment(),
        watch_attestation=_pass_attestation(render_path),
    )
    assert result["status"] == "QUEUED_FOR_PUBLISH"
    assert result["meaning_gate"] == "PASS"
    assert result["watch_gate"] == "PASS"
    assert result["publish_blocked_reason"] is None
    assert result["publish_job_status"] == "queued"
    jobs = _publish_jobs(session)
    assert len(jobs) == 1
    assert jobs[0].status == "queued"
    assert jobs[0].approved_at is not None


def test_produce_skips_meaning_rejected_candidate(monkeypatch, tmp_path):
    _wire_vyr115(monkeypatch, tmp_path, _dog_record())
    session = _FakeSession115()
    result = vr.produce_viral_short(
        _vyr115_candidate(),
        session,
        publish=True,
        meaning_assessment=_pass_assessment(
            payoff="An elephant trumpets at sunrise"
        ),
    )
    assert result["status"] == "SKIPPED"
    assert result["reason"] == "meaning_gate_payoff_ungrounded"
    assert result["meaning_gate"] == "REJECT"
    assert session.added == []  # nothing persisted, no publish job


def test_produce_skips_commentary_bolt_on(monkeypatch, tmp_path):
    _wire_vyr115(monkeypatch, tmp_path, _dog_record())
    session = _FakeSession115()
    result = vr.produce_viral_short(
        _vyr115_candidate(),
        session,
        publish=True,
        meaning_assessment=_pass_assessment(point_source="commentary"),
    )
    assert result["status"] == "SKIPPED"
    assert result["reason"] == "meaning_gate_commentary_bolt_on"
    assert session.added == []


def test_produce_holds_unassessed_render_pending_approval(monkeypatch, tmp_path):
    _wire_vyr115(monkeypatch, tmp_path, _dog_record())
    session = _FakeSession115()
    result = vr.produce_viral_short(_vyr115_candidate(), session, publish=True)
    # A publish job exists, but it is HELD: status QUEUED_FOR_PUBLISH
    # means a job was created; publish_job_status is authoritative.
    assert result["status"] == "QUEUED_FOR_PUBLISH"
    assert result["meaning_gate"] == "PENDING"
    assert result["publish_blocked_reason"] == "meaning_gate_unassessed"
    assert result["publish_job_status"] == "pending_approval"
    jobs = _publish_jobs(session)
    assert len(jobs) == 1
    assert jobs[0].status == "pending_approval"
    assert jobs[0].approved_at is None


def test_produce_holds_unwatched_render_pending_approval(monkeypatch, tmp_path):
    _wire_vyr115(monkeypatch, tmp_path, _dog_record())
    session = _FakeSession115()
    result = vr.produce_viral_short(
        _vyr115_candidate(),
        session,
        publish=True,
        meaning_assessment=_pass_assessment(),
    )
    assert result["meaning_gate"] == "PASS"
    assert result["watch_gate"] == "PENDING"
    assert result["publish_blocked_reason"] == "watch_gate_unwatched"
    assert result["publish_job_status"] == "pending_approval"
    jobs = _publish_jobs(session)
    assert len(jobs) == 1
    assert jobs[0].status == "pending_approval"


def test_produce_holds_failed_watch_pending_approval(monkeypatch, tmp_path):
    render_path = _wire_vyr115(monkeypatch, tmp_path, _dog_record())
    session = _FakeSession115()
    result = vr.produce_viral_short(
        _vyr115_candidate(),
        session,
        publish=True,
        meaning_assessment=_pass_assessment(),
        watch_attestation=_pass_attestation(
            render_path, narration_matches_visuals=False
        ),
    )
    assert result["meaning_gate"] == "PASS"
    assert result["watch_gate"] == "REJECT"
    assert result["publish_blocked_reason"] == "watch_gate_narration_mismatch"
    assert result["publish_job_status"] == "pending_approval"
    jobs = _publish_jobs(session)
    assert len(jobs) == 1
    assert jobs[0].status == "pending_approval"
    # The render is kept for review — only the publish is blocked.
    renders = [o for o in session.added if type(o).__name__ == "RenderJob"]
    assert len(renders) == 1
    assert renders[0].status == "completed"


# --------------------------------------------------------------------------- #
# TASK-P22-334 Steps 1-2: subtitle-style check + meaning check
# (subtitle-shorts lane).
#
# Owner directive 2026-12-03 03:19 IST (WATCH522 §5): subtitle-shorts is
# THE lane — already-edited clips with their own voice/audio and NO
# burned-in subtitles; VyralX adds ONLY subtitles per the reference spec
# measured 03:33 IST from the PEYT20 Solo Leveling clip: one line, ALL
# CAPS, bold heavy condensed slightly italic, ~52-57% frame height, cap
# height ~3-4%, white + thick black outline + soft glow, NO box; KARAOKE
# (spoken word bright cyan); captions vanish in silent/action beats. NO
# voiceover/commentary ever.
#
# Step 1 is the subtitle-style gate (pure function + wiring): the
# reference style passes, every violation class rejects with its own
# reason, and a REJECT blocks the publish (pending_approval, render
# kept). Step 2 is the meaning check: VYR-115's meaning_gate (merged PR
# #3239) already runs in produce_viral_short before anything is
# persisted — no second gate is added; the wiring tests prove a meaning
# REJECT still skips outright even when a conforming subtitle style is
# supplied, and that all three verdicts ride the render audit trail.
# Every test here fails on pristine base code (no gate, no wiring —
# produce_viral_short takes no subtitle_style argument).
# --------------------------------------------------------------------------- #


def _reference_cues():
    """Two conforming karaoke rows for the dog-blanket clip."""
    return [
        {
            "start": 0.0,
            "end": 2.0,
            "text": "THE DOG STEALS THE BLANKET",
            "words": [
                {"text": "THE", "start": 0.0, "end": 0.4},
                {"text": "DOG", "start": 0.4, "end": 0.9},
                {"text": "STEALS", "start": 0.9, "end": 1.4},
                {"text": "THE", "start": 1.4, "end": 1.6},
                {"text": "BLANKET", "start": 1.6, "end": 2.0},
            ],
        },
        {
            "start": 2.0,
            "end": 4.0,
            "text": "THE CAT LETS HIM KEEP IT",
            "words": [
                {"text": "THE", "start": 2.0, "end": 2.3},
                {"text": "CAT", "start": 2.3, "end": 2.7},
                {"text": "LETS", "start": 2.7, "end": 3.0},
                {"text": "HIM", "start": 3.0, "end": 3.3},
                {"text": "KEEP", "start": 3.3, "end": 3.6},
                {"text": "IT", "start": 3.6, "end": 4.0},
            ],
        },
    ]


def test_subtitle_style_reference_style_passes():
    verdict, reason, details = vr.subtitle_style_gate(
        vr.subtitle_shorts_style(), _reference_cues()
    )
    assert verdict == "PASS"
    assert reason == "subtitle_style_pass"
    # Cap height 3.6% and band centre 54.5% — inside the spec ranges.
    assert details["cap_height_fraction"] == pytest.approx(0.0365, abs=0.001)
    assert details["band_fraction"] == pytest.approx(0.5448, abs=0.001)
    assert details["cue_count"] == 2


def test_subtitle_style_pending_without_style():
    assert vr.subtitle_style_gate(None, _reference_cues()) == (
        "PENDING",
        "subtitle_style_unassessed",
        {},
    )


def test_subtitle_style_pending_without_cues():
    verdict, reason, _details = vr.subtitle_style_gate(
        vr.subtitle_shorts_style(), None
    )
    assert verdict == "PENDING"
    assert reason == "subtitle_style_cues_missing"


def test_subtitle_style_rejects_malformed_style():
    assert vr.subtitle_style_gate("not a dict", _reference_cues()) == (
        "REJECT",
        "subtitle_style_malformed",
        {},
    )


@pytest.mark.parametrize(
    "override,reason",
    [
        ({"bold": False}, "subtitle_style_not_bold"),
        ({"italic": False}, "subtitle_style_not_italic"),
        ({"scale_x": 120}, "subtitle_style_not_condensed"),
        ({"fontsize": 150}, "subtitle_style_cap_height"),
        ({"fontsize": 60}, "subtitle_style_cap_height"),
        ({"primary_colour": "#FFE500"}, "subtitle_style_not_white"),
        ({"outline_colour": "#333333"}, "subtitle_style_outline_not_black"),
        ({"outline": 5.0}, "subtitle_style_outline_thin"),
        ({"shadow": 0}, "subtitle_style_no_glow"),
        ({"border_style": 3}, "subtitle_style_border_style"),
        ({"margin_v": 400}, "subtitle_style_band"),
        ({"margin_v": 100}, "subtitle_style_band"),
        ({"karaoke_colour": "#FFE500"}, "subtitle_style_karaoke_colour"),
    ],
)
def test_subtitle_style_rejects_style_violations(override, reason):
    style = vr.subtitle_shorts_style()
    style.update(override)
    assert vr.subtitle_style_gate(style, _reference_cues())[1] == reason


def test_subtitle_style_rejects_legacy_channel_style():
    # The old AntonBold channel style (120pt, not bold/italic flags, no
    # glow, lower-third band) does NOT conform to the reference spec —
    # the gate is not vacuous, and the subtitle-shorts lane needs its
    # own style constant rather than reusing AntonBold.
    legacy = {
        "font": "Anton",
        "fontsize": 120,
        "bold": False,
        "italic": False,
        "scale_x": 100,
        "primary_colour": "#FFFFFF",
        "outline_colour": "#000000",
        "border_style": 1,
        "outline": 13.0,
        "shadow": 0,
        "alignment": 2,
        "margin_v": 400,
        "karaoke_colour": "#00FFFF",
    }
    assert vr.subtitle_style_gate(legacy, _reference_cues())[1] == (
        "subtitle_style_not_bold"
    )


def test_subtitle_style_rejects_no_cues():
    assert vr.subtitle_style_gate(vr.subtitle_shorts_style(), [])[1] == (
        "subtitle_style_no_cues"
    )


def test_subtitle_style_rejects_multi_line_cue():
    cues = _reference_cues()
    cues[0]["text"] = "THE DOG STEALS\\NTHE BLANKET"
    assert vr.subtitle_style_gate(vr.subtitle_shorts_style(), cues)[1] == (
        "subtitle_style_multi_line"
    )


def test_subtitle_style_rejects_lowercase_cue():
    cues = _reference_cues()
    cues[0]["text"] = "The dog steals the blanket"
    assert vr.subtitle_style_gate(vr.subtitle_shorts_style(), cues)[1] == (
        "subtitle_style_not_caps"
    )


def test_subtitle_style_rejects_cue_without_karaoke_words():
    cues = _reference_cues()
    del cues[0]["words"]
    assert vr.subtitle_style_gate(vr.subtitle_shorts_style(), cues)[1] == (
        "subtitle_style_no_karaoke_words"
    )


def test_subtitle_style_rejects_karaoke_word_outside_cue():
    cues = _reference_cues()
    cues[0]["words"][0]["end"] = 9.9
    assert vr.subtitle_style_gate(vr.subtitle_shorts_style(), cues)[1] == (
        "subtitle_style_bad_karaoke_timing"
    )


def test_subtitle_style_rejects_phrase_overlap():
    cues = _reference_cues()
    cues[1]["start"] = 1.5
    cues[1]["words"][0]["start"] = 1.5
    assert vr.subtitle_style_gate(vr.subtitle_shorts_style(), cues)[1] == (
        "subtitle_style_phrase_overlap"
    )


def test_subtitle_style_rejects_cue_in_silence():
    assert vr.subtitle_style_gate(
        vr.subtitle_shorts_style(),
        _reference_cues(),
        silence_spans=[(1.0, 1.5)],
    )[1] == "subtitle_style_cue_in_silence"


def test_subtitle_style_passes_with_silence_map_when_clear():
    verdict, _reason, details = vr.subtitle_style_gate(
        vr.subtitle_shorts_style(),
        _reference_cues(),
        silence_spans=[(4.5, 6.0)],
    )
    assert verdict == "PASS"
    assert details["silence_check"] == "checked 1 silent spans"


# --------------------------------------------------------------------------- #
# produce_viral_short wiring: subtitle-style verdict rides the guard.
# --------------------------------------------------------------------------- #


def _wire_subtitle_style(monkeypatch, tmp_path, cues):
    """_wire_vyr115, but the render's cues are the subtitle plan."""
    render_path = _wire_vyr115(monkeypatch, tmp_path, _dog_record())
    monkeypatch.setattr(
        vr, "build_commentary_cues", lambda tracks, script: cues
    )
    return render_path


def test_produce_queues_when_all_three_gates_pass(monkeypatch, tmp_path):
    render_path = _wire_subtitle_style(
        monkeypatch, tmp_path, _reference_cues()
    )
    session = _FakeSession115()
    result = vr.produce_viral_short(
        _vyr115_candidate(),
        session,
        publish=True,
        meaning_assessment=_pass_assessment(),
        watch_attestation=_pass_attestation(render_path),
        subtitle_style=vr.subtitle_shorts_style(),
    )
    assert result["status"] == "QUEUED_FOR_PUBLISH"
    assert result["subtitle_style"] == "PASS"
    assert result["meaning_gate"] == "PASS"
    assert result["watch_gate"] == "PASS"
    assert result["publish_blocked_reason"] is None
    assert result["publish_job_status"] == "queued"
    jobs = _publish_jobs(session)
    assert len(jobs) == 1
    assert jobs[0].status == "queued"


def test_produce_holds_subtitle_style_reject_pending_approval(
    monkeypatch, tmp_path
):
    render_path = _wire_subtitle_style(
        monkeypatch, tmp_path, _reference_cues()
    )
    session = _FakeSession115()
    bad_style = vr.subtitle_shorts_style()
    bad_style["border_style"] = 3  # opaque box — forbidden by the spec
    result = vr.produce_viral_short(
        _vyr115_candidate(),
        session,
        publish=True,
        meaning_assessment=_pass_assessment(),
        watch_attestation=_pass_attestation(render_path),
        subtitle_style=bad_style,
    )
    assert result["status"] == "QUEUED_FOR_PUBLISH"
    assert result["subtitle_style"] == "REJECT"
    assert result["subtitle_style_reason"] == "subtitle_style_border_style"
    assert result["publish_blocked_reason"] == "subtitle_style_border_style"
    assert result["publish_job_status"] == "pending_approval"
    jobs = _publish_jobs(session)
    assert len(jobs) == 1
    assert jobs[0].status == "pending_approval"
    assert jobs[0].approved_at is None
    # The render is kept for review — only the publish is blocked.
    renders = [o for o in session.added if type(o).__name__ == "RenderJob"]
    assert len(renders) == 1
    assert renders[0].status == "completed"


def test_produce_skips_meaning_reject_despite_passing_subtitle_style(
    monkeypatch, tmp_path
):
    _wire_subtitle_style(monkeypatch, tmp_path, _reference_cues())
    session = _FakeSession115()
    result = vr.produce_viral_short(
        _vyr115_candidate(),
        session,
        publish=True,
        meaning_assessment=_pass_assessment(
            payoff="An elephant trumpets at sunrise"
        ),
        subtitle_style=vr.subtitle_shorts_style(),
    )
    # Step 2: the meaning check still governs — a conforming subtitle
    # plan never promotes a clip with no grounded point.
    assert result["status"] == "SKIPPED"
    assert result["reason"] == "meaning_gate_payoff_ungrounded"
    assert result["meaning_gate"] == "REJECT"
    assert result["subtitle_style"] == "PASS"
    assert session.added == []  # nothing persisted, no publish job


def test_produce_subtitle_gate_noop_without_style(monkeypatch, tmp_path):
    # The commentary lane passes no subtitle style: the gate does not
    # run and existing behaviour is byte-identical to the VYR-115 tests.
    render_path = _wire_vyr115(monkeypatch, tmp_path, _dog_record())
    session = _FakeSession115()
    result = vr.produce_viral_short(
        _vyr115_candidate(),
        session,
        publish=True,
        meaning_assessment=_pass_assessment(),
        watch_attestation=_pass_attestation(render_path),
    )
    assert result["subtitle_style"] == "subtitle_style_not_run"
    assert result["subtitle_style_reason"] == ""
    assert result["publish_job_status"] == "queued"
