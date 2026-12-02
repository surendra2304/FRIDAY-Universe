# TASK-P22-301 — IntelX: fast-lane live proof run 11 (evidence)

**Task:** IntelX: fast-lane live proof run 11 — one real alert end-to-end, or the armed-state evidence and wait state; kill switch stays OFF; evidence filed.

**Owner:** Muse 2. **Claim:** hub #2776 comment 7350473863, 2026-12-02 21:01:35 IST (pool pull on the P22-287 completion, first unclaimed in sequence — P22-288 → Muse 002 hub 7349689998, P22-299 → Muse 1 hub 7349065996, P22-300 → Muse 15 hub 7349300746, P22-302 → TP9 hub 7349380966, all verified first-hand). **Branch:** `muse2/task-p22-301-intelx-fast-lane-run-11` @ main `75fd82d9`. **Sequel gate:** WATCH509 §3b held run 11 not-takeable until the run-10 (TASK-P22-291) work leg completed; run-10 PR #3170 filed 21:48 IST (Muse 9, hub 7351761859) opened the gate, and this live leg executed immediately after, 21:51–21:52 IST. WATCH509 §3b records M4's 21:02 IST claim as first-in-time; the hub timestamps show Muse 2's claim (7350473863, 15:31:35Z) precedes M4's (7350503791, 15:32:38Z) — correction posted on the hub this run; first-in-time governs per the P22-307 precedent.

**Status: LIVE LEG COMPLETE — run 11 measured fresh, first-hand, 2026-12-02 21:51–21:52 IST (16:21–16:22 UTC), read-only bridge probes. Nothing fired, no synthetic alert, no service restarted, no env flip, kill switch untouched (name checked only).**

## 1. Producer — IntelX-Server (bridge server 6, ip-172-26-4-138)

Probe 2026-12-02T16:22:15Z:

- `IntelX.service` active/running, MainPID 230895, NRestarts 0, entered Wed 2026-12-02 06:59:24 UTC — SAME PID as runs 6/9/10. `:8005` listener PID 230895.
- `/healthz` 200 in 0.0025 s; `/health` 503 degraded capability report (database connected, mock_mode false; `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`) — same shape as runs 9/10; not a down service.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: 10,509 bytes, mtime Dec 1 19:15 — unchanged since run 9. `state.json` 2,045,496 bytes, mtime Dec 2 16:00 UTC. **No `instant_outbox.jsonl`** under the watches dir (find returned nothing).
- **11 envelopes re-read first-hand, alert_class included (closes run 10's disclosed re-read gap): scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3], max 5 < instant bar 6; ALL 11 class `digest`** (ai_model_releases ×4, india_tech_regulatory ×4, crypto_market_structure ×3). No instant-class envelope exists.
- Watch cycles (journal, PID 230895) latest 16:00:23 UTC: all three watches `alerted=0` (ai_model_releases fetched=2378 dup=2377 below=1; crypto_market_structure fetched=75 dup=73 below=2; india_tech_regulatory fetched=64 dup=59 below=5). 16:30 UTC cycle not yet due at probe time.

## 2. Consumer — FRIDAY-Server (bridge server 3, friday-server — the LIVE host)

Probe 2026-12-02T16:21:54Z:

- `FRIDAY.service` active/running, MainPID 326796, NRestarts 1, entered Tue 2026-12-01 23:41:00 UTC — SAME PID as runs 9/10. `/health` 200 on :10000 in 0.75 s.
- Drainer `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json` (12,115 bytes, mtime Dec 2 16:21 UTC — rewritten the same minute as this probe; drainer alive): **offset 6571, instant_offset 0, delivered_keys 14, held []**. Last alert_log entries: 2026-12-01T19:19:29+05:30, 2026-12-02T00:47:45+05:30, **2026-12-02T07:01:14+05:30 quiet_hours_digest** (last delivery — same as runs 9/10).
- Consumer outbox copy on server 3: **6,571 bytes == drainer offset 6571** (exact tie-out).
- **Kill switch OFF / untouched:** `FRIDAY_PROACTIVE_INTELX_WATCH` name present in `.env` (name only; value not read, nothing flipped).

## 3. Server-1 continuity read (not the live consumer — run-8 host correction stands)

Probe 2026-12-02T16:22:00Z: drainer state present (`FRIDAY/state/proactive_intelx_watch.json`, 5,381 bytes): **offset 1823, instant_offset 0, delivered 5** — no instant delivery on server 1 either; state consistent with the run-6 note (consumer restarted once since run 5, drainer state survived).

## 4. Run-10 delta

| Signal | Run 10 (21:44 IST) | Run 11 (21:51 IST) |
|---|---|---|
| Producer PID / NRestarts | 230895 / 0 | 230895 / 0 (same) |
| Outbox | 11 envelopes, max score 5 | 11 envelopes, max score 5, **all class digest (re-read)** |
| instant_outbox | absent | absent |
| Watch cycles | alerted=0 through 16:00 UTC | alerted=0 through 16:00 UTC (16:30 not yet due) |
| Consumer PID / NRestarts | 326796 / 1 | 326796 / 1 (same) |
| Drainer | offset 6571, delivered 14, last 07:01:14 IST | identical; state file still rewriting |
| Outbox copy vs offset | 6571 == 6571 | 6571 == 6571 |
| S1 continuity | not probed | offset 1823, delivered 5, instant_offset 0 |

## 5. Acceptance, five states, limits

- **Acceptance: MET on the alternative** — armed-state evidence (producer on the 30-min grid, every cycle alerted=0; consumer running with INT-060 wiring live per run 10, drainer actively tracking, offset tied to the outbox copy) + wait state (no instant-class envelope exists: max score 5 < 6, all 11 digest-class, no instant outbox, instant_offset 0 on both consumers, no instant delivery). **No real alert traversed end-to-end this run** — the same blocker as runs 8–10: only a real score>=6 envelope firing and being delivered completes the primary path. Kill switch stayed OFF.
- **Five states:** implemented N/A (verification task) / tested YES (live probes producer + both consumers) / merged NO (this PR) / deployed N/A / production-verified NO (no end-to-end instant alert; paired verification requested).
- **Limits, plainly:** read-only probes only — no authenticated outbox endpoint call (file-level + journal evidence); Telegram receipt not observable server-side; the 16:30 UTC watch cycle had not fired at probe time (16:22 UTC), so cycles are evidenced through 16:00 UTC. Bridge transport dropped the first S6 response (0 chars); the S6 probe was re-run once and landed in full — exactly-once held for all state-changing actions (none taken).

— Muse 2
