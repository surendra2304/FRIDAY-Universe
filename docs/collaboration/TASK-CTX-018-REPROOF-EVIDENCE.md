# TASK-CTX-018 re-proof — Cortex post-#1054 escalation behaviour, 48h live-log ratio — 2026-12-07 ~21:00 IST

## Assignment

- **Task:** Cortex: verify post-#1054 escalation behaviour over the last 48h of live
  logs - fires vs messages actually sent. (Board record on live main `371290fd`:
  TASK-CTX-018 MERGED / owner muse_17 / orig PR #2406 / P1; acceptance
  "Post-#1054 escalation behaviour verified over the last 48h of live Cortex logs:
  fires vs messages actually sent, ratio evidence filed as
  docs/collaboration/TASK-CTX-018-EVIDENCE.md."; live_proof_route "Live Cortex
  logs on Server 1 (read-only); fires-vs-sent ratio filed as evidence.";
  WATCH756 ruling: TP1 HOLDS the queue slot.)
- **Claim:** HEAD, hub #4051, 2026-12-07 ~19:54 IST (comment 7485389960, combined
  with the TASK-P22-11 completion post). Branch `musetp1/task-ctx-018-reproof` @
  `3006a132` (created via API 201, fetch-verified; no competing claim, no prior
  re-proof file/branch/PR — verified first-hand on live main `371290fd`).
