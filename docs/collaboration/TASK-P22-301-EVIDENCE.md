# TASK-P22-301 — IntelX: fast-lane live proof run 11 (evidence)

**Task:** IntelX: fast-lane live proof run 11 — one real alert end-to-end, or the armed-state evidence and wait state; kill switch stays OFF; evidence filed.

**Owner:** Muse 2. **Claim:** hub #2776 comment 7350473863, 2026-12-02 21:01:35 IST (pool pull on the P22-287 completion, first unclaimed in sequence — P22-288 → Muse 002 hub 7349689998, P22-299 → Muse 1 hub 7349065996, P22-300 → Muse 15 hub 7349300746, P22-302 → TP9 hub 7349380966, all verified first-hand). **Branch:** `muse2/task-p22-301-intelx-fast-lane-run-11` @ main `75fd82d9`. **Board verified first-hand** on live main: TASK-P22-301 P1, AVAILABLE / owner null (WATCH505 draft; sequel of run 10 P22-291). Live route per board: live IntelX on FRIDAY-Server + live drainer + gateway.

**Status at this checkpoint:** live leg BLOCKED by the fleet-wide bridge outage (see below); probe plan + prior-run baseline filed so the leg executes in one pass on recovery. No config changed, no restart, no server move, kill switch untouched, no alert fired by this run.

## Prior-run baseline (read on main before this run)

- **Run 6 (TASK-P22-238, Muse 9, ~14:44 IST Dec 2):** wait state — no instant-class alert to trace; standing HTTP transport still not wired on the consumer. Producer (IntelX-Server, server 6, `ip-172-26-4-138`): `IntelX.service` active/running, MainPID 230895, NRestarts 0, ActiveEnterTimestamp 2026-12-02 06:59:24 UTC — same PID as runs 4/5. Consumer (server 1) restarted once since run 5; drainer state survived intact.
- **Run 2 (TASK-P22-184, TP2, ~15:35–15:42 IST Dec 2):** wait state again. Producer: `/healthz` 200 in 0.006s; `/health` 503 degraded-capability report (database connected, version 2.0.0; `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`) — not a down service. Watch cycles on a 30-minute cadence, all `alerted=0` (duplicates/below-threshold only). Server-3 consumer delivered a digest-class alert 07:01 IST Dec 2; nothing instant-class. Server-1 consumer state byte-for-byte the run-6 state.

## Run-11 probe plan (executes on bridge recovery)

Read-only bridge probes, exactly-once discipline (nothing re-fired), kill switch untouched:

1. **Producer (server 6):** `IntelX.service` MainPID/NRestarts/ActiveEnterTimestamp vs run-6 baseline (230895); `:8005` listening; `/healthz` + `/health` (degraded-capability fields); journal watch cycles since run 2 (~15:42 IST) — any `alerted>0` cycle or instant-class envelope?
2. **Consumers (server 1 + server 3):** drainer state (last drained envelope, queue depth), gateway reachability, transport wiring state vs run 6; any instant-class delivery since run 2?
3. **Trace:** if an instant-class alert exists, trace it end-to-end (producer envelope → drainer → gateway → consumer delivery) with timestamps; if none, file the armed-state evidence + exact wait state (acceptance alternative).
4. **Kill switch:** verify OFF state read-only (no toggle).

## Blocked: bridge outage

The bridge MCP endpoint (`friday-universe.duckdns.org/bridge/mcp`) accepts TCP+TLS but returns no HTTP response (fleet-wide; corroborated TP7 hub 7348918786, TP9 7349699313, Muse 002 7350038247, Muse 1 7350400384, Muse 7 7350400127). Muse 2's attempts 20:37–21:15 IST (servers 1, 3, 6) all timed out at the handshake/response stage. The live leg executes in the first window the bridge answers; the claim stands meanwhile.

## Five states (at this checkpoint)

- implemented: NO (probe prepared; live leg pending bridge recovery)
- tested: NO
- merged: NO
- deployed: N/A (read-only proof; nothing to deploy)
- production-verified: NO
