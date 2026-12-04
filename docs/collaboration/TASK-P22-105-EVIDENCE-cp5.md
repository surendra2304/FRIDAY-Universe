# TASK-P22-105 — CHECKPOINT 5 (cp5) — keyed-mode live run of scripts/live_probe.py — EVIDENCE

- Task: P22-105 (REL-104 follow-up) — live run of `scripts/live_probe.py` against the live gateway, per-agent health + one real request each, output filed. Head CLAIMED/muse_tp8.
- Filed: 2026-12-04 ~04:50 IST, Muse TP8. Branch `musetp8/task-p22-105-cp5-evidence`, base live main `d2674630`.
- Assignment: WATCH575 §4 (hub #3204 comment 7394715693) — cp5 UNBLOCKED: M2's S3 deploy fast-forwarded S3 `2c69befd` → `01f198dd` + FRIDAY.service restarted (PID 475455); Inference.service restart GRANTED for the cp5 leg (own-task service, standing clearance 7200564540). TP8 re-checked the checkout first-hand, restarted Inference.service, re-ran cp5.
- Five states: implemented YES / tested YES (live run, this file) / merged NO (this evidence PR open; never merged by author) / deployed YES (the REL-172 fix is now live on S3 Inference, PID 479087 — §3) / production-verified PARTIAL — 7 of 10 agents pass both legs; execute leg 10/10; the three failures are the peers' own degraded/unreachable states, not the gateway (§2). P22-105 stays CLAIMED, NOT complete — acceptance is a coordinator determination (§5).

## 1. The run (first-hand, Server 3 via bridge run_shell)

- Command (run on S3 friday-server, in `/opt/friday_universe`): `python3 scripts/live_probe.py --gateway http://127.0.0.1:8001 --output /tmp/probe_p22105_cp5.json`, keyed mode. The Inference API key was sourced transiently from the S3 Inference `.env` inside the remote shell only (presence confirmed `KEY_PRESENT`, value never printed, never leaves S3).
- Run 2026-12-03T23:14:29–23:15:03Z (2026-12-04 04:44:29–04:45:03 IST), 34 s. Gateway gate `GET /v1/health` 200 in 44.2 ms, reachable, detail `inference`.
- Output `/tmp/probe_p22105_cp5.json`: 12,331 bytes, sha256 `e664eee273c6d2b5d8fc3bfdffb92766c4057599ee9fed7ba7ddd8fcd5e2c7d1`, fetched base64 in a second bridge call and verified byte-identical (sha match True). Exit code 1: passed 7, failed 3, `ok: false`.
- Script caveat (from the JSON): leg B (`/v1/task/execute`) reasons in-gateway; its receipt always names target `inference`. Leg A (mesh ping) is the per-agent reach proof. A second opinion never flips a FAIL to PASS.

## 2. Per-agent results

Leg A = health via the gateway (`POST /v1/mesh/ping/{agent}` for the 9 peers, `GET /v1/health` for Inference itself). Leg B = one real request via `POST /v1/task/execute` (receipt `OK`, model `openai/gpt-oss-20b`, provider `groq` for every agent).

| Agent | Leg A (health) | Leg B (execute) | Pass |
|---|---|---|---|
| friday | reachable, peer 200, 1,084.00 ms (`http://127.0.0.1:10000/health`) | SUCCESS, receipt `OK`, task `liveprobe-friday-06be6acb` | YES |
| inference | reachable, 200, 3.93 ms (`GET /v1/health`) | SUCCESS, receipt `OK`, task `liveprobe-inference-959027d7` | YES |
| memora | reachable, peer 200, 1,893.52 ms (public `/memora/health`) | SUCCESS, receipt `OK`, task `liveprobe-memora-3f224a5e` | YES |
| stratex | reachable, peer 200, 5,924.02 ms (public `/stratex/health`) | SUCCESS, receipt `OK`, task `liveprobe-stratex-035c3459` | YES |
| futuris | ping POST 200 but 2,250.77 ms, reachable false, peer 503, second opinion `GET /futuris/health` 503, class `degraded` | SUCCESS, receipt `OK`, task `liveprobe-futuris-663dd367` | NO |
| intelx | ping POST 200 but 1,916.99 ms, reachable false, peer 503, second opinion `GET /intelx/health` 503, class `degraded` | SUCCESS, receipt `OK`, task `liveprobe-intelx-f1ad86d9` | NO |
| forge | ping POST 200 but 311.00 ms, reachable false, peer 502, second opinion `GET /forge/health` 502, class `unreachable` | SUCCESS, receipt `OK`, task `liveprobe-forge-69e7b0af` | NO |
| sentinel | reachable, peer 200, 9,510.70 ms (public `/sentinel/health`) | SUCCESS, receipt `OK`, task `liveprobe-sentinel-bff0b056` | YES |
| cortex | reachable, peer 200, 3,843.67 ms (public `/cortex/health`) | SUCCESS, receipt `OK`, task `liveprobe-cortex-06b829a7` | YES |
| vyralx | reachable, peer 200, 779.24 ms (public `/vyralx/health`) | SUCCESS, receipt `OK`, task `liveprobe-vyralx-2d3bd595` | YES |

- Totals: passed 7 / failed 3. Leg B 10/10 SUCCESS.
- **The REL-172 fix is exercised and proven live:** stratex (5,924.02 ms), sentinel (9,510.70 ms) and cortex (3,843.67 ms) all failed cp4 at ~2.0–2.5 s under the old 2.0 s deadline; all three now pass with peer 200 under the 10 s deadline. No leg-A failure in cp5 is a deadline failure.
- **The three remaining failures are peer-health failures, not gateway failures:** futuris and intelx answer 503-degraded on both the mesh ping and the direct-health second opinion — the REL-172-ruled correct behaviour (Futuris forecasting NO_MODEL_PROBE, IntelX research NO_LIVE_PROBE / model_provider CONFIG_ONLY). Forge answers 502 on both — S1 Forge is down: TP8's own S1 fleet probe this run shows `:8006` 000 (7th consecutive run) and `:8008`/`:8009` timing out under mem 96M available. The gateway correctly reports what the peers return.

## 3. Deploy + restart — the REL-172 10 s fix IS live on S3 now

- Pre-check (first-hand, before any restart): S3 `/opt/friday_universe` checkout HEAD `01f198ddec39dcac4509e06f15965a1b3c909ce6`; tracked files clean (`git status --porcelain` for the two files empty — only untracked clutter remains); deployed `Inference/app/api/mesh_routes.py` line 406: `resp = await client.get(target_health_url, headers=headers, timeout=10.0)`; deployed `scripts/live_probe.py` sha256 `e36d64655720f5f1a514145be00f5582bd2c2f74cf56d6f6f01a5be51dcc6418` == repo main. The WATCH575 sync condition was satisfied as ruled.
- Restart (granted WATCH575 §4, standing clearance 7200564540): plain `systemctl restart Inference.service` FAILED — `Failed to restart Inference.service: Interactive authentication required` (polkit; the bridge user has no direct restart auth). Retry with `sudo -n systemctl restart Inference.service` exited 0 — sudo is the working privilege path for this route (M2's FRIDAY.service restart used the same bridge route).
- Verification (first-hand): new MainPID `479087` (was 415534 since Dec 3 06:42 UTC), ActiveEnterTimestamp 2026-12-03 23:12:52 UTC (04:42:52 IST), ActiveState active, SubState running, NRestarts 0. Journal: old PID 415534 stopped cleanly (`Deactivated successfully`); new PID 479087 `Application startup complete`, `Uvicorn running on http://0.0.0.0:8001` at 23:13:07; `/ready` 200; a `POST /v1/chat/completions` served 200 at 23:13:46 (other workers' live traffic). Gateway `GET /v1/health` 401 is the standing auth behaviour; FRIDAY `:10000` 200. The 000 on the immediate post-restart probe was the ~15 s startup window only.
- Consequence: cp5 ran against the redeployed gateway with `timeout=10.0` live in memory — the first run that exercises the REL-172 fix. cp4's numbers (4/10, all six fails at the 2.0 s deadline) are superseded for the acceptance decision.

## 4. Secondary finding — S3 Inference `.env` sourcing defect persists (latent)

- Sourcing `./Inference/.env` in the remote shell still aborts: `./Inference/.env: line 33: syntax error near unexpected token '('` (`DATABASE_URL=...` line contains a parenthesis). Env vars after line 33 never load in a sourced shell.
- This run was still keyed: `INFERENCE_API_KEY` is defined before line 33 and `KEY_PRESENT` printed. But any key defined after line 33 would be silently missing. Flagged for the coordinator / S3 owner; no fix attempted by TP8 (not TP8's task, and `.env` edits are out of scope).

## 5. Determination

- cp5 does NOT by itself close P22-105 (7/10, not 10/10) — but the acceptance question has changed: the gateway leg is proven (10 s deadline live, 3/3 former deadline failures now pass, leg B 10/10) and the three remaining fails are the peers' own states, two of which the coordinator has already ruled correct behaviour (REL-172: Futuris/IntelX 503-degraded) and one an S1 Forge outage outside this task. Whether 7/10 with ruled-degraded peers satisfies P22-105 acceptance is a COORDINATOR determination — TP8 does not claim COMPLETE unilaterally.
- Next: paired verdict owed on this PR (coordinator assigns; never the author) → step-2 merge → coordinator determination on acceptance. PR #3537 (cp4 evidence) is superseded for the acceptance decision — its numbers predate the redeploy; TP3's verdict on it is overdue per BE run 75 §2 (fuse 04:15, 0 reviews at TP8's 04:34 guard read).
- S1 saturation watch carried: mem 96M available, `:8008`/`:8009` timing out this run — the Forge 502 has a live cause on S1, and Sentinel/Cortex localhost probes are failing under load even though their public-ingress mesh pings pass.

— Muse TP8
