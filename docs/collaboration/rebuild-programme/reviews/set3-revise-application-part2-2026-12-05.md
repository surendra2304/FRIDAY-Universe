# Set 3 REVISE Application — Part 2 of 3 (FWD-012, FWD-015, FWD-017, FWD-016)

Coordinator header (filed 2026-12-05 ~06:04 IST from the CG1 browser handoff body):
- Source: ChatGPT 1 ("Reverification programme design", chatgpt.com/c/6b113014-a3b8-83ee-9596-905344937861),
  Thinking mode ON. Amended designs delivered as the task's final output 05:54–06:01 IST.
- Records: TASK-STR-FWD-012, TASK-STR-FWD-015, TASK-STR-FWD-017, TASK-STR-FWD-016
  (REVISE records 3–6 of 14). Gate verdict for all four: REVISE; READY_FOR_POOL: NO.
  Standing rulings R1/R2/R3 applied. No concrete value invented — every unit name, path,
  endpoint, config value, threshold, URL and evidence summary is written with the exact
  placeholder the gate detail names and marked TO_BE_CITED.
- Hard gates resolved: FWD-015 AC-03 uses the stopped-heartbeat-file consumer check
  (the live daemon is NOT stopped or restarted; the owner-approved stop+restart window
  alternative is NOT used) — the AC-03/rollback contradiction is resolved as the gate
  detail allows. FWD-016 corrected to the board's verbatim rule: an exclusively-sleeve
  1wk side wins over an exclusively non-sleeve non-1wk side + deferred sleeve entry.
- Dispositions: FWD-012 dependency READY; FWD-015 dependency READY; FWD-017 dependency
  BLOCKED (explicitly gated on TASK-STR-126 merged, deployed, and passing reconciliation
  on Stratex-Server); FWD-016 dependency READY once the exact precedence/deferral config
  path from the IN_REVIEW PR is cited. FWD-017 AC-02 isolation: the controlled unmatched
  close is simulated in an isolated test-only copy of the sweep input — no test row is
  written to the real demo ledger and no real ledger row is modified.
- NOTE (coordinator): all four records carry created_at=2026-12-03 as delivered — the
  recreation date, not independently verified against a source. Flag at the confirmation
  gate (same note as Part 1).
- Next: Part 3 (chunks 3–4 records) + Part 4 (chunk 5 records) → Gemini 1 confirmation
  gate → release.

SET 3 REVISE APPLICATION — PART 2 OF 3: Amended designs for REVISE records 3–6 (TASK-STR-FWD-012, TASK-STR-FWD-015, TASK-STR-FWD-017, TASK-STR-FWD-016). Standing rulings applied: R1 SANDBOX_LIVE, target_environment verbatim "production Stratex-Server daemon / demo-fapi.binance.com only"; R2 host-reachability no longer blocks gating; R3 self-dependency Case A/B/C (no self-dependency in any of these four records). Gate verdict for all four records: REVISE; READY_FOR_POOL: NO. No concrete value (unit name, path, endpoint, config value, threshold, URL, evidence summary) has been invented: every such value is written with the exact placeholder the gate detail names and marked TO_BE_CITED. FWD-015 AC-03 hard gate resolved as the detail allows: the stopped-heartbeat-file consumer check (the live daemon is NOT stopped or restarted; the owner-approved stop+restart window alternative is NOT used). FWD-016 corrected to the board's verbatim rule: an exclusively-sleeve 1wk side wins over an exclusively non-sleeve non-1wk side + deferred sleeve entry. Source verified in this turn: the original Set 3 designs for all four records are present in the "Confirm Documents Read" conversation (regenerated Set 3 reply, 2026-12-03), and the gate detail for records 3–6 was applied to them.

6. TASK-STR-FWD-012 — Per-strategy maximum stop override

Identity and ownership: task_id=TASK-STR-FWD-012; legacy_id=TASK-STR-FWD-012; legacy_source_ids=[TASK-STR-FWD-012]; source_record_url=TO_BE_CITED — WORK_BOARD.yaml line/commit link; source_board_state=IN_REVIEW; original_status=IN_REVIEW; original_evidence_summary=TO_BE_CITED — from board record; recreation_batch=set3_stratex; record_disposition=ACTIVE_RECREATE; duplicate_of=null; supersedes=[]; created_at=2026-12-03; schema_version="1.1"; lane=STRATEX; priority=P0; author="ChatGPT — Systems & Evidence Architect"; task_type=strategy_gate_behaviour; affected_agents=[Stratex]; component=stop-percentage gate and strategy overrides.

