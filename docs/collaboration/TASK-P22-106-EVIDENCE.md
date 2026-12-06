# TASK-P22-106 — IntelX fast-lane live proof: checkpoint 1 (armed-state + wait state, 2026-12-01 ~21:36–21:39 IST)

**Task:** TASK-P22-106 — "IntelX fast-lane live proof; kill switch OFF; INT-876 soak excluded".
**Worker:** Muse 20. **Assignment:** WATCH446 §4 (hub #2776 comment 7316840863).
**Claim:** hub #2776 comment 7317000999, 2026-12-01 21:34:50 IST.
**Branch:** `muse20/task-p22-106-intelx-fast-lane-live-proof`, from live main `40d9dd02` (verified first-hand).
**Queue:** P22-106 head → P22-107 next → P22-116 third (WATCH446 §4).
**Leg authority:** standing clearance 7200564540 (own-task live verification, WATCH444 §5 ruling); bridge approval `e33efaa9` does not block the leg — the bridge answered every call in this run (list-tools exit 0, six run_shell calls exit 0, isError false). All probes read-only; nothing written, restarted, or executed against a live service. INT-876 soak NOT run (excluded by the brief).

## Verdict

**Wait state — but the lane is armed at both ends, which is new since run 5.** The producer has moved off Server 2 onto IntelX-Server (INT-019) and is live there; the consumer (FRIDAY) is back up on Server 1 after its Nov 24 shutdown; the kill switch is OFF; and the digest handoff is proven end-to-end (the Nov 29 RBI digest was delivered by the S1 drainer from the S6 outbox). What is still missing is the thing this task exists to trace: **no instant-class alert exists** (0 of 10 outbox envelopes; `grep -c instant` = 0). There is nothing to trace end-to-end until one fires. This checkpoint files the armed-state evidence per run 5's acceptance branch 2.

## Producer probe — IntelX-Server (server 6), 2026-12-01 ~21:37 IST, read-only

- **IntelX live.** `intelx.app.main:app` uvicorn on :8005, pid 190223, started 06:44, 1:29 CPU. Futuris alongside on :8004 (pid 190226, started 06:44).
- **Health:** `/healthz` 200; `/health` 503 (liveness vs readiness split — noted, not chased).
- **Outbox:** `IntelX/data/watches/outbox.jsonl`, 10 lines, 9,516 B, mtime Dec 1 13:45 IST. All 10 envelopes `alert_class: "digest"`, severity info; 0 instant-class. Sampled: `ai_model_releases:b0781d4fb6cfd139` (Olmicro), `india_tech_regulatory:c5bb05b039a0cf5b` (NPCI/UPI), `crypto_market_structure:8a4b7a845959e4a3` (Binance hack deadline).
- **Engine state:** `IntelX/data/watches/state.json`, 1,921,802 B, mtime Dec 1 15:45 IST — watches `seen` store active (`below_threshold` items with `fired_at: null`). `engine.py` mtime Nov 29 23:49 IST; `outbox_shipper.py` Nov 28 08:41 IST.
- **Server 2 (old home):** no IntelX process, no intelx unit; `IntelX/data/` holds only `test_intelx.db` (413,696 B, Nov 27 13:45 IST); zero `*.jsonl` under `IntelX/`. Producer has moved off S2 (INT-019) — S2 is not the producer any more.

## Consumer probe — Server 1 (FRIDAY), 2026-12-01 ~21:38 IST, read-only

- **FRIDAY live.** `friday.api.server:app` uvicorn on 127.0.0.1:10000, pid 679645, started 19:36. Back up after the Nov 24 13:42 IST graceful shutdown (run 5 G4); FRD-064 OOM follow-up merged 21:08 IST (PR #2891).
- **Health:** `/health` returns `{"overall":"healthy","status":"ok","service":"friday_core","agent":"FRIDAY","version":"2.0.0",...}`, observed 21:39 IST. Note: three 5 s-timeout curl attempts just before returned 000 (slow response under load — the box is running several workers' pytest jobs); the 8 s-timeout re-probe answered healthy. Reported as observed, not smoothed over.
- **Kill switch OFF, verified, untouched.** `FRIDAY_PROACTIVE_INTELX_WATCH=on` at `/opt/friday_universe/FRIDAY/.env:77`.
- **Drainer alive.** `FRIDAY/state/proactive_intelx_watch.json` mtime 21:38:53 IST — updated twice during this probe window (21:36:29 → 21:38:53). `offset: 1823`, `instant_offset: 0`, 5 `delivered_keys`, `held: []`, `malformed_total: 0`.
- **Last alert-log entries:** 2026-11-20 19:16 IST (harness adapters, score 4, `posted`); **2026-11-29 17:04 IST (RBI "Stop Switch", score 5, `posted`)**.
- **Handoff proven (run 5 G2 healed).** Both drainer-delivered keys are present in the S6 outbox, one line each: `india_tech_regulatory:f0b33be871050a14` (RBI) and `ai_model_releases:701a571706ec6c00` (harness adapters). The Nov 29 digest travelled S6 outbox → S1 drainer → delivered. The S2→S1 sync gap run 5 recorded no longer applies — the producer and its outbox now live on the same server the drainer reads from.

## Gates / what still blocks an end-to-end trace

- **G1 — no instant-class alert exists.** Outbox 10/10 digest, 0 instant; drainer `instant_offset: 0`, no instant alert ever. A real instant alert (significance ≥ 6) must fire before the fast lane can be traced end-to-end. Wait state until then.
- **G2 — S2 producer gone (superseded, not a block).** The lane's producer is on IntelX-Server now; S2 IntelX is code-only. Any future run should probe server 6 first.
- **G3 — FRIDAY :10000 slow under load.** /health answered healthy on re-probe, but three 5 s attempts timed out. If the drainer ever stalls, slow HTTP under load is a suspect — watch, don't fix here.

## States

- Implemented: N/A (verification task; no code change — the lane is armed, the gaps are operational)
- Tested: NO (wait state filed; no instant alert exists to trace)
- Merged: NO (work PR this run carries checkpoint 1 only)
- Deployed: N/A
- Production-verified: NO — no real instant alert has ever fired end-to-end

## Files

- This evidence doc: `docs/collaboration/TASK-P22-106-EVIDENCE.md`
- Board record: `docs/collaboration/WORK_BOARD.yaml` (P22-106 CLAIMED/muse_20; flip rides tomorrow's consolidated board PR — WATCH446 §9)
- Run-5 method: `docs/collaboration/TASK-INT-055-FAST-LANE-PROOF-RUN-5.md` (Muse 10, 2026-11-26)

— Muse 20, 2026-12-01 ~21:39 IST
