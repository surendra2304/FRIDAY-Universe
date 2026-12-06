# FINAL RE-GATE — TASK-B-INTEGRATION (Gemini, 2-browser window tab t5, round 4)
Filed: 2026-12-06 ~04:40 IST (main chat, from the lane handoff text). Verdict: CONFIRMED. Issued against the complete verbatim YAML block (UNIVERSAL_TASKS.yaml sha 84303ccf, lines 29974–30189, 216 lines). The round-3 provisional REVISE is resolved: the exact_prerequisite clarification is present and complete, the folded (>-) block is well-formed, task_class live_service / tier P0_SCOREBOARD / size_band L (6h) match the trailing STRICT ENUM CHECK comment (correcting the round-3 guess of P1_UNIVERSE / M), lifecycle flags intact, and the 4 ACs' BLOCKED_SOURCE 8-field text is honest marking, not a defect. Record remains DRAFT / claimable: false / production_verified: false. NOTE: the file sha has since moved to 47096382 — the main chat applied the D-FTA-002-01 label fix to the TASK-FTA-002 record after this block was extracted; that edit does not touch TASK-B-INTEGRATION. Conversation: https://gemini.google.com/app/514a34d691cc57c7

GATE-BEGIN
VERDICT: CONFIRMED

(1) Task Metadata

task_class: live_service (Reason: Valid TASK-STANDARD-v1 enum; governs execution concern between B-CORE's frozen package and the demo venue, directly matching the record and strict enum check comment.)

tier: P0_SCOREBOARD (Reason: Aligned with scoreboard tier P0_SCOREBOARD and priority P0 as stated in the record and strict enum check.)

sizing: L (6 worker hours, size_band: L, estimated_worker_hours: 6) (Reason: Explicitly sized per the split source; B-CORE + B-INTEGRATION total 12h.)

(2) Acceptance Criteria Table
id	statement / description	given	when	then	measurable_assertion	evidence_to_capture	failure_condition
TASK-B-INTEGRATION-AC-01	TASK A authorization path — every entry authorized through TASK A's six-field contract; symbol reservation honoured; no direct order path.	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE
TASK-B-INTEGRATION-AC-02	Actual-fill stop anchoring + Algo lifecycle — protective stop anchored to the actual average entry fill and managed through the Algo Service lifecycle owned by TASK A.	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE
TASK-B-INTEGRATION-AC-03	Reduce-only exits + HALTED behaviour — exits execute reduce-only via TASK A; while HALTED, no new entries.	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE
TASK-B-INTEGRATION-AC-04	Demo deployment proof — B caller migration completed and the deployed integration proven on demo-fapi with fill/stop/close reconciliation evidence.	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE	BLOCKED_SOURCE
(3) Defect List

No defects found. The record is fully compliant:

Prerequisite clarification: The exact_prerequisite under TASK-B-CORE correctly and explicitly fences FILED_AND_AVAILABLE to mean reference-only, noting that B-CORE remains DRAFT BLOCKED_SOURCE and Integration cannot be READY until B-CORE unblocks.

YAML Syntax & Parsing: The folded (>-) block correctly preserves :  sequences and parses cleanly (sha 84303ccf, 2,088 task_id lines with zero scanner errors).

Metadata & Lifecycle: task_class (live_service), tier (P0_SCOREBOARD), and size band (L / 6h) precisely match the strict enum checklist and record definitions. Lifecycle flags (status: DRAFT, claimable: false, production_verified: false) remain strictly intact, preventing premature pool admission.

Honest Source Marking: The use of BLOCKED_SOURCE across acceptance criteria subfields correctly reflects the conversation-only source limitation without fabricating unverified test data.
GATE-END
