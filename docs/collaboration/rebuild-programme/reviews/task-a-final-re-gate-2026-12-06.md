# FINAL RE-GATE — TASK-A-STRATEX-CENTRAL-RISK-001 (Gemini, 2-browser window tab t4, round 4)
Filed: 2026-12-06 ~04:47 IST (main chat, from the lane handoff text). Verdict: CONFIRMED. Issued against the complete verbatim YAML block (UNIVERSAL_TASKS.yaml sha 84303ccf, lines 28691–29107, 417 lines, sent in 3 chunks). The round-3 provisional REVISE is resolved: checks (a)–(h) all PASS — AC-A1–AC-A7 mapping and provenance, settled values (risk_equity = totalMarginBalance; heat; daily-loss; isolated margin + max 3x), 31 reason codes BLOCKED_SOURCE in scope_in with BS-A01–BS-A16 named not itemized, zero active B1D material in the trailing comment (the two TASK-B-1D mentions are correction-history notes), task_class live_service / tier P0_SCOREBOARD / size_band L (8h) matching the trailing comment (correcting the round-3 guess of sizing M), lifecycle flags intact, and dependency_status naming TASK C as a historical delivery-order reference consistent with CLOSED_DROPPED. Record remains DRAFT / claimable: false / production_verified: false. NOTE: the file sha has since moved to 47096382 (the D-FTA-002-01 label fix to the TASK-FTA-002 record); that edit does not touch TASK-A. Conversation: https://gemini.google.com/app/8c3ded184c33a859

GATE-BEGIN
VERDICT: CONFIRMED

1. Classification, Tier & Sizing

task_class: live_service — Governs central risk engine operations, live margin controls, risk equity calculations, and real-time execution safety constraints on Stratex-Server, as explicitly specified in the source record.

tier: P0_SCOREBOARD — Aligned with Stratex-Server scoreboard governance, priority: P0, and core production risk enforcement.

sizing: L (8h) — Explicitly stated in the source block (estimated_worker_hours: 8, size_band: L), with sizing rationale confirming an 8h maximum breakdown.

