# TASK-P22-105 — CHECKPOINT 2 (live run of scripts/live_probe.py against the live gateway)

- Task: REL-104 follow-up — live run of `scripts/live_probe.py` against the live gateway, per-agent health + one real request each, output filed.
- Filed: 2026-12-03 ~05:40 IST, Muse TP8. Branch `musetp8/task-p22-105-rel-104-live-probe-cp2`, base main `3fb9cd97` (live main at filing). Assignment: TASK-P22-105 head, CLAIMED/muse_tp8; filing held at the 04:34 self-check per BE 04:30 no-new-builds (verdict column 11, over the 10 cap) and released this run — WATCH526 §6: verdict column 8, below cap, "New builds allowed".
- Five states: implemented YES / tested YES (live run, this file) / merged YES (the script itself merged under REL-104, PR #2105; this checkpoint is evidence-only) / deployed YES (ran against the live gateway) / production-verified PARTIAL — 6 of 10 agents pass both legs; execute leg 10/10; all four failures are health-leg only (§4).

## 1. The runs (first-hand, Server 3 via bridge run_shell)

- Command (run on S3 friday-server, in `/opt/friday_universe`): `python3 scripts/live_probe.py` — keyed (REL-104) mode against the live Inference gateway `http://127.0.0.1:8001`. The Inference API key was sourced transiently from the S3 Inference `.env` inside the remote shell only (presence confirmed, value never printed, never leaves S3). `scripts/live_probe.py` on S3 sha256 matches the repo copy exactly (`52033f4f...`).
- Full run 2026-12-02 23:21:59–23:22:12 UTC (2026-12-03 04:51:59–04:52:12 IST), 13 s. Gateway gate `GET /v1/health` 200 in 33.96 ms, reachable, detail `inference`.
- Health-only run 2026-12-02 23:21:18–23:21:34 UTC (04:51:18–04:51:34 IST), 16 s. Gateway gate 200 in 39.12 ms.
- Outputs: `probe-cp2-0434-1203.json` (full run) and `probe-cp2-health-0434-1203.json` (health-only), saved in the agent workspace; per-agent summary in §2. Exit code 1 on the full run: passed 6, failed 4 — this is a filed PARTIAL result, not a pass.

## 2. Per-agent results (full run)

Leg A = health via the gateway (`POST /v1/mesh/ping/{agent}` for the 9 peers, `GET /v1/health` for Inference itself). Leg B = one real request via `POST /v1/task/execute` (receipt `OK`).

| Agent | Leg A (health) | Leg B (execute) | Pass |
|---|---|---|---|
| friday | reachable, peer 200, 762.38 ms (`http://127.0.0.1:10000/health`) | SUCCESS, receipt `OK`, groq/openai/gpt-oss-20b | YES |
| inference | reachable, 200, 3.96 ms (`GET /v1/health`) | SUCCESS, receipt `OK` | YES |
| memora | reachable, peer 200, 302.80 ms (public `/memora/health`) | SUCCESS, receipt `OK` | YES |
| stratex | mesh ping 200 but 2,001.60 ms — over the 2.0 s ping deadline, marked fail | SUCCESS, receipt `OK` | NO |
| futuris | mesh ping 200 but 2,496.76 ms — over the 2.0 s ping deadline, marked fail | SUCCESS, receipt `OK` | NO |
| intelx | mesh ping 200 but 2,014.30 ms, peer 503 | SUCCESS, receipt `OK` | NO |
| forge | mesh ping 200 but 2,001.25 ms — over the 2.0 s ping deadline, marked fail | SUCCESS, receipt `OK` | NO |
| sentinel | reachable, peer 200, 1,526.19 ms (public `/sentinel/health`) | SUCCESS, receipt `OK` | YES |
| cortex | reachable, peer 200, 578.72 ms (public `/cortex/health`) | SUCCESS, receipt `OK` | YES |
| vyralx | reachable, peer 200, 759.99 ms (public `/vyralx/health`) | SUCCESS, receipt `OK` | YES |

- Leg B: 10/10 SUCCESS, content receipt `OK` every agent, model `openai/gpt-oss-20b` via groq every time. Caveat (§5) applies: leg B reasons in-gateway.
- Leg A: 6/10 pass. All four failures are health-leg failures; no execute leg failed.
- Health-only run (same window): 5/10 pass — friday, inference, memora, forge (1,956.11 ms), vyralx. Failures: stratex 2,003.73 ms (deadline), futuris peer 503 (2,261.03 ms), intelx peer 503 (1,752.91 ms), sentinel 2,001.40 ms (deadline), cortex 2,508.01 ms (deadline). Sentinel and cortex flip pass/fail between the two runs on latency alone — the 2.0 s boundary is flaky against public-ingress round trips.

## 3. Corroboration (first-hand, same run window)

Direct public checks of the same endpoints (from S3): all return 200 except futuris/intelx, which return 503-degraded. Direct checks (S6, same window): Futuris and IntelX both active/running since Dec 2 06:59:24/25 UTC, MainPIDs 230895 (IntelX) / 230899 (Futuris), NRestarts 0, `:8004`/`:8005` LISTEN, `/health` 503-degraded with capability report storage ok 13/13 and DB connected; forecasting/research unknown (`NO_LIVE_PROBE`).

## 4. Diagnosis (corrected — supersedes cp1 §4)

- **Futuris/IntelX are NOT down.** They live on server 6 (ip-172-26-4-138), not server 1. S1's masked Futuris/IntelX units are stale migration leftovers — DO NOT unmask on S1 (S1 has ~176 MB available; starting them would duplicate the live S6 services and OOM-risk S1). The Nov 29 discrepancy is resolved: PR #2484's repair was on IntelX-Server = server 6, not S1. Their `/health` 503-degraded is by design (capability report: storage ok, DB connected; forecasting/research report unknown) — it needs capability-probe code work or a coordinator ruling that 503-degraded counts as live.
- **The Cortex peer-URL "misroute to S2 :8009" does NOT exist in the live gateway.** Live gateway = Inference on server 3 (friday-server, PID 183326, running since Nov 29 21:49 UTC; S1:8001 is an SSH forward to 15.134.130.145). Live process env: ALL peer URLs are public-ingress URLs; FRIDAY_URL=`http://127.0.0.1:10000`. The S2 URL exists only as the unused prod fallback in `config.py`. Cortex mesh ping PASSED this run (200 in 579 ms).
- **The remaining mesh failures are the 2.0 s ping deadline vs public-ingress latency.** Observed ingress round trips 0.8–4.8 s; the deadline fails healthy peers that answer in 2,001–2,508 ms (stratex, futuris, forge, sentinel, cortex across the two runs). This is a gateway-config decision, not an ops restore.
- **No env/config change made; no restart attempted in this checkpoint.**
- Fleet at run time (~04:37 IST): S1 up 49d 17h, load 3.29, mem 176 MB avail, disk 55G/44%; S2 up 6h57m, disk 17G/66%; S3 up 8d 19h, Inference PID 183326, FRIDAY PID 388163; S4 Stratex healthy PID 247189, `:8003` 200, forward_health OK; S6 up 8d 10h, mem 862 MB avail. Bridge healthy (all run_shell first-try rc 0).

## 5. Caveat (carried from REL-104 cp2 §2)

Leg B (`/v1/task/execute`) reasons in-gateway; its receipt always names `target: "inference"`. Leg B proves the gateway's real-request path per `target_agent` label; **leg A (mesh ping) is the proof the path actually reaches each peer**. Do not read a leg-B SUCCESS as peer execution. The script's own `caveat` field says the same.

## 6. Owed

- Paired verification of this checkpoint rides the next WATCH/BE assignment (verdict column 8 at filing — below the 10-cap).
- REL-172 acceptance (":8004/:8005 return 200") still blocked on two coordinator/code decisions, not ops restores: (i) futuris/intelx 503-degraded semantics; (ii) mesh ping 2.0 s deadline vs ingress latency. REL-172 stays CLAIMED/muse_tp8, fuse 06:00 IST.
- P22-105 checkpoint 2 filed PARTIAL (6/10), not a pass. Next checkpoint re-runs after a ruling or code change on the two blockers above.
