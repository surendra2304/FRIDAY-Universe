"""TASK-IG-VOI-03 — Indian-language voice profiles.

Source idea: reel DV563QjD0Ft (business AI voice agents with
Indian-language support). These tests pin:

- the profile table: the eleven launch profiles, well-formed BCP-47
  codes, resolvable by code or name in any case;
- the default contract (TASK-VOI-042, P0 2026-11-25): NO profile
  configured means the session language is en-IN — the model is
  built with language="en-IN" and the instruction section names
  English (India). Native mirroring was the 2026-11-25 failure
  (owner's English transcribed in Hindi/Telugu script); an explicit
  FRIDAY_VOICE_LANGUAGE still overrides the default, and junk
  values fall back to en-IN, never to mirroring;
- the configured path: the model is built with the profile's code;
- the degradation path: a plugin generation that rejects the
  language option builds without it instead of losing the call.

Worker tests need the livekit stack and skip where it is absent
(CI installs FRIDAY's requirements and runs them).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from friday.voice import language_profiles as lp  # noqa: E402


# ---------------------------------------------------------------------------
# Profile table + resolution (pure)
# ---------------------------------------------------------------------------

def test_eleven_indian_language_profiles_with_wellformed_codes():
    assert len(lp.PROFILES) == 11
    for code, profile in lp.PROFILES.items():
        assert re.fullmatch(r"[a-z]{2,3}-[A-Z]{2}", code), code
        assert profile.code == code
        assert profile.name and profile.native_name


@pytest.mark.parametrize("value,code", [
    ("te-IN", "te-IN"), ("te_in", "te-IN"), ("TE-IN", "te-IN"),
    ("Telugu", "te-IN"), ("telugu", "te-IN"),
    ("hi-IN", "hi-IN"), ("Hindi", "hi-IN"),
    ("en-IN", "en-IN"), ("English (India)", "en-IN"),
    (" ur-IN ", "ur-IN"),
])
def test_resolve_by_code_or_name(value, code):
    profile = lp.resolve(value)
    assert profile is not None and profile.code == code


@pytest.mark.parametrize("value", ["", None, "klingon", "xx-YY", "te"])
def test_unresolvable_values_mean_no_profile(value):
    assert lp.resolve(value) is None
    assert lp.configured_language({"FRIDAY_VOICE_LANGUAGE": value or ""}) is None


def test_configured_language_reads_the_env_name():
    assert lp.configured_language({"FRIDAY_VOICE_LANGUAGE": "ta-IN"}) == "ta-IN"
    assert lp.configured_language({}) is None


def test_effective_language_defaults_to_en_in():
    # TASK-VOI-042: unset, empty and junk all land on the pinned
    # default — never on None (mirroring was the failure mode).
    assert lp.effective_language({}) == "en-IN"
    assert lp.effective_language({"FRIDAY_VOICE_LANGUAGE": ""}) == "en-IN"
    assert lp.effective_language({"FRIDAY_VOICE_LANGUAGE": "klingon"}) == "en-IN"
    assert lp.effective_language({"FRIDAY_VOICE_LANGUAGE": "te-IN"}) == "te-IN"


def test_instruction_section_names_the_default_language():
    # TASK-VOI-042: the section is present on every call now — the
    # model is told English (India) from the first word unless the
    # user switches language mid-call.
    section = lp.instruction_section({})
    assert "English (India)" in section and "en-IN" in section
    assert "primarily" in section
    junk = lp.instruction_section({"FRIDAY_VOICE_LANGUAGE": "klingon"})
    assert "en-IN" in junk


def test_instruction_section_names_the_profile():
    section = lp.instruction_section({"FRIDAY_VOICE_LANGUAGE": "telugu"})
    assert "Telugu" in section and "te-IN" in section
    assert "primarily" in section


# ---------------------------------------------------------------------------
# Bilingual mode (TASK-P18-01)
# ---------------------------------------------------------------------------

def test_bilingual_resolves_to_primary_en_in():
    profile = lp.resolve("bilingual")
    assert profile is not None and profile.code == "en-IN"
    assert lp.resolve("BILINGUAL") is not None
    assert lp.resolve(" bilingual ") is not None
    # The model language stays en-IN in bilingual mode (Gemini Live
    # takes one language code); only the transcription list widens.
    assert lp.configured_language({"FRIDAY_VOICE_LANGUAGE": "bilingual"}) == "en-IN"
    assert lp.effective_language({"FRIDAY_VOICE_LANGUAGE": "bilingual"}) == "en-IN"
    # The eleven-row profile table is untouched by the bilingual mode.
    assert len(lp.PROFILES) == 11
    assert "bilingual" not in lp.PROFILES


def test_is_bilingual():
    assert lp.is_bilingual({"FRIDAY_VOICE_LANGUAGE": "bilingual"})
    assert lp.is_bilingual({"FRIDAY_VOICE_LANGUAGE": "BILINGUAL"})
    assert lp.is_bilingual({"FRIDAY_VOICE_LANGUAGE": " bilingual "})
    assert not lp.is_bilingual({})
    assert not lp.is_bilingual({"FRIDAY_VOICE_LANGUAGE": "te-IN"})
    assert not lp.is_bilingual({"FRIDAY_VOICE_LANGUAGE": "klingon"})


def test_effective_transcription_codes_never_empty():
    # TASK-P18-01: bilingual anchors [en-IN, te-IN]; every other
    # value anchors the single effective language. An empty list is
    # the VOI-042 auto-detect failure mode and is unreachable.
    assert lp.effective_transcription_codes({}) == ["en-IN"]
    assert lp.effective_transcription_codes({"FRIDAY_VOICE_LANGUAGE": ""}) == ["en-IN"]
    assert lp.effective_transcription_codes({"FRIDAY_VOICE_LANGUAGE": "bilingual"}) == ["en-IN", "te-IN"]
    assert lp.effective_transcription_codes({"FRIDAY_VOICE_LANGUAGE": "te-IN"}) == ["te-IN"]
    assert lp.effective_transcription_codes({"FRIDAY_VOICE_LANGUAGE": "klingon"}) == ["en-IN"]
    for env in (
        {},
        {"FRIDAY_VOICE_LANGUAGE": ""},
        {"FRIDAY_VOICE_LANGUAGE": "bilingual"},
        {"FRIDAY_VOICE_LANGUAGE": "klingon"},
    ):
        codes = lp.effective_transcription_codes(env)
        assert codes, env
        assert all(isinstance(c, str) and c for c in codes)


def test_instruction_section_bilingual_mirrors():
    section = lp.instruction_section({"FRIDAY_VOICE_LANGUAGE": "bilingual"})
    assert "English (India)" in section and "en-IN" in section
    assert "Telugu" in section and "te-IN" in section
    assert "mirror" in section
    assert "inside one sentence" in section
    assert "Telugu script" in section and "Latin script" in section
    assert "primarily" not in section


# ---------------------------------------------------------------------------
# Worker wiring (needs the livekit stack; CI runs these)
# ---------------------------------------------------------------------------

class _FakeRealtimeModel:
    calls: list = []
    reject_language = False

    def __init__(self, **kwargs):
        if type(self).reject_language and "language" in kwargs:
            raise TypeError("unexpected keyword argument 'language'")
        type(self).calls.append(kwargs)
        self.kwargs = kwargs


@pytest.fixture()
def fake_plugin(monkeypatch):
    pytest.importorskip("livekit.agents")
    from friday.voice import livekit_worker as worker

    _FakeRealtimeModel.calls = []
    _FakeRealtimeModel.reject_language = False
    monkeypatch.setattr(
        worker, "_lk_google",
        SimpleNamespace(realtime=SimpleNamespace(RealtimeModel=_FakeRealtimeModel)),
    )
    monkeypatch.setattr(
        worker, "genai_types",
        SimpleNamespace(HttpOptions=lambda **kw: object(), AudioTranscriptionConfig=_RecordingTranscriptionConfig),
    )
    return worker


def test_default_build_pins_en_in(fake_plugin, monkeypatch):
    # TASK-VOI-042: no profile configured pins en-IN — the model is
    # built with language="en-IN", never without a language.
    monkeypatch.delenv("FRIDAY_VOICE_LANGUAGE", raising=False)
    worker = fake_plugin
    assert worker._voice_language() == "en-IN"
    model = worker._build_realtime_model("key", "instructions")
    assert model is not None
    assert _FakeRealtimeModel.calls[0]["language"] == "en-IN"


def test_profile_build_passes_the_language_code(fake_plugin, monkeypatch):
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "te-IN")
    worker = fake_plugin
    assert worker._voice_language() == "te-IN"
    model = worker._build_realtime_model("key", "instructions")
    assert model is not None
    assert _FakeRealtimeModel.calls[0]["language"] == "te-IN"


def test_bilingual_build_keeps_model_language_en_in(fake_plugin, monkeypatch):
    # TASK-P18-01: bilingual mode keeps the single primary model
    # language en-IN (Gemini Live takes one code); the widening
    # happens on the transcription side, not the model language.
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "bilingual")
    worker = fake_plugin
    assert worker._voice_language() == "en-IN"
    assert worker._voice_transcription_codes() == ["en-IN", "te-IN"]
    model = worker._build_realtime_model("key", "instructions")
    assert model is not None
    assert _FakeRealtimeModel.calls[0]["language"] == "en-IN"


class _RecordingTranscriptionConfig:
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        for key, value in kwargs.items():
            setattr(self, key, value)


def test_bilingual_transcription_anchors_both_codes(monkeypatch):
    # TASK-P18-01: the STT anchor list is [en-IN, te-IN] in
    # bilingual mode and the single effective language otherwise —
    # never empty (the VOI-042 auto-detect failure mode).
    pytest.importorskip("livekit.agents")
    from friday.voice import livekit_worker as worker

    monkeypatch.setattr(
        worker,
        "genai_types",
        SimpleNamespace(AudioTranscriptionConfig=_RecordingTranscriptionConfig),
    )
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "bilingual")
    cfg = worker._input_transcription_config()
    assert cfg is not None
    assert list(cfg.language_codes) == ["en-IN", "te-IN"]
    assert list(cfg.custom_vocabulary) == list(worker._FLEET_VOCABULARY)
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "klingon")
    cfg = worker._input_transcription_config()
    assert list(cfg.language_codes) == ["en-IN"]
    monkeypatch.delenv("FRIDAY_VOICE_LANGUAGE", raising=False)
    cfg = worker._input_transcription_config()
    assert list(cfg.language_codes) == ["en-IN"]


def test_plugin_without_language_option_degrades_not_dies(fake_plugin, monkeypatch):
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "hi-IN")
    _FakeRealtimeModel.reject_language = True
    worker = fake_plugin
    model = worker._build_realtime_model("key", "instructions")
    assert model is not None
    assert len(_FakeRealtimeModel.calls) == 1
    assert "language" not in _FakeRealtimeModel.calls[0]


def test_build_failure_still_returns_none(fake_plugin, monkeypatch):
    monkeypatch.delenv("FRIDAY_VOICE_LANGUAGE", raising=False)

    class _Boom:
        def __init__(self, **kwargs):
            raise ValueError("no model for you")

    monkeypatch.setattr(
        fake_plugin, "_lk_google",
        SimpleNamespace(realtime=SimpleNamespace(RealtimeModel=_Boom)),
    )
    assert fake_plugin._build_realtime_model("key", "instructions") is None


def test_owner_bilingual_review_overlay_uses_real_sdk_constructor(monkeypatch):
    import socket
    from google.genai import types as actual_types
    from friday.voice import livekit_worker as worker

    artifact = Path(__file__).resolve().parents[1] / "config" / "owner-voice.env.example"
    owner_setting = next(line.split("=", 1)[1] for line in artifact.read_text().splitlines()
                         if line.startswith("FRIDAY_VOICE_LANGUAGE="))
    assert owner_setting == "bilingual"
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", owner_setting)
    monkeypatch.setenv("FRIDAY_VOICE_LIVE_MODEL", "gemini-3.8-live")
    monkeypatch.setattr(worker, "genai_types", actual_types)
    def deny_network(*args, **kwargs):
        raise AssertionError("No provider/network connection allowed")
    monkeypatch.setattr(socket.socket, "connect", deny_network)
    monkeypatch.setattr(socket, "create_connection", deny_network)
    cfg = worker._input_transcription_config()
    assert isinstance(cfg, actual_types.AudioTranscriptionConfig)
    assert list(cfg.language_codes) == ["en-IN", "te-IN"]
    # Construct the deployed plugin's real model only; never call session(),
    # connect or use a credential. Constructor retains the two anchors.
    model = worker._build_realtime_model("SYNTHETIC-NOT-A-KEY", "synthetic bilingual fixture")
    assert model is not None
    assert list(model._opts.input_audio_transcription.language_codes) == ["en-IN", "te-IN"]
    assert worker._voice_model() == "gemini-3.8-live"


def test_explicit_bilingual_cannot_silently_drop_transcription_config(fake_plugin, monkeypatch):
    worker = fake_plugin
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "bilingual")
    class RejectConfig:
        def __init__(self, **kwargs):
            if "input_audio_transcription" in kwargs:
                raise TypeError("synthetic unsupported config")
    monkeypatch.setattr(worker, "_lk_google", SimpleNamespace(
        realtime=SimpleNamespace(RealtimeModel=RejectConfig)))
    assert worker._build_realtime_model("fake", "fixture") is None
    # English-only defaults still take the existing older-SDK compatibility path.
    monkeypatch.delenv("FRIDAY_VOICE_LANGUAGE", raising=False)
    assert worker._build_realtime_model("fake", "fixture") is not None
