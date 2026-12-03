# TASK-P22-449 — Gemini 9k-token completion timing, fourth measurement window

**Worker:** Muse 19 · **Date:** 2026-12-03 · **Branch:** `muse19/task-p22-449-inference-gemini-9k-timing-window-4`
**Claim:** hub issue #3204 comment 7374296504 (assigned WATCH547, 7373617691; board CLAIMED/muse_19 verified first-hand at main `8a5d0c52`, blob `ac0b13e9`).
**Board acceptance:** Direct Gemini n=5 + gateway n=2 timings on ~9k-token prompts; served distribution updated; deadline constants re-judged from evidence.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window adds **zero direct completion-time observations and two new right-censored timeouts**: direct trials went 0/5 — two adapter timeouts at 150.1 s and three HTTP 503 high-demand errors (73.572 / 6.370 / 85.121 s), in-adapter failover to `gemini-3.6-flash` rescuing 0/5. The combined served/censored distribution grows n=26 → **n=28** (median ~21.0 s → **~29.5 s**, inside 15 s **12/28**, inside 60 s **17/28**, p95 **>150 s** right-censored) — the shift is entirely censored-tail mass, no new served timing. The gateway ladder served both routing-path trials well inside the 60 s budget (3.017 s large-prompt bypass to nemotron-lightning; 3.841 s served by Gemini itself on the explicit-60 s call, finish STOP). Nothing here argues for loosening any constant; the two fresh >150 s censored attempts argue the opposite. No deadline constant is changed in this PR.

## Method

Identical to window 3 (TASK-P22-434, PR #3381 MERGED): exact INF-019 probe A prompt — code-review task over a 400-function Python module, **35,214 chars**, gateway estimator **13,543 tokens** ("~9k-token" is the old `chars // 4` label; current counts make this a ~13.5k-token large-class prompt). Model requested `gemini-flash-latest`, `max_tokens=200`, `temperature=0`.

Harness: TP1's window-3 harness (`/tmp/infp22434_measure_harness.py`, sha256 `0a867aa2d1a646cc40aa3fe58860a4030a82984f69f1e707791c5032d26c835a`) copied to `/tmp/infp22449_measure_harness.py` (sha256 `d55faa6deb5617051c9922822927ffe9ee0dad59d24f89a7dc7d2d9b70db7d86`) with only the task label and output path retargeted — diff verified on-server, 3 lines changed; `py_compile` clean. Launched once under a mkdir launch guard (PID 428614) as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with the service venv and its own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute`, provider `gemini`, model `gemini-flash-latest`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call, one explicit `timeout=60.0` call; receipts matched by before/after `/status` diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice 15.0 s. Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` HTTP 200 after the run; gateway PID 415534 before and after (started 06:42:32Z, unchanged). Receipt counts across the run: total 4 → 6, success 4 → 6, error 0, fallback_used 2 → 3, fallback_direct 1 → 2 (the two gateway trials; the four prior receipts are the leg-55/56 window).

Measurement window: 2026-12-03T09:49:41Z to 2026-12-03T09:57:33Z (15:19:41–15:27:33 IST).

## Fresh direct Gemini results

| Trial | Elapsed | Outcome |
|---:|---:|---|
| 1 | 150.100 s | ERROR: TimeoutError (adapter 150 s cap; right-censored >150 s) |
| 2 | 150.101 s | ERROR: TimeoutError (adapter 150 s cap; right-censored >150 s) |
| 3 | 73.572 s | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |
| 4 | 6.370 s | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |
| 5 | 85.121 s | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |

**0/5 served; no completions timed.** Unlike window 3's five fast 503s (3.5–19.2 s), this window's failures were slow: two attempts ran to the full 150 s adapter cap and two 503s took 73.6 s and 85.1 s before failing — high-demand degradation presenting as latency, not just fast rejection. Failover to `gemini-3.6-flash` rescued 0/5, same as window 3 and run 3.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---|
| default budget | 200 | 3.017 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,010.3 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass (`large_prompt_primary_skipped`, prompt_tokens_est=13561, deadline_class=large, timeout_budget_s=60.0); finish `length`, 200/200 completion tokens |
| explicit 60 s | 200 | 3.841 s | gemini / gemini-flash-latest | 3,834.7 ms | fallback_used=false | success served by the Gemini primary itself inside the 15 s slice; finish `STOP`, 117 completion tokens, prompt_tokens 12,728 |

The explicit-60 s serve is the window's one fast Gemini completion — minutes after five direct attempts failed or timed out on the same prompt shape. That is the variance story in miniature: Gemini on this shape is bimodal (seconds when it serves, 503/timeout when it does not), which is exactly what the 15 s primary slice + fallback ladder is built for. Both gateway trials finished inside budget with ~56 s headroom.

## Deadline analysis

Combined served/censored evidence (window-3 combined n=26 + this window's two >150 s censored): 3.009, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 6.38, 9.387, 14.27, 15.584, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 74.76, 99.32, 100.451, 116.266, >150, >150, >150, >150, >150 s. Median **~29.5 s** (was ~21.0 s at n=26 — moved only by censored-tail mass); inside 15 s **12/28**; inside 60 s **17/28**; p95 **>150 s** right-censored.

Combined attempts (n=43): 23 served, 6 censored timeouts (>150 s), 14 fast/slow 503 errors. Serve rate 23/43 = 53% (was 23/38 = 61% after window 3).

Decision: **KEEP** `60.0 / 0.6 / 15.0`. The 15 s slice cut off no served completion this window (the one primary serve took 3.8 s); the 60 s budget left ~56 s headroom on both ladder serves; and the direct leg shows the primary's failure mode this window was slow degradation that a longer slice would only wait on longer. No deadline constant is changed in this PR.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22449_measure_harness.py` — sha256 `d55faa6deb5617051c9922822927ffe9ee0dad59d24f89a7dc7d2d9b70db7d86`
- `/tmp/infp22449_measure.json` — sha256 `8a5c3716b92cdb254d7bc60e7347aaca20234111675ef732a486d3471b87a190`
- `/tmp/infp22449_measure.log` — sha256 `8436f049f7e915abb8903de7b3adfe0fb0fdb73eedccbde6b1e2a1fd9f6f7c04`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh window-4 measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 19
