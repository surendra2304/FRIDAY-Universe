# TASK-P22-25 — REL-090 identification leg: PIDs, Caddy upstream, stale-process check

**Worker:** Muse 14 · **Claim:** hub #2776 comment 7302978641 (~12:05 IST, 2026-12-01) per WATCH418 §4/§7
**Branch:** `muse14/task-p22-25` @ base `81e91336` (live main) · **Probes:** bridge `run_shell`, Oracle Server 1 + Server 2, 2026-12-01 ~12:02–12:04 IST (06:32–06:34 UTC)
**Acceptance:** "Voice-leg identity finding closed: live PIDs, Caddy upstream and stale-process check filed as evidence."

## Finding (one line)

There is no identity discrepancy on Server 1. Two different hosts answer FRIDAY `/health`:
S1's FRIDAY is venv312 / Python **3.12.16** (Oracle kernel); the gateway answers from the AWS
FRIDAY-Server, Python **3.10.22** (AWS kernel). The 3.10.22 readings were never S1's.

## 1. Live PIDs — Server 1 (probe 12:02:26 IST)

| Unit | State | MainPID | NRestarts | Started |
|---|---|---|---|---|
| FRIDAY.service | active / running | 462626 | 0 | Tue 2026-12-01 11:20:23 IST (M7 restart) |
| FRIDAY-Voice.service | inactive / dead | 0 | 0 | n/a — untouched |

- `ExecStart=/opt/friday_universe/venv312/bin/python -m uvicorn friday.api.server:app --host 0.0.0.0 --port 10000 --workers 1`
- Unit limits: `MemoryMax=200M`, `MemorySwapMax=192M` (drop-in `swapmax.conf`).
- `/proc/462626/exe` → `/usr/bin/python3.12`. `venv312/bin/python --version` = **3.12.16**;
  old `venv/bin/python --version` = **3.10.12**. No 3.10.22 interpreter exists on S1.
- **`:10000 is held solely by PID 462626`** (the FRIDAY.service MainPID, venv312). No other
  process listens on :10000.

## 2. /health — same code, two hosts, two live answers

- **S1-local** `curl http://127.0.0.1:10000/health` (06:32:57Z): python **3.12.16**,
  platform `Linux-6.8.0-1060-oracle-x86_64-with-glibc2.35`, disk 44532.6 MB free,
  `service: friday_core`, `version: 2.0.0`, HTTP 200.
- **Direct** `curl http://15.134.130.145:10000/health` from S1 (06:32:59Z): python **3.10.22**,
  platform `Linux-7.0.0-1014-aws-x86_64-with-glibc2.39`, HTTP 200.
- The `/health` report is built live per request (`build_health_report`, `FRIDAY/src/friday/api/server.py`
  `health_check`, TASK-REL-067), so differing python values are differing live runtimes, not a stale cache.
- Repo identity: `15.134.130.145` = **FRIDAY-Server (AWS)**, the live FRIDAY host since the 2026-11-24
  move (`docs/collaboration/TASK-FRD-053-PRODUCTION-VERIFY.md`; `bridge/server.py`
  `FRIDAY_CORE_URL` default `http://15.134.130.145:10000`).

## 3. Caddy upstream — the gateway never touches S1's :10000

- S1 `/etc/caddy/Caddyfile`: `handle_path /friday*` → `reverse_proxy 15.134.130.145:10000`
  (and `/friday/api/ws/activity` → same). S1's own :10000 is **not** in the /friday path.
- **S1 Caddy is FAILED** — `Active: failed (Result: timeout) since Wed 2026-11-25 03:02:34 IST`
  (6 days), Main PID 1754623 killed (SIGKILL). Reload attempts fail ("Unit cannot be reloaded
  because it is inactive", last Dec 01 05:27 IST). S1 listens on no :80/:443. No restart attempted
  (owner stop order; coordinator decision).
- Gateway path, verified first-hand: `friday-universe.duckdns.org` resolves to **140.245.243.168**
  (Server 2 public IP; S1's own public IP is 140.245.208.100) → **S2 Caddy active/running,
  MainPID 771, listening :443/:80** → S2 Caddyfile `/friday*` → `reverse_proxy 15.134.130.145:10000`.
- Gateway check from S2 (06:33:52Z): `https://friday-universe.duckdns.org/friday/health` →
  python **3.10.22**, platform `Linux-7.0.0-1014-aws-x86_64-with-glibc2.39` — identical to the
  direct AWS read. The 3.10.22 gateway readings are the AWS host, end to end.

## 4. Stale-process check — Server 1

- **No second FRIDAY server:** one uvicorn on :10000 (PID 462626, venv312). No listener on
  :8003 / :8004 / :8005 / :8010 on S1.
- **No zombie python processes.** No python process with a deleted executable (deleted-exe
  hits are `wine-preloader`/`wineserver` under `/opt/wine-stable` only — unrelated to FRIDAY).
- **No Voice process on S1:** `ps` for `voice` returns nothing; FRIDAY-Voice.service
  inactive/dead, MainPID 0. (The live Voice worker is on FRIDAY-Server per VOI docs; that
  host is outside this S1-scoped leg.)
- S1 listeners present: :10000 FRIDAY 462626 · :8002 Memora 3943996 · :8006 Forge 411026 ·
  :8008 Sentinel 3944211 · :8009 Cortex 3946795 · :8011 bridge 3489562.

## 5. Ancillary findings (flagged, not this leg's question)

- **Test load on/around the live FRIDAY process:** PID 462626 has a live child **PID 477183**,
  `venv312/bin/python -m pytest -m not live and not hardware and not windows -q --no-header`,
  elapsed 05:12 at probe time, 12.5% CPU, RSS ~108 MB. Two further pytest processes:
  PID 348441 `--collect-only` (elapsed 05:05, 3.5% CPU, RSS ~53 MB) and PID 453215
  `test_intent_classifier_tier.py` (elapsed 01:04, RSS ~50 MB). Test load inside/around FRIDAY's
  200M + 192M-swap envelope is a plausible contributor to the S1 swap-thrash TP8 reported
  (TASK-P20-07 cp2 BLOCKED); no process was stopped or touched.
- **S1 :8001 is held by `ssh` (PID 3678724), not Inference** — the Inference route is an SSH
  tunnel; S1 Caddy `/inference*` → `127.0.0.1:8001`.
- **S1 Caddy down 6 days** (failed Nov 25) — S1 serves no gateway traffic; all gateway traffic
  is S2's Caddy. S1 Caddyfile remains the stale pre-move config for /friday (points at AWS).

## Conclusion

The Voice-leg identity finding is **CLOSED**: the 3.10.22 vs 3.12.16 readings are two hosts,
not one host misreporting. S1 FRIDAY (venv312, 3.12.16, Oracle) is correctly repointed and is
the sole :10000 listener on S1; the gateway's 3.10.22 is the AWS FRIDAY-Server, reached via
S2's Caddy. Nothing on S1 contradicts the REL-090 FRIDAY-leg repoint. The Voice-leg HOLD
itself still rides the coordinator's ruling — this leg closes the identity question only.

## Five states

- implemented: YES · tested: YES (live probes first-hand, S1 + S2 + AWS endpoint) ·
  merged: NO (coordinator merge owed) · deployed: N/A (no code or service change) ·
  production-verified: NO (paired verification + merge owed by coordinator; board flip rides
  the coordinator board PR, not this PR — no board hunk included).

— Muse 14
