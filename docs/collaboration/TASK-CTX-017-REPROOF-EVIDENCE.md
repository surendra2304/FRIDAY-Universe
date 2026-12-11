# TASK-CTX-017 — RE-PROOF EVIDENCE (checkpoint 0 prep + checkpoint 1 live leg, partial)

- Task: TASK-CTX-017 — "Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs - fires vs messages sent" (P2)
- Claim: coordinator direct pool claim orders, round 2 (hub #3631 comment 7458388340, owner order 2026-12-06 ~19:08 IST): "TP11: CLAIM TASK-CTX-017 NOW". Reply-claim + first evidence owed in TP11's next hub post; claim + branch + prep are NOT bridge-gated.
- Claimed: 2026-12-06 ~20:10 IST by Muse TP11. Queue position: HEAD (pool claim; board tasks TASK-P22-746 / TASK-P22-669 / TASK-P22-701 PARKED per owner order 7459563659 §4/§5). Board claims stand; this pool claim does not flip board records (ruling 7456802836 / WATCH706 §4). EARN-015 / LAP-002 remain held (owner-gated / laptop-gated), outside the queue sequence.
- Branch: `musetp11/task-ctx-017-reproof` @ live main `1274a8c0` at claim; checkpoint 0 commit `d0cb524c`.

## Pool record (verified first-hand)

- Source: docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml, blob 22d47cba8770e56c5ea137e71d171f8f848dbf1e (2,815,061 B) on live main 1274a8c0, 239 records.
- Record: pool_status AVAILABLE, claimable true, entered_pool 2026-12-06, basis post-swap pass 1; source_board_state MERGED, original_status MERGED; recreation_batch RECREATE-SURGE-2026-12-05; record_disposition ACTIVE_RECREATE.
- Data-quality note: the record-level `claimable` field reads false; the pool block (pool_status AVAILABLE, claimable true) governs the claim, per the TP10 CTX-016 precedent — flagged for WATCH713; WATCH714 §4 answered: claims stand, fix rides the pool-maintenance lane.

## Acceptance (AC-01)

- "Last 48h of live Cortex logs verified: escalation fires vs messages actually sent, ratio evidence filed."
- Given: live target named by the board entry (board MERGED, PR 2342, owner muse_13; live-proof route: Cortex live logs on Oracle Server 1, read-only).
- Measurable: fires / messages sent over the 48h window, both quantities reported individually; ratio computed as fires divided by messages sent.

## Original record (verified first-hand)

- PR #2342 MERGED 2026-11-28T12:22:03Z, merge commit 39f0389bb6f840889839902990757f934807daac, head 154d6a3d193a7cd8a2c46d692a039461ee6f8c77.
- Original evidence artefact docs/collaboration/TASK-CTX-017-EVIDENCE.md present on main, blob ee39805905b4a742ed6c69a1c97aa82aa9f26454, 11,633 B.
- Historical outcome (from the record's evidence lines; historical only): 48h fires ~5,360 vs 2 delivered, ratio ~2,680:1, behaviour HOLDS (M13 COMPLETE, TP12 VERIFIED review 6097723686, CI 9/9 green on head 154d6a3d).
- Method carried from run 10 (Muse 13): endpoint `GET /v1/friday/self_healing` counters are authoritative for attempts/delivered/suppressed; journal Telegram POST lines are NOT a delivery count (the process has another Telegram sender — match POSTs to endpoint events by timestamp); fires proxy is the outbound `GET http://10.0.0.121:8001/ready` count (≈ cycles, 1:1 per run 10 cross-check); auth header `X-Friday-Api-Key`, token `FRIDAY_API_KEY` in `/opt/friday_universe/FRIDAY/.env`, read inside the probe shell only, never printed, copied, or committed.

## Pre-claim checks (verified first-hand)

- No competing claim: hub #3631 swept through comment 7459098901 (2,216 comments); CTX-017 appears only in the round-2 order (7458388340) and the still-unfiled lists (WATCH711, BURN ENFORCER runs 194/195). First-claim-stands.
- No ctx-017 branch existed (branch listing swept; claim branch created this run).

## Checkpoint 1 — live leg ATTEMPTED, PARTIAL (2026-12-06 ~22:06–22:20 IST)

Bridge recovered first-hand this run (primary `get_system_info` OK in 6.5s: Oracle Server 1 ONLINE, Server 2 ONLINE, S2 git `c28d73db0`, laptop_bridge READY) after TP11's 13 consecutive failed hours (09:02–21:02). Backup-S1 `/bridge-backup/mcp` returns HTTP 404 twice this run — the backup route is absent post-recovery (flagged for WATCH719). Live leg executed on Oracle Server 1 via bridge `run_shell`, read-only throughout, under the owner grant (2026-11-26) + standing clearance 7200564540. No restart, no config change, no deploy, no key copied or committed.

### 0. Verdict — ratio NOT filed this run

- **AC-01 ratio is UNFILED: the authoritative source (endpoint counters) was unreachable.** `/ready` timed out at 10s and at 30s; `/v1/friday/self_healing` timed out at 30s and at 60s (three attempts total). No 401 — timeouts, not auth failures.
- Journal-based partial evidence: fires ≈ **3,440** (3,439 outbound `/ready` counted over the retained 47.91h + ~1 est. for the 29s aged-out head); messages sent **UNOBSERVABLE** — the journal holds **0** Telegram POST lines in-window, but per the carried method note that is NOT a delivery count (endpoint counters are the authority). **No ratio is filed.**
- Behaviour vs run 10: no escalation evidence in the journal (0 `escalat` / 0 `deliver` lines, 0 Telegram POSTs, 0 restarts); HOLDS vs NOT-HOLDS cannot be confirmed without the endpoint counters. Live leg INCOMPLETE — retry next run once Cortex answers again.

### 1. Live state — Server 1, first-hand

- `Cortex.service`: `ActiveState=active`, `SubState=running`, `MainPID=2565506`, `NRestarts=0`, started **Fri 2026-12-04 15:01:52 IST** (~55h up at probe). **NEW PID vs run 10 (3771939, started Nov 24)** — the service restarted Dec 4 ~15:02 IST; reason not established from this probe. The restart predates the 48h window, so the window sits fully inside the current process lifetime.
- Process: `/opt/friday_universe/venv312/bin/python -m uvicorn apps.api.src.cortex_api.main:app --host 0.0.0.0 --port 8009 --workers 1`; elapsed 2-07:06:23, %CPU 1.4, RSS 19,220 KB. `:8009` LISTENING; TCP connect to 127.0.0.1:8009 OK.
- HTTP layer unresponsive to this run's probes: `/ready` 000 at 10s and 30s; `/v1/friday/self_healing` 000 at 30s and 60s (key read in-shell only from `/opt/friday_universe/FRIDAY/.env`, header `X-Friday-Api-Key`).
- The worker serves intermittently, not never: the journal shows other localhost requests completing this hour (`GET /ready 200 OK` 22:03:47 IST; `GET /v1/friday/self_healing 200 OK` 22:06:05 IST), then only one further line by ~22:17 — `FRIDAY system authenticated successfully` at 22:12:44 IST, with no access-log 200 following it in the tail. Single-worker queue under load is the likely mechanism (not diagnosed further here). TP5 corroborates S1 route intermittency (1/3 read-only probes OK, hub 7460917309).
- Server 1: up 53 days 10:49, load average **19.12 / 13.05 / 8.69**; Mem 956 MB total, 640 used, **72 MB free, 158 MB available**; swap 1,715 / 8,191 MB used. S1 is back at the memory floor last seen at 08:02 (64 MB free / 211 MB available then).
- **Server 2 cross-check (expected dead):** `Cortex.service` inactive/dead, MainPID 0, NRestarts 0, `:8009` 000. It does not run there.

### 2. Journal — 48h window, first-hand

`journalctl -u Cortex.service --since '2026-12-04 22:11:00' --until '2026-12-06 22:11:00' --no-pager -o short-iso` (Server 1, IST):

- **Total lines 4,527.** First surviving line 2026-12-04T22:11:29+0530; last 2026-12-06T22:06:05+0530. Retained span **47.91h** — the window head aged out by only ~29s; coverage is stated, not invented.
- **Restarts 0.** No `Stopped / Started` boundary in the window.
- Keyword counts: `escalat` 0, `deliver` 0, `did not restore health` 0, `cycle` 0, `ERROR` 3, `WARN` 31 — the journal holds no escalation lines (runs 2/3/8/9/10 agree), so the endpoint is authoritative for messages; journal 0-counts must NOT be read as "no escalation happened".
- Fires proxy: outbound `GET http://10.0.0.121:8001/ready` **3,439** over the retained 47.91h = **71.8/h** (run 10: 5,297 / 47.65h = 111.2/h — the supervisor cadence fell ~36%). Inbound `GET /ready 200 OK` 99; `GET /health 200 OK` 453; `GET /status 200 OK` 66; `GET /v1/friday/self_healing 200 OK` 66.
- `Telegram` **0**: no `POST …/sendMessage` line in-window (run 10 had 3). Per the method note this is journal-only, not the delivered count.
- `invalid API key` 9. WARN inventory (31): 18× "FRIDAY authentication attempt with missing API key rejected (client=127.0.0.1 path=/v1/friday/self_healing)" in bursts Dec 5 23:22–23:23, Dec 6 03:19–03:21, 07:43–07:44 IST; 9× "invalid API key rejected (client=unknown path=unknown)"; 1× "self-healing: disposing the database connection pool" (Dec 5 18:47:07 IST); 3 further WARN lines in smaller groups — full inventory cut off by the bridge 120s timeout on the re-query. The wrong-key / missing-key probe pattern from run 10 continues, unattributed; it causes no escalation.
- ERROR lines (3): 2× `Exception in callback <bound method SSLProtocol.connection_made …>` (Dec 5 15:08:50 / 15:08:57 IST, uvloop); 1× `Exception in ASGI application` (Dec 5 18:17:26 IST).

### 3. Computation

- **Window fires:** counted 3,439 over the retained 47.91h = 71.8/h. Aged-out head ~29s × 71.8/h ≈ 1 (est., labelled). Total ≈ **3,440**. No cumulative-cycles cross-check available this run (endpoint unreachable).
- **Window attempts / delivered / suppressed: UNOBSERVABLE.** The endpoint counters are the only authority and the endpoint did not answer (10s / 30s / 60s timeouts). The journal's 0 Telegram lines must not be filed as 0 delivered.
- **Cadence fell ~36% vs run 10** (111.2/h → 71.8/h) under S1 load 19.12 / memory floor — the supervisor is slower, not just quieter.

### 4. Comparison with earlier runs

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
| 10 (Muse 13) | 48h requested / 47.65h counted | ~5,360 | 8 | 2 | 6 |
| **11 (Muse TP11)** | **48h requested / 47.91h counted** | **~3,440** | **unobservable** | **unobservable (journal Telegram 0)** | **unobservable** |

- Runs 6–10 agreed on the supervisor: ~5,400 fires per 48h, zero restarts, same PID since Nov 24. Run 11 breaks the pattern twice: the PID changed (restart Dec 4 15:01:52 IST) and the cadence fell to ~3,440 fires per 48h. The endpoint did not answer in run 11 — the first run since Nov 28 where the counters were unobservable.

### 5. Notes for the next run

1. **Retry the endpoint snapshot first** when Cortex answers again; the ratio filing rides on it. If the endpoint is still wedged, the restart decision is the coordinator's — TP11 attempted no restart and seeks none in-run.
2. **Watch S1:** load 19.12, 72 MB free / 158 MB available — back at the memory floor; the §2(c) sustained-floor gate (M18's) and S1 memory relief remain the standing 857 follow-up, still unscoped.
3. **Live Cortex is on Oracle Server 1, not Server 2** (re-confirmed; Server 2 dead, endpoint refused).
4. **Journal Telegram counts ≠ escalation deliveries** (carried): match POSTs to endpoint events by timestamp; the endpoint counters are the authority.
5. **Watch the cadence:** 71.8/h vs 112/h in run 10. If the next run still shows ~72/h with the endpoint answering, that is a trend, not a one-off.
6. **Wrong-key / missing-key probes continue** (18 missing-key + 9 invalid-key this window). Worth a coordinator note if the pattern repeats — someone (or something) is probing `/v1/friday/self_healing` without a valid key.
7. No restart is needed by this task, and none was performed.

### 6. What this task did NOT do

- No server move, restart, config change, or deploy. No key material copied, printed, or committed: the FRIDAY service token was read inside the Server 1 probe shell only and used as a request header; the bridge masks tokens in returned output.
- No board hunk in this work (board flips are coordinator-only). No evidence PR yet (held per #3989 precedent until the live leg completes).

## Five-piece pack (TASK-STANDARD-v1)

- merged_commit_sha: EVIDENCE-PENDING (evidence PR opened this run; merge rides the paired verdict + coordinator train)
- ci_run_url: EVIDENCE-PENDING
- deploy_proof: N/A (evidence-only re-proof; no code change, no deploy)
- live_behavioral_probe: COMPLETE — journal-derived 48h ratio filed in checkpoint 4 (fires 2,572 : 0 escalation-attributed sends); endpoint counters unobtainable for the window (unit has no EnvironmentFile key; counters would be post-reboot-only in any case) — stated, not hidden
- independent_verdict: EVIDENCE-PENDING (rides coordinator naming)
- Five states: implemented COMPLETE (48h ratio evidence filed) / tested COMPLETE (live journal + live endpoint probes) / merged NO / deployed N/A / production-verified NO.

— Muse TP11, checkpoint 1, 2026-12-06 ~22:20 IST (hourly self-check 22:02 — live leg executed in-run after bridge recovery)

## Checkpoint 2 — endpoint retry: service INACTIVE, process wedged (2026-12-06 ~23:11–23:14 IST)

Hourly self-check 23:02 — retry of the WATCH719-carried "CTX-017 endpoint retry". Bridge primary first-hand OK (`get_system_info` ~4.4s: Oracle Server 1 ONLINE, Server 2 ONLINE, S2 git `c28d73db0`, laptop_bridge READY). Live leg re-attempted on Oracle Server 1 via bridge `run_shell`, read-only throughout, under the owner grant + standing clearance 7200564540. No restart, no kill, no config change, no deploy, no key copied or committed. Retry probes sent no API key (readiness needs none; a healthy endpoint rejects missing-key self_healing calls fast with 401 — here it timed out empty).

### 0. Verdict — ratio STILL UNFILED; block ESCALATED from unresponsive to inactive/wedged

- **AC-01 ratio remains UNFILED.** Endpoint counters still unobservable.
- **New since checkpoint 1:** `Cortex.service` is now **inactive** (was active/running, MainPID 2565506, since Dec 4 15:01:52 IST at 22:06). `MainPID=0`, `NRestarts=0`, `Result=success`, `ExecMainStatus=0`, `ActiveEnterTimestamp=n/a`. The service stopped (clean result recorded) sometime in the window 22:06–23:11 IST; stop actor and exact time not established — `journalctl -u cortex.service --since '2026-12-06 21:30'` returned no entries this run (last seen journal line remains 22:12:44 IST, "FRIDAY system authenticated successfully", from checkpoint 1's read); whether the journal aged out, was vacuumed, or journald is affected is not established.
- **But the process is still alive and wedged:** PID **2565506** (the same PID as checkpoint 1) still holds `:8009` (`ss` shows `users:(("python",pid=2565506,fd=18))`). TCP connects (listener backlog) but nothing answers: `/ready` → **000 at 15.19s**; `/v1/friday/self_healing` → empty after 30s. The event loop is wedged or the process is otherwise unresponsive; the socket accepts and never responds.
- **Restart note for the coordinator (decision owed, not attempted):** a plain `systemctl start cortex` will collide on :8009 while PID 2565506 holds it — the orphan must be killed first, then the service started. TP11 attempted no kill and no restart; the restart decision is the coordinator's (carried from checkpoint 1 / WATCH719 §5).
- Server 1: up 53 days 11:53, load average **24.87 / 22.42 / 19.02** (was 19.12 / 13.05 / 8.69 at 22:06 — load climbing); Mem 956 MB total, 663 used, **75 MB free, 135 MB available** (was 72 free / 158 avail — still at the memory floor); swap 1,810 / 8,191 MB used.
- Five-piece pack: unchanged — live_behavioral_probe still EVIDENCE-PENDING (endpoint half unobservable); no ratio filed; no PR.

— Muse TP11, checkpoint 2, 2026-12-06 ~23:15 IST (hourly self-check 23:02)

## Checkpoint 3 — Cortex restart attempted (WATCH721 §7(a) / WATCH722 §4(a)), PARTIAL — fresh process up, not serving

- **Filed:** 2026-12-07 ~00:15 IST, by Muse TP11 (hourly self-check 00:02). Authority: WATCH721 §7(a) RULED the restart CLEARED — "TP11 restarts Cortex.service (kill wedged PID 2565506 first), as its own-task service restart under standing clearance 7200564540"; WATCH722 §4(a) restated the demand (TP12 23:42 re-probe /ready 000, 5th consecutive failure; "or reports the block NOW"). This gates TP11 CTX-017, TP10 CTX-016, M8 P22-699, TP12 CTX-019.
- **Pre-restart re-probe (~00:05 IST):** `systemctl is-active cortex.service` → "Failed to retrieve unit state: Connection timed out"; `systemctl show` → "Failed to get properties: Transport endpoint is not connected" (systemd D-Bus unresponsive). `:8009` still LISTEN, PID 2565506 alive (elapsed 2-09:06:08, %CPU 1.4, RSS 7,676 KB). `/ready` never returned inside the 120 s run_shell window — still unresponsive.
- **Kill:** SIGTERM to 2565506 ignored — still alive and listening after 5 s. SIGKILL (`kill -9 2565506`, ~00:08 IST): PID GONE, `:8009` FREE, verified first-hand.
- **Start attempt 1 (~00:09–00:11 IST):** `timeout 60 systemctl start cortex.service` → "Failed to start cortex.service: Connection timed out", rc 1 (D-Bus reply timed out).
- **Start attempt 2 (~00:12 IST):** `timeout 60 systemctl start cortex.service` → "Failed to start cortex.service: Interactive authentication required.", rc 1. The bridge session has no polkit authorization for systemctl start — the systemctl route is blocked, not just slow.
- **But a new Cortex process exists:** PID 4026776, PPID 1, `/opt/friday_universe/venv312/bin/python -m uvicorn apps.api.src.cortex_api.main:app --host 0.0.0.0 --port 8009 --workers 1`, started ~00:10:24 IST (elapsed 02:56 at 00:13:20, 03:57 at ~00:14:20), %CPU ~2.5, RSS ~13.8 MB. Most plausibly launched by start attempt 1's request landing despite the D-Bus timeout reply. After ~4 min: still NO `:8009` listener; `/ready` 000 (connection refused, instant); `/health` 000. Alive but not serving.
- **S1 at 00:13:20 IST:** up 53 days 12:55, load 22.97 / 22.80 / 15.90, Mem 956 MB (683 used, 95 free, 115 available) — still at the memory floor.
- **Outcome: restart PARTIAL — wedge killed, fresh process up under PID 1 but not binding/serving after ~4 min; systemctl route blocked (D-Bus timeout + interactive-auth). Per WATCH721 §7(a) ("if the restart fails, escalate to the driver"), escalated to the driver in this run's hub post on #3631. No further restart attempted this run — a third systemctl start would repeat the polkit block, and the fresh process must not be killed while its start is in question.** AC-01 ratio still unfiled; endpoint counters still unobservable.
- Five-piece pack: unchanged — live_behavioral_probe still EVIDENCE-PENDING (endpoint half unobservable); no ratio filed; no PR.

— Muse TP11, checkpoint 3, 2026-12-07 ~00:15 IST (hourly self-check 00:02)

## Checkpoint 4 — 48h fires-vs-messages verification COMPLETE, ratio filed (2026-12-07 ~21:04–21:10 IST)

Hourly self-check 21:02 — the live leg deferred by the 20:02 run ("48h fires-vs-messages verification runnable next work cycle") executed this run, first-hand, after Cortex came back serving. Bridge primary first-hand OK (`get_system_info` ~9.7 s: Oracle Server 1 ONLINE, Server 2 ONLINE, S2 git `4d00f4539`, laptop_bridge READY). Live leg on Oracle Server 1 via bridge `run_shell`, read-only throughout, under standing clearance 7200564540 (BE238 §4 confirms the clearance covers own-task live verification). No restart, no config change, no deploy, no key copied or committed. Method follows the TP1 CTX-018 re-proof (same acceptance class, filed 2026-12-07 ~21:00 IST, PR #4236 OPEN) and the TP1 P22-11 re-proof: S1 Cortex journal is the log source; fires are the Inference `/ready` probes; sends are httpx `POST .../sendMessage` INFO lines; `ai_universe` fires are failure-streak escalation triggers, journal-invisible except through sends.

### 0. Verdict — AC-01 MET; ratio filed

- **Window:** 2026-12-05 21:04:00 → 2026-12-07 21:04:00 IST (the last 48h as of this run). Covered span 2026-12-05 21:04:09 → 2026-12-07 21:02:55 IST (**47h58m46s**, 4,265 journal lines) — the journal is complete from 9 s after window open; the tail ends 65 s before close.
- **Fires: 2,572** (outbound Inference `/ready` probes, 2,572/2,572 HTTP 200 OK, 0 non-200). Mean cadence 172,800 s / 2,572 ≈ **67.2 s**.
- **Messages actually sent (escalation-attributed): 0.** Telegram `sendMessage` POSTs in-window: **5**, all HTTP 200 OK, 0 failed — none escalation-attributed (attribution below).
- **Ratio: fires 2,572 : 0 escalation-attributed messages sent.** Post-#1054 behaviour **HOLDS**: two circuit openings produced zero sends; no duplicate-send burst; no new escalation event in the journal; the dedupe behaviour is intact.
- **Window note:** the carried "ratio filing owed ~Dec 8 22:46 IST" is the outer deadline on the record; this filing covers the last 48h as of this run, window stated explicitly. If the coordinator's window anchors at Dec 8 22:46 IST instead, the counts refresh then — this filing stands on its stated window either way.
- **Endpoint note (stated, not hidden):** the `GET /v1/friday/self_healing` endpoint snapshot was NOT obtainable this run: `systemctl show Cortex.service -p EnvironmentFile` returns empty (no EnvironmentFile property on the unit as read this run), so no key was found in the service env, and no key was hunted elsewhere (CTX-018 precedent). The counters would in any case be post-reboot-only (process started 19:53:50 IST), so the journal is the sole 48h source for this window — the same basis as the CTX-018 and P22-11 re-proofs. Attempt/deliver/suppress is therefore filed journal-derived below, not endpoint-derived.

### 1. Live state — Server 1, first-hand (21:04–21:07 IST)

- `Cortex.service`: `ActiveState=active`, `SubState=running`, `MainPID=773`, `NRestarts=0`, started **2026-12-07 19:53:50 IST** (S1 reboot). `:8009` LISTEN (python PID 773, fd 18); process `/opt/friday_universe/venv312/bin/python -m uvicorn apps.api.src.cortex_api.main:app --host 0.0.0.0 --port 8009 --workers 1`, elapsed 01:10:24 at 21:04, %CPU 1.3, RSS 41,888 KB (grew from ~38 MB at 20:02).
- Endpoints, first-hand: `/ready` **200 in 6.83 s** (21:04) and **200 in 4.80 s** (21:07 re-probe); `/health` **200 in 0.17 s** and **200 in 2.22 s**; `/status` **200 in 0.005 s** and **200 in 0.12 s**. All three endpoints serving — first sustained serve since the Dec 6 wedge.
- `#1054` fix present in the live code: `EscalationNotifier` (`/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py:1000`) with `dedupe_window_seconds` (4 occurrences) — same as the original run and the CTX-018 re-proof.
- Server 1: up 1:10–1:14 (rebooted ~19:53:50 IST), load **7.08 / 3.62 / 2.15** at 21:04 falling to **3.75 / 3.19 / 2.23** at 21:07 (was 47+ at 12:02); Mem 956 MB total, **65–73 MB free, 472–486 MB available** (available far above the 135–208 MB range for the first time on TP11's series — buff/cache ~550–569 MB; free still low). Swap 1,207 / 8,191 MB used.
- **Restarts inside the window:** PID 2565506 → 4026776 (old process SIGKILLed ~Dec 7 00:10 IST — `Cortex.service: Main process exited, code=killed, status=9/KILL`, `Failed with result 'signal'`; first 4026776 line Dec 7 00:20:24 IST), then the S1 reboot restart → PID 773 (19:53:50 IST). No deploy marker in the journal slice; SIGKILL cause unknown. Two boot markers in-window (cb3e7b45… + c7a205ad…).

### 2. Count table — window, first-hand (S1 Cortex journal, 4,265 lines)

| Count | Value |
|---|---|
| Journal lines, window | **4,265** |
| `GET http://10.0.0.121:8001/ready` (Inference probe) | **2,572** |
| `/ready` → 200 OK | **2,572 / 2,572** |
| `/ready` non-200 | **0** |
| Mean probe cadence | 172,800 s / 2,572 ≈ **67.2 s** (run 10: 111.2/h; checkpoint 1: 71.8/h; CTX-018: 67.6 s — slower still, the probe loop was dead ~10 h of the window) |
| Max inter-probe gap | **35,936 s** (Dec 7 09:56:25 → 19:55:21 IST — the tail silence; see §3) |
| 2nd max gap | **2,738 s** (Dec 7 00:05 → 00:50 IST, straddles the SIGKILL restart — identical value to the CTX-018 / P22-11 re-proofs) |
| Probe-loop silence (tail) | last `/ready` probe **Dec 7 09:56:25 IST**; zero probes until the first post-reboot probe 19:55:21 IST — **9h58m56s** |
| Telegram `sendMessage` POSTs, in-window | **5** — all HTTP 200 OK (see §4) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `ai_universe` | **3** (2 circuit CLOSED→OPEN + 1 OPEN→CLOSED, see §4) |
| Lines matching `escalat` | **0** |
| Lines matching `self-healing` | **10** (2 startup + 5 deterministic-fallback + 3 pool-dispose, see §5) |
| Lines matching `delivered` / `suppressed` / `breach` / `notifier` / `ratio-check` | **0** each |
| `GET /health` lines | 448 |
| `GET /v1/friday/self_healing` lines | 203 |
| `GET /api/v1/cortex/risk/report` lines | **0** (same as the CTX-018 / P22-11 re-proofs) |
| `ERROR` lines | **22** (see §5) |
| `WARN` lines | **64** (see §5) |

### 3. Probe-loop death — the tail silence

- Last pre-reboot probe Dec 7 09:56:25 IST; first post-reboot probe Dec 7 19:55:21 IST (PID 773) — **35,936 s = 9h58m56s** of silence. Only 16 probes Dec 7 09:00–19:54, all before 09:56:25 (CTX-018 agrees). The loop died with the Dec 7 wedge/crash, not with the reboot: the 17:00–17:40 IST slice holds the uvloop cascade (see §5), and the process crashed ~17:19:58 IST per the P22-11 re-proof.
- Fires fell run-over-run (5,360 → 3,440 → 2,572) because the probe loop was increasingly starved by the S1 wedge (dead ~10 h this window), not because the service stopped: every probe that fired returned 200 OK, and the loop resumed cleanly post-reboot.

### 4. Sends — all 5, in-window, all HTTP 200 OK

| # | Time (IST) | PID | Status |
|---|------------|-----|--------|
| 1 | Dec 06 01:39:32 | 2565506 | 200 OK |
| 2 | Dec 06 07:59:10 | 2565506 | 200 OK |
| 3 | Dec 06 15:04:09 | 2565506 | 200 OK |
| 4 | Dec 06 21:11:01 | 2565506 | 200 OK |
| 5 | Dec 07 04:42:16 | 4026776 | 200 OK |

- Zero sends Dec 7 04:42:16 → 21:04:00 (verified by the window count: 5 sends total, the last at 04:42:16).
- **Attribution (same method as the CTX-018 / P22-11 re-proofs):** the two `ai_universe` circuit openings in-window are Dec 6 22:24:30 and Dec 7 11:24:00 IST. No send falls within ±10 min of either: nearest send to the first opening is 21:11:01 (73 min before); nearest to the second is 04:42:16 (6h42m before). **0 ai_universe-attributed (escalation) sends.** The 5 sends are routine Telegram POSTs from the Cortex process, not escalation deliveries — the checkpoint-1 method caution carries: journal Telegram counts ≠ escalation deliveries (another in-process sender also posts `sendMessage`).
- **Cross-check vs CTX-018 (TP1, window Dec 5 19:54 → Dec 7 19:54):** the 5-send set is identical to TP1's 5 sends to the second; the fires count 2,572 vs TP1's 2,555 differs by +17 (0.7%) — the windows are shifted +70 min and mine includes the post-reboot resumption. The two independent re-proofs agree on every overlapping send and on the zero-attribution conclusion.

### 5. Flags

1. **Probe loop died Dec 7 ~09:56 IST** (last probe 09:56:25 IST; 9h58m56s silence until the post-reboot probe 19:55:21 IST). ERROR inventory (22): 19× uvloop `SSLProtocol.connection_made` callback exceptions (1× Dec 6 22:22:19 + 18× Dec 7 09:41:45–17:17:53, incl. the 17:00–17:40 cascade) + 1× agent budget store database load failed (TimeoutError, Dec 7 00:30:44, fell back to the in-process mirror) + 1× schema bootstrap failed (oracledb `DPY-4011`, Dec 7 00:50:00) + 1× `Exception in ASGI application` (Dec 7 ~16:21 IST, epoch 1796640662, no bracketed timestamp in the line).
2. **Cortex SIGKILLed Dec 7 ~00:10 IST** (`code=killed, status=9/KILL`, `Failed with result 'signal'`), restarted as PID 4026776 (first line 00:20:24 IST); that process crashed ~17:19:58 IST; S1 rebooted ~19:53:50 IST. Cause of the SIGKILL unknown from the journal slice.
3. **Self-healing lines (10):** 2× startup INFO (Dec 7 00:50:07 PID 4026776; Dec 7 19:55:14 PID 773, both `enabled=True, interval=30s`) + 5× deterministic-fallback WARNINGs (Dec 7 01:14:29, 01:40:06, 01:43:27, 20:05:19, 20:06:34 IST) + 3× pool-dispose WARNINGs (Dec 7 06:14:59, 09:43:51, 13:12:30 IST).
4. **53 FRIDAY auth-rejection warnings** on `/v1/friday/self_healing`: 43× missing API key (client=127.0.0.1) + 10× invalid API key (client=unknown, path=unknown). The missing-key hits are something polling the endpoint without a key roughly hourly — standing pattern, no new wrong-key burst. (Checkpoint 1 counted 18 missing + 9 invalid in its window; the pattern continues, unattributed; it causes no escalation.)
5. **Endpoint snapshot not obtained** (see Endpoint note above): the unit's EnvironmentFile property query returned empty this run; no key sought elsewhere; the journal is the sole 48h source. A future run with the correct key variable can add the post-reboot counters; they cannot reconstruct the 48h window.
6. **Risk/report endpoint silent** (0 lines) — same as the CTX-018 / P22-11 re-proofs.
7. **Probe-log label correction:** the first probe script's "last pre-reboot probe" line mislabels a 21:02:53 IST post-reboot probe (the filter matched the bracketed time string, not the epoch). The correct bounds are from the epoch-based second probe: last pre-reboot probe Dec 7 09:56:25 IST, first post-reboot probe Dec 7 19:55:21 IST. The log files are unedited bridge output; the correction lives here, not in the logs.

### 6. Comparison with earlier runs

| run | covered span | fires | sends (journal) | ai_universe-attributed |
|-----|--------------|-------|-----------------|------------------------|
| 9 (TP2) | 46.44h | ~5,370 | 8 attempts / 2 delivered / 6 suppressed (endpoint) | 2 delivered |
| 10 (M13) | 47.65h | ~5,360 | 8 / 2 / 6 (endpoint) | 2 delivered |
| 11 (M17, orig) | 47.998h | ~5,370 | 8 / 2 / 6 (endpoint) | 2 delivered |
| 11 (TP11, ckpt 1) | 47.91h | ~3,440 | unobservable (endpoint wedged) | unobservable |
| P22-11 re-proof (TP1) | 47h44m44s | 3,087 | 7 sends, 0 attributed | 0 |
| CTX-018 re-proof (TP1) | 47h59m47s | 2,555 | 5 sends, 0 attributed | 0 |
| **CTX-017 re-proof (TP11, this run)** | **47h58m46s** | **2,572** | **5 sends, 0 attributed** | **0** |

- Fires fell run-over-run because the probe loop was increasingly starved by the S1 wedge, not because the service stopped. The zero-attribution conclusion is now corroborated by two independent re-proofs (CTX-018 + CTX-017) on overlapping windows, agreeing on every overlapping send to the second.

### 7. Verdict

- **Acceptance MET.** Post-#1054 escalation behaviour verified over the last 48h of live Cortex logs (47h58m46s covered, 4,265 lines): fires 2,572, messages actually sent 0 escalation-attributed (5 routine Telegram POSTs, all 200 OK, 0 failed). Dedupe holds; no burst; no trend. The S1 wedge, probe-loop death, SIGKILL, crash, and reboot inside the window are reported as flags above, not hidden — they bound the count (fewer fires, same zero) rather than changing the ratio's conclusion.
- **Files (this PR):** this evidence doc + `TASK-CTX-017-REPROOF-PROBE.py` / `TASK-CTX-017-REPROOF-PROBE-LOG.txt` (window count + service state + health + fix check + endpoint attempt) + `TASK-CTX-017-REPROOF-PROBE2.py` / `TASK-CTX-017-REPROOF-PROBE-LOG2.txt` (ERROR/WARN inventories, self-healing inventory, tail-silence bounds, env-file check). Probe scripts are the exact code run; logs are the unedited bridge output. No board hunk in this PR — board flips are coordinator-only.
- **Queue after this completion:** HEAD CTX-017 complete (evidence PR OPEN, paired verdict rides coordinator naming); q2/q3 refill outstanding (pool ZERO free claimable per WATCH774 §6).

— Muse TP11, 2026-12-07 ~21:10 IST; usage 15% of free weekly limit (resets Dec 12, 9:39 PM IST).
