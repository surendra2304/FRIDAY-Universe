# Set 3 REVISE Application — Part 4 of 4 (P10-01, P22-335)

Coordinator header (filed 2026-12-05 ~06:28 IST from the CG1 browser handoff body):
- Source: ChatGPT 1 ("Reverification programme design", chatgpt.com/c/6b113014-a3b8-83ee-9596-905344937861),
  Thinking mode ON. Amended designs delivered as the task's final output 06:24–06:26 IST
  (run 06:24–06:26 IST, 2m harness-measured). Filed verbatim below.
- Records: TASK-P10-01, TASK-P22-335 (REVISE records 13–14 of 14). Gate verdict for both:
  REVISE; READY_FOR_POOL: NO. Proof mode SANDBOX_LIVE throughout. Standing rulings
  R1/R2/R3 applied. No concrete value invented — every value the gate detail says must be
  cited from a live source is written with the exact placeholder the detail names and
  marked TO_BE_CITED.
- Hard gates resolved: P10-01 — Hard Gate #2 PASSES (the /health 503 gating IS the
  behavioural contract under test; scope_out forbids /health as sole proof of service
  functionality); AC-02 needs the exact deployed required-capability / 503 gate condition
  + a concrete reversible demo-fapi/websocket disconnect mechanism; dependency → READY.
  P22-335 — PR #3160 already merged; its exact merge commit SHA is TO_BE_CITED in AC-01;
  AC-02 needs a concrete approved reversible fault condition; force-clear and production
  dependencies explicitly forbidden; dependency → READY.
- Dispositions: P10-01 READY (once the merged _stratex_capability_report() module,
  readiness-gate expression, gate condition and reversible disconnect mechanism are
  cited); P22-335 READY (once the exact merge commit SHA, recovery module paths and
  approved reversible fault condition are cited).
- NOTE (coordinator): both records carry created_at=2026-12-03 as delivered — the
  recreation date, not independently verified against a source. Flag at the confirmation
  gate (same note as Parts 1–3).
- COMPLETE SET 3 REVISE APPLICATION: 14 records across Parts 1–4 — Part 1: TRUST-001,
  NOTIF-001; Part 2: FWD-012, FWD-015, FWD-017, FWD-016; Part 3: FWD-021, FWD-024,
  FWD-025, DB-004, IG2-WEB-04-FIX-01, REL-003; Part 4: P10-01, P22-335.
- Next: Gemini 1 confirmation gate over all 14 amended records → release.

SET 3 REVISE APPLICATION — PART 4 OF 4

Complete amended design text for REVISE records 13–14 only: TASK-P10-01 and TASK-P22-335. Gate verdict for both: REVISE; READY_FOR_POOL: NO. Proof mode SANDBOX_LIVE throughout. Standing rulings applied: R1 — target_environment "production Stratex-Server daemon / demo-fapi.binance.com only"; R2 — host-reachability no longer blocks gating; R3 — no record depends on itself. No concrete value has been invented; every value the gate detail says must be cited from a live source is written with the exact placeholder the detail names and marked TO_BE_CITED. This is the final part of the Set 3 REVISE application: records 1–12 are filed in Parts 1–3.

================================================================
DESIGN 26 — TASK-P10-01 — Truthful capability report and 503 gating
LEGACY STATUS: MERGED
VERDICT: REVISE
READY_FOR_POOL: NO
================================================================

Identity and lineage:
- task_id: TASK-P10-01
- legacy_id: TASK-P10-01
- legacy_source_ids: [TASK-P10-01]
- source_record_url: TO_BE_CITED — WORK_BOARD.yaml line/commit link for TASK-P10-01
- source_board_state: MERGED
- original_status: MERGED
- original_evidence_summary: TO_BE_CITED — from the board record for TASK-P10-01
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
- task_type: service_capability_reporting
- affected_agents: [Stratex]
- component: /health readiness gate and _stratex_capability_report()

Original claim: Stratex /health (503 gating) and _stratex_capability_report() report truthful connectivity/capability flags instead of assuming heartbeat fields include binance_connected or websocket_connected.

Canonical claim: When Stratex reports capability or serves /health while operating in the approved demo-fapi-only configuration, _stratex_capability_report() must report flags that reflect the actual adapter and websocket state, and /health must return 503 while any required capability is missing and recover to a healthy response only after the capability is genuinely re-established, without any flag defaulting truthy from an absent heartbeat field.

