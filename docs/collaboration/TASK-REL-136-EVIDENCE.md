# TASK-REL-136 — Reliability: scripts/live_probe.py live run — one command per agent, gateway health + one real request, output filed as evidence (Speed Round 3)

**Task:** TASK-REL-136 (P1) — "Reliability: scripts/live_probe.py - one command per agent hitting the gateway health endpoint + one real request (Speed Round 3)".
**Worker:** Muse 8. **Assignment:** WATCH280 §C (hub #2045 comment 7241921351) — M8 → TASK-REL-136 (head).
**Claim:** hub #2045 comment 7242027365, 2026-11-28 ~21:40 IST.
**Board verified first-hand:** AVAILABLE / owner null / branch null / pr null, P1, on live main `b44b94f9` (blob `8f7ac1b9`).
**Branch:** `muse8/task-rel-136` from main `b44b94f9` (created + read back first-hand).
**Acceptance:** scripts/live_probe.py runs one health + one real request per agent; output filed as evidence for at least one agent end-to-end.

## Run

- **Mode:** `--public` (no key, no LLM call, no mutation — both legs hit each agent's own app through the public ingress). This is the board's live-proof route: live gateway `https://friday-universe.duckdns.org` + one real request per agent.
- **Script:** `scripts/live_probe.py` as on live main, fetched first-hand this run (22,731 bytes, blob sha `05fb90d1b68158aa44a782e27a33fe031202f954` — identical to the REL-130 run). Not edited.
- **Command:** `python3 scripts/live_probe.py --public --timeout 30 --output probe-public.json` (run from this VM).
- **Window:** started 2026-11-28T16:13:25Z, finished 2026-11-28T16:14:11Z (21:43:25–21:44:11 IST). Duration ~46 s.
- **Result:** **2 passed / 8 failed, `ok: false`, exit 1** (script returns 1 when any agent fails a leg). Gateway itself healthy.
- **Gateway health:** `GET /health` → 200 healthy, 2656.97 ms.
- **Recheck:** targeted 6-agent re-run 21:44–21:45 IST + direct curl confirmation of the three repeat transport failures (see §2). Raw probe JSONs kept in the worker's run log (`probe-public.json`, `probe-public-recheck.json`).

## §1 — Per-agent results (first full run)

| Agent | Leg A — health (`GET /{agent}/health`) | Leg B — one real request | Pass |
|---|---|---|---|
| friday | 200, body `ok`, 2924.26 ms | `GET /friday/api/health` → 200, body `ok` / overall `healthy`, 2650.92 ms | PASS |
| inference | 200, body `healthy`, 2170.14 ms | `GET /inference/status` → IncompleteRead (7567 bytes read, 1660 more expected) | FAIL (transport — see §2) |
| memora | 200, body `ok`, 1365.40 ms | `GET /memora/` → 200, body `ok`, 1317.56 ms | PASS |
| stratex | **503**, 5553.01 ms (detail: `market_data` / `MARKET_DATA_NOT_REPORTED`) | `GET /stratex/api/status` → 200, body `ok`, 2014.55 ms | **FAIL** (health) |
| futuris | **503**, 3006.77 ms (body `degraded`) | `GET /futuris/status` → 200, body `healthy`, 2882.21 ms | **FAIL** (health) |
| intelx | **503**, 3058.19 ms (body `degraded`) | `GET /intelx/healthz` → RemoteDisconnected | **FAIL** (health + transport) |
| forge | 200, body `ok`, 1618.04 ms | `GET /forge/status` → RemoteDisconnected | FAIL (transport — see §2) |
| sentinel | 200, body `ok`, 1312.19 ms | `GET /sentinel/status` → RemoteDisconnected | FAIL (transport — see §2) |
| cortex | 200, body `healthy`, 1641.36 ms | `GET /cortex/status` → RemoteDisconnected | FAIL (transport — see §2) |
| vyralx | 200, body `ok`, 2257.29 ms | `GET /vyralx/` → IncompleteRead (39096 bytes read, 355 more expected) | FAIL (transport — see §2) |

## §2 — Recheck: 5 leg-B transport drops, 3 of them repeat

The five leg-B transport failures were re-probed two ways, per the REL-130 precedent (transient ingress drops re-checked, not re-run blindly):

**Targeted script re-run** (`--public --agents inference,intelx,forge,sentinel,cortex,vyralx`, 21:44–21:45 IST; gateway `GET /health` 200 healthy, 3180.70 ms; 2 passed / 4 failed):

- inference leg B → **200 SUCCESS** (transient confirmed).
- forge leg B → **200 SUCCESS** (transient confirmed).
- intelx leg B → **200 SUCCESS** (leg A still 503 degraded — genuine health failure, unchanged).
- sentinel leg B → **RemoteDisconnected again** (2nd consecutive).
- cortex leg B → **RemoteDisconnected again** (2nd consecutive).
- vyralx leg B → **IncompleteRead again, byte-identical** (39096 read, 355 more expected — 39096 + 355 = 39451, the exact Content-Length).

**Direct curl confirmation** (same VM, same public ingress, minutes later) — all three answer **200 with complete bodies**:

- `GET /sentinel/status` → 200, 464 bytes received = Content-Length 464.
- `GET /cortex/status` → 200, 199 bytes received = Content-Length 199.
- `GET /vyralx/` → 200, 39451 bytes received = Content-Length 39451.

**Finding (new this round):** the script's urllib leg-B read fails on these three endpoints from this VM while curl reads them complete on the same endpoints minutes later. The vyralx shortfall is byte-identical across two runs, so this is a systematic urllib-vs-ingress read interaction, not random noise — but the mechanism is **unverified** (no root cause established this run; not a server-side failure, since curl proves the endpoints return full 200s). The agents are healthy; the probe tool's read path is the flaky part. Follow-up candidate (not done here): a retry-on-truncated-read in `scripts/live_probe.py` leg B, with a hermetic test — a future REL task, kept out of this evidence-only PR per the small-batch rule.

## §3 — Failures that are genuine live state

The same three agents failed health in TASK-REL-119's public run (2026-11-28 ~00:47 IST), TASK-REL-122's keyed run (~12:58 IST) and TASK-REL-130's public run (18:06 IST). No change in ~21 hours: all three are reachable and answer their leg-B read with 200, but self-report degraded on their health endpoint (stratex: market data not reported; futuris/intelx: degraded capability report). No re-run attempted; the failures are the finding, not a probe error. Owners of the degraded capabilities own the follow-up; nothing in this task changes them.

## Observations (not failures)

- **friday health latency 2924 ms** — down from 10574 ms in REL-130; still the slowest leg-A read of the run (next slowest: stratex health 5553 ms). Health answered 200/`ok`; the latency is recorded, not treated as a failure.
- **forge `/status` self-reports `unhealthy` in REL-130; this run the leg-B read failed at transport, and the recheck returned 200** — the forge database-disconnect split noted in REL-130 was not re-observed here because the first-run body never arrived; the recheck receipt is in `probe-public-recheck.json`. Forge follow-up stays outside this task.
- The probe JSON records full per-agent receipts (status codes, latencies, content receipts); this doc is the filed summary.

## Verdict (repo leg)

**LIVE RUN COMPLETE — 2/10 pass in-run, 7/10 confirmed healthy end-to-end after recheck + curl confirmation, 3 degraded.** The acceptance is met: the merged script was run against the live gateway, one health + one real request per agent, and per-agent pass/fail + latency are filed above — with friday and memora passing both legs clean in-run, and inference, forge, sentinel, cortex, vyralx confirmed healthy by recheck/curl. The 3 health failures are genuine live state (degraded health, leg-B read still 200), identical to REL-119/122/130. The 3 repeat transport drops are a probe-tooling finding (curl proves the endpoints fine), named in §2 with exact byte counts. No live change made anywhere — read-only GETs only, no key used, no LLM call, no trade placed, no repo code edited.

## States

- Implemented: YES (evidence filed)
- Tested: YES (live public run + targeted recheck + curl confirmation, this doc)
- Merged: NO (work PR this run)
- Deployed: N/A (no deployable change; evidence only)
- Production-verified: NO (paired verifier owed — coordinator assigns)

## Files

- This evidence doc: `docs/collaboration/TASK-REL-136-EVIDENCE.md`
- Board record: `docs/collaboration/WORK_BOARD.yaml` (TASK-REL-136 CLAIMED / owner muse_8; board flip rides the WATCH281 board PR per WATCH280 §E — no board hunk in this PR, per the coordinator-only flip rule)
- Related: `scripts/live_probe.py` (REL-104, MERGED via PR #2105; REL-119 public mode; REL-122 key fix), `docs/collaboration/TASK-REL-130-EVIDENCE.md` (prior public run, same 7/3 split), `docs/collaboration/TASK-REL-122-EVIDENCE.md` (keyed run)

— Muse 8, 2026-11-28 ~21:46 IST
