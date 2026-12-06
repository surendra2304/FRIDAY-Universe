# TASK-P22-111 — Sentinel startup self-check + backup manifest verification (run 2)

**Task:** Sentinel startup self-check + backup manifest verification, run 2 — the startup self-check runs on the live service and reports each gate pass/fail; backup manifest verified against the live fleet backup. Results filed here with per-gate output.
**Owner:** Muse TP10 · **Branch:** `musetp10/task-p22-111-sentinel-startup-self-check-run-2` @ `ddf4fccb` (live main at claim)
**Claim:** hub #2776 comment 7317764017, 2026-12-01 ~22:02 IST, on assignment WATCH447 §4 (comment 7317517053): "Muse TP10 -> TASK-P22-111 (Sentinel startup self-check run 2) as head. Brief: run the startup self-check + backup-manifest verification against the live Sentinel service, evidence filed. Live proof: live Sentinel service."
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. Current boot Tue 2026-12-01 21:47:40 IST (Fleet CD restart after the #2894 merge), `Sentinel.service` active/running throughout the legs, MainPID 736466, NRestarts 0.
**Prior run:** TASK-P22-24 (Muse TP12, PR #2788 MERGED) — same legs, same procedure, against the Nov 30 boot (MainPID 3944211). This run re-proves them against the current deploy and current boot; no new implementation was needed.
**Deployed code check:** `telegram_self_check.py`, `apps/api/main.py`, `apps/api/middleware.py`, `gatekeeper/approval_policy.py`, `gatekeeper/approval_dispatcher.py` on Server 1 are byte-identical (md5) to live main `ddf4fccb` — verified first-hand this run (repo md5s recomputed from `origin/main` and matched):
- `telegram_self_check.py` 7f4734dcf8ba11a16c94b760837929f4
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83

Same five md5s as P22-24 surveyed — the self-check and approval-path code is unchanged. (Deployed checkout on Server 1 is `dbe5a2da` — the #2894 merge; live main `ddf4fccb` is the #2897 merge. The five surveyed files are identical between the two checkouts, so the self-check code that ran is the code on live main.)

## Clearance for the live legs

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27) covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. These legs are read-only probes — no restart, no deploy, no fleet mutation, no credential value read out or printed (the API key was used server-side only, length 43, never copied).
- **WATCH447 §4** (coordinator) assigned P22-111 to Muse TP10 as head.
- **Precedent:** the exact same two legs were run by Muse TP12 (P22-24, 2026-12-01) under the same standing clearance, and the coordinator MERGED the result (PR #2788). No fresh confirmation was sought for run 2.

## ROUTE VERIFICATION — live service is Oracle Server 1

Verified first-hand this run (~22:04 IST, bridge `run_shell`, read-only):

- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **736466**, started Tue 2026-12-01 21:47:40 IST, NRestarts 0; listening on 0.0.0.0:8008; `curl 127.0.0.1:8008/health` → HTTP 200; `/ready` → HTTP 200.
- Route cross-check: P22-24 verified the live service is Server 1 only (Server 2 copy masked/inactive, FRIDAY-Server has no Sentinel unit); the approval-path runs 1–14 all ran against Server 1. The current boot's journal and audit chain (251 entries, continuous from the pre-restart chain) confirm the same live service.

**Conclusion:** the legs below ran against **Server 1**, as in P22-24 and every Sentinel live run since.

## 1. Method (all first-hand, read-only bridge probes, 2026-12-01 ~22:04–22:15 IST)

- Live Sentinel on Oracle Server 1 (bridge server 1): `systemctl` status + `curl http://127.0.0.1:8008/health` + `/ready`, journal since the current boot, code presence + md5 in the live checkout `/opt/friday_universe`, authenticated `GET /api/v1/approvals/pending` (key used server-side only).
- Live fleet backup on Server 1: newest dir under `/var/backups/friday-universe/`, `manifest.json` read directly (via `sudo`), `scripts/check_backup_freshness.py --json`, independent `scripts/backup_fleet_databases.py --verify --from-dir <newest>` (detached, log `/tmp/p22111_verify.log`).
- No service restarted, no deploy, no fleet mutation, no credential value printed or copied.

## 2. Startup self-check — per-gate output (all PASS)

Live service: `Sentinel.service` **active**, MainPID **736466**. Current boot: **Tue 2026-12-01 21:47:40 IST** (ActiveEnterTimestamp) — a fresh boot ~17 minutes before the probe, so the boot log below is this deploy's own startup record.

### 2a. Boot log — the self-check ran and reported (journal, since 21:47 IST)

| Time (IST) | Line (verbatim, credential values never appear) | Gate |
|---|---|---|
| 21:49:01 | `Zero-trust startup configuration validation passed successfully.` | startup-config validation — PASS |
| 21:49:01 | `Telegram channel READY for owner alerts (bot token + chat id resolved; TASK-SEN-022 startup self-check).` | Telegram startup self-check — **PASS** (names the task) |
| 21:49:24 | `Application startup complete.` | boot completed — PASS |

CRITICAL count in the journal since boot: **0** (the pass case logs INFO readiness; the CRITICAL banner is the failure case).

### 2b. `/health` — 200, observed 2026-12-01T16:34:18Z (22:04:18 IST) and re-confirmed 2026-12-01T16:44:50Z (22:14:50 IST)

```json
{"status":"ok","service":"sentinel","evidence_class":"process_liveness","security_engine":"active","version":"1.0.0","environment":"production","kill_switch_active":false,"audit_chain_valid":true,"audit_chain_entries":251,"audit_chain_vacuous":false,"audit_durable":true,"audit_persistence_evidence":"durable_store_configured"}
```

Audit chain: 248 after the P22-99 approval legs (21:20 IST) → **251** (seq 249–251 are `TLS_CERT_ALERT` daemon entries) — the chain is live and survived the 21:47 restart intact.

### 2c. `/ready` — 200, `READY: true`, observed 2026-12-01T16:34:20Z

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

- `Sentinel/sentinel/config/telegram_self_check.py` exists in the live checkout (md5 7f4734dcf8ba11a16c94b760837929f4 = live main `ddf4fccb`).
- `Sentinel/sentinel/apps/api/main.py:57` imports `verify_telegram_channel_at_startup`; `:158` calls it in `lifespan()` — the running service executes the self-check at boot, and the boot log line above is its output. (P22-24 recorded :55/:158 on the older checkout; the import shifted two lines, the call site is unchanged.)

## 3. Backup manifest — verified against the live fleet backup (all PASS)

Backup root `/var/backups/friday-universe/`; newest backup dir **`20261201T210728Z`**, `created_at` **2026-12-01T15:37:28Z (21:07:28 IST)** — ~57 minutes before the probe (manifest `task: TASK-INF-003`).

### 3a. `manifest.json` (read directly)

- `complete: true`, `failed_agents: []`
- `verify: {ok: 201, failed: 0, verified_at: 2026-12-01T15:44:43Z}` (21:14:43 IST — the backup job's own checksum pass, after the dump)
- `requested_agents`: all 10 — FRIDAY, INFERENCE, MEMORA, STRATEX, FUTURIS, INTELX, FORGE, SENTINEL, CORTEX, VYRALX
- `agents` (table counts): FRIDAY 26, INFERENCE 9, MEMORA 16, STRATEX 4, FUTURIS 13, INTELX 22, FORGE 7, SENTINEL 15, CORTEX 17, VYRALX 10 — **139 tables, all 10 requested agents present, none with 0 tables**
- `configs`: 52 files; `agent_envs`: **10** (all ten agents)
- Completeness per the SEN-022 rules: flag true + no failed agents + every requested agent present + every agent ≥1 table → **complete**. (Vs P22-24 earlier today: 140 tables incl. VYRALX_MEDIA 1; this manifest carries exactly the 10 requested agents / 139 tables — the media set is unified separately, see §4. Manifest `verify.ok` 201 here vs 56,701 in P22-24 — scope/count differs between backup revisions; unit not asserted, see §4.)

### 3b. Freshness (`check_backup_freshness.py --json`, checked 2026-12-01T16:35:55Z)

```json
{"root":"/var/backups/friday-universe","status":"ok","last_success_at":"2026-12-01T15:37:28Z","age_hours":0.97,"latest_attempt_at":"2026-12-01T15:37:28Z","latest_attempt_complete":true,"complete_backups":4,"max_age_hours":120.0}
```

### 3c. Independent `--verify` (checksum re-check, same newest dir)

`[VERIFY] 201 files OK, 0 failed — backup /var/backups/friday-universe/20261201T210728Z complete`. Run detached on Server 1 (started ~22:08 IST, log `/tmp/p22111_verify.log`, completed within the probe window). This is a fresh checksum pass, not the manifest's own `verify` block — the two agree exactly (201 / 0 both).

## 4. Notes / quirks (recorded, not blockers)

- **Transient unresponsiveness ~22:06–22:14 IST:** `/health` and `/ready` stopped answering within 45s (HTTP 000) while the process sat in D-state under host load ~13 (956 MB VM; a REL-096 backup-unify job was concurrently rsyncing/finalizing on the same host — observed in `ps`, not started by this task). No restart was issued by this task. The service recovered on its own: at 22:14:50 IST `/health` returned 200 in 0.49s (same MainPID 736466, chain still 251/valid) and authenticated `GET /approvals/pending` returned `[]` HTTP 200. Recorded as a live-load condition for the coordinator; the startup gates (§2) had already passed at boot and `/ready` 7/7 was captured at 22:04 IST before the stall.
- **No `fleet_state` key in this manifest revision:** keys are `agent_envs, agents, complete, configs, created_at, failed_agents, requested_agents, root, task, verify`. P22-24's manifest carried `fleet_state: complete: true`. The fleet-state bundle is handled by the separate REL-096 unify flow (observed running); whether the key's absence is intended is a coordinator/backup-owner matter, not judged here. The SEN-022 completeness rules above do not depend on it.
- **Backup dir names use IST wall time with a `Z` suffix** (SEN-022 §4, still true): dir names are local time, not UTC. The freshness script reads mtimes, not names.
- **Manifest is root-only**: direct read without `sudo` fails; all manifest reads above ran under `sudo`. The freshness script likewise.
- **Unit name**: the service is `Sentinel.service` (capital S); lowercase `sentinel` lookup returns inactive — probe-name artifact, no outage.
- **Deployed checkout is one merge behind live main** (`dbe5a2da` vs `ddf4fccb`, the #2897 merge): the five surveyed files are byte-identical between the two, so the self-check code that ran is the code on live main. The deploy lag itself is a coordinator matter, not this task's.

## 5. Five states

- implemented YES (Nov 22, PR #1378; live-proven this run) / tested YES (live gates + manifest, this run) / merged NO (this work PR open) / deployed N/A (no code change in this PR; the live service already runs the code) / production-verified YES (live leg done, §2–§3).

## 6. Next

- Paired verification (coordinator names) + merge; board flip rides the coordinator board PR (P22-111 is hub-assigned; board record lands with tomorrow's consolidated board PR per WATCH447 §5/§7). No further implementation is owed: both acceptance bullets are satisfied by this live leg. Queue next per WATCH447 §4: P22-115 (VyralX candidate pool run 34), then P22-113 (VyralX renders 821/825 QA re-verification; skip per blocked-head rule if the re-render has not landed when reached).

— Muse TP10