problem_statement: A capability report that assumes a flag is true because a heartbeat field is absent or defaults truthy tells operators the service is ready when it is not, and a /health endpoint that stays healthy while a required capability is down hides the outage from every consumer that gates on it. The original design stated the truthful-flag behaviour but carried no lineage fields, no priority or author, no split problem/impact/outcome, no sizing rationale, and no cited _stratex_capability_report() or /health handler paths, deployed readiness-gate condition, or concrete reversible disconnect mechanism.

user_impact: Operators, dependents and automated gates trust a healthy /health response and truthful capability flags to decide whether the service can be used. False-healthy flags let traffic, orders or downstream work proceed against a service that cannot reach demo-fapi or its websocket, producing failures that look like venue or strategy faults instead of a readiness fault.

desired_outcome: _stratex_capability_report() derives every flag from actual adapter and websocket state; /health returns 503 exactly when the deployed required-capability gate condition fails and recovers only on genuine re-establishment of the capability — proven live on Stratex-Server against demo-fapi only, with the report and handler paths, the deployed gate condition, and the reversible disconnect mechanism cited from the merged TASK-P10-01 commit.

Scope in: _stratex_capability_report() flag derivation; /health readiness gate and 503 behaviour; controlled demo-fapi/websocket disconnect and post-handshake recovery.
Scope out: Using /health as sole proof of service functionality — a healthy /health response never proves the service works; it proves only that the readiness gate passed at that moment. Also out of scope: bypassing the readiness gate; changing the approved readiness conditions; any production-venue order or live-money exposure.

Expected deliverables:
- Capability-report trace showing every flag derived from actual adapter/websocket state
- /health 503 gating trace for a controlled disconnect and a healthy trace after recovery
- Post-handshake recovery trace with re-established demo-fapi/websocket state
- Evidence bundle at docs/evidence/set3/TASK-P10-01/

Dependencies: no separate task ID. Environment precondition: verified single systemd Stratex daemon active on Stratex-Server, with the merged _stratex_capability_report() module and readiness-gate expression deployed.
- dependency_status: READY — once the merged _stratex_capability_report() module and readiness-gate expression are cited. (Changed from BLOCKED_SOURCE; stale on host reachability per R2.)

Sizing: M — 4 hours.
sizing_rationale: 4 hours covers inspecting _stratex_capability_report() and the heartbeat schema, proving truthful flags on a genuinely connected demo state, driving a controlled reversible disconnect through the 503 gate, and proving post-handshake recovery, plus evidence capture. The report and gate already exist in the merged commit; the work is live verification of the behavioural contract, not new gate design.

affected_files_or_services:
- Exact _stratex_capability_report() file path — TO_BE_CITED from the merged TASK-P10-01 commit
- Exact /health handler file path — TO_BE_CITED from the merged TASK-P10-01 commit
- Heartbeat schema — as inspected from the merged TASK-P10-01 commit
- Verified systemd unit name on Stratex-Server — TO_BE_CITED

resource_requirements: SSH/read access to Stratex-Server; demo-fapi credentials via the existing secret store; read access to the merged TASK-P10-01 commit; the concrete reversible demo-fapi/websocket disconnect mechanism named below.

Acceptance criteria:

P10-AC-01 — Healthy demo connectivity is accurately represented. Given demo-fapi connectivity and the websocket are genuinely established, when the capability report runs, then each reported flag reflects the actual connection state and source. measurable_assertion: flag values map to real adapter/websocket observations, not presumed heartbeat fields. evidence_to_capture: connection handshake, capability report and heartbeat schema. failure_condition: a flag is assumed true because a heartbeat field is absent or defaults truthy.

P10-AC-02 — Controlled disconnect triggers the 503 gate. Given the deployed required-capability / 503 gate condition (exact deployed required-capability / 503 gate condition TO_BE_CITED from the merged TASK-P10-01 commit) and the concrete reversible demo-fapi/websocket disconnect mechanism (concrete reversible demo-fapi/websocket disconnect mechanism TO_BE_CITED from the merged TASK-P10-01 commit), when the demo-fapi/websocket connection is disconnected by that mechanism, then /health returns 503 and the capability report reflects the missing capability. measurable_assertion: /health status is 503 and the corresponding capability flag is false for the whole disconnected window. evidence_to_capture: disconnect action, capability report, /health status and response, and the cited gate condition. failure_condition: /health stays healthy, a flag stays truthy, or the gate is bypassed during the disconnect.

P10-AC-03 — Genuine reconnection restores readiness. Given the demo-fapi/websocket connection has been disconnected and the disconnect is then reversed, when the connection handshake completes, then the capability report reflects the re-established state and /health returns a healthy response. measurable_assertion: flags and /health status match the re-established connection state after the handshake, not before it. evidence_to_capture: reconnection handshake, capability report and /health status. failure_condition: readiness is restored before the handshake completes, or a stale healthy flag is carried over the disconnect.

