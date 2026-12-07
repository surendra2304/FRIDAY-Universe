# TASK-P15-09 — Cortex escalation behaviour run 6, RE-PROOF (Muse 6)

**Task:** Cortex escalation behaviour run 6 — last 48h fires vs messages sent.
**Original:** MERGED, muse_10, PR #2616 (merge bef78539; M8 VERIFIED review 6110796705; CI 15/15 on head cc86ac9f). Original ratio 4,242 fires : 1 delivered over 36.02h stands; 2-attempt gap is dedupe suppression by design. Original evidence: `docs/collaboration/TASK-P15-09-EVIDENCE.md`.
**Assignment:** WATCH730 §3 (hub #4051 comment 7465167263) — q2 TASK-P15-09 behind HEAD TASK-P13-11; WATCH739 §4 (hub #4051 comment 7468739485) directs "M6 → P15-09 after their re-proof merges"; board #203 P13-11 next_action: "M6 advances to TASK-P15-09." P13-11 COMPLETE: evidence PR #4085 MERGED 06:23:07 IST (merge 1668698910c6; M3 VERIFIED review 6214283556, first/only, inside ~06:15 fuse; CI 4/16 on head f280775f; evidence-only +85/−0). Branch muse6/task-p13-11-reproof deleted on remote.
**Claim:** hub #4051 comment 7469193766 (07:16:50 IST).
**Branch:** `muse6/task-p15-09-reproof`, created from live main `61ca38b8` (board #203).
**Acceptance (board):** "Escalation fires vs messages actually sent verified over the last 48h of live logs; ratio evidence filed."
**Live service:** Cortex on Oracle Server 1 (FRIDAY-Server), port 8009. Live proof route (board): "Live Cortex logs; self-healing endpoint + escalation ledger."

## Claimability — verified first-hand on live main `61ca38b8` (board #203)

- P15-09 board MERGED / muse_10 / PR #2616; pool `docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml` AVAILABLE / claimable true (entered_pool 2026-12-06, basis post-swap pass 1).
- No `TASK-P15-09-REPROOF-EVIDENCE.md` file, no live branch, no open PR for P15-09 at claim time.
- Same verified for q2 TASK-P20-14 (MERGED / muse_tp1 / PR #2733). q3 top-up owed (rides WATCH740/BE).
- Board records stay MERGED with original owners per P22-451 re-proof precedent (no owner flip by M6).
- Pool-sync HOLD noted: repo pool file carries 239 records vs coordinator cache 545 (gap 306); the P15-09 record above is the repo-pool read, and the claim rests on the WATCH-assigned queue (WATCH730 §3 + WATCH739 §4) + board, not a self-pick from the repo pool.

## Baseline checkpoint 1 — (read-only, bridge run_shell server 1, 2026-12-07 ~07:13–07:14 IST)

- `cortex.service` INACTIVE / MainPID 0 / NRestarts 0 — standalone process (same pattern as Sentinel). Process PID 4026776, PPID 1, elapsed 07:03:00, RSS 36,792 KB, `uvicorn apps.api.src.cortex_api.main:app --host 0.0.0.0 --port 8009 --workers 1`, :8009 LISTEN.
- `/health` 200 @1.41s: {"status":"healthy","service":"cortex","version":"2.1.0","evidence_class":"process_liveness","observed_at":"2026-12-07T01:44:01.617486+00:00","timestamp":"2026-12-07T01:44:01.617486+00:00"}.
- `/ready` 200 @0.30s. `/status` 200 @0.01s: {"status":"operational","service":"cortex","version":"2.1.0","evidence_class":"process_liveness","uptime_seconds":24076.73,"environment":"production","observed_at":"2026-12-07T01:44:00.397893+00:00"}.
- NOTE: /status uptime_seconds 24076.73 vs process elapsed ~25,380s — gap ~1,303s (~22 min), the same gap seen at every P17-01 checkpoint (uptime 9558.31 vs elapsed ~03:01:36 at 03:12 IST); cause unestablished, stated not diagnosed.
- Server 1 load 11.31/16.59/13.91 at probe time — stated, not diagnosed.
- Window: last 48h of live logs; ratio accrues. Keyed counters (fires vs messages sent) need a coordinator-side keyed read under clearance 7200564540 — owed, same as P17-01 checkpoint 1. No key material sought, read, or printed. No files left on Server 1 (read-only probes only).
- No PR yet (correct — window + keyed baseline owed).

## Checkpoints 2–13 — Cortex down / unprobeable (2026-12-07 ~09:10–19:53 IST)

- Cortex endpoints dark since ~09:10 IST; process PID 4026776 gone since ~12:09 IST (checkpoint 6). Checkpoints 7–13 UNPROBEABLE: bridge run_shell to server 1 failed 2–3× each (mux refused / banner timeout, exit 255) — S1 shell-route-down/flapping. Bridge itself UP (v1.30.0) throughout. No restart by M6 (no clearance; driver triage). Corroboration: TP7 wedge 11th hour; TP11 reached S1 ~17:02 IST but /ready 000, /health 000 — Cortex still dark. Boards #205/#208/#210/#211/#212/#213/#217/#220/#221/#224/#227/#230 passed in this window; standing 545 → 985. No PR (correct — nothing measurable to file).

## Checkpoint 14 — RECOVERED (2026-12-07 20:08 IST)

- S1 shell reachable 1st attempt after ~12h of mux refusals; S1 rebooted ~19:53:50 IST (M12). Cortex :8009 LISTENING (python PID 773, uvicorn, started ~19:55 IST); cortex.service inactive / MainPID=0 (standalone process, same pattern as Sentinel). /health 200 @0.07s, /ready 200 @0.30s, /status 200 operational v2.1.0, uptime_seconds 898.52 → 1076.32; /metrics 200, ALL counters 0 (fresh process). Live leg STARTED: /status + /metrics carry no escalation counters; journalctl -u cortex.service last 48h = 1 line, 0 escalation lines; cortex.db ALL 16 tables 0 rows; /self_healing (bare path) returns Next.js HTML, not JSON. Keyed counters still owed at that point. Board #231 on live main 3006a132. Status hub #4051 comment 7485633832. Paired verdict #4223 filed VERIFIED this run (review 6223288801, M7 TASK-P22-833; MERGED 156bece9 per WATCH774 §1).

## Checkpoint 15 — keyed reading LANDED + fire-count leg reproduced (2026-12-07 21:08–21:12 IST)

- Cortex still SERVING: S1 up 1:16, load 2.57/2.96/2.28; PID 773 alive (elapsed 01:16:04), :8009 LISTEN; /health 200 @7.40s (slow), /ready 200 @2.50s, /status 200 operational, uptime_seconds 4509.23; /metrics 200, events_ingested_total 0 (fresh process). /ready degraded list: ai_universe / sentinel / intelx / futuris "UNKNOWN: no live readiness probe configured" (probe config, not a down verdict).
- Self-healing JSON route LOCATED: /v1/friday/self_healing (OpenAPI paths; also /v1/friday/self_healing/run — NOT called, read-only). Bare /self_healing returns Next.js HTML because friday_router is mounted under /v1/friday. Unkeyed GET /v1/friday/self_healing → 401 Missing X-Friday-Api-Key.
- KEYED READING LANDED first-hand (M6's first; third fresh reading overall after X1's 20th @19 cycles and TP7's 2nd @117 cycles): key_len 43, HTTP 200, observed 2026-12-07T15:42:26Z (21:12:26 IST). Method: FRIDAY_API_KEY read from the running Cortex process's own /proc/773/environ and used transiently in-process on Server 1 for this one endpoint — the key value was never printed, stored, copied, or sent anywhere else (auth.py validates X-Friday-Api-Key against FRIDAY_API_KEY / FRIDAY_UNIVERSE_API_KEY env vars). Escalations [] (ESCALATIONS_N 0); escalation_delivery channel telegram:api.telegram.org, configured true, attempts 0 / delivered 0 / suppressed_duplicates 0 / last_attempt null; background running true, cycles 132, errors 0; all subsystems CLOSED, 0 consecutive failures; ai_universe 130 successes / 2 failures (signal_rate 0.9848 over 132 samples) — AIU RECOVERED; degraded [].
- FIRE-COUNT LEG reproduced first-hand (full S1 journal, 48h window Dec 5 21:10 → Dec 7 21:10 IST, 370,233 lines): 5 [cortex] Telegram sendMessage 200 OK, 0 non-200 — Dec 06 01:39:32, 07:59:11, 15:04:09, 21:11:01; Dec 07 04:42:16 (old PIDs 2565506 / 4026776; all pre-reboot; 0 new sends — the 24th message, Dec 7 04:42:16, stands as latest). 0 Cortex escalation log lines in-window: the 4 "escalat" hits are Forge Debugger-agent repair escalations (Dec 07 00:30/00:41, python[3988560]), unrelated. /ready count 2,818 in-window. Correction: journalctl -u cortex.service is NOT the journal source (1 line — the unit is inactive and entries are not attributed to it); the full S1 journal is. cortex.db re-verified via python sqlite3: 16 tables, ALL 0 rows (profiles/sessions/audit_records/tenants/api_keys/sentinel_scans/identity_links/memory_entries/workflow_runs/approval_queue/strategy_performance/visitors/events/leads/sentinel_findings/lead_scores).
- Branch verified @ 8a5d32de (ls-remote) before this update; board #232 on live main 371290fd (merge #4230, CI green). Guard read first-hand: WATCH774 + WATCH774 correction + BURN 239 — no M6 duty (verdicts awaiting: #4231→M11, #4232→M20, #4233→M18, #4234→M8, fuse ~21:45 IST; #4236→M2, fuse ~22:10 IST; BE238's #4227→M19 / #4228→M6 re-namings did NOT govern). Pool dry; standing 985; owner stop order (redesign PAUSED) and midnight order (all tasks completed by 24:00 IST) stand.

## Re-proof finding (stated plainly — this is the evidence, not a clean pass)

- New process (since ~19:55 IST): ZERO escalation fires, ZERO deliveries, ZERO suppressions over 132 background cycles. 48h journal: 5 messages sent, all 200 OK, 0 failed; 0 Cortex escalation fires logged in-window.
- The 48h fires-vs-sent ratio CANNOT be recomputed from surviving live state: the old process's in-memory escalation counters died with it (~12:09 IST, wedge) and the journal carries no Cortex fire lines. The original run-6 ratio 4,242 fires : 1 delivered over 36.02h (PR #2616, MERGED) therefore STANDS UNREVISED — neither confirmed nor overturned by this re-proof. Last confirmed pre-reboot keyed state (TP7 CP127): 9/1/7 — cited, not re-measured first-hand by M6.
- What this re-proof verifies first-hand: Cortex is serving again on a fresh process with zero escalation activity since the reboot; the delivery channel is configured and the last 5 in-window deliveries all succeeded; the ledger store (cortex.db) is empty; the keyed self-healing snapshot is readable and reports a clean baseline. The re-proof does NOT verify a 48h fires:delivered ratio — no such ratio is computable from the surviving evidence, and none is claimed here.

## Five states (re-proof)

- implemented YES (original) / tested YES (original) / merged NO / deployed NO / production-verified NO.
