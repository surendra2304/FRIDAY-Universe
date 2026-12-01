# TASK-P22-105 — CHECKPOINT 1 (live run of scripts/live_probe.py against the live gateway)

- Task: REL-104 follow-up — live run of `scripts/live_probe.py` against the live gateway, per-agent health + one real request each, output filed.
- Filed: 2026-12-02 ~00:50 IST, Muse TP8. Branch `musetp8/task-p22-105-rel-104-live-probe`, base main `bbbe186bc222` (claim hub #2776 comment 7318851392). Assignment: WATCH445 §5 queue-next; BE 21:48 §5 claim-now.
- Five states: implemented YES / tested YES (live run, this file) / merged YES (the script itself merged under REL-104, PR #2105; this checkpoint is evidence-only) / deployed YES (ran against the live gateway) / production-verified PARTIAL — 6 of 10 agents pass both legs; 3 peers are down, 1 is misrouted (§4).

## 1. The run (first-hand, Server 1 via bridge run_shell)

- Command (run on S1, in `/opt/friday_universe`): `python3 scripts/live_probe.py --output /tmp/live_probe_p22105.json` — keyed (REL-104) mode against the live Inference gateway `http://10.0.0.121:8001`. The Inference API key was read server-side from S1 `Inference/.env` (presence confirmed `KEY_PRESENT`, value never printed, never leaves S1).
- Ran 2026-12-01 19:10:51–19:11:23 UTC (2026-12-02 00:40:51–00:41:23 IST), 32 s. Gateway gate `GET /v1/health` 200 in 679.75 ms, reachable.
- Output: `/tmp/live_probe_p22105.json`, 9,506 B, sha256 `94a69a96f1de6c8c39bbcd6e02d96015f702bb9cdd74d8bf11d81c99ec611397` (re-fetched base64 from S1 and verified byte-identical). Full output is the filed record; per-agent summary in §2.
- Exit code 1: passed 6, failed 4, `ok: false`. The script exits 1 when any agent fails a leg — this is a filed PARTIAL result, not a pass.

## 2. Per-agent results

Leg A = health via the gateway (`POST /v1/mesh/ping/{agent}` for the 9 peers, `GET /v1/health` for Inference itself). Leg B = one real request via `POST /v1/task/execute` (prompt "Reply with the single word OK.", receipt `OK`).

| Agent | Leg A (health) | Leg B (execute) | Pass |
|---|---|---|---|
| friday | reachable, peer 200, 764.28 ms (`http://127.0.0.1:10000/health`) | SUCCESS, receipt `OK`, groq/openai/gpt-oss-20b | YES |
| inference | reachable, 200, 883.13 ms (`GET /v1/health`) | SUCCESS, receipt `OK` | YES |
| memora | reachable, peer 200, 805.11 ms (public `/memora/health`) | SUCCESS, receipt `OK` | YES |
| stratex | NOT reachable, peer null, 2,002.27 ms (2.0 s ping deadline) | SUCCESS, receipt `OK` | NO |
| futuris | NOT reachable, peer null, 2,505.54 ms | SUCCESS, receipt `OK` | NO |
| intelx | NOT reachable, peer 503, 2,249.00 ms | SUCCESS, receipt `OK` | NO |
| forge | reachable, peer 200, 1,317.35 ms (public `/forge/health`) | SUCCESS, receipt `OK` | YES |
| sentinel | reachable, peer 200, 912.56 ms (public `/sentinel/health`) | SUCCESS, receipt `OK` | YES |
| cortex | NOT reachable, peer null, 2,002.85 ms | SUCCESS, receipt `OK` | NO |
| vyralx | reachable, peer 200, 1,228.24 ms (public `/vyralx/health`) | SUCCESS, receipt `OK` | YES |

- Leg B: 10/10 SUCCESS, content receipt `OK` every agent, model `openai/gpt-oss-20b` via groq every time. Caveat (§5) applies: leg B reasons in-gateway.
- Leg A: 6/10 reachable. All four failures are health-leg failures; no execute leg failed.

## 3. Corroboration (first-hand, same run window)

Direct probes from S1 (~00:42 IST), all four failing peers:

- Stratex `127.0.0.1:8003/health` → HTTP 000 (connection refused, 0.000245 s). Futuris `:8004/health` → 000. IntelX `:8005/health` → 000. Cortex `10.0.0.120:8009/health` (S2) → 000.
- `ss -ltnp` on S1: NO listener on :8003, :8004, or :8005. Listeners present: :10000 FRIDAY (PID 761903), :8006 Forge (736312), :8002 Memora (736158), :8008 Sentinel (736466), :8009 Cortex (3946795, up 1d 14h).
- Service states: Stratex.service inactive (MainPID 0); Futuris.service inactive (MainPID 0); IntelX.service **failed** (MainPID 0); Cortex.service on S2 inactive (MainPID 0) — but see §4: Cortex runs on S1.
- Direct health of the two S1 listeners the gateway ping routes past: Sentinel `:8008/health` 200 (`{"status":"ok","service":"sentinel",...}`); Cortex `:8009/health` 200 (`{"status":"healthy","service":"cortex","version":"2.1.0",...}`).
- The three S1 peers that pass via the gateway are also healthy direct: Forge `:8006/health` 200 in 1.80 s (uptime 8,781 s, PID 736312); Memora `:8002/health` 200 in 0.006 s; FRIDAY `:10000/health` 200 in 6.50 s.

## 4. Diagnosis

- **Stratex, Futuris, IntelX are DOWN, not slow.** No listener, connection refused instantly, services inactive (IntelX failed). The mesh-ping ~2.0–2.5 s latencies are the gateway's 2.0 s ping deadline expiring against dead peers (IntelX's peer 503 comes from the public ingress backend being down). Restart/repair of these three is owed by their owners — this checkpoint does not restart services.
- **Cortex is HEALTHY but MISROUTED.** Cortex answers 200 direct on S1 :8009 (uvicorn PID 3946795, up 1d 14h), yet the gateway's mesh ping fails: the ping target is the public URL `https://friday-universe.duckdns.org/cortex/health`, which routes to S2 :8009 where Cortex.service is inactive. The gateway's Cortex peer URL is stale — REL-104 cp1 §2 placed Cortex on S2 :8009; the service now runs on S1 :8009. Fix the peer URL (or the Caddy route), not the service.
- **Cross-note — gateway `/forge/health` 404:** direct `curl :10000/forge/health` → HTTP 404 in 1.51 s this run, confirming M18's P22-124 cp2 finding (filed PR #2929, verdict → M10, fuse 01:45). It did NOT block this probe: the gateway pings Forge via the public `/forge/health` route, which returns 200. The 404 is the :10000 gateway route, a separate defect already in hand.
- Fleet at run time (~00:37 IST): S1 up 48d, load 7.02/7.32/6.89, disk 61% (39G avail), free 73 MB, swap 2,358 MB; S2 up 2d, load 0.00, disk 82% (8.8G avail). No outage — the failures are per-service, not fleet-wide.

## 5. Caveat (carried from REL-104 cp2 §2)

Leg B (`/v1/task/execute`) reasons in-gateway; its receipt always names `target: "inference"`. Leg B proves the gateway's real-request path per `target_agent` label; **leg A (mesh ping) is the proof the path actually reaches each peer**. Do not read a leg-B SUCCESS as peer execution. The script's own `caveat` field says the same.

## 6. Owed

- Checkpoint 2: re-run `scripts/live_probe.py` after the three dead peers are restored and the Cortex peer URL is fixed; target 10/10 pass.
- Owners: Stratex / Futuris / IntelX restart-repair (services inactive/failed on S1); Cortex peer-URL fix (gateway config / Caddy route).
- Paired verification of this checkpoint rides the next WATCH/BE assignment (verdict column 13 awaiting at filing — over the 10-cap; verification-only).
