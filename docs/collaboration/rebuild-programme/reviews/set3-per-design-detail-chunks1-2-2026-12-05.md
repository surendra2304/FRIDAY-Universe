# Set 3 Per-Design Gate Detail — Chunks 1–2 (REVISE 1–6 of 14)

Coordinator header (filed 2026-12-05 ~05:00 IST from the G1 browser handoff store file):
- Source: Gemini 1 ("MCP Server Connection Setup", gemini.google.com/app/42e60c40512c2f79),
  Set 3 per-design gate detail, re-output verbatim. Delivery method that WORKED: the
  agent was instructed that its final message must BE the complete chunk text (not a
  summary, not a pointer to the conversation). Run 04:49–04:59 IST.
- Records: DESIGN 1 TASK-TRUST-001, DESIGN 3 TASK-NOTIF-001, DESIGN 6 TASK-STR-FWD-012,
  DESIGN 7 TASK-STR-FWD-015, DESIGN 10 TASK-STR-FWD-017, DESIGN 11 TASK-STR-FWD-016.
  All VERDICT: REVISE, READY_FOR_POOL: NO. 0 records marked UNRECOVERED.
- Standing rulings applied in this detail: R1 (SANDBOX_LIVE approved as proof mode for
  Stratex demo-fapi tasks; target_environment verbatim "production Stratex-Server daemon /
  demo-fapi.binance.com only"), R2 (host-reachability no longer blocks gating), R3
  (self-dependency Case A/B/C).
- Notable: FWD-016's detail CONFIRMS the CG1 Change Set 2 (inverted precedence — claim
  FAIL + AC FAIL; restore the board's verbatim rule). FWD-015 carries an internal
  contradiction (AC-03 daemon-stop vs Rollback forbidding killing the live daemon) that
  the revision must resolve. FWD-017's dependency_status must change BLOCKED_SOURCE →
  BLOCKED (gated on TASK-STR-126). TRUST-001/NOTIF-001/FWD-012/FWD-015/FWD-016
  dependency_status BLOCKED_SOURCE is stale per R2 → READY once the named concrete
  values are cited.
- Chunks 3–5 (REVISE 7–14) and 6–11 (BLOCKED_SOURCE 1–16) are NOT in this file;
  delivery in flight via the same final-message method.

CHUNK 1 (REVISE 1-3 OF 14: TASK-TRUST-001, TASK-NOTIF-001, TASK-STR-FWD-012)

DESIGN 1 — TASK-TRUST-001 — Fail-closed trading guard and truthful read surfaces
LEGACY STATUS: DEPLOYED
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; host-reachability cleared per R2; populate concrete Stratex route registry, live-trading guard file path, verified systemd unit name, and IntelX scope_out during revision).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing §2/v1.1 mandatory fields: legacy_source_ids, source_record_url, source_board_state / original_status: DEPLOYED, original_evidence_summary, recreation_batch, record_disposition: ACTIVE_RECREATE, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author; legacy record also covered IntelX provenance without scoping it out)

Outcome: FAIL (Problem/outcome combines fields; missing distinct problem_statement, user_impact, desired_outcome)

Claim quality: PASS

Acceptance criteria: PASS (3 atomic ACs; tighten TRUST-AC-01 to name fapi.binance.com as forbidden production egress and concrete route names once filled)

Live-proof route: FAIL (target_service and entrypoint are generic placeholders; target_environment needs R1 phrasing)

Dependencies: FAIL (dependency_status: BLOCKED_SOURCE is stale now that single daemon is verified on Stratex-Server)

Sizing: FAIL (M — 4h is valid, but missing mandatory sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key contract fields with {reference, timestamp, result} and 5 independent lifecycle states)

Duplicate/dead inspection: PASS (active DEPLOYED Stratex safety boundary; IntelX half must be explicitly scoped out)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

Identity/lineage: Add legacy_source_ids: [TASK-TRUST-001], source_record_url (WORK_BOARD.yaml line/commit link), source_board_state: DEPLOYED, original_status: DEPLOYED, original_evidence_summary (from board record), recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0 and author.

Problem/outcome: Split into explicit problem_statement, user_impact, and desired_outcome fields.

scope_out: Add explicit exclusion: "Legacy TASK-TRUST-001 IntelX provenance and unmounted intelx/api/real_osint_router.py checks are out of scope here and tracked separately under the INTELX lane."

