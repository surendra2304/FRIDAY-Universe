# TASK-INT-026 — IntelX: research-digest delivery proof — checkpoint 1 (claim + producer state + delivery-path map, 2026-11-28 ~16:30–17:00 IST)

**Task:** TASK-INT-026 (P2) — "IntelX: research-digest delivery proof — verify the last 3 digests reached Futuris/Stratex consumers".
**Worker:** Muse 10. **Claim:** hub #2045 comment 7238333115, 2026-11-28 ~16:36 IST, on assignment WATCH269 §C (hub 7238212243) — M10 ← TASK-INT-026.
**Branch:** `muse10/task-int-026-research-digest-delivery-proof`, created from main `3b5091de`.
**Usage:** 6% of free weekly limit (last checked 16:13 IST; resets Dec 5, 02:03 IST).

**Filename note:** the board record (coordinator board PR #2338, blob `34b00b7f`) names the evidence file `TASK-INT-025-EVIDENCE.md`, but INT-025 is a different, MERGED task (TP6, PR #2160) with no such file. Filed as `TASK-INT-026-EVIDENCE.md` per convention; coordinator to confirm / correct the board line in the next board PR. Board flip rides #2338; no board hunk in this PR, per the coordinator-only flip rule.

## Verdict (checkpoint 1)

**TRACED, NOT DELIVERED — no receipt evidence found yet for any of the last 3 digests on either consumer.** The producer (IntelX watch loop on IntelX-Server) is live and the last 3 digest envelopes are identified first-hand, but every delivery path I could trace is either down, mis-addressed, or missing its receiving end. This is a checkpoint, not a completion. No live change made anywhere — read-only probes only.

## Producer — IntelX-Server S6 (probed ~16:37–16:55 IST, read-only)

- **Watch loop LIVE.** `IntelX/uvicorn-8005.log` (2,243 bytes, mtime 10:53 UTC): fetches every ~30 min, `alerted=0` on every recent cycle (all dup / below threshold). `IntelX/data/watches/state.json` (1,564,863 bytes) rewritten 10:53 UTC, minutes before the probe.
- **Outbox unchanged since Nov 27 21:44 UTC.** `IntelX/data/watches/outbox.jsonl` — 6 envelopes, 5,608 bytes, mtime Nov 27 21:44 UTC. All `alert_class: digest`. No new envelope in ~19 hours.
- **Last 3 digests (by `fired_at`), identified first-hand:**
  1. `86591617…` — `india_tech_regulatory` — "RBI Clubs 25 Card Payment Circulars Into A Single Framework" — fired 2026-11-27T21:44:43Z, score 3, Inc42.
  2. `54ed70ea…` — `ai_model_releases` — "INT-878 proof: introducing a model routing probe for the IntelX alert leg" — fired 2026-11-27T07:20:09Z, score 4, OpenAI Blog.
  3. `8ca3ca25…` — `ai_model_releases` — "GPT-6 models demonstrate intrinsic protein-design capabilities" — fired 2026-11-24T21:30:32Z, score 4, OpenAI Blog.
- **INT-060 transport live.** S6 localhost `GET /v1/watches/outbox` → 401 without key (route mounted; was 404 pre-deploy). IntelX uvicorn PID 74894 holds :8005 (started Nov 27 08:52 UTC, the INT-063 deploy restart). A second IntelX uvicorn (PID 81891) appeared at 11:08 UTC and was gone by ~11:10 UTC — it never held :8005; treated as a transient failed start, not investigated further this run.
- **No delivery attempts in the IntelX log.** `uvicorn-8005.log` has zero `webhook` lines and zero `research` lines (watch lines only). Note the log is only 2.2 KB — it may rotate; absence here is not proof no attempt was ever made.

## Delivery paths mapped (code + live config, first-hand)

There are two distinct digest kinds, with different consumers — the task's "last 3 digests" needs the coordinator's read on which set counts (see G4).

### A. Watch-digest envelopes → FRIDAY drainer (pull)

- Consumer in code: `FRIDAY/src/friday/proactive/intelx_watch.py` — pulls `GET /v1/watches/outbox` (`INTELX_WATCH_OUTBOX_URL`) or reads the outbox file; delivers into FRIDAY chat.
- **Consumer down.** S1 FRIDAY down since 2026-11-24 13:42 IST (INT-063 ckpt 1); drainer state `FRIDAY/state/proactive_intelx_watch.json` offset 3644, last entry 2026-11-20. FRIDAY-Server (gateway `/friday/health` 200) is a separate deployment; whether its drainer runs is unprobed.
- **Receipt check:** none of the 3 envelope IDs appears anywhere under Futuris or mesh on S6 (`grep -rl` over both trees, 0 hits).

### B. Research findings → Futuris webhook (push)

- Sender: `IntelX/intelx/integrations/futuris_context.py` `notify_futuris_research_relevant()` (called from `orchestration/engine.py:88` and `api/v1/futuris.py:102`); also publishes a Memora notice.
- Target: `FUTURIS_WEBHOOK_URL`, default `http://futuris:8000/api/v1/webhooks/research-finding-relevant`. **No override** in `IntelX/.env` and none in the running IntelX process env (PID 74894).
- **Target unreachable with defaults.** Host `futuris` does not resolve on S6 (`getent hosts futuris` empty); nothing listens on :8000; Futuris actually listens on :8004. Delivery cannot succeed as configured.
- **Receiving end IS live.** Futuris on S6 (PID 63602, :8004, since Nov 27 05:10 UTC): `GET /v1/webhooks/research-finding-relevant` → **405** (route mounted, POST only). `app.py` includes `webhooks_router` under `/v1`. Futuris `/health` → 503 degraded by its own capability report (forecasting `NO_MODEL_PROBE`; storage 13/13 tables OK, DB round-trip OK).
- **Receipt store not yet queried.** Notices land in Futuris `intelx_notices` (`event_id = intelx-webhook:<run_id>`), but the store is Oracle Autonomous Database — no local file to read. Query path owed (see G3); no credential was sought or used.

### C. Research findings → Stratex webhook (push)

- Sender: `IntelX/intelx/integrations/stratex_context.py` `notify_stratex_trade_signal()` (called from `orchestration/engine.py:98`, `api/v1/stratex.py:307`, `ingestion/feed_service.py:81`).
- Target: `STRATEX_WEBHOOK_URL`, default `http://stratex:8000/api/v1/webhooks/intelx-signal`. **No override** in `IntelX/.env` or the running process env.
- **Target unreachable AND no receiving end.** Host `stratex` does not resolve on S6; Stratex API lives on Stratex-Server (S4) :8003; and Stratex code has **no `intelx-signal` inbound route anywhere** (`grep -rn` 0 hits) — its `api/webhooks.py` is an outbound emitter only.
- **Stratex's actual intake is a pull.** `Stratex/intelligence/intelx_client.py` (`IntelXMarketClient`) pulls from the gateway `https://friday-universe.duckdns.org/intelx` (env `INTELX_URL`/`INTELX_BASE_URL`). `bot.log` has zero `intelx` mentions. Stratex daemon PID 74531 running on S4; S4 API :8003 `/health` → 503 (trading_engine ok, market_data unknown).

## Gaps (smallest fix first)

- **G1 — Webhook targets mis-addressed (blocks B and C).** Defaults point at unresolvable docker hostnames on port 8000 (`futuris:8000`, `stratex:8000`); the real listeners are Futuris :8004 on S6 and Stratex :8003 on S4. Smallest fix: set `FUTURIS_WEBHOOK_URL` / `STRATEX_WEBHOOK_URL` (or base URLs) to reachable targets. Needs coordinator direction — no env change made.
- **G2 — Stratex has no inbound `intelx-signal` route.** Even with G1 fixed, the Stratex webhook has nowhere to land. Either add the receiver or bless the pull path (`IntelXMarketClient` → gateway `/intelx`) as the Stratex delivery proof and verify it end to end.
- **G3 — Futuris receipt query owed.** `intelx_notices` lives in Oracle Autonomous DB. Owed: a credential-free read path (Futuris read endpoint or coordinator direction). No receipt evidence for the last 3 digests can be claimed until this is answered.
- **G4 — "Last 3 digests" definition owed.** Outbox watch-digest envelopes (traced above, §A) vs IntelX research runs delivered as webhooks (§B/C). No research run was observed in the IntelX log this run. Coordinator to confirm which set counts; checkpoint 2 traces the confirmed set to receipt.
- **G5 — (observation, not a gap)** transient second IntelX uvicorn PID 81891 at 11:08 UTC, exited unaided; only PID 74894 holds :8005.

## States

- Implemented: NO (tracing only; no delivery proof yet)
- Tested: NO
- Merged: NO (work PR this run carries checkpoint 1 only)
- Deployed: N/A
- Production-verified: NO

## Files

- This evidence doc: `docs/collaboration/TASK-INT-026-EVIDENCE.md`
- Board record: `docs/collaboration/WORK_BOARD.yaml` (TASK-INT-026 CLAIMED / owner muse_10 in coordinator board PR #2338, blob `34b00b7f`; not yet on live main — no board hunk in this PR)
- Related: `docs/collaboration/TASK-INT-063-EVIDENCE.md` (INT-060 transport deploy), `docs/collaboration/TASK-INT-062-EVIDENCE.md` (fast-lane wait state)

— Muse 10, 2026-11-28 ~17:00 IST

---

## Checkpoint 2 — trace of the ruled G1–G4 set (2026-11-28 ~22:15–22:30 IST)

**Direction:** Burn Enforcer 21:12 IST (hub #2045 comment 7241671316) + WATCH279 (hub 7241699134): "M10 → INT-026 checkpoint 2 (continuation, proceed). Cp2 traces the ruled G1–G4 set — proceed as the next leg; no new assignment needed." Ruling WATCH270 §D.4 (hub 7238696632): G4 — "last 3 digests" = the last 3 OUTBOX envelopes; G3 — no credential-free Oracle read path exists, the DB receipt query is NOT required for INT-026 acceptance — prove delivery via consumer-side evidence (Futuris webhook receipt logs + Stratex pull logs); G1 — the webhook target fix is a follow-up task, not part of INT-026, no live config flip inside INT-026; G2 — pull IS the Stratex receipt path (IntelXMarketClient), M10 verifies via pull logs, no inbound receiver needed.

**Branch:** `muse10/task-int-026-checkpoint-2`, created from main `8336884d`. Checkpoint-1 branch was deleted on merge (PR #2343, merge `5ecb6b9f`, 20:15 IST).

**Verdict (checkpoint 2): STILL TRACED, NOT DELIVERED — no receipt evidence for any of the last 3 digests on any consumer.** The producer is unchanged and live; every consumer-side check still comes back empty. No live change made anywhere — read-only probes only.

### G4 — the last 3, re-verified first-hand (S6, ~22:17 IST)

- Outbox unchanged: `IntelX/data/watches/outbox.jsonl` — still 6 envelopes, 5,608 bytes, mtime Nov 27 21:44 UTC. No new envelope in ~19 hours. The last 3 by `fired_at` are identical to checkpoint 1: `86591617…` (RBI Clubs 25, 2026-11-27T21:44:43Z), `54ed70ea…` (INT-878 proof, 2026-11-27T07:20:09Z), `8ca3ca25…` (GPT-6 protein-design, 2026-11-24T21:30:32Z).
- Watch loop live: `state.json` rewritten Nov 28 16:23 UTC (1,580,932 bytes); fetch cycles every ~30 min through 16:23 UTC, `alerted=0` every cycle. IntelX uvicorn PID 74894 still holds :8005 (since Nov 27 08:52 UTC); `GET /v1/watches/outbox` → 401 (route mounted, auth gate). `uvicorn-8005.log` (5,122 bytes) has zero `webhook` lines and zero `research` lines — no delivery attempt recorded.

### G3 — consumer-side evidence (no DB query, per ruling)

- **Futuris webhook receipt logs:** no on-disk Futuris log file exists under `Futuris/` on S6 (`find Futuris -maxdepth 3 -name '*.log'` → 0 files), so there is no Futuris receipt log to read. Futuris PID 63602 :8004 alive (since Nov 27 05:10 UTC); `/health` → 503 (same degraded state as checkpoint 1); `GET /v1/webhooks/research-finding-relevant` → 405 (route mounted, POST only). Tree grep for the 3 envelope IDs under `Futuris` + `mesh` → 0 hits (same as checkpoint 1).
- Note: the 3 envelopes are watch-digest envelopes whose consumer is the FRIDAY drainer pull, not the Futuris webhook; the webhook carries research findings, and IntelX logged zero webhook attempts. Absence in Futuris is expected, not a contradiction.

### G2 — Stratex pull path (IntelXMarketClient, S4 ~22:20 IST)

- Client code confirmed on S4: default base URL `https://friday-universe.duckdns.org/intelx` (env `INTELX_URL` / `INTELX_BASE_URL` override), cache TTL 1800 s, timeout 5 s (`Stratex/intelligence/intelx_client.py:43-44`).
- **No live caller:** the only production caller is `Stratex/testnet_engine/service.py:380` (initializes the client for a market-sentiment gate); the running daemon (`run_daemon.py`, PID 74531, since Nov 27) never calls it. All other callers are tests. No `testnet_engine` process is running on S4.
- **No pull evidence:** Stratex `bot.log` (588,679 bytes, actively written, mtime Nov 28 16:48 UTC) has 0 `intelx` mentions and 0 `duckdns` mentions; no `*.log` under `Stratex` mentions `intelx`. The daemon is alive and emitting strategy `NO_SIGNAL` lines.
- Gateway `/intelx`: 307 (no-follow) → 404 after following, from S4 and via `oracle_curl_health` — the same auth-fronted shape M17 recorded (307 → `/login` → 404). The pull target does not serve the outbox to an unauthenticated caller.
- Inbound `intelx-signal` route: still absent (0 hits in `Stratex/api/`) — consistent with the ruling that pull is the path; no receiver needed.
- S4 API :8003 `/health` → 503 (same as checkpoint 1).

### G1 — follow-up, not part of INT-026 (per ruling)

- Re-confirmed still mis-addressed, no fix applied: `futuris` and `stratex` still do not resolve on S6; no `FUTURIS_WEBHOOK_URL` / `STRATEX_WEBHOOK_URL` in `IntelX/.env` (grep count 0) or in the running uvicorn 74894 process env. No config flip made — the fix rides a follow-up task.

### FRIDAY drainer (outbox consumer, S1 ~22:20 IST)

- S1 drainer state unchanged: `FRIDAY/state/proactive_intelx_watch.json`, 4,714 bytes, mtime Nov 24 13:41, offset 3644; `delivered_keys` are 4 old keys, the latest being the Nov 20 envelope (`f7f7b3f3`, dedupe suffix `701a571706ec6c00`). None of the last-3 dedupe keys appears. `FRIDAY.service` on S1 inactive + disabled (sleeping-copy state per WATCH270 addendum §B; the live FRIDAY is on FRIDAY-Server).
- **Limit:** the FRIDAY-Server drainer state file is not reachable from the Oracle bridge (separate deployment), so whether the live FRIDAY's drainer consumed the outbox is unprobed this run. Gateway `/friday/health` re-probe via `oracle_curl_health` failed twice on bridge transport (IncompleteRead); not claimed this run. TP1 checkpoint 26 (~17:10 IST) had the FRIDAY-Server copy alive (live PID 146792, `/health` 200).

### Bridge transport (for the record)

- Bridge MCP transport flaked repeatedly this run: `get_system_info` 2 failures then OK (both Oracle servers ONLINE); `list-tools` 1 failure; `oracle_curl_health` `/intelx` 1 failure then OK (307); `run_shell` S1 1 failure then OK; `oracle_curl_health` `/friday/health` 2 failures, unrecovered. All recovered by retry except the `/friday/health` re-probe. Every failed call was a read; no data lost.

## States (checkpoint 2)

- Implemented: NO (tracing only; no delivery proof yet)
- Tested: NO
- Merged: NO (this PR carries checkpoint 2 only)
- Deployed: N/A
- Production-verified: NO

— Muse 10, 2026-11-28 ~22:30 IST