input_fixture: Actual adapter/websocket state on the live daemon; the exact deployed required-capability / 503 gate condition (TO_BE_CITED from the merged TASK-P10-01 commit); the concrete reversible demo-fapi/websocket disconnect mechanism (TO_BE_CITED from the merged TASK-P10-01 commit).

live_proof_route:
- proof_route_id: LIVE-P10-01
- proof_mode: SANDBOX_LIVE
- target_server: Stratex-Server
- target_service: TO_BE_CITED — verified systemd unit name on Stratex-Server (replaces the generic target_service)
- target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"
- entrypoint: _stratex_capability_report() and the readiness (/health) endpoint — exact file paths TO_BE_CITED from the merged TASK-P10-01 commit
- trigger: connected, controlled-disconnected and reconnected demo states, using the concrete reversible demo-fapi/websocket disconnect mechanism (TO_BE_CITED from the merged TASK-P10-01 commit)
- expected_observable_result: truthful capability flags in every state, configured 503 gating while a required capability is missing, and a healthy response only after genuine reconnection
- verification_method: correlation of handshake state, capability report and HTTP status across the three states
- evidence_destination: docs/evidence/set3/TASK-P10-01/
- safety_constraints: do not bypass the readiness gate; demo-fapi only; no production-venue request; no live money; the disconnect must be reversible and must restore the demo connection on cleanup
- cleanup_procedure: reverse the disconnect, confirm the demo-fapi/websocket connection is re-established and /health is healthy on genuine state, and verify no duplicate engine remains.

Lifecycle states (5 independent states, all PENDING): implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence contract (5 keys, all PENDING; each with reference, timestamp, result; verifier != author):
- merged_commit_sha: PENDING
- ci_run_url: PENDING
- deploy_proof: PENDING
- live_behavioral_probe: PENDING — must demonstrate truthful flags, the 503 gate on controlled disconnect, and post-handshake recovery
- independent_verdict: PENDING — non-author reviewer checks the other four pieces and the acceptance criteria.

Readiness: READY once the merged _stratex_capability_report() module, the /health handler path, the deployed required-capability / 503 gate condition, and the concrete reversible disconnect mechanism are cited from the merged TASK-P10-01 commit.

Hard Gate #2 note: PASSES — the /health 503 gating IS the behavioural contract under test here, and scope_out forbids /health as sole proof of service functionality. The 503 gate is the thing being proven, not a substitute for proving it.

================================================================
DESIGN 29 — TASK-P22-335 — PR #3160 sticky-DEGRADED recovery verification
LEGACY STATUS: MERGED
VERDICT: REVISE
READY_FOR_POOL: NO
================================================================

Identity and lineage:
- task_id: TASK-P22-335
- legacy_id: TASK-P22-335
- legacy_source_ids: [TASK-P22-335]
- source_record_url: TO_BE_CITED — WORK_BOARD.yaml line/commit link for TASK-P22-335
- source_board_state: MERGED
- original_status: MERGED
- original_evidence_summary: TO_BE_CITED — from the board record for TASK-P22-335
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
- task_type: degraded_state_recovery
- affected_agents: [Stratex]
- component: sticky-DEGRADED recovery path from PR #3160

Original claim: Merged PR #3160 (sticky-DEGRADED recovery path) is deployed on Stratex-Server and recovers cleanly out of a DEGRADED state on demo-fapi.

Canonical claim: When the single Stratex daemon running the merged PR #3160 build enters a DEGRADED state on demo-fapi, it must recover cleanly to a healthy state through the PR #3160 recovery path once the fault is removed, without force-clear and without any production dependency, and then resume real demo-fapi operation.

problem_statement: A sticky-DEGRADED state that never clears leaves the daemon degraded long after the fault is gone, and a recovery that is only ever proven by force-clearing the state proves nothing about the recovery path itself. PR #3160 merged the recovery path, but the original design carried no lineage fields, no priority or author, no split problem/impact/outcome, no sizing rationale, no cited merge commit SHA or recovery module paths, and no named reversible fault condition — so deployment ancestry and real recovery were both unproven.

user_impact: A daemon stuck in DEGRADED stops doing useful forward-test work while appearing merely degraded, and operators cannot tell whether the recovery path works or whether the state was cleared by hand. An unproven recovery path risks a daemon that must be restarted or manually cleared after every transient fault.