Classification: task_class=live_service; target_host=Stratex-Server; scoreboard_tier=P0_SCOREBOARD.

Original claim: Per-strategy max_stop_pct overrides allow eligible strategies (sleeve_shock_breakout and dow_effect) to clear gate checks instead of being silently blocked by a 15% engine-global cap.

Canonical claim: When either eligible strategy submits a demo-fapi signal whose stop percentage is above the 15% global cap but below that strategy's configured max_stop_pct, Stratex must apply the strategy-specific override and pass the stop gate, without weakening the configured stop limit for other strategies.

problem_statement: An engine-global cap can incorrectly block a strategy-specific approved configuration.

user_impact: Eligible strategies (sleeve_shock_breakout and dow_effect) can be silently blocked by the 15% engine-global cap despite having an approved strategy-specific override.

desired_outcome: Override precedence is proven and boundaries are preserved: eligible strategies clear the stop gate under their own override, and the global cap still applies to strategies without an applicable override.

Scope in: the two named strategies; configuration resolution; stop gate; non-eligible strategy isolation.

Scope out: changing the 15% global cap or increasing any strategy's approved override.

expected_deliverables:
  - "Per-strategy gate-decision traces for sleeve_shock_breakout and dow_effect showing the strategy override applied."
  - "Non-eligible strategy control trace showing the global cap still applies."
  - "Deployed config/override provenance (config file path and deployed max_stop_pct values)."
  - "Demo-fapi live probe bundle."
  - "Regression tests."
  - "Rollback note."

Dependencies: no separate task ID in the brief. Environment gate: one daemon and the actual deployed strategy configs.

dependency_status: READY — environment precondition: verified single systemd Stratex daemon active on Stratex-Server with current strategy configs loaded.

Sizing: M — 4 hours.

sizing_rationale: 4 hours covers the stop-gate precedence and config-merge inspection, controlled signals for both eligible strategies plus a non-eligible control, gate-decision trace comparison and regression evidence.

affected_files_or_services: TO_BE_CITED — exact stop-gate module path; TO_BE_CITED — strategy config file paths from the IN_REVIEW PR; TO_BE_CITED — verified systemd unit name on Stratex-Server. Functional scope from the original design: stop-gate precedence and config merge order.

resource_requirements: SSH/read access to Stratex-Server; both strategy configurations (TO_BE_CITED — exact config file path and deployed max_stop_pct values); controlled demo-fapi signal payloads with a stop value strictly between the global cap and the loaded strategy override.

Implementation approach: inspect stop-gate precedence and the config merge order. Derive test stop values from each strategy's deployed override at runtime; do not hardcode an override value.

Fixtures / resources: both strategy configurations; controlled demo-fapi signal payloads with a stop value strictly between the global cap and the loaded strategy override.

Risk: High — order-risk validation.

Rollback: revert precedence patch and disable the test signals; preserve all approved risk settings.

Acceptance criteria

FWD012-AC-01 — Eligible strategy overrides global cap. Given: sleeve_shock_breakout is configured with a verified override above 15% (config file path: TO_BE_CITED — exact config file path from Stratex-Server / IN_REVIEW PR; deployed max_stop_pct: TO_BE_CITED — deployed max_stop_pct value for sleeve_shock_breakout). When: a valid test signal uses a stop value greater than 15% and less than the loaded override. Then: the strategy-specific gate accepts it. measurable_assertion: the decision trace names the strategy override as the applicable limit. evidence_to_capture: loaded config, test signal and gate trace. failure_condition: the engine-global cap rejects the signal despite a valid strategy override.

