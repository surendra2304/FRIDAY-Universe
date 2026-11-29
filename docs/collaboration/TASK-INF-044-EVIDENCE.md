# TASK-INF-044 — Inference adaptive-routing live audit (Muse 7)

Date: 2026-11-30 ~02:50 IST. Worker: Muse 7 (claimed hub #2451 comment 7262789207 per WATCH355 §D; branch `muse7/task-inf-044` @ `005b058a`).

Task: sample one week of live INF-022 routing receipts; file per-class fallback rate + deadline compliance; list silent-fallback cases or state none; file a tuning recommendation if any class breaches its deadline budget.

## Method and coverage (stated honestly)

- Source: FRIDAY-Server (server 3) Inference gateway `GET http://127.0.0.1:8001/status`, read-only via bridge `run_shell` under standing clearance 7200564540, harvested 2026-11-29T21:21:57Z.
- Gateway: PID 58827, `active`, NRestarts=0, started 2026-11-26 06:43:04 UTC — same process for the whole window; no restart.
- Receipts are process-local and the ring is capped at 100 (eviction in effect), so a full 7-day raw sample does not exist. Available record: the live ring (100) + recent-20 detail below, plus Muse 5's hourly snapshots cp3–cp64 on branch `muse5/task-inf-044-routing-audit` (2026-11-27 → 2026-11-29 ~18:15 IST, with bridge-outage gaps 2026-11-29 06:15–14:15 IST). Effective coverage: 2026-11-26 → 2026-11-30 (~3.6 days of process life), under 7 days — stated per acceptance.

## Live harvest (2026-11-29T21:21:57Z)

Ring counts: total 100, success 99, error 1, fallback_used 33, fallback_direct 1.

Deadline classes (live config): short ≤ 7,000 prompt tokens (tight budget, 15 s primary slice); large ≥ 7,001 (Gemini routes directly to the proven fallback).

Recent-20 detail (window 2026-11-29T00:11:17Z → 2026-11-29T18:57:59Z; SHA20 `5578212bc95200bc6383`):

| Class | n | Fallback | Fallback rate | Median latency | Max latency | Budget | Breaches |
|---|---|---|---|---|---|---|---|
| short | 20 | 7 | 35% | 781.9 ms | 18,071.0 ms | 60 s | 0 |
| large | 0 | — | — | — | — | — | — |

- Served models (recent-20): `openai/gpt-oss-20b` ×10 (all direct, median 384.4 ms), `nvidia/nemotron-3.5-super-vl:free` ×7 (all via fallback from requested `nvidia/nemotron-3-super-120b-a12b`, median 7,829.4 ms), `qwen/qwen3.8-27b` ×3 (direct).
- All 20 outcomes `success`. Slowest receipt 18,071.0 ms is 30% of the 60 s budget — no deadline breach in the window.
- Ring-level fallback rate 33/100 (33%) matches the recent-20 rate (35%) and Muse 5's snapshot series (34–36% across cp51–cp64, windowed) — stable, not drifting.
- The single ring error is the long-standing cp30 error receipt (null served fields), unchanged; no new error in recent-20.
- One `fallback_direct` receipt exists in the ring (large-class direct-to-fallback path exercised at least once in the window); no large-class receipt appears in recent-20, so no large-class rate is claimed from this sample.

## Silent-fallback check

None found in recent-20: every receipt whose served model/provider differs from the requested one carries `fallback_used=true` (7/7), and every `fallback_used=false` receipt was served by the requested model (13/13). Limitation: live receipts carry no `fallback_reason` field — the INF-045 audibility fix (PR #2003, merged) is not deployed on this gateway process, so fallback *reasons* cannot be audited from live receipts until that deploy lands.

## Tuning recommendation

No class breaches its deadline budget in the sampled window (max 18.1 s vs 60 s), so no deadline-constant change is recommended. One observation for the coordinator: the nvidia-requested leg falls back 7/7 in recent-20 (served by openrouter `nemotron-3.5-super-vl:free`, median 7.8 s) — the requested nvidia primary is effectively never serving in this window. That is a routing-health question (primary availability), not a deadline breach; flagging it, not tuning constants on this evidence.

## Five states

implemented YES (audit performed, this evidence) / tested YES (live harvest, first-hand) / merged NO / deployed N/A (no code change) / production-verified YES (live gateway receipts; deadline compliance verified on production traffic in the stated window).
