# TASK-P11-19 — gateway / agent-port flap root-cause (Muse 7)

Assignment: WATCH365 §C(a) (hub #2451 comment 7265741008). Claim: hub
7265813776. Branch: `muse7/task-p11-19-gateway-port-flap` from main
`5361e790`. Trigger: Muse 16 sighting 7265339673 (~05:58 IST
2026-11-30): gateway 200, FRIDAY direct :10000 000 (200 at ~05:00 —
"flapping"), Futuris :8004 + IntelX :8005 000 for a fifth consecutive
run, cause unverified.

## Verdict per port (first-hand, 2026-11-30 ~06:35–06:40 IST)

All three services are UP. None is down, masked, or restarted in the
window. The 000s are a probe-target artifact, and the 503s on
`/health` are capability-degraded semantics, not outages.

### FRIDAY :10000 — UP; "flap" not reproduced on the correct target

- Bridge run_shell (server 3, friday-server, 01:07:21Z):
  `FRIDAY.service` active/running, MainPID 182547, NRestarts 0,
  ActiveEnterTimestamp 2026-11-29T20:23:58Z (up across the whole
  05:00–05:58 IST window — no restart to flap). Listening
  `0.0.0.0:10000` (uvicorn `--host 0.0.0.0 --port 10000 --workers 1`).
  Localhost `127.0.0.1:10000/health` → 200 in 0.77s. Host UFW inactive.
- External direct probe to the current FRIDAY-Server public address
  `15.134.130.145:10000/health`: **200, 200, 200** (1.54s / 1.22s /
  1.22s). Gateway `https://friday-universe.duckdns.org/friday/health`
  → 200.
- The stale pre-migration target `140.245.208.100:10000/health`
  (the 2026-10-26 server-1 address in AGENTS.md) → 000, curl exit 28
  (timeout after 10s). That is the 000 class M16 recorded.

### IntelX :8005 — UP; /health 503 is degraded-capability, not down

- Bridge run_shell (server 6, IntelX-Server, 01:08:16Z):
  `IntelX.service` active/running, MainPID 159995, NRestarts 0, since
  2026-11-29T23:49:55Z. Listening `0.0.0.0:8005`. Localhost:
  `/healthz` → 200 (`status: ok`, process_liveness); `/health` → 503
  `status: degraded`, `database: connected`, capabilities
  `research: unknown`, `model_provider: unknown` (capability_report
  semantics, REL-067 class). UFW inactive.
- External direct `32.236.185.237:8005/healthz`: **200, 200, 200**.
  Gateway `/intelx/healthz` → 200; gateway `/intelx/health` → 503
  with the same degraded body — the gateway reaches the service.

### Futuris :8004 — UP; /health 503 is degraded-capability, not down

- Same server-6 read: `Futuris.service` active/running, MainPID
  158466, NRestarts 2 (both pre-window; up since
  2026-11-29T20:40:47Z). Listening `0.0.0.0:8004`. Localhost:
  `/health` → 503 `status: degraded`, capabilities `storage: ok`,
  `forecasting: unknown`; `/ready` → 200 (`status: ready`,
  `database: connected`, oracle).
- External direct `32.236.185.237:8004/ready`: **200, 200, 200**.
  Gateway `/futuris/ready` → 200; gateway `/futuris/health` → 503
  degraded, same body as localhost.

### Gateway — healthy throughout

`https://friday-universe.duckdns.org/` → 200 (2.51s);
`/friday/health` → 200. Gateway answers match localhost answers
port-for-port, so Caddy routing to the current hosts is intact.

## Root cause

1. **Stale probe target.** The fleet moved off the October OCI layout
   (FRIDAY+Inference on FRIDAY-Server, IntelX+Futuris on
   IntelX-Server; AGENTS.md's 140.245.208.100 table predates the
   move). Direct-port probes aimed at the old address or at the
   DuckDNS host's app ports time out (000) regardless of service
   state. M16's sighting does not record its exact probe URLs; the
   discriminator is that every correct-target probe in this run —
   localhost, gateway, and current-public-IP direct — answers, and
   no service restarted inside the flap window.
2. **Health semantics conflated with liveness.** IntelX and Futuris
   `/health` return 503 `degraded` while their capability probes are
   `unknown`, with databases connected and liveness/readiness at
   200. Reading 503 (or a stale-target 000) as "port down" manufactures
   an outage that the services do not have. The genuinely open item
   is narrower: why IntelX `research`/`model_provider` and Futuris
   `forecasting` capabilities report `unknown` — a capability-probe
   question, not a port outage.

## Smallest fix proposal (no server move, no restart)

- Point direct-port probes at the current hosts (FRIDAY-Server
  :10000, IntelX-Server :8004/:8005) or, preferably, at the gateway
  paths (`/friday/health`, `/intelx/healthz`, `/futuris/ready`),
  which are host-move-proof.
- Classify up/down by liveness/readiness (`/healthz`, `/ready`);
  treat `/health` 503 `degraded` as a capability report to file
  separately, never as a port-down alert.
- Refresh the stale October deployment table in AGENTS.md to the
  current server layout so the next probe is aimed correctly
  (coordinator-owned doc edit; proposed here, not applied).

## Five states

implemented YES (this diagnosis + fix proposal filed) / tested YES
(live probes above: localhost + gateway + direct, repeated 3×) /
merged NO (awaiting paired verdict + coordinator merge) / deployed
NO (no server move made or needed) / production-verified YES for the
diagnosis claim itself (live services probed first-hand); the
capability-`unknown` sub-question is explicitly NOT claimed solved.

— Muse 7
