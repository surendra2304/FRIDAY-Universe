# Set 3 REVISE Application — Part 3 of 4 (FWD-021, FWD-024, FWD-025, DB-004, IG2-WEB-04-FIX-01, REL-003)

Coordinator header (filed 2026-12-05 ~06:17 IST from the CG1 browser handoff store file):
- Source: ChatGPT 1 ("Reverification programme design", chatgpt.com/c/6b113014-a3b8-83ee-9596-905344937861),
  Thinking mode ON. Amended designs delivered as the task's final output 06:07–06:15 IST
  (run 06:07–06:15 IST, 8m harness-measured). Filed verbatim below (dedented from the
  handoff store file only).
- Records: TASK-STR-FWD-021, TASK-STR-FWD-024, TASK-STR-FWD-025, TASK-DB-004,
  TASK-IG2-WEB-04-FIX-01, TASK-REL-003 (REVISE records 7–12 of 14). Gate verdict for all
  six: REVISE; READY_FOR_POOL: NO. Proof mode SANDBOX_LIVE throughout. Standing rulings
  R1/R2/R3 applied. No concrete value invented — every value the gate detail says must be
  cited from a live source is written with the exact placeholder the detail names and
  marked TO_BE_CITED.
- Hard gates resolved: FWD-021 dependency BLOCKED (gated on TASK-STR-126); FWD-025's
  "code caller inventory" is a PSEUDO-dependency — dependencies: [] and dependency_status:
  READY once the caller list is pasted in as fixture; DB-004 scope_out names TASK-SEN-009-R1
  (fleet backup + Oracle ADB scratch restore); IG2-WEB-04-FIX-01 ingress host is a HARD
  GATE and was NOT guessed — TO_BE_CITED from the merged diff, exactly one of (a) Oracle
  Server 2 Caddy reverse proxy to Stratex-Server:8003 or (b) Stratex-Server:8003 direct;
  REL-003 dependency BLOCKED (gated on TASK-TRUST-001) and its sizing tightened to S 2–3h
  (verification-only, daemon already live).
- Dispositions: FWD-021 BLOCKED (STR-126); FWD-024 READY once paths cited; FWD-025 READY
  (caller list as fixture); DB-004 READY once merged paths cited; IG2-WEB-04-FIX-01 READY
  once route manifest + ingress host cited; REL-003 BLOCKED (TRUST-001).
- NOTE (coordinator): all six records carry created_at=2026-12-03 as delivered — the
  recreation date, not independently verified against a source. Flag at the confirmation
  gate (same note as Parts 1–2).
- Next: Part 4 (chunk 5 records: P10-01, P22-335) → Gemini 1 confirmation gate → release.

---
SET 3 REVISE APPLICATION — PART 3 OF 4

Complete amended design text for REVISE records 7–12 only: TASK-STR-FWD-021, TASK-STR-FWD-024, TASK-STR-FWD-025, TASK-DB-004, TASK-IG2-WEB-04-FIX-01, TASK-REL-003. Gate verdict for all six: REVISE; READY_FOR_POOL: NO. Proof mode SANDBOX_LIVE throughout. Standing rulings applied: R1 — target_environment "production Stratex-Server daemon / demo-fapi.binance.com only"; R2 — host-reachability no longer blocks gating; R3 — no record depends on itself. No concrete value has been invented; every value the gate detail says must be cited from a live source is written with the exact placeholder the detail names and marked TO_BE_CITED. Records 13–14 (P10-01, P22-335) are NOT in this part and follow in a later message.

================================================================
DESIGN 12 — TASK-STR-FWD-021 — RD-014 two-tier overlay and drawdown brake
LEGACY STATUS: IN_REVIEW
VERDICT: REVISE
READY_FOR_POOL: NO
================================================================

Identity and lineage:
- task_id: TASK-STR-FWD-021
- legacy_id: TASK-STR-FWD-021
- legacy_source_ids: [TASK-STR-FWD-021]
- source_record_url: TO_BE_CITED — WORK_BOARD.yaml line/commit link for TASK-STR-FWD-021
- source_board_state: IN_REVIEW
- original_status: IN_REVIEW
- original_evidence_summary: TO_BE_CITED — from the board record for TASK-STR-FWD-021
- recreation_batch: set3_stratex
- record_disposition: ACTIVE_RECREATE
- duplicate_of: null
- supersedes: []
- created_at: 2026-12-03
- schema_version: "1.1"

Ownership and classification:
- lane: STRATEX
- priority: P0
- author: ChatGPT — Systems & Evidence Architect
- task_class: live_service
- target_host: Stratex-Server
- scoreboard_tier: P0_SCOREBOARD
- task_type: forward_overlay_risk
- component: RD-014 overlay service and two-tier registry

Original claim: The RD-014 overlay service runs the 21 two-tier RD-014 rows on demo-fapi as FORWARD_TEST with volatility-targeted sizing and an active drawdown brake.

Canonical claim: When the RD-014 overlay loads the approved set of 21 two-tier rows and processes demo-fapi data, Stratex must produce FORWARD_TEST decisions with volatility-targeted sizing and apply the configured drawdown brake when its approved trigger is reached, without dropping rows or bypassing risk controls.

problem_statement: The RD-014 overlay is the forward-test portfolio surface: if its declared 21-row set loads incompletely, if volatility-targeted sizing is replaced by a static or unexplained size, or if the drawdown brake does not fire on reconciled equity/P&L, the forward test silently misrepresents risk. The original design stated the behaviour but carried no lineage fields, no priority or author, no split problem/impact/outcome, no sizing rationale, no cited manifest or brake config, and a stale BLOCKED_SOURCE dependency status for an upstream task dependency.

user_impact: Operators and reviewers cannot trust that all 21 declared RD-014 rows are live in FORWARD_TEST, that position sizes follow the approved volatility rule, or that a drawdown will actually stop entries. An unproven brake leaves demo capital exposed to a drawdown the system was supposed to halt.

desired_outcome: The overlay loads exactly the 21 approved two-tier RD-014 rows as FORWARD_TEST, sizes every eligible row from the configured volatility-target rule on reconciled demo-fapi data, and applies the configured drawdown brake when its approved trigger is reached — each step proven live on Stratex-Server against demo-fapi only, with the manifest and brake config cited from the IN_REVIEW PR.

Scope in: the 21 RD-014 rows; two-tier classification; forward-test eligibility; volatility-targeted sizing; configured drawdown brake; manifest-to-registry reconciliation.
Scope out: adding undeclared rows; changing risk thresholds; making P&L claims before reconciliation; any production-venue order or live-money exposure.

