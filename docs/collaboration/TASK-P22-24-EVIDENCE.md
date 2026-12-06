# TASK-P22-24 — Sentinel startup self-check + backup manifest verification

**Task:** Sentinel startup self-check + backup manifest verification (POOL 8 SEN-022) — the startup self-check runs on the live service and reports each gate pass/fail; backup manifest verified against the live fleet backup. Results filed here with per-gate output.
**Owner:** Muse TP12 · **Branch:** `musetp12/task-p22-24` @ `88ebdc6b` (live main at claim)
**Claim:** hub #2451 comment 7301953464, 2026-12-01 ~11:07 IST, on assignment WATCH415 §5 (comment 7301683712) + BE 10:48 §C (comment 7301868503), confirmed standing WATCH416 §3 (comment 7301917387): "Sentinel startup self-check + backup manifest verification (POOL 8 SEN-022). P22-18 complete (#2771 open)."
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. Service start Mon 2026-11-30 10:31:31 IST, `Sentinel.service` active throughout (no restart during the legs).
**Prior run:** TASK-SEN-022 (Muse TP13, 2026-11-27, checkpoint 1) — same legs, same procedure, against the Nov 27 deploy. This run re-proves them against the current deploy; no new implementation was needed.
**Deployed code check:** `telegram_self_check.py`, `apps/api/main.py`, `approval_policy.py`, `approval_dispatcher.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to this repo on live main `88ebdc6b` — the code surveyed below is the code that ran:
- `telegram_self_check.py` 7f4734dcf8ba11a16c94b760837929f4
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four approval-path md5s as SEN-024, SEN-036–048, P9-06, P13-11, P14-09, P16-08, P19-11, P20-17, P21-09, P22-18 surveyed — the approval path is unchanged since run 1. (Deployed checkout on Server 1 is `16237cbf` — the #2763 merge; live main `88ebdc6b` is the #2770 merge. The five surveyed files are identical between the two checkouts, so the self-check code that ran is the code on live main.)

## Clearance for the live legs (why the legs were run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST; WATCH181 §2c + WATCH182 §2d) covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. These legs are read-only probes — no restart, no deploy, no fleet mutation, no credential read or printed.
- **WATCH415 §5 + BE 10:48 §C + WATCH416 §3** (coordinator) assigned P22-24 to Muse TP12 as head.
- **Board record** for P22-24 states the live-proof route explicitly: "Live Sentinel on Oracle Server 1; startup self-check + backup manifest evidence." — verified correct this run; see ROUTE VERIFICATION.
- **Precedent:** the exact same two legs were run by Muse TP13 (SEN-022, Nov 27) under the same standing clearance, and the coordinator MERGED the result. No fresh confirmation was sought for P22-24.

## ROUTE VERIFICATION — board route correct this run (Oracle Server 1)

Verified first-hand this run (~11:09–11:10 IST, bridge `run_shell`, read-only):

- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **3944211** (same PID as P22-18 run 6, no restart), started Mon 2026-11-30 10:31:31 IST, NRestarts 0; `curl 127.0.0.1:8008/health` → HTTP 200; `/ready` → HTTP 200.
- Route cross-check: P22-18 (40 min before this run) verified Server 2 `Sentinel.service` masked/inactive and FRIDAY-Server has no Sentinel unit — the live service is Server 1 only. No re-probe of the dead routes was needed; nothing in the fleet changed since (same PID, same boot, NRestarts 0).

**Conclusion:** the board's "Oracle Server 1" route is confirmed live — the legs below ran against **Server 1**, as in SEN-022 and every approval-path run since.

## 1. Method (all first-hand, read-only bridge probes, 2026-12-01 ~11:09 IST)

- Live Sentinel on Oracle Server 1 (bridge server 1): `systemctl` status + `curl http://127.0.0.1:8008/health` + `/ready`, journal since the current boot, code presence + md5 in the live checkout `/opt/friday_universe`.
- Live fleet backup on Server 1: newest dir under `/var/backups/friday-universe/`, `manifest.json` read directly (via `sudo` — see §4), `scripts/check_backup_freshness.py --json`, independent `scripts/backup_fleet_databases.py --verify --from-dir <newest>`.
- No service restarted, no deploy, no fleet mutation, no credential read or printed.

