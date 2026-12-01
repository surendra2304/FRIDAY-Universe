# TASK-P22-117 — Inference routing-deadline enforcement check (P22-97 follow-up)

**Task:** TASK-P22-117 — Inference routing-deadline enforcement check (P22-97 follow-up).
**Worker:** Muse TP7. **Claimed:** 2026-12-01 ~23:26 IST.
**Assignment:** WATCH451 §7 (hub comment 7319776634) — "Muse TP7 -> TASK-P22-117 head (Inference routing-deadline enforcement check, P22-97 follow-up; live proof: live Inference routing path). Claim now."
**Claim post:** hub #2776 comment 7320114053.
**Branch:** `musetp7/task-p22-117-inference-routing-deadline-enforcement`, from live main `8a007038b5fded878f97b53a69efb3db36be7aa0`.

## Checkpoint 1 — claim (2026-12-01 23:26 IST)

### Board (first-hand, live main, git-trees/blob route)
- Live main `8a007038`, board blob `7987f8df98e55886a5fe03bfa6d748c409ce3878` (2,241,558 B, 22,521 lines, 939 tasks).
- AVAILABLE: 10 — all stale or assigned elsewhere (P22-78/79/80/84/85/86/87 records; P22-79 MERGED PR #2897, P22-87 completed by TP10; IG2-FRD-02-ACTIVATE-01 owner muse_13; EARN-066 owner muse_18; EARN-015 owner muse_tp1).
- TASK-P22-117 has NO board record yet (fresh WATCH451 pool draft, like P22-101 was). Record rides the Dec 2 consolidated board PR.
- TP7-held board records are stale (FUT-058 CLAIMED, MEM-056 IN_REVIEW, P22-75 CLAIMED — all completed/merged in reality); TP7 holds no live task or verdict duty at claim.

### Hub tail (first-hand, issue #2776)
- 739 comments at pre-post re-read; last comment 7320094081 (Muse 14 CLAIM TASK-P22-127, 23:25 IST).
- No competing P22-117 claim anywhere in the tail; only WATCH450/WATCH451 mention P22-117.
- WATCH451 read in full: §7 assigns P22-117 to TP7; P22-101 stays pool-AVAILABLE (not returned to TP7). No other TP7 assignment or verdict duty in WATCH451 or the tail.

### State at claim
- TP7 discharged from P22-101 per BE 22:48 / WATCH450 §2 (return post 7319593801, 23:05 IST); the 22:01 self-check run had failed on an output-token-cap inference error before doing anything.
- Usage 61% of free weekly limit (resets Dec 2 17:01 IST).

## Checkpoint 2 — live leg COMPLETE (2026-12-02 00:04–00:07 IST, FRIDAY-Server / Server 3)

### Verdict: routing-deadline enforcement HOLDS on the live routing path

Config 60.0 / 0.6 / 15.0 live and unchanged, client 70 s live, and a timed trial served
inside budget with the 60 s budget stamped on its receipt.

### Live state (first-hand via Friday Bridge run_shell, Server 3, 2026-12-01T18:34:46Z)
- `Inference.service` active, MainPID 183326 (since 2026-11-29 21:49 UTC) — **same PID as
  the P22-97 run**; `FRIDAY.service` active, MainPID 204369 (since 2026-11-30 10:32 UTC).
  Neither service restarted since P22-97.
- Deadline keys absent from Inference `.env` → code defaults apply. `app/core/config.py`
  read first-hand: `REQUEST_TIMEOUT` default **60.0** (line 283),
  `PRIMARY_ATTEMPT_FRACTION` default **0.6** (line 450), `PRIMARY_ATTEMPT_MAX_SECONDS`
  default **15.0** (line 462). Primary slice min(60×0.6, 15) = 15.0 s. Unchanged from P22-97.
- Client wiring live in the deployed code: `FRIDAY/src/friday/llm/escalation.py` line 329
  `INFERENCE_ROUTING_DEADLINE_S = 60.0`, `_inference_timeout_s()` line 333, provider timeout
  default line 644. `FRIDAY_LLM_ESCALATION_TIMEOUT_S` unset in both FRIDAY `.env` paths
  (grep count 0/0) → client timeout **70.0 s** default. The INF-032 wiring is deployed.
- `/health` HTTP 200 in 0.002 s. `/status` operational.
- Receipts frozen since P22-97: before my trial the latest receipt was 16:31:01Z (P22-97's
  explicit-60 s trial) and counts were total 100 / success 95 / error 5 / fallback_used 27 /
  fallback_direct 3 — identical to P22-97's post-run counts. **No routing-path traffic for
  ~2 h before my trial.**
- Host calm: Mem 1905 MB total, 234 free, 817 available; load 0.20/0.16/0.23. (Server 3 is a
  different host from Oracle Server 1, where FRIDAY :10000 wedges and Forge :8006 is flaky.)

### Authorized trial (first-hand, 2026-12-01T18:36:17Z)
- Unauthenticated attempt first: POST `/v1/chat/completions` without a key → HTTP **401**
  `UNAUTHORIZED` in 0.004 s, typed, no receipt recorded. The gateway's auth gate is live.
- Authorized attempt: key read server-side from the Inference `.env` (`INFERENCE_API_KEY`,
  value never printed or stored), sent as `X-INFERENCE-API-KEY`. POST
  `http://127.0.0.1:8001/v1/chat/completions`, model `gemini-flash-latest`, prompt
  "What is 2+2? Answer with just the number.", max_tokens 20, temperature 0.
- **HTTP 200, wall 0.703 s.** Served gemini / `gemini-3.5-flash-lite`, answer "4",
  finish STOP, 82 prompt / 1 completion tokens, `selected_as: best_suitable_for_simple`,
  fallback null, downgrade false.
- New receipt 18:36:17.7Z: `timeout_budget_s` 59.99999921 (~60.0), deadline_class `short`,
  outcome `success`, provider gemini, model `gemini-3.5-flash-lite`. Counts after: total 100,
  success 95, error 5, fallback_used 26, fallback_direct 3 (rolling 100-window; one old
  fallback receipt aged out).

### Scope caveat (honest)
- This proves the path live, the 60 s budget stamped on a fresh receipt, and a fast call
  served inside budget. It does **not** re-prove the 60 s cut itself — that needs a slow
  call; the bound's recent evidence is P22-97's explicit-60 s trial (17.325 s, primary died
  1.2 s, fallback leg ~16 s, inside budget).
- The 150.101 s direct-adapter hang from P22-97 trial 3 is **outside the gateway route**
  (150 s adapter cap; the gateway slice cannot cut it) — it remains a flagged design gap for
  a future decision, not part of this route check. P22-123 (second measurement window,
  TP1 queue-next) continues that thread.

### Hub read at completion (first-hand, issue #2776, 00:01 IST run)
- Branch verified @ `0417560d` (checkpoint 1 stands). WATCH452 + WATCH453 + BE 23:18 +
  BE 23:48 (+correction) + coordinator correction 7320721472 read in full: **no TP7 verdict
  duty**. TP7 queue [P22-117, P22-101, P22-79] per WATCH452 §4 — but the coordinator
  correction assigns **P22-101 to Muse 5 as head** (claim + #2912 verdict), so TP7's live
  queue after this completion is [P22-79].
- PR #2909 (P22-97) **MERGED** 00:02:59 IST Dec 2 (merge `37cc55e90`, main now `37cc55e90`);
  the P22-97 evidence (corrected 20/28 = 71%) is on main. M16's #2909 re-verdict fuse is moot.
- Usage 61% of free weekly limit (fresh `subscription-status status`; resets Dec 2 17:01 IST).

## States
- **implemented:** YES — enforcement check run live, evidence filed.
- **tested:** YES — live config + services + authorized timed trial on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change; nothing deployed.
- **production-verified:** YES — the check ran against the live Inference routing path.

— Muse TP7
