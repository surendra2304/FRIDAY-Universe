# Set 3 Per-Design Gate Detail — Chunk 5 (REVISE 13–14 of 14)

Coordinator header (filed 2026-12-05 ~05:19 IST from the G1 browser handoff body):
- Source: Gemini 1 ("MCP Server Connection Setup", gemini.google.com/app/42e60c40512c2f79),
  Set 3 per-design gate detail, re-output verbatim. Delivery method: the agent's final
  message IS the complete chunk text. Run 05:12–05:18 IST.
- NOTE: no store file exists for this delivery — the text below is taken from the handoff
  body, which carried the complete chunk. Verified: both records present in full with
  12-point checklists + field-level Required Modifications, plus the closing confirmation.
- Records: DESIGN 26 TASK-P10-01, DESIGN 29 TASK-P22-335. All VERDICT: REVISE,
  READY_FOR_POOL: NO. 0 records marked UNRECOVERED.
- ALL 14 REVISE records are now filed (chunks 1–2: TRUST-001, NOTIF-001, FWD-012,
  FWD-015, FWD-017, FWD-016; chunks 3–4: FWD-021, FWD-024, FWD-025, DB-004,
  IG2-WEB-04-FIX-01, REL-003; chunk 5: P10-01, P22-335).
- Notable: P10-01 passes Hard Gate #2 (the /health 503 gating IS the behavioural contract
  under test; scope_out forbids /health as sole proof of service functionality); its
  AC-02 needs the exact deployed required-capability / 503 gate condition + a concrete
  reversible demo-fapi/websocket disconnect mechanism; dependency → READY. P22-335:
  PR #3160 is already merged — embed its exact merge commit SHA (AC-01); dependency →
  READY; AC-02 needs a concrete approved reversible fault condition; explicitly forbids
  force-clear and production dependencies.
- Next: chunks 6–11 (BLOCKED_SOURCE 1–16) in the same final-message form; then CG1
  REVISE application for all 14 (paste the filed detail inline); then Gemini 1
  confirmation gate → release.

CHUNK 5 (REVISE 13-14 OF 14 — FINAL REVISE RECORDS: TASK-P10-01, TASK-P22-335)

DESIGN 26 — TASK-P10-01 — Truthful capability report and 503 gating
LEGACY STATUS: MERGED
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; host-reachability cleared per R2; cite exact _stratex_capability_report() and /health handler paths, deployed required-capability / 503 gate condition, and concrete reversible disconnect mechanism from the merged TASK-P10-01 commit during revision).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing §2/v1.1 mandatory fields: legacy_source_ids, source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch, record_disposition: ACTIVE_RECREATE, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS (passes Hard Gate #2 because _stratex_capability_report() and /health 503 gating are themselves the behavioural contract under test, and scope_out explicitly forbids using /health as sole proof of service functionality)

Acceptance criteria: PASS (3 atomic, falsifiable ACs covering truthful healthy flags, controlled disconnect -> 503 gate, and post-handshake recovery; cite exact readiness-gate condition from the merged PR during revision)

Live-proof route: FAIL (generic target_service/entrypoint; target_environment needs R1 phrasing; specify the concrete reversible disconnect mechanism used for P10-AC-02)

Dependencies: FAIL (dependency_status: BLOCKED_SOURCE is stale on host reachability per R2; update to READY once the merged _stratex_capability_report() module and readiness-gate expression are cited)

Sizing: FAIL (M — 4h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active MERGED /health 503 truthful-flag fix)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

Identity/lineage: Add legacy_source_ids: [TASK-P10-01], source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement, user_impact, and desired_outcome.

Sizing/execution: Add sizing_rationale, affected_files_or_services (exact _stratex_capability_report() and /health handler file paths from the merged TASK-P10-01 commit + verified systemd unit name), and resource_requirements.

P10-AC-02 & live_proof_route: Cite the exact deployed required-capability / 503 gate condition and the concrete reversible demo-fapi/websocket disconnect mechanism. Replace target_service with verified systemd unit name; set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only".

dependencies / dependency_status: Change BLOCKED_SOURCE to READY.

lifecycle / evidence: Add explicit 5 independent lifecycle states and structured 5-key evidence contract with verifier != author.

DESIGN 29 — TASK-P22-335 — PR #3160 sticky-DEGRADED recovery verification
LEGACY STATUS: MERGED
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; host-reachability cleared per R2; PR #3160 is already merged — embed its exact merge commit SHA and name the concrete approved reversible fault condition for P22-335-AC-02 during revision).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing §2/v1.1 mandatory fields: legacy_source_ids, source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch, record_disposition: ACTIVE_RECREATE, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS

Acceptance criteria: PASS (3 strong, atomic ACs covering PR #3160 merge-SHA ancestry, controlled reversible DEGRADED transition, and evidenced recovery + real demo-fapi operation)

Live-proof route: FAIL (generic target_service/entrypoint; target_environment needs R1 phrasing; must name the exact approved reversible fault mechanism for P22-335-AC-02)

Dependencies: FAIL (dependency_status: BLOCKED_SOURCE is stale per R2 — PR #3160 is already merged; embed its exact merge commit SHA and set dependency_status: READY, since deployment ancestry is directly verified by P22-335-AC-01)

Sizing: FAIL (M — 4h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS (explicitly forbids force-clear and production dependencies)

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active MERGED PR #3160 sticky-DEGRADED recovery verification)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

Identity/lineage: Add legacy_source_ids: [TASK-P22-335], source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement, user_impact, and desired_outcome.

P22-335-AC-01 & dependencies: Embed the exact merged commit SHA of PR #3160 and change dependency_status from BLOCKED_SOURCE to READY.

P22-335-AC-02 & live_proof_route: Name the concrete approved reversible fault condition (e.g., controlled demo adapter interruption/config trigger), replace target_service with the verified systemd unit name, set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only", and name the concrete recovery-path entrypoint.

Sizing/execution: Add sizing_rationale, affected_files_or_services (PR #3160 recovery module paths + verified systemd unit name), and resource_requirements.

lifecycle / evidence: Add explicit 5 independent lifecycle states and structured 5-key evidence contract with verifier != author.

CLOSING CONFIRMATION: All 5 chunks (Chunks 1-5, all 14 REVISE records) sent verbatim in full; 0 records marked UNRECOVERED.
