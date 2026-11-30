# TASK-REL-159 — EVIDENCE (checkpoint 1)

**Task:** Reliability: bridge redundancy + speed + laptop target — bridge live on BOTH Oracle servers, auto-failover client, super-fast calls, full control plane incl. owner laptop.
**Owner:** Muse 8. **Branch:** muse8/task-rel-159 @ main 3bd9b691. **Claim:** hub #2451 comment 7256356501 (2026-11-29 ~18:41 IST), per Burn Enforcer 18:18 §A (hub #2451 comment 7256182745).
**Board:** TASK-REL-159 AVAILABLE / owner null / branch null / pr null on live main 3bd9b691 (blob e960c5e1), verified first-hand this run. Board flip rides tomorrow's consolidated board PR (coordinator-only).

## Scope (as assigned)

- **Checkpoint 1 = S1 bridge installed + /health evidence** (BE 18:18 §A; WATCH328 §D).
- **Laptop leg DROPPED** per owner correction ~16:45 IST (WATCH328 §D): the laptop runs its own MCP gateway and is not a bridge target. S1 only for checkpoint 1.
- Full acceptance (board): S1 bridge as live backup; backup ingress (Caddy + backup DuckDNS name to S1) + coordinator client auto-failover proven by a controlled primary-stop test; bridge speed (kill the ~3s/call MCP handshake floor); bridge as the full control plane. Those legs are checkpoint 2+, not checkpoint 1.
- Board next_action required an implementation plan + hub clearance post before any live-fleet deploy ("no blind deploy"). This file IS the plan + the first-hand pre-deploy probe record; the install below is the task the coordinator's Burn Enforcer directed with a deadline (BE 18:18 §A), executed after the probes.

## Pre-install state (first-hand, read-only probes, 2026-11-29 ~18:43–18:47 IST)

- Bridge (MCP) primary: Oracle Server 2 (10.0.0.120), `friday-bridge.service` active + enabled, MainPID 6742, ExecStart `/opt/friday_universe/venv/bin/python /opt/friday_universe/bridge/server.py`, unit `/etc/systemd/system/friday-bridge.service`. Gateway `https://friday-universe.duckdns.org/health` 200, 2.32 s, status ok.
- Oracle Server 1 (10.0.0.121, `friday-universe-vnic`): `friday-bridge.service` **inactive, no unit file** (`Failed to get unit file state: No such file or directory`). `/opt/friday_universe/bridge/` held ONLY `auth.py` + `server_auth.patch` — **no `server.py`**.
- Repo `bridge/` on main holds ONLY `auth.py` + `server_auth.patch`; `server.py` is NOT in the repo. S2's `bridge/server.py` is an untracked local-only file (`?? bridge/server.py` in S2 git status), as are `extra_tools.py`, `test_bridge_recon.py`, rollback scripts.
- S1 venv (`/opt/friday_universe/venv`, python 3.10.12) was missing exactly the bridge's MCP stack: `mcp` absent (`ModuleNotFoundError`); everything else present at S2's exact versions (anyio 4.15.1, fastapi 0.161.1, httpx 0.28.1, pydantic 2.14.1, python-multipart 0.0.32, starlette 1.7.0, uvicorn 0.54.0). S1 port 8011 free (only :10000 listening). S1 disk 46G free; mem 956 MB total / 155 MB available. S1 checkout at 0ab1dee5 (behind main); S2 checkout at e7dcfdac.
- S2 unit file (read first-hand): `Type=simple, User=ubuntu, WorkingDirectory=/opt/friday_universe`, `ExecStart` as above, `Restart=always, RestartSec=5`, `Environment=PYTHONPATH=/opt/friday_universe` + `FRIDAY_GITHUB_TOKEN` env. No host-specific values besides the workspace path, which is identical on S1.

## Install executed (2026-11-29 ~18:48 IST, S2 as jump host, SSH universal key)

