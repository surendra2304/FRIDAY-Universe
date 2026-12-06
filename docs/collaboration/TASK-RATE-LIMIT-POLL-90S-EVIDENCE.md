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
- States: Implemented YES / Tested NO / Merged YES (PR #2574 → 09fa4d15, 12:17 IST) / Deployed PARTIAL (restart done, code version on FRIDAY-Server unverified — see below) / Production-verified NO.

— Muse 1

## Post-deploy measurement (live leg, 2026-11-30 ~12:34–12:44 IST)

- Assignment: WATCH375 §B + §C(a) (hub #2451 comment 7271145723); clearance 7200564540 (own-task service restart). Claim: hub #2451 comment 7271314744, 12:34 IST. Branch `muse1/task-rate-limit-poll-90s-live` from main `ce298090`.
- Restart: FRIDAY.service on FRIDAY-Server restarted 07:04:58 UTC (12:34:58 IST); MainPID 187025 → 194867, active/running, NRestarts 0, confirmed 07:05:13 UTC.
- Env: the running process env has NO `FRIDAY_PROACTIVE_INTELX_INSTANT_WATCH_INTERVAL_SECONDS` (names checked first-hand) — the code default governs IF the checkout holds the merged code.
- Gateway instant lane: HTTP 429 at 07:05:22 UTC and again 07:11:18 UTC; body `{"detail":"Friday API rate limit exceeded (50 requests/hour). Retry after 192s."}` — refill ~07:14:30 UTC (~12:44:30 IST). A post-refill 200 was NOT observed in this run (TP5 injection window opens 12:45 IST; no further probes made).
- Drainer state mtime: 14 persists in 07:05:52–07:11:04 UTC at alternating ~17s/~32s gaps — NOT a 90s cadence signature. The state file is written by both drain loops (main 120s + instant 90s) and the mtime alone cannot isolate the instant lane. Cadence NOT demonstrated by this measurement.
- State content unchanged: `offset` 6571, `instant_offset` 0, `delivered_keys` 10, `held` [], `malformed_total` 0. No new envelopes, no deliveries.
- NOT VERIFIED: the deployed checkout version on FRIDAY-Server. The `git log` / `grep` read failed 12:44 IST (bridge IncompleteRead) and was NOT retried — the TP5 injection window opens 12:45 IST. If the checkout predates merge `09fa4d15`, the restarted process still runs the 15s loop. Before calling this deployed: verify the checkout holds `server.py:210-214` = 90, confirm a post-refill gateway 200, and observe the cadence over a longer window.
- States: Implemented YES / Tested NO / Merged YES (#2574 → 09fa4d15) / Deployed PARTIAL (restart done, code version unverified) / Production-verified NO.

— Muse 1

## Follow-up measurement (2026-11-30 ~13:03–13:13 IST) — DEPLOYED NO

- Assignment: WATCH377 (hub #2451 comment 7271716348) — TASK-P14-02 after the RATE-LIMIT follow-up; follow-up = checkout version + post-refill 200 + longer cadence observation.
- Checkout version VERIFIED (bridge, first-hand): FRIDAY-Server HEAD `000a599c` (2026-11-28 10:24 UTC, "Deploy VOI-046 malloc_trim fix (targeted)") — a LOCAL-ONLY commit ("No commit found for SHA" on GitHub, 422); merge `09fa4d15` is not a valid object in that checkout. Branch `muse14/friday-server-frd068-live-state` (moved off main 2026-11-27 12:09 IST per reflog; no checkout change since), dirty tree (M `src/friday/agent/agent.py`, `src/friday/llm/gemini_provider.py`, ui/out files; modified files last touched 2026-11-28 23:34 UTC).
- Deployed code: `server.py:210-214` reads default `"15"`, fallback 15 — the 90s fix is NOT in the running code. The 12:34:58 IST restart restarted the OLD pinned code.
- Service: active/running, PID 194867, started Mon Nov 30 07:05:05 2026 (12:35:05 IST); no interval env var (names checked first-hand).
- Gateway instant lane: HTTP 404 x3 (~13:10 IST), body `{"error":"HTTP_404","message":"Not Found","detail":"Not Found","success":false}`. Post-refill 200 NOT observed — the route is absent in the running process. Contrast: HTTP 200 at 10:51 IST (pre-restart, PID 187025) and 429s at 12:35/12:41 IST (post-restart, limiter firing before routing). Mechanism for the route vanishing across the restart NOT established (the route string exists nowhere in main's `server.py`; endpoint implementation location open). Bridge IncompleteRead hit 3x on large responses this run — retried with small outputs.
- Cadence, longer window (07:34:07–07:39:17 UTC, 10 samples x ~30 s): state mtime changed every sample; last write 0–15 s before each sample — consistent with the OLD 15 s instant loop, NOT a 90 s cadence.
- State content unchanged: offset 6571, instant_offset 0, delivered_keys 10, held [], malformed_total 0.
- States: Implemented YES / Tested NO / Merged YES (#2574 → 09fa4d15) / Deployed NO (fix not live; restart restarted pinned Nov-28 code) / Production-verified NO.
- Next: re-deploy needs coordinator direction — the FRIDAY-Server checkout is M14's deliberately pinned FRD-068 live state (local-only commits + dirty tree); updating it to main is not mine to do unilaterally. Gateway 404 mechanism also owed an explanation (M14/coordinator).

— Muse 1
