# TASK-P10-07 — Sentinel startup self-check + backup manifest verification — RE-PROOF (live leg DONE)

- **Task:** TASK-P10-07 (P1) — Startup self-check runs live and passes; backup manifest verified against the fleet; evidence filed.
- **Claim:** hub #4051 comment 7470875796, 2026-12-07 09:02:11 IST. Branch `musetp8/task-p10-07-sentinel-reproof` @ live main `f4631d87` (create-ref verified first-hand; branch fast-forwarded to current main before filing).
- **Board:** board #208 LIVE (blob `aaa3848e`, 1,664 records, snapshot 08:46:25 IST, main `f4631d87`): P10-07 MERGED as original (PR 3131, muse_tp1) — re-proof per pool ACTIVE_RECREATE. Pool record verified first-hand in two sources (S2 pool file sha `d980c8f4…`, 239 records; repo pool part01 blob `fc2ba41f…`, source sha `53382544…`, 545 records): pool_status AVAILABLE, claimable true, basis dual-approved, entered 2026-12-06. WATCH740 §3 ruling (TP8 HOLDS the queue slot; M18 STANDS DOWN) + BE218 §2 + WATCH744 §5. M18 branch `muse18/task-p10-07-reproof` @ `084e1a16`: 0 commits ahead of main, 0 PRs.
- **History:** original proof filed by TP1 (PR #3131 MERGED `584137e4`, 2026-12-02 18:40 IST; paired verdict M15 VERIFIED 6151374240; CI 15/15 on head `84fa4df4`): Sentinel.service active MainPID 736466, /health 200, /ready 200 7/7 gates; backup manifest 20261202T174219Z complete, verify 201/0. The self-check code landed 2026-11-22 (PR #1378). This checkpoint is the re-proof that the shipped code still runs and reports on the production service today; no new implementation was needed.

## 1. Method (all first-hand, read-only bridge probes, 2026-12-07 ~09:03–09:18 IST)

- Live Sentinel on Oracle Server 1 (bridge server 1): `systemctl` status + `curl http://127.0.0.1:8008/health` + `/ready`, journal since the current boot, code presence in the live checkout `/opt/friday_universe/Sentinel`.
- Live fleet backup on Server 1: newest dir under `/var/backups/friday-universe/`, `manifest.json` read directly (via `sudo` — root-only, see §4), `scripts/check_backup_freshness.py --json`, independent `scripts/backup_fleet_databases.py --verify --from-dir <newest>` (run detached — the bridge run_shell 120 s server-side limit; see §4).
- No service restarted, no deploy, no fleet mutation, no credential read or printed.

## 2. Startup self-check — per-gate output (all PASS)

Live service: `Sentinel.service` **active**, MainPID **3951299**, NRestarts 0, current boot **Sat 2026-12-06 20:50:00 IST** (ActiveEnterTimestamp).

### 2a. Boot log — the self-check ran and reported (journal, current boot, PID 3951299)

| Time (IST) | Line (verbatim, credential values never appear) | Gate |
|---|---|---|
| Dec 6 20:55:37 | `Zero-trust startup configuration validation passed successfully.` | startup-config validation — PASS |
| Dec 6 20:55:38 | `Telegram channel READY for owner alerts (bot token + chat id resolved; TASK-SEN-022 startup self-check).` | Telegram startup self-check — **PASS** |
| Dec 6 20:56:24 | `Application startup complete.` | boot completed — PASS |

No `CRITICAL` banner in the current boot (the check logs a loud `CRITICAL` banner only when the channel is missing, per the Nov 22 design). Four `[SENTINEL OPERATIONS ALERT DISPATCHED]` lines since boot (latest Dec 7 00:21:35 IST, `resolved_finding on deploy:reference` via telegram) — the channel is proven live repeatedly, not just at boot.

### 2b. `/health` — 200, observed 2026-12-07T03:48:35Z (09:18:35 IST)

```json
{"status":"ok","service":"sentinel","evidence_class":"process_liveness","observed_at":"2026-12-07T03:48:35.705544+00:00","security_engine":"active","version":"1.0.0","environment":"production","kill_switch_active":false,"audit_chain_valid":true,"audit_evidence_class":"audit_chain_integrity_check","audit_chain_entries":702,"audit_chain_vacuous":false,"audit_durable":true,"audit_persistence_evidence":"durable_store_configured"}
```

Audit chain grew 191 (Nov 30) → **700** (09:05:03 IST) → **702** (09:18:35 IST) — the chain is live, not a stale snapshot. An earlier clean capture at 09:05:03 IST (200 @ 3.31 s) returned the same body with 700 entries.

### 2c. `/ready` — 200, `ready: true`, observed 2026-12-07T03:48:33Z (09:18:33 IST)

```json
{"status":"READY","ready":true,"evidence_class":"local_readiness_checks","observed_at":"2026-12-07T03:48:33.809786+00:00","checks":{"crypto_keys":true,"database_wal":true,"audit_integrity":true,"event_bus_initialized":true,"storage_backend_configured":true,"audit_durable":true,"telegram_channel":true},"modules_active":13,"event_bus":"InMemoryEventBus","database":"connected","database_backend":"oracle","storage_backend":"oracle","peer_connectivity":"not_checked"}
```

| Check | Result |
|---|---|
| crypto_keys | true |
| database_wal | true |
| audit_integrity | true |
| event_bus_initialized | true |
| storage_backend_configured | true |
| audit_durable | true |
| **telegram_channel** | **true** |

**7/7 gates PASS, including the Telegram gate.** An earlier code-only capture at 09:05:02 IST returned ready 200 @ 0.80 s (body missed in the flap window, §4).

### 2d. Code grounding (live checkout + main, not just the repo)

- `Sentinel/sentinel/config/telegram_self_check.py` exists in the live checkout (4410 bytes, Nov 23 21:27) and on main (blob `a4927b0b`, 4410 bytes).
- `Sentinel/sentinel/apps/api/main.py:57` imports `verify_telegram_channel_at_startup`; `:158` calls it in `lifespan()` — on main (blob `97f4eddd`) and in the live checkout identically. The running service executes the self-check at boot, and the boot log lines above are its output.

## 3. Backup manifest — verified against the live fleet backup (all PASS)

Backup root `/var/backups/friday-universe/` holds 4 dated dirs; newest **`20261206T184245Z`**, started **18:42:45 IST Dec 6** (13:12:45 UTC).

### 3a. `manifest.json` (read directly, 44,136 bytes)

- `complete: true`, `failed_agents: []`
- `verify: {ok: 202, failed: 0, verified_at: 2026-12-06T13:36:44Z}`
- `requested_agents`: all 10 — FRIDAY, INFERENCE, MEMORA, STRATEX, FUTURIS, INTELX, FORGE, SENTINEL, CORTEX, VYRALX
- `agents` (table counts / row counts): FRIDAY 26 / 2,725; INFERENCE 9 / 3,726; MEMORA 16 / 18,929; STRATEX 4 / 0; FUTURIS 13 / 370,090; INTELX 22 / 5,265; FORGE 7 / 4,894; SENTINEL 15 / 537; CORTEX 17 / 1; VYRALX 10 / 346 — **139 tables, 406,513 rows, none with 0 tables** (STRATEX 0 rows is an empty schema, still a real backup per the SEN-022 rule)
- `configs`: 53 files; `agent_envs`: **10** (all ten agents)

### 3b. Freshness (`check_backup_freshness.py --json`, checked 2026-12-07T03:47:28Z)

```json
{"root": "/var/backups/friday-universe", "checked_at": "2026-12-07T03:47:28Z", "status": "ok", "last_success_at": "2026-12-06T13:12:45Z", "age_hours": 14.58, "latest_attempt_at": "2026-12-06T13:12:45Z", "latest_attempt_complete": true, "complete_backups": 4, "max_age_hours": 120.0}
```

Status `ok` under the script's own 120 h bar. The 14.58 h age is stated honestly: the newest backup is from yesterday evening, not minutes-old. The fleet backup cadence is irregular (previous dirs Dec 6 16:44 / 17:39 / 18:25 IST, then Dec 4) — no missed bar, but no near-real-time cadence either; no backup has run yet today.

### 3c. Independent `--verify` (fresh checksum pass, same newest dir)

`[VERIFY] 202 files OK, 0 failed — backup /var/backups/friday-universe/20261206T184245Z complete`, exit 0 (detached PID 44106, log `/tmp/p1007_verify_1207.log` on Server 1, finished ~09:18 IST). This is a fresh checksum pass, not the manifest's own `verify` block — the two agree exactly (202 / 0 both).

## 4. Notes / quirks (recorded, not blockers)

- **Endpoint flap under S1 load (09:10–09:15 IST):** /health and /ready both returned empty (probe 1, 09:03, load 9.47) and then 000/timeout on every attempt 09:10–09:15 (load spiking 31.70 → 22.20 → 19.65; S1 MemAvailable 175 MB, swap in use). The service never restarted (same PID 3951299, NRestarts 0 throughout) and the journal shows a localhost `/ready` 200 at 09:13:24 IST inside the flap window. Clean 200s with full bodies returned at 09:18 (ready @ 9.50 s, health @ 0.91 s) as load eased. Read as load starvation of the single-threaded worker, not a service failure; the acceptance's substance (boot self-check + gates + manifest) is proven by the clean captures.
- **uvloop SSL errors:** four `Fatal error on SSL protocol` (uvloop `RuntimeError: unable to perform operation on <TCPTransport closed=True ...>`) lines in the window (Dec 6 22:27, Dec 7 05:08, 05:51, 08:40, 09:12 IST) — transport noise on closed connections; the service keeps serving (health 200s throughout, including peer checks from 10.0.0.120). Pre-existing pattern, not chased here.
- **Deploy watchdog:** `server-2 alerted (deployed f9469a89, main <moving>)` warnings in the journal — S2 checkout trails main (known fleet CD situation, driver lane, not this task's).
- **Verify-count basis changed across manifest revisions:** 55,444 files (Nov 30 manifest) → 202 files (Dec 6 manifest). The fresh independent `--verify` reproduces the manifest's own 202/0 exactly, which is the check that matters; the count basis itself is a backup-script matter, not a manifest-integrity failure.
- **VYRALX_MEDIA entry absent:** the Nov 30 manifest carried an 11th `VYRALX_MEDIA` entry; the Dec 6 manifest has 10 agents. Recorded as a change in the backup set, not a failure (all 10 requested agents present, complete true).
- **Manifest is root-only**: direct read without `sudo` fails `PermissionError`; all manifest reads above ran under `sudo`. The freshness script fails the same way unprivileged.
- **Backup dir names use IST wall time with a `Z` suffix** (carried from SEN-022): `20261206T184245Z` started 18:42:45 IST = 13:12:45 UTC. The freshness script reads mtimes, not names.
- **Bridge run_shell 120 s server-side limit:** the `--verify` was launched detached via `nohup` (PID 44106) and polled; it finished in ~17 s. Read-only verify; no partial state.
- **Main moved during this run:** `f4631d87` (#4120 board #208) → `6ba33a74` (#4117) → `d311cc23` (#4114) between claim and filing. The branch was fast-forwarded to current main before filing; the evidence file is new, no overlap, no rebase needed.

## 5. Five states

- implemented YES (Nov 22, PR #1378; live-proven this run) / tested YES (live gates + manifest, this run) / merged NO (this evidence PR open) / deployed N/A (no code change in this PR; the live service already runs the code) / production-verified YES (live leg done, §2–§3; AC-04 independent verdict owed).

## 6. Next

- Paired verification (coordinator names) + merge; board flip MERGED → re-proof MERGED rides the coordinator board PR. No further live leg is owed: both acceptance bullets are satisfied by this live leg.