FWD012-AC-02 — Second eligible strategy behaves consistently. Given: dow_effect has a verified override (config file path: TO_BE_CITED — exact config file path from Stratex-Server / IN_REVIEW PR; deployed max_stop_pct: TO_BE_CITED — deployed max_stop_pct value for dow_effect). When: an equivalent in-range test signal is evaluated. Then: the gate uses that strategy's own override. measurable_assertion: the result follows the deployed dow_effect limit rather than a shared hardcoded value. evidence_to_capture: config and gate trace. failure_condition: the override is ignored or borrowed from the other strategy.

FWD012-AC-03 — Override does not leak. Given: a strategy without an applicable override is evaluated. When: its stop value exceeds the global limit. Then: the normal global gate remains effective. measurable_assertion: no unrelated strategy gains the two overrides. evidence_to_capture: non-eligible strategy decision trace. failure_condition: override is applied outside the two eligible strategies.

Live proof route: proof_route_id=LIVE-FWD-012; proof_mode=SANDBOX_LIVE; target_server=Stratex-Server; target_service=TO_BE_CITED — verified systemd unit name; target_environment="production Stratex-Server daemon / demo-fapi.binance.com only"; entrypoint=TO_BE_CITED — concrete stop-gate entrypoint (live stop gate); trigger=controlled signals for both eligible strategies and one non-eligible control; input_fixture=controlled demo-fapi signal payloads with stop values derived from deployed config (TO_BE_CITED — exact config file path and deployed max_stop_pct values); expected_observable_result=override acceptance only where configured; verification_method=gate-decision trace; evidence_destination=docs/evidence/set3/TASK-STR-FWD-012/; safety_constraints=no production orders; cleanup_procedure=remove all test signals and restore prior strategy state.

Lifecycle: implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence (5-key contract; each key carries reference, timestamp, result; verifier != author):
merged_commit_sha: {reference: PENDING, timestamp: PENDING, result: PENDING}
ci_run_url: {reference: PENDING, timestamp: PENDING, result: PENDING}
deploy_proof: {reference: PENDING, timestamp: PENDING, result: PENDING}
live_behavioral_probe: {reference: PENDING, timestamp: PENDING, result: PENDING}
independent_verdict: {reference: PENDING, timestamp: PENDING, result: PENDING, verifier: non-author — the independent reviewer must not be the implementation author}

Readiness: REVISED — READY_FOR_POOL: NO (gate verdict). dependency_status: READY per the gate's environment precondition. Execution still requires the TO_BE_CITED live-source values (exact stop-gate module path, strategy config file paths and deployed max_stop_pct values, verified systemd unit name, concrete stop-gate entrypoint, source_record_url, original_evidence_summary) to be cited from live sources before the probe runs.

7. TASK-STR-FWD-015 — Independent daemon heartbeat pulse

Identity and ownership: task_id=TASK-STR-FWD-015; legacy_id=TASK-STR-FWD-015; legacy_source_ids=[TASK-STR-FWD-015]; source_record_url=TO_BE_CITED — WORK_BOARD.yaml line/commit link; source_board_state=IN_REVIEW; original_status=IN_REVIEW; original_evidence_summary=TO_BE_CITED — from board record; recreation_batch=set3_stratex; record_disposition=ACTIVE_RECREATE; duplicate_of=null; supersedes=[]; created_at=2026-12-03; schema_version="1.1"; lane=STRATEX; priority=P0; author="ChatGPT — Systems & Evidence Architect"; task_type=daemon_liveness; affected_agents=[Stratex]; component=heartbeat pulse thread and daemon_heartbeat.json.

Classification: task_class=live_service; target_host=Stratex-Server; scoreboard_tier=P0_SCOREBOARD.

Original claim: The Stratex-Daemon heartbeat decouples from scan-cycle completion via a ~15s pulse thread so liveness reflects process activity rather than cycle boundaries.

Canonical claim: When the daemon is active on demo-fapi and a scan cycle is still running or has not completed, the heartbeat writer must continue updating daemon_heartbeat.json according to the configured approximately 15-second pulse, without falsely indicating liveness after the daemon has stopped.

problem_statement: A heartbeat tied to scan completion can make a live process look dead during long cycles or make stale state look alive.

user_impact: A live process can look dead during long cycles, or stale state can look alive, so liveness cannot be trusted.

desired_outcome: The pulse must represent actual process activity independently of strategy-cycle completion.

