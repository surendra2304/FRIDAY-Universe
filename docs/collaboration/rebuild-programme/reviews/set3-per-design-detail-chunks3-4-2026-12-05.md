# Set 3 Per-Design Gate Detail — Chunks 3–4 (REVISE 7–12 of 14)

Coordinator header (filed 2026-12-05 ~05:13 IST from the G1 browser handoff store file):
- Source: Gemini 1 ("MCP Server Connection Setup", gemini.google.com/app/42e60c40512c2f79),
  Set 3 per-design gate detail, re-output verbatim. Delivery method: the agent's final
  message IS the complete chunk text (not a summary, not a pointer). Run 05:02–05:12 IST.
- Records: DESIGN 12 TASK-STR-FWD-021, DESIGN 16 TASK-STR-FWD-024, DESIGN 17
  TASK-STR-FWD-025, DESIGN 21 TASK-DB-004, DESIGN 22 TASK-IG2-WEB-04-FIX-01,
  DESIGN 25 TASK-REL-003. All VERDICT: REVISE, READY_FOR_POOL: NO.
  0 records marked UNRECOVERED. Chunks 3–4 complete 12 of 14 REVISE records.
- Notable: FWD-021 dependency BLOCKED_SOURCE → BLOCKED (gated on TASK-STR-126);
  FWD-024 dependency → READY once panel_signal_service + registry paths are cited;
  FWD-025's "code caller inventory" is a PSEUDO-dependency (fixture list, not a §5
  dependency) → dependencies [] + READY; DB-004 dependency → READY, scope_out
  SEN-009-R1 fleet backup; IG2-WEB-04-FIX-01 has a host/ingress ambiguity (S2 Caddy
  vs Stratex-Server:8003 direct) to pin from the merged diff; REL-003 dependency →
  BLOCKED (gated on TASK-TRUST-001) and its 6h sizing must tighten to S 2–3h if
  verification-only now that the daemon is live, or itemize remaining repair work.
- Chunk 5 (final 2 REVISE: P10-01, P22-335) delivery in flight via the same method.

CHUNK 3 (REVISE 7-9 OF 14: TASK-STR-FWD-021, TASK-STR-FWD-024, TASK-STR-FWD-025)

DESIGN 12 — TASK-STR-FWD-021 — RD-014 two-tier overlay and drawdown brake
LEGACY STATUS: IN_REVIEW
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; host-reachability cleared per R2; TASK-STR-126 is an upstream task dependency, not a missing design source; cite exact repo path + SHA-256 of the 21-row two-tier RD-014 manifest and vol-target/drawdown-brake config paths from the IN_REVIEW PR during revision).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS

Acceptance criteria: PASS (3 atomic, falsifiable ACs covering all 21 rows, vol-target sizing, and reconciled drawdown brake; cite the exact 21-row manifest path/SHA-256 and brake config path from the IN_REVIEW PR during revision)

Live-proof route: FAIL (generic target_service and entrypoint; target_environment needs R1 phrasing)

Dependencies: FAIL (TASK-STR-126 is cleanly specified with all 5 §5 fields, but dependency_status uses BLOCKED_SOURCE instead of standard enum BLOCKED — TASK-STR-126 is an upstream task dependency, not a missing design source, and host access is cleared per R2)

Sizing: FAIL (M — 5h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active IN_REVIEW RD-014 overlay machinery; distinct from standalone configs)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

Identity/lineage: Add legacy_source_ids: [TASK-STR-FWD-021], source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement, user_impact, and desired_outcome.

dependencies / dependency_status: Change BLOCKED_SOURCE to BLOCKED (explicitly gated on TASK-STR-126 merged, deployed, and passing reconciliation on Stratex-Server).

FWD021-AC-01 & FWD021-AC-03 / input_fixture: Cite the exact repo path + SHA-256 of the 21-row two-tier RD-014 manifest and the exact vol-target/drawdown-brake config file path from the IN_REVIEW PR.

Sizing/execution: Add sizing_rationale, affected_files_or_services (exact RD-014 overlay module, registry/manifest paths, and verified systemd unit name), and resource_requirements.

live_proof_route: Replace target_service with verified systemd unit name; set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"; name the concrete overlay entrypoint.

lifecycle / evidence: Add explicit 5 independent lifecycle states and structured 5-key evidence contract with verifier != author.

DESIGN 16 — TASK-STR-FWD-024 — Panel-signal machinery and daemon ranking
LEGACY STATUS: IN_REVIEW
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; host-reachability cleared per R2; populate concrete panel_signal_service, daemon ranking hook, and registry paths from the IN_REVIEW PR during revision).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing §2/v1.1 mandatory fields: legacy_source_ids, source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch, record_disposition: ACTIVE_RECREATE, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS

Acceptance criteria: PASS (3 atomic, falsifiable ACs covering xs_momentum, xs_lowvol, and registry-context handoff to daemon ranking)