Expected deliverables:
- RD-014 overlay load trace proving the exact 21-row set in FORWARD_TEST
- Volatility-sizing calculation trace reproducible from config and observed input data
- Drawdown-brake decision trace on reconciled demo-fapi equity/position data
- Regression evidence for the overlay and brake paths
- Evidence bundle at docs/evidence/set3/TASK-STR-FWD-021/

Dependencies:
- TASK-STR-126 — owning lane STRATEX; resource: demo-fapi venue/fill/equity reconciliation; required state: merged, deployed, and successfully reconciled on the same test window; exact prerequisite: current equity/P&L values used by the drawdown brake must be reconciled against venue fills; independence: reconciliation output is produced independently of the RD-014 overlay.
- dependency_status: BLOCKED — explicitly gated on TASK-STR-126 merged, deployed, and passing reconciliation on Stratex-Server. (Changed from BLOCKED_SOURCE; TASK-STR-126 is an upstream task dependency, not a missing design source, and host access is cleared per R2.)

Sizing: M — 5 hours.
sizing_rationale: 5 hours covers loading and diffing the exact 21-row manifest against the runtime registry, tracing volatility-targeted sizing across eligible rows, and proving the drawdown brake against reconciled equity/P&L data, including evidence capture. No new strategy logic is designed; the work is verification of the declared overlay set and its risk controls on the live daemon.

affected_files_or_services:
- Exact RD-014 overlay module — TO_BE_CITED from the IN_REVIEW PR
- Registry/manifest paths — TO_BE_CITED (exact repo path + SHA-256 of the 21-row two-tier RD-014 manifest, from the IN_REVIEW PR)
- Vol-target/drawdown-brake config file path — TO_BE_CITED from the IN_REVIEW PR
- Verified systemd unit name on Stratex-Server — TO_BE_CITED

resource_requirements: SSH/read access to Stratex-Server; demo-fapi credentials via the existing secret store; read access to the IN_REVIEW PR and the merged TASK-STR-126 reconciliation output for the same test window; the approved 21-row RD-014 manifest.

Acceptance criteria:

FWD021-AC-01 — All declared RD-014 rows load. Given the exact approved 21-row two-tier manifest is supplied (exact repo path + SHA-256 TO_BE_CITED from the IN_REVIEW PR), when the overlay starts, then all and only those rows appear as FORWARD_TEST entries. measurable_assertion: runtime row identities equal the manifest row identities. evidence_to_capture: manifest path and SHA-256, runtime registry export and comparison. failure_condition: any row is missing, duplicated or added without approval.

FWD021-AC-02 — Volatility-targeted sizing is applied. Given a valid demo-fapi data window and approved volatility-sizing configuration (exact config file path TO_BE_CITED from the IN_REVIEW PR), when each eligible row is evaluated, then its size is derived from the configured volatility-target rule. measurable_assertion: every tested sizing output is reproducible from the config and observed input data. evidence_to_capture: input volatility data, config and sizing trace. failure_condition: static or unexplained size is substituted.

FWD021-AC-03 — Drawdown brake intervenes. Given reconciled demo-fapi equity/position data reaches the configured drawdown trigger (exact vol-target/drawdown-brake config file path TO_BE_CITED from the IN_REVIEW PR; prerequisite equity/P&L values reconciled against venue fills under TASK-STR-126), when the overlay evaluates risk, then the configured brake action is applied. measurable_assertion: the risk decision and downstream entry control match the approved brake policy. evidence_to_capture: reconciled input, threshold source, brake decision and resulting entry state. failure_condition: risk entry proceeds despite a triggered brake or the test uses unreconciled P&L as authoritative.

input_fixture: The exact approved 21-row two-tier RD-014 manifest (exact repo path + SHA-256 TO_BE_CITED from the IN_REVIEW PR) and reconciled demo-fapi risk data for the same test window.

live_proof_route:
- proof_route_id: LIVE-FWD-021
- proof_mode: SANDBOX_LIVE
- target_server: Stratex-Server
- target_service: TO_BE_CITED — verified systemd unit name on Stratex-Server (replaces the generic target_service)
- target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"
- entrypoint: concrete RD-014 overlay load/evaluation and risk-brake entrypoint — TO_BE_CITED from the IN_REVIEW PR
- trigger: full manifest load followed by controlled demo-fapi evaluation
- expected_observable_result: exact 21-row set in FORWARD_TEST, volatility-based sizes, configured brake action on the reconciled trigger
- verification_method: manifest diff, sizing calculation trace, and venue reconciliation comparison
- evidence_destination: docs/evidence/set3/TASK-STR-FWD-021/
- safety_constraints: do not bypass the drawdown brake; demo-fapi only; no production-venue request; no live money
- cleanup_procedure: disable the test overlay entries, restore the prior registry snapshot, and keep the drawdown brake enabled; verify no duplicate engine remains.

Lifecycle states (5 independent states, all PENDING): implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence contract (5 keys, all PENDING; each with reference, timestamp, result; verifier != author):
- merged_commit_sha: PENDING
- ci_run_url: PENDING
- deploy_proof: PENDING
- live_behavioral_probe: PENDING — must demonstrate the exact 21-row load, vol-target sizing, and brake intervention on reconciled data
- independent_verdict: PENDING — non-author reviewer checks the other four pieces and the acceptance criteria.

Readiness: BLOCKED — gated on TASK-STR-126 (merged, deployed, passing reconciliation on Stratex-Server) and on citing the exact 21-row manifest path/SHA-256 and brake config path from the IN_REVIEW PR.

================================================================
DESIGN 16 — TASK-STR-FWD-024 — Panel-signal machinery and daemon ranking
LEGACY STATUS: IN_REVIEW
VERDICT: REVISE
READY_FOR_POOL: NO
================================================================

Identity and lineage:
- task_id: TASK-STR-FWD-024
- legacy_id: TASK-STR-FWD-024
- legacy_source_ids: [TASK-STR-FWD-024]
- source_record_url: TO_BE_CITED — WORK_BOARD.yaml line/commit link for TASK-STR-FWD-024
- source_board_state: IN_REVIEW
- original_status: IN_REVIEW
- original_evidence_summary: TO_BE_CITED — from the board record for TASK-STR-FWD-024
- recreation_batch: set3_stratex
- record_disposition: ACTIVE_RECREATE
- duplicate_of: null
- supersedes: []
- created_at: 2026-12-03
- schema_version: "1.1"