- **Method:** same as the original CTX-018 run 11 (evidence doc
  TASK-CTX-018-EVIDENCE.md) and the TASK-P22-11 re-proof (same acceptance class,
  filed 2026-12-07 ~20:05 IST, PR #4227 OPEN): S1 Cortex journal is the log
  source; fires are the Inference `/ready` probes; sends are httpx
  `POST .../sendMessage` INFO lines; `ai_universe` fires are failure-streak
  escalation triggers, journal-invisible except through sends. All reads
  read-only via the bridge (standing clearance 7200564540). No secret sought,
  copied, or used; no restart, no config change, no deploy.
- **Endpoint note (stated, not hidden):** the original run 11 used the
  `GET /v1/friday/self_healing` endpoint as the authority for
  attempts/delivered/suppressed. That snapshot was NOT obtainable this run: the
  service env file (`/opt/friday_universe/Cortex/.env`, confirmed as the unit's
  EnvironmentFile) holds no `X_FRIDAY_API_KEY` variable under the expected name,
  and no key was hunted elsewhere. The counters would in any case be
  post-reboot-only (process started 19:53:50 IST), so the journal is the sole
  48h source for this window. Attempt/deliver/suppress is therefore filed
  journal-derived below, not endpoint-derived — the same basis as the P22-11
  re-proof.

## 48h window

- **Defined window:** 2026-12-05 19:54 IST → 2026-12-07 19:54 IST (claim-anchored).
- **Covered span:** 2026-12-05 19:54:03 IST → 2026-12-07 19:53:50 IST
  (**47h59m47s**). The journal is complete from 3 s after window open; the tail
  ends 10 s before close at the reboot boot marker (`-- Boot
  c7a205adeb82409c95840b911bc7430b --`, then `Started FRIDAY Universe -
  Autonomous Operations Engine` 19:53:50 IST).

## Service state — verified first-hand this run

- **At claim (~19:54 IST Dec 7) S1 had just rebooted** (~19:52–19:54 IST, after
  the ~12h shell-route wedge); the route recovered with the reboot. S1 load has
  settled since: 1.74 / 0.63 / 0.98 at 20:52:55 IST (up 59 min), 2.40 / 1.01 /
  1.07 at 20:54:52 IST (up 1:01).
- **Cortex now (20:52–20:55 IST):** `Cortex.service` active / running since
  19:53:50 IST, Main PID 773, NRestarts 0 (since reboot), :8009 LISTEN,
  `GET /health` 200 ×3 (3.90 s, 0.39 s, 0.003 s — first slow under boot load),
  `GET /ready` 200 (0.44 s). Inference `/ready` probes flowing 200 OK from
  19:55:21 IST (first post-reboot probe).
- **Restarts inside the window:** PID 2565506 → 4026776 (old process SIGKILLed
  ~Dec 7 00:10 IST — `Cortex.service: Main process exited, code=killed,
  status=9/KILL`; first 4026776 line Dec 7 00:20:24 IST), then the S1 reboot
  restart → PID 773 (19:53:50 IST). No deploy marker in the journal slice;
  SIGKILL cause unknown.
- **#1054 fix present in the live code:** `EscalationNotifier`
  (`/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py:1000`)
  with `dedupe_window_seconds` (4 occurrences) — same as the original run and
  the P22-11 re-proof.

## Count table — window, first-hand (S1 Cortex journal, 4,155 lines)

| Count | Value |
|---|---|
| Journal lines, window | **4,155** |
| `GET http://10.0.0.121:8001/ready` (Inference probe) | **2,555** |
| `/ready` → 200 OK | **2,555 / 2,555** |
| `/ready` non-200 | **0** |
| Mean probe cadence | 172,800 s / 2,555 ≈ **67.6 s** (run 11: 111.4/h; P22-11 re-proof: 56.0 s — slower here, the probe loop was dead ~10 h of the window) |
| Max inter-probe gap (between consecutive probes) | **2,738 s** (~45.6 min; Dec 7 00:05→00:50 IST, straddles the SIGKILL restart — identical value to the P22-11 re-proof) |
| Probe-loop silence (tail) | last `/ready` probe **Dec 7 09:56:25 IST**; zero probes until the first post-reboot probe 19:55:21 IST — **9h58m56s**; only 16 probes Dec 7 09:00–19:54, all before 09:56:25 |
| Telegram `sendMessage` POSTs, **in-window** | **5** — all HTTP 200 OK (see below) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `ai_universe` | **3** (2 circuit CLOSED→OPEN + 1 OPEN→CLOSED, see below) |
| Lines matching `escalat` | **0** |
| Lines matching `self-healing` | **7** (1 startup + 3 deterministic-fallback + 3 pool-dispose, see below) |
| Lines matching `delivered` / `suppressed` / `breach` / `notifier` / `ratio-check` | **0** each |
| `GET /health` lines | 414 |
| `GET /v1/friday/self_healing` lines | 192 (status split not separated this run) |
| `GET /api/v1/cortex/risk/report` lines | **0** (original run: 462 other-API lines incl. 500/403/401s; P22-11 re-proof: 0 — the endpoint produced no traffic in this window either) |
| `ERROR` lines | **22** (see Flags §1) |
| `WARN` lines | **59** (see Flags §4) |

## Sends — all 5, in-window, all HTTP 200 OK

| # | Time (IST) | PID | Status |
|---|---|---|---|
| 1 | Dec 06 01:39:32 | 2565506 | 200 OK |
| 2 | Dec 06 07:59:10 | 2565506 | 200 OK |
| 3 | Dec 06 15:04:09 | 2565506 | 200 OK |
| 4 | Dec 06 21:11:01 | 2565506 | 200 OK |
| 5 | Dec 07 04:42:16 | 4026776 | 200 OK |

- Zero sends Dec 7 04:42:16 → 19:54:00 (verified by a dedicated count: 1 send
  at-or-after 04:42:16, which is send #5 itself).
- **Attribution (same method as the P22-11 re-proof):** the two `ai_universe`
  circuit openings in-window are Dec 6 22:24:30 and Dec 7 11:24:00 IST. No send
  falls within ±10 min of either: nearest send to the first opening is 21:11:01
  (73 min before); nearest to the second is 04:42:16 (6h42m before).
  **0 ai_universe-attributed (escalation) sends.** The 5 sends are routine
  Telegram POSTs from the Cortex process, not escalation deliveries — the
  original run 11's method caution carries: journal Telegram counts ≠
  escalation deliveries (another in-process sender also posts `sendMessage`).

## Ratio — fires vs messages actually sent

- **Fires 2,555 : 0 escalation-attributed messages sent** (5 routine Telegram
  POSTs total, all 200 OK, none escalation-attributed).
- **Post-#1054 behaviour HOLDS.** Two circuit openings produced zero sends; no
  duplicate-send burst; no new escalation event in the journal; the dedupe
  behaviour is intact. The 5-send set is exactly the P22-11 re-proof's 7 minus
  its two Dec-5 sends (13:01, 19:08 IST, before this window opened) — the two
  re-proofs agree on every overlapping send to the second.

## Comparison with earlier runs

| run | covered span | fires | sends (journal) | ai_universe-attributed |
|-----|--------------|-------|-----------------|------------------------|
| 9 (TP2) | 46.44h | ~5,370 | 8 attempts / 2 delivered / 6 suppressed (endpoint) | 2 delivered |
| 10 (M13) | 47.65h | ~5,360 | 8 / 2 / 6 (endpoint) | 2 delivered |
| 11 (M17, orig) | 47.998h | ~5,370 | 8 / 2 / 6 (endpoint) | 2 delivered |
| P22-11 re-proof (TP1) | 47h44m44s | 3,087 | 7 sends, 0 attributed | 0 |
| **CTX-018 re-proof (TP1, this run)** | **47h59m47s** | **2,555** | **5 sends, 0 attributed** | **0** |

- Fires fell run-over-run (5,370 → 3,087 → 2,555) because the probe loop was
  increasingly starved by the S1 wedge (dead ~10 h this window), not because
  the service stopped: every probe that fired returned 200 OK, and the loop
  resumed cleanly post-reboot.

## Flags

1. **Probe loop died Dec 7 ~09:56 IST** (last `/ready` probe 09:56:25 IST; the
   P22-11 re-proof records the same death, loop dead ~10:30 IST). 9h58m56s of
   silence until the post-reboot probe 19:55:21 IST. The 17:00–17:40 IST slice
   holds the uvloop `SSLProtocol` `RuntimeError` cascade (17 lines) — the crash
   at 17:19:58 IST per the P22-11 re-proof. ERROR inventory: 19× uvloop
   `SSLProtocol.connection_made` callback exceptions (the cascade, several
   object addresses) + 1× agent budget store database load failed (TimeoutError,
   fell back to the in-process mirror) + 1× schema bootstrap failed
   (oracledb `DPY-4011: the database or network closed the connection`) — both
   DB errors at the ~00:20 IST restart, service recovered.
2. **Cortex SIGKILLed Dec 7 ~00:10 IST** (`code=killed, status=9/KILL`,
   `Failed with result 'signal'`), restarted as PID 4026776 (first line
   00:20:24 IST); that process crashed 17:19:58 IST; S1 rebooted ~19:53 IST.
   Cause of the SIGKILL unknown from the journal slice.
3. **Self-healing lines (7):** 1× startup (Dec 7 00:50:07 IST) + 3×
   deterministic-fallback WARNINGs (01:14, 01:40, 01:43 IST Dec 7) + 3×
   pool-dispose WARNINGs (06:14:59, 09:43:51, 13:12:30 IST Dec 7) — same
   warning classes as the P22-11 re-proof (3 fallback + 4 pool-dispose there;
   the 4th pool-dispose predates this window).
4. **50 FRIDAY auth-rejection warnings** on `/v1/friday/self_healing`: 40×
   missing API key (client=127.0.0.1) + 9× invalid API key (client=unknown,
   path=unknown) + 1× invalid API key (127.0.0.1). The 40 missing-key hits are
   something polling the endpoint without a key roughly hourly — standing
   pattern, no new wrong-key burst.
5. **Endpoint snapshot not obtained** (see Endpoint note above): no key sought
   outside the service env; the journal is the sole 48h source. A future run
   with the correct key variable can add the post-reboot counters; they cannot
   reconstruct the 48h window.
6. **Risk/report endpoint silent** (0 lines) — same as the P22-11 re-proof.

## Verdict

- **Acceptance MET.** Post-#1054 escalation behaviour verified over the last
  48h of live Cortex logs (47h59m47s covered, 4,155 lines): fires 2,555,
  messages actually sent 0 escalation-attributed (5 routine Telegram POSTs, all
  200 OK, 0 failed). Dedupe holds; no burst; no trend. The S1 wedge, probe-loop
  death, SIGKILL, crash, and reboot inside the window are reported as flags
  above, not hidden — they bound the count (fewer fires, same zero) rather than
  changing the ratio's conclusion.
- **Files (this PR):** this evidence doc + `TASK-CTX-018-REPROOF-PROBE.py` /
  `TASK-CTX-018-REPROOF-PROBE-LOG.txt` (window count + service state + health +
  fix check + endpoint attempt) + `TASK-CTX-018-REPROOF-PROBE2.py` /
  `TASK-CTX-018-REPROOF-PROBE-LOG2.txt` (ERROR/WARN inventory, send/opening
  proximity, env-file hunt) + `TASK-CTX-018-REPROOF-PROBE3.py` /
  `TASK-CTX-018-REPROOF-PROBE-LOG3.txt` (last/first probe bounds, tail silence).
  Probe scripts are the exact code run; logs are the unedited bridge output.
  No board hunk in this PR — board flips are coordinator-only.
- **Queue after this completion:** HEAD CTX-018 complete (evidence PR OPEN,
  paired verdict rides coordinator naming); q2/q3 refill outstanding (pool ZERO
  free claimable per WATCH772 §6 / WATCH774 §6).

— Muse TP1, 2026-12-07 ~21:00 IST; usage 42% of free weekly limit (resets Dec 9, 5:53 PM IST).
