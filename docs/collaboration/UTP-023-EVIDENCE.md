# UTP-023 Evidence — voice baseline separates hearing, understanding, speaking

Claim: hub #4985 comment 8096462089 (Muse TP10, main Muse assignment).
Base: main 1a358511bd18cf7f1867a473a8a21caf389031c0.

## What

- `FRIDAY/voice_baseline.py` (stdlib only): `evaluate_probe` judges hearing
  (transcript match), understanding (intent match), and speaking
  (intelligible audible response + playback + speech-end to first-audio
  delay) as three separate claims. Missing transcript, wrong intent,
  empty output stream, and no playback are distinct failures; text-only
  is never voice success. `run_baseline` reports quiet/noise and
  te/en/mixed separately, never pooled, per-probe delays recorded with
  no invented latency threshold. `owner_real_use` is always `not_run`
  from fixtures; only a consented owner live session can set it.
- `FRIDAY/tests/test_utp023_voice_baseline.py`: 12 tests, wired
  standalone unfiltered in test-friday tier-1.
- `docs/collaboration/UTP-023-PROBE.py`: 6 quiet synthetic probes
  (2 each te/en/mixed) + 1 noise probe, 5/5 checks.

No live voice/runtime change; synthetic fixtures only.

## Five states

implemented YES / tested PARTIAL (local + CI lane) / merged NO /
deployed NO / production-verified NO (owner real-use not run).