Ownership and classification:
- lane: STRATEX
- priority: P0
- author: ChatGPT — Systems & Evidence Architect
- task_class: live_service
- target_host: Stratex-Server
- scoreboard_tier: P0_SCOREBOARD
- task_type: panel_signal_integration
- component: xs_momentum, xs_lowvol, registry context and daemon ranking

Original claim: Panel-signal machinery (xs_momentum and xs_lowvol in FORWARD_TEST) computes panel signals, passes registry context, and hooks into daemon ranking on Stratex-Server (demo-fapi only).

Canonical claim: When the live Stratex daemon evaluates xs_momentum and xs_lowvol panel inputs using demo-fapi data, it must compute both panel signals, pass their registry context to the ranking layer and produce traceable rankings, without dropping or fabricating a panel result.

problem_statement: Panel machinery that computes signals but fails to supply registry context to the ranking layer cannot affect the live forward-test engine in a verifiable way: a signal calculated and then lost before ranking is indistinguishable from a signal never computed. The original design stated the integration but carried no lineage fields, no priority or author, no split problem/impact/outcome, no sizing rationale, and no cited panel_signal_service, ranking-hook or registry paths.

user_impact: Forward-test ranking decisions may silently ignore xs_momentum and xs_lowvol, so the daemon ranks strategies on incomplete information while appearing to run the full panel. Reviewers cannot trace a ranking back to the panel that produced it.

desired_outcome: Both panels compute traceable signals on live demo-fapi data, their registry context reaches the daemon ranking step, and the resulting rankings identify both panels — proven live on Stratex-Server against demo-fapi only, with the service, hook and registry paths cited from the IN_REVIEW PR.

Scope in: xs_momentum and xs_lowvol panels; registry context handoff; daemon ranking integration; one live demo-fapi ranking cycle.
Scope out: introducing additional panels; changing strategy definitions; any production-venue order or live-money exposure.

Expected deliverables:
- Per-panel live signal traces with input lineage for xs_momentum and xs_lowvol
- Registry-context handoff trace into the ranking layer
- Ranking output identifying both panels
- Evidence bundle at docs/evidence/set3/TASK-STR-FWD-024/

Dependencies: no separate task ID. Environment precondition: verified single systemd Stratex daemon and current FORWARD_TEST registry on Stratex-Server.
- dependency_status: READY — once panel_signal_service and registry paths from the IN_REVIEW PR are cited. (Changed from BLOCKED_SOURCE; stale on host reachability per R2.)

Sizing: M — 4 hours.
sizing_rationale: 4 hours covers tracing both panels through signal computation, registry-context handoff and ranking on one live cycle, plus evidence capture. The panels and ranking hook already exist in the IN_REVIEW PR; the work is live verification of the handoff, not new panel design.

affected_files_or_services:
- Exact panel_signal_service path — TO_BE_CITED from the IN_REVIEW PR
- Daemon ranking hook path — TO_BE_CITED from the IN_REVIEW PR
- Registry file paths — TO_BE_CITED from the IN_REVIEW PR
- Verified systemd unit name on Stratex-Server — TO_BE_CITED

resource_requirements: SSH/read access to Stratex-Server; demo-fapi credentials via the existing secret store; read access to the IN_REVIEW PR; the current FORWARD_TEST registry on Stratex-Server.

Acceptance criteria:

FWD024-AC-01 — xs_momentum signal is computed. Given xs_momentum is registered as a FORWARD_TEST panel and demo-fapi inputs are available, when the daemon evaluates the panel, then it emits a signal with source and input lineage. measurable_assertion: output identifies xs_momentum and its input window. evidence_to_capture: input data and signal output. failure_condition: no signal is produced or the output is untraceable.

FWD024-AC-02 — xs_lowvol signal is computed. Given xs_lowvol is registered and demo-fapi inputs are available, when the daemon evaluates the panel, then it emits a signal with source and input lineage. measurable_assertion: output identifies xs_lowvol and its input window. evidence_to_capture: input data and signal output. failure_condition: no signal is produced or the output is untraceable.

FWD024-AC-03 — Registry context reaches ranking. Given both panel signals are emitted, when the daemon ranking step runs, then it receives the correct registry context and outputs corresponding rankings. measurable_assertion: both panel IDs appear in the ranking input/output trace with consistent identity. evidence_to_capture: registry payload, handoff trace and ranking result. failure_condition: signal is calculated but lost before ranking, or mismatched registry metadata is used.

live_proof_route:
- proof_route_id: LIVE-FWD-024
- proof_mode: SANDBOX_LIVE
- target_server: Stratex-Server
- target_service: TO_BE_CITED — verified systemd unit name on Stratex-Server (replaces the generic target_service)
- target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"
- entrypoint: concrete panel_signal_service + daemon ranking hook entrypoint — TO_BE_CITED from the IN_REVIEW PR
- trigger: one live ranking cycle on demo-fapi data
- expected_observable_result: two traceable panel signals and corresponding rankings
- verification_method: signal-to-ranking trace correlation
- evidence_destination: docs/evidence/set3/TASK-STR-FWD-024/
- safety_constraints: demo-fapi only; no production routing; no live money
- cleanup_procedure: remove test-only registry entries; verify the FORWARD_TEST registry is restored and no duplicate engine remains.

Lifecycle states (5 independent states, all PENDING): implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence contract (5 keys, all PENDING; each with reference, timestamp, result; verifier != author):
- merged_commit_sha: PENDING
- ci_run_url: PENDING
- deploy_proof: PENDING
- live_behavioral_probe: PENDING — must demonstrate both panel signals and their rankings on live demo-fapi data
- independent_verdict: PENDING — non-author reviewer checks the other four pieces and the acceptance criteria.

Readiness: READY once panel_signal_service, daemon ranking hook and registry paths are cited from the IN_REVIEW PR, with the environment precondition (verified single systemd Stratex daemon and current FORWARD_TEST registry on Stratex-Server) met.

================================================================
DESIGN 17 — TASK-STR-FWD-025 — Resolution-independent forming-bar filter
LEGACY STATUS: IN_REVIEW
VERDICT: REVISE
READY_FOR_POOL: NO
================================================================

Identity and lineage:
- task_id: TASK-STR-FWD-025
- legacy_id: TASK-STR-FWD-025
- legacy_source_ids: [TASK-STR-FWD-025]
- source_record_url: TO_BE_CITED — WORK_BOARD.yaml line/commit link for TASK-STR-FWD-025
- source_board_state: IN_REVIEW
- original_status: IN_REVIEW
- original_evidence_summary: TO_BE_CITED — from the board record for TASK-STR-FWD-025
- recreation_batch: set3_stratex
- record_disposition: ACTIVE_RECREATE
- duplicate_of: null
- supersedes: []
- created_at: 2026-12-03
- schema_version: "1.1"

