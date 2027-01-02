"""UTP-023: hearing / understanding / speaking are separate claims."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from voice_baseline import evaluate_probe, run_baseline


def fixture(**kw):
    base = {"probe_id": "en-quiet-1", "language": "en", "condition": "quiet",
            "expected_transcript": "what is the weather today",
            "expected_intent": "weather_query"}
    base.update(kw)
    return base


def observation(**kw):
    base = {"transcript": "What is the weather today?",
            "intent": "weather_query",
            "response_text": "It is sunny and warm.",
            "audio_bytes_len": 48000, "playback_ok": True,
            "speech_end_ms": 1000, "first_audio_ms": 1450}
    base.update(kw)
    return base


def test_quiet_probe_passes_all_three_separately():
    r = evaluate_probe(fixture(), observation())
    assert r["ok"] is True and r["failures"] == []
    assert r["hearing"]["match"] is True
    assert r["understanding"]["match"] is True
    assert r["speaking"]["intelligible_audible"] is True
    assert r["speaking"]["first_audio_delay_ms"] == 450.0
    assert r["owner_real_use"] == "not_run"


def test_missing_transcript_is_distinct_failure():
    r = evaluate_probe(fixture(), observation(transcript=""))
    assert r["ok"] is False and "missing_transcript" in r["failures"]
    assert r["understanding"]["match"] is True  # still judged separately


def test_wrong_intent_is_distinct_from_hearing():
    r = evaluate_probe(fixture(), observation(intent="music_play"))
    assert "wrong_intent" in r["failures"]
    assert r["hearing"]["match"] is True


def test_text_only_response_is_not_voice_success():
    r = evaluate_probe(fixture(), observation(audio_bytes_len=0))
    assert "empty_output_stream" in r["failures"]
    assert r["speaking"]["intelligible_audible"] is False


def test_no_playback_is_distinct_failure():
    r = evaluate_probe(fixture(), observation(playback_ok=False))
    assert "no_playback" in r["failures"]
    assert "empty_output_stream" not in r["failures"]


def test_negative_delay_refused_not_recorded():
    r = evaluate_probe(fixture(), observation(first_audio_ms=900))
    assert "negative_first_audio_delay" in r["failures"]
    assert r["speaking"]["first_audio_delay_ms"] is None


def test_missing_timing_is_failure():
    r = evaluate_probe(fixture(), observation(speech_end_ms=None))
    assert "missing_timing" in r["failures"]


def test_telugu_and_mixed_fixtures():
    te = evaluate_probe(
        fixture(probe_id="te-quiet-1", language="te",
                expected_transcript="ee roju weather ela undi",
                expected_intent="weather_query"),
        observation(transcript="ee roju weather ela undi"))
    mixed = evaluate_probe(
        fixture(probe_id="mixed-quiet-1", language="mixed",
                expected_transcript="friday, weather cheppu",
                expected_intent="weather_query"),
        observation(transcript="Friday, weather cheppu"))
    assert te["ok"] is True and mixed["ok"] is True


def test_noise_never_pooled_with_quiet():
    probes = [
        {"fixture": fixture(), "observation": observation()},
        {"fixture": fixture(probe_id="en-noise-1", condition="noise"),
         "observation": observation(transcript="what is the feather today",
                                     intent="unknown")},
    ]
    report = run_baseline(probes)
    assert report["ok"] is False
    assert report["by_condition"]["quiet"] == {
        "total": 1, "passed": 1, "failed": 0, "failures": {}}
    assert report["by_condition"]["noise"]["failed"] == 1
    assert "transcript_mismatch" in report["by_condition"]["noise"]["failures"]
    assert report["owner_real_use"] == "not_run"


def test_owner_real_use_cannot_be_set_by_fixture():
    probes = [{"fixture": fixture(owner_real_use="passed"),
               "observation": observation(owner_real_use="passed")}]
    assert run_baseline(probes)["owner_real_use"] == "not_run"


def test_malformed_probe_typed_failure():
    r = evaluate_probe("nope", None)
    assert r["ok"] is False and r["failures"] == ["malformed_probe"]
    assert run_baseline("nope")["ok"] is False


def test_hostile_types_never_invoked():
    class Evil(str):
        def __new__(cls):
            return super().__new__(cls, "x")
        def strip(self, *a):
            raise RuntimeError("boom secret")

    r = evaluate_probe(fixture(), observation(transcript=Evil()))
    assert "missing_transcript" in r["failures"]
