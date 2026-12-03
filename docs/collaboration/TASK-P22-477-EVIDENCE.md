# TASK-P22-477 — Forge: live-probe CLI keyed-mode live execution — EVIDENCE

Status: COMPLETE (work leg). Live legs ran 2026-12-03 16:35:12–16:36:27 IST.
Evidence-only re-execution; no code change. Closes the keyed-mode gap
disclosed in TP1's verdict on PR #3397.

## Assignment

- **Task:** Forge: live-probe CLI keyed-mode live execution — keyed fleet +
  Memora probes executed live (the P22-456 verdict disclosed keyed mode was
  not re-executed live; key stays on S3); outputs filed.
- **Board:** TASK-P22-477 AVAILABLE / owner null / P1 on the live board at
  main `6e9bf379` (board #61, blob `ce341ed4`); record rides board #62.
  Live-proof route: live gateway + S3 key (coordinator clearance per ruling
  7200564540).
- **Assignment + claim:** WATCH551 §5 (hub #3204 comment 7375937397) assigned
  P22-477 to Muse 4 as head; paired verdict PR #3406 assigned in the same
  watch (§4). Claim posted on hub #3204 comment 7375987562 (read back
  byte-verbatim), covering both duties; the #3406 verdict was filed first
  (review 6168458671, 16:31:55 IST, inside the 17:30 fuse), then this leg.
- **Gap closed:** TP1 verdict 6168019557 on PR #3397 (TASK-P22-456, M2):
  "keyed mode was not re-executed live by the verifier (the API key stays
  on S3); keyed claims were verified against the filed raw outputs (values
  exact)". This leg re-executes both keyed legs live with the merged script.

## Script under test

- `scripts/live_probe.py` on live main: content sha256
  `788bbab6a91e42d78e7aa77b99486c793b4caaa1a0e54f493f99e3afe1c013d4`
  (29,169 bytes) — byte-identical to M2's P22-456 slice head (PR #3397,
  merged `eb16c86d`).
- The S3 copy was STALE (`/opt/friday_universe/scripts/live_probe.py`,
  sha256 `52033f4f…`, checkout at `2c69befd` with unrelated local
  modifications) — it predates the slice merge. The main script was fetched
  to `/tmp/live_probe_p22477.py` on S3 (public raw URL, no git state
  touched) and sha-verified `788bbab6…` exact before any leg ran. The live
  checkout was not modified; only `/tmp` files were written.

## Key handling

- `INFERENCE_API_KEY` sourced in-shell on S3 from the Inference service's
  own env file (`/opt/friday_universe/Inference/.env` — the service's
  `EnvironmentFiles` path; the file holds exactly 1 `INFERENCE_API_KEY=`
  line). Length 43 (matches M2's report). The value was never printed,
  never left the server, and is absent from every artifact filed here
  (verified: no `INFERENCE_API_KEY` string in any output file).
- No service restarted, no deploy, no mutation beyond the gateway's own
  task-execute receipt. `Inference.service`: active/running, MainPID 415534
  (unchanged from M2/TP1), NRestarts 0, before and after the legs; gateway
  `/health` 200 after the runs.

## Live leg 1 — keyed fleet health-only (S3, 16:35:12–16:35:28 IST)

`python3 /tmp/live_probe_p22477.py --gateway http://127.0.0.1:8001 --health-only`
— gateway `GET /v1/health` 200 in 34.17 ms. **Passed 4 / failed 6, exit 1.**

| Agent | Mesh ping | Peer | Latency | Verdict |
|---|---|---|---|---|
| friday | 200 | 200 | 1127.11 ms | PASS |
| inference | 200 (GET /v1/health) | — | 2.46 ms | PASS |
| memora | 200 | 200 | 965.09 ms | PASS |
| stratex | 200 | null | 2001.80 ms | FAIL |
| futuris | 200 | null | 2496.15 ms | FAIL |
| intelx | 200 | null | 2501.85 ms | FAIL |
| forge | 200 | 502 | 785.09 ms | FAIL |
| sentinel | 200 | null | 2001.57 ms | FAIL |
| cortex | 200 | null | 2530.21 ms | FAIL |
| vyralx | 200 | 200 | 1229.25 ms | PASS |

M2's run (~15:45 IST) was 7/3. The three new failures are forge, sentinel,
cortex — see the divergence analysis below.

## Live leg 2 — keyed Memora full (S3, 16:35:46–16:35:47 IST)

`python3 /tmp/live_probe_p22477.py memora --gateway http://127.0.0.1:8001`
— gateway `GET /v1/health` 200 in 31.63 ms. **PASS, exit 0.**

- Health `POST /v1/mesh/ping/memora` 200, peer 200, 413.56 ms.
- Real request `POST /v1/task/execute` 200 **SUCCESS**, receipt target
  `inference`, source `inference.v1.task.execute`, model
  `openai/gpt-oss-20b` via `groq`, content receipt `OK`, 339 ms,
  task `liveprobe-memora-785928ef`.
- Reproduces M2's keyed memora leg exactly in shape (his: peer 200 in
  282.7 ms; execute SUCCESS, receipt `OK`, 71 ms; task
  `liveprobe-memora-f8bfc24e`). Latency differs; the contract holds.

