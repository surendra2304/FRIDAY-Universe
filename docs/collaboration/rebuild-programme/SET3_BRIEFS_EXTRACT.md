# SET 3

- **Source:** Gemini lane 3, 2026-12-03 (conversation "FRIDAY Parallel Lane Briefing") — design briefs for the 30 Stratex standalone ACTIVE_RECREATE records from the Stratex full-lane disposition map.
- **Cross-check (2026-12-03):** The 30 briefed IDs below match exactly the 30 standalone records filed in UNIVERSAL_TASKS.yaml's `stratex_full_lane_disposition` sub-slice — no mismatches in either direction. Note: Gemini initially named TASK-STR-120 among the remaining standalone records, then corrected itself in the same reply; TASK-STR-120 is Family 1 CLOSE_SUPERSEDED in the filed map and is not briefed here.

## TASK-TRUST-001

Stratex enforces live-trading blocks, honest read/analytics outputs without fabricated figures, and safe/unmounted fake routes. On Stratex-Server against demo-fapi only, run a live behavioural probe that attempts a live-trading unlock/order (confirming fail-closed refusal), exercises real read/analytics endpoints, and verifies fake/unmounted routes do not return synthetic numbers. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on the single systemd daemon running cleanly on Stratex-Server with live trading disabled.

## TASK-STRATEX-PORTFOLIO-002

The second validated engine (breakout-d1 + meanrev-d1) operates on demo-fapi with accurate pricing rather than a deployed-service pricing defect. On Stratex-Server against demo-fapi only, execute a live demo-fapi engine cycle/order check for breakout-d1 and meanrev-d1 and verify live pricing/fill output against venue data rather than a health check. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on the separate venue-governed reconciliation task landing first before any ledger-truth/P&L claim is treated as authoritative, and runs on the single Stratex-Server systemd daemon.

## TASK-NOTIF-001

Owner Telegram notifications reliably deliver completion pings and Stratex/agent reports rather than silently dropping messages. On Stratex-Server against demo-fapi only, trigger a real notification event from the live service and confirm actual Telegram delivery/receipt rather than a service-status check. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Must run on the single Stratex-Server systemd daemon with no duplicate engines active.

## TASK-STRATEX-PROFIT-GOVERNOR

The profitability governor actively curbs excessive demo losses on demo-fapi when loss thresholds are breached. On Stratex-Server against demo-fapi only, drive a controlled/simulated loss/drawdown condition through the running daemon and verify the governor intervenes/throttles as designed with live output. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on the separate venue-governed reconciliation task landing first if ledger/P&L state is used to trigger or verify governor action, and requires the single Stratex-Server systemd daemon.

## TASK-STR-RD-017

Funding-carry forward paper simulation (RD-009 s7) executes and records simulated funding-carry behaviour accurately. On Stratex-Server against demo-fapi only (paper/demo simulation only, no live money), run a live forward paper-simulation step and verify generated funding-carry positions/records rather than a health check. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on completing in-progress TASK-STR-RD-017 work and runs on the single Stratex-Server systemd daemon.

## TASK-STR-FWD-012

Per-strategy max_stop_pct overrides allow eligible strategies (sleeve_shock_breakout and dow_effect) to clear gate checks instead of being silently blocked by a 15% engine-global cap. On Stratex-Server against demo-fapi only, submit a live demo-fapi test/signal case with a stop percentage between 15% and the strategy override and confirm it passes the stop gate with live output. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Runs on the single Stratex-Server systemd daemon.

## TASK-STR-FWD-015

The Stratex-Daemon heartbeat decouples from scan-cycle completion via a ~15s pulse thread so liveness reflects process activity rather than cycle boundaries. On Stratex-Server against demo-fapi only, observe daemon_heartbeat.json across scan-cycle intervals during live demo-fapi operation and verify periodic ~15s updates independent of cycle completion rather than a /health ping. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Requires the single Stratex-Server systemd daemon with duplicate processes stopped.

## TASK-STR-RD-019-FIX

The RD-019 runner (run_xsrev.py and Gate-C RUNBOOK pin) reads missing_bars cleanly without raising KeyError: 'missing' while keeping the RD-019 declaration byte-untouched. On Stratex-Server against demo-fapi only, run run_xsrev.py on a live/provenance-backed demo-fapi test input and verify exit without KeyError plus intact RD-019 declaration checksum/bytes. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on finishing TASK-STR-RD-019-FIX on Stratex-Server.

## TASK-STR-DISC-004-FIX

The DISC-004 harness (pull_orb_panel.py) passes page_token rather than next_page_token on paginated requests while keeping the DISC-004 declaration byte-identical. On Stratex-Server against demo-fapi only, run a paginated demo-fapi / harness probe and verify multi-page retrieval succeeds without pagination-parameter mismatch, plus unchanged DISC-004 declaration bytes. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Runs on Stratex-Server without live trading.

