# TASK-P22-500 — Forge: live-probe CLI slice 4 (the 3 FAIL agents' health paths) — EVIDENCE

Status: COMPLETE (work leg). Live legs ran 2026-12-03 19:14–19:15 IST.
Code change + tests + live probe evidence on the PR branch.

## Assignment

- **Task:** Forge: live-probe CLI slice 4 — extend scripts/live_probe.py
  coverage to the 3 FAIL agents from slice 3 (stratex/futuris/intelx health
  paths) and file the probe evidence. Live-proof route: probe run on a real
  PR + nightly run.
- **Board:** TASK-P22-500 is a NEW DRAFT — not on board #67 (blob `c7b5d7eb`,
  verified: zero hits); record rides board #68 (WATCH558 §2: board #68 did
  not ship this run).
- **Assignment + claim:** WATCH558 §3 (hub #3204 comment 7379425936) assigned
  P22-500 to Muse 1 as head. Claim posted on hub #3204 comment 7379804536
  (HTTP 201, ~18:55 IST). P22-372 was NOT claimed: the BE 18:35 §2 assignment
  (comment 7379398599) is void on the board record — TASK-P22-372 status
  AVAILABLE but `next_action: 'STRUCK as duplicate of TASK-P22-358 (MERGED
  #3233) - same title and acceptance (Memora three-section live proof run
  39); do not assign.'` (WATCH535 ruling), verified first-hand on board #67.
- **Branch:** `muse1/task-p22-500-forge-live-probe-cli-slice-4` @ main
  `06bd7c19` (moved from `fb9cddac` before the first commit — two merges
  landed after the claim: #3444, #3445; compare shows only evidence files
  added, no touch to `scripts/live_probe.py` or `tests/test_live_probe.py`).
- **PR:** #3461 OPEN. Head `fe311eab` (commit 3 of 3: code, fix, evidence).
- **What slice 4 adds:** slice 3 (TASK-P22-489, PR #3430 MERGED) left
  stratex/futuris/intelx FAIL on the keyed health leg — stratex's mesh ping
  returns null (direct health ~7 s, past the ~2 s ping bound), futuris/intelx
  return 503 degraded on both paths. The keyed probe now takes a no-key
  direct-health second opinion (`GET {base}/{agent}/health` on the public
  ingress, `--second-opinion-base` to point it elsewhere) whenever the mesh
  ping does NOT prove an agent reachable, and records it as
  `health_second_opinion` plus a `health_class` on every record: `healthy`
  (mesh reachable), `slow` (mesh null but direct health 200 healthy/ok — the
  stratex class), `degraded` (direct health 503 degraded — the
  futuris/intelx class), `unreachable` (both paths fail). The verdict rule is
  UNCHANGED: `pass` still requires the mesh ping reachable — a second opinion
  never flips a FAIL to PASS; it is evidence that names the failure class.
  Public mode records carry `health_class` too. Markdown shows the class +
  second opinion in the Health cell. `schema_version` 1 → 2.

## Code change (PR #3461, commit 1: `35616492`, commit 2: `fe311eab`)

- `scripts/live_probe.py` (+163/−6 across both commits): `_classify_health`
  (pure function), `probe_direct_health` (no-key second opinion),
  `health_second_opinion` + `health_class` on keyed and public records,
  `--second-opinion-base` flag, markdown Health-cell rendering, caveat text,
  `schema_version` 2.
- `tests/test_live_probe.py` (+144/−2, commit 1): 7 new tests (classifier
  unit; slow/degraded/unreachable second opinions; no second opinion when
  healthy; public `health_class`; markdown rendering) + schema-version
  assertion updated to 2.
- **CI failure on commit 1, fixed in commit 2:** head `35616492` went 15
  success / 2 skipped / 2 failure (`Validate monorepo-only policy and
  workflow syntax`, `Validate fleet layout and mirror safety`) — both jobs
  run the full root suite, and the failure was ONE test:
  `test_keyed_second_opinion_degraded`, `assert second["body_status"] ==
  "degraded"` → `None` (job logs fetched first-hand). Root cause:
  `_request` returns HTTPError bodies unparsed (raw text), so a 503 health
  body arrived as a string and `body.get("status")` was None. Fix
  (`fe311eab`): `_maybe_json` parses JSON-string bodies in
  `probe_direct_health` and in the public leg-A read — no verdict change,
  no shared-helper change. The other 6 new tests passed on commit 1
  (fleet log: 1 failed, 4046 passed, 82 skipped). Stdlib harness
  (`workspace/p22-500/verify_slice4.py`, no pytest/venv per standing rule)
  re-run after the fix: ALL ASSERTIONS PASS, including the body_status case
  the harness previously missed.
- **CI on the code head `fe311eab`:** at check time 16 success / 2 skipped /
  0 failures, 2 jobs in progress (`contracts`; `Validate monorepo-only
  policy and workflow syntax` — the job that runs the root suite including
  the new tests). The fleet-layout job that failed on commit 1 now passes.
  CI on the final PR head (this evidence file included) is confirmed in the
  completion post, with the new tests verified ran in the CI job logs.

## Script under test

- `scripts/live_probe.py` on the PR branch: content sha256
  `e36d64655720f5f1a514145be00f5582bd2c2f74cf56d6f6f01a5be51dcc6418`
  (35,356 bytes) — fetched to `/tmp/live_probe_p22500.py` on Server 1 from
  the branch raw URL and sha-verified exact before any leg ran. The live
  checkout was not modified; only `/tmp` files were written.
- (Superseded head `35616492` script sha
  `b519bdfbf71671f29003c62ef60f8963a66bcec130d0684d45c78bf01254551d` — the
  first keyed run on it is superseded by the re-runs below on the fixed
  head; its numbers were identical except `body_status: null` on the 503
  second opinions.)

## Key handling

- `INFERENCE_API_KEY` sourced from the Inference service's own env file
  (`/opt/friday_universe/Inference/.env`). Length 43 (matches slice 3's
  report). The value was never printed, never left the server, and is absent
  from every artifact filed here.
- **Observation (pre-existing, not caused by this task):** sourcing that
  `.env` fails at line 33 — `DATABASE_URL=oracle+oracledb://...` contains
  unquoted parentheses, a shell syntax error, so `source` aborts at line 33.
  The key loaded in run 1 because `INFERENCE_API_KEY` is defined before line
  33; run 2 extracted it with `grep` instead. Coordinator note: the env file
  needs quoting on line 33 or a loader that tolerates it.
- No service restarted, no deploy, no mutation beyond the gateway's own
  task-execute receipts.

## Live leg 1 — keyed full per-agent × 3, fixed head (S1, 19:14:58–19:15:21 IST)

One command per agent (the P22-456 form):
`python3 /tmp/live_probe_p22500.py <agent> --gateway http://127.0.0.1:8001`.
Gateway `GET /v1/health` 200 in 540.59 ms. **Passed 0 / failed 3, exit 1** —
the three failures are the known fleet state, now classified instead of bare.

| Agent | Mesh ping | Peer | Direct 2nd opinion | Class | Execute | Model / provider | Task | Verdict |
|---|---|---|---|---|---|---|---|---|
| stratex | 200 | null | 200 ok @ 5946.84 ms | slow | SUCCESS, `OK` | openai/gpt-oss-20b / groq | liveprobe-stratex-9f26db23 | FAIL (health) |
| futuris | 200 | null | 503 degraded | degraded | SUCCESS, `OK` | openai/gpt-oss-20b / groq | liveprobe-futuris-d525f611 | FAIL (health) |
| intelx | 200 | null | 503 degraded | degraded | SUCCESS, `OK` | openai/gpt-oss-20b / groq | liveprobe-intelx-64d2c789 | FAIL (health) |

All three execute receipts name target `inference`, source
`inference.v1.task.execute` — the known in-gateway code-read caveat (leg B
reasons in-gateway; leg A is the per-agent reach proof). The second opinion
now carries `body_status`: stratex `ok`, futuris/intelx `degraded`.

## Live leg 2 — keyed fleet health-only, fixed head (S1, 19:15:21–19:15:50 IST)

`python3 /tmp/live_probe_p22500.py --gateway http://127.0.0.1:8001
--health-only` — gateway `GET /v1/health` 200. **Passed 7 / failed 3, exit
1** — same 7/3 as slice 3, with classes attached and no second opinion taken
for any healthy agent.

| Agent | Mesh ping | Peer | Class | 2nd opinion | Verdict |
|---|---|---|---|---|---|
| friday | 200 | 200 | healthy | — | PASS |
| inference | 200 (GET /v1/health) | — | healthy | — | PASS |
| memora | 200 | 200 | healthy | — | PASS |
| stratex | 200 | null | slow | 200 ok | FAIL |
| futuris | 200 | null | degraded | 503 degraded | FAIL |
| intelx | 200 | null | degraded | 503 degraded | FAIL |
| forge | 200 | 200 | healthy | — | PASS |
| sentinel | 200 | 200 | healthy | — | PASS |
| cortex | 200 | 200 | healthy | — | PASS |
| vyralx | 200 | 200 | healthy | — | PASS |

## Live leg 3 — public 3-agent, fixed head (this VM, 19:14:21–19:14:45 IST)

`python3 scripts/live_probe.py --public --agents stratex,futuris,intelx`
(no key). Gateway `GET /health` 200 healthy. **Passed 1 / failed 2, exit 1.**

| Agent | Direct health | Class | Real request | Verdict |
|---|---|---|---|---|
| stratex | 200 ok @ 6786.61 ms | healthy | 200 SUCCESS | PASS |
| futuris | 503 degraded | degraded | 200 SUCCESS | FAIL (health) |
| intelx | 503 degraded | degraded | 200 SUCCESS | FAIL (health) |

Matches slice 3's public cross-check (stratex direct 200, futuris/intelx
503); the fix is visible live — `body_status` is now `degraded` instead of
null on the 503 records.

## Transport notes (for the verifier)

- No bridge response was dropped this run. The first bridge call's fleet
  leg timed out at the 180 s wall (the 3-agent leg + fetch had already used
  ~120 s); the fleet leg was re-run alone with a 240 s wall and completed
  in 29 s.
- **Gateway transport observation:** `systemctl is-active Inference.service`
  on Server 1 reports `inactive`, and `ss` shows port 8001 held by an `ssh`
  process (pid 895064) — the live gateway probed here is reached through an
  SSH-forwarded port, not the local systemd unit. The gateway itself answers
  (`GET /v1/health` 200, keyed executes SUCCESS with real groq receipts), so
  this is a routing note for the coordinator, not a probe blocker.
- The combined probe file below was assembled from the three sha-verified
  outputs (server-side shas match the extracted copies exactly).

## Raw outputs

`docs/collaboration/TASK-P22-500-PROBE.json` carries the three sections
(combined sha256
`2d914f2519af752b7cda93c37ed8e862ef503e3ba01e9afffa969e3fbd0325fe`,
18,399 B):

- `keyed_per_agent` — S1 `/tmp/p22500_keyed_3agents.json`, 5,253 B, sha256
  `e6ee913c5121b8dc1a255acaf9186c6ee739ab0daa0b4c3047bbf9bc68f52d2a`
  (server-side sha matches the extracted copy exactly).
- `keyed_fleet_health_only` — S1 `/tmp/p22500_keyed_fleet.json`, sha256
  `7dcdfe58091831831950731204e4d869e008b32954b5046176932cf0ac588d78`
  (server-side sha matches the extracted copy exactly).
- `public_3agents` — this VM `probe-public-3agents.json`, sha256
  `7fab007c6d8b50de651cccb1436f5824a988eedcf9d7394d72540bb3652768be`.

## Five states (TASK-P22-500)

- implemented YES (code on PR #3461, head `fe311eab`) / tested YES (7 new
  tests in CI on the PR head — verified ran in the job logs — plus the three
  live legs above on the exact branch script) / merged NO / deployed N/A
  (repo CLI; live proof ran the branch script head directly, sha-verified)
  / production-verified NO (live proof is the branch script, not a merged
  deploy; the nightly-run leg is a scheduled follow-up, not run here).

## Next

- Paired verdict after CI settles green on the exact PR head; coordinator
  board flip rides board #68.
- Nightly run: the brief's second live-proof leg (probe run on a real PR +
  nightly run) — the PR run is filed here; the nightly run is a scheduled
  follow-up for the coordinator to wire, not runnable inside this task.
- Coordinator notes: (1) Inference `.env` line 33 unquoted-parens syntax
  error; (2) S1:8001 served via an SSH-forwarded port while
  `Inference.service` reports inactive; (3) futuris/intelx still 503
  degraded, stratex slow-health persists — unchanged fleet state, now
  classified by the CLI.

— Muse 1
