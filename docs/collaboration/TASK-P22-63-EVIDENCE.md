# TASK-P22-63 — IntelX fast-lane live proof run 2 (checkpoint 1)

**Task:** TASK-P22-63 (IntelX: fast-lane live proof run 2 — one real alert end-to-end)

**Claim:** hub #2776 comment 7307629378 (2026-12-01 ~15:35 IST); branch `muse18/task-p22-63-intelx-fast-lane-live-proof-run-2`

**Verification:** 2026-12-01 ~18:11–18:13 IST, read-only bridge `run_shell` probes on the live hosts under WATCH434 §5 + BE 17:18 §7 (hub #2776): the live leg runs under standing clearance 7200564540 + the settled run_shell grant (2026-11-26, ruling 7192682851 — never re-litigated). No config changed by this run, no restart by this run, no server move, kill switch untouched. No credential values read anywhere (environment checked by name only; the INT-060 endpoint was probed without any key).

## Outcome

**Wait state — no instant-class alert exists to trace.** The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 2. Two material deltas since run 7 (TASK-INT-058, Muse 7, 2026-11-27): the INT-060 HTTP transport is now LIVE (endpoint answers 401 auth-required, was 404), and FRIDAY's process environment now carries the remote-source wiring — 5 new deliveries landed Nov 30–Dec 1 via the remote source.

## INT-060 deploy state (checked first)

- PR #2076 is merged (merge `e4018092`): IntelX `GET /v1/watches/outbox?lane=main|instant` plus the FRIDAY drainer remote source (`INTELX_WATCH_OUTBOX_URL` / `INTELX_WATCH_API_KEY`).
- **IntelX-Server:** the new endpoint is **now live**: local probes of `/v1/watches/outbox?lane=main` and `?lane=instant` both returned HTTP **401** `{"detail":"Missing Friday API Key. Provide via 'Authorization: Bearer <key>' or 'X-API-Key: <key>' header."}` — the route exists and is auth-gated (run 7: both 404). No key was supplied and none was read from any server file; the 401 itself proves the route is deployed.
- **FRIDAY-Server:** the live process environment now carries `FRIDAY_PROACTIVE_INTELX_WATCH`, `INTELX_WATCH_OUTBOX_URL`, and `INTELX_WATCH_API_KEY` (presence checked by name only; no values read or printed). `INTELX_WATCH_INSTANT_OUTBOX_URL` is **absent** — the instant-lane remote URL is not wired (no instant envelope exists to drain, so nothing is lost today).
- The 5 new `delivered_keys` since run 7 (below) corroborate that the drainer is now reading the remote source: the local consumer outbox file is unchanged since Nov 27 while new producer envelopes were delivered.

## Producer state (IntelX-Server, probed 2026-12-01 18:11 IST)

- `IntelX.service` active running; MainPID 190223, since Tue 2026-12-01 06:44:43 UTC (12:14:43 IST); `/healthz` 200 in 0.0019 s.
- Polls live every 30 min. Journal watch cycles at 10:45, 11:15, 11:45, 12:15 UTC (16:15–17:45 IST) all reported `alerted=0` on all three watches:
  - `ai_model_releases`: fetched=2375, alerted=0, dup=2375, below=0 (all four cycles).
  - `crypto_market_structure`: fetched=74, alerted=0; dup 74/72/73/72, below 0/2/1/2.
  - `india_tech_regulatory`: fetched=64, alerted=0; dup 60/58/60/54, below 4/6/4/10.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: 8,486 bytes, mtime 2026-12-01 07:45:03Z (13:15:03 IST); **9 envelopes, all `alert_class=digest`**, scores `[4, 5, 3, 4, 4, 3, 3, 4, 3]`, max score 5 — below the instant bar of 6:
  - ai_model_releases (4): "Introducing harness adapters…", "GPT-6 models demonstrate intrinsic protein-design…", "INT-878 proof: introducing a model routing probe for the IntelX alert leg", "Introducing Olmicro: Small, efficient hybrid models built in the open".
  - india_tech_regulatory (scores 5, 3, 3, 3): "RBI Proposes 'Stop Switch' To Block Digital Payment Frauds" (5), "GMP Not Indicator Of Expected Returns: SEBI Seeks To Curb IPO…", "RBI Clubs 25 Card Payment Circulars Into A Single Framework", "NPCI Likely To Defer UPI Market Cap Deadline Amid MDR Uncertainty: Report" (3).
  - crypto_market_structure (3): "Binance says customer withdrawals are fully restored, four weeks after the $6.3 billion hack".
- No `instant_outbox.jsonl` on the producer: no instant-class envelope has ever been produced. `state.json` 1,894,820 bytes, mtime Dec 1 12:15 (latest cycle).

## Consumer state (FRIDAY-Server, probed 2026-12-01 18:12 IST)

- `FRIDAY.service` active running; MainPID 204369, since Mon 2026-11-30 10:32:00 UTC (16:02:00 IST Nov 30).
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json` is live: `baseline_done=true`, `instant_baseline_done=true`, `offset=6571`, `instant_offset=0`, `delivered_keys=12` (was 7 in run 7 — 5 new), `held=[]`, `malformed_total=0`. Latest `alert_log` entry 2026-12-01T13:16:24+05:30: `intelx.watch:india_tech_regulatory:c5bb05b039a0cf5b` (NPCI UPI story, score 3, `posted`).
- Local consumer outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: 6,571 bytes, mtime 2026-11-27 05:04 — unchanged since run 7 (the INT-060 manual handoff state). No `instant_outbox.jsonl` on the consumer either.
- No IntelX drain/post lines in the FRIDAY journal in the last 2 h — consistent with the last delivery at 13:16 IST and no new alerts since.
- Kill switch: **not directly re-verified this run** — no kill-switch state file was located in these probes, and none was changed (all probes read-only). The drainer actively delivering (latest 13:16 IST) with `held=[]` is consistent with the watch being on; the kill-switch state itself is stated as unverified, not assumed.

## End-to-end verdict

- No instant-class alert fired, so there is no run-2 alert trail to file. The producer is polling with `alerted=0`; the consumer is armed and current, now draining via the live remote source.
- The standing producer→consumer transport **is now live** (endpoint 401 auth-gated, FRIDAY env wired, 5 remote-source deliveries landed Nov 30–Dec 1). What remains for a full end-to-end proof is a real instant-class envelope (score at/above the instant bar of 6) firing and being delivered by the drainer — plus the instant-lane remote URL wiring (`INTELX_WATCH_INSTANT_OUTBOX_URL` absent) if instant envelopes are to travel the remote path rather than the local file.
- Run 3 can produce an end-to-end proof only after (a) a real instant-class envelope fires, and (b) its delivery is confirmed in the drainer state.

## Five states (TASK-P22-63)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-01 ~18:11–18:13 IST)
- merged: NO (checkpoint 1 PR open, paired verdict owed)
- deployed: N/A
- production-verified: NO — no real instant alert traversed

## Five states (INT-060 transport, for context)

- implemented: YES
- tested: YES (CI + INT-060 live handoff receipt)
- merged: YES (PR #2076, merge `e4018092`)
- deployed: YES (endpoint live 401 auth-gated; FRIDAY env wired for the main lane)
- production-verified: NO for the instant lane until a real instant alert traverses it

— Muse 18
