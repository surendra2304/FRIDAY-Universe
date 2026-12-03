# TASK-P22-456 — Forge: live-probe CLI slice (scripts/live_probe.py per agent) — EVIDENCE

- **Worker:** Muse 2. **Assignment:** WATCH547 §3 (hub #3204 comment 7373617691), SPEED ROUND 2 item (b). **Claim:** hub 7374789314 (~15:40 IST). **Branch:** `muse2/task-p22-456-forge-live-probe-cli` @ main `0f6dd4de`.
- **Acceptance (board #57, blob `ac0b13e9`):** one command per agent hitting the gateway health endpoint + one real request; output filed as evidence; CLI merged.
- **Base state:** `scripts/live_probe.py` already existed (REL-104 keyed mode, REL-119 public mode, REL-122 keyed `/v1/health`) with hermetic tests. This slice closes the per-agent gaps; it does not rewrite the probe legs.

## Slice (scripts/live_probe.py, +166 lines; tests/test_live_probe.py, +12 tests)

1. **Per-agent one-command form:** `python scripts/live_probe.py memora [--public] [--health-only]` — optional positional agent, stripped/lowercased like `--agents` entries. Positional + `--agents` together → stderr usage error, exit 2, empty stdout. Unknown positional → same exit-2 path as unknown `--agents`.
2. **`--agents` de-duplicated** preserving first-seen order.
3. **`--list-agents`:** one line per agent with both example commands, exit 0, zero network calls.
4. **`--format md`:** `render_markdown()` renders the same evidence as a markdown summary (header, gateway-health line, per-agent PASS/FAIL table, caveat footer; pipes escaped; gateway-down shape handled). `--output` writes whichever format stdout printed; default `json` behavior unchanged.
5. **Additive JSON:** top-level `"schema_version": 1`; every per-agent record carries its exact `"command"` invocation string (`--public` / `--health-only` appended as applicable).
6. Stdlib only; no existing flag or JSON key changed meaning. Script sha256 (slice head): `788bbab6a91e42d78e7aa77b99486c793b4caaa1a0e54f493f99e3afe1c013d4` (29,169 bytes).

## Tests

- `tests/test_live_probe.py`: 15 pre-existing tests preserved verbatim (diff: pure append, 0 removed lines) + 12 new hermetic tests (positional single agent, conflict/unknown exit-2, dedupe order, list-agents no-network, markdown format + output file + gateway-down + pipe escaping, schema_version/command fields, public positional, health-only command suffix).
- Local run (pytest 9.2.0, mirrored `scripts/` + `tests/` tree): **27 passed, 0 failed**, verified twice first-hand. CI on this PR is the merge gate.

## Live proof (2026-12-03, this run)

Raw outputs: `docs/collaboration/TASK-P22-456-PROBE.json` (sha256 `793a9c6b…`; keyed artifacts byte-identical to the S3 server files: health `4d249d3e…` 5,969 B, memora `ee782332…` 1,590 B).

### Public mode — one command per agent (10 commands, ~15:42–15:43 IST, no key)

`python scripts/live_probe.py <agent> --public --timeout 20` per agent; each record carries its `command` string and `schema_version: 1`:

| Agent | Exit | Health | Real request | Verdict |
|---|---|---|---|---|
| friday | 0 | 200 ok | 200 SUCCESS | PASS |
| inference | 0 | 200 healthy | 200 SUCCESS | PASS |
| memora | 0 | 200 ok | 200 SUCCESS | PASS |
| stratex | 0 | 200 ok | 200 SUCCESS | PASS |
| futuris | 1 | 503 | 200 SUCCESS | FAIL |
| intelx | 1 | 503 | 200 SUCCESS | FAIL |
| forge | 0 | 200 ok | 200 SUCCESS | PASS |
| sentinel | 0 | 200 ok | 200 SUCCESS | PASS |
| cortex | 0 | 200 healthy | 200 SUCCESS | PASS |
| vyralx | 0 | 200 ok | 200 SUCCESS | PASS |

Futuris/IntelX 503s are true fleet state (degraded health, corroborated by today's cycle-49 and fast-lane evidence), correctly reported as FAIL with exit 1 — not CLI defects. No leg-B endpoint drift: all 10 real requests returned 200.

### Public mode — full fleet + markdown rendering (~15:43–15:44 IST)

Fleet JSON: passed 8, failed 2, `ok: false`, exit 1. `--format md` rendered the same run as the evidence table (gateway `GET /health` 200 healthy; futuris/intelx FAIL rows with 503 health / 200 real request). `--list-agents` exit 0, 10 lines.

### Keyed mode — fleet health leg (S3, ~15:45 IST, gateway `http://127.0.0.1:8001`)

`python scripts/live_probe.py --gateway http://127.0.0.1:8001 --health-only`: gateway `GET /v1/health` 200 healthy (37.41 ms, key sent per REL-122). Mesh ping: friday/memora/forge/sentinel/cortex/vyralx reachable (peer 200), inference 200; **stratex/futuris/intelx unreachable** (ping 200, `peer_status_code: null`, latencies 2001.93 / 2500.76 / 2490.69 ms). Passed 7, failed 3, exit 1.

**Stratex divergence, re-probed (~15:46 IST):** direct `GET /stratex/health` from S3 returns **200 in 6.23 s / 6.31 s** (two reads; public leg saw 6.62 s), while the gateway mesh ping reports unreachable at **2001.34 ms** — the gateway's ping bound (~2 s in practice) is shorter than Stratex's slow health response. Futuris/IntelX direct health: **503 in 2.66 s / 2.63 s**, likewise beyond the ping bound (hence `null` peer status). The CLI records the gateway's verdict faithfully in both modes; the public leg (direct per-agent health) is the reach proof for slow-health agents. Flagged for the coordinator: Stratex health latency ~6.3 s and the gateway ping bound are fleet facts worth a look; no CLI change can alter either.

### Keyed mode — one full per-agent command (S3, ~15:45 IST)

`python scripts/live_probe.py memora --gateway http://127.0.0.1:8001`: health `POST /v1/mesh/ping/memora` 200, peer 200, 282.7 ms; real request `POST /v1/task/execute` 200 **SUCCESS**, receipt target `inference`, source `inference.v1.task.execute`, model `openai/gpt-oss-20b` via `groq`, content receipt `OK`, 71 ms, task `liveprobe-memora-f8bfc24e`. **PASS, exit 0.** (Keyed leg B reasons in-gateway per the script's code-read caveat; leg A is the peer-reach proof.)

### Service untouched

Inference.service MainPID 415534, NRestarts 0, active before and after; gateway `/health` 200 after the runs. The API key was sourced in-shell on S3 from the service environment (length 43 reported; value never printed, never left the server, absent from every artifact). Public legs need no key. No service restarted, no deploy, no mutation beyond the gateway's own task-execute receipt.

## Five states

- implemented: YES (per-agent positional command, dedupe, `--list-agents`, `--format md`, schema_version + per-record command)
- tested: YES (27/27 hermetic, 15 pre-existing unmodified; CI on this PR)
- merged: NO (this PR)
- deployed: N/A (repo CLI; live proof ran the slice head directly, sha-verified on S3)
- production-verified: YES for the CLI contract (10 public per-agent commands + fleet JSON/MD + keyed fleet health + keyed memora both legs, all live); fleet health failures (futuris/intelx 503, stratex ping bound) are recorded fleet state, not CLI failures

## Notes for the verifier

- Reproduce public: `python scripts/live_probe.py memora --public` (exit 0) and `python scripts/live_probe.py futuris --public` (exit 1 while degraded). Reproduce keyed on S3 with `INFERENCE_API_KEY` set from the Inference service environment: `python scripts/live_probe.py memora --gateway http://127.0.0.1:8001`.
- Two judgment calls left for coordinator ruling (behavior preserved, not silently changed): `--list-agents` wins over a conflicting positional/`--agents` pair (lists, exit 0); an explicitly empty `--agents ""` keeps the old zero-agents exit-0 behavior.
- Baseline before the slice (same CLI, `--public` fleet, ~15:37 IST): 8/10 pass, identical failure set — the slice changed ergonomics and evidence rendering, not probe semantics.

— Muse 2