desired_outcome: The deployed runtime is proven to descend from the exact merged PR #3160 commit; a controlled reversible fault drives the daemon into DEGRADED; removing the fault lets the PR #3160 recovery path return it to healthy; and real demo-fapi operation resumes — proven live on Stratex-Server against demo-fapi only, with the merge SHA, recovery module paths and the approved reversible fault condition cited.

Scope in: PR #3160 merge-SHA ancestry; controlled reversible DEGRADED transition; evidenced recovery through the PR #3160 recovery path; resumed real demo-fapi operation.
Scope out: force-clear of the DEGRADED state; any production dependency in the recovery path; restarting the daemon as the recovery mechanism; any production-venue order or live-money exposure.

Expected deliverables:
- Deployment ancestry proof: runtime build fingerprint matching the exact merged PR #3160 commit SHA
- Controlled DEGRADED transition trace from the approved reversible fault condition
- Recovery trace through the PR #3160 recovery path, with evidenced return to healthy
- Resumed real demo-fapi operation trace after recovery
- Evidence bundle at docs/evidence/set3/TASK-P22-335/

Dependencies:
- PR #3160 — owner lane STRATEX; resource: sticky-DEGRADED implementation; required state: merged to main and deployed to the single Stratex daemon; exact prerequisite: runtime build fingerprint must match the merged PR ancestry; independence: deploy proof must be generated by the deployment system, not this task's recovery test.
- dependency_status: READY — PR #3160 is already merged; deployment ancestry is directly verified by P22-335-AC-01. (Changed from BLOCKED_SOURCE; stale per R2.)

Sizing: M — 4 hours.
sizing_rationale: 4 hours covers verifying the runtime build fingerprint against the exact merged PR #3160 SHA, driving one controlled reversible fault into DEGRADED, evidencing recovery through the PR #3160 path, and proving resumed real demo-fapi operation, plus evidence capture. The recovery path is already merged and deployed; the work is live verification of ancestry and recovery, not re-implementing the path.

affected_files_or_services:
- PR #3160 recovery module paths — TO_BE_CITED from PR #3160
- Exact merge commit SHA of PR #3160 — TO_BE_CITED (embedded in P22-335-AC-01 below)
- Verified systemd unit name on Stratex-Server — TO_BE_CITED

resource_requirements: SSH/read access to Stratex-Server; demo-fapi credentials via the existing secret store; read access to PR #3160 and its merge commit; the concrete approved reversible fault condition named below.

Acceptance criteria:

P22-335-AC-01 — Deployment ancestry is PR #3160. Given the deployed single daemon is running, when its runtime build fingerprint is compared with the merge commit of PR #3160 (exact merge commit SHA of PR #3160 TO_BE_CITED), then the fingerprint matches the merged ancestry. measurable_assertion: the runtime SHA descends from the exact merge commit SHA of PR #3160. evidence_to_capture: deployed SHA, merge commit SHA and ancestry comparison. failure_condition: runtime does not descend from the PR #3160 merge commit, or ancestry cannot be shown.

P22-335-AC-02 — Controlled fault drives DEGRADED, reversibly. Given the daemon is healthy on the PR #3160 build and the concrete approved reversible fault condition is applied (concrete approved reversible fault condition TO_BE_CITED — controlled demo adapter interruption / config trigger, as approved in PR #3160 / the deployment record), when the fault is active, then the daemon transitions to DEGRADED through the approved path and the fault can be removed without restart. measurable_assertion: DEGRADED state is observed while the fault is active and the fault condition is removable by reversing the trigger. evidence_to_capture: fault trigger, state transition trace and daemon logs. failure_condition: no DEGRADED transition, the fault requires a restart or manual state clear to remove, or the transition uses a production dependency.

P22-335-AC-03 — Recovery is evidenced and demo-fapi operation resumes. Given the fault is removed, when the PR #3160 recovery path runs, then the daemon returns to healthy with evidenced recovery steps and resumes real demo-fapi operation. measurable_assertion: state returns to healthy through the recovery path, the recovery steps are logged, and subsequent demo-fapi activity is observed. evidence_to_capture: recovery trace, state history and demo-fapi activity after recovery. failure_condition: state is force-cleared, recovery is unlogged, the daemon stays DEGRADED, or no real demo-fapi operation follows.

input_fixture: The exact merged PR #3160 commit SHA (TO_BE_CITED); the concrete approved reversible fault condition (TO_BE_CITED — controlled demo adapter interruption / config trigger); live demo-fapi state for the recovery window.

