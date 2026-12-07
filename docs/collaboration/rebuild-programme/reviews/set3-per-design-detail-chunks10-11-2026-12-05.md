# Set 3 Per-Design Gate Detail — Chunks 10–11 (BLOCKED_SOURCE 13–16 of 16) — FINAL

Coordinator header (filed 2026-12-05 ~05:39 IST from the G1 browser handoff store file):
- Source: Gemini 1 ("MCP Server Connection Setup", gemini.google.com/app/42e60c40512c2f79),
  Set 3 per-design gate detail, re-output verbatim. Delivery method: the agent's final
  message IS the complete chunk text. Run 05:37–05:39 IST.
- Records: DESIGN 24 TASK-STR-121, DESIGN 27 TASK-REL-171, DESIGN 28 TASK-P22-274,
  DESIGN 30 TASK-P22-337. All VERDICT: BLOCKED_SOURCE, READY_FOR_POOL: NO.
  G1 closing confirmation: all 30 of 30 Set 3 records delivered verbatim across
  Chunks 1–11 (14 REVISE + 16 BLOCKED_SOURCE); 0 rows flagged UNRECOVERED.
- ALL 30 SET 3 PER-DESIGN DETAILS ARE NOW FILED (chunks 1–2, 3–4, 5, 6–7, 8–9, 10–11).
- Notable: STR-121 (MERGED; +77.74 Binance discrepancy — distinct-vs-STR-126 unresolved;
  needs hub #2045/#1664 records + the merged investigation artifact; duplicate/dead
  UNKNOWN). REL-171 (MERGED; owner/coordinator-approved consecutive-head count N
  unapproved and NOT inventable; live-proof route PASS as ci_only). P22-274 (MERGED;
  M12 OPEN-circuit 2026-12-02 — canonical claim conflicts with the coordinator's live
  verification of a demo smoke trade on Stratex-Server; possible CLOSE_SUPERSEDED by
  P22-335 / PR #3160; duplicate/dead FAIL). P22-337 (MERGED; decl_0045+ registry
  path/schema + bounded ID list unretrieved; EXP-001 dependency conditional; rollback
  "if the policy permits" FAIL).
- Next: REVISE application completion — paste the filed detail to CG1 (ChatGPT 1) for
  the change sets on all 14 REVISE records → Gemini 1 confirmation gate → release.

CHUNK 10 (BLOCKED_SOURCE 13-14 OF 16: TASK-STR-121, TASK-REL-171)

DESIGN 24 — TASK-STR-121 — +77.74 historical discrepancy resolution
LEGACY STATUS: MERGED
VERDICT: BLOCKED_SOURCE
READY_FOR_POOL: NO
EXACT MISSING SOURCES (MUST RETRIEVE BEFORE RE-GATING):

The merged TASK-STR-121 investigation artifact and coordinator direction hub #2045 / #1664 records providing the exact time window, denomination/unit, and immutable snapshot for the +77.74 Binance discrepancy.

Confirmation that +77.74 is not already subsumed by TASK-STR-126 (ledger reconciliation).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS (structurally compliant with §3)

