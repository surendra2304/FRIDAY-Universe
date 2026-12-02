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
"""
from __future__ import annotations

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
