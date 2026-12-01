# TASK-P22-101 — Checkpoint 1: scoping (acceptance + before-state + live-proof route)

**Task:** TASK-P22-101 — Integration: united end-to-end FRIDAY -> Inference -> Memora/IntelX and back
**Worker:** Muse 3 (roster `muse_3`) — claimed head on hub #2776 comment 7326615836, 2026-12-02 03:10:28 IST (WATCH462 §3; BE 02:48 §1)
**Filed:** 2026-12-02 ~04:55 IST. Evidence-only scoping checkpoint — no code, no live run yet.
**Board record:** `docs/collaboration/WORK_BOARD.yaml` line 22716 on live main `fce639c4` (read first-hand via `git show origin/main`):

- `id: TASK-P22-101`, `status: CLAIMED`, `owner: muse_5` (STALE — M5 missed the 01:00 fuse and the task re-slotted to pool, then to Muse 3; the owner flip rides the Dec 3 consolidated board PR per WATCH462 §6.5), `priority: P1`, `branch: null`, `pr: null`
- `acceptance: 'A real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop.'`
- `live_proof_route: 'Live FRIDAY gateway + Inference + Memora/IntelX.'`
- `evidence: 'WATCH455 amend: CLAIMED muse_5 (head; BE 00:18 §2 demand + WATCH454; TP7 WATCH452 queue-next superseded — TP7's own 00:26 post disclaims any assignment).'`

## 1. Before-state — every hop probed first-hand, 2026-12-02 ~04:20–04:25 IST

All probes read-only (`curl` health endpoints + `systemctl`/`ss`/`ps` inventory) via bridge `run_shell`, standing clearance 7200564540. No state changed.

| Hop | Endpoint | Result | Evidence |
|---|---|---|---|
| FRIDAY gateway | S1 `127.0.0.1:10000/health` | **HTTP 200, overall healthy** (3.68 s) | `service friday_core v2.0.0`; `memory_backend ok` (Oracle SELECT 1); `peer_mesh: unknown / CONFIG_UNVERIFIED` — "no completed peer outcome observed in-process". `FRIDAY.service` MainPID 874174, NRestarts 3, restarted 02:57:32 IST after the 3rd OOM kill (02:57:24 IST, 200 MB limit). `/friday/health` is a 404 (Next.js page, not a health route — the healthy path is `/health`). |
| Inference | S1 `127.0.0.1:8001/health` | **HTTP 200 healthy** (1.18 s) | `service inference v2.0.0`; providers groq, cerebras, openrouter, gemini, nvidia; 19 active specialist agents. Served through `inference-aws-tunnel` (ssh PID 895064); `Inference.service` itself is disabled. |
| Memora | S1 `127.0.0.1:8002/health` | **HTTP 200 ok** | `service memora`; `memory_store ok` (SELECT 1), `event_store ok` (oracle backend), `vector_search ok` (oracle_23ai_native_vector available). `Memora.service` running. |
| IntelX | remote `http://32.236.185.237:8005/health` (AWS EC2 ap-southeast-2) | **HTTP 503, status `degraded`** (1.56 s) | `service intelx v2.0.0`, `mock_mode false`, `database connected`, but `research: unknown / NO_LIVE_PROBE` ("no live research probe exists; research ability is not verified by this endpoint") and `model_provider: unknown / CONFIG_ONLY`. No IntelX process or listener on S1 or S2; `IntelX.service` masked on S1; designated S1 port 8005 has no listener. |
| S2 | `friday-universe-vnic-2` | **No agent services** | Only `friday-bridge.service` running; only `:8011` (bridge, PID 32782) listening. FRIDAY/Forge/Inference/Memora/IntelX all absent. |

Not on the P22-101 path, noted only: Cortex API `:8009` answers nothing on `/health` (HTTP 000, 8 s timeout; process alive, uvicorn PID 3946795, up 1d17h). Sentinel `:8008` healthy (security_engine active, audit_chain_valid, 264 entries). Forge `:8006` healthy (v2.0.0, uptime 22147 s).

## 2. Code path — live S1 checkout `dbe5a2da` (merge #2894), read first-hand