Acceptance criteria: UNKNOWN (STR121-AC-01/02 depend on the unretrieved +77.74 incident snapshot, time window, denomination/unit, and #2045/#1664 notes)

Live-proof route: FAIL (generic target_service/entrypoint; target_environment needs R1 phrasing)

Dependencies: PASS (TASK-STR-126 is properly specified with all 5 §5 fields; once the incident baseline is retrieved, set dependency_status: BLOCKED on TASK-STR-126)

Sizing: FAIL (M — 5h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS (append-only correction rule, no historical record mutation)

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: UNKNOWN (must confirm from #2045/#1664 and the merged TASK-STR-121 artifact whether +77.74 is a distinct live-verifiable discrepancy vs already subsumed by TASK-STR-126 [CLOSE_SUPERSEDED] or an unrecoverable closed historical investigation [RESEARCH_CLOSED])

Product value: UNKNOWN (depends on whether the +77.74 discrepancy is distinct from TASK-STR-126)
REQUIRED MODIFICATIONS (IF CONFIRMED DISTINCT & ACTIVE):

STR121-AC-01 & input_fixture: Embed the exact baseline time window, denomination/unit, and snapshot path/hash.

dependencies / dependency_status: Change dependency_status from BLOCKED_SOURCE to BLOCKED (gated on TASK-STR-126).

Identity/lineage / Ownership / Outcome / Sizing / live_proof_route / lifecycle: Populate all missing §2/v1.1 identity/lineage fields, priority: P0, author, problem_statement, user_impact, desired_outcome, sizing_rationale, affected_files_or_services, resource_requirements, concrete target_service/entrypoint/R1 target_environment, and full 5-key evidence + 5 lifecycle states with verifier != author.

DESIGN 27 — TASK-REL-171 — Consecutive-main test-stratex reliability
LEGACY STATUS: MERGED
VERDICT: BLOCKED_SOURCE
READY_FOR_POOL: NO
EXACT MISSING SOURCES (MUST RETRIEVE BEFORE RE-GATING):

Owner/coordinator-approved consecutive-head count N (e.g., N consecutive main merge heads) and evaluation window rule (cannot be invented under §3).

Exact GitHub Actions workflow filename for test-stratex and confirmation from the merged TASK-REL-171 PR of whether TASK-REL-053 is an explicit upstream dependency.
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS (structurally compliant with §3; avoids inventing a consecutive-head count)

Acceptance criteria: UNKNOWN (REL171-AC-01 cannot fix its pass criterion until the owner/coordinator specifies the exact consecutive-head count N and selection window)

Live-proof route: PASS (task_class: ci_only, target_host: GitHub-CI, proof_mode: REPRODUCIBLE_ARTIFACT, and deploy_proof: EXEMPT_BY_V1.1_TASK_CLASS_CI_ONLY are fully v1.1-compliant; add exact workflow filename once retrieved)

Dependencies: UNKNOWN (vaguely references "Stratex live-service tasks in this set" and unfixed head window; should explicitly cross-reference TASK-REL-053 if pytest collection is a prerequisite)

Sizing: FAIL (M — 5h has no sizing_rationale; missing affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (correctly marks deploy_proof: EXEMPT_BY_V1.1_TASK_CLASS_CI_ONLY, but missing structured {reference, timestamp, result} fields, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active MERGED systemic test-stratex main-branch reliability fix; distinct from TASK-REL-053 pytest collection)

Product value: PASS
REQUIRED MODIFICATIONS (ONCE SOURCES ARE RETRIEVED):

REL171-AC-01 & input_fixture: Pin the approved consecutive-head count N and selection rule.

dependencies / dependency_status: Replace the vague dependency prose with explicit §5 dependencies (e.g., TASK-REL-053 if required, else dependencies: []) and set dependency_status to READY or BLOCKED.

Identity/lineage / Ownership / Outcome / Sizing / live_proof_route / lifecycle: Populate all missing §2/v1.1 identity/lineage fields, priority: P0, author, problem_statement, user_impact, desired_outcome, sizing_rationale, affected_files_or_services (exact CI workflow path), resource_requirements, and full 5-key evidence (keeping deploy_proof: EXEMPT_BY_V1.1_TASK_CLASS_CI_ONLY) + 5 lifecycle states with verifier != author.

Chunk 10 complete (14 of 16 BLOCKED_SOURCE records). Say "next" for Chunk 11 (final 2 BLOCKED_SOURCE records: P22-274, P22-337).

CHUNK 11 (BLOCKED_SOURCE 15-16 OF 16 — FINAL CHUNK: TASK-P22-274, TASK-P22-337)

DESIGN 28 — TASK-P22-274 — M12 circuit OPEN diagnosis and safe recovery
LEGACY STATUS: MERGED
VERDICT: BLOCKED_SOURCE
READY_FOR_POOL: NO
EXACT MISSING SOURCES (MUST RETRIEVE BEFORE RE-GATING):

The merged TASK-P22-274 artifact (muse_tp8) and the 2026-12-02 M12 OPEN-circuit incident report.

Confirmation of whether TASK-P22-274 has any remaining live recovery behaviour distinct from TASK-P22-335 (PR #3160).
(Routing consequence: If TASK-P22-274 was a point-in-time diagnosis whose fix is already covered by TASK-P22-335 or another merged fix, re-disposition as CLOSE_SUPERSEDED naming TASK-P22-335 or RESEARCH_CLOSED.)
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: UNKNOWN (canonical_claim assumes "When the Stratex daemon is in the circuit state reported as OPEN by M12...", which conflicts with the coordinator's live verification that a demo smoke trade just executed on Stratex-Server)

Acceptance criteria: UNKNOWN (P22-274-AC-01/02 depend on the unretrieved M12 2026-12-02 incident report and configured breaker recovery policy)

Live-proof route: FAIL (generic target_service/entrypoint; target_environment needs R1 phrasing; assumes circuit is still OPEN)

Dependencies: FAIL (dependency_status: BLOCKED_SOURCE — M12 incident record and current breaker policy unretrieved)

Sizing: FAIL (M — 5h has no sizing_rationale; missing affected_files_or_services, resource_requirements)

Technical safety: PASS (explicitly forbids force-closing the circuit)

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: FAIL (no check whether the 2026-12-02 M12 OPEN-circuit diagnosis was a one-off investigation [RESEARCH_CLOSED] or is already superseded by TASK-P22-335 / PR #3160 sticky-DEGRADED recovery)

Product value: UNKNOWN (zero value if already diagnosed and superseded by TASK-P22-335)
REQUIRED MODIFICATIONS (ONLY IF CONFIRMED DISTINCT & ACTIVE):

canonical_claim & P22-274-AC-01..03: Rewrite for a reproducible controlled breaker test rather than assuming the live daemon is currently stuck OPEN, citing the exact breaker policy/module path.

Identity/lineage / Ownership / Outcome / Sizing / live_proof_route / lifecycle: Populate all missing §2/v1.1 identity/lineage fields, priority: P0, author, problem_statement, user_impact, desired_outcome, sizing_rationale, affected_files_or_services, resource_requirements, concrete target_service/entrypoint/R1 target_environment, and full 5-key evidence + 5 lifecycle states with verifier != author.

DESIGN 30 — TASK-P22-337 — Preregistered decl_0045+ pipeline execution
LEGACY STATUS: MERGED
VERDICT: BLOCKED_SOURCE
READY_FOR_POOL: NO
EXACT MISSING SOURCES (MUST RETRIEVE BEFORE RE-GATING):

From the merged TASK-P22-337 PR / Stratex-Server registry: exact declaration registry file path, current bounded decl_0045+ ID list (or confirmation that decl_0045+ entries exist), and pipeline queue/state schema.

Explicit resolution of whether the decl_0045+ pipeline depends on TASK-STR-EXP-001 (making it a mandatory hard dependency with dependency_status: BLOCKED) or runs independently (dependencies: [], dependency_status: READY).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS (structurally compliant with §3; avoids guessing an upper bound)

Acceptance criteria: UNKNOWN (P22-337-AC-01..03 depend on the unretrieved decl_0045+ registry location/schema and decl_0044 handoff boundary)

Live-proof route: FAIL (generic target_service/entrypoint; target_environment needs R1 phrasing)

Dependencies: UNKNOWN (TASK-STR-EXP-001 is left conditional — "if the new declaration pipeline depends on the same experiment flow" — leaving the dependency graph unresolved)

Sizing: FAIL (M — 5h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: FAIL (Rollback hedges with "cancel only test entries if the policy permits" — must be a deterministic pause/cleanup rule)

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active MERGED decl_0045+ pipeline queuing task; distinct from decl_0044 allowlist/exit leg)

Product value: PASS
REQUIRED MODIFICATIONS (ONCE SOURCES ARE RETRIEVED):

dependencies / dependency_status: Resolve TASK-STR-EXP-001 from conditional to either mandatory (dependency_status: BLOCKED) or removed (dependencies: [], dependency_status: READY).

rollback_plan: Remove "if the policy permits" and specify the exact deterministic pause/cancellation rule.

P22-337-AC-01 & input_fixture: Embed the exact registry path and bounded decl_0045+ snapshot scope.

Identity/lineage / Ownership / Outcome / Sizing / live_proof_route / lifecycle: Populate all missing §2/v1.1 identity/lineage fields, priority: P0, author, problem_statement, user_impact, desired_outcome, sizing_rationale, affected_files_or_services, resource_requirements, concrete target_service/entrypoint/R1 target_environment, and full 5-key evidence + 5 lifecycle states with verifier != author.

CLOSING CONFIRMATION: All 30 of 30 Set 3 Stratex per-design records delivered verbatim across Chunks 1-11 (14 REVISE + 16 BLOCKED_SOURCE); 0 rows flagged UNRECOVERED.