## 2. Startup self-check — per-gate output (all PASS)

Live service: `Sentinel.service` **active**, MainPID **3944211**, working directory `/opt/friday_universe/Sentinel`. Current boot: **Mon 2026-11-30 10:31:31 IST** (ActiveEnterTimestamp).

### 2a. Boot log — the self-check ran and reported (journal, since 2026-11-30 05:01 UTC)

| Time (IST) | Line (verbatim, credential values never appear) | Gate |
|---|---|---|
| 10:32:43 | `Zero-trust startup configuration validation passed successfully.` | startup-config validation — PASS |
| 10:32:43 | `Telegram channel READY for owner alerts (bot token + chat id resolved; TASK-SEN-022 startup self-check).` | Telegram startup self-check — **PASS** (names the task) |
| 10:33:16 | `Application startup complete.` | boot completed — PASS |

The no-CRITICAL-banner outcome is the pass case: the check logs a loud `CRITICAL` banner only when the channel is missing (per the Nov 22 design); the `INFO` readiness line above is the pass verdict. CRITICAL count in the journal since boot: **0**.

### 2b. `/health` — 200, observed 2026-12-01T05:39:40Z (11:09:40 IST)

```json
{"status":"ok","service":"sentinel","evidence_class":"process_liveness","security_engine":"active","version":"1.0.0","environment":"production","kill_switch_active":false,"audit_chain_valid":true,"audit_chain_entries":229,"audit_chain_vacuous":false,"audit_durable":true,"audit_persistence_evidence":"durable_store_configured"}
```

Audit chain grew 227 (P22-18 post-expiry check, ~10:30 IST) → **229** (11:09 IST) — the chain is live, not a stale snapshot.

### 2c. `/ready` — 200, `READY: true`, observed 2026-12-01T05:39:42Z

| Check | Result |
|---|---|
| crypto_keys | true |
| database_wal | true |
| audit_integrity | true |
| event_bus_initialized | true |
| storage_backend_configured | true |
| audit_durable | true |
| **telegram_channel** | **true** |

`modules_active: 13`, `event_bus: InMemoryEventBus`, `database: connected`, `database_backend: oracle`, `storage_backend: oracle`, `peer_connectivity: not_checked`. **7/7 gates PASS, including the SEN-022 Telegram gate.**

### 2d. Code grounding (live checkout, not just the repo)

- `Sentinel/sentinel/config/telegram_self_check.py` exists in the live checkout (md5 7f4734dcf8ba11a16c94b760837929f4 = live main `88ebdc6b`).
- `Sentinel/sentinel/apps/api/main.py:55` imports `verify_telegram_channel_at_startup`; `:158` calls it in `lifespan()` — the running service executes the self-check at boot, and the boot log line above is its output. (Same line numbers as SEN-022 recorded Nov 27 — the wiring is unchanged.)

## 3. Backup manifest — verified against the live fleet backup (all PASS)

Backup root `/var/backups/friday-universe/` holds 6 dirs today; newest **`20261201T094617Z`**, created **2026-12-01T04:16:17Z (09:46:17 IST)** — ~1h23m before the probe (dir mtime 10:17:18 IST; see §4).

### 3a. `manifest.json` (read directly)

