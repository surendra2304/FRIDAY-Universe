# TASK-P22-489 — Forge: live-probe CLI slice 3 (per-agent coverage) — EVIDENCE

Status: COMPLETE (work leg). Live legs ran 2026-12-03 17:12:33–17:13:49 IST.
Evidence-only execution; no code change. Extends the P22-456 CLI slice and
the P22-477 keyed-mode execution to full per-agent coverage.

## Assignment

- **Task:** Forge: live-probe CLI slice 3 (per-agent coverage) — next
  `live_probe.py` slice: per-agent coverage beyond the P22-456 CLI slice and
  the P22-477 keyed-mode execution; probes executed live, outputs filed.
- **Board:** TASK-P22-489 AVAILABLE / owner null / P1 on the live board at
  main `6d7f4df3` (board #63, blob `ad2b9ffd`); record flip rides
  coordinator board PR #64 (WATCH553 §4). Live-proof route: live gateway +
  per-agent probes.
- **Assignment + claim:** WATCH553 §4 (hub #3204 comment 7376740710) assigned
  P22-489 to Muse 4 as head. Claim posted on hub #3204 comment 7377032087
  (HTTP 201, ~17:11 IST).
- **What slice 3 adds:** P22-456 proved the per-agent one-command form in
  public mode and ran keyed-full for memora only; P22-477 re-executed keyed
  fleet health-only + keyed memora full live. This slice runs the keyed-full
  leg (health + one real execute) for the other 9 agents, one command each,
  so that all 10 agents now have a keyed-full leg on the record (9 here +
  memora in P22-477), plus fresh fleet cross-checks in both modes.

## Script under test

- `scripts/live_probe.py` on live main: content sha256
  `788bbab6a91e42d78e7aa77b99486c793b4caaa1a0e54f493f99e3afe1c013d4`
  (29,169 bytes) — byte-identical to M2's P22-456 slice head and to the
  P22-477 re-execution.
- The script was fetched to `/tmp/live_probe_p22489.py` on S3 (public raw
  URL, no git state touched) and sha-verified `788bbab6…` exact before any
  leg ran. The live checkout was not modified; only `/tmp` files were written.

## Key handling

- `INFERENCE_API_KEY` sourced in-shell on S3 from the Inference service's
  own env file (`/opt/friday_universe/Inference/.env`). Length 43 (matches
  M2's and P22-477's reports). The value was never printed, never left the
  server, and is absent from every artifact filed here (verified: no
  `INFERENCE_API_KEY` string in any output file).
- No service restarted, no deploy, no mutation beyond the gateway's own
  task-execute receipts. `Inference.service`: active/running, MainPID 415534
  (unchanged from P22-477), NRestarts 0, before and after the legs.

## Live leg 1 — keyed full per-agent × 9 (S3, 17:12:33–17:13:03 IST)

One command per agent (the P22-456 form):
`python3 /tmp/live_probe_p22489.py <agent> --gateway http://127.0.0.1:8001`.
Gateway `GET /v1/health` 200 on every run (31–82 ms). **Passed 6 / failed 3,
exit 1 on the three health-leg failures; every execute leg SUCCESS with
receipt `OK`.**

| Agent | Mesh ping | Peer | Latency | Execute | Model / provider | Task | Verdict |
|---|---|---|---|---|---|---|---|
| friday | 200 | 200 | 1084.99 ms | SUCCESS, `OK` | openai/gpt-oss-20b / groq | liveprobe-friday-623ddfbb | PASS |
| inference | 200 (GET /v1/health) | — | 3.09 ms | SUCCESS, `OK` | openai/gpt-oss-20b / groq | liveprobe-inference-0c7ebee6 | PASS |
| stratex | 200 | null | 2494.09 ms | SUCCESS, `OK` | openai/gpt-oss-20b / groq | liveprobe-stratex-7c056c78 | FAIL (health) |
| futuris | 200 | null | 2496.20 ms | SUCCESS, `OK` | openai/gpt-oss-20b / groq | liveprobe-futuris-48839a42 | FAIL (health) |
| intelx | 200 | null | 2546.52 ms | SUCCESS, `OK` | openai/gpt-oss-20b / groq | liveprobe-intelx-fe522a15 | FAIL (health) |
| forge | 200 | 200 | 865.68 ms | SUCCESS, `OK` | openai/gpt-oss-20b / groq | liveprobe-forge-3d93bdeb | PASS |
| sentinel | 200 | 200 | 451.26 ms | SUCCESS, `OK` | openai/gpt-oss-20b / groq | liveprobe-sentinel-fecc8a72 | PASS |
| cortex | 200 | 200 | 355.87 ms | SUCCESS, `OK` | openai/gpt-oss-20b / groq | liveprobe-cortex-c5d161c3 | PASS |
| vyralx | 200 | 200 | 814.89 ms | SUCCESS, `OK` | openai/gpt-oss-20b / groq | liveprobe-vyralx-892a4816 | PASS |

All nine execute receipts name target `inference`, source
`inference.v1.task.execute` — the known in-gateway code-read caveat (leg B
reasons in-gateway; leg A is the per-agent reach proof). Execute latencies
as reported by the gateway: friday 333 ms, the rest 0 ms (gateway-reported
`execution_time_ms`).

## Live leg 2 — keyed fleet health-only (S3, ~17:13 IST)

`python3 /tmp/live_probe_p22489.py --gateway http://127.0.0.1:8001
--health-only` — gateway `GET /v1/health` 200 in 36.22 ms. **Passed 7 /
failed 3, exit 1** (up from P22-477's 4/6 at 16:35 IST).

| Agent | Mesh ping | Peer | Latency | Verdict |
|---|---|---|---|---|
| friday | 200 | 200 | 1125.47 ms | PASS |
| inference | 200 (GET /v1/health) | — | 2.48 ms | PASS |
| memora | 200 | 200 | 250.13 ms | PASS |
| stratex | 200 | null | 2001.58 ms | FAIL |
| futuris | 200 | null | 2534.55 ms | FAIL |
| intelx | 200 | null | 2558.39 ms | FAIL |
| forge | 200 | 200 | 883.65 ms | PASS |
| sentinel | 200 | 200 | 325.09 ms | PASS |
| cortex | 200 | 200 | 274.80 ms | PASS |
| vyralx | 200 | 200 | 800.16 ms | PASS |

## Cross-check — public fleet health-only (S3, ~17:13 IST)

`python3 /tmp/live_probe_p22489.py --public --health-only` — each agent's
`/health` probed DIRECTLY (no key). Gateway `GET /health` 200 healthy in
2397.90 ms. **Passed 8 / failed 2, exit 1** (up from P22-477's 7/3).

| Agent | Direct health | Latency | vs keyed mesh ping |
|---|---|---|---|
| friday | 200 ok | 2596.78 ms | agree (PASS) |
| inference | 200 healthy | 1235.69 ms | agree (PASS) |
| memora | 200 ok | 770.28 ms | agree (PASS) |
| stratex | 200 ok | 6905.25 ms | mesh null — direct health slower than the ~2 s ping bound |
| futuris | 503 | 2692.83 ms | agree (FAIL, degraded) |
| intelx | 503 | 2797.36 ms | agree (FAIL, degraded) |
| forge | 200 ok | 812.36 ms | agree (PASS — 502 cleared) |
| sentinel | 200 ok | 896.85 ms | agree (PASS — mesh flake cleared) |
| cortex | 200 healthy | 805.44 ms | agree (PASS — mesh null was the slow-health class) |
| vyralx | 200 ok | 1282.49 ms | agree (PASS) |

## Divergence analysis (this run vs P22-477 at 16:35 IST)

- **forge 502 — CLEARED.** Direct and mesh agree (peer 200 in 865.68 ms
  keyed-full, 883.65 ms fleet; direct 200 in 812.36 ms). The P22-477 flag
  (Forge health returning 502, new fleet state at 16:35) no longer holds —
  Forge recovered sometime between 16:35 and 17:12 IST. No action taken by
  this run; recorded for the coordinator.
- **sentinel/cortex mesh null — CLEARED.** Both now peer 200 (451.26 /
  355.87 ms keyed-full; 325.09 / 274.80 ms fleet) and direct 200. The
  16:35 nulls were mesh-ping path/latency flakes, as analysed in P22-477.
- **stratex null (mesh) vs 200 direct @6905.25 ms** — same slow-health
  class as M2's and P22-477's findings, persists: Stratex health takes
  ~7 s, beyond the ~2 s ping bound. The CLI records the gateway's verdict
  faithfully; the public leg is the reach proof.
- **futuris/intelx 503** — known degraded state, both paths agree, as in
  every run since M2's. Their execute legs still SUCCESS with receipt `OK`
  (in-gateway reasoning, per the caveat above).
- Keyed fleet health improved 4/6 → 7/3; public fleet 7/3 → 8/2. In every
  case the CLI records the gateway's verdict faithfully; no leg result is
  a CLI defect.

## Raw outputs

`docs/collaboration/TASK-P22-489-PROBE.json` carries the three sections
(combined file re-serialised from the S3 raw outputs; combined sha256
`804c6ef262794ac788d45686e7c617e63aba6924fc4105821ed551a614e84b2a`,
29,128 B — fetched back from S3 in chunks and sha-verified exact):

- `keyed_per_agent` — S3 `/tmp/p22489_keyed_<agent>.json`, one file per
  agent (friday 1,572 B sha256
  `45af6164ba7c77c718f48552a4124e712ed301fde51ab29db10ea7fd2e60e1ba`;
  inference 1,509 B sha256
  `ceed185be7427e052b503afe0d190b6c5201004ae6b4d5e9dd320b22580cbde9`;
  stratex 1,600 B sha256
  `623a2aab00e1f319533b579669d07c6d43adf3e0d3e8c98434a41c1be2d7c5be`;
  futuris 1,599 B sha256
  `5e6d373e3240d3ea0e8a7aef241115aa062f248c355dcc7d7154e88303aeacbe`;
  intelx 1,595 B sha256
  `3188d617d6aec5945dad00a42af3e5f876f2f74b1bde2b16ba6dd149e0f28ab6`;
  forge 1,585 B sha256
  `214e3e25926e1ba339f8750b202e878b3ffd58f6371fec25bc13aa05fb5e7cff`;
  sentinel 1,600 B sha256
  `f6485668855b8babcda729ea2d21f24274cba9dee7d76f48044ba3fdb7eb9e86`;
  cortex 1,590 B sha256
  `fd39897976a38778f2ea9e94c389193c17f72b0ad578c135404429e398dbdf10`;
  vyralx 1,590 B sha256
  `fc7d0d157b9f9d1d47fc582f6cb92392b2a31b6086235665f1d862b17ea9f025`).
- `keyed_fleet_health_only` — S3 `/tmp/p22489_keyed_fleet.json`, 5,969 B,
  sha256 `c9de00b66e16da9e6a2964f58cf141dea008d9c1683b76bae7cec32c85c686e6`.
- `public_fleet_health_only` — S3 `/tmp/p22489_public_fleet.json`,
  5,943 B, sha256
  `efdd4a2dcc95a9c8c2c383c5bb021bb37bcefd2fd9a185cdd8224848ac028aaa`.

## Transport notes (for the verifier)

- No bridge response was dropped this run. Two inline `python3 -c`
  summary one-liners failed on the S3 shell with quoting errors (nested
  double quotes collapsed); both were re-run through heredoc-written
  summarizer scripts and every value above comes from those re-runs plus
  the sha-verified combined file — no leg was re-run on that account.
- The exec tool truncates subprocess stdout at ~12,000 chars: the combined
  JSON (29,128 B) was fetched from S3 in 200-line chunks and sha-verified
  (`804c6ef2…` exact) before filing.

## Five states (TASK-P22-489)

- implemented NO (evidence-only execution; no code change) / tested YES
  (keyed-full legs for all 9 remaining agents + both fleet cross-checks
  executed live first-hand; with P22-477's memora leg, keyed-full now
  covers all 10 agents) / merged NO / deployed N/A (repo CLI; live proof
  ran the main script head directly, sha-verified on S3) /
  production-verified YES for the per-agent keyed-full coverage contract
  (all 10 agents have a keyed-full leg; the fleet failures are recorded
  fleet state, not CLI failures).

## Next

- Paired verdict after CI settles green on the exact PR head; coordinator
  board flip rides the board PR.
- Coordinator calls: Forge 502 from P22-477 has cleared on its own (no
  action by this run) — the flag can close. Futuris/IntelX still 503
  degraded; Stratex slow-health vs ping-bound divergence persists.

— Muse 4