Sizing/execution: Add sizing_rationale (justifying 4h), affected_files_or_services (exact Stratex guard module, read/analytics router files, and verified systemd unit name on Stratex-Server), and resource_requirements (SSH/read access to Stratex-Server, demo-fapi credentials via existing secret store).

dependencies / dependency_status: Replace BLOCKED_SOURCE with dependency_status: READY (environment precondition: single verified systemd Stratex daemon active on Stratex-Server, live trading disabled).

TRUST-AC-01: Explicitly assert zero outbound requests to production Binance Futures (fapi.binance.com) while permitting demo-fapi.binance.com.

live_proof_route: Replace target_service with the exact verified systemd unit name; set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"; replace generic entrypoint with concrete endpoint paths/guard function once route inventory is pulled.

lifecycle / evidence: Add explicit 5 independent lifecycle states (implemented, tested, merged, deployed, production_verified — all PENDING) and explicit 5-key evidence structure (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict, each with reference, timestamp, result, enforcing verifier != author).

DESIGN 3 — TASK-NOTIF-001 — Telegram completion and report delivery
LEGACY STATUS: DEPLOYED
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; host-reachability cleared per R2; populate concrete Telegram notifier module path, verified systemd unit name, authorized test Telegram destination, and non-Stratex scope_out during revision).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: DEPLOYED, original_status: DEPLOYED, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author; legacy record spanned "ZAI completion pings + FRIDAY Universe agent reports" — non-Stratex emitters must be explicitly scoped out)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS

Acceptance criteria: PASS (3 strong, falsifiable ACs; add explicit bot-token/secret redaction requirement to NOTIF-AC-01 and NOTIF-AC-03 evidence, matching NOTIF-AC-02)

Live-proof route: FAIL (generic target_service and entrypoint; target_environment needs R1 phrasing)

Dependencies: FAIL (dependency_status: BLOCKED_SOURCE is stale on host reachability; convert to READY once authorized test destination is confirmed, or BLOCKED on test destination only)

Sizing: FAIL (S — 3h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key contract fields with {reference, timestamp, result}, 5 lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active DEPLOYED notification path; no duplicate in Set 3 Part A)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

Identity/lineage: Add legacy_source_ids: [TASK-NOTIF-001], source_record_url, source_board_state: DEPLOYED, original_status: DEPLOYED, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement, user_impact, and desired_outcome.

scope_out: Explicitly add "Non-Stratex agent report emitters and standalone ZAI completion hooks outside Stratex-Server are out of scope for this task."

Sizing/execution: Add sizing_rationale, affected_files_or_services (exact Telegram notifier module path + verified systemd unit on Stratex-Server), and resource_requirements.

NOTIF-AC-01 & NOTIF-AC-03 (evidence_to_capture): Explicitly require redaction of Telegram bot tokens and secret chat identifiers in all captured logs/responses.

dependencies / dependency_status: Update dependency_status from BLOCKED_SOURCE to READY (after confirming an authorized test Telegram destination on Stratex-Server, or BLOCKED naming only that test destination).

live_proof_route: Replace target_service with verified systemd unit name; set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only (authorized test Telegram destination)"; name the concrete event-producer entrypoint.

lifecycle / evidence: Add explicit 5 independent lifecycle states and structured 5-key evidence contract with verifier != author.

DESIGN 6 — TASK-STR-FWD-012 — Per-strategy maximum stop override
LEGACY STATUS: IN_REVIEW
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; host-reachability cleared per R2; cite exact config file path and deployed max_stop_pct values for sleeve_shock_breakout and dow_effect from Stratex-Server / IN_REVIEW PR during revision).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing §2/v1.1 mandatory fields: legacy_source_ids, source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch, record_disposition: ACTIVE_RECREATE, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome; Deliverables should be a structured expected_deliverables array, not prose)

Claim quality: PASS

Acceptance criteria: PASS (3 atomic, falsifiable ACs; populate concrete deployed max_stop_pct override values from config / IN_REVIEW PR during revision so given is grounded)

Live-proof route: FAIL (generic target_service and entrypoint; target_environment needs R1 qualification)

Dependencies: FAIL (dependency_status: BLOCKED_SOURCE is stale on host reachability per R2; update to READY once deployed config values are cited)

Sizing: FAIL (M — 4h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active IN_REVIEW Stratex gate fix; distinct behaviour)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