Ownership and classification:
- lane: STRATEX
- priority: P0
- author: ChatGPT — Systems & Evidence Architect
- task_class: live_service
- target_host: Stratex-Server
- scoreboard_tier: P0_SCOREBOARD
- task_type: market_data_time_filter
- component: _closed_frame and its Stratex lane-module callers

Original claim: Forming-bar filtering (_closed_frame across Stratex lane modules) uses resolution-independent epoch seconds compatible with pandas 3 so forming bars are excluded reliably.

Canonical claim: When any registered Stratex lane module filters demo-fapi bars through _closed_frame, it must use resolution-independent epoch-second semantics compatible with pandas 3 and exclude the currently forming bar, without raising pandas-3 type errors or leaking an incomplete bar into downstream calculations.

problem_statement: A resolution-dependent timestamp conversion can include partial bars in downstream calculations or fail outright under pandas 3, so strategies may trade on incomplete data. The original design stated the fix but carried no lineage fields, no priority or author, no split problem/impact/outcome, no sizing rationale, and listed a "code caller inventory" as a BLOCKED_SOURCE dependency — a grep/PR list of _closed_frame callers is an input fixture, not an independent task dependency, so the acceptance criteria had no fixed coverage set.

user_impact: Any Stratex lane module that calls _closed_frame with the wrong time units can leak a forming bar into indicators and signals, producing decisions on data that was not yet closed. A pandas-3 type error in any caller breaks that module's bar pipeline entirely.

desired_outcome: Every Stratex lane module calling _closed_frame shares one resolution-independent epoch-second conversion, excludes the forming bar, and runs cleanly under pandas 3 — proven live on Stratex-Server against demo-fapi bars at every resolution in the pinned caller inventory, with that inventory pasted in as the fixture.

Scope in: _closed_frame; all Stratex lane-module callers in the pinned inventory; epoch-second conversion; pandas 3 behaviour; forming-bar exclusion.
Scope out: changing the bar source, interval semantics, or strategy-specific indicator calculations; any production-venue order or live-money exposure.

Expected deliverables:
- Pinned _closed_frame caller inventory (from main / IN_REVIEW PR) used as the fixed coverage fixture
- Per-caller live filtering traces on demo-fapi bars
- Pandas 3 clean-execution evidence for every inventoried caller
- Evidence bundle at docs/evidence/set3/TASK-STR-FWD-025/

Dependencies: [] — the "code caller inventory" is a PSEUDO-dependency: a grep/PR list of _closed_frame callers is an input fixture / affected_files_or_services list, not an independent task dependency. It is removed as a dependency and pasted in as the fixture below.
- dependency_status: READY — once the caller list is pasted in as fixture.

Sizing: M — 5 hours.
sizing_rationale: 5 hours covers enumerating and pinning every _closed_frame caller, normalising the epoch-second conversion, and running actual demo-fapi bar series through each deployed caller at its resolution, plus evidence capture. The fix is one shared conversion, but coverage must be proven caller by caller, which is where the time goes.

affected_files_or_services:
- Exact pinned list of every Stratex lane module calling _closed_frame (from main / IN_REVIEW PR) — TO_BE_CITED; the list is enumerated in input_fixture below and is the fixed coverage set
- _closed_frame module path — TO_BE_CITED from main / IN_REVIEW PR
- Verified systemd unit name on Stratex-Server — TO_BE_CITED

resource_requirements: SSH/read access to Stratex-Server; demo-fapi credentials via the existing secret store; read access to main / IN_REVIEW PR for the caller inventory; pandas 3 runtime on the target host.

Acceptance criteria:

FWD025-AC-01 — Forming bar is excluded. Given a live demo-fapi bar series containing a current incomplete bar, when _closed_frame filters it, then the forming bar is excluded from the returned closed-bar frame. measurable_assertion: no returned bar has a close time later than the approved current closed-bar cutoff. evidence_to_capture: raw bars, cutoff and filtered frame. failure_condition: current forming bar appears in the output.

FWD025-AC-02 — Time conversion is resolution-independent. Given the deployed caller inventory contains multiple bar resolutions (exact pinned caller list TO_BE_CITED from main / IN_REVIEW PR), when each caller filters the corresponding live series, then timestamp handling follows the same epoch-second semantics. measurable_assertion: all callers use compatible conversion and no resolution-specific offset/error is observed. evidence_to_capture: caller list, input/output timestamps and conversion trace. failure_condition: a caller uses incompatible units or includes a forming bar.

FWD025-AC-03 — pandas 3 execution is clean. Given the production pandas 3 runtime and live demo-fapi bar payloads, when each caller in the pinned inventory runs _closed_frame, then it completes without pandas-3 type/comparison errors. measurable_assertion: every inventoried caller completes the filtering path. evidence_to_capture: runtime version, command/cycle logs and per-caller output. failure_condition: any caller raises an exception or is omitted from coverage.

input_fixture: The exact pinned list of every Stratex lane module calling _closed_frame (from main / IN_REVIEW PR) — TO_BE_CITED — plus live demo-fapi bar series at the resolutions actually used by those callers. This fixture is the fixed coverage set for FWD025-AC-02 and FWD025-AC-03; no caller may be added to or dropped from it during verification without a new pinned list.

live_proof_route:
- proof_route_id: LIVE-FWD-025
- proof_mode: SANDBOX_LIVE
- target_server: Stratex-Server
- target_service: TO_BE_CITED — verified systemd unit name on Stratex-Server (replaces the generic target_service)
- target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"
- entrypoint: concrete _closed_frame module and caller entrypoints — TO_BE_CITED from main / IN_REVIEW PR
- trigger: an actual bar-filter cycle at each resolution in the caller inventory, on live demo-fapi bars
- expected_observable_result: complete forming-bar exclusion and pandas-3-compatible output from every inventoried caller
- verification_method: raw/filtered timestamp comparison and per-caller results against the pinned inventory
- evidence_destination: docs/evidence/set3/TASK-STR-FWD-025/
- safety_constraints: no fabricated market data as integration proof; demo-fapi only; no live money
- cleanup_procedure: remove only test outputs; verify no partial-bar data remains in downstream state.

Lifecycle states (5 independent states, all PENDING): implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence contract (5 keys, all PENDING; each with reference, timestamp, result; verifier != author):
- merged_commit_sha: PENDING
- ci_run_url: PENDING
- deploy_proof: PENDING
- live_behavioral_probe: PENDING — must demonstrate forming-bar exclusion and clean pandas 3 execution for every caller in the pinned inventory
- independent_verdict: PENDING — non-author reviewer checks the other four pieces and the acceptance criteria.

