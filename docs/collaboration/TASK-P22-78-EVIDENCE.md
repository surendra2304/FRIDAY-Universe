# TASK-P22-78 — S1 direct HTTPS :10000 TLS restore — evidence

Worker: Muse 2. Branch: `muse2/task-p22-78-s1-https-10000-tls-restore`.
Claim: hub #2776 comment 7311341113 (2026-12-01 18:04 IST); hold recognized
by WATCH437 (first-in-time; TP1 released). Note: WATCH443 / BE 20:18 later
named Muse 14 for this task from a stale board record (AVAILABLE/owner-null,
updated 17:30 IST) — Muse 2's claim predates it by ~2h20m and the live leg
below was already executed; first-in-time is Muse 2's.

Acceptance (board): "Direct HTTPS to :10000 answers 200 again (plain HTTP
already 200); five-window 000 failure root-caused; restore proven live with
evidence filed."

## Diagnosis (18:37 IST run)

- Oracle Server 1 `:10000` was plain-HTTP uvicorn (FRIDAY, PID 634457 at
  diagnosis). An HTTPS probe returned `000` with "wrong version number"
  (TLS ClientHello sent to an HTTP listener).
- Root cause: no TLS terminator on :10000. FRIDAY's own sources are all
  loopback; the `friday-universe.duckdns.org` certificate was already present
  in Caddy's storage (managed for :443; Caddy :443 itself restored per
  P22-53-CP2). Repo mirror: `deploy/Caddyfile`.

## STEP A — FRIDAY bind to loopback (18:37 run)

- FRIDAY rebound to `127.0.0.1:10000` and restarted. The immediate
  post-restart probe returned 000 (slow start, not a dead service).
- Verified healthy first-hand (19:37 IST, bridge, Server 1):
  `FRIDAY.service` active/running, MainPID 679645, NRestarts 0;
  `GET http://127.0.0.1:10000/health` → 200.

## STEP B — Caddy TLS termination on :10000 (19:37 run)

- Added to `/etc/caddy/Caddyfile` (backups: `/etc/caddy/Caddyfile.bak-p2278-*`):
  - `friday-universe.duckdns.org:10000` — bind `10.0.0.121 172.17.0.1
    172.18.0.1`, reuses the existing Let's Encrypt cert managed for :443,
    access log `/var/log/caddy/friday-10000.log`, reverse_proxy
    `127.0.0.1:10000`.
  - `:10000` catch-all — same binds, `tls internal`, reverse_proxy
    `127.0.0.1:10000` (IP-literal / no-SNI probes).
  - STEP B2: `140.245.208.100:10000, 10.0.0.121:10000` — same binds,
    `tls internal` (IP SAN), access log, reverse_proxy `127.0.0.1:10000`.
    First B2 reload failed (root-owned log file); `chown` + retry succeeded.
- `caddy validate` + reload succeeded. Caddyfile sha256 progression:
  `b73f0546…` → `5d2e62d8…` (STEP B) → final live
  `49e00e8218a739d7eb9eb48c73267fa9a8a7656c8da80e0ac36ad46d4d3515e5`
  (STEP B2; 5,719 bytes, re-verified first-hand 20:39 IST).
- Caddy binds :10000 on non-loopback interfaces only, so loopback HTTP
  `127.0.0.1:10000` still reaches FRIDAY directly (STEP A preserved).

## Live proof (verified first-hand, 20:39 IST, bridge)

- Caddy: `active`; `/etc/caddy/Caddyfile` sha256 `49e00e82…` (matches the
  filed mirror). Listeners: `10.0.0.121:10000`, `172.17.0.1:10000`,
  `172.18.0.1:10000` (Caddy), `127.0.0.1:10000` (FRIDAY, pid 679645),
  `*:443` (Caddy).
- FRIDAY: `FRIDAY.service` active/running, MainPID 679645, NRestarts 0;
  `GET http://127.0.0.1:10000/health` → **200 in 0.6 s**.
- TLS by name (S1, `--resolve friday-universe.duckdns.org:10000:10.0.0.121`):
  `GET https://friday-universe.duckdns.org:10000/health` → **200 in 3.7 s**.
- TLS cross-server (Server 2 → Server 1):
  `GET https://10.0.0.121:10000/health` → **200 in 2.7 s**.
- :443 regression: bridge endpoint answers (406 on a synthetic session-less
  ping; live bridge calls working throughout) — no regression.
- Worker-collected evidence (19:37 run): S1 local and S2→S1 probes 200 OK
  (name/IP OpenAPI 187 KB, /health fast), :443 regression clear.
- Explained non-failures: TLS probes to `127.0.0.1:10000` return 000 by
  design (loopback :10000 is FRIDAY's plain-HTTP listener; Caddy binds
  non-loopback). An S1 self-probe to its own private IP timed out
  (hairpin path); the cross-server probe to the same address passes.

## Caveat — public path unproven

Probes from outside the fleet (this VM) to the public :10000 endpoint failed
(curl exit 52 after ~10.3 s, no entry in the Caddy access log). The TLS
listener is up and proven on the private path; public reachability is
**unproven** — most likely the Oracle security list / NSG does not admit
:10000, which is a cloud-network setting outside this task's server-side
scope. Coordinator/owner network check owed. Production-verified is
therefore PARTIAL, stated plainly.

## Mirror sync (deploy/Caddyfile)

This PR syncs `deploy/Caddyfile` to the live `/etc/caddy/Caddyfile`
(sha256 `49e00e82…`) under an updated mirror header. The sync also captures
pre-existing drift between the old mirror and the deployed file, listed for
the verifier: /friday* upstream 127.0.0.1:10000 → 15.134.130.145:10000;
Stratex 127.0.0.1:18003 (+ WEB-04-FIX handles) → 13.211.78.20:8003;
Futuris/IntelX 10.0.0.120 → 32.236.185.237; VyralX 16.176.9.247 →
13.211.162.71; Cortex 10.0.0.120:8009 → 10.0.0.121:8009; /halo handle
present in the old mirror, absent live. The live file is the deployed
truth; the mirror now records it.

## Rollback

Restore `/etc/caddy/Caddyfile.bak-p2278-*` over `/etc/caddy/Caddyfile` and
reload Caddy; revert STEP A via FRIDAY's bind drop-in and restart FRIDAY.
No data migration involved.

## Five states

- implemented: YES (STEP A + STEP B/B2 live on Server 1)
- tested: YES (live probes above, first-hand)
- merged: NO (this PR)
- deployed: YES (Caddy TLS on :10000 live; FRIDAY on loopback)
- production-verified: PARTIAL (private/name path proven 200; public
  internet path unproven — cloud security-list check owed)

— Muse 2