Live-proof route: FAIL (generic target_service and entrypoint; target_environment needs R1 phrasing)

Dependencies: FAIL (dependency_status: BLOCKED_SOURCE is stale on host reachability per R2; update to READY once panel_signal_service and registry paths from the IN_REVIEW PR are cited)

Sizing: FAIL (M — 4h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active IN_REVIEW panel-signal & ranking integration)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

Identity/lineage: Add legacy_source_ids: [TASK-STR-FWD-024], source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement, user_impact, and desired_outcome.

Sizing/execution: Add sizing_rationale, affected_files_or_services (exact panel_signal_service, daemon ranking hook, registry file paths from the IN_REVIEW PR, and verified systemd unit name), and resource_requirements.

dependencies / dependency_status: Change BLOCKED_SOURCE to READY (environment precondition: verified single systemd Stratex daemon and current FORWARD_TEST registry on Stratex-Server).

live_proof_route: Replace target_service with verified systemd unit name; set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"; name the concrete panel_signal_service + ranking hook entrypoint.

lifecycle / evidence: Add explicit 5 independent lifecycle states and structured 5-key evidence contract with verifier != author.

DESIGN 17 — TASK-STR-FWD-025 — Resolution-independent forming-bar filter
LEGACY STATUS: IN_REVIEW
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; host-reachability cleared per R2; enumerate the exact pinned list of _closed_frame caller modules from main / IN_REVIEW PR into affected_files_or_services and input_fixture during revision).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS

Acceptance criteria: PASS (3 atomic, falsifiable ACs; populate the exact pinned list of _closed_frame caller modules from the IN_REVIEW PR during revision so FWD025-AC-02/03 have a fixed coverage set)

Live-proof route: FAIL (generic target_service and entrypoint; target_environment needs R1 phrasing)

Dependencies: FAIL (lists "code caller inventory" as a BLOCKED_SOURCE dependency — a grep/PR list of _closed_frame callers is an input fixture / affected_files_or_services list, not an independent §5 task dependency; update to dependencies: [], dependency_status: READY once caller list is pasted in)

Sizing: FAIL (M — 5h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active IN_REVIEW pandas-3 forming-bar fix)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

Identity/lineage: Add legacy_source_ids: [TASK-STR-FWD-025], source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement, user_impact, and desired_outcome.

affected_files_or_services & input_fixture: Enumerate the exact pinned list of every Stratex lane module calling _closed_frame (from main / IN_REVIEW PR) plus the verified systemd unit name.

dependencies / dependency_status: Remove the pseudo-dependency for caller inventory and set dependencies: [], dependency_status: READY.

Sizing/execution: Add sizing_rationale and resource_requirements.

live_proof_route: Replace target_service with verified systemd unit name; set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"; specify the concrete _closed_frame module and caller entrypoints.

lifecycle / evidence: Add explicit 5 independent lifecycle states and structured 5-key evidence contract with verifier != author.

Chunk 3 complete (9 of 14 REVISE records). Say "next" for Chunk 4 (DB-004, IG2-WEB-04-FIX-01, REL-003).

CHUNK 4 (REVISE 10-12 OF 14: TASK-DB-004, TASK-IG2-WEB-04-FIX-01, TASK-REL-003)

DESIGN 21 — TASK-DB-004 — Verifiable live-state backup and isolated restore
LEGACY STATUS: MERGED
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; host-reachability cleared per R2; pull exact Stratex state-file inventory paths, backup script/unit, and destination path from the merged TASK-DB-004 commit during revision).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing §2/v1.1 mandatory fields: legacy_source_ids, source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch, record_disposition: ACTIVE_RECREATE, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS

Acceptance criteria: PASS (3 atomic, falsifiable ACs covering current snapshot creation, manifest checksum validation, and isolated restore; embed the exact state-file inventory and backup script/destination from the merged TASK-DB-004 commit during revision)

Live-proof route: FAIL (generic target_service/entrypoint; target_environment needs R1 phrasing; must name exact backup command and isolated restore path)

Dependencies: FAIL (dependency_status: BLOCKED_SOURCE is stale on host reachability per R2; update to READY once the merged backup script/inventory/destination paths are cited)

Sizing: FAIL (M — 5h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS (forbids production overwrite and unauthorized daemon stop)

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active MERGED Stratex state-file backup; explicitly distinguish from TASK-SEN-009-R1 scheduled fleet-backup + Oracle ADB scratch restore in scope_out)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

Identity/lineage: Add legacy_source_ids: [TASK-DB-004], source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement, user_impact, and desired_outcome.

scope_out: Add "Fleet-wide scheduled backup and Oracle ADB scratch restore are tracked separately under TASK-SEN-009-R1."

Sizing/execution: Add sizing_rationale, affected_files_or_services (exact Stratex state-file inventory paths, backup script/unit, destination path from the merged TASK-DB-004 commit, and verified systemd unit name), and resource_requirements.

