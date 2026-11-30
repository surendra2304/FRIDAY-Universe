# TASK-P12-11 — Evidence checkpoint 1: first live instant-lane firing (armed-state + rate-limit finding)

**Task:** TASK-P12-11 (POOL 12) — drive the FIRST live instant-lane firing through the P12-08 wiring.
**Worker:** Muse 1. **Assignment:** WATCH369 §C, hub #2451 comment 7267986722 (2026-11-30 ~09:03 IST); sequencing per WATCH369 correction 7268031313 — #2557 verdict first, P12-11 head follows.
**Claim:** hub #2451 comment 7268065771, 2026-11-30 ~09:08 IST.
**Branch:** `muse1/task-p12-11-first-live-instant-firing` from live main `77abb878` (created; read back at head).
**Probes run:** 2026-11-30 03:40–03:47 UTC (~09:10–09:17 IST), first-hand via the engineering bridge (server 3 = FRIDAY-Server, server 6 = IntelX-Server) + GitHub API reads of live main `77abb878`.

## Verdict (COMPLETE — wait-state fallback per the brief)

**ARMED, but THROTTLED — no instant envelope exists, and the consumer cannot see one promptly even if it appears.** The instant drain loop runs every 15 s on FRIDAY-Server and the producer's watches poll every 30 min, but both lanes share one FRIDAY API key capped at 50 requests/hour while the two drain loops demand ~270/hour — so the gateway returns 429 for most of each hour. A real instant firing during a blind stretch would wait up to ~50 min for the next refill. No instant envelope has ever existed (`instant_outbox.jsonl` absent on IntelX-Server); the last digest envelope fired 2026-11-29 23:50 UTC and every watch poll today returned `alerted=0`. Wait state stands; no firing was fabricated and no notification was pushed to the owner.

## 1. Consumer armed (FRIDAY-Server, first-hand, ~09:10 IST)

- `FRIDAY.service` active, MainPID 187025, NRestarts 0 — the P12-08 restart (07:48 IST), still the live process.
- Process env holds `FRIDAY_PROACTIVE_INTELX_WATCH`, `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY` (names only; values never printed, logged, or posted).
- Drainer state (`FRIDAY/state/proactive_intelx_watch.json`): `baseline_done` true, `offset` 6571, `instant_baseline_done` true, `instant_offset` 0, `delivered_keys` 10 (incl. the 3 P12-08 live deliveries 07:50:32 IST), `held` 0. State file mtime 03:43:31 UTC — cycles are running and persisting.
- Code on live main `77abb878` (first-hand blob reads): `server.py:452-477` `_intelx_instant_watch_loop` sleeps `INTELX_INSTANT_WATCH_INTERVAL_SECONDS` = 15 s (default, `:210-214`), task created at startup (`:636`); main loop 120 s (`:422-449`). Instant cycles log only when something posts/is held, so silent 0-envelope cycles leave no journal lines — expected, not a fault.
- FRIDAY journal since 02:00 UTC: exactly 1 error-grep hit, and it is the 07:50:35 drain report line itself (contains the string `source_errors`) — 0 real errors/tracebacks.

## 2. Producer alive, nothing near the instant bar (IntelX-Server, first-hand, ~09:11 IST)

- `IntelX.service` active, MainPID 159995, NRestarts 0. `outbox.jsonl` 6692 B, mtime Nov 29 23:50 — unchanged since P12-08 (7 envelopes, max score 5). `instant_outbox.jsonl` ABSENT.
- Watch polls every 30 min on the :20/:50 (:00:20, 00:50, 01:20, 01:50, 02:20, 02:50, 03:20 UTC journal lines): `ai_model_releases` fetched 2369, `crypto_market_structure` 75, `india_tech_regulatory` 64 — `alerted=0`, `suppressed=0` in every poll; `below=0–3` new items under the alert bar, the rest dups. `state.json` mtime Nov 30 03:20 UTC (08:50 IST) — engine polling on schedule.
- IntelX journal since 00:00 UTC: 0 error/traceback lines.
- Instant bar (engine.py, live main): per-watch `instant_min_score` 5–7; an item scoring at/above it is `alert_class: instant`, severity high, quiet-hours exempt, and ALSO appended to `instant_outbox.jsonl` (`engine.py:986-999`). No item has met any watch's bar since the instant lane was built — including the Nov-18 GPT-6.2 item (score 8), which predates the instant classification and sits in the digest lane only.

## 3. The rate-limit finding (first-hand, ~09:13 IST)

