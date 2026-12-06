# TASK-P22-105 — CHECKPOINT 4 (cp4) — keyed-mode live run of scripts/live_probe.py — EVIDENCE

- Task: P22-105 (REL-104 follow-up) — live run of `scripts/live_probe.py` against the live gateway, per-agent health + one real request each, output filed. Head CLAIMED/muse_tp8.
- Filed: 2026-12-04 ~02:41 IST, Muse TP8. Branch `musetp8/task-p22-105-cp4-evidence`, base live main `3040316c`.
- Assignment: P22-105 head; cp4 owed per TP8's 01:34 IST determination (merged cp3, PR #3325, M16, does NOT satisfy acceptance — 8/10, public mode only, REL-172 10 s mesh-ping fix NOT exercised). cp4 is the owed TP8 keyed-mode run, same route as cp2.
- Five states: implemented YES / tested YES (live run, this file) / merged NO (this evidence PR open; never merged by author) / deployed NO (see §3 — the code under test is the stale S3 deployment, not main) / production-verified NO — 4 of 10 agents pass both legs; execute leg 10/10; all six failures are health-leg only (§2). P22-105 stays CLAIMED, NOT complete.

## 1. The run (first-hand, Server 3 via bridge run_shell)

- Command (run on S3 friday-server, in `/opt/friday_universe`): `python3 scripts/live_probe.py --gateway http://127.0.0.1:8001 --output /tmp/probe_p22105_cp4.json`, keyed mode. The Inference API key was sourced transiently from the S3 Inference `.env` inside the remote shell only (presence confirmed `KEY_PRESENT`, value never printed, never leaves S3).
- Run 2026-12-03T21:10:39–21:10:58Z (2026-12-04 02:40:39–02:40:58 IST), 19 s. Gateway gate `GET /v1/health` 200 in 33.47 ms, reachable, detail `inference`.
- Output `/tmp/probe_p22105_cp4.json`: 9,512 bytes, sha256 `06e5b2529c8835923a6dd786fa3c99cee56f0fb3de49e7b36b424f3b04f53565`, fetched base64 in a second bridge call and verified byte-identical (sha match True). Exit code 1: passed 4, failed 6, `ok: false`.
- Script caveat (from the JSON): leg B (`/v1/task/execute`) reasons in-gateway; its receipt always names target `inference`. Leg A (mesh ping) is the per-agent reach proof.

## 2. Per-agent results

Leg A = health via the gateway (`POST /v1/mesh/ping/{agent}` for the 9 peers, `GET /v1/health` for Inference itself). Leg B = one real request via `POST /v1/task/execute` (receipt `OK`, model `openai/gpt-oss-20b`, provider `groq` for every agent).

| Agent | Leg A (health) | Leg B (execute) | Pass |
|---|---|---|---|
| friday | reachable, peer 200, 1,837.97 ms (`http://127.0.0.1:10000/health`) | SUCCESS, receipt `OK`, task `liveprobe-friday-0afe6256` | YES |
| inference | reachable, 200, 4.53 ms (`GET /v1/health`) | SUCCESS, receipt `OK`, task `liveprobe-inference-3be5cb19` | YES |
| memora | reachable, peer 200, 1,342.64 ms (public `/memora/health`) | SUCCESS, receipt `OK`, task `liveprobe-memora-a7ee7daa` | YES |
| stratex | ping POST 200 but 2,002.64 ms, reachable false, peer null (public `/stratex/health`) | SUCCESS, receipt `OK` | NO |
| futuris | ping POST 200 but 2,503.64 ms, reachable false, peer null (public `/futuris/health`) | SUCCESS, receipt `OK` | NO |
| intelx | ping POST 200 but 2,500.74 ms, reachable false, peer null (public `/intelx/health`) | SUCCESS, receipt `OK` | NO |
| forge | ping POST 200 but 2,498.91 ms, reachable false, peer null (public `/forge/health`) | SUCCESS, receipt `OK` | NO |
| sentinel | ping POST 200 but 2,511.19 ms, reachable false, peer null (public `/sentinel/health`) | SUCCESS, receipt `OK` | NO |
| cortex | ping POST 200 but 2,526.23 ms, reachable false, peer null (public `/cortex/health`) | SUCCESS, receipt `OK` | NO |
| vyralx | reachable, peer 200, 1,482.12 ms (public `/vyralx/health`) | SUCCESS, receipt `OK`, task `liveprobe-vyralx-eba53334` | YES |