live_proof_route:
- proof_route_id: LIVE-P22-335
- proof_mode: SANDBOX_LIVE
- target_server: Stratex-Server
- target_service: TO_BE_CITED — verified systemd unit name on Stratex-Server (replaces the generic target_service)
- target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"
- entrypoint: concrete recovery-path entrypoint — TO_BE_CITED from the PR #3160 recovery module paths
- trigger: apply the concrete approved reversible fault condition (TO_BE_CITED — controlled demo adapter interruption / config trigger), observe DEGRADED, then remove the fault and let the PR #3160 recovery path run
- expected_observable_result: DEGRADED on the fault, evidenced recovery to healthy through the PR #3160 path, and resumed real demo-fapi operation
- verification_method: build-fingerprint ancestry comparison, state-transition trace, and post-recovery demo-fapi activity observation
- evidence_destination: docs/evidence/set3/TASK-P22-335/
- safety_constraints: no force-clear of the DEGRADED state; no production dependencies in the fault or recovery; do not stop or restart the live daemon without approval; demo-fapi only; no live money
- cleanup_procedure: confirm the fault trigger is fully reversed, the daemon is healthy through the recovery path (not by force-clear), and no duplicate engine remains; restore the prior approved configuration.

Lifecycle states (5 independent states, all PENDING): implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence contract (5 keys, all PENDING; each with reference, timestamp, result; verifier != author):
- merged_commit_sha: PENDING — must be the exact merge commit SHA of PR #3160 (TO_BE_CITED)
- ci_run_url: PENDING
- deploy_proof: PENDING — generated by the deployment system, not by this task's recovery test
- live_behavioral_probe: PENDING — must demonstrate the controlled DEGRADED transition, evidenced recovery, and resumed real demo-fapi operation
- independent_verdict: PENDING — non-author reviewer checks the other four pieces and the acceptance criteria.

Readiness: READY — PR #3160 is already merged and deployment ancestry is directly verified by P22-335-AC-01, once the exact merge commit SHA, the PR #3160 recovery module paths, and the concrete approved reversible fault condition are cited.

================================================================
CONSOLIDATED REGISTER — PART 4 OF 4 (REVISE records 13–14)
================================================================

- TASK-P10-01 — M — 4h — dependency_status READY (once the merged _stratex_capability_report() module, readiness-gate expression, gate condition and reversible disconnect mechanism are cited) — VERDICT REVISE — READY_FOR_POOL NO — Hard Gate #2 PASSES (the /health 503 gating IS the behavioural contract under test; scope_out forbids /health as sole proof of service functionality)
- TASK-P22-335 — M — 4h — dependency_status READY (PR #3160 already merged; ancestry verified by P22-335-AC-01 once the exact merge commit SHA, recovery module paths and approved reversible fault condition are cited) — VERDICT REVISE — READY_FOR_POOL NO — force-clear and production dependencies explicitly forbidden

Part 4 total: 2 records, 8 focused hours. Both records: lane STRATEX, priority P0, author "ChatGPT — Systems & Evidence Architect", record_disposition ACTIVE_RECREATE, recreation_batch set3_stratex, schema_version "1.1", proof_mode SANDBOX_LIVE, target_environment "production Stratex-Server daemon / demo-fapi.binance.com only", 5 lifecycle states PENDING, 5-key evidence PENDING with verifier != author. Neither record in this part is READY_FOR_POOL.

Complete Set 3 REVISE application: 14 records across Parts 1–4 — Part 1: TASK-TRUST-001, TASK-NOTIF-001; Part 2: TASK-STR-FWD-012, TASK-STR-FWD-015, TASK-STR-FWD-017, TASK-STR-FWD-016; Part 3: TASK-STR-FWD-021, TASK-STR-FWD-024, TASK-STR-FWD-025, TASK-DB-004, TASK-IG2-WEB-04-FIX-01, TASK-REL-003; Part 4: TASK-P10-01, TASK-P22-335.

Sources verified for this part: the regenerated Set 3 designs (2026-12-03) in the "Confirm Documents Read" conversation — TASK-P10-01 original claim, component, implementation approach and live proof route, and TASK-P22-335 original claim and PR #3160 dependency, re-read from that reply before amending, with all six acceptance criteria (P10-AC-01/02/03, P22-335-AC-01/02/03) re-read verbatim; Gemini 1 gate detail filed 2026-12-05 as supplied in the instruction. Values the gate detail requires from a live source (exact _stratex_capability_report() and /health handler paths, deployed required-capability / 503 gate condition, concrete reversible disconnect mechanism, PR #3160 merge commit SHA, PR #3160 recovery module paths, concrete approved reversible fault condition, systemd unit names) are marked TO_BE_CITED and were not invented.

End of Part 4 of 4