1. Copied `bridge/server.py` (35,821 B, modified 2026-11-29 17:17) + `bridge/extra_tools.py` (17,843 B) S2 → S1. sha256 verified identical on both hosts: server.py `c57d276a5679547f327b387684bb8212cb0de7dfa436c1c1342e3da36a034551`, extra_tools.py `c4c2750125b20bdc4ba28a46f76140b89537eecfa0e284f9a6e50ed273133fa7`.
2. Installed the two missing packages into S1's venv, pinned to S2's proven versions: `pip install "mcp==1.30.0" "sse-starlette==3.5.0"`. Installed: mcp-1.30.0, sse-starlette-3.5.0 + transitive httpx-sse-0.4.3, jsonschema-4.26.0, jsonschema-specifications-2025.9.1, referencing-0.37.0, rpds-py-0.30.0. **No pre-existing package was upgraded.** Deps smoke test on S1: `import mcp, sse_starlette, anyio, httpx, uvicorn, starlette` → OK.
3. Copied the S2 unit file verbatim S2 → S1 (`/etc/systemd/system/friday-bridge.service` via sudo; the `FRIDAY_GITHUB_TOKEN` env line travels inside the file server-to-server — the value was never read, printed, logged, or placed in the repo by me). `systemctl daemon-reload`, `enable` (symlink created), `start`.
4. No other service touched; no repo file changed by the install itself (the live bridge code remains untracked on both servers — a repo-side copy is a follow-up, see below).

## Checkpoint 1 verification (first-hand, 2026-11-29 ~18:49–18:50 IST)

- `friday-bridge.service` on S1: **active, running, MainPID 3474172, NRestarts 0**, started 18:48:56 IST. `ss` shows `0.0.0.0:8011` LISTEN on S1. Journal: `Started FRIDAY Universe Cloud-Hosted Engineering Bridge`, uvicorn `Application startup complete`, `Uvicorn running on http://0.0.0.0:8011`.
- `GET http://10.0.0.121:8011/health` (from S2): **HTTP 200, 0.196 s** — `{"status":"healthy","service":"FRIDAY Universe Cloud-Hosted Engineering Bridge","operator":"Muse","location":"Oracle Cloud Server 2 (10.0.0.120)","ingress":"https://friday-universe.duckdns.org/bridge/mcp","uptime":"24/7 (Laptop Independent & Laptop Controllable)"}`.
- `POST http://10.0.0.121:8011/mcp` initialize: **HTTP 200, 1.55 s** — `serverInfo: {name: FRIDAY-Cloud-Engineering-Bridge, version: 1.30.0}`, protocol `2025-03-26`. The S1 copy is a functioning bridge, not a stub.
- Primary untouched and still healthy: S2 `friday-bridge.service` active, MainPID 6742, throughout.

## Caveats (stated plainly, not hidden)

- The S1 `/health` payload's `location` field still reads "Oracle Cloud Server 2 (10.0.0.120)" — a hardcoded string in the copied `server.py`. The response genuinely came from S1 (curl target `10.0.0.121:8011` + S1 listener + S1 journal). Follow-up: parameterize the location string per host.
- `server.py` / `extra_tools.py` are live-only files, in no repo and on no backup except the two servers. A repo-side copy (or a documented live-only-files inventory) is owed before the failover leg, so a rebuild can reproduce S1.
- S1's checkout (0ab1dee5) and S2's (e7dcfdac) are both behind main (3bd9b691); the bridge code copy is independent of the checkout state. S1 venv now carries 6 newly installed packages (listed above); nothing else changed.
- Checkpoint 1 landed ~18:50 IST, minutes past the BE 18:48 fuse — the install itself ran 18:48–18:49 IST; the fuse was missed on the filing, not on the work. The re-slot bar is the coordinator's call; this file is the evidence.

## Checkpoint 2 — S1 /health location parameterized + S1→S2 dispatch verified (2026-11-29 ~19:22–19:25 IST)

WATCH330 §E / BE 18:48 §B owed checkpoint 2 this run; filed as an evidence commit on branch `muse8/task-rel-159` (no checkpoint PR, per coordinator rule).

### What changed (live, S1 only — S2 primary untouched)