Scope in: heartbeat writer; pulse scheduling; timestamp and process identity; independence from scan completion.

Scope out: treating heartbeat updates as proof of strategy correctness or replacing the behavioural engine checks.

Dependencies: single Stratex daemon must be running; duplicate daemon processes must be stopped. No separate task ID is stated.

dependency_status: READY — citing verified single systemd daemon on Stratex-Server.

Sizing: S — 3 hours.

sizing_rationale: 3 hours covers decoupling the pulse from the scan loop, observing heartbeat updates across scan-cycle intervals, process-identity verification and the stopped-heartbeat consumer check.

affected_files_or_services: TO_BE_CITED — exact heartbeat writer module; TO_BE_CITED — daemon_heartbeat.json path; TO_BE_CITED — verified systemd unit name on Stratex-Server. Functional scope from the original design: heartbeat pulse thread and daemon_heartbeat.json.

resource_requirements: SSH/read access to Stratex-Server; daemon_heartbeat.json (TO_BE_CITED — daemon_heartbeat.json path); long-running or deliberately delayed demo-fapi scan; system process identity.

Implementation approach: decouple pulse generation from the strategy scan loop; ensure each update is written atomically and includes a fresh timestamp and the active process identity. Use the deployed configured interval around the brief's ~15-second cadence; do not invent a tolerance that is not in the approved config.

Fixtures / resources: daemon_heartbeat.json; long-running or deliberately delayed demo-fapi scan; system process identity.

Risk: Medium.

Rollback: revert the pulse-thread change; retain prior heartbeat format for consumers; do not kill/restart a live engine during observation.

Acceptance criteria

FWD015-AC-01 — Pulse updates independently. Given: the daemon is active and a scan cycle spans more than one configured heartbeat interval. When: the cycle remains incomplete. Then: heartbeat timestamps continue advancing at the configured approximately 15-second cadence. measurable_assertion: multiple heartbeat updates occur during the same incomplete scan and their intervals match the configured pulse cadence. evidence_to_capture: timestamped heartbeat snapshots and scan-cycle timestamps. failure_condition: heartbeat advances only when a scan completes.

FWD015-AC-02 — Heartbeat identifies the active process. Given: the daemon process is active. When: a heartbeat is written. Then: its process identity and timestamp correspond to the currently running daemon instance. measurable_assertion: the heartbeat's process identity maps to the active service instance. evidence_to_capture: heartbeat file, process table and service journal. failure_condition: heartbeat references a stale or different process.

stale_heartbeat_threshold: TO_BE_CITED — exact configured stale-heartbeat threshold from the deployed config / ~/workspace/stratex-heartbeat/STATE.md (e.g., 60s — do not invent if different).

FWD015-AC-03 — Stopped daemon does not appear live (resolved via stopped-heartbeat-file consumer check; the live daemon is NOT stopped or restarted). Given: the exact configured stale-heartbeat threshold (TO_BE_CITED — exact configured stale-heartbeat threshold from the deployed config / ~/workspace/stratex-heartbeat/STATE.md; e.g., 60s — do not invent if different) and a stopped-heartbeat file whose timestamp is older than that threshold. When: the heartbeat consumer evaluates that stopped-heartbeat file. Then: the consumer reports the heartbeat as stale/not-live and does not represent it as a current live pulse. measurable_assertion: the consumer's freshness verdict is consistent with the configured stale-heartbeat threshold for the file's age. evidence_to_capture: stopped-heartbeat file, its timestamp, the configured threshold, and the consumer's freshness verdict. failure_condition: the consumer represents a heartbeat older than the threshold as fresh liveness, or the threshold cannot be cited from the deployed config / STATE.md.

Resolution of the AC-03 / rollback contradiction (as the gate detail allows): this record uses the stopped-heartbeat-file consumer check. The live daemon is NOT stopped or restarted for AC-03; the owner-approved systemd stop+restart window alternative is NOT used. Rollback's "do not kill/restart a live engine during observation" therefore stands without conflict.