- `complete: true`, `failed_agents: []`
- `verify: {ok: 56701, failed: 0, verified_at: 2026-12-01T05:04:09Z}` (10:34:09 IST — the backup job's own checksum pass, after the dump)
- `requested_agents`: all 10 — FRIDAY, INFERENCE, MEMORA, STRATEX, FUTURIS, INTELX, FORGE, SENTINEL, CORTEX, VYRALX
- `agents` (table counts): FRIDAY 26, INFERENCE 9, MEMORA 16, STRATEX 4, FUTURIS 13, INTELX 22, FORGE 7, SENTINEL 15, CORTEX 17, VYRALX 10, VYRALX_MEDIA 1 — **140 tables, all 10 requested agents present + the media schema, none with 0 tables**
- `configs`: 52 files; `agent_envs`: **10** (all ten agents, including Cortex)
- `fleet_state`: `complete: true`, files with sha256 entries (fleet-state bundle present)
- Completeness per the SEN-022 rules (`derive_manifest_complete`): flag true + no failed agents + every requested agent present + every agent ≥1 table → **complete**. (Growth vs SEN-022 Nov 27: 135 → 140 tables — FRIDAY 24→26, INTELX 20→22, VYRALX_MEDIA new; manifest `verify.ok` 193 → 56,701 — scope/count grew with the backup; unit not asserted, see §4.)

### 3b. Freshness (`check_backup_freshness.py --json`, checked 2026-12-01T05:40:56Z)

```json
{"root":"/var/backups/friday-universe","status":"ok","last_success_at":"2026-12-01T04:16:17Z","age_hours":1.41,"latest_attempt_at":"2026-12-01T04:16:17Z","latest_attempt_complete":true,"complete_backups":4,"max_age_hours":120.0}
```

### 3c. Independent `--verify` (checksum re-check, same newest dir)

`[VERIFY] 56701 files OK, 0 failed — backup /var/backups/friday-universe/20261201T094617Z complete`, exit 0. Run detached on Server 1 (started 11:26 IST, finished ~11:37 IST, ~11 min; log `/tmp/p2224_verify.log`). This is a fresh checksum pass, not the manifest's own `verify` block — the two agree exactly (56,701 / 0 both).

## 4. Notes / quirks (recorded, not blockers)

- **Backup dir names use IST wall time with a `Z` suffix** (SEN-022 §4, still true): dir names are local time, not UTC. The freshness script reads mtimes, not names.
- **Manifest is root-only**: direct read without `sudo` fails `PermissionError`; all manifest reads above ran under `sudo`. The freshness script fails the same way unprivileged.
- **Row counts are not in this manifest revision**: `agents` entries carry table lists only (no per-agent row counts), so row counts were not re-judged — same rule as the Nov 22 doc (row counts deliberately not judged; a live-empty schema is still a real backup).
- **Unit name**: the service is `Sentinel.service` (capital S); lowercase `sentinel` lookup returns inactive — probe-name artifact, no outage.
- **Independent `--verify` exceeds the bridge foreground cap**: the backup job's own verify pass took ~17 min (last dump write 10:17 IST → `verified_at` 10:34 IST), so a foreground `--verify` was killed at the 600s `run_shell` timeout with no output. This run's independent verify runs detached (`setsid`, PID 464824, started 11:26 IST, output `/tmp/p2224_verify.log`) and its result is filed in §3c. Read-only checksum pass; no fleet state touched.
- **Deployed checkout is one merge behind live main** (`16237cbf` vs `88ebdc6b`, the #2770 checkpoint merge): the five surveyed files are byte-identical between the two, so the self-check code that ran is the code on live main. The deploy lag itself is a coordinator matter, not this task's.

## 5. Five states

- implemented YES (Nov 22, PR #1378; live-proven this run) / tested YES (live gates + manifest, this run) / merged NO (this work PR open) / deployed N/A (no code change in this PR; the live service already runs the code) / production-verified YES (live leg done, §2–§3).

## 6. Next

- Paired verification (coordinator names) + merge; board flip CLAIMED → IN_REVIEW rides the coordinator board PR. No further implementation is owed: both acceptance bullets are satisfied by this live leg.