Readiness: READY once the pinned _closed_frame caller list is pasted in as fixture (input_fixture above) and the _closed_frame module path is cited.

================================================================
DESIGN 21 — TASK-DB-004 — Verifiable live-state backup and isolated restore
LEGACY STATUS: MERGED
VERDICT: REVISE
READY_FOR_POOL: NO
================================================================

Identity and lineage:
- task_id: TASK-DB-004
- legacy_id: TASK-DB-004
- legacy_source_ids: [TASK-DB-004]
- source_record_url: TO_BE_CITED — WORK_BOARD.yaml line/commit link for TASK-DB-004
- source_board_state: MERGED
- original_status: MERGED
- original_evidence_summary: TO_BE_CITED — from the board record for TASK-DB-004
- recreation_batch: set3_stratex
- record_disposition: ACTIVE_RECREATE
- duplicate_of: null
- supersedes: []
- created_at: 2026-12-03
- schema_version: "1.1"

Ownership and classification:
- lane: STRATEX
- priority: P0
- author: ChatGPT — Systems & Evidence Architect
- task_class: live_service
- target_host: Stratex-Server
- scoreboard_tier: P0_SCOREBOARD
- task_type: live_state_backup_and_restore
- component: Stratex state-file backup, manifest checksum validation, isolated restore

Original claim: Stratex live state can be backed up verifiably and restored in isolation, so a current snapshot is provably complete and a restore is provably faithful without touching production state.

Canonical claim: When the backup command runs against the live Stratex state on Stratex-Server, it must create a current snapshot with a manifest whose checksums validate against the captured files, and an isolated restore of that snapshot must reproduce the captured state in a scratch location without overwriting production state or stopping the daemon without authorisation.

problem_statement: A backup that cannot be proven current, complete and restorable is not a backup: a stale snapshot reused as current, a manifest that does not match the files, or a restore that was never exercised in isolation leaves recovery unproven until the day it is needed. The original design stated the behaviour but carried no lineage fields, no priority or author, no split problem/impact/outcome, no sizing rationale, and no cited state-file inventory, backup script, unit or destination from the merged commit.

user_impact: If live Stratex state is lost or corrupted, the operator cannot prove that a usable, current snapshot exists or that it restores correctly. An untested restore risks discovering — during an incident — that the backup was incomplete or that restoring it overwrites the live state it was meant to save.

desired_outcome: A current snapshot of the exact approved state-file inventory is created on demand, its manifest checksums validate, and an isolated restore reproduces the captured state at /tmp/stratex-restore-verify-RUN_ID without touching production state — proven live on Stratex-Server, with the script, inventory and destination cited from the merged TASK-DB-004 commit.

Scope in: current snapshot creation; manifest checksum validation; isolated restore to a scratch path; the exact state-file inventory from the merged commit.
Scope out: "Fleet-wide scheduled backup and Oracle ADB scratch restore are tracked separately under TASK-SEN-009-R1." Also out of scope: production-state overwrite; unauthorised daemon stop; any production-venue order or live-money exposure.

Expected deliverables:
- Backup command output and snapshot artifact with manifest for the approved inventory
- Manifest checksum validation result
- Isolated restore trace at /tmp/stratex-restore-verify-RUN_ID with state comparison
- Evidence bundle at docs/evidence/set3/TASK-DB-004/

Dependencies: no separate task ID. Environment precondition: verified single systemd Stratex daemon active on Stratex-Server.
- dependency_status: READY — once the merged backup script, state-file inventory and destination paths are cited. (Changed from BLOCKED_SOURCE; stale on host reachability per R2.)

Sizing: M — 5 hours.
sizing_rationale: 5 hours covers inventorying the exact live state files, running the backup against the live daemon, validating manifest checksums file by file, and performing and verifying a full isolated restore, plus evidence capture. The backup script already exists in the merged commit; the work is proving it against current live state, not writing a new backup system.

affected_files_or_services:
- Exact Stratex state-file inventory paths — TO_BE_CITED from the merged TASK-DB-004 commit
- Backup script and backup unit — TO_BE_CITED from the merged TASK-DB-004 commit
- Destination path — TO_BE_CITED from the merged TASK-DB-004 commit
- Verified systemd unit name on Stratex-Server — TO_BE_CITED

resource_requirements: SSH/read access to Stratex-Server; demo-fapi credentials via the existing secret store (live-state read only); read access to the merged TASK-DB-004 commit; scratch space for the isolated restore path.

Acceptance criteria:

DB004-AC-01 — Current state snapshot is created. Given the approved Stratex state inventory (exact inventory paths TO_BE_CITED from the merged TASK-DB-004 commit) and active single daemon, when the backup command runs (concrete backup command TO_BE_CITED from the merged TASK-DB-004 commit), then it creates a new snapshot representing the current state window. measurable_assertion: artifact exists, is non-empty and has a manifest covering the approved inventory. evidence_to_capture: command output, artifact metadata, manifest and timestamp. failure_condition: no artifact, empty artifact, missing required files or stale backup reused as current.

DB004-AC-02 — Manifest checksums validate. Given a snapshot artifact and its manifest (exact backup script/destination TO_BE_CITED from the merged TASK-DB-004 commit), when checksums are recomputed over the captured files, then every manifest entry matches. measurable_assertion: zero checksum mismatches across the full inventory. evidence_to_capture: manifest, recomputed checksum report and artifact metadata. failure_condition: any mismatch, missing entry, or manifest that does not cover the approved inventory.

DB004-AC-03 — Isolated restore reproduces state. Given a validated snapshot, when it is restored to the isolated path /tmp/stratex-restore-verify-RUN_ID (RUN_ID is the run identifier), then the restored state matches the captured snapshot and production state is untouched. measurable_assertion: restored files match the snapshot by checksum and no production file is modified. evidence_to_capture: restore log, restored-file checksums, and before/after production-state comparison. failure_condition: restore diverges from the snapshot, production state is modified, or the restore requires an unauthorised daemon stop.