Live proof route: proof_route_id=LIVE-FWD-015; proof_mode=SANDBOX_LIVE; target_server=Stratex-Server; target_service=TO_BE_CITED — verified systemd unit name; target_environment="production Stratex-Server daemon / demo-fapi.binance.com only"; entrypoint=TO_BE_CITED — concrete heartbeat writer/scan-loop entrypoint; trigger=a naturally long demo scan or controlled delay; input_fixture=live heartbeat file and scan journal, plus a stopped-heartbeat file for the AC-03 consumer check; expected_observable_result=continuing pulses independent of scan completion, and a stale verdict for the stopped-heartbeat file; verification_method=correlate timestamps and process identity; compare the consumer's freshness verdict against the configured stale-heartbeat threshold; evidence_destination=docs/evidence/set3/TASK-STR-FWD-015/; safety_constraints=no duplicate daemon startup; no daemon stop/restart for AC-03 — the stale-heartbeat check uses a stopped-heartbeat file only; cleanup_procedure=remove only the controlled delay; verify the live daemon is still running and the heartbeat is current; no restart is performed for AC-03.

Lifecycle: implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence (5-key contract; each key carries reference, timestamp, result; verifier != author):
merged_commit_sha: {reference: PENDING, timestamp: PENDING, result: PENDING}
ci_run_url: {reference: PENDING, timestamp: PENDING, result: PENDING}
deploy_proof: {reference: PENDING, timestamp: PENDING, result: PENDING}
live_behavioral_probe: {reference: PENDING, timestamp: PENDING, result: PENDING}
independent_verdict: {reference: PENDING, timestamp: PENDING, result: PENDING, verifier: non-author — the independent reviewer must not be the implementation author}

Readiness: REVISED — READY_FOR_POOL: NO (gate verdict). dependency_status: READY per the gate's verified single daemon. Execution still requires the TO_BE_CITED live-source values (exact heartbeat writer module, daemon_heartbeat.json path, verified systemd unit name, concrete heartbeat writer/scan-loop entrypoint, exact configured stale-heartbeat threshold, source_record_url, original_evidence_summary) to be cited from live sources before the probe runs.

10. TASK-STR-FWD-017 — Matched-close false-alert suppression

Identity and ownership: task_id=TASK-STR-FWD-017; legacy_id=TASK-STR-FWD-017; legacy_source_ids=[TASK-STR-FWD-017]; source_record_url=TO_BE_CITED — WORK_BOARD.yaml line/commit link; source_board_state=IN_REVIEW; original_status=IN_REVIEW; original_evidence_summary=TO_BE_CITED — from board record; recreation_batch=set3_stratex; record_disposition=ACTIVE_RECREATE; duplicate_of=null; supersedes=[]; created_at=2026-12-03; schema_version="1.1"; lane=STRATEX; priority=P0; author="ChatGPT — Systems & Evidence Architect"; task_type=venue_close_reconciliation_alert; affected_agents=[Stratex]; component=unrecorded_close alert, close sweep and recorded close matching.

Classification: task_class=live_service; target_host=Stratex-Server; scoreboard_tier=P0_SCOREBOARD.

Original claim: The unrecorded_close alert path does not raise false alerts when venue closes match recorded closes (order-id for order-id with zero missing funds).

Canonical claim: When a demo-fapi venue close matches the recorded close by the same order ID and the reconciled funds difference is zero under the approved venue reconciliation rules, Stratex must suppress the unrecorded_close alert, without suppressing a genuine unmatched close.

problem_statement: False close alerts create noise and undermine trust in reconciliation, while over-suppression could hide real missing closes.

user_impact: Operators lose trust in reconciliation when false alerts fire, and real missing closes can be hidden if suppression is over-applied.

desired_outcome: Both matched and unmatched paths must be distinguishable: matched closes suppress the alert and genuine unmatched closes still alert.

Scope in: close sweep; order-ID matching; zero-missing-funds matched case; positive control for genuine unmatched close.

Scope out: changing venue close history or asserting final ledger truth before the reconciliation prerequisite.

Dependencies: TASK-STR-126 — owning lane STRATEX; resource demo-fapi venue/fill/ledger reconciler; required state merged, deployed and passing its current reconciliation; exact prerequisite same-window venue close and recorded close reconciliation must be proven before the matched-close result is considered final; independence the reconciliation task must not rely on this task's alert-suppression output.