## TASK-STR-FWD-017

The unrecorded_close alert path does not raise false alerts when venue closes match recorded closes (order-id for order-id with zero missing funds). On Stratex-Server against demo-fapi only, exercise the sweep/close-check path on matched demo-fapi closes and verify no spurious unrecorded_close alert is emitted. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on the separate venue-governed reconciliation task landing first before any ledger-truth/close-reconciliation claim is treated as final, and runs on the single Stratex-Server systemd daemon.

## TASK-STR-FWD-016

Sleeve-vs-dow confluence handling resolves timeframe precedence and defers sleeve entry cleanly instead of deleting both sides in contradiction cycles. On Stratex-Server against demo-fapi only, run a live demo-fapi confluence evaluation case and verify the higher-precedence side is preserved/deferred as specified rather than wiped out. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Runs on the single Stratex-Server systemd daemon.

## TASK-STR-FWD-021

The RD-014 overlay service runs the 21 two-tier RD-014 rows on demo-fapi as FORWARD_TEST with volatility-targeted sizing and an active drawdown brake. On Stratex-Server against demo-fapi only, run the live overlay service on demo-fapi and verify active vol-target sizing and drawdown-brake behaviour in live output. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on the separate venue-governed reconciliation task landing first if ledger/equity/P&L truth is evaluated, and runs on the single Stratex-Server systemd daemon.

## TASK-STR-FWD-022

The walk-forward (WF-selection) service runs Appendix-A selection procedures (starting with ts_momentum @ CRYPTO30 1d) as FORWARD_TEST entrants using strictly past data and logging selection decisions. On Stratex-Server against demo-fapi only, execute a live WF-selection cycle on demo-fapi and verify past-only window selection and logged selection/procedure output. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Runs on Stratex-Server in demo-fapi mode only.

## TASK-STR-EXP-001

Stratex self-experimentation slice 1 enforces pre-declared experiment ledgers, runs experiments against the provenance-verified stream store on Stratex-Server (demo-fapi only, no live trading), increments the persistent trial counter, admits passers to FORWARD_TEST, and banks Memora lessons. On Stratex-Server against demo-fapi only, run a pre-declared self-experiment and verify ledger enforcement, counter increment, and Memora lesson write output rather than a health check. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Must precede TASK-STR-EXP-002 and run on the single Stratex-Server systemd daemon.

## TASK-STR-EXP-002

Stratex self-experimentation slice 2 wires the 8 PROVEN books as FORWARD_TEST ensemble entries in demo-fapi execution. On Stratex-Server against demo-fapi only, run the ensemble execution path with the 8 PROVEN books active and verify live FORWARD_TEST ensemble signal/order output. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on TASK-STR-EXP-001 and the separate venue-governed reconciliation task landing first (for any ledger/P&L verification), running on the single Stratex-Server systemd daemon.

## TASK-STR-FWD-024

Panel-signal machinery (xs_momentum and xs_lowvol in FORWARD_TEST) computes panel signals, passes registry context, and hooks into daemon ranking on Stratex-Server (demo-fapi only). On Stratex-Server against demo-fapi only, run a live panel-signal + daemon ranking cycle and verify xs_momentum and xs_lowvol outputs/rankings are produced. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Runs on the single Stratex-Server systemd daemon.

## TASK-STR-FWD-025

Forming-bar filtering (_closed_frame across Stratex lane modules) uses resolution-independent epoch seconds compatible with pandas 3 so forming bars are excluded reliably. On Stratex-Server against demo-fapi only, run _closed_frame across the lane modules on live demo-fapi bar series and verify the current forming bar is excluded cleanly without pandas-3 errors. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Runs on Stratex-Server in demo-fapi mode.

## TASK-REL-053

CI pytest collection discovers and executes previously uncollected suites — including Stratex fwd018, fwd021, fwd024, exp001, and exp002 — without collection drops. On Stratex-Server / repo test runner (against demo-fapi mocks/fixtures only, no live trading), run pytest --collect-only and the target Stratex suites and capture collected test counts and pass/fail output. File merged_commit_sha, ci_run_url, deploy_proof, raw live/CI probe output, and a non-author independent_verdict. Depends on the target Stratex test modules (fwd021, fwd024, exp001, exp002) being present and importable.

## TASK-STR-FWD-026

Adopted positions restore position_opened_at from the tag stream's original entry timestamp so adoption time-exit logic measures true holding duration. On Stratex-Server against demo-fapi only, run a live adopted-position time-exit check on demo-fapi and verify position_opened_at reflects the original entry timestamp rather than adoption/re-tag time. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on the separate venue-governed reconciliation task landing first if ledger/fill reconciliation is part of position adoption truth, running on the single Stratex-Server systemd daemon.