live_proof_route:
- proof_route_id: LIVE-DB-004
- proof_mode: SANDBOX_LIVE
- target_server: Stratex-Server
- target_service: TO_BE_CITED — verified systemd unit / backup script name from the merged TASK-DB-004 commit (replaces the generic target_service)
- target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"
- entrypoint: concrete backup command — TO_BE_CITED from the merged TASK-DB-004 commit — and the isolated restore path /tmp/stratex-restore-verify-RUN_ID
- trigger: run the backup command against current live state, validate the manifest, then restore in isolation
- expected_observable_result: current snapshot artifact with a validating manifest, and a faithful isolated restore with production state untouched
- verification_method: checksum recomputation over the full inventory and restored-state comparison
- evidence_destination: docs/evidence/set3/TASK-DB-004/
- safety_constraints: no production overwrite; no unauthorised daemon stop; demo-fapi only; no live money; restore only to the isolated scratch path
- cleanup_procedure: remove the isolated restore directory /tmp/stratex-restore-verify-RUN_ID after evidence is filed; retain the snapshot artifact and manifest; verify the daemon is still running on the same unit and production state is unchanged.

Lifecycle states (5 independent states, all PENDING): implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence contract (5 keys, all PENDING; each with reference, timestamp, result; verifier != author):
- merged_commit_sha: PENDING
- ci_run_url: PENDING
- deploy_proof: PENDING
- live_behavioral_probe: PENDING — must demonstrate current snapshot creation, manifest validation, and isolated restore
- independent_verdict: PENDING — non-author reviewer checks the other four pieces and the acceptance criteria.

Readiness: READY once the merged backup script, state-file inventory and destination paths are cited from the merged TASK-DB-004 commit, with the environment precondition (verified single systemd Stratex daemon active on Stratex-Server) met.

================================================================
DESIGN 22 — TASK-IG2-WEB-04-FIX-01 — Static asset and API root-path routing
LEGACY STATUS: MERGED
VERDICT: REVISE
READY_FOR_POOL: NO
================================================================

Identity and lineage:
- task_id: TASK-IG2-WEB-04-FIX-01
- legacy_id: TASK-IG2-WEB-04-FIX-01
- legacy_source_ids: [TASK-IG2-WEB-04-FIX-01]
- source_record_url: TO_BE_CITED — WORK_BOARD.yaml line/commit link for TASK-IG2-WEB-04-FIX-01
- source_board_state: MERGED
- original_status: MERGED
- original_evidence_summary: TO_BE_CITED — from the board record for TASK-IG2-WEB-04-FIX-01
- recreation_batch: set3_stratex
- record_disposition: ACTIVE_RECREATE
- duplicate_of: null
- supersedes: []
- created_at: 2026-12-03
- schema_version: "1.1"

Ownership and classification:
- lane: STRATEX
- priority: P0
- author: ChatGPT — Systems & Evidence Architect
- task_class: live_service
- target_host: Stratex-Server
- scoreboard_tier: P0_SCOREBOARD
- task_type: web_routing_fix
- component: site-root ingress, static asset routing, API root-path routing

Original claim: Registered static assets and API endpoints resolve from the site root instead of returning the WEB-006 live 404 failure.