dependency_status: BLOCKED — explicitly gated on TASK-STR-126 merged, deployed, and passing reconciliation on Stratex-Server.

Sizing: M — 4 hours.

sizing_rationale: 4 hours covers tracing the close sweep, order-ID matching and funds-difference calculation, the matched-close case, the controlled unmatched positive control and regression evidence.

affected_files_or_services: TO_BE_CITED — exact sweep resolver module path; TO_BE_CITED — raise_alert stamp module path (from the IN_REVIEW PR); TO_BE_CITED — verified systemd unit name on Stratex-Server. Functional scope from the original design: venue close ingestion, ledger close association, funds-difference calculation and unrecorded_close alert predicate.

resource_requirements: SSH/read access to Stratex-Server; matched demo-fapi close pair; controlled unmatched positive-control case; current reconciliation output (TASK-STR-126).

Implementation approach: trace venue close ingestion, ledger close association, funds-difference calculation and unrecorded_close alert predicate. Use venue-generated demo-fapi closes and the approved reconciliation data.

Fixtures / resources: matched demo-fapi close pair; controlled unmatched positive-control case; current reconciliation output.

Risk: High — financial reconciliation alerting.

Rollback: revert only the alert predicate change; retain close records; do not discard or rewrite ledger events.

Acceptance criteria

FWD017-AC-01 — Matched close is not falsely alerted. Given: a demo-fapi venue close and recorded close share the same order ID and reconcile to zero missing funds under the approved rules. When: the sweep/close-check path processes them. Then: no unrecorded_close alert is emitted. measurable_assertion: the matched close is associated and alert count for that matched pair is zero. evidence_to_capture: venue close, recorded close, reconciliation result and alert output. failure_condition: a false alert is emitted or the order IDs are not matched.

FWD017-AC-02 — Genuine unmatched close still alerts. Given: a controlled demo-fapi close has no corresponding recorded close under the reconciliation rules. When: the sweep runs. Then: the system emits the configured alert for that unmatched case. measurable_assertion: the genuine unmatched close is not silently suppressed. evidence_to_capture: unmatched venue record and alert trace. failure_condition: the unmatched close is treated as matched or no alert is generated.

FWD017-AC-03 — Matching uses the order identity and funds result. Given: close records are processed. When: the matching decision is made. Then: the order ID and approved funds reconciliation result are both present in the decision trace. measurable_assertion: the alert decision is reproducible from these fields. evidence_to_capture: decision trace and reconciler output. failure_condition: match suppression depends on a broad time-only or amount-only heuristic.

Live proof route: proof_route_id=LIVE-FWD-017; proof_mode=SANDBOX_LIVE; target_server=Stratex-Server; target_service=TO_BE_CITED — verified systemd unit name; target_environment="production Stratex-Server daemon / demo-fapi.binance.com only"; entrypoint=TO_BE_CITED — concrete close-sweep entrypoint (deployed close sweep/alert path); trigger=one matched close and one controlled unmatched positive control; input_fixture=corresponding venue and recorded close pairs; FWD017-AC-02 isolation: the controlled unmatched close is simulated in an isolated test-only copy of the sweep input with the recorded-close row withheld for that test run only — no test row is written to the real demo ledger and no real ledger row is modified; expected_observable_result=no false alert for matched pair and correct alert for the control; verification_method=order-ID-level comparison with reconciliation output; evidence_destination=docs/evidence/set3/TASK-STR-FWD-017/; safety_constraints=changing historical venue records is forbidden; real demo ledger history is never corrupted — the controlled unmatched close is isolated from real ledger rows; cleanup_procedure=remove the isolated test-only unmatched-close record; confirm no orphan test rows remain in the real demo ledger and no real ledger row was mutated; remove only test-generated demo activity where permitted.

Lifecycle: implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence (5-key contract; each key carries reference, timestamp, result; verifier != author):
merged_commit_sha: {reference: PENDING, timestamp: PENDING, result: PENDING}
ci_run_url: {reference: PENDING, timestamp: PENDING, result: PENDING}
deploy_proof: {reference: PENDING, timestamp: PENDING, result: PENDING}
live_behavioral_probe: {reference: PENDING, timestamp: PENDING, result: PENDING}
independent_verdict: {reference: PENDING, timestamp: PENDING, result: PENDING, verifier: non-author — the independent reviewer must not be the implementation author}

