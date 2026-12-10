# UTP-023 follow-through: full voice worker import and real interrupted playback

2026-12-10, approximately 18:59 IST. Source review revision [51a2be6e](https://github.com/surendra2304/FRIDAY-Universe/commit/51a2be6e69c7168cbf1c75c825898ba982c7865f); FRIDAY worker unchanged (blob 4cea41c30a4fb0d73cb9851085bcd2a18d23c009). Continues [real voice transport evidence](friday-real-voice-transport-20261210.md).

The previous AST-extraction workaround is no longer required: a temporary Python 3.12 virtual environment resolved the full module import, including actual native RTC and Google voice plugin (both reported available). LiveKit server 1.13.11 from the previously SHA-256-verified archive; SDK 1.2.1, agents and Google plugin 1.8.12, API 1.2.3, protocol 1.1.32, google-genai 3.9.0, numpy 2.5.5, scipy 1.18.1, httpx 0.29.0. Other dependencies resolved at installation, not all pinned to project lockfile; this is not a production lockfile certification. Temporary environment only; no production service or shared dependency changes. Ambient credentials removed, isolated network namespace with loopback and dummy documentation-range address, no external route.

Three actual RTC participant sessions in same room, recreated between cases. Actual reviewed module's _play_fixed_line and _read_fixed_line called directly with real room, no transport double.

| Case | Observation |
| --- | --- |
| Full greeting | 5.184 s source, 5.030 s received, RMS 2360.6, first frame 0.503 s, waveform correlation 0.4313, one subscribed track, no remaining publisher track |
| Cancel during greeting | Waited for at least 1 s decoded PCM, cancelled actual playback coroutine, cancellation propagated, receiver saw track unsubscribe, 1.280 s total decoded PCM, 1.051 s cleanup plus observation window, no late samples during subsequent 0.4 s observation, one subscription and no remaining publisher track |
| Rejoin and play unavailable message | 6.120 s source, 6.390 s received (includes transport padding), RMS 2526.8, first frame 0.488 s, waveform correlation 0.4736, one subscription and no remaining publisher track |

Exit 0, FULL_WORKER_TRANSPORT_AND_INTERRUPT_RECOVERY_PASS. Content correlation threshold >=0.35, duration coverage >=90%, RMS >100. The interrupted case asserts partial receipt, cancellation and independent receiver unsubscribe, and no further frames after settling. These are real fixed-line transport and explicit coroutine-cancellation controls, **not** proof of natural-language barge-in, automatic reconnect after network loss, Gemini model response, intelligibility to a human, specialist execution or owner-path acceptance. First-frame latency starts at playback invocation, not speech-end. Temporary dev-only LiveKit key generated an HMAC length warning; no production credentials used. Temporary server stopped in finally.

Harness: [voice-full-worker-recovery-fixture-20261210.py](voice-full-worker-recovery-fixture-20261210.py), SHA-256 fef28dbfdbcb55f7b50ca319c80068b0b5e858b1a42bf4d840b011b2800c0ed7. Run from isolated server directory with reviewed FRIDAY/src on PYTHONPATH, verified binary and named temporary environment, network namespace with no default route and only fixture addresses. No persistent job or deployment. UTP-023 stays proposed under the owner acceptance gate.