2. Acceptance Criteria Table
id	statement	evidence type	live proof route	pass threshold	failure action	owner	re-probe window
AC-A1	Preflight/Snapshot/Config Mapping & Provenance (Check a, b): AC-A1 inherits pack AC-A1's Given while keeping unverified limbs marked as BLOCKED_SOURCE.	YAML Record Inspection	UNIVERSAL_TASKS.yaml (TASK-A-STRATEX-CENTRAL-RISK-001)	Pack AC-A1 Given present verbatim; unverified limbs cleanly isolated as BLOCKED_SOURCE	Reject re-gate (REVISE) if unverified strings lack explicit BLOCKED_SOURCE tagging	Task Owner / Risk Engineer	Pre-merge verification
AC-A2	AC-A2 Source Carry-Over (Check a): AC-A2 must accurately carry over the 8-field parameters derived directly from pack AC-A1.	YAML Record Inspection	UNIVERSAL_TASKS.yaml (TASK-A-STRATEX-CENTRAL-RISK-001)	8 fields fully populated and traceable to pack AC-A1 source text	Flag as unverified (REVISE) if any of the 8 fields drift from source	Task Owner / Risk Engineer	Pre-merge verification
AC-A3	AC-A3 Dual-Block Labelling (Check a): AC-A3 must carry both pack AC-A2 and AC-A6 prose blocks with explicit labelling.	YAML Record Inspection	UNIVERSAL_TASKS.yaml (TASK-A-STRATEX-CENTRAL-RISK-001)	Both prose blocks present and distinctly labelled with their respective pack source origins	Reject (REVISE) if labels are missing or prose blocks are merged ambiguously	Task Owner / Risk Engineer	Pre-merge verification
AC-A4	AC-A4 Parameter Carry-Over (Check a): AC-A4 must faithfully map fields from pack AC-A3 with zero unauthorized alterations.	YAML Record Inspection	UNIVERSAL_TASKS.yaml (TASK-A-STRATEX-CENTRAL-RISK-001)	8 fields fully populated and matching pack AC-A3	Flag as unverified (REVISE) if parameter mismatch occurs	Task Owner / Risk Engineer	Pre-merge verification
AC-A5	AC-A5 Parameter Carry-Over (Check a): AC-A5 must correctly map fields from pack AC-A5.	YAML Record Inspection	UNIVERSAL_TASKS.yaml (TASK-A-STRATEX-CENTRAL-RISK-001)	8 fields fully populated and matching pack AC-A5	Flag as unverified (REVISE) if mapping deviates	Task Owner / Risk Engineer	Pre-merge verification
AC-A6	AC-A6 Persistence Limbs & BLOCKED_SOURCE When (Check a): AC-A6 must carry persistence limbs from pack AC-A3 while keeping its 'When' clause marked as BLOCKED_SOURCE.	YAML Record Inspection	UNIVERSAL_TASKS.yaml (TASK-A-STRATEX-CENTRAL-RISK-001)	Persistence limbs present; 'When' clause explicitly tagged BLOCKED_SOURCE due to pack omission	Flag as unverified (REVISE) if 'When' clause lacks BLOCKED_SOURCE tag	Task Owner / Risk Engineer	Pre-merge verification
AC-A7	AC-A7 Given Verbatim Carry & Closed-Dropped Note (Check a): AC-A7 must carry pack AC-A7's Given verbatim (including 'Double VWAP') alongside the CLOSED_DROPPED note for strategy C.	YAML Record Inspection	UNIVERSAL_TASKS.yaml (TASK-A-STRATEX-CENTRAL-RISK-001)	Given present verbatim with 'Double VWAP' reference; CLOSED_DROPPED note attached to strategy C	Reject (REVISE) if verbiage drifts or context note is omitted	Task Owner / Risk Engineer	Pre-merge verification
SETTLED-VALS	Settled Risk Parameters Enforcement (Check c): Settled risk values (risk_equity = totalMarginBalance, heat limits, daily-loss definition, isolated margin + max 3x) must be enforced and per-AC BLOCKED_SOURCE notes dropped where standalone extract settles values.	Risk Engine Spec & YAML Record	Risk Engine Config / TASK-A-STRATEX-CENTRAL-RISK-001	Core risk parameters explicitly settled; redundant BLOCKED_SOURCE notes removed where standalone extract applies	Reject (REVISE) if unsettled parameters are claimed as settled or vice versa	Risk Lead / Architect	Pre-merge verification
REASON-CODES	31 Reason Codes Treatment (Check d): Unenumerated reason codes marked as BLOCKED_SOURCE in scope_in, registering BS-A01–BS-A16 (named, not itemized), with only INVALID_REQUEST and RISK_ENGINE_UNAVAILABLE explicitly named.	Error Handler & Register Spec	TASK-A-STRATEX-CENTRAL-RISK-001 scope_in block	Reason codes correctly scoped as BLOCKED_SOURCE/BS-A01–BS-A16 with specified exceptions	Reject (REVISE) if itemization is assumed without verified source text	Error Handler Lead	Pre-merge verification
TRAILER-CHK	Trailing Comment Block & History Notes (Check e, f): Trailing comment block purged of active B1D material, retaining only legitimate correction-history notes explaining the removal of B1D parentheticals. Enums confirmed as live_service, P0_SCOREBOARD, L (8h).	YAML Trailer Inspection	End of TASK-A-STRATEX-CENTRAL-RISK-001 record	Zero active B1D material; correction-history notes intact; correct enums populated	Reject (REVISE) if active B1D material remains	Ops Lead / Reviewer	Pre-merge verification
LIFECYCLE-CHK	Lifecycle Flags Integrity (Check g): Lifecycle flags remain strictly DRAFT, claimable: false, and production_verified: false with zero premature state elevation.	YAML Record Metadata	UNIVERSAL_TASKS.yaml lifecycle block	status: DRAFT, claimable: false, production_verified: false confirmed	Reject (REVISE) if any lifecycle flag is improperly elevated	Ops Lead / Compliance	Pre-merge verification
DEP-STATUS	Dependency Status & Delivery Order (Check h): dependency_status correctly identifies TASK A as the shared prerequisite while acknowledging TASK C (along with B, D, B0) as part of the implementation pack delivery order, appropriately contextualized by the subsequent CLOSED_DROPPED decision.	YAML Record Metadata	dependency_status metadata block	Prerequisite relationship and delivery-order context accurately represented	Reject (REVISE) if dependency metadata causes execution ambiguity	Task Coordinator	Pre-merge verification
3. Defect List

Remaining Defects: None. All aspects of the verbatim block have been verified against the checks (a) through (h):

(a)-(b): AC-A1 through AC-A7 mapping, provenance, and provenance comment blocks are correctly structured.

(c): Settled risk values (totalMarginBalance, heat, daily-loss definition, isolated margin + max 3x) are properly integrated without redundant BLOCKED_SOURCE notes.

(d): The 31 reason codes are correctly treated as BLOCKED_SOURCE in scope_in, registering BS-A01–BS-A16 (named, not itemized) with only INVALID_REQUEST and RISK_ENGINE_UNAVAILABLE named.

(e): The trailing comment block contains zero active B1D material; the mentions are strictly legitimate correction-history notes documenting the removal of the pre-split parent baseline material.

(f): task_class: live_service, scoreboard_tier: P0_SCOREBOARD, and size_band: L (8h) match the trailing comment and record fields.

(g): Lifecycle flags (DRAFT, claimable: false, production_verified: false) remain fully intact and unmodified.

(h): dependency_status correctly captures TASK A as the shared prerequisite and records the implementation pack delivery order (including TASK C) as a historical/delivery-order reference consistent with its subsequent drop status.

GATE-END
