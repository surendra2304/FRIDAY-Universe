"""UTP-023: separate hearing, understanding, and speaking in the voice baseline.

A voice probe is three distinct claims, never one pooled pass:
- hearing: the transcript matches the intended request;
- understanding: the intent matches the intended request;
- speaking: one intelligible audible response was produced, with the
  speech-end to first-audio delay recorded.

Missing transcript, wrong intent, empty output stream, and no playback are
distinct failures. Quiet and noise conditions are reported separately and
never pooled. The owner real-use result stays ``not_run`` until the owner
has actually completed a consented live session; synthetic fixtures cannot
set it. No historical latency threshold is invented: delays are recorded
per probe, not judged against a made-up bound.

Stdlib only. Synthetic/consented fixtures only; no live voice path is
touched by this module.
"""

from __future__ import annotations

import unicodedata
from typing import Any

LANGUAGES = ("te", "en", "mixed")
CONDITIONS = ("quiet", "noise")
_MAX_TEXT = 2000
_MAX_PROBES = 500


def _clean_text(value: Any) -> str | None:
    if type(value) is not str or len(value) > _MAX_TEXT:
        return None
    cleaned = " ".join(
        "".join(
            ch for ch in unicodedata.normalize("NFKC", value)
            if unicodedata.category(ch)[0] != "C"
        ).split()
    )
    return cleaned or None


def _norm(value: str) -> str:
    return " ".join(value.casefold().split()).strip(" .!?,")


def evaluate_probe(fixture: Any, observation: Any) -> dict[str, Any]:
    """Evaluate one probe; hearing/understanding/speaking stay separate."""
    if type(fixture) is not dict or type(observation) is not dict:
        return {"ok": False, "failures": ["malformed_probe"],
                "hearing": None, "understanding": None, "speaking": None,
                "owner_real_use": "not_run"}
    probe_id = _clean_text(fixture.get("probe_id")) or "unknown"
    language = fixture.get("language")
    condition = fixture.get("condition")
    failures: list[str] = []
    if language not in LANGUAGES:
        failures.append("unknown_language")
    if condition not in CONDITIONS:
        failures.append("unknown_condition")

    expected_transcript = _clean_text(fixture.get("expected_transcript"))
    expected_intent = _clean_text(fixture.get("expected_intent"))
    transcript = _clean_text(observation.get("transcript"))
    intent = _clean_text(observation.get("intent"))
    response_text = _clean_text(observation.get("response_text"))

    # Hearing: transcript only.
    if transcript is None:
        failures.append("missing_transcript")
        hearing = {"transcript": None, "match": False, "accuracy": 0.0}
    else:
        match = expected_transcript is not None and _norm(transcript) == _norm(expected_transcript)
        if not match:
            failures.append("transcript_mismatch")
        hearing = {"transcript": transcript, "match": match,
                   "accuracy": 1.0 if match else 0.0}

    # Understanding: intent only, judged even if hearing failed.
    if intent is None:
        failures.append("missing_intent")
        understanding = {"intent": None, "match": False}
    else:
        match = expected_intent is not None and _norm(intent) == _norm(expected_intent)
        if not match:
            failures.append("wrong_intent")
        understanding = {"intent": intent, "match": match}

    # Speaking: audible response + playback + delay. Text alone is not voice.
    audio_len = observation.get("audio_bytes_len")
    if type(audio_len) is not int or audio_len < 0:
        audio_len = 0
    playback_ok = observation.get("playback_ok") is True
    speech_end = observation.get("speech_end_ms")
    first_audio = observation.get("first_audio_ms")
    delay = None
    if type(speech_end) in (int, float) and type(first_audio) in (int, float) \
            and type(speech_end) is not bool and type(first_audio) is not bool:
        delay = float(first_audio) - float(speech_end)
        if delay < 0:
            failures.append("negative_first_audio_delay")
            delay = None
    else:
        failures.append("missing_timing")
    if response_text is None or audio_len == 0:
        failures.append("empty_output_stream")
    if not playback_ok:
        failures.append("no_playback")
    speaking = {
        "response_text": response_text,
        "audio_bytes_len": audio_len,
        "playback_ok": playback_ok,
        "intelligible_audible": bool(response_text) and audio_len > 0 and playback_ok,
        "first_audio_delay_ms": delay,
    }
    return {
        "probe_id": probe_id,
        "language": language if language in LANGUAGES else None,
        "condition": condition if condition in CONDITIONS else None,
        "hearing": hearing,
        "understanding": understanding,
        "speaking": speaking,
        "failures": failures,
        "ok": not failures,
        "owner_real_use": "not_run",
    }


def run_baseline(probes: Any) -> dict[str, Any]:
    """Run bounded synthetic probes; quiet/noise and languages never pooled."""
    if type(probes) not in (list, tuple):
        return {"ok": False, "failures": ["malformed_probes"], "probes": [],
                "by_condition": {}, "by_language": {},
                "owner_real_use": "not_run"}
    results = []
    for item in list(probes)[:_MAX_PROBES]:
        if type(item) is not dict:
            results.append(evaluate_probe(None, None))
        else:
            results.append(evaluate_probe(item.get("fixture"), item.get("observation")))

    def bucket(key: str) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for r in results:
            name = r.get(key) or "unknown"
            b = out.setdefault(name, {"total": 0, "passed": 0, "failed": 0,
                                      "failures": {}})
            b["total"] += 1
            b["passed" if r["ok"] else "failed"] += 1
            for f in r["failures"]:
                b["failures"][f] = b["failures"].get(f, 0) + 1
        return out

    return {
        "ok": bool(results) and all(r["ok"] for r in results),
        "probes": results,
        "by_condition": bucket("condition"),
        "by_language": bucket("language"),
        # Synthetic fixtures can never set the owner verdict.
        "owner_real_use": "not_run",
    }
