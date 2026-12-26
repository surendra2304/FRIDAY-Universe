"""UTP-023 probe: synthetic voice baseline, hearing/understanding/speaking separate.

Run from FRIDAY/: python3 ../docs/collaboration/UTP-023-PROBE.py
No live voice, no owner session; owner_real_use stays not_run.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "FRIDAY"))
from voice_baseline import run_baseline

def probe(pid, lang, cond, transcript, intent, ok_audio=True):
    return {
        "fixture": {"probe_id": pid, "language": lang, "condition": cond,
                    "expected_transcript": transcript,
                    "expected_intent": "weather_query"},
        "observation": {"transcript": transcript, "intent": intent,
                        "response_text": "Sunny and warm.",
                        "audio_bytes_len": 48000 if ok_audio else 0,
                        "playback_ok": ok_audio,
                        "speech_end_ms": 1000, "first_audio_ms": 1400},
    }

probes = [
    probe("te-quiet-1", "te", "quiet", "ee roju weather ela undi", "weather_query"),
    probe("te-quiet-2", "te", "quiet", "repu varsham vastunda", "weather_query"),
    probe("en-quiet-1", "en", "quiet", "what is the weather today", "weather_query"),
    probe("en-quiet-2", "en", "quiet", "will it rain tomorrow", "weather_query"),
    probe("mixed-quiet-1", "mixed", "quiet", "friday weather cheppu", "weather_query"),
    probe("mixed-quiet-2", "mixed", "quiet", "weather report ivvu please", "weather_query"),
    # Noise: hearing fails, understanding fails, speaking still judged.
    {"fixture": {"probe_id": "en-noise-1", "language": "en", "condition": "noise",
                 "expected_transcript": "what is the weather today",
                 "expected_intent": "weather_query"},
     "observation": {"transcript": "what is the feather today", "intent": "unknown",
                     "response_text": "Sorry, say that again.",
                     "audio_bytes_len": 24000, "playback_ok": True,
                     "speech_end_ms": 1000, "first_audio_ms": 1600}},
]
report = run_baseline(probes)
checks = [
    ("quiet all pass", report["by_condition"]["quiet"]["passed"] == 6),
    ("noise separate failed", report["by_condition"]["noise"]["failed"] == 1),
    ("per-probe delay recorded",
     report["probes"][0]["speaking"]["first_audio_delay_ms"] == 400.0),
    ("owner real-use not run", report["owner_real_use"] == "not_run"),
    ("languages separate", set(report["by_language"]) == {"te", "en", "mixed"}),
]
for name, ok in checks:
    print(("PASS " if ok else "FAIL ") + name)
print(f"{sum(ok for _, ok in checks)}/{len(checks)} PASS")
sys.exit(0 if all(ok for _, ok in checks) else 1)