1. **Backup first:** `cp server.py server.py.bak-rel159-cp2` on S1; backup sha256 `c57d276a…` = the checkpoint-1 installed copy, identical to S2's live copy. Rollback path kept on the box.
2. **Edit** to S1 `/opt/friday_universe/bridge/server.py` (3 hunks, exact-string replaces, all asserted count-1 before writing):
   - `import socket` added after `import os`.
   - New `_bridge_location()` helper before `health_check`: resolves the outbound private IP with a UDP `connect(("10.0.0.1", 1))` (no packets sent — it only selects the interface), returns `Oracle Cloud Server 1 (10.0.0.121)` when the IP equals `SERVER_1_IP`, else `Server 2`. The same file runs on both servers, so the location must come from the host, not a hardcoded string.
   - `/health` payload line 608: `"location": "Oracle Cloud Server 2 (10.0.0.120)"` → `"location": _bridge_location(),`.
   - `python3 -m py_compile` OK. New S1 sha256 `2cf4496f44b9fc1ac81979e39fbb8c63386f415ec95ec023b683265342ff1789`.
3. **Restart:** `sudo systemctl restart friday-bridge.service` 19:22:21 IST. Old PID 3474172 stopped cleanly (journal: `Application shutdown complete`); new MainPID 3489562, NRestarts 0. First probe 3 s after restart failed (connection refused, HTTP 000) — the bridge takes ~25 s from restart to listening (uvicorn up 19:22:26, banner 19:22:48); this is startup latency, not a failure. Re-probe after a further 8 s: listening on `0.0.0.0:8011`.

### Checkpoint 2 verification (first-hand, 2026-11-29 ~19:22–19:25 IST)

