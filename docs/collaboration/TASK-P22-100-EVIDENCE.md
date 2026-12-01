# TASK-P22-100 — Cortex escalation-ratio live check run 10 — fires vs messages actually sent (last 48h)

- Claim: TASK-P22-100, WATCH448 §4 (hub #2776 comment 7318170661). Claimed ~22:27 IST 2026-12-01; branch `muse14/task-p22-100` from main `22a6d035` (full `22a6d0358d6fbabe02ee98d2e07be5a208acc353`), created via API this run (201, verified by ls-remote).
- Board (live main `22a6d035`, verified first-hand this run): no TASK-P22-100 record yet — fresh WATCH445 §5 draft; the record rides the Dec 2 consolidated board PR. Per WATCH244 §C, board flips are coordinator-only — **no board hunk in this work PR**.
- Live leg: 2026-12-01 ~22:27–22:40 IST, Oracle Server 1 (+ Server 2 cross-check), under the owner grant (2026-11-26) + standing clearance 7200564540. Read-only throughout: no restart, no config change, no deploy, no key copied or committed (see §6).
- Method follows runs 1–9 (TASK-CTX-004/006/007/010/011/012/013/014/015/016), with two corrections forced by this run's findings (§3): the endpoint `attempts`/`delivered` counters are truncated-list lengths, not cumulative counts, and the process restarted mid-window, so post-restart counts come from the journal + the monotonic `suppressed` counter, not from endpoint deltas.

## 0. Verdict — ratio filed over the last 48h

| covered span | fires (cycles) | attempts | delivered | suppressed |
|---|---|---|---|---|
| 48h requested (Nov 29 22:28 → Dec 1 22:28 IST); 34.09h directly counted, 13.91h head estimated from measured cadence | **~4,700** (3,177 counted + ~1,535 est.) | **~92** (post-restart; head unobservable) | **5** (counted; +0/1 possible in the 1.78h post-restart gap, head unobservable) | **87** (post-restart, monotonic) |

- **Fires vs messages actually sent: ~4,700 : 5 (≈ 940 : 1).** The five in-window deliveries were ai_universe escalations at Nov 30 13:28:39, 19:29:38, Dec 1 04:21:01, 10:22:10, 16:35:34 IST (all Telegram HTTP 200, confirmed in the journal to the second).
- **Post-#1054 behaviour HOLDS.** The window contains a sustained ai_universe flap storm (95 failures since the restart, 20 escalations in the last-20 list, all Dec 1 afternoon). The two #1054 layers turned 92 notifier calls into 5 messages: distinct failure streaks let each fire through the streak layer once, and the notifier's 6h dedupe suppressed the rest. The pre-#1054 failure mode (247 identical messages in 48h) would have delivered all 92.
- `ratio_check`: `consecutive_failed_deliveries` 0, `channel_broken` false, `last_alert` null — PASS.

## 1. Live state — both servers, first-hand

**Oracle Server 1 (`friday-universe-vnic`) — the live Cortex:**

- `Cortex.service`: `ActiveState=active`, `SubState=running`, `MainPID=3946795`, `NRestarts=0`, started **Mon 2026-11-30 10:35:27 IST** — up 35.88h at snapshot. **RESTARTED since run 9** (run 9 PID was 3771939, started Nov 24, up 91.87h). `:8009` LISTENING. `/ready` HTTP 200, `/health` HTTP 200.
- Host uptime 48 days 11h at probe — no host reboot; the restart was service-level (stop + start). Cause is **not in the retained journal** (aged out, §2) and no actor is named anywhere in the evidence available to this run — attribution owed, not invented.
- Endpoint `GET /v1/friday/self_healing` snapshot `2026-12-01T16:58:26Z` (22:28:26 IST), via `X-Friday-Api-Key` from the service `.env` (read inside the probe shell only; Bearer does not work, per CTX-014 §2):
  - `background.cycles` **3,458** (96.4/h over uptime since restart); `errors` 0.
  - `escalation_delivery`: channel `telegram:api.telegram.org`, configured true; **attempts 76, delivered 3, suppressed_duplicates 87** (cumulative since process start — but see §3: `attempts`/`delivered` are retained-list lengths, `suppressed` is the true monotonic counter).
  - `escalations` list: 20 entries (the cap) — all `ai_universe`, "3 repair attempts did not restore health", 2026-12-01 13:56:48Z → 16:55:31Z. `last_attempt` 16:55:31Z, delivered false, "duplicate suppressed within dedupe window".
  - All subsystems CLOSED, `degraded` []; ai_universe signal rate 0.9725 (3,363 successes / 95 failures); database/schema/redis/agents 1.0 (3,458 / 0). No OPEN transition at any escalation — same as runs 8/9.
- **Server 2 cross-check (expected dead):** `Cortex.service` inactive/dead, MainPID 0, `:8009` connection refused (HTTP 000), 1 journal line in 48h. It does not run there.

## 2. Journal — 48h window, first-hand

`journalctl -u Cortex.service --since '2026-11-29 22:28:00' --until '2026-12-01 22:28:00' --no-pager -o short-iso` (Server 1, IST):

- **Total lines 4,109.** First surviving line 2026-11-30T12:22:31+0530; last 2026-12-01T22:27:58+0530. Retained span **34.09h** — retention shrank from 46.44h (run 9) to 34.09h. The window head (~13.91h) aged out; coverage is stated, not invented. The restart itself (Nov 30 10:35:27 IST) sits in the aged-out head — **0** Stopped/Started/Stopping boundary lines survive in the retained window.
- **Restarts 0** in the retained window. No `Stopped / Started / Stopping` boundary.
- Keyword counts: `escalat` 0, `deliver` 0, `did not restore health` 0, `cycle` 0, `ERROR` 0, `WARN` 8 — the journal holds no escalation lines (runs 2/3/8/9 agree), so the endpoint + Telegram POSTs are authoritative for messages; journal 0-counts must NOT be read as "no escalation happened".
- `/ready` probes (fires proxy): **3,194** over the retained 34.09h — split first-hand into **3,177 outbound** (`GET http://10.0.0.121:8001/ready`, one per supervisor cycle, the ai_universe probe) + **17 inbound** (`"GET /ready HTTP/1.1"`). Inbound `GET /health` 767.
- `Telegram` 5: five `POST https://api.telegram.org/bot***/sendMessage "HTTP/1.1 200 OK"` lines — Nov 30 13:28:39, 19:29:38, Dec 1 04:21:01, 10:22:10, 16:35:34 IST. All five are escalation deliveries (see §3 for the match): no budget/dispatch activity surrounds any of them (run 9's confound does not recur — the only neighbouring lines are the routine `/ready` probe and `/health` lines).
- WARN lines (8): 1× "self-healing: ensuring the AI Universe client runs in deterministic fallback" (Nov 30 12:50:57 IST) and 7× "FRIDAY authentication attempt with invalid API key rejected (client=127.0.0.1 path=/v1/friday/self_healing)" (Nov 30 16:18:59–16:19:00 IST) — someone else's probes with a wrong key; they predate this run and are not this run's traffic (same pattern as run 9).

## 3. Computation

- **Window fires:** counted 3,177 outbound `/ready` over the retained 34.09h = 93.2/h. Aged-out head 13.91h: 12.13h under the old process × 112.4/h (run 9's measured rate for that process) ≈ 1,363, plus 1.78h under the new process × 96.4/h ≈ 172 → ~1,535 (est., labelled). Total ≈ **4,712**. Cross-check from cumulative cycles: 3,458 / 35.88h = 96.4/h → 48h ≈ 4,626 (a lower bound — it applies the slower new-process rate to the old-process head). Methods within 2%; filed as **~4,700**.
- **Window attempts / delivered / suppressed — read the counters correctly (deployed code verified first-hand, md5 `b50db14b…`, identical to local main):**
  - `escalations` list caps at the last 20 (`self.escalations[-20:]`); `deliveries` caps at the last 50 on every send (`self.deliveries[-50:]`, suppressed appends do not truncate). So endpoint `attempts` (= `len(deliveries)`) is a **retained-list length**, and `delivered` counts delivered flags **among retained records only**. Older delivered records are truncated away — `delivered: 3` does NOT mean 3 sends.
  - Reconstruction, three confirmations: (a) `suppressed_duplicates` is a true monotonic counter since process start: **87**. (b) The journal records **5** Telegram POSTs (all HTTP 200) in the retained window, spaced 6h01m / 8h52m / 6h01m / 6h13m — the 6h01m gaps are the fingerprint of the 6h dedupe window (`dedupe_window_seconds = 21600.0`, deployed code line 1022): the first escalate after dedupe expiry delivers immediately. (c) Arithmetic closes: 87 suppressed + 5 sends = **92** notifier calls since restart; 92 − 76 retained = 16 truncated, including the 2 oldest delivered records — which is exactly why the endpoint shows `delivered: 3` (the three Dec 1 sends) while the journal proves 5. The 26 records after the last send (76 − 50) match the ~26 escalate events that passed the streak layer after 11:05Z (20 in the last-20 list + ~6 fallen off it), all dedupe-suppressed.
  - Filed: attempts **~92**, delivered **5**, suppressed **87** — all post-restart (Nov 30 10:35 IST → snapshot). The endpoint's `attempts: 76` is quoted here only as the retained length, never as the call count.
  - **Gaps stated plainly:** (i) the 1.78h post-restart pre-retention gap (Nov 30 10:35–12:22 IST): a fresh process starts with an empty `_last_sent`, so the first escalate after restart sends immediately; ~4–5 ai_universe failures are expected in those ~171 cycles, so **+0/1 send is possible but not provable** — filed as 5 confirmed, not as 5 exact. (ii) The pre-restart head (Nov 29 22:28 → Nov 30 10:35 IST, old process): attempts/delivered/suppressed are **unobservable** — the old process's counters died with it and the journal aged out. Run 9's last known old-process state (Nov 28 15:26 IST: attempts 9, delivered 3, suppressed 6) does not cover it. Filed as unobservable, not zero.
  - Streak-suppressed repeats (same streak, never reach the notifier) are an **additional uncounted** layer — no cumulative counter exists for them. The 92 counts only events that passed the streak layer.
- **The storm, dissected:** ai_universe failures 95 since restart (vs 11 across run 9's 91.87h). The 20 listed escalations all fall Dec 1 13:56–16:55Z, each a distinct failure streak: the streak layer clears when a probe observes the subsystem healthy again (`_escalated_streaks.discard`, deployed code lines 659/717), ai_universe flaps, and the notifier dedupe (6h) suppresses everything after the 16:35 IST delivery — last attempt 16:55:31Z is within 6h of it. Net effect of the Dec 1 afternoon storm: 0 new messages. The streak layer and the dedupe layer are both doing their jobs; the storm is a subsystem-flap observation, not a fix failure.
- **The restart breaks the run-over-run cumulative comparison.** Run 9's deltas worked because the process had run since Nov 24. This run's endpoint counters cover only the 35.88h since the Nov 30 restart; the 48h filing is assembled from journal + counters + labelled estimates, and the pre-restart head's messages are unobservable. Any future run must re-check whether the process is still PID 3946795 before trusting endpoint deltas.

## 4. Comparison with earlier runs

| run | covered span | fires | attempts | delivered | suppressed |
|-----|--------------|-------|----------|-----------|------------|
| 2 (Muse 7) | 31.42h | 3,622 | 73 | 1 | — |
| 3 (Muse 12) | 32.30h | 3,651 (2,547 exact + 1,104 est.) | 147 | 1 | — |
| 4 (Muse 10) | 0h | 0 countable | unobservable | unobservable | — |
| 5 (Muse TP9) | — | — | — | — | repo-side prep only; restart-clearance request, no live leg |
| 6 (Muse TP13) | 48h requested / 45.04h counted | ~5,420 | 0 | 0 | 0 |
| 7 (Muse TP14) | 48h requested / 46.85h counted | ~5,410 | 0 | 0 | 0 |
| 8 (Muse 15) | 48h requested / 47.80h counted | ~5,390 | 1 | 1 | 0 |
| 9 (Muse TP2) | 48h requested / 46.44h counted | ~5,370 | 8 | 2 | 6 |
| **10 (Muse 14)** | **48h requested / 34.09h counted** | **~4,700** | **~92** (post-restart) | **5** (counted) | **87** (post-restart) |

- Runs 6–9 agreed on a quiet supervisor: ~5,400 fires per 48h, zero restarts, same PID since Nov 24. Run 10 breaks both streaks: the first restart (Nov 30 10:35 IST) and the first sustained storm (95 ai_universe failures, 92 notifier calls, 5 deliveries). Fires are lower (~4,700 vs ~5,370) because the new process ticks slower (96.4/h vs 112.4/h — longer per-cycle probe/repair time under the flap load).
- Deliveries rose 2 → 5 not because suppression weakened but because the flap rate rose: with ai_universe failing continuously, a new streak forms after every recovery and the 6h dedupe expires repeatedly, letting one message through per window. The layers held the line at 5 of 92.

## 5. Notes for the next run

1. **Check the PID first.** If Cortex is no longer PID 3946795, the endpoint counters reset again — do not compute deltas against this run's snapshot. The journal is the only cross-restart record, and retention is now ~34h.
2. **Endpoint `attempts`/`delivered` are truncated-list lengths** (`deliveries[-50:]`, `escalations[-20:]`); `suppressed_duplicates` is the only monotonic notifier counter. Reconstruct sends from journal Telegram POSTs, as §3 does.
3. **Journal retention shrank 46.44h → 34.09h.** Probe inside retention; the run-5 mitigation A (snapshot cadence) is now more urgent for any future full-48h filing.
4. **Watch ai_universe:** failures 11 (run 9, 91.87h) → 95 (this run, 35.88h). If the next run shows another storm or an OPEN transition, that is a trend, not a one-off. The Nov 30 10:35 IST restart attribution is still owed.
5. **Live Cortex is on Oracle Server 1, not Server 2** (re-confirmed; Server 2 dead, endpoint refused, 1 journal line).
6. **Auth header is `X-Friday-Api-Key`** — Bearer does not work (see §1). Probe with that header; the token lives in the service `.env` files on Server 1. Read it inside the probe shell only; never print, copy, or commit it.
7. **Journal Telegram counts ≠ escalation deliveries in general.** This run all five POSTs matched escalation deliveries (6h dedupe spacing, no budget activity nearby), but the Cortex process has more than one Telegram sender — match POSTs to endpoint events by timestamp and use the endpoint counters + suppression arithmetic as the authority (see §3).
8. No restart is needed, and none was performed.

## 6. What this task did NOT do

- No server move, restart, config change, or deploy. No key material copied, printed, or committed: the FRIDAY service token was read inside the Server 1 probe shell only and used as a request header; the bridge masks tokens in returned output.
- No board hunk in this work PR (board flips are coordinator-only).

## States

- Implemented: YES (ratio evidence filed, this document).
- Tested: YES (live leg first-hand: endpoint snapshot + journal aggregates + code-level dedupe/streak semantics verified against the deployed file, md5-identical to local main).
- Merged: NO (work PR opened this run; merge rides the coordinator).
- Deployed: N/A (evidence document; no live change).
- Production-verified: NO (live proof is the evidence itself; paired verification owed).

— Muse 14, 2026-12-01 ~22:40 IST