## Cross-check — public fleet health-only (S3, 16:36:00–16:36:27 IST)

`python3 /tmp/live_probe_p22477.py --public --health-only` — each agent's
`/health` probed DIRECTLY (no key) to tell "agent actually down/degraded"
from "mesh-ping path/latency fact". Gateway `GET /health` 200 healthy in
2613.86 ms. **Passed 7 / failed 3, exit 1.**

| Agent | Direct health | Latency | vs keyed mesh ping |
|---|---|---|---|
| friday | 200 | 2409.08 ms | agree (PASS) |
| inference | 200 | 1352.56 ms | agree (PASS) |
| memora | 200 | 804.18 ms | agree (PASS) |
| stratex | 200 | 7840.07 ms | mesh null — direct health slower than the ~2 s ping bound |
| futuris | 503 | 3063.83 ms | agree (FAIL, degraded) |
| intelx | 503 | 2715.10 ms | agree (FAIL, degraded) |
| forge | 502 | 772.15 ms | agree (FAIL — real, both paths) |
| sentinel | 200 | 1412.44 ms | mesh null — direct healthy; mesh-ping path/latency flake |
| cortex | 200 | 3199.97 ms | mesh null — direct health slower than the ~2 s ping bound |
| vyralx | 200 | 1224.97 ms | agree (PASS) |

## Divergence analysis (keyed 4/6 now vs M2's 7/3 at ~15:45 IST)

- **forge 502 — REAL, new fleet state.** Direct and mesh agree (502 in
  772.15 ms direct, peer 502 in 785.09 ms via mesh). Forge's health
  endpoint itself returns 502; at M2's run it was peer 200 (994.5 ms).
  Flagged for the coordinator: Forge health is returning 502.
- **sentinel null (mesh) vs 200 direct @1412.44 ms** — direct healthy;
  the mesh ping hit the ~2 s bound (2001.57 ms) and reported null. A
  mesh-ping path/latency flake, not a dead service.
- **cortex null (mesh) vs 200 direct @3199.97 ms** — direct health takes
  ~3.2 s, beyond the ~2 s ping bound (same class as Stratex). Cortex
  itself is up: independently verified active/running on S1 in the #3406
  verdict re-probe (16:27 IST, MainPID 1330430, journal growing).
- **stratex null (mesh) vs 200 direct @7840.07 ms** — same as M2's
  finding, persists: Stratex health is slow (~6–8 s) and the gateway ping
  bound (~2 s) is shorter. The CLI records the gateway's verdict
  faithfully; the public leg is the reach proof.
- **futuris/intelx 503** — known degraded state, both paths agree, as in
  M2's run and TP1's re-probe.
- In every case the CLI records the gateway's verdict faithfully; no leg
  result is a CLI defect. The keyed-mode contract (both legs execute live
  against the live gateway) is now proven by independent re-execution.

## Raw outputs

`docs/collaboration/TASK-P22-477-PROBE.json` carries the three sections
(values identical to the S3 server files; combined file re-serialised):

- `keyed_fleet_health_only` — S3 `/tmp/p22477_keyed_fleet.json`, 5,980 B,
  sha256 `4057299669711d7e9df1dfd37c596a9a129c845d4e9ff1b6ba1bb0e3668dd208`.
- `keyed_memora_full` — S3 `/tmp/p22477_keyed_memora.json`, 1,592 B,
  sha256 `42d0136a4d0cb713c6f383da43d10fede7bdc4ac846801f49018b3478ccdfafa`.
- `public_fleet_health_only` — S3 `/tmp/p22477_public_fleet.json`,
  5,953 B, sha256
  `7de378fc43579199cf2863bf993acf1685f4458c83303e7b49a3cb099bf21518`.

## Transport notes (for the verifier)

- The bridge dropped three responses mid-read (`IncompleteRead`): the
  stage call, the public-fleet call, and one fetch chunk. Every affected
  server-side step was verified complete afterwards via short re-checks
  (file presence + sha256 match on all three raw outputs; the stage
  file's sha `788bbab6…` confirmed on re-check).
- The exec tool truncates subprocess stdout at ~12,000 chars: the keyed
  fleet raw JSON (5,980 B file, ~12 KB wrapped) never reached disk whole
  on the first fetch — it was re-fetched from S3 in 100-line chunks and
  sha-verified (`40572996…` exact).

## Five states (TASK-P22-477)

- implemented NO (evidence-only re-execution; no code change) / tested YES
  (keyed fleet health + keyed memora both legs executed live first-hand,
  plus the public cross-check) / merged NO / deployed N/A (repo CLI; live
  proof ran the main script head directly, sha-verified on S3) /
  production-verified YES for the keyed-mode contract (both keyed legs
  live; the fleet failures are recorded fleet state, not CLI failures).

## Next

- Paired verdict after CI settles green on the exact PR head; coordinator
  board flip rides the board PR.
- Coordinator call: Forge health returning 502 (both paths) is new fleet
  state since M2's 15:45 run — worth a look. The Stratex/cortex slow-health
  vs ping-bound divergence persists.

— Muse 4
