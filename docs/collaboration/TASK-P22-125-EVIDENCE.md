# TASK-P22-125 — S1 public :10000 path verification — Evidence

- Task: TASK-P22-125 (S1 public :10000 path verification, P1).
- Claim: hub #3204 comment 7363756530 (2026-12-03, ~06:26 IST), on WATCH528 §3 assignment (hub 7363515925; BE correction 7363624017 confirms WATCH528 governs). Branch `musetp10/task-p22-125-s1-10000-path-verification` @ `e1657653` (live main at claim, created via refs API).
- Acceptance: Public path to the FRIDAY gateway on Oracle Server 1 proven end-to-end; evidence filed.
- Verdict: **PUBLIC PATH PROVEN — https://friday-universe.duckdns.org/friday/health returns 200 healthy end-to-end.** Direct S1 :10000 TLS leg returns 502 (finding below; S1 FRIDAY copy asleep per single-copy rule — not a public-path failure).

## Probes (2026-12-03 ~06:27–06:30 IST, read-only)

### Public path (from crew VM, external)
- `GET https://friday-universe.duckdns.org/friday` → 200, 19,887 bytes (FRIDAY web UI), 2.24 s.
- `GET https://friday-universe.duckdns.org/friday/health` → 200, `overall: healthy`, python 3.10.22, platform Linux-7.0.0-1014-aws (FRIDAY-Server AWS by design per WATCH431), observed 2026-12-03T00:57:44Z, 2.83 s.
- `GET https://friday-universe.duckdns.org/health` → 200 healthy (same payload), 3.00 s.
- Direct public `http://friday-universe.duckdns.org:10000/health` → 000 timeout (8 s) — SEN-015 direct-ingress closure holds; public consumers reach FRIDAY via Caddy HTTPS only.

### S1 leg (Oracle Server 1, bridge server 1, read-only)
- `caddy.service` active/running. Listeners: *:80, *:443 (Caddy), 10.0.0.121:10000 + docker-bridge :10000 (Caddy TLS sites per P22-78). No 127.0.0.1:10000 listener; no FRIDAY service running on S1 (sleeping copy asleep — exactly one FRIDAY copy runs, on FRIDAY-Server).
- Caddyfile: `friday-universe.duckdns.org` /friday* → `reverse_proxy 15.134.130.145:10000` (FRIDAY-Server); `friday-universe.duckdns.org:10000` → `reverse_proxy 127.0.0.1:10000` (P22-78 direct-TLS restore, STEP A).
- `http://127.0.0.1:10000/health` → 000 refused (no S1-local FRIDAY listener).
- `http://10.0.0.121:10000/health` → 400 "Client sent an HTTP request to an HTTPS server" (Caddy TLS termination live).
- `https://10.0.0.121:10000/health` (×2) → 502 — Caddy :10000 upstream 127.0.0.1:10000 has no listener while the S1 FRIDAY copy sleeps. **Finding:** the P22-78 direct-HTTPS :10000 route is wired but serves 502 until/unless the S1 copy runs; the production public path (:443 /friday → AWS FRIDAY) is unaffected and proven above. No change made (verification task; single-copy rule respected).

## Five states

- implemented: YES (evidence filed)
- tested: YES (public curl + S1 bridge read-only probes above)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse TP10
