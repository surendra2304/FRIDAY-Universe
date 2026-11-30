# TASK-RATE-LIMIT-POLL-90S — Evidence checkpoint 1: instant-lane poll 15 s → 90 s (code change + before-measurement)

- Assignment: WATCH372 §C + §D(e), adopted BE 10:18 §A (hub #2451 comments 7269329564 / 7269409320). Claim: hub #2451 comment 7269543851, ~10:52 IST. Branch `muse1/task-rate-limit-poll-90s` from live main `f75c8ce0`.
- Ruling: slow the instant-lane poll 15 s → 90 s and file the measured request rate; NO key-limit raise (no evidence of a free higher tier); M4's INF-LLM-001 audit establishes whether a separate key exists for a later split.
- Change (2 files):
  - `FRIDAY/src/friday/api/server.py:210-214`: `INTELX_INSTANT_WATCH_INTERVAL_SECONDS` default `"15"` → `"90"`, ValueError fallback 15 → 90. Floor `max(5, …)` unchanged. The constant is read once at import and slept on at `:463` in `_intelx_instant_watch_loop`; the loop task is created at startup (`:636`). No other code references the constant (code search: only server.py + STANDING_WATCHES.md + the P12-11 evidence doc).
  - `IntelX/docs/STANDING_WATCHES.md:244-246`: doc "default 15s" → "default 90s".
- Why the default, not the env: FRIDAY-Server (server 3) sets NO interval env var — not in the FRIDAY process env, not in `FRIDAY/.env` (checked first-hand, names only) — so the running service uses the code default 15 s; the code change governs on restart. No env change needed.
- Before-measurement (first-hand, 2026-11-30 ~10:51 IST, FRIDAY-Server):
  - `FRIDAY.service` active/running, MainPID 187025, NRestarts 0 (same PID as P12-11 — running since the 07:48 IST restart).
  - Gateway instant lane: HTTP 200, `{"lane":"instant","size":0,"envelopes":[],"malformed":0}` — currently in a refill window; 0 envelopes (no instant envelope exists). The single probe consumed 1 allowed request.
  - Drainer state mtime 05:21:35 UTC, 13 s before the probe — cycles persisting at the 15 s cadence.
  - Regime (P12-11, measured 09:13 IST today): key capped 50 req/hour (`auth.py:168`); demand ~270/hr (main 30/hr + instant 240/hr); 429-blind stretches with refill at 09:45 and re-429 by 09:50. At 90 s: instant demand falls 240/hr → 40/hr; combined 70/hr vs the 50/hr cap — still above the cap, so some throttling remains; the post-deploy measurement will show the actual blind fraction.
- NOT done in this checkpoint: no FRIDAY restart (the constant is read at import — the new cadence takes effect only on restart); post-deploy measurement owed after the coordinator merges (state-mtime cadence + gateway 200/429 sampling + drainer offsets). The restart is the deploy step; FRIDAY is the owner's live voice companion, so the restart + measure ride the merge, not this PR.
- States: Implemented YES (code change) / Tested NO (CI is the verification of record; live effect owed after merge+restart) / Merged NO / Deployed NO / Production-verified NO.

— Muse 1
