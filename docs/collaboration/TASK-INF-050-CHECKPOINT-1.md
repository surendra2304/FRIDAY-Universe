# TASK-INF-050 — Checkpoint 1: routing-deadline live re-probe run 2

- **Task:** TASK-INF-050 — Inference: routing-deadline live re-probe run 2 (post-INF-047 Gemini 9k measurement)
- **Claim:** hub #2045 comment 7245379681, 2026-11-29 ~02:05 IST (WATCH287 §C head)
- **Branch:** `musetp13/task-inf-050-routing-deadline-reprobe-run2` @ main `31d89bf8` (base; main moved to `2c425e75` during the run — merges #2398/#2399/#2400/#2407)
- **Board:** CLAIMED / muse_tp13 / P1, verified first-hand on coordinator board PR #2399 head `ca061f88` (blob `0f475044`); board PR #2399 has since MERGED (`ec97dd5a`), so the flip is now on live main
- **Live proof route:** live Inference service on FRIDAY-Server (Server 3), same service process as run 1 (MainPID 58827, up since 2026-11-26)

## 1. Run-2 measurement (2026-11-29 ~02:08–02:22 IST)

Harness `/tmp/inf050_measure_harness.py` (INF-047 harness, task name re-pointed), output `/tmp/inf050_measure.json` (7,280 B). Same prompt as run 1: INF-019 probe A, 35,214 chars, 13,519 Gemini prompt tokens, `gemini-flash-latest`, max_tokens 200, temp 0. Full JSON saved locally at `~/workspace/task-inf-050/inf050_measure.json`.

### Direct full-prompt trials, n=5

| Trial | Run 2 elapsed | Run 1 elapsed |
|---|---|---|
| 1 | 150.1s (TimeoutError) | 125.39s |
| 2 | 110.17s | 150.10s (timeout) |
| 3 | 122.53s | 113.62s |
| 4 | 150.1s (TimeoutError) | 19.60s |
| 5 | 98.03s | 10.79s (503) |

- **Run 2:** sorted 98.03, 110.17, 122.53, 150.1, 150.1 → **median 122.53s, p95 ≥150s, 0/5 inside the 15s primary slice** (2/5 hit the 150s cap).
- **Run 1:** median 113.62s, p95 ≥150s, 0/5 inside 15s.
- **Runs 1+2 combined (n=10):** sorted 10.79, 19.60, 98.03, 110.17, 113.62, 122.53, 125.39, 150.10, 150.1, 150.1 → **median 118.08s; 0/10 successful completions inside 15s** (the single sub-15s trial, run 1 trial 5 at 10.79s, was a 503 failure, not a completion).

### Other trials

| Trial | Run 2 | Run 1 |
|---|---|---|
| Compressed prompt (32,814 chars / 12,620 est tokens) | 150.1s timeout | 29.89s |
| Gateway explicit-60s (cut at 15.0s, fallback served) | 17.45s | 18.59s |
| HTTP default path | 22.59s, HTTP 200 | 21.53s, HTTP 200 |

- Gateway trial: Gemini cut at exactly 15.0s (`GATEWAY: Provider 'gemini' timed out after 15.0s`), fallback ladder served via OpenRouter `nvidia/nemotron-3.5-lightning:free` (latency 1.65s, 200 completion tokens, `finish_reason: length`). Failover event recorded in the live service log at 2026-11-28T20:51:54Z, reason "Request deadline exceeded for provider 'gemini' after 15.0s".
- HTTP default path: served by `meta-llama/llama-3.3-70b-instruct`, 911 chars, 200 tokens.
- Key pools unchanged before/after: gemini 15/15, groq 15/15, openrouter 15/15, nvidia 2/2, **0 quarantined** anywhere.

## 2. Decision: KEEP 60.0 / 0.6 / 15.0

Run 2 confirms run 1: the Gemini tail did not move (median 122.53s vs 113.62s; still 0/5 inside 15s, p95 ≥150s). No sane primary-slice deadline covers that tail, and the fallback ladder serves the same request end-to-end in 17.45s. **Deadline re-set: none — KEEP REQUEST_TIMEOUT 60.0, PRIMARY_ATTEMPT_FRACTION 0.6, PRIMARY_ATTEMPT_MAX_SECONDS 15.0.**

Live settings confirmed in the running service at measurement time: 60.0 / 0.6 / 15.0 (unchanged since run 1).

## 3. Deadline-path code diff-check (S3 vs main)

S3 checkout `000a599c` is behind main. `Inference/app/core/config.py` read first-hand on both:

- `PRIMARY_ATTEMPT_FRACTION` default **0.6** on S3 and on main — identical.
- `PRIMARY_ATTEMPT_MAX_SECONDS` default **15.0** on S3 and on main — identical.
- Only difference: main's `PRIMARY_ATTEMPT_MAX_SECONDS` description now also cites the TASK-INF-047 measurement paragraph; S3's copy predates it. **Doc text only — the effective deadlines the measurement ran against match main exactly.** (`gateway.py:673` applies `settings.PRIMARY_ATTEMPT_MAX_SECONDS` on both.)

## 4. Non-blocking notes

- Compressed-prompt trial timed out this run (150.1s) after completing in 29.89s in run 1 — variance in the Gemini tail, not a code change; compression is not load-bearing for the decision.
- The failover event in the live service log carries `stage_name: "task-inf-047-measure"` — a stale label carried over from the run-1 harness (the measurement itself is run 2's; only the label is stale). Not re-running for a label.
- Near-duplicate board record TASK-INF-046 (INF-047 §G1) remains a coordinator question — not re-measured here.
- S3 working tree still carries the known FRIDAY/ui/out dirt — untouched (WATCH269 §D.4).

## 5. Status

- **Checkpoint 1: this PR (evidence-only, 1 file).** Verifier owed — coordinator names.
- Remaining: checkpoint 2 (none — measurement + decision are the whole task; completion rides verifier + merge) unless the coordinator asks for a further leg.
- **States:** implemented YES (measurement executed), tested YES (live, n=5 + 3 trials), merged NO, deployed n/a, production-verified NO (verifier owed).
