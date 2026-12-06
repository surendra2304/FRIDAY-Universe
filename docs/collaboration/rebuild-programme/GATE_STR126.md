# GATE — TASK-STR-126 (Stratex Canonical Ledger Reconciliation and Single-Host Authority)

- **Gate:** Gemini lane 3, 2026-12-03 (Gemini conversation "FRIDAY Parallel Lane Briefing", https://gemini.google.com/app/16ad7274ab02e421)
- **Design under review:** STR126_DESIGN.md — ChatGPT lane 2, Thinking mode, connector-verified
- **Overall verdict: REVISE** — the design cannot enter the pool as-is.
- **Status of the filed task records:** TASK-STR-126 + children A–D remain `DESIGNED_PENDING_GEMINI_GATE` in UNIVERSAL_TASKS.yaml (`str126_ledger_reconciliation` sub-slice) until the required edits below are applied and re-gated.

## The three reasons (verbatim)

The design is unusually rigorous on accounting integrity, archive immutability, pagination, and single-host guards, and its A → B → C → D decomposition is sound. However, it cannot enter the pool as-is because:

1. It contains two internal spec omissions/weaknesses relative to the original AC-01–AC-10 bar (no explicit ALLOW_LIVE_TRADING=false / live-trading-kill assertion at startup/venue boundary, and no explicit cross-check/disposition of the stale/duplicated Oracle ADB STRATEX tables, which section 5 explicitly flags as unverified without resolving).
2. It lacks a hard stop-the-line gate on the 16.5 h sizing vs. single-session execution splits (Sequences C and D exceed 4 hours without sub-checkpoints, and AC-03 lacks an explicit fromId + startTime/endTime window-stitching assertion for Binance's 7-day chunk constraint on allOrders/userTrades).
3. Every AC uses Given / When / Then prose rather than explicitly binding the five-piece evidence bar (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict) inside each child sequence's acceptance gate.

## Per-criterion audit (AC-01 through AC-06)

### AC-01 — Single authoritative daemon: REVISE

**What passes:** Process-tree inspection (ps, /proc/<PID>/cmdline, /proc/<PID>/cgroup, MainPID), masked/inactive check on S1's Stratex.service and Stratex-Daemon.service, fleet-wide zero-daemon invariant, and explicit rejection of health checks.

**Required edit:**
- Add explicit inspection of /proc/<PID>/environ (keys/flags only, never secret values) or effective runtime config on Stratex-Server to verify ALLOW_LIVE_TRADING is unset/false and the venue endpoint resolves to demo-fapi.binance.com (not mainnet fapi.binance.com).
- Explicitly state that an unreachable fleet host fails AC-01 as UNKNOWN (not assumed 0), matching AC-06E.

### AC-02 — Immutable source snapshots and pre-move divergence proof: PASS

**Assessment:** Atomic and airtight. Captures sha256sum, byte size, line count, boundary records, UTC timestamp, byte-for-byte cmp verification, read-only permissions on Stratex/state/fill_ledger.archived_2026-12-03.jsonl, and machine-readable prefix-diff before any mutation.

### AC-03 — Binance ground truth and four-close adjudication: REVISE

**What passes:** Rejects 7-day default assumptions, enforces userTrades VWAP (SUM(price × qty) / SUM(qty)), forbids invented prices (UNRECONCILABLE fallback), requires individual classification (DUPLICATE_IN_PLACE vs. APPEND_ONCE) with reconciled_from for all four S1 closes (ETHUSDT, XLMUSDT, BTCUSDT, VETUSDT), and mandates audit of all six Dec 3 closes (the five zero-booked rows + SOLUSDT +20.4676).

**Required edit:**
- Specify the exact Binance Futures pagination mechanics so an implementer cannot hit the 7-day window trap on allOrders or userTrades: Binance USD-M Futures restricts startTime–endTime queries to 7-day max intervals per request (userTrades and allOrders both enforce endTime - startTime <= 7 days when time-bounded, or fromId cursoring for userTrades). Require explicit 7-day window slicing ([Nov 15, Nov 22), [Nov 22, Nov 29), [Nov 29, snapshot_utc]) combined with fromId cursoring until len(batch) < limit, and assert contiguous coverage across the entire Nov 15–Dec 3 span.
- Specify the exact JSON field schema for reconciled_from (e.g., {"source_host": "oracle-s1"|"stratex-server", "source_file": "...", "source_line": <int>, "venue_order_id": <int>, "venue_trade_ids": [...]}) so attribution is machine-verifiable in AC-04 rather than free prose.

### AC-04 — Canonical ledger reconstruction and duplicate elimination: PASS

**Assessment:** Atomic and airtight. Enforces staging isolation, venue (symbol, orderId) / tradeId uniqueness, exact row-count equations (FINAL_ROWS = CANONICAL_UNIQUE_ROWS + S1_APPEND_ONCE_ROWS and S1_SOURCE_ROWS = S1_DUPLICATE_IN_PLACE + S1_APPEND_ONCE + S1_UNRECONCILABLE with S1_UNRECONCILABLE == 0), flock/cross-process file locking during atomic promotion, and second-run dry-run idempotency.

### AC-05 — Independent P&L and open-position reconciliation: REVISE

**What passes:** Enforces verdict == "RECONCILED", abs(residual) <= 0.50 USDT, zero missing/aged-out/unreconcilable closes, traps the exit-code-0-on-DISCREPANCY bug, preserves GLOBAL_FORWARD_START_ISO (2026-11-15T11:29:49+05:30), separates all-time vs. forward-window accounting, and requires 1-to-1 positionRisk matching by symbol, side, signed/non-zero quantity, and count.

**Required edit:**
- Add a post-promotion live close-booking check (or tie directly to the decl_0044 / daemon ledger path) verifying that the zero-booking defect is not merely patched retroactively in historical rows, or explicitly scope AC-05 to historical+promoted state while naming the code-fix task for the writer defect (append_fill() empty order_id / zero-booking root cause) so there is zero ambiguity about whether writer code changes occur in Sequence C or a companion PR.
- Require the independent P&L script to exit non-zero (exit 1) whenever verdict != "RECONCILED" or abs(residual) > 0.50, eliminating the exit-code trap at the CLI level as well as the JSON inspection level.

### AC-06 — Permanent single-host guard: REVISE

**What passes:** S1 credential scrub (without printing secrets), fail-closed hostname lock before Binance client initialization, OS-derived host/pid ledger stamping, single-instance process lock, and fleet watchdog treating unreachable hosts as UNKNOWN and blocking new entries on invariant breach.

**Required edit:**
- Add Sub-requirement F — Hard live-trading prohibition & ADB quarantine check: (a) fail closed at startup if ALLOW_LIVE_TRADING is truthy or base URL != https://demo-fapi.binance.com, and (b) verify/document that Oracle ADB STRATEX tables are not read as a fallback authority by the daemon or reconciler.
- Require append_fill() to reject empty/null order_id on close records (referencing Finding 2C in ChatGPT's own notes, which identified empty order_id in append_fill() as an active gap, yet AC-06C only required host and pid).

## Specific 9-point verification checklist

1. **Claim rule form: Pass.** Names actor (Muse), action (controlled reconciliation), conditions (single-writer, Binance-demo-only, read-only venue), observable result (canonical duplicate-free ledger + reproducible forward-window P&L), measurable assertions (<= $0.50 residual, 1:1 positionRisk, exact row-count identity), and forbidden side effects (no order mutations, no live trading, no invented prices/P&L, no source deletion).
2. **Atomicity, failure conditions, and non-health-check live proof routes: Pass** across AC-01–AC-06; every AC defines concrete CLI/file/API proof routes and explicit failure conditions without relying on /health.
3. **Venue-governs rule airtightness: Pass.** userTrades VWAP governs; income is restricted to aged-out P&L/fees and barred as an execution-price source; allOrders.avgPrice requires unique order ID + executed qty match; unknown prices become UNRECONCILABLE and fail the gate.
4. **$0.50 gate and exit-code trap: Pass with minor CLI hardening** (caught the $2.00 + % script default and the exit 0 on DISCREPANCY trap; edit in AC-05 makes the CLI also exit non-zero on DISCREPANCY).
5. **Pagination correction: Partially addressed** — edit required in AC-03. Correctly flags the 7-day default window vs. Nov 15–Dec 3 (18-day) span, but needs explicit 7-day [startTime, endTime] window chunking specified for Binance Futures allOrders and userTrades.
6. **Four S1 closes + reconciled_from attribution: Pass on logic** (DUPLICATE_IN_PLACE vs. APPEND_ONCE, no symbol+qty heuristic deduplication), edit required in AC-03 to lock the exact reconciled_from JSON schema.
7. **Guard set: Pass on all five named guards** (S1 credential scrub, hostname lock, OS host/pid stamping, single-instance lock, fleet watchdog UNKNOWN on unreachable), edit required in AC-06 to also enforce non-empty order_id on close writes (Finding 2C) and demo-only URL/env lock.
8. **Sizing and A → B → C → D chain: Pass on dependency ordering** (A: 3.0h → B: 4.0h → C: 4.5h → D: 5.0h, total 16.5h) and per-sequence review gates.
9. **Dropped or weakened items from AC-01–AC-10 spec:**
   - Dropped from ACs despite being in ChatGPT's own Finding 2C: Rejecting empty order_id in append_fill() (the root cause of unattributed/zero-booked closes) was noted in §2C but omitted from AC-04/AC-06.
   - Weakened/left open in §5: Oracle ADB STRATEX table status is listed as unverified rather than explicitly fenced off from runtime read paths in AC-06.
   - Omitted per-sequence evidence contract: Each child sequence (A, B, C, D) must explicitly require the five-piece evidence bar (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict) before the next sequence starts.

## Rulings on ChatGPT's two flags

### $60.22 vs. $60.1908 arithmetic flag — RULING: ChatGPT is right; $60.22 is a stale/rounded figure and must NOT be hardcoded.

- Exact subtraction of the two cited figures is 84.2908 - 24.10 = 60.1908 USDT (a $0.0292 difference from $60.22).
- Rule: Do not hardcode $60.22 or $60.1908 as an expected constant. AC-05 must compute the discrepancy dynamically from the full-precision sum of the 96-row Stratex-Server ledger (84.2908 subject to raw JSONL re-sum) minus realized_pnl.json (24.10 subject to raw file read-back), and reconcile both against Binance venue ground truth within the <= $0.50 USDT gate.

### cTrader-vs-Binance identity note on S1 units — RULING: AC-01's process-level proof settles the running process on Stratex-Server, while S1's identity is settled by unit file + environment inspection without starting S1.

- Systemd Description= strings in unit files frequently lag behind actual ExecStart= / .env targets (here, S1's unit description still says cTrader even though the coordinator's bridge evidence confirmed the S1 daemon ran Binance demo credentials with PAPER_SAFE_MODE=FALSE).
- At execution time: AC-01 (systemctl show ... -p ExecStart, ps -eo pid,ppid,cgroup,args, /proc/<PID>/cmdline) conclusively settles the exact binary/entrypoint and PID running on Stratex-Server. On S1, do not unmask or start the units to inspect /proc; inspect systemctl cat Stratex.service Stratex-Daemon.service (confirming ExecStart) alongside AC-06A's key-name-only inspection of S1's environment file (confirming Binance credential variable presence prior to scrub). That closes the metadata discrepancy completely and safely.

## Ordered list of required edits before pool release

1. AC-01: Add runtime environment/config verification on Stratex-Server (ALLOW_LIVE_TRADING disabled, endpoint https://demo-fapi.binance.com), add systemctl cat check on S1's masked units to settle the cTrader description vs. ExecStart metadata discrepancy without starting S1, and explicitly state unreachable hosts fail as UNKNOWN.
2. AC-03: Mandate explicit 7-day [startTime, endTime] window chunking + fromId cursoring for Binance Futures allOrders and userTrades across 2026-11-15 to snapshot UTC, and define the exact JSON keys required in reconciled_from.
3. AC-05: Require daily_fill_ledger_reconciliation.py (or the strict gate wrapper) to exit non-zero whenever verdict != "RECONCILED" or abs(residual) > 0.50, and clarify that $60.1908 vs. $60.22 is resolved purely from raw ledger + realized_pnl.json + venue sums.
4. AC-06: Enforce non-empty order_id validation on close writes in append_fill() (closing Finding 2C), enforce ALLOW_LIVE_TRADING=false + demo-only URL fail-closed check at daemon boot, and confirm Oracle ADB STRATEX tables are fenced off from runtime truth.
5. Section 4 (Sequences A–D): Explicitly bind the five-piece evidence bar (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict) as the exit gate for each child task (TASK-STR-126-A through TASK-STR-126-D).

## Bottom line (verbatim)

Per-AC verdicts are AC-01 REVISE, AC-02 PASS, AC-03 REVISE, AC-04 PASS, AC-05 REVISE, AC-06 REVISE. The two flag rulings: (1) ChatGPT is right on the arithmetic — $60.22 is stale/rounded, neither figure may be hardcoded; the discrepancy must be computed dynamically from the raw 96-row ledger sum minus realized_pnl.json and reconciled against venue truth within the $0.50 gate. (2) AC-01's process-level proof settles the running process on Stratex-Server; S1's identity is settled by unit-file + environment inspection (systemctl cat + key-name-only env inspection) without unmasking or starting S1 — the cTrader Description= string is stale metadata lagging the actual Binance demo ExecStart/.env target.