Canonical claim: When a client requests a registered /static/* asset or a registered /api/* endpoint from the site root, the server must return the actual asset content or the actual API response for that registered path, without returning a 404 or unrelated content, and without treating a /health response as proof of routing.

problem_statement: The WEB-006 live 404 failure meant registered paths did not resolve from the site root: the merged fix corrects the routing, but the original design never stated which host serves the site root — Oracle Server 2 Caddy reverse proxy to Stratex-Server:8003, or Stratex-Server:8003 direct — and carried no lineage fields, no priority or author, no split problem/impact/outcome, no sizing rationale, and no concrete registered asset or API path to test against.

user_impact: Users and clients hitting the site root receive 404s for assets and API calls the service is supposed to serve, so pages break and integrations fail even though the underlying service is running. Until the ingress host is pinned, a probe can pass against the wrong host and falsely prove the fix.

desired_outcome: The site-root ingress host and listener are pinned from the merged diff, one concrete registered /static/* asset and one concrete /api/* endpoint are proven to resolve from that site root with real content, and no /health response is accepted as routing proof — proven live, with the route manifest and ingress host cited from the merged PR.

Scope in: site-root ingress host and listener; one concrete registered /static/* asset path; one concrete registered /api/* endpoint; proxy/router files touched by the merged fix.
Scope out: /health-as-proof (a healthy response never proves routing); changing unrelated routes; any production-venue order or live-money exposure.

Ingress host (HARD GATE — do not guess): TO_BE_CITED from the merged TASK-IG2-WEB-04-FIX-01 diff — state exactly one of: (a) Oracle Server 2 Caddy reverse proxy to Stratex-Server:8003, or (b) Stratex-Server:8003 direct. The ingress host is NOT stated in this design until it is cited; neither option is assumed.

Expected deliverables:
- Pinned ingress host and listener statement with the merged-diff citation
- Live resolution proof for one concrete registered /static/* asset and one concrete registered /api/* endpoint from the site root
- Proxy/router change summary from the merged PR
- Evidence bundle at docs/evidence/set3/TASK-IG2-WEB-04-FIX-01/

Dependencies: no separate task ID.
- dependency_status: READY — once the route manifest and ingress host are cited from the merged PR. (Changed from BLOCKED_SOURCE; stale per R2.)

Sizing: M — 4 hours.
sizing_rationale: 4 hours covers inspecting the merged diff to pin the ingress host and route manifest, and proving one concrete static asset and one concrete API endpoint resolve from the site root, plus evidence capture. The routing fix is already merged; the work is pinning the ingress and proving the two registered paths live, not re-implementing routing.

affected_files_or_services:
- Site-root ingress host and listener — TO_BE_CITED from the merged diff (Oracle Server 2 Caddy reverse proxy to Stratex-Server:8003, or Stratex-Server:8003 direct)
- Exact proxy/router files touched — TO_BE_CITED from the merged diff
- Verified systemd unit name — TO_BE_CITED
- One concrete registered /static/* asset path — TO_BE_CITED from the merged PR
- One concrete registered /api/* endpoint — TO_BE_CITED from the merged PR

resource_requirements: SSH/read access to Stratex-Server and, if the cited ingress is Caddy, read access to the Oracle Server 2 Caddy configuration; read access to the merged TASK-IG2-WEB-04-FIX-01 PR/diff; demo-fapi credentials via the existing secret store for any API endpoint that requires them.

Acceptance criteria:

WEB04-AC-01 — Registered static asset resolves. Given a registered static asset is selected from the deployed manifest (one concrete registered /static/* asset path TO_BE_CITED from the merged PR), when it is requested from the site root (ingress host TO_BE_CITED from the merged diff), then the server returns the actual asset content with the registered resource identity. measurable_assertion: response body matches the deployed asset and is not an error/placeholder page. evidence_to_capture: manifest entry, request URL, headers and body hash. failure_condition: registered asset returns 404 or unrelated content.

WEB04-AC-02 — Registered API endpoint resolves. Given a registered API endpoint is selected from the deployed route manifest (one concrete registered /api/* endpoint TO_BE_CITED from the merged PR), when it is requested from the site root (ingress host TO_BE_CITED from the merged diff), then the server returns the actual API response for that endpoint. measurable_assertion: response body and status match the registered endpoint contract and are not an error/placeholder page. evidence_to_capture: route manifest entry, request URL, headers and response body. failure_condition: registered endpoint returns 404 or unrelated content.

WEB04-AC-03 — Routing proof is not health-only. Given the site root is probed, when the routing result is evaluated, then the verdict rests on the concrete /static/* asset and /api/* endpoint responses above, not on a /health response. measurable_assertion: evidence contains the asset and API responses; a /health 200 alone is recorded as insufficient. evidence_to_capture: the two concrete responses plus the /health response shown separately as non-proof. failure_condition: /health, HTTP 200 alone, or process-up is presented as proof of routing.

live_proof_route:
- proof_route_id: LIVE-IG2-WEB-04-FIX-01
- proof_mode: SANDBOX_LIVE
- target_server: Stratex-Server
- target_service: TO_BE_CITED — verified systemd unit name (replaces the generic target_service)
- target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only" — adding "+ Oracle Server 2 Caddy ingress" if the cited ingress host is proxied through Oracle Server 2 Caddy
- entrypoint: site-root ingress host and listener — TO_BE_CITED from the merged diff — serving the concrete registered /static/* asset and /api/* endpoint — both TO_BE_CITED from the merged PR
- trigger: request the concrete registered /static/* asset and the concrete registered /api/* endpoint from the site root
- expected_observable_result: actual asset content and actual API response for the registered paths; no 404; no /health-as-proof
- verification_method: response body/header comparison against the deployed manifest and route manifest
- evidence_destination: docs/evidence/set3/TASK-IG2-WEB-04-FIX-01/
- safety_constraints: probe read-only registered paths only; do not alter Caddy or router configuration during verification; demo-fapi only for any venue-backed API response; no live money
- cleanup_procedure: no configuration is changed by verification; confirm the ingress, proxy and router configuration are unchanged after the probe.

Lifecycle states (5 independent states, all PENDING): implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence contract (5 keys, all PENDING; each with reference, timestamp, result; verifier != author):
- merged_commit_sha: PENDING
- ci_run_url: PENDING
- deploy_proof: PENDING
- live_behavioral_probe: PENDING — must demonstrate the concrete /static/* asset and /api/* endpoint resolving from the pinned site root
- independent_verdict: PENDING — non-author reviewer checks the other four pieces and the acceptance criteria.

Readiness: READY once the route manifest and ingress host are cited from the merged PR. The ingress host must be pinned from the merged diff before any probe is treated as proof; probing the wrong host proves nothing.

================================================================
DESIGN 25 — TASK-REL-003 — Single-daemon operational continuity
LEGACY STATUS: MERGED
VERDICT: REVISE
READY_FOR_POOL: NO
================================================================

Identity and lineage:
- task_id: TASK-REL-003
- legacy_id: TASK-REL-003
- legacy_source_ids: [TASK-REL-003]
- source_record_url: TO_BE_CITED — WORK_BOARD.yaml line/commit link for TASK-REL-003
- source_board_state: MERGED
- original_status: MERGED
- original_evidence_summary: TO_BE_CITED — from the board record for TASK-REL-003
- recreation_batch: set3_stratex
- record_disposition: ACTIVE_RECREATE
- duplicate_of: null
- supersedes: []
- created_at: 2026-12-03
- schema_version: "1.1"

Ownership and classification:
- lane: STRATEX
- priority: P0
- author: ChatGPT — Systems & Evidence Architect
- task_class: live_service
- target_host: Stratex-Server
- scoreboard_tier: P0_SCOREBOARD
- task_type: operational_continuity
- component: single-daemon lifecycle and engine cycle

Original claim: A single Stratex daemon operates continuously on Stratex-Server, completing configured engine cycles against demo-fapi without duplicate engines or lifecycle breaks.

Canonical claim: When the single approved Stratex daemon runs on Stratex-Server, it must remain the only active engine instance and complete one full configured engine cycle from scan to demo-fapi state/order behaviour, without a duplicate daemon, a lifecycle break, or a health-only claim standing in for the completed cycle.

problem_statement: Operational continuity is a lifecycle claim, not a process listing: a daemon can be up yet unable to complete an engine cycle, and a duplicate daemon can split state between two engines. The original design stated the continuity check but carried no lineage fields, no priority or author, no split problem/impact/outcome, no sizing rationale, no cited systemd unit or engine-loop module, and a stale BLOCKED_SOURCE dependency status for its TASK-TRUST-001 gate.

user_impact: If the daemon cannot complete a full scan-to-demo-fapi cycle, the engine is effectively down while appearing healthy. If two daemons run, orders and state can diverge between them. Either failure is invisible to a health check and only surfaces as missed or duplicated trading behaviour.

desired_outcome: Exactly one daemon is active, and it completes one full configured engine cycle linked to observable demo-fapi state/order behaviour — proven live on Stratex-Server against demo-fapi only, after its TASK-TRUST-001 gate is satisfied, with the unit file and engine-loop module cited.

Scope in: single-daemon lifecycle; one complete configured engine cycle from scan to demo-fapi state/order behaviour; daemon identity and process verification.
Scope out: TASK-REL-003 is single-daemon lifecycle + one complete scan-to-demo-fapi cycle. It is distinct from TASK-STR-FWD-015 (decoupled ~15s heartbeat pulse) and from Set 2 STR-CANON-*. The heartbeat pulse is liveness evidence, not a completed engine cycle, and the Set 2 canonical records are separate scope. Also out of scope: any production-venue order or live-money exposure.

Expected deliverables:
- Single-daemon identity proof (systemd state + process identity)
- One complete configured engine-cycle trace ending in observable demo-fapi state/order behaviour
- Evidence bundle at docs/evidence/set3/TASK-REL-003/

Dependencies:
- TASK-TRUST-001 — owning lane STRATEX; resource: fail-closed trading guard and truthful read surfaces; required state: the guard design is applied and its live-trading block is verified on Stratex-Server, so the continuity cycle runs under a proven demo-fapi-only guard; exact prerequisite: TASK-TRUST-001 implemented, tested, merged, deployed and production-verified on Stratex-Server; independence: the guard is a separate safety deliverable from this continuity check.
- dependency_status: BLOCKED — gated on TASK-TRUST-001. (Changed from BLOCKED_SOURCE; TASK-TRUST-001 is an upstream task dependency, not a missing design source, and host access is cleared per R2.)

Sizing: S — 2–3 hours (tightened from M — 6h).
sizing_rationale: Tightened to S — 2–3h because the single daemon is already live on Stratex-Server: no remaining repair work is itemised, so this record is verification-only — confirm exactly one daemon is active and observe one complete configured engine cycle to demo-fapi behaviour, plus evidence capture. If execution finds remaining repair work, the size must be re-opened with that work itemised; it must not silently return to M — 6h.

affected_files_or_services:
- Exact systemd unit file — TO_BE_CITED
- Engine-loop module path — TO_BE_CITED
- Verified systemd unit name on Stratex-Server — TO_BE_CITED

resource_requirements: SSH/read access to Stratex-Server; demo-fapi credentials via the existing secret store; read access to the TASK-TRUST-001 gate evidence.

Acceptance criteria:

REL003-AC-01 — Exactly one daemon is active. Given Stratex-Server is accessible and the approved daemon unit is identified (exact systemd unit file TO_BE_CITED), when the service/process state is inspected, then exactly one approved engine daemon instance is active. measurable_assertion: one active service instance and one matching engine process identity. evidence_to_capture: systemd state, process identity and unit configuration. failure_condition: zero active instances, multiple engine processes or ambiguous ownership.

REL003-AC-02 — One complete engine cycle runs. Given the single daemon is active and a configured engine cycle is triggered, when the cycle runs to completion, then it produces the configured scan-to-demo-fapi state/order behaviour. measurable_assertion: the cycle trace shows scan, decision and demo-fapi state/order observations in sequence with no missing stage. evidence_to_capture: cycle trace, daemon logs and demo-fapi state/order observations. failure_condition: the cycle stalls, skips a stage, or only a health/process-up signal is offered as the result.

REL003-AC-03 — Cycle behaviour is demo-fapi linked. Given the completed engine cycle, when its outputs are compared with demo-fapi venue state, then the observed state/order behaviour matches the demo-fapi record for that cycle. measurable_assertion: cycle outputs reconcile to the demo-fapi venue record under the approved comparison rule; no production-venue request appears. evidence_to_capture: cycle output, demo-fapi venue record and comparison. failure_condition: outputs cannot be linked to demo-fapi state, or any production-venue request is observed.

live_proof_route:
- proof_route_id: LIVE-REL-003
- proof_mode: SANDBOX_LIVE
- target_server: Stratex-Server
- target_service: TO_BE_CITED — verified systemd unit name on Stratex-Server (replaces the generic target_service)
- target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"
- entrypoint: concrete engine-cycle entrypoint (engine-loop module TO_BE_CITED) under the single approved daemon
- trigger: one complete configured engine cycle on demo-fapi
- expected_observable_result: exactly one active daemon and one completed scan-to-demo-fapi cycle with observable venue-linked state/order behaviour
- verification_method: systemd/process identity check plus cycle-trace-to-venue comparison; a health check alone is not proof
- evidence_destination: docs/evidence/set3/TASK-REL-003/
- safety_constraints: do not start a second daemon; do not stop or restart the live daemon without approval; demo-fapi only; no live money
- cleanup_procedure: confirm exactly one daemon remains active and no test configuration or duplicate process remains; verify the TASK-TRUST-001 guard is still in its demo-fapi-only state.

Lifecycle states (5 independent states, all PENDING): implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence contract (5 keys, all PENDING; each with reference, timestamp, result; verifier != author):
- merged_commit_sha: PENDING
- ci_run_url: PENDING
- deploy_proof: PENDING
- live_behavioral_probe: PENDING — must demonstrate one complete configured engine cycle linked to demo-fapi state/order behaviour under exactly one daemon
- independent_verdict: PENDING — non-author reviewer checks the other four pieces and the acceptance criteria.

Readiness: BLOCKED — gated on TASK-TRUST-001. Verification-only sizing S — 2–3h applies because the daemon is already live; any remaining repair work must be itemised before the size is re-opened.

================================================================
CONSOLIDATED REGISTER — PART 3 OF 4 (REVISE records 7–12)
================================================================

- TASK-STR-FWD-021 — M — 5h — dependency_status BLOCKED (TASK-STR-126) — VERDICT REVISE — READY_FOR_POOL NO
- TASK-STR-FWD-024 — M — 4h — dependency_status READY (once panel_signal_service and registry paths cited) — VERDICT REVISE — READY_FOR_POOL NO
- TASK-STR-FWD-025 — M — 5h — dependency_status READY (dependencies: []; caller list as fixture) — VERDICT REVISE — READY_FOR_POOL NO
- TASK-DB-004 — M — 5h — dependency_status READY (once merged backup script/inventory/destination cited) — VERDICT REVISE — READY_FOR_POOL NO
- TASK-IG2-WEB-04-FIX-01 — M — 4h — dependency_status READY (once route manifest and ingress host cited; ingress host NOT guessed) — VERDICT REVISE — READY_FOR_POOL NO
- TASK-REL-003 — S — 2–3h (tightened from M — 6h; verification-only) — dependency_status BLOCKED (TASK-TRUST-001) — VERDICT REVISE — READY_FOR_POOL NO

Part 3 total: 6 records, 25–26 focused hours. All six records: lane STRATEX, priority P0, author "ChatGPT — Systems & Evidence Architect", record_disposition ACTIVE_RECREATE, recreation_batch set3_stratex, schema_version "1.1", proof_mode SANDBOX_LIVE, target_environment "production Stratex-Server daemon / demo-fapi.binance.com only", 5 lifecycle states PENDING, 5-key evidence PENDING with verifier != author. No record in this part is READY_FOR_POOL. Records 13–14 (P10-01, P22-335) follow in Part 4 and are not produced here.

Sources verified for this part: the regenerated Set 3 designs (2026-12-03) in the "Confirm Documents Read" conversation — FWD-021, FWD-024, FWD-025 designs and all acceptance criteria for all six records re-read from that reply before amending; Gemini 1 gate detail filed 2026-12-05 as supplied in the instruction. Values the gate detail requires from a live source (systemd unit names, manifest path + SHA-256, config paths, panel/ranking/registry paths, _closed_frame caller list, backup script/inventory/destination, ingress host, concrete /static/* and /api/* paths, unit file and engine-loop module) are marked TO_BE_CITED and were not invented.