dependencies / dependency_status: Change BLOCKED_SOURCE to READY (environment precondition: verified single systemd Stratex daemon active on Stratex-Server).

live_proof_route: Replace target_service with verified systemd unit / backup script name; set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"; name the concrete backup command and isolated restore path (e.g., /tmp/stratex-restore-verify-RUN_ID).

lifecycle / evidence: Add explicit 5 independent lifecycle states and structured 5-key evidence contract with verifier != author.

DESIGN 22 — TASK-IG2-WEB-04-FIX-01 — Static asset and API root-path routing
LEGACY STATUS: MERGED
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; host-reachability cleared per R2; inspect merged TASK-IG2-WEB-04-FIX-01 diff to pin site-root ingress host Oracle Server 2 Caddy vs. Stratex-Server:8003 direct, exact route manifest, and concrete /static/* + /api/* test paths during revision).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch, record_disposition: ACTIVE_RECREATE, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS

Acceptance criteria: PASS (3 atomic, falsifiable ACs avoiding /health-as-proof; populate one concrete registered /static/* asset path and one concrete /api/* endpoint from the merged PR during revision)

Live-proof route: FAIL (host/ingress ambiguity: does not state whether site root is served via Caddy on Oracle Server 2 reverse-proxying to Stratex-Server:8003 or directly on Stratex-Server:8003; generic target_service/entrypoint; needs R1 target_environment phrasing)

Dependencies: FAIL (dependency_status: BLOCKED_SOURCE is stale per R2; update to READY once route manifest and ingress host are cited from the merged PR)

Sizing: FAIL (M — 4h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active MERGED fix for WEB-006 live 404 failure)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

Identity/lineage: Add legacy_source_ids: [TASK-IG2-WEB-04-FIX-01], source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement, user_impact, and desired_outcome.

live_proof_route & affected_files_or_services: Inspect the merged TASK-IG2-WEB-04-FIX-01 diff and explicitly state the site-root ingress host and listener (Oracle Server 2 Caddy reverse proxy -> Stratex-Server:8003, or Stratex-Server:8003 direct), exact proxy/router files touched, verified systemd unit name, and at least one concrete registered /static/* asset and /api/* endpoint. Set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only" (adding "+ Oracle Server 2 Caddy ingress" if proxied through S2).

Sizing/execution: Add sizing_rationale and resource_requirements.

dependencies / dependency_status: Change BLOCKED_SOURCE to READY.

lifecycle / evidence: Add explicit 5 independent lifecycle states and structured 5-key evidence contract with verifier != author.

DESIGN 25 — TASK-REL-003 — Single-daemon operational continuity
LEGACY STATUS: MERGED
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; host-reachability cleared per R2; TASK-TRUST-001 is an explicit upstream task dependency, not a missing design source).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS (avoids health-only proof by requiring one complete configured engine cycle linked to demo-fapi state/order behaviour)

Acceptance criteria: PASS (3 atomic, falsifiable ACs)

Live-proof route: FAIL (generic target_service and entrypoint; target_environment needs R1 phrasing)

Dependencies: FAIL (TASK-TRUST-001 is properly structured with all 5 §5 fields, but dependency_status uses BLOCKED_SOURCE instead of standard enum BLOCKED — host access is cleared per R2 and TASK-TRUST-001 is an upstream task dependency)

Sizing: FAIL (M — 6h is at the top of M with no sizing_rationale — since the single daemon is already running on Stratex-Server, either justify 6h with concrete remaining repair work or tighten to S — 2-3h; also missing affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active MERGED operational-continuity check; explicitly note non-duplication with Set 2 STR-CANON-01/02 and TASK-STR-FWD-015 in scope_out)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

Identity/lineage: Add legacy_source_ids: [TASK-REL-003], source_record_url, source_board_state: MERGED, original_status: MERGED, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement, user_impact, and desired_outcome.

scope_out: Add explicit boundary note distinguishing TASK-REL-003 (single-daemon lifecycle + one complete scan-to-demo-fapi cycle) from TASK-STR-FWD-015 (decoupled ~15s heartbeat pulse) and Set 2 STR-CANON-*.

dependencies / dependency_status: Change BLOCKED_SOURCE to BLOCKED (gated on TASK-TRUST-001).

Sizing/execution: Add sizing_rationale (tightening to S — 2-3h if verification-only now that the daemon is live, or itemizing any remaining repair work if keeping M), affected_files_or_services (exact systemd unit file + engine-loop module path), and resource_requirements.

live_proof_route: Replace target_service with verified systemd unit name; set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"; specify the concrete engine-cycle entrypoint.

lifecycle / evidence: Add explicit 5 independent lifecycle states and structured 5-key evidence contract with verifier != author.

Chunk 4 complete (12 of 14 REVISE records). Say "next" for Chunk 5 (final 2 REVISE records: P10-01, P22-335).