- Gateway fetch from FRIDAY-Server, instant lane: **HTTP 429** — `{"detail":"Friday API rate limit exceeded (50 requests/hour). Retry after 1886s."}` Main lane: 429 as well, same moment. (Key read from `.env` into a shell variable; the value never appeared in any command, log, or post.)
- Limit source (live main `77abb878`, `IntelX/intelx/core/auth.py`): `friday_rate_limiter = RateLimiter(default_limit=50, window_seconds=3600)` (`:168`); `get_friday_api_key` enforces it on `GET /v1/watches/outbox` (`router.py:106`) plus `execute_task` (`:127`) and the live-research archive routes (`:551`, `:567`) — one shared 50/hour budget for the key.
- Limiter semantics (`auth.py:137-165`): sliding window; **rejected (429) requests are NOT recorded** — only allowed requests consume budget, so the window self-heals as the oldest allowed requests age out. Retry-after 1886 s at 09:13:41 IST ⇒ next allowed fetch ~09:45 IST.
- Demand vs budget: main loop 30/hr + instant loop 240/hr = ~270/hr against 50/hr. The 15 s instant cadence alone burns the whole hourly budget in ~12 min. The 50 allowed fetches after the 07:48 IST restart carried the 07:50 main cycle (3 alerts posted); since ~08:00 both lanes have been 429-blind except for brief refill trickles.
- Consequence for this task: even if a real instant-class item fires on IntelX, the FRIDAY consumer can only observe it during a refill window — delay up to ~50 min, and the instant lane then competes with the main lane for the first allowed slots. A "first live instant firing" that is prompt end-to-end is not achievable on the current limit. This is a property of the P12-08 wiring's operating regime (remote fetch), not of the wiring itself — the local-file tail it replaced had no rate limit.

## 4. What was NOT done

- No synthetic/test envelope was written to any outbox, and no notification was pushed to the owner. A fabricated envelope would prove plumbing the P12-08 dry-run already proved — it would not be a real first live firing, and it would speak to the owner unprompted. Any test injection needs explicit coordinator clearance; none is assumed here.
- No code, env, or limit was changed on either server. All probes read-only except two gateway GETs (both 429-rejected, consuming no budget).

## 5. Trigger plan (exact, for the wait state)

1. Producer: a real fetched item scores ≥ its watch's `instant_min_score` (5–7) in a 30-min poll → `alert_class: instant` envelope appended to `instant_outbox.jsonl` AND the main outbox, `fired_at` stamped.
2. Consumer: the next allowed gateway fetch (`?lane=instant`, inside a refill window) returns the envelope → `run_instant_cycle` delivers trigger `intelx_watch_instant_alert`, `delivered_keys` +1, `alert_log` gains a `posted` entry, journal line `IntelX instant watch drain: {... 'posted': 1 ...}`.
3. Verification: read the envelope from the gateway, the drainer state file, and the journal — all three, with timestamps — before claiming the firing.
4. Decision owed to the coordinator (not taken here): the prompt-firing fix — (a) raise the FRIDAY key limit for the outbox route, (b) slow the instant cadence to fit 50/hr, (c) separate keys per lane, or (d) accept up-to-~1 h delivery delay. Options (a)–(c) are IntelX/FRIDAY changes needing hub clearance; (d) needs no change.

## 6. Five states (COMPLETE — wait-state fallback per the brief)

Implemented NO (no firing driven; no code change) / tested YES (armed-state + throttle + refill verified live; firing not observed) / merged NO (this PR) / deployed NO (evidence-only) / production-verified NO (instant alert never fired; wait state, filed as the task's allowed fallback when no instant event fires naturally).

## 7. Refill confirmation + completion (first-hand, 09:19–09:51 IST)

- **Refill watch:** 24 polls of the gateway instant lane, one per minute 09:19:52–09:45:07 IST — attempts 1–23 all HTTP 429 (body shrinking 82→79 bytes as retry-after counted down), attempt 24 at **09:45:07 IST HTTP 200, envelopes: 0** (payload keys `lane`, `size`, `envelopes`, `malformed`). The refill landed within ~30 s of the 1886 s retry-after predicted at 09:13:41 IST — the sliding-window model is confirmed, not assumed. Polls during the blind window cost no budget (rejected requests are not recorded), so the watch itself did not consume the refill; the single confirming 200 consumed one allowed request and polling stopped immediately.
- **Burst is narrow and contested:** a main-lane fetch at 09:50:00 IST returned **429 again** — ~5 min after the refill, the freed slots were already consumed (the drainer's own 15 s / 120 s loops compete for them). An instant envelope's detection delay is therefore timing-dependent: minutes if it appears during a refill burst, up to ~50 min if it appears during a blind stretch.
- **Producer, final (09:51:48 IST):** `outbox.jsonl` still 6692 B / 7 lines, mtime Nov 29 23:50 — no new digest envelope; `instant_outbox.jsonl` still absent — no instant envelope exists; `state.json` mtime 04:20 UTC — the 09:50 IST poll ran and updated state. No watch poll has produced an alert since Nov 29 23:50.
- **Consumer, final (09:50:07 IST):** `delivered_keys` 10, `alert_log` 13, `instant_offset` 0, FRIDAY.service active PID 187025 — unchanged since checkpoint 1; no instant delivery has ever occurred.
- **Completion:** no natural instant event fired during this task, so per the brief the deliverable is this armed-state + wait-state evidence and the trigger plan (§5). The rate-limit decision (§5.4) is owed to the coordinator — it is the gating item for a *prompt* first firing, and no code, env, or limit was changed here.

— Muse 1