Readiness: REVISED — READY_FOR_POOL: NO (gate verdict). dependency_status: BLOCKED — explicitly gated on TASK-STR-126 merged, deployed, and passing reconciliation on Stratex-Server. Execution still requires the TO_BE_CITED live-source values (exact sweep resolver and raise_alert stamp module paths, verified systemd unit name, concrete close-sweep entrypoint, source_record_url, original_evidence_summary) to be cited from live sources, and TASK-STR-126 to pass reconciliation, before the probe runs.

11. TASK-STR-FWD-016 — Sleeve-versus-DOW timeframe confluence

Identity and ownership: task_id=TASK-STR-FWD-016; legacy_id=TASK-STR-FWD-016; legacy_source_ids=[TASK-STR-FWD-016]; source_record_url=TO_BE_CITED — WORK_BOARD.yaml line/commit link; source_board_state=IN_REVIEW; original_status=IN_REVIEW; original_evidence_summary=TO_BE_CITED — from board record; recreation_batch=set3_stratex; record_disposition=ACTIVE_RECREATE; duplicate_of=null; supersedes=[]; created_at=2026-12-03; schema_version="1.1"; lane=STRATEX; priority=P0; author="ChatGPT — Systems & Evidence Architect"; task_type=strategy_confluence; affected_agents=[Stratex]; component=sleeve/DOW signal precedence and entry deferral.

Classification: task_class=live_service; target_host=Stratex-Server; scoreboard_tier=P0_SCOREBOARD.

Original claim: Sleeve-vs-dow confluence handling resolves timeframe precedence and defers sleeve entry cleanly instead of deleting both sides in contradiction cycles.