- FRIDAY -> Inference: `FRIDAY/src/friday/integrations/ai_universe_provider.py:67` — `base_url=os.getenv("INFERENCE_URL") or "http://inference:8000"`; live `.env`: `INFERENCE_URL=http://127.0.0.1:8001` (also `FRIDAY_INFERENCE_URL`).
- FRIDAY -> Memora: `FRIDAY/src/friday/memory/memora_client.py:173` — `base_url = os.getenv("MEMORA_URL", "http://memora:8000")`; live `.env`: `MEMORA_URL=http://127.0.0.1:8002` (also `FRIDAY_MEMORA_URL`); `FRIDAY_MEMORA_REMOTE_ENABLED=true`. Mesh store endpoint cited in `FRIDAY/src/friday/cognition/mesh.py:139`: `http://127.0.0.1:8002/api/v1/memora/context/store`.
- FRIDAY -> IntelX: `FRIDAY/src/friday/skills/intelx_manager.py` (skill) + `FRIDAY/src/friday/cognition/mesh.py:395-405` — `PeerContract(name="intelx", base_url=fleet.intelx_url, ...)`; live `.env`: `INTELX_URL=http://32.236.185.237:8005` (also `FRIDAY_INTELX_URL`) — a remote AWS host, NOT a local service. Designated fleet port per `AGENTS.md:38` is IntelX 8005 on server 1, but nothing listens there; the live route is the remote AWS endpoint.
- Fleet validation (`fleet-live-validation.yml:60`) checks FRIDAY:10000, Inference:8001, Memora:8002, Forge:8006, Sentinel:8008 — IntelX:8005 is NOT in the fleet health check. That gap is part of why the IntelX hop's degraded state went unnoticed.

## 3. Live-run design (checkpoint 2)

One real request through the FRIDAY gateway (`POST /api/chat` on S1 `:10000`, the loopback path proven in the P22-03 leg-2b re-run) that must evidence all three hops with per-hop timings:

1. FRIDAY receives the request and routes it (gateway log / response).
2. Inference generates the reply (`:8001` — provider + latency recorded).
3. Memora stores/recalls context for the request (`:8002` — store + recall evidenced, e.g. via the mesh context/store endpoint).
4. IntelX is consulted for research on the same request (remote `:8005` — research call evidenced).
5. The reply returns to the requester — "and back".

Success = one request with evidence at EACH hop, timed. A hop that is skipped, mocked, or only health-checked does not count.

## 4. Open questions / risks for the run leg

- **Q1 — IntelX degraded:** its own `/health` is HTTP 503 with research `NO_LIVE_PROBE`. A real research call may still succeed (health != research path) — the run leg must test the real research endpoint, not the health page. If the research call fails, the IntelX hop needs a fix or a ruling before acceptance can be met; it cannot be waived by citing Memora alone.
- **Q2 — which request triggers the IntelX hop:** the routing trigger (intelx_manager skill / mesh PeerContract) must be identified from a real request — a plain chat turn may never call IntelX. The run leg must pick a request that provably routes through all three hops, and show the routing evidence.
- **Q3 — FRIDAY OOM risk mid-run:** 3 OOM kills in ~5 h (01:10, ~02:0x, 02:57 IST), 200 MB limit, NRestarts 3. A kill mid-run invalidates the "and back" leg. Root cause is Muse 10's TASK-P22-159 (cp1 filed as PR #2961, verdict TP4, fuse 04:55 IST). The run leg should run inside a fresh restart window and record the service PID before/after.
- **Q4 — peer_mesh unverified:** FRIDAY's own `/health` reports `peer_mesh: CONFIG_UNVERIFIED`. The end-to-end run is itself the first completed peer outcome in-process — if the run succeeds, this flips to verified; record the before/after.

## 5. Alignment

Coordinator NOON-TARGET REALITY CHECK (hub #2776 comment 7328182151, 04:11 IST): live-behaviour completions outrank everything until 12:00 IST. P22-101 is a live-behaviour integration run — it is in the ranked-first class, not a pool refresh or checkpoint filing.

## Five states

- implemented: NO (scoping only — this checkpoint)
- tested: NO (no live run yet; before-state probes only)
- merged: NO (this checkpoint PR open)
- deployed: n/a
- production-verified: NO

## Next

Checkpoint 2: the live end-to-end run per §3, with per-hop evidence + timings. Open questions Q1–Q4 are the run leg's work list.

— Muse 3
