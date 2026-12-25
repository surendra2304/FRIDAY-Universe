"""Native worker configuration and event contract, no actual microphone/provider."""
import asyncio
import json
from types import SimpleNamespace

import pytest

from friday.voice import language_profiles as lp
from friday.voice import livekit_worker as worker


@pytest.mark.parametrize("profile,codes", [
    ("", ["en-IN", "te-IN"]), ("en-IN", ["en-IN", "te-IN"]),
    ("bilingual", ["en-IN", "te-IN"]), ("te-IN", ["te-IN"]),
    ("ta-IN", ["ta-IN"]),
])
def test_native_script_policy_and_actual_sdk(monkeypatch, profile, codes):
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", profile)
    config = worker._input_transcription_config()
    assert config.language_codes == codes
    assert config.mode == "VERBATIM"
    assert config.custom_vocabulary
    for prompt in (worker._instructions(with_memory=False),
                   worker._unverified_call_instructions()):
        assert "Telugu in Telugu Unicode script" in prompt
        assert "English in Latin script" in prompt
        assert "never translate, romanize Telugu, re-script English" in prompt
        assert "Default to English only" in prompt
    assert "Telugu in Telugu script" in lp.instruction_section()


@pytest.mark.parametrize("unsupported,expected", [
    ({"mode"}, {"language_codes", "custom_vocabulary"}),
    ({"custom_vocabulary"}, {"language_codes", "mode"}),
    ({"mode", "custom_vocabulary"}, {"language_codes"}),
    ({"language_codes"}, {"custom_vocabulary", "mode"}),
    ({"language_codes", "mode", "custom_vocabulary"}, set()),
])
def test_partial_sdk_schema_does_not_discard_supported_language_hints(monkeypatch, unsupported, expected):
    def constructor(**kwargs):
        if unsupported.intersection(kwargs):
            raise TypeError("unsupported fixture field")
        return kwargs
    monkeypatch.setattr(worker, "genai_types", SimpleNamespace(AudioTranscriptionConfig=constructor))
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "")
    config = worker._input_transcription_config()
    assert set(config) == expected
    if "language_codes" in config:
        assert config["language_codes"] == ["en-IN", "te-IN"]


@pytest.mark.asyncio
@pytest.mark.parametrize("text", [
    "మీరు ఎలా ఉన్నారు?", "Please open the documentation.",
    "FRIDAY, ఈరోజు Python API గురించి చెప్పు.",
    "Nenu ala annanu", "ఈ వాక్యం పూర్తి కాలేదు", "తెలుగులో మాట్లాడుదాం.",
])
async def test_provider_text_remains_verbatim_in_ordered_room_events(text):
    received = []
    async def publish(data, reliable, topic):
        assert reliable is True and topic == worker.USER_TRANSCRIPT_TOPIC
        received.append(json.loads(data))
    room = SimpleNamespace(name="fixture", local_participant=SimpleNamespace(publish_data=publish))
    partial = text[:max(1,len(text)//2)]
    first = asyncio.create_task(worker._publish_user_transcript_in_order(None, room, 0, partial, False))
    assert await worker._publish_user_transcript_in_order(first, room, 0, text, True)
    assert received[0]["id"] == received[1]["id"]
    assert received[0]["text"] == partial and received[0]["final"] is False
    assert received[1]["text"] == text and received[1]["final"] is True