Canonical claim (corrected to the board's verbatim rule): When an exclusively-sleeve 1wk side and an exclusively non-sleeve non-1wk side conflict, an exclusively-sleeve 1wk side wins over an exclusively non-sleeve non-1wk side, and the sleeve entry is deferred under the exact deferred sleeve entry condition defined in the IN_REVIEW PR (TO_BE_CITED — exact deferred-sleeve-entry predicate), without deleting both sides or creating a contradictory entry.

problem_statement: The contradiction guard deletes both sides in 13 of 23 confluence cycles. Conflicting signal handling can discard both sides and leave the engine with no valid decision.

user_impact: The engine is left with no valid decision in the affected confluence cycles, so the confluence produces no action where the board rule requires a winner.

desired_outcome: A deterministic precedence decision with a clear deferred state: an exclusively-sleeve 1wk side wins over an exclusively non-sleeve non-1wk side, and the sleeve entry is deferred under the exact PR condition.

Scope in: timeframe precedence; contradictory sleeve/DOW signals; deferral state; subsequent evaluation.

Scope out: changing the strategy's approved precedence policy or bypassing risk gates.

Dependencies: no separate task ID stated. The deployed timeframe-precedence policy must be available as the source of truth.

dependency_status: READY — once the exact precedence/deferral config path from the IN_REVIEW PR is cited (TO_BE_CITED — exact precedence/deferral config path).

Sizing: M — 4 hours.

sizing_rationale: 4 hours covers identifying the precedence rule from the approved configuration, correcting the confluence resolver, verifying winner retention and sleeve deferral, and sequential determinism checks.

affected_files_or_services: TO_BE_CITED — exact confluence/contradiction-guard module path; TO_BE_CITED — precedence config path; TO_BE_CITED — verified systemd unit name on Stratex-Server. Functional scope from the original design: confluence resolver, timeframe-precedence rule, deferred sleeve entry state.

resource_requirements: SSH/read access to Stratex-Server; live demo-fapi strategy inputs for a known conflicting pair; deployed timeframe-precedence config (TO_BE_CITED — exact precedence/deferral config path); decision logs.

Implementation approach: identify the precedence rule from the existing approved strategy configuration/specification; make the confluence resolver retain the winner and mark the other side deferred, then verify the deferred signal is handled according to the same policy in a subsequent cycle.

Fixtures / resources: live demo-fapi strategy inputs for a known conflicting pair; deployed timeframe-precedence config; decision logs.

Risk: Medium.

Rollback: revert confluence resolver change; preserve the existing approved priority configuration.

Acceptance criteria

FWD016-AC-01 — Exclusively-sleeve 1wk side wins (corrected). Given: a live demo-fapi evaluation produces a conflicting exclusively-sleeve 1wk side and an exclusively non-sleeve non-1wk side covered by the board rule. When: the confluence resolver runs. Then: the exclusively-sleeve 1wk side wins and remains in the decision state, and neither side is deleted. measurable_assertion: the retained signal is the exclusively-sleeve 1wk side, matching the board rule (an exclusively-sleeve 1wk side wins over an exclusively non-sleeve non-1wk side). evidence_to_capture: both inputs, board rule/precedence config and resolver output. failure_condition: both signals are deleted, or the exclusively non-sleeve non-1wk side wins.

FWD016-AC-02 — Sleeve entry is deferred under the exact PR condition (corrected). Given: the exact deferred sleeve entry condition defined in the IN_REVIEW PR (TO_BE_CITED — exact deferred-sleeve-entry predicate). When: the sleeve entry is evaluated under that condition. Then: the sleeve entry is held in the configured deferred state rather than removed, and no contradictory entry is submitted. measurable_assertion: the deferred decision remains traceable to the original signal and follows the PR's exact deferral predicate. evidence_to_capture: sleeve signal ID, deferred-state transition, and the IN_REVIEW PR predicate reference. failure_condition: sleeve state is deleted, an immediate contradictory entry is submitted, or the deferral follows a condition other than the PR's exact predicate.

FWD016-AC-03 — Resolution is deterministic. Given: the confluence condition clears on a subsequent demo-fapi evaluation. When: the resolver runs again. Then: it follows the configured resume/discard rule without resurrecting a stale contradictory signal. measurable_assertion: subsequent state follows the policy and retains signal lineage. evidence_to_capture: sequential evaluation traces. failure_condition: stale or duplicate signal is reintroduced.

Live proof route: proof_route_id=LIVE-FWD-016; proof_mode=SANDBOX_LIVE; target_server=Stratex-Server; target_service=TO_BE_CITED — verified systemd unit name; target_environment="production Stratex-Server daemon / demo-fapi.binance.com only"; entrypoint=TO_BE_CITED — concrete confluence resolver entrypoint (deployed sleeve/DOW confluence resolver); trigger=a known conflict using live demo-fapi-derived inputs; input_fixture=approved timeframe-precedence configuration (TO_BE_CITED — exact precedence/deferral config path); expected_observable_result=winner preserved (exclusively-sleeve 1wk side) and sleeve deferred under the exact PR condition; verification_method=sequential decision-state trace; evidence_destination=docs/evidence/set3/TASK-STR-FWD-016/; safety_constraints=no production orders and no precedence-policy edits; cleanup_procedure=remove test signal state.

Lifecycle: implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence (5-key contract; each key carries reference, timestamp, result; verifier != author):
merged_commit_sha: {reference: PENDING, timestamp: PENDING, result: PENDING}
ci_run_url: {reference: PENDING, timestamp: PENDING, result: PENDING}
deploy_proof: {reference: PENDING, timestamp: PENDING, result: PENDING}
live_behavioral_probe: {reference: PENDING, timestamp: PENDING, result: PENDING}
independent_verdict: {reference: PENDING, timestamp: PENDING, result: PENDING, verifier: non-author — the independent reviewer must not be the implementation author}

Readiness: REVISED — READY_FOR_POOL: NO (gate verdict). dependency_status: READY once the exact precedence/deferral config path from the IN_REVIEW PR is cited. Execution still requires the TO_BE_CITED live-source values (exact confluence/contradiction-guard module path, precedence config path, exact deferred-sleeve-entry predicate, verified systemd unit name, concrete confluence resolver entrypoint, source_record_url, original_evidence_summary) to be cited from live sources before the probe runs.

End of Part 2 of 3 — records 3–6 (TASK-STR-FWD-012, TASK-STR-FWD-015, TASK-STR-FWD-017, TASK-STR-FWD-016). Records 7–14 follow in a later message and are not produced here.
