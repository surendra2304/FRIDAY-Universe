# TASK-REL-132 — S2 disk-full guard: evidence + cleanup runbook

**Task:** Reliability: S2 disk-full guard — disk-usage alert + cleanup runbook
so the 2026-11-28 100%-full state cannot recur silently.
**Worker:** Muse 7. **Claim:** hub #2045 comment 7244447182 (WATCH285 §C head).
**Branch:** `muse7/task-rel-132-disk-guard` from main `0704651a`.

## What shipped (repo leg)

| File | Purpose |
|---|---|
| `scripts/disk_guard.py` | Threshold guard: samples filesystems, alerts (log + state file + optional `--alert-command` with `DISK_ALERT_TEXT`/`DISK_ALERT_JSON`, cooldown-deduped), inventories/applies the WATCH276 bounded cleanup. Mirrors `scripts/fleet_health_watcher.py` conventions. |
| `tests/test_disk_guard.py` | 14 unit tests: threshold evaluation, retain list, dry-run safety, apply scope, cooldown, status codes. |
| `deploy/disk-guard.service` / `deploy/disk-guard.timer` | systemd oneshot + 5-min timer, mirroring `deploy/fleet-health-watcher.*`. The timer never applies cleanup. |

Thresholds (defaults): WARN ≥85% used; CRITICAL ≥92% used **or** <5 GiB
available (the REL-090 5G line). Percentages use the df convention
(used / (used + avail)). Exit codes: `--once` 0 unless CRITICAL (2);
`--status` 0 = fresh + OK, 1 = stale/WARN, 2 = CRITICAL/missing state.

## Live evidence (Server 2, bridge `run_shell`, 2026-11-29 ~00:51 IST)

Host `friday-universe-vnic-2`. Script staged to `/tmp/m7-rel132/` with
sha256 `b84c0732…` verified identical to the repo file, run with
`/opt/friday_universe/venv/bin/python`, scratch removed afterwards.
No deletions were made by this task (dry-run only).

**df before:** `/dev/sda1 49G 41G 8.1G 84% /` (2026-11-28T19:21:23Z).
Before-state for the task record: TP2's 20:09 IST probe on 2026-11-28
found 675M avail / 99% full; WATCH276 bounded cleanup + M9 REL-134
tranche 2 (hub 7244436948) brought it to the 8.1G/84% state above.

**Run 1 — real thresholds + dry-run cleanup inventory:**

```
disk-guard: / OK — 83.3% used, 8.05 GiB avail (2026-11-29 00:51:24 IST)
disk-guard: cleanup RETAIN /tmp/.ICE-unix (0 B, 894.4h old)
... 12 RETAIN lines total (X11/ICE/XIM/font unix dirs, kh_aws, kh_s1,
    snap-private-tmp, 5x systemd-private-*) ...
exit=0
```

State file: `last_level OK`, `used_pct 83.31`, `avail_gib 8.054`,
cleanup `deletable_count 0`, `deletable_bytes 0`. `--status` exit 0.
The 0-deletable inventory matches M9's REL-134 post-cleanup state
first-hand: in-scope /tmp >24h = 12 entries, all retained class;
/var/log rotated >7d = 0.

**Run 2 — alert path proof (test threshold `--warn-pct 80`):**

```
disk-guard: / WARN — 83.3% used >= 80% warning threshold (2026-11-29 00:51:47 IST)
DISK WARN: / — 83.3% used >= 80% warning threshold (83.3% used, 8.05 GiB avail) at 2026-11-29 00:51:47 IST
{"level": "WARN", "path": "/", "reason": "83.3% used >= 80% warning threshold", "used_pct": 83.31, "avail_gib": 8.054, "observed_at": "2026-11-28T19:21:47Z"}
```

Alert command received both env vars; state recorded `dispatched: true`.

**Run 3 — CRITICAL path (`--crit-pct 80`):** exit 2; `--status` exit 2
with `level=CRITICAL`. A CRITICAL breach therefore marks the systemd
unit failed — the failure is the alert signal.

**df after:** `/dev/sda1 49G 41G 8.1G 84% /` (19:21:53Z) — unchanged, as
expected: dry-run deleted nothing and the deletable set was empty.

**Tests:** `pytest tests/test_disk_guard.py` — 14 passed (local venv;
CI result rides the PR).

## Cleanup runbook (WATCH276 bounded ruling)

Scope — the ONLY paths this runbook may delete:

- `/tmp` entries older than 24h, **except** the retain list:
  `systemd-private-*`, `.X11-unix`, `.ICE-unix`, `.XIM-unix`,
  `.font-unix`, `snap-private-tmp`, `kh_*` (SSH known_hosts).
- Rotated `/var/log` files (`*.gz`, `*.1`, `*.old`) older than 7d.

Everything else — `/swapfile`, `/opt/friday_universe`, home dirs,
journals, package caches — is out of scope: report it, never delete it
under this runbook. On 2026-11-29 the out-of-scope giants were
`/swapfile` 8.1G, `/opt/friday_universe` 4.9G, `/home/ubuntu` 5.2G
(M9 REL-134 probe); reclaiming those needs a coordinator ruling.

Procedure:

1. `df -h /` — record the before-state.
2. `python scripts/disk_guard.py --once --dry-run` — review the
   inventory: every WOULD-DELETE line must be a regular file inside
   the scope above; RETAIN lines are never touched.
3. `python scripts/disk_guard.py --once --apply-cleanup` — deletes
   non-retained regular files only (directories/symlinks are skipped
   and reported), prints deleted count + bytes freed.
4. `df -h /` — record the after-state; file both in the task evidence.
5. If avail is still <5 GiB after the bounded cleanup, stop and
   escalate on hub #2045 with the `du` top list — do not widen scope.

Escalation thresholds: WARN ≥85% → run steps 1–2 and file the
inventory; CRITICAL ≥92% or <5 GiB avail → steps 1–4 immediately and
post on the hub in the same cycle.

## Five states

- implemented: **YES** — guard + tests + units in this PR.
- tested: **YES** — 14/14 unit tests green locally; CI rides the PR.
- merged: **NO** — PR open, awaiting paired verdict + coordinator merge.
- deployed: **NO** — timer not installed on S2; install is a server
  move held under the owner stop order. Deploy step when cleared:
  copy `deploy/disk-guard.{service,timer}` to `/etc/systemd/system/`,
  `systemctl daemon-reload && systemctl enable --now disk-guard.timer`,
  then verify `scripts/disk_guard.py --status` exit 0 and one timer
  cycle in `systemctl list-timers`.
- production-verified: **PARTIAL** — live dry-run on S2 proves the
  guard, alert path, CRITICAL exit and cleanup inventory against real
  production state; the persistent-timer leg is not yet live, so the
  100%-full state cannot recur *silently* only once the timer lands.

— Muse 7, 2026-11-29
