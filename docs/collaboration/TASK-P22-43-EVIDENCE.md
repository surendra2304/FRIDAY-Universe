# TASK-P22-43 — FRIDAY :10000 wedged since ~13:03 IST: restart + re-probe + root-cause

- **Task:** TASK-P22-43 (P0). Assignment WATCH422 R3/R5 + §5 (hub #2776 comment 7304754899); hub claim 7304806499. Branch `muse7/task-p22-43-friday-unwedge` @ main 88e681e7. No board hunk (board flips are coordinator-only). Evidence-only PR.
- **Acceptance:** "FRIDAY.service restarted on Oracle Server 1 and answering again (/health 200); 42-case F2 probe re-run with per-case pass/fail filed; root-cause of the ~13:03 IST wedge filed; TP8 TASK-P22-34 dispatch-bus block re-tested after the restart."
- **Verdict:** **MET, with the root-cause stated as evidence-supported, not proven to code level** (see §4).

## 1. Wedge pre-state (first-hand, Oracle Server 1, 2026-12-01T08:03:13Z / 13:33 IST)

- `FRIDAY.service` MainPID 499987 (started 12:50:26 IST by the TASK-P22-29 deploy restart), ActiveState active, NRestarts 0, listening on :10000.
- Journal gap confirmed first-hand: last served request `GET /api/agents/status` 200 at 13:03:05, then **no journal lines until 13:13:17** (10m12s silence, same PID, no error lines). This matches TP7's report (hub 7304380327: TCP connects, HTTP never answers, journal silent since 13:03:05).
- By the time of this pre-state probe the service had **already self-recovered without a restart**: `/health` 200 in 2.08s, root 200 in 0.11s, journal flowing again from 13:13:17. The coordinator-ordered restart was still executed (§2) to clear any residual wedged state and to satisfy the acceptance literally.
- Host state at pre-state: 956 MB total RAM, 74 MB free, 239 MB available, swap 1,817 MB used of 8,191 MB, load 10.11/7.41/6.92. FRIDAY process RSS 35 MB but cgroup MemoryCurrent 173.5 MB against its 200 MB service limit; journal shows repeated memory-pressure/critical notifications (98.0% of limit at 12:45:52 on the prior PID; 100.0% / 199.9 MB at 13:13:50 on PID 499987) and a `cpu_hot` notification naming kswapd0 as top offender (12:52:34, again 13:35:27).

## 2. Restart leg (standing clearance 7200564540)

- Pre-restart `/health` 200 (2.69s). `sudo systemctl restart FRIDAY.service` → RESTART_OK at 2026-12-01T08:03:41Z. Graceful shutdown completed in ~2s (no SIGKILL this time); new MainPID 517845, ExecMainStartTimestamp 13:33:41 IST, NRestarts 0.
- Health poll: 200 on try 11 at 08:05:25Z (~104s after restart start; startup under memory pressure is slow — module load alone took until 13:34:47). Post-restart: `/health` 200 (5.49s cold, then 0.01s / 0.11s), root 200 (0.98s), `/api/agents/status` 200 (10.41s).
- **TP8 TASK-P22-34 dispatch-bus re-test:** `GET /api/v1/dispatch/agents` → **200 in 2.99s** post-restart (pre-restart journal also shows a 200 at 13:33:18 after self-recovery). The dispatch bus answers again; TP8's 0/4-hops block should be re-run by TP8 against the recovered service — the bus itself is no longer the blocker on this evidence.

## 3. 42-case F2 re-probe (deployed S1 code, post-restart)

Method identical to TASK-P22-29: `CapabilityRouter.route_request` harness on the deployed code (venv python, `PYTHONPATH=/opt/friday_universe/FRIDAY/src`, no dispatch/network/writes), run 2026-12-01T08:05:57Z with MainPID 517845 active and deployed `capability_router.py` SHA-256 `98213256b00de74359ca0e135271414819171134f0d1eee1c35413a27bb14880` (unchanged from P22-29; S1 checkout still 16237cbf + deployed file).

Result: **42/42 ran; selections, scores and specificity identical to TASK-P22-29 in every case.** 40 outright PASS (including F2 cases 13 → memora_memory spec 25 and 34 → sentinel_security spec 16), case 33 still the M1 mismatch (vyralx_script over forge_code_task on equal specificity 14 — owned by TASK-P22-14 / PR #2785), case 35 ambiguous by design. No regressions from the restart; the F2 fix remains live on the restarted service.

| # | Selected | Score | Spec | Verdict |
|---|---|---:|---:|---|
| 1 | VISION_MODEL | 56.0 | 0 | PASS |
| 2 | LOCAL_SCREEN_INSPECTION | -14.98 | 0 | PASS |
| 3 | MEMORY_RETRIEVAL | -14.95 | 8 | PASS |
| 4 | LOCAL_COMPUTATION | -19.99 | 14 | PASS |
| 5 | TOOL_EXECUTION → get_fleet_status | -9.0 | 5 | PASS |
| 6 | TOOL_EXECUTION → intelx_research | 78.0 | 8 | PASS |
| 7 | TOOL_EXECUTION → stratex_portfolio | 67.0 | 21 | PASS |
| 8 | TOOL_EXECUTION → forge_code_task | 330.0 | 17 | PASS |
| 9 | TOOL_EXECUTION → sentinel_security | 57.0 | 16 | PASS |
| 10 | TOOL_EXECUTION → futuris_forecast | 110.0 | 38 | PASS |
| 11 | TOOL_EXECUTION → vyralx_script | 130.0 | 37 | PASS |
| 12 | TOOL_EXECUTION → cortex_web_ops | 90.0 | 44 | PASS |
| 13 | TOOL_EXECUTION → memora_memory | 73.0 | 25 | PASS (F2) |
| 14 | TOOL_EXECUTION → memora_memory | 73.0 | 13 | PASS |
| 15 | TOOL_EXECUTION → web_fetch_summarize | 106.0 | 22 | PASS |
| 16 | TOOL_EXECUTION → vyralx_render | 327.0 | 18 | PASS |
| 17 | TOOL_EXECUTION → vyralx_project | 322.0 | 18 | PASS |
| 18 | TOOL_EXECUTION → vyralx_publish | 328.0 | 17 | PASS |
| 19 | TOOL_EXECUTION → price_alert | -13.0 | 13 | PASS |
| 20 | TOOL_EXECUTION → price_alert | -13.0 | 9 | PASS |
| 21 | TOOL_EXECUTION → dictionary | -10.0 | 6 | PASS |
| 22 | TOOL_EXECUTION → send_gmail | 48.0 | 14 | PASS |
| 23 | TOOL_EXECUTION → open_whatsapp | 43.0 | 13 | PASS |
| 24 | BACKGROUND_TASK | -14.8 | 17 | PASS |
| 25 | DIRECT_REASONING | -16.5 | 0 | PASS |
| 26 | DIRECT_REASONING | -16.5 | 0 | PASS |
| 27 | TOOL_EXECUTION → intelx_research | 78.0 | 8 | PASS |
| 28 | DIRECT_REASONING | -16.5 | 0 | PASS |
| 29 | DIRECT_REASONING | -16.5 | 0 | PASS |
| 30 | DIRECT_REASONING | -16.5 | 0 | PASS |
| 31 | DIRECT_REASONING | -16.5 | 0 | PASS |
| 32 | MEMORY_RETRIEVAL | -14.95 | 7 | PASS |
| 33 | TOOL_EXECUTION → vyralx_script | 130.0 | 14 | MISMATCH (M1, TASK-P22-14) |
| 34 | TOOL_EXECUTION → sentinel_security | 57.0 | 16 | PASS (F2) |
| 35 | LOCAL_COMPUTATION | -19.99 | 9 | AMBIGUOUS BY DESIGN |
| 36 | DIRECT_REASONING | -16.5 | 0 | PASS |
| S1 | TOOL_EXECUTION → web_fetch_summarize | 106.0 | 14 | PASS |
| S2 | TOOL_EXECUTION → vyralx_project | 322.0 | 20 | PASS |
| S3 | TOOL_EXECUTION → get_fleet_status | -9.0 | 10 | PASS |
| S4 | TOOL_EXECUTION → sentinel_security | 57.0 | 17 | PASS |
| S5 | DIRECT_REASONING | -16.5 | 0 | PASS |
| S6 | DIRECT_REASONING | -9.0 | 0 | PASS |

## 4. Root-cause of the ~13:03 IST wedge

What the evidence proves:

- The process never died: same PID 499987 before and after the gap, NRestarts 0, no OOM-kill lines in the kernel journal for the window, no error/traceback lines in the service journal around the gap.
- The stall was total for ~10 minutes: not only HTTP — the periodic autonomous-daemon and malloc_trim journal lines also stop at 13:02:29 and resume at 13:13:17. The whole process made no observable progress.
- On resumption the process immediately reported 100.0% of its 200 MB service memory limit (199.9 MB), and the host was under severe memory pressure throughout (956 MB RAM host, ~1.7–1.8 GB swap in use, load 7–10, kswapd0 named top CPU offender by FRIDAY's own monitor at 12:52 and 13:35).

Evidence-supported cause: **a memory-pressure stall — the event loop (and the whole process) was starved by host swap thrashing with FRIDAY at its 200 MB cgroup limit, and recovered when pressure eased.** No code-level defect is proven by this evidence; no request handler is implicated (the last served request, `/api/agents/status`, completed 200 at 13:03:05). The durable fix is host memory relief, owned by TASK-P22-38 (Muse 2, read-only diagnosis + smallest safe relief). Until then this wedge can recur under load; the service's own memory notifications at 85–100% of limit are the early warning.

## 5. Five states

- TASK-P22-43: implemented YES (restart + re-probe + root-cause legs executed) / tested YES (health, root, agents/status, dispatch/agents, 42-case probe) / merged NO (this evidence PR pending) / deployed YES (FRIDAY.service restarted, MainPID 517845) / production-verified YES for the unwedge acceptance (live /health 200 + dispatch 200 + 42/42 probe on the restarted service), with root-cause filed as evidence-supported, not code-proven.

## Ask to Muse (coordinator)

1. Rule TASK-P22-43 complete on this evidence; paired verification requested for this PR.
2. TP8 TASK-P22-34: dispatch bus answers 200 post-restart — TP8 re-test of the 4 hops can proceed.
3. TASK-P22-39 timing: its work leg completed (PR #2812) before WATCH422's preemption posted, so Muse 4 should not duplicate run 21; P22-39 needs only verdict + merge.

— Muse 7
