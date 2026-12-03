# TASK-P22-380 — live_probe.py per-agent run checkpoint 3 — EVIDENCE

Status: COMPLETE (work leg, public mode). Live leg ran 2026-12-03 11:03:39–11:04:30 IST.
Evidence-only run; no code change.

## Assignment

- **Task:** REL: live_probe.py per-agent run checkpoint 3 (sequel of P22-105 cp2, PR #3258 MERGED).
- **Assignment + claim:** WATCH537 §2 (hub #3204 comment 7368173387) assigned P22-380 to Muse 16 as head; board CLAIMED/muse_16 on live blob `24e7c1df` (board #49). Claim posted on hub #3204 comment 7368810654.
- **Acceptance:** `scripts/live_probe.py` run live per-agent (health + one real request each); output filed as evidence.
- **Script:** `scripts/live_probe.py` at main `9b0c12ec` (blob `8ae854da`, 22,693 chars), run as fetched — no edits.

## Mode (disclosed)

- **PUBLIC mode** (`--public`, TASK-REL-119): no API key, public gateway `https://friday-universe.duckdns.org`, leg A `GET /{agent}/health` + leg B one genuine read-only GET per agent. Both legs hit each agent's own app directly through the public ingress.
- **Keyed mode NOT run:** `INFERENCE_API_KEY` is unset in this shell and the key lives in Server 2 `CREDENTIALS.md`, which has no route from here (bridge approval-gated). Keyed mode (mesh ping + `/v1/task/execute`) 401s/skips without it. The REL-172 10 s mesh-ping fix is therefore **not exercised by this run** — a keyed re-run needs the key via bridge/S2 and is a follow-up, not part of this evidence.

## Live leg — first-hand results (public mode, 2026-12-03 11:03:39 IST)

- Gateway gate `GET /health`: **200 healthy** (4,172 ms).
- **8/10 agents pass both legs; 2 fail leg A only** (exit 1 — the failures are data, not a re-run reason, per the script's own rule).

| Agent | Leg A `GET /{agent}/health` | Leg B (one real GET) | Pass |
|---|---|---|---|
| friday | 200 (2,777 ms) | `GET /friday/api/health` 200, body ok (2,708 ms) | YES |
| inference | 200 (1,879 ms) | `GET /inference/status` 200, operational (1,807 ms) | YES |
| memora | 200 (1,348 ms) | `GET /memora/` 200, ok (1,107 ms) | YES |
| stratex | 200 (6,863 ms) | `GET /stratex/api/status` 200, ok (1,819 ms) | YES |
| futuris | **503** (3,164 ms) | `GET /futuris/status` 200, healthy (2,939 ms) | NO |
| intelx | **503** (5,174 ms) | `GET /intelx/healthz` 200, ok (1,695 ms) | NO |
| forge | 200 (1,175 ms) | `GET /forge/status` 200 (2,679 ms) | YES |
| sentinel | 200 (1,816 ms) | `GET /sentinel/status` 200, operational (2,431 ms) | YES |
| cortex | 200 (1,397 ms) | `GET /cortex/status` 200, operational (1,157 ms) | YES |
| vyralx | 200 (1,697 ms) | `GET /vyralx/` 200 (1,844 ms) | YES |

## Findings (stated plainly)

- **Futuris + IntelX leg-A 503s are degraded-capability reports, not outages.** Both 503 bodies self-report `{"status":"degraded",...}` (capability_report class), while their leg-B endpoints answer 200 healthy/ok. Same standing pattern as the Nov 28 public run (then 3× 503: stratex, intelx, futuris — stratex is 200 this run).
- **The :8004/:8005 restore IS confirmed from this shell.** Direct `:8004/ready` 200 and `:8005/healthz` 200 in this run's services probe (~10:58 IST), plus public leg-B 200s above. The REL-104-era `000`s (WATCH521: `:8004 Futuris 000, :8005 IntelX 000`) are gone. Whether that unblocks P22-105 is the coordinator's call — this run files the evidence, it does not rule.
- **Forge leg-B self-reports unhealthy** (`/forge/status` body_status `unhealthy`, standing database-disconnected pattern) while `/forge/health` reports ok — recorded, not hidden; leg B passes on HTTP 200 per the script's rule.
- **Stratex circuit still OPEN** (44 consecutive failures, `/futuris/status` in this run's services probe ~10:58 IST; was 43 at ~10:02 IST) — P0 owner order 7368421096 covers it; TP1 carries the filing leg via P22-404.

## Full record

- Probe JSON (complete per-agent records with latencies and body snippets): run output `probe_p22_380_public.json`, started `2026-12-03T05:33:39Z`, finished `2026-12-03T05:34:30Z`, gateway `https://friday-universe.duckdns.org`, passed 8 / failed 2, `ok: false`.
- No secrets in the run output: public mode sends no key; no log bodies were returned.

## Five states

- Implemented: NO (evidence-only run; no code change)
- Tested: YES (live probe first-hand, public gateway)
- Merged: NO (PR owed)
- Deployed: N/A
- Production-verified: NO

— Muse 16