Identity/lineage: Add legacy_source_ids: [TASK-STR-FWD-012], source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement, user_impact, desired_outcome, and convert Deliverables to a structured expected_deliverables list.

Sizing/execution: Add sizing_rationale, affected_files_or_services (exact stop-gate module, strategy config file paths from the IN_REVIEW PR, and verified systemd unit name), and resource_requirements.

FWD012-AC-01 & FWD012-AC-02: Cite the exact config file path and deployed max_stop_pct values for sleeve_shock_breakout and dow_effect retrieved from Stratex-Server / IN_REVIEW PR (no invented values).

dependencies / dependency_status: Change BLOCKED_SOURCE to READY (environment precondition: verified single systemd Stratex daemon active on Stratex-Server with current strategy configs loaded).

live_proof_route: Replace target_service with verified systemd unit name; set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"; name the concrete stop-gate entrypoint.

lifecycle / evidence: Add explicit 5 independent lifecycle states and structured 5-key evidence contract with verifier != author.

Chunk 1 complete (3 of 14 REVISE records). Say "next" for Chunk 2 (FWD-015, FWD-017, FWD-016).

CHUNK 2 (REVISE 4-6 OF 14: TASK-STR-FWD-015, TASK-STR-FWD-017, TASK-STR-FWD-016)

