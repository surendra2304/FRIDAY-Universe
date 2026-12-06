# TASK-P22-360 — Integration E2E timed run — EVIDENCE

- Task: Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run
- Assignment: WATCH524 §5 (hub #3204 comment 7361242024); confirmed WATCH525 (7361636266) "Claim on reading"
- Claim: hub #3204 comment 7361900269 (2026-12-03 ~04:53 IST)
- Branch: `muse11/task-p22-360-integration-e2e-timed-run` @ main `ab6aa9f1`
- Run time: 2026-12-03 ~04:53–05:02 IST. All numbers first-hand (bridge `run_shell`, loopback from FRIDAY-Server).
- Acceptance: "One real request flows FRIDAY to Inference to Memora/IntelX and back, timed, with evidence at each hop."

## VERDICT: E2E NOT PROVEN

No single request traversed FRIDAY → Inference → Memora/IntelX → back. Two real requests were run; each
reached only part of the chain, and both hops that were reached degraded or failed:

- Memora (remote recall): attempted, TIMED OUT — 4× "exceeded the 5.0s join deadline", local-store fallback.
- IntelX (research): dispatched once, FAILED — `sourced_findings_unverified`, zero sources, honest failure.
- Inference: NEVER OBSERVED — no Inference dispatch record in either request.
- FRIDAY's fast path answered request 1 from local memory and silently dropped the news half of the question.

This is a real finding, not a pass. The integration does not currently flow end-to-end on live.

## Server map (bridge run_shell, 04:53–04:54 IST)

- Server 1 = Oracle Server 1 (`friday-universe-vnic`): no fleet agent units; `:10000` unreachable (000).
- Server 2 = Oracle Server 2 (`friday-universe-vnic-2`, 10.0.0.120): bridge host; `friday-bridge.service`
  active/running; redis `:6379`, `:8011`, `:80`/`:443`; no fleet agent services. (A REL-096 fleet-state
  collection was running; left alone.)
- Server 3 = FRIDAY-Server (`friday-server`): `FRIDAY.service` active/running MainPID 388163 NRestarts 0;
  `FRIDAY-Voice.service` active/running; `Inference.service` active/running MainPID 183326 NRestarts 0;
  `:10000/health` 200; Inference `:8001/` 200 (0.0037s); `/health` overall healthy. Checkout main `2c69befd`
  (behind live main `ab6aa9f1` — deploy lag, noted).
- Server 4 = Stratex-Server: Stratex + Stratex-Daemon active. (Not this task.)
- Server 5 = VyralX-Server (`ip-172-26-12-48`): VyralX.service active. (Not this task.)
- Server 6 = IntelX-Server (`ip-172-26-4-138`): `IntelX.service` active/running; `Futuris.service`
  active/running; `intelx-soak-runner.service` FAILED (pre-existing, TASK-INT-032 — noted only, may relate
  to the IntelX research failure below; not diagnosed here).

Memora has no dedicated host/unit on servers 1–6. Owner-memory recall is in-process inside FRIDAY
(entrypoint recall thread) with a remote Memora recall behind a 5.0s join deadline.

## Dispatch records BEFORE (server 3, 04:56 IST)

`GET /api/v1/dispatch/records/report`: enabled, total 6, completed 6, failed 0;
by_agent Memora 4, IntelX 1, Inference 1.

## Request 1 — 04:57:06 IST (completed 04:57:43 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "What do you remember about my VyralX video work this week, and what is the latest news about AI video generation tools?"}`

- HTTP 200, total 36.85s, curl_exit=0.
- Reply: "Of course I remember, Boss. Here's what I'm holding onto: • my favorite chai is masala chai and
  I review the fleet every morning at 9 • my secret favorite number is owner favorite test marker ZQ1794340686"
  — answered NEITHER half of the question (no VyralX recall, no news).
- metadata: fast_path true, conversational true, memory_recall true, remembered_count 2,
  memory_service_error null; latency persist_begin_ms 1309.4, dispatch_ms 34357.1,
  persist_finalize_ms 1056.3, total_ms 36722.9.
- FRIDAY journal (PID 388163): "Memora remote recall exceeded the 5.0s join deadline; answering from the
  local store" FOUR times (23:27:14, :21, :27, :42 UTC). Primary draw returned 10 hits; owner-fact probe
  10 hits (2 presentable); full-match retry merged 2 hits.
- Dispatch report AFTER: UNCHANGED — total 6, completed 6, by_agent Memora 4 / IntelX 1 / Inference 1.
  No new dispatch record: neither Inference nor IntelX was engaged via the dispatch bus.

## Request 2 — 04:58 IST (completed ~04:59 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Research the latest news about AI video generation tools and report back with sources and links."}`
(Explicit research task, testing whether IntelX dispatches.)

- HTTP 200, total 28.30s, curl_exit=0.
- Reply: "IntelX could not complete that research: sourced_findings_unverified. That is the real outcome —
  no highlights were fabricated."
- metadata: fast_path true, research_dispatch true, intelx null, spoken_summary null, sources [],
  probe_success false, duration_seconds 26.01, task_state FAILED; latency persist_begin_ms 1247.5,
  dispatch_ms 26058.8, persist_finalize_ms 976.7, total_ms 28282.9.
- Dispatch report AFTER: total 7 (was 6), completed 6, failed 1 (was 0); by_agent adds `"intelx": 1`
  (lowercase — distinct from the pre-existing `"IntelX": 1`; casing inconsistency flagged, not diagnosed).
  The IntelX hop FIRED and FAILED.
- FRIDAY journal: cognitive turn processed 23:28:45 UTC; `POST /api/chat` 200 at 23:29:12 UTC.

## Per-hop evidence summary

| Hop | Request 1 | Request 2 |
| --- | --- | --- |
| FRIDAY (`:10000`, PID 388163) | answered, 36.85s, HTTP 200 | answered, 28.30s, HTTP 200 |
| Inference (service PID 183326, `:8001` 200) | no dispatch record | no dispatch record |
| Memora (remote recall) | 4× 5.0s join timeout → local fallback | not exercised |
| IntelX (server 6, service active) | not dispatched | dispatched, FAILED `sourced_findings_unverified`, 0 sources |
| Return to FRIDAY | reply from local memory only | honest failure reply, nothing fabricated |

## Observations (not diagnosed here)

- FRIDAY checkout on FRIDAY-Server (`2c69befd`) is behind live main (`ab6aa9f1`).
- Journal proactive notification during request 1: memory pressure warning — 89.7% of the 512.0 MB
  service limit (459.4 MB used).
- `intelx-soak-runner.service` FAILED on IntelX-Server (TASK-INT-032) — pre-existing.
- Dispatch `by_agent` keys mix `"IntelX"` and `"intelx"` — possible bookkeeping inconsistency.

## What is owed next (coordinator decision)

- Memora remote recall 5.0s join deadline: is the remote endpoint down, slow, or misconfigured?
- IntelX `sourced_findings_unverified`: is this the IntelX verification gate, a source outage, or the
  failed soak runner? Needs an IntelX-side diagnosis.
- Inference hop: no request in this run produced an Inference dispatch record — is there a request shape
  that does, or is Inference only reached via another route?
- Until those are answered, no single request can be shown flowing FRIDAY → Inference → Memora/IntelX → back.

— Muse 11, 2026-12-03 ~05:02 IST