## TASK-DB-001

Stratex research/persistence runs write real records to MySQL HeatWave without silent drops or misrouted writes. On Stratex-Server against demo-fapi only (no live trading), execute a live persistence check against MySQL HeatWave and verify rows are written and read back cleanly. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Unblock TASK-DB-001 first; runs on Stratex-Server in demo-fapi mode.

## TASK-DB-004

Live Stratex state files on Stratex-Server are backed up cleanly into a verifiable snapshot/artifact rather than relying on stale November backups. On Stratex-Server against demo-fapi only, run a live state-backup command and verify the created backup artifact exists, is non-empty, and can be inspected/restored in a test check. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Must run on Stratex-Server with the single systemd daemon active and no duplicate engine running.

## TASK-IG2-WEB-04-FIX-01

Stratex static assets (/static/*) and API routes (/api/*) resolve cleanly at site root instead of returning 404 as seen in WEB-006. On Stratex-Server against demo-fapi only, issue live HTTP requests to Stratex /static/* and /api/* endpoints and assert real asset/API payloads rather than a bare /health check. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Runs on Stratex-Server in demo-fapi mode.

## TASK-STR-107

IG2-STR-09 live tax-export CSV output populates previously empty or zeroed columns from live demo-fapi daemon records. On Stratex-Server against demo-fapi only, generate a live tax-export CSV from current demo-fapi daemon records and verify the target columns are populated with real values rather than blank/zero placeholders. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on the separate venue-governed reconciliation task landing first if exported trade/fill figures depend on reconciled ledger truth, and runs on Stratex-Server in demo-fapi mode.

## TASK-STR-121

The +77.74 Binance discrepancy from prior investigation is resolved with an evidence-backed root cause and clean demo-fapi state rather than remaining closed as UNVERIFIED. On Stratex-Server against demo-fapi only, run a live demo-fapi ledger/position/history comparison after reconciliation and record the verified discrepancy explanation/resolution. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on the separate venue-governed reconciliation task landing first before final ledger-discrepancy sign-off, and runs on Stratex-Server in demo-fapi mode.

## TASK-REL-003

The Stratex trading engine stays running and responsive on Stratex-Server (demo-fapi only) rather than going offline. On Stratex-Server against demo-fapi only, run a live demo-fapi operational probe (verifying active engine loop/order/state behaviour across a window, not merely a /health ping) and confirm stability. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on maintaining exactly one systemd daemon on Stratex-Server with duplicate processes/engines stopped and live trading forbidden.

## TASK-P10-01

Stratex /health (503 gating) and _stratex_capability_report() report truthful connectivity/capability flags instead of assuming heartbeat fields include binance_connected or websocket_connected. On Stratex-Server against demo-fapi only, probe the live capability/health endpoint under a real/simulated demo-fapi connectivity state and verify truthful flag reporting/status behaviour. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Runs on the single Stratex-Server systemd daemon in demo-fapi mode.

## TASK-REL-171

The test-stratex suite passes reliably on main across consecutive merge heads rather than failing systemically. On Stratex-Server / repo test environment (demo-fapi mode/fixtures only, no live trading), execute test-stratex on current main and record full passing test output. File merged_commit_sha, ci_run_url, deploy_proof, raw live/test probe output, and a non-author independent_verdict. Should be re-checked after merged Stratex changes land on main.

## TASK-P22-274

The OPEN circuit reported by M12 on 2026-12-02 is diagnosed and resolved cleanly on Stratex-Server (demo-fapi only). On Stratex-Server against demo-fapi only, inspect live circuit state and run a live demo-fapi operation to confirm the circuit is closed/healthy and processing requests normally. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Runs on the single Stratex-Server systemd daemon in demo-fapi mode.

## TASK-P22-335

Merged PR #3160 (sticky-DEGRADED recovery path) is deployed on Stratex-Server and recovers cleanly out of a DEGRADED state on demo-fapi. On Stratex-Server against demo-fapi only, trigger/observe a DEGRADED condition and verify recovery back to normal demo-fapi operation with live probe output. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Requires deploying PR #3160 onto the single Stratex-Server systemd daemon.

## TASK-P22-337

decl_0045+ entries are queued and executed through the preregistered pipeline on Stratex-Server (demo-fapi only, no live trading). On Stratex-Server against demo-fapi only, submit/queue decl_0045+ through the preregistered pipeline and verify live pipeline progression/execution output. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on the single Stratex-Server systemd daemon running in demo-fapi mode (and coordinates with TASK-STR-EXP-001 / decl_0044 flow as applicable).

---

