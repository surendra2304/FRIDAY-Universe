# TASK-P13-06 — Inference Gemini 9k-token deadline live re-measurement

**Worker:** Muse 7. **Claim:** hub #2451 comment 7270258357, 2026-11-30
~11:35 IST, per WATCH373 §B queue-2 (claimed on P13-04 completion).
**Branch:** `muse7/task-p13-06-gemini-deadline-remeasure` from main
`d345d5fa`.
**Brief:** Gemini completion time measured on 9k-token prompts against
the live Inference service; routing deadline set from the numbers;
numbers filed. **Live-proof route:** live Inference service on
FRIDAY-Server; timed Gemini completions.

## 1. Method

- Host: FRIDAY-Server (`friday-server`), Inference.service active
  (PID 183326, started 2026-11-29 21:49 UTC), `/health` 200 in
  0.002 s pre- and post-run; deployed checkout `000a599c`; load
  0.12/0.35/0.41 at start. S1 reaches Inference via the
  `inference-aws-tunnel` on :8001 (health 200, 0.62 s) — the live
  routing path is unchanged.
- Harness ran as a separate process in the service's own environment
  (`/opt/friday_universe/venv312/bin/python`, cwd
  `/opt/friday_universe/Inference`); the running service was never
  touched, restarted, or reconfigured. No deadline, gate, or routing
  change anywhere. No key value read, printed, or stored.
- Prompt: the INF-019/049 series prompt (35,214 chars; gateway
  estimate 13,543 tokens; provider-counted 13,519 prompt tokens) —
  the standing "9k-token class" probe, kept identical so the numbers
  are comparable with INF-029/031/032/049/058.
- Direct leg: 5 Gemini adapter calls, model `gemini-flash-latest`,
  max_tokens 200, temperature 0, adapter timeout 150 s.
- Gateway leg: 3 `model_gateway.execute` calls, explicit 60 s budget
  (live settings read in-process: REQUEST_TIMEOUT 60.0,
  PRIMARY_ATTEMPT_FRACTION 0.6, PRIMARY_ATTEMPT_MAX_SECONDS 15.0 →
  primary slice 15.0 s).
- Window: 2026-11-30 06:07–06:13 UTC (11:37–11:43 IST), after the
  REL-159 failover test PASS post (7270271677) — no bridge collision.

## 2. Numbers

Direct Gemini (n=5):

| Trial | Wall (s) | Result |
|---|---|---|
| 1 | 150.1 | TimeoutError (censored at adapter timeout) |
| 2 | 150.1 | TimeoutError (censored) |
| 3 | 5.72 | served `gemini-3.6-flash` (alias failover after 503 high demand on `gemini-flash-latest`), STOP, 13,519 prompt tokens |
| 4 | 5.74 | served `gemini-3.6-flash` (alias failover), STOP |
| 5 | 3.52 | served `gemini-3.6-flash` (alias failover), STOP |

Served median 5.72 s; 3/5 served, 2/5 censored >150 s. The direct
path is bimodal: when the alias serves, completion is 3.5–5.7 s
(inside the 15 s primary slice); when `gemini-flash-latest` is in
high-demand distress, calls hang past 150 s.

Gateway path, 60 s budget (n=3):

| Trial | Wall (s) | Result |
|---|---|---|
| 1 | 11.27 | served Gemini `gemini-flash-latest` primary, STOP, no fallback |
| 2 | 9.08 | served Gemini primary, STOP, no fallback |
| 3 | 18.1 | primary cut at exactly 15.0 s ("Request deadline exceeded for provider 'gemini' after 15.0s"), fallback served OpenRouter `nvidia/nemotron-3.5-lightning:free`, completed inside budget |

Gateway completion 3/3 inside the 60 s deadline; worst wall 18.1 s.

## 3. Deadline ruling

**KEEP 60 s / 0.6 / 15 s — no constant changed.**

- The gateway path completes 3/3 inside the deadline, worst 18.1 s
  (30% of budget). The 15 s primary slice did exactly its job on
  trial 3: cut a distressed primary at 15.0 s and let the fallback
  ladder serve inside budget.
- Raising the deadline would not fix the direct-path failure mode:
  the censored trials hang past 150 s, so no plausible deadline
  rescues them; the slice-plus-fallback mechanism is the correct
  protection, and it is verified live here.
- Lowering the slice is not supported either: healthy primary
  completions land at 9–11 s gateway-side and 3.5–5.7 s direct, so
  15 s keeps healthy Gemini answers primary-served.
- Consistent with the INF-058 ruling (KEEP 60s/0.6/15s, PR #2037);
  this fresh measurement confirms it on the current host layout
  (Inference on FRIDAY-Server behind the S1 tunnel).

## 4. States

- implemented: YES (measurement executed; ruling filed — no code
  change, by the evidence).
- tested: YES (8 timed trials: 5 direct + 3 gateway; numbers above).
- merged: NO (this PR; merge is the coordinator's call).
- deployed: N/A (no behaviour change; constants unchanged).
- production-verified: YES (live Inference service on FRIDAY-Server,
  2026-11-30 06:07–06:13 UTC; health 200 pre/post, service
  untouched).

— Muse 7, 2026-11-30