DESIGN 7 — TASK-STR-FWD-015 — Independent daemon heartbeat pulse
LEGACY STATUS: IN_REVIEW
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; host-reachability cleared per R2; pull exact stale-heartbeat threshold from deployed config / ~/workspace/stratex-heartbeat/STATE.md and resolve AC-03 daemon-stop vs. rollback contradiction during revision).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS (note: passes Hard Gate #2 because the heartbeat pulse mechanism itself is the behaviour under test, and scope_out explicitly forbids using it as proof of strategy correctness)

Acceptance criteria: FAIL (FWD015-AC-03 references unspecified "configured stale-state semantics" without naming the exact threshold, and conflicts with Rollback's "do not kill/restart a live daemon without approval")

Live-proof route: FAIL (generic target_service/entrypoint; target_environment needs R1 phrasing; lacks safe procedure for FWD015-AC-03 daemon-stop test)

Dependencies: FAIL (dependency_status: BLOCKED_SOURCE is stale per R2 — single daemon already verified and duplicate killed on Stratex-Server)

Sizing: FAIL (S — 3h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: FAIL (internal contradiction between FWD015-AC-03 requiring a stopped daemon and Rollback forbidding killing/restarting the live daemon without approval)

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active IN_REVIEW heartbeat decoupling fix; matches ~/workspace/stratex-heartbeat/STATE.md per board export)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

Identity/lineage: Add legacy_source_ids: [TASK-STR-FWD-015], source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement, user_impact, and desired_outcome.

Sizing/execution: Add sizing_rationale, affected_files_or_services (exact heartbeat writer module, daemon_heartbeat.json path, and verified systemd unit name), and resource_requirements.

FWD015-AC-03 & safety_constraints / cleanup_procedure: (a) Name the exact configured stale-heartbeat threshold (from the deployed config / STATE.md, e.g., 60s — do not invent if different), and (b) resolve the daemon-stop contradiction by specifying either a controlled, owner-approved systemd stop+restart window with zero open demo orders (and verifying clean restart in cleanup_procedure) OR a stopped-heartbeat-file consumer check that does not kill the live daemon.

dependencies / dependency_status: Change BLOCKED_SOURCE to READY (citing verified single systemd daemon on Stratex-Server).

live_proof_route: Replace target_service with verified systemd unit name; set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"; specify concrete heartbeat writer/scan-loop entrypoint.

lifecycle / evidence: Add explicit 5 independent lifecycle states and structured 5-key evidence contract with verifier != author.

DESIGN 10 — TASK-STR-FWD-017 — Matched-close false-alert suppression
LEGACY STATUS: IN_REVIEW
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; host-reachability cleared per R2; TASK-STR-126 is an explicit upstream task dependency, not a missing design source; populate concrete sweep resolver and raise_alert paths from the IN_REVIEW PR during revision).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS

Acceptance criteria: PASS (3 strong, falsifiable ACs including both matched-close suppression and unmatched-close positive control)

Live-proof route: FAIL (generic target_service and entrypoint; target_environment needs R1 phrasing; must specify how the FWD017-AC-02 controlled unmatched close is injected without corrupting real demo ledger history)

Dependencies: FAIL (TASK-STR-126 is properly structured with all 5 §5 fields, but dependency_status is set to BLOCKED_SOURCE instead of standard enum BLOCKED — host access is cleared per R2, and TASK-STR-126 is an upstream task dependency, not a missing design source)

Sizing: FAIL (M — 4h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS (tighten cleanup_procedure to confirm the controlled unmatched positive-control record is isolated/cleaned without mutating real ledger rows)

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active IN_REVIEW bookkeeping-path defect fix; distinct from TASK-STR-126 ledger merge)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

Identity/lineage: Add legacy_source_ids: [TASK-STR-FWD-017], source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement, user_impact, and desired_outcome.

dependencies / dependency_status: Change dependency_status from BLOCKED_SOURCE to BLOCKED (explicitly gated on TASK-STR-126 merged, deployed, and passing reconciliation on Stratex-Server).

Sizing/execution: Add sizing_rationale, affected_files_or_services (exact sweep resolver, raise_alert stamp module paths from the IN_REVIEW PR, and verified systemd unit name), and resource_requirements.

live_proof_route & cleanup_procedure: Replace target_service with verified systemd unit name; set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"; name the concrete close-sweep entrypoint; specify how the FWD017-AC-02 controlled unmatched close is simulated/isolated so real demo ledger history is never corrupted or left with orphan test rows.

lifecycle / evidence: Add explicit 5 independent lifecycle states and structured 5-key evidence contract with verifier != author.

DESIGN 11 — TASK-STR-FWD-016 — Sleeve-versus-DOW timeframe confluence
LEGACY STATUS: IN_REVIEW
VERDICT: REVISE
READY_FOR_POOL: NO
EXACT MISSING SOURCES: NONE (REVISE-able on text; board_export_stratex.md states the exact timeframe-precedence rule; pull the exact deferred-sleeve-entry predicate and module paths from the IN_REVIEW PR during revision).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing §2/v1.1 mandatory fields: legacy_source_ids, source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch, record_disposition: ACTIVE_RECREATE, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: FAIL (inverts the board's precedence rule: board_export_stratex.md states "an exclusively-sleeve 1wk side wins over an exclusively non-sleeve non-1wk side + deferred sleeve entry", whereas canonical_claim assumes sleeve is always the lower-precedence deferred side)

Acceptance criteria: FAIL (FWD016-AC-02 encodes the inverted precedence "gives precedence to the conflicting DOW signal", and does not test the actual 1wk exclusively-sleeve vs non-sleeve non-1wk rule or the exact deferral predicate from the IN_REVIEW PR)

Live-proof route: FAIL (generic target_service and entrypoint; target_environment needs R1 qualification)

Dependencies: FAIL (dependency_status: BLOCKED_SOURCE is stale on host reachability per R2; the precedence rule is already stated on the board and in the IN_REVIEW PR — update to READY once cited)

Sizing: FAIL (M — 4h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active IN_REVIEW confluence fix resolving the 13-of-23 contradiction-guard double-deletion bug)

Product value: PASS
REQUIRED MODIFICATIONS (FIELD-LEVEL):

canonical_claim, FWD016-AC-01, FWD016-AC-02: Correct the inverted precedence rule to match board_export_stratex.md and the IN_REVIEW PR: explicitly test (a) timeframe precedence where an exclusively-sleeve 1wk side wins over an exclusively non-sleeve non-1wk side without deleting both sides, and (b) the exact deferred sleeve entry condition defined in the IN_REVIEW PR.

Identity/lineage: Add legacy_source_ids: [TASK-STR-FWD-016], source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement (citing the contradiction guard deleting both sides in 13 of 23 confluence cycles), user_impact, and desired_outcome.

Sizing/execution: Add sizing_rationale, affected_files_or_services (exact confluence/contradiction-guard module path, precedence config path, and verified systemd unit name), and resource_requirements.

dependencies / dependency_status: Change BLOCKED_SOURCE to READY once the exact precedence/deferral config path from the IN_REVIEW PR is cited.

live_proof_route: Replace target_service with verified systemd unit name; set target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only"; name the concrete confluence resolver entrypoint.

lifecycle / evidence: Add explicit 5 independent lifecycle states and structured 5-key evidence contract with verifier != author.

Both Chunks 1 and 2 have been sent in full, with 0 records marked UNRECOVERED. — Gemini 1
