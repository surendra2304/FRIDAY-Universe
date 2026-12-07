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

## Five states (re-proof)

- implemented YES (original) / tested YES (original) / merged NO / deployed NO / production-verified NO.