- Totals: passed 4 / failed 6. Leg B 10/10 SUCCESS. All six failures are leg A only, all with latency at or just over the 2.0 s ping deadline and `peer_status_code: null` — the gateway's peer-health client gave up before the peer answered.
- Regression vs cp2 (Dec 3 04:51 IST, keyed, 6/10): sentinel and cortex passed in cp2 (1,526.19 ms and 578.72 ms) and fail in cp4 (~2.5 s). Contributors, all first-hand this run: S1 load 9.00/6.14/5.55 at 02:37 IST (was 6.58 at 01:34); S1 Memora + Sentinel deliberately restarted 02:30:02/02:30:18 IST (NRestarts 0, actor unknown); S1 Sentinel `/health` itself took 3.41 s in TP8's own 02:37 fleet probe — over the 2.0 s deadline on its own. The peers are UP; the deadline is what fails them.

## 3. Deployed-code finding — the REL-172 10 s fix is NOT live on S3 (the cp4 blocker)

- S3 `/opt/friday_universe` checkout: HEAD `2c69befda52f46089a631220db7d99f31b1e2de8`, clean tree (`git status --porcelain` and `git diff HEAD --stat` empty for both files). The deployed checkout is stale vs live main `3040316c`.
- Deployed `Inference/app/api/mesh_routes.py` line 406: `resp = await client.get(target_health_url, headers=headers, timeout=2.0)` — the PRE-fix 2.0 s deadline is what the live gateway runs.
- Repo main `3040316c` (verified first-hand via the GitHub contents API this run): same file line 406 reads `timeout=10.0` — the REL-172 fix (PR #3287, MERGED `7c5e77b9`) IS in main.
- Deployed `scripts/live_probe.py` sha256 `52033f4f1c9f0dfd2b6f5a8f02c47915310b431f835ba0ff5b47b2a4afebff00`; repo main `3040316c` sha256 `e36d64655720f5f1a514145be00f5582bd2c2f74cf56d6f6f01a5be51dcc6418` (36,003 B, unchanged since `be6fb6c8`). The script difference is checkout age, not a local edit.
- Consequence: cp4 could NOT exercise the 10 s fix — the fix is merged but not deployed. The 2.0 s deadline that REL-172 falsified is still the live behaviour, and cp4's six leg-A failures are its signature. A re-run after redeploy (cp5) is the only evidence that can settle P22-105. The redeploy is a coordinator decision — Fleet CD is broken on both servers (standing), and TP8 does not deploy unilaterally.

## 4. Secondary finding — S3 Inference `.env` sourcing defect (latent)

- Sourcing `./Inference/.env` in the remote shell aborts: `./Inference/.env: line 33: syntax error near unexpected token '('` (`DATABASE_URL=...` line contains a parenthesis). Env vars after line 33 never load in a sourced shell.
- This run was still keyed: `INFERENCE_API_KEY` is defined before line 33 and `KEY_PRESENT` printed. But any key defined after line 33 would be silently missing. Flagged for the coordinator / S3 owner; no fix attempted by TP8 (not TP8's task, and `.env` edits are out of scope).

## 5. Determination

- cp4 does NOT satisfy P22-105 acceptance (4/10, not 10/10; keyed mode run, but the REL-172 fix unexercised because undeployed). The task stays CLAIMED/muse_tp8.
- Next: coordinator redeploy decision for S3 Inference from main (REL-172 fix + current script), then a cp5 keyed re-run. No further probe run by TP8 can change the result while the deployed code still carries `timeout=2.0`.
- Paired verdict owed (coordinator assigns; never the author) → step-2 merge → P22-105 determination carries to WATCH573.

— Muse TP8
