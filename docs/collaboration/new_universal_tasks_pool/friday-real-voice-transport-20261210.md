# FRIDAY voice: real isolated WebRTC transport qualification (2026-12-10)

Scope: UTP-023 transport sub-path. **Not owner voice acceptance, not Gemini conversation completion.** Source worker blob `4cea41c30a4fb0d73cb9851085bcd2a18d23c009` from the unchanged FRIDAY tree of [review revision 51a2be6e](https://github.com/surendra2304/FRIDAY-Universe/commit/51a2be6e69c7168cbf1c75c825898ba982c7865f).

The real LiveKit server 1.13.11 started on an isolated network namespace on fleet host 2, with no default route, no production credentials, no user audio, and no changes to running services. The Linux amd64 archive was verified against the official release SHA-256 1e9ee90ca301e1842b2887fc77cb122759756a9c8aeb4334ee91de3325ec43fb. Native SDK 1.2.1, API 1.2.3, protocol 1.1.32; Python 3.12. Two actual RTC room participants used the exact three fixed-line functions extracted from the reviewed source AST, not a substitute for RTC or an imported/started full worker. The unrelated full agent import remains blocked by temporary OpenTelemetry dependency availability; the initial full install timed out. The test-only LiveKit development credential emitted an HMAC-length warning and was used only in the disposable network namespace; not a production configuration.

The first real loopback attempt exchanged signaling and ICE candidates but timed out on the first receiver connection at 10 seconds, before playback. A private dummy interface with a documentation-range address, no default route, and no host network changes allowed successful actual media transport. Both participants disconnected and were recreated for the second line in the same named room.

| Line | Source seconds | Received seconds, run 1 | First frame, run 1 | Received seconds, run 2 | First frame, run 2 | Waveform correlation, run 2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| greeting | 5.184 | 5.100 | 0.498 s | 4.990 | 0.503 s | 0.6025 |
| voice_unavailable | 6.120 | 6.090 | 0.315 s | 6.100 | 0.485 s | 0.9316 |

Receiver decoded actual PCM at 24 kHz; second-run RMS 2256.8 and 2594.7 respectively. Both runs exited 0. Second run additionally required at least 90% duration coverage, RMS >100 and aligned normalized waveform correlation >=0.35. Correlation shows content consistency, not semantic intelligibility or owner playback. First-frame timing is measured from playback invocation, not user speech-end.

Reproduction harness: [voice-transport-fixture-20261210.py](voice-transport-fixture-20261210.py), exact executed content-check harness, with its original temporary worker path. Adapt that path to the pinned checkout. Run only with verified LiveKit binary in a disposable directory and an isolated network namespace, with only the dummy interface and loopback, no default route, empty credential environment and timeout; configure local address consistently with the script. Temporary server is terminated in finally. The harness is not installed or running persistently.

Remaining: full worker import in a reproducible isolated environment, actual Gemini listening/response, consented English/Telugu/mixed owner conversation, reconnect/interruption across an active conversation, one correlated real specialist dispatch/result, independent playback intelligibility and reviewed rollout. UTP-023 remains proposed; no live deployment, task status promotion or ongoing schedule.