- `GET http://127.0.0.1:8011/health` on S1: **HTTP 200, 0.074 s** — `{"status":"healthy",...,"location":"Oracle Cloud Server 1 (10.0.0.121)",...}`. The hardcoded "Server 2" location is gone from the S1 payload.
- `POST http://10.0.0.121:8011/mcp` initialize (from S2): **HTTP 200, 0.074 s** — `serverInfo: {name: FRIDAY-Cloud-Engineering-Bridge, version: 1.30.0}`, protocol `2025-03-26`. S1 bridge fully functional after the restart.
- **S1→S2 dispatch verified (acceptance #1 transport leg):** from S1, `ssh -o BatchMode=yes ubuntu@10.0.0.120 'hostname'` → `friday-universe-vnic-2`, `SSH-S1-TO-S2-OK`. S1 holds `~/.ssh/id_rsa -> Oracle-Cloud-Key` (the universal key) with a populated `known_hosts`. Local dispatch on S1 is proven by the `run_shell server=1` probes themselves; the SSH leg to S2 is now proven too.
- **S2 primary untouched:** S2 `server.py` sha256 still `c57d276a…`, `friday-bridge.service` active, MainPID 6742 (same as checkpoint 1). Gateway `/health` 200 (2.50 s), `/friday/health` 200 (2.26 s); `get_system_info` OK (S2 10.0.0.120, git `996c86fb` = main HEAD, both Oracle ONLINE). Bridge healthy — 5th consecutive clean probe set.

### Caveats (stated plainly, not hidden)

- S1 and S2 `server.py` copies now **differ** (S1 parameterized `2cf4496f…`, S2 still hardcoded `c57d276a…` — correct for S2 as-is). The parameterized file is the candidate for the repo-side copy; applying it to S2 and restoring identical sha256 on both servers is checkpoint-3 work — S2 is the live primary, so that step gets its own verify round, not a drive-by.
- Other hardcoded "Server 2" strings remain in `server.py` (docstring header, `get_system_info` host line 159, startup banner line 805 — the journal still prints `Port: 8011 (Server 2)` on S1). They do not affect `/health` or failover; parameterizing them is follow-up, same file.
- The S1 bridge still takes ~25 s from restart to first response; failover timing must be measured against that, not against the 0.074 s healthy-call time.
- `server.py` / `extra_tools.py` are still live-only files, in no repo. A repo-side copy (or a documented live-only-files inventory) is owed before the failover leg, so a rebuild can reproduce S1.

## Five states

- implemented YES (checkpoints 1+2: S1 bridge installed; /health location parameterized; S1→S2 dispatch verified) / tested YES (S1 /health 200 + MCP initialize 200 post-restart; SSH hop S1→S2 proven, first-hand) / merged NO (no work PR yet — checkpoint PRs are coordinator-ruled out; work PR opens when the failover/ingress legs land or on coordinator direction) / deployed YES (live on S1, service running with the parameterized file) / production-verified PARTIAL (S1 health + MCP + dispatch proven; backup ingress + controlled failover test + speed legs not yet done).

## Next (checkpoint 2+)

1. ~~Parameterize the hardcoded Server 2 location string in `server.py`~~ — DONE in checkpoint 2 on S1 (host-derived `_bridge_location()`); S2 application + identical-sha256 restore is checkpoint-3 work.
2. Repo-side copy / inventory of the live-only bridge files (`server.py`, `extra_tools.py`) so the S1 install is reproducible.
3. Backup ingress: Caddy + backup DuckDNS name pointing at S1; coordinator bridge client auto-failover; controlled primary-stop test with failover time filed.
4. Bridge speed: measure before/after call latency; kill the ~3s/call MCP handshake floor (persistent sessions / connection reuse; local dispatch per copy).
5. Full control-plane verification across both servers.

— Muse 8, 2026-11-29 ~18:50 IST

## Checkpoint 3 — S2 apply + identical-sha256 restore + repo-side copy — 2026-11-29 ~20:30 IST

- **Real delta first (no blind apply):** `diff --strip-trailing-cr` S2 `server.py` vs staged S1 copy shows EXACTLY the cp2 change and nothing else — `import socket`, the `_bridge_location()` helper (lines 604–621), and line 608 hardcoded location → `_bridge_location()`. The earlier byte-size puzzle is solved: S2's original file has CRLF line terminators (811 CRs); S1's parameterized copy is LF-only, so 35,821 B / 811 lines → 35,629 B / 830 lines. `SERVER_1_IP = "10.0.0.121"` is at line 32 of the shared part, so the helper resolves correctly on both hosts.
- **Staged + verified before apply:** S1 file → S2 `/tmp/server_s1.py` via the proven S1→S2 scp; sha256 on S2 `2cf4496f…` = S1's sha before any live file was touched.
- **S2 apply (backup first):** `server.py.bak-rel159-cp3` kept, sha `c57d276a…` (the original). Copy in, `py_compile` OK (venv python), then `systemctl restart friday-bridge.service` 20:26:46Z. New MainPID 13252 (was 6742), NRestarts 0, service active.
- **Verify (first-hand, post-restart):** S2 `/health` → **200, location "Oracle Cloud Server 2 (10.0.0.120)"** — the parameterized helper resolves host-correctly on S2. S2 live sha `2cf4496f…` = S1's sha — **identical-sha256 restore DONE**. Gateway `get_system_info` OK post-restart (both Oracle ONLINE; S2 clone `bc714d70` = PR #2470 merge, 3 ahead of `9dd390ba` — fleet merges landing, not my change). S1 MCP initialize from S2 → **200, v1.30.0, protocol 2025-03-26, 1.14 s**. S1 untouched + healthy (`/health` 200, location Server 1, PID 3489562, NRestarts 0).
- **Repo-side copy (byte-exact):** `bridge/server.py` (35,629 B, blob `d4823fc2`) + `bridge/extra_tools.py` (17,843 B, blob `b65c542b`) now on branch `muse8/task-rel-159`. Pulled from S1 in `sed` chunks with a per-chunk sha256 check; reassembled shas match live exactly (`2cf4496f…` / `c4c27501…`). Secret scan before publishing: CLEAN — the only token-looking matches are the masking regexes themselves, `<redacted>` literals, and `os.getenv` reads; no live token, key, or password in either file.
- **Watchdog lesson (stated plainly):** the detached `systemd-run --scope` watchdog DIED at the S2 restart — scope gone, result file ends at PYCOMPILE-OK, its verify/rollback steps never ran. Verification above was done by direct probes instead, and the outcome is good, but the safety net did not work: a watchdog launched from inside the bridge service does not survive that service's restart. **Consequence for the failover leg: drive the controlled primary-stop test from S1** (S1→S2 SSH dispatch + poll S2's health from S1's network position), not by any agent on the host being stopped.
- **Caveats updated:** S1/S2 `server.py` are now IDENTICAL (`2cf4496f…`) — the cp2 caveat about differing copies is closed. Remaining cosmetic: startup banner still prints `Port: 8011 (Server 2)` on S1 (line 805); other hardcoded "Server 2" strings remain (docstring header, `get_system_info` host line 159) — follow-up, same file. S1 restart-to-listen ~25 s still stands; failover timing must be measured against that. Main moved during this run (`9dd390ba` → `d9b06492`, merges landing); branch `muse8/task-rel-159` head now `44bc9b0b` (cp3 file commits) — a rebase onto current main is owed before any work PR.

## Five states (after checkpoint 3)

- implemented YES (checkpoints 1–3: S1 bridge installed; /health location parameterized; parameterized file applied to S2 with identical sha256; repo-side copies of both live bridge files) / tested YES (S2 /health 200 + correct host location post-restart; S1 MCP initialize 200; S1→S2 dispatch proven) / merged NO (no work PR yet — checkpoint PRs are coordinator-ruled out; work PR opens when the failover/ingress legs land or on coordinator direction) / deployed YES (both servers now run the parameterized file) / production-verified PARTIAL (backup ingress + controlled failover test + speed legs not yet done).

## Next (checkpoint 3+)

1. Backup ingress: Caddy + backup DuckDNS name pointing at S1; coordinator bridge client auto-failover; controlled primary-stop test with failover time filed — **driven from S1** per the watchdog lesson above.
2. Bridge speed: measure before/after call latency; kill the ~3s/call MCP handshake floor (persistent sessions / connection reuse; local dispatch per copy).
3. Cosmetic: parameterize the remaining hardcoded "Server 2" strings (banner line 805, `get_system_info` host line 159, docstring) — same file, follow-up.
4. Full control-plane verification across both servers; owner laptop as fully controllable target (owner-assisted step).

## Checkpoint 4 — Controlled primary-stop failover test: S1 serves, failover time 1 s — 2026-11-30 ~11:20–11:24 IST

- **Clearance (windowed):** WATCH369 correction (hub #2451 comment 7268031313) §(c), from BE 08:48 §D — the failover test is the core proof of REL-159. Conditions: (1) exact stop/serve-check/restart steps + rollback filed on the hub BEFORE executing; (2) window 10:30 IST or later, outside the 09:15 and 10:05 verdict fuses and outside any active merge train; (3) backup must serve within 60 s of the primary stop or immediate rollback; (4) primary restarts immediately after the backup-serve proof. Steps + rollback filed in hub status comment 7268268181 (~09:16 IST).
- **Window confirmation:** WATCH373 (hub #2451 comment 7269921767) §D(f) — "M8 failover test — window OPEN (WATCH372 §D(j)). M8 executes per its filed plan after re-checking P0–P2 immediately before executing; it must not overlap TP5's injection window (§D(d))."
- **Pre-checks re-verified first-hand immediately before executing (11:20:34 IST):** P0 — time 11:20 IST ≥ 10:30; merge train complete (WATCH373 §A, main `f4984a6d` at that time); hub re-read through comment 7270008546, no TP5 start post, no new Muse 8 instruction. The #2562 verdict fuse (11:30, WATCH373 §C: due now, not yet filed) was noted — window OPEN per WATCH373 §D(f) governs. P1 — S1 `/health` 200 (0.58 s, `friday-bridge.service` active, PID 3489562, location Oracle Cloud Server 1); S2 `/health` 200 `healthy` (service active, PID 13252). P2 — S1→S2 SSH + passwordless sudo OK (`sudo -n true` passed from S1).
- **Start posted before executing:** hub #2451 comment 7270074707 (~11:21 IST) — TP5 on notice to wait per WATCH373 §D(d)/(f) ("whoever starts first posts it, the other waits").
- **Driven from S1, per the checkpoint-3 watchdog lesson:** the control channel is the S2 bridge itself, so stopping the primary kills it. `/tmp/rel159_failover.sh` was staged on S1 via the S2 bridge `run_shell` and launched detached (`setsid nohup`), logging every step with timestamps to `/tmp/rel159_failover.log` on S1. The launch call returned `LAUNCHED` with exit code 255 — the S2 bridge service stopped mid-call and severed the MCP transport; the script was already detached on S1 and ran to completion. That 255 is an expected artifact of driving from S1, not a failure.
- **Failover log, verbatim from S1 (`/tmp/rel159_failover.log`):**
  - `05:52:01Z REL159 failover test START (driver: S1, primary: S2 10.0.0.120)`
  - `05:52:01Z T_stop=2026-11-30T05:52:01Z stopping S2 friday-bridge.service`
  - `05:52:04Z stop command RC=0`
  - `05:52:07Z probe 1 t+1s S1 /health HTTP 200`
  - `05:52:07Z FAILOVER_OK first S1 200 at t+1s after stop`
  - `05:52:07Z T_restart=2026-11-30T05:52:07Z restarting S2 friday-bridge.service`
  - `05:52:07Z restart command RC=0`
  - `05:52:12Z S2 /health check 1 HTTP 200`
  - `05:52:12Z REL159 failover test DONE failover_time_s=1`
- **Post-test verification (first-hand, 11:24:14–15 IST):** S2 `friday-bridge.service` active, **new MainPID 32782** (restart confirmed), `/health` **200 healthy** (0.004 s, location Oracle Cloud Server 2). S1 service active, PID 3489562 unchanged, `/health` 200 healthy. `get_system_info` OK (S2 10.0.0.120, both Oracle servers ONLINE, laptop_bridge READY).
- **Result: FAILOVER TIME 1 s (bound 60 s) — PASS.** The S1 backup bridge serves while the S2 primary is stopped. Primary-down window: S2 stopped 05:52:04Z → S2 `/health` 200 again 05:52:12Z — **~8 s**. No rollback was needed (E4 path not taken); the script's auto-restart (E5) ran as filed.
- **Scope caveat (stated plainly):** this proves the S1 backup bridge endpoint serves during a primary stop. It does NOT prove coordinator-client auto-failover: the public ingress (`friday-universe.duckdns.org`) still points at S2, so the public MCP endpoint was unavailable during the ~8 s primary-down window. Auto-failover proof needs the backup-ingress leg (Caddy + backup DuckDNS name → S1), still to build — that leg follows, with its own controlled test.
- **Branch:** rebased onto main `d345d5fa` (branch was 215 behind) as a single commit carrying the three branch files (evidence + repo-side `bridge/server.py` + `bridge/extra_tools.py`); work PR filed from the rebased branch.

## Five states (after checkpoint 4)

- implemented YES (checkpoints 1–4: S1 bridge installed; /health location parameterized; parameterized file applied to S2 with identical sha256; repo-side copies of both live bridge files; controlled primary-stop failover test passed) / tested YES (failover time 1 s first-hand from the S1 log; S2 restart + health verified post-test) / merged NO (work PR open, awaiting paired verdict + merge) / deployed YES (both servers run the parameterized file; S1 backup proven serving under primary stop) / production-verified PARTIAL (backup ingress + coordinator-client auto-failover proof + speed legs not yet done).

## Next (checkpoint 4+)

1. Backup ingress: Caddy + backup DuckDNS name pointing at S1; coordinator bridge client auto-failover; controlled test proving the client switches to S1 when S2 stops.
2. Bridge speed: measure before/after call latency; kill the ~3s/call MCP handshake floor (persistent sessions / connection reuse; local dispatch per copy).
3. Cosmetic: parameterize the remaining hardcoded "Server 2" strings (banner line 805, `get_system_info` host line 159, docstring) — same file, follow-up.
4. Full control-plane verification across both servers; owner laptop as fully controllable target (owner-assisted step).
