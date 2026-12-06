- browser: cloud
- declared sites:
  - https://gemini.google.com/app/42e60c40512c2f79
- environment: Environment 1, the cloud browser environment this run used
- receipts:
  - None
- report:
  - status: completed
  - summary: # SET 4 — SET4_DESIGNS.md RECOVERY SPECIFICATION
    
    ## 0. Status, scope and authority
    
    **Specification:** SET 4 — SET4_DESIGNS.md Recovery Specification
    **Date:** 2026-12-05
    **Gate verdict this specification implements:** TASK-INF-NEW-001, TASK-INF-NEW-002, TASK-INF-NEW-003 and TASK-INF-NEW-004 are all BLOCKED_SOURCE. IG-INF-04 and IG-INF-05 are READY as CLOSED_COMPLETED_RECORD closures and are not reopened by this specification.
    **Final status of the underlying pack:** DRAFT — source recovery required. Zero board records modified, IDs reserved, tasks filed, or evidence collected in the pack. The four re-labelled designs must not be represented as fully source-faithful, file-ready originals until SET4_DESIGNS.md is recovered and the blocked design-specific fields in this specification are checked.
    **Schema:** TASK-STANDARD-v1.1 + RE_LABEL overlay for Records 1–4; TASK-STANDARD-v1.1 + completed-record closure extension for Records 5–6.
    **Recreation batch:** SET4-TIER1-RELABEL
    
    **Basis documents — the only sources used for this specification:**
    
    1. `chatgpt-set4-relabel-pack-2026-12-04.md` — Set 4 Tier 1 RE-LABEL record pack, 72,292 bytes, sha `fe8ba51f`. Source: ChatGPT 1 ("Reverification programme design" conv `6b113014`), Set 4 Tier 1 job, delivered 2026-12-04; re-output in full verbatim 2026-12-05 ~03:50 IST (12 chunks). It contains Records 1–4 (TASK-INF-NEW-001..004), closure Records 5–6 (IG-INF-04/05), the consolidated six-piece register, required filing checks and final status. It REPLACES the structured extract previously filed (2,532 bytes).
    2. `set4-closure-dispositions-iginf04-05-2026-12-05.md` — Set 4 Closure Dispositions — IG-INF-04 + IG-INF-05 (CLOSED_COMPLETED_RECORD), filed 2026-12-05 ~06:28 IST from the Gemini 1 ("MCP Server Connection Setup", `gemini.google.com/app/42e60c40512c2f79`) handoff body, reproducing Records 5–6 verbatim from the filed pack.
    3. Supporting sources named inside the pack, available at brief/board level only: the original Set 4 brief, `Pasted text(20261203-151113).txt`; the Inference board export, `board_export_inference.md`; and for the closures, `board_export_memora(1).md`. The separate "Four companion re-proof records" (TASK-RP-*) were a separate deliverable and are NOT part of this pack and NOT part of this recovery specification.
    
    **What BLOCKED_SOURCE means here:** The pack author checked the programme Library and the connected FRIDAY workspace for SET4_DESIGNS.md, including likely paths `docs/collaboration/SET4_DESIGNS.md` and `reports/SET4_DESIGNS.md`. The exact file was not available at those locations. The original Set 4 brief and the Inference board export are available. That gives enough source material to recover the four high-level design behaviours, but not the complete previously filed design bodies, their original sizing, complete acceptance criteria, exact fixtures, or canonical board URLs. Every field in this specification marked BLOCKED_SOURCE must be carried over verbatim from the recovered SET4_DESIGNS.md. No replacement estimate, fixture, threshold, schema, parameter, endpoint, context window, budget, load profile or latency limit may be invented.
    
    **Source identification rule applied in this specification:** Where the pack identifies a conversation or document in which a design lives, that source is named. Where it does not, the design is marked SOURCE_NOT_IDENTIFIED. No location, conversation, URL or snapshot hash has been guessed.
    
    ## 1. Source identification — all four designs
    
    | Design | Missing source file named by the pack | Location / conversation / document in which the full design body lives | Brief-level source (high-level behaviour only) | Board source |
    |---|---|---|---|---|
    | TASK-INF-NEW-001 | `SET4_DESIGNS.md` — `source_design_file_access: BLOCKED_SOURCE` | SOURCE_NOT_IDENTIFIED — the pack names the file but identifies no conversation, document location, URL or snapshot from which the full body can be recovered; the checked Library / FRIDAY workspace paths did not contain it | `Pasted text(20261203-151113).txt` (original Set 4 brief) | `board_export_inference.md` |
    | TASK-INF-NEW-002 | `SET4_DESIGNS.md` — `source_design_file_access: BLOCKED_SOURCE` | SOURCE_NOT_IDENTIFIED — same as above; no recoverable location, conversation, URL or snapshot is identified in the pack | `Pasted text(20261203-151113).txt` (original Set 4 brief) | `board_export_inference.md` |
    | TASK-INF-NEW-003 | `SET4_DESIGNS.md` — `source_design_file_access: BLOCKED_SOURCE` | SOURCE_NOT_IDENTIFIED — same as above; no recoverable location, conversation, URL or snapshot is identified in the pack | `Pasted text(20261203-151113).txt` (original Set 4 brief) | `board_export_inference.md` |
    | TASK-INF-NEW-004 | `SET4_DESIGNS.md` — `source_design_file_access: BLOCKED_SOURCE` | SOURCE_NOT_IDENTIFIED — same as above; no recoverable location, conversation, URL or snapshot is identified in the pack | `Pasted text(20261203-151113).txt` (original Set 4 brief) | `board_export_inference.md` |
    
    For all four designs, in addition: `source_record_url: "BLOCKED_SOURCE — canonical original design/board URL unavailable"` and `source_snapshot_hash: "BLOCKED_SOURCE — Muse must attach the exact classification/source snapshot hash"`. Recovery must replace both with canonical references and the exact identity-classification snapshot; until then they remain BLOCKED_SOURCE.
    
    The four high-level behaviours that ARE source-supported at brief level, from `Pasted text(20261203-151113).txt`, are:
    
    - Multi-step/tool-routed workflow execution without schema mismatches, dropped parameters, or silent fallback errors.
    - Core chat/completion serving with accurate model/provider attribution and clean error handling.
    - Wave 5 routing and execution under live load, with observable latency and completion behaviour.
    - Accurate token, budget, and context bounds for long/heavy prompts, avoiding silent truncation and uncontrolled latency/memory use.
    
    The board export independently confirms the old IDs, statuses, owners, and the different titles currently attached to those board rows. That discrepancy is the reason the two identities must not be conflated (see §2).
    
    ## 2. Identity rule — two identities per old ID; do not merge
    
    For each old ID below, preserve both identities:
    
    - **Old board record retained:** The old board record retains its original ID, status, and history, attached to its original board-row behaviour. Do not overwrite or repurpose the old board record. Do not merge the old row's claim into the new implementation task.
    - **New implementation record:** The re-labelled design receives a new TASK-INF-NEW-### proposal ID and carries the implementation behaviour from the original Set 4 design.
    - **Companion re-proof record (separate deliverable, not filed by this specification):** The old board record's companion TASK-RP-<old-id> record is responsible for re-proving the behaviour that belongs to that old board row. The companion re-proof tasks use a separately defined remapping; the new implementation records do NOT use the re-proof remap.
    - **Proposed IDs are proposals, not reservations:** The exact next available sequence numbers cannot be confirmed without inspecting the live WORK_BOARD.yaml and checking existing TASK-INF-NEW-### identifiers. If the live board shows any proposed number is already in use, Muse must select the next unused number and preserve the old-to-new lineage. Do not overwrite an existing task or assume the proposals are reserved.
    - **ID rule for this specification:** TASK-INF-NEW-001 is proposed from TASK-WF-015-INFERENCE-001, companion TASK-RP-WF-015-INFERENCE-001; TASK-INF-NEW-002 from TASK-INF-001, companion TASK-RP-INF-001; TASK-INF-NEW-003 from TASK-INF-003-W5, companion TASK-RP-INF-003-W5; TASK-INF-NEW-004 from TASK-INF-005, companion TASK-RP-INF-005.
    
    ## 3. Common TASK-STANDARD-v1.1 acceptance shape — applies to every recovered design in §4–§7
    
    Every recovered design must be filed in this shape. A filed design that omits, invents, or weakens any element fails the gate in §9.
    
    ### 3.1 Common field conventions (all four records)
    
    ```
    record_disposition: ACTIVE_RECREATE
    record_purpose: RE_LABEL
    task_class: live_service
    lane: INFERENCE
    priority: P1
    scoreboard_tier: P1_UNIVERSE
    target_host: FRIDAY-Server
    assigned_worker: ""
    production_verified: false
    schema_version: "TASK-STANDARD-v1.1 + RE_LABEL overlay"
    recreation_batch: SET4-TIER1-RELABEL
    created_at: "2026-12-04"
    duplicate_of: null
    supersedes: null
    ```
    
    `record_purpose: RE_LABEL` is a classification-specific marker; it does not replace the standard `record_disposition` or `task_class` values. Author for all four: "ChatGPT — Systems & Evidence Architect". `task_type: implementation`. `worker_queue: "inference"`.
    
    ### 3.2 Identity
    
    Each recovered design must state, exactly: `task_id` (with `task_id_status: PROPOSAL_ONLY` and `proposed_sequence_number` until the live collision/sequence check in §9 passes); `title`; `legacy_id`; `legacy_source_ids`; `original_status`; `legacy_board_owner`; `legacy_board_title`; `relabelled_design_title`; `source_design_file: "SET4_DESIGNS.md"`; `source_design_file_access`; `source_record_url`; `source_board_state`; `source_snapshot_hash`; `relabelled_from`; and a `lineage` block stating `relabelled_from`, `classification_reason` (Independent Set 4 identity classification ruled that the design is salvageable implementation work but was assigned to the wrong board ID; preserve the design's implementation objective under a new task identity), `old_board_record_retained: true`, `old_board_record_disposition`, `companion_reproof_task_id`, `companion_reproof_purpose`, `implementation_design_identity` (the new TASK-INF-NEW-### ID), and `identity_status: "PROPOSAL_ONLY — live collision/sequence check required"`. The identity distinction in §2 must be stated in the record itself, naming the old board-row behaviour that is NOT the design being moved.
    
    ### 3.3 Problem / impact / outcome
    
    Each recovered design must state: a problem statement naming the failure classes; user impact; desired outcome; the original claim verbatim from the Set 4 brief; a canonical claim in the form "When [live condition], the system must [behaviour], satisfying [assertions], without [prohibited silent/invented outcome]"; and `Claim status: SOURCE_SUPPORTED_AT_BRIEF_LEVEL` until the full design body is recovered, after which the claim status must be re-stated against the recovered body. Scope in, scope out, expected deliverables, dependencies, implementation approach, affected files/services, test fixtures, resource requirements, risk level, and rollback plan must all be stated as in §4–§7.
    
    ### 3.4 Sizing
    
    `estimated_worker_hours: BLOCKED_SOURCE` and `size_band: BLOCKED_SOURCE` for all four designs until recovery. Sizing rationale for each: the sizing must be carried over / copied from the original design in SET4_DESIGNS.md. That full design body is not accessible in the pack; no replacement estimate is invented and no estimate is carried over from the companion re-proof tasks. If the original design file cannot be recovered, leave the estimate and size blocked until the owner/classification authority resolves the source gap. Do not re-estimate by convenience.
    
    ### 3.5 Acceptance criteria — form
    
    Each design has three acceptance criteria, AC-1 to AC-3, each in Given / When / Then form, each with a measurable assertion, evidence to capture, and a failure condition, as set out in full in §4–§7. A criterion passes only when its measurable assertion is satisfied for every case/field named by the recovered source contract — "every required schema field", "every required parameter", "every injected/observed failure case", "every case in the recovered routing matrix", "all requests", "every request in the latency population", "each selected model's declared context limit" — with no invented expectation, threshold, or limit substituted. A mocked tool call, a mocked provider response, a health-only response, a synthetic-only run, or a successful HTTP response alone is not proof for any criterion.
    
    ### 3.6 Lifecycle states
    
    For every recovered design, until implementation is complete:
    
    ```
    lifecycle:
      implemented: false
      tested: false
      merged: false
      deployed: false
      production_verified: false
    readiness: BLOCKED_SOURCE
    ```
    
    Each state flips only on the corresponding evidence in §3.7: `implemented` on the merged implementation; `tested` on CI plus the live probe; `merged` on the merge commit SHA; `deployed` on the deployment receipt for that SHA on FRIDAY-Server; `production_verified` only on the independent verdict covering all five pieces and the live behaviour. `readiness` remains BLOCKED_SOURCE until every `blocked_items` entry for that design is resolved by recovery.
    
    ### 3.7 Five-piece evidence contract — standard implementation form (all four designs)
    
    The re-proof remap is NOT applied: piece 1 remains the merged implementation SHA, piece 2 the CI run, and piece 3 the deployment proof.
    
    | Piece | Required evidence | Reference | Timestamp | Result |
    |---|---|---|---|---|
    | 1 — merged_commit_sha | Commit SHA containing the TASK-INF-NEW-### implementation, merged through the approved repository workflow | PENDING — merge commit SHA | PENDING — merge timestamp | PENDING |
    | 2 — ci_run_url | CI run URL validating that exact merged implementation SHA (exact SHA match) | PENDING — CI run URL, with exact SHA match | PENDING — CI timestamp | PENDING |
    | 3 — deploy_proof | Deployment receipt proving that the implementation SHA/build was deployed to FRIDAY-Server Inference | PENDING — FRIDAY-Server deployment/build receipt | PENDING — deployment timestamp | PENDING |
    | 4 — live_behavioral_probe | Raw live behavioural probe and trace evidence for that design (content differs per design — see §4–§7, piece 4) | PENDING — raw live probe and trace evidence | PENDING — probe timestamp | PENDING |
    | 5 — independent_verdict | Named non-author verdict reviewing the merged SHA, CI, deployment, live probe, and failure conditions | PENDING — reviewer identity and verdict record | PENDING — verdict timestamp | PENDING |
    
    Keep implementation evidence separate from re-proof evidence. The companion re-proof tasks use their separately defined remapping; do not file re-proof evidence as implementation evidence or vice versa.
    
    ### 3.8 Live proof route — form
    
    Each design has one named live-proof route, `INF-NEW-00X-LIVE-01`, with `proof_mode: PRODUCTION_LIVE`, `target_server: FRIDAY-Server`, `target_environment: production`, a named target service on `:8001`, an entrypoint, a trigger, an input fixture, an expected observable result, a verification method, an `evidence_destination: "SET4/RELABEL/TASK-INF-NEW-00X/"`, safety constraints, and a cleanup procedure, as set out in full in §4–§7. The route is production-live only: no mocked tool execution, no mocked provider response, no unapproved downstream side effects, no silent fallback or false success, no invented load profile or threshold, and no health-only or synthetic-only proof.
    
    ---
    
    ## 4. TASK-INF-NEW-001 — Inference workflow contract — real multi-step and tool-routed execution
    
    ### 4.1 Identity
    
    ```
    task_id: TASK-INF-NEW-001
    task_id_status: PROPOSAL_ONLY
    proposed_sequence_number: "001"
    title: "Inference workflow contract — real multi-step and tool-routed execution"
    legacy_id: TASK-WF-015-INFERENCE-001
    legacy_source_ids: [TASK-WF-015-INFERENCE-001]
    original_status: IN_PROGRESS
    legacy_board_owner: arena_engineering_01
    legacy_board_title: "Preserve explicit inference model and honest completion metadata through cache"
    relabelled_design_title: "Inference workflow contract across real multi-step/tool-routed execution"
    source_design_file: "SET4_DESIGNS.md"
    source_design_file_access: BLOCKED_SOURCE
    source_record_url: "BLOCKED_SOURCE — canonical original design/board URL unavailable"
    source_board_state: IN_PROGRESS
    recreation_batch: SET4-TIER1-RELABEL
    source_snapshot_hash: "BLOCKED_SOURCE — Muse must attach the exact classification/source snapshot hash"
    schema_version: "TASK-STANDARD-v1.1 + RE_LABEL overlay"
    record_disposition: ACTIVE_RECREATE
    record_purpose: RE_LABEL
    relabelled_from: TASK-WF-015-INFERENCE-001
    duplicate_of: null
    supersedes: null
    created_at: "2026-12-04"
    ```
    
    Lineage: `relabelled_from: TASK-WF-015-INFERENCE-001`; classification reason as in §3.2; `old_board_record_retained: true`; old board record disposition: "Handled separately; do not overwrite or repurpose the old board record."; `companion_reproof_task_id: TASK-RP-WF-015-INFERENCE-001`; companion purpose: "Re-prove the behaviour attached to the original TASK-WF-015-INFERENCE-001 board row."; `implementation_design_identity: "New TASK-INF-NEW-001"`; `identity_status: "PROPOSAL_ONLY — live collision/sequence check required"`.
    
    **Identity distinction (must be stated in the filed record):** The old board export associates TASK-WF-015-INFERENCE-001 with "Preserve explicit inference model and honest completion metadata through cache." The implementation design being moved is the workflow-contract design, not that board-row behaviour. The companion re-proof remains responsible for the original board row.
    
    **Source to recover from:** Full design body — SOURCE_NOT_IDENTIFIED (see §1). The design lives in `SET4_DESIGNS.md`; no conversation, document location, URL or snapshot identifying where that file lives is given in the pack. Brief-level behaviour only is available from `Pasted text(20261203-151113).txt`; old ID/status/owner/title from `board_export_inference.md`.
    
    ### 4.2 Ownership
    
    Lane: INFERENCE. Affected agents: INFERENCE, plus "BLOCKED_SOURCE — any additional workflow/tool-owning agents must be recovered from SET4_DESIGNS.md". Component: "Inference workflow execution and tool-routing contract". Task type: implementation. Priority: P1. Author: "ChatGPT — Systems & Evidence Architect". Worker queue: "inference". Assigned worker: "". Target host: FRIDAY-Server.
    
    ### 4.3 Problem, impact, outcome
    
    **Problem statement:** Inference must satisfy its workflow contract during real multi-step and tool-routed execution. The relevant failure classes are schema mismatches, dropped parameters, and silent fallback errors. A simple completion request or a mocked tool call cannot establish that the complete workflow path is correct.
    
    **User impact:** A workflow may appear to complete while silently losing an input parameter, violating the structured output contract, or masking a failed tool/model route behind an invalid fallback.
    
    **Desired outcome:** A real workflow request must traverse the deployed Inference workflow path, preserve the required structured contract and parameters, invoke the intended tool/model path, and produce a valid, traceable completion or explicit failure outcome.
    
    **Original claim:** "Inference satisfies its workflow contract across real multi-step/tool-routed execution without schema mismatches, dropped parameters, or silent fallback errors."
    
    **Canonical claim:** When Inference receives an approved multi-step workflow request with tool-routed execution under the applicable workflow contracts, the system must preserve the required schema and request parameters across each execution boundary and produce a valid structured completion or explicit error outcome, satisfying the workflow contract assertions, without silently dropping parameters, masking failed execution, or substituting an unapproved fallback.
    
    **Claim status:** SOURCE_SUPPORTED_AT_BRIEF_LEVEL. The overall behaviour is present in the accessible Set 4 brief. The exact field-by-field schema, required parameter inventory, tool fixture, and fallback semantics remain BLOCKED_SOURCE pending the original design body and workflow contracts.
    
    **Scope in:** Real workflow request processing through Inference; multi-step execution; real tool-routed execution; required schema preservation across workflow boundaries; request parameter preservation through the relevant execution path; valid structured completion or explicit failure handling; observable routing/fallback results.
    
    **Scope out:** Rewriting the workflow contracts owned by their source tasks; creating new workflow behaviours beyond the original design; treating a mocked tool call as integration proof; hiding failed workflow steps behind generic successful completion responses; re-proof of the old board-row cache behaviour, which belongs to TASK-RP-WF-015-INFERENCE-001.
    
    **Expected deliverables:** Implementation change under TASK-INF-NEW-001; tests covering the actual workflow request/response contract and parameter propagation; integration coverage of the real multi-step/tool-routed path; deployment on the approved current FRIDAY Inference service; raw live behavioural probe and five-piece evidence pack; rollback/recovery instructions for the deployed change.
    
    ### 4.4 Dependencies — what must be recovered
    
    | Dependency | Owning lane/resource | Required state and exact prerequisite | Independence |
    |---|---|---|---|
    | TASK-WF-004 | BLOCKED_SOURCE — workflow owner/service mapping | The applicable workflow contract must be available and its required request/response schema identified before implementation acceptance | Independent prerequisite; this design must consume the contract rather than redefine it |
    | TASK-WF-005 | BLOCKED_SOURCE — workflow owner/service mapping | The applicable workflow/tool-routing contract must be available, including required parameters and execution semantics | Independent prerequisite; no mock-only substitution |
    | TASK-INF-016 | INFERENCE / FRIDAY-Server:8001 | Adaptive routing policy must be available so the workflow's model/tier expectations can be evaluated against the current policy | This task integrates with the policy; it does not replace or redefine it |
    
    `dependency_status: BLOCKED_SOURCE_FOR_CONTRACT_DETAIL` — the dependency IDs are available in the original Set 4 brief, but full owner/service declarations and exact prerequisites need the source workflow contracts and original filed design.
    
    ### 4.5 Sizing and execution — what must be recovered
    
    ```
    estimated_worker_hours: BLOCKED_SOURCE
    size_band: BLOCKED_SOURCE
    sizing_rationale: "Must be carried over from the original TASK-WF-015-INFERENCE-001 design in SET4_DESIGNS.md. That full design body is not accessible here; no replacement estimate is invented."
    affected_files_or_services: "BLOCKED_SOURCE — carry over exact list from SET4_DESIGNS.md"
    risk_level: HIGH
    ```
    
    **Implementation approach (recover, then follow):** Recover the original design's implementation approach and affected-file scope; read the TASK-WF-004 and TASK-WF-005 workflow contracts; verify the applicable TASK-INF-016 routing dependency; implement the workflow-contract behaviour on the approved Inference service; test real multi-step/tool-routed execution and the failure classes named by the original design; deploy and run the live behavioural proof on FRIDAY-Server.
    
    **Test fixtures — status BLOCKED_SOURCE; all of the following must be recovered, none invented:**
    
    - Exact workflow request fixture.
    - Required schema and field-level assertions.
    - Exact parameter-propagation assertions.
    - Approved tool-routed execution fixture.
    - Original fallback/error expectations.
    
    **Resource requirements:** FRIDAY-Server Inference runtime on `:8001`; access to the applicable workflow contracts; approved live tool/workflow execution path; provider credentials required by the original workflow fixture; exact providers BLOCKED_SOURCE.
    
    **Rollback plan:** Use the repository's approved prior-good revision/deployment rollback procedure; restore the prior workflow execution path if the new implementation causes schema, parameter, routing, or completion regressions; exact service rollback command and deployment runbook: BLOCKED_SOURCE — carry over from the original design/host runbook.
    
    ### 4.6 Acceptance criteria
    
    **AC-1 — Workflow contract is preserved across the real execution.** Given: The applicable TASK-WF-004 and TASK-WF-005 contracts and the approved workflow input fixture are available. When: The real multi-step workflow request is submitted through Inference. Then: The returned structured result conforms to the applicable workflow contract. Measurable assertion: Every required schema field specified by the source contracts is present and valid; no unapproved schema substitution occurs. Evidence to capture: Input fixture ID, contract version, raw/sanitised response, schema-validation result, request trace. Failure condition: Any required schema field is missing, malformed, or silently substituted.
    
    **AC-2 — Required parameters survive tool-routing boundaries.** Given: The workflow fixture contains the complete set of parameters required by the recovered workflow contract. When: Inference dispatches the real tool-routed workflow and receives the downstream result. Then: Every required parameter reaches the corresponding downstream step with the contract-defined value. Measurable assertion: The parameter comparison for every field named by the source contract passes at each required boundary. Evidence to capture: Sanitised ingress payload, downstream invocation receipt, parameter comparison, trace/correlation ID. Failure condition: Any required parameter is dropped, altered, or cannot be traced across the relevant boundary.
    
    **AC-3 — Fallback and error outcomes remain explicit.** Given: The approved failure/negative-control cases from the original design are available. When: The workflow is exercised under each defined failure case. Then: Inference reports the contract-defined explicit failure or permitted fallback outcome. Measurable assertion: Every injected/observed failure case has an attributable terminal status and no unreported fallback or falsely successful completion. Evidence to capture: Failure case ID, route/tool trace, terminal response, fallback metadata and comparison to the contract. Failure condition: The workflow silently falls back, hides a failed step, or reports success without valid completion.
    
    ### 4.7 Live proof route
    
    ```
    proof_route_id: INF-NEW-001-LIVE-01
    proof_mode: PRODUCTION_LIVE
    target_server: FRIDAY-Server
    target_service: Inference workflow execution on :8001
    target_environment: production
    entrypoint: "The real multi-step/tool-routed workflow request path through Inference; exact route name BLOCKED_SOURCE pending SET4_DESIGNS.md"
    trigger: "Submit the approved workflow fixture and follow its execution across all required real workflow/tool boundaries"
    input_fixture: "BLOCKED_SOURCE — exact fixture and schema/parameter assertions from SET4_DESIGNS.md and TASK-WF-004/TASK-WF-005"
    expected_observable_result: "Valid structured workflow completion with required parameters preserved, or an explicit contract-compliant failure/fallback outcome"
    verification_method: "Validate the live response against the workflow schema, compare required parameters at each boundary, and inspect real execution traces"
    evidence_destination: "SET4/RELABEL/TASK-INF-NEW-001/"
    safety_constraints:
      - "No mocked tool execution as integration proof."
      - "No unapproved downstream side effects."
      - "No silent fallback or false success."
      - "Use only the approved workflow fixture and required credentials."
    cleanup_procedure: "Remove only temporary workflow/canary records created by the approved test; exact cleanup method BLOCKED_SOURCE pending the original design."
    ```
    
    ### 4.8 Evidence and lifecycle
    
    Five-piece evidence contract as in §3.7, with piece 4 = real multi-step/tool-routed workflow execution with schema, parameter, completion, and fallback assertions (PENDING — raw live probe and trace evidence). Lifecycle as in §3.6; `readiness: BLOCKED_SOURCE`. Blocked items:
    
    - Original SET4_DESIGNS.md implementation body, affected files, and sizing
    - Exact workflow schema, request fixture, and parameter assertions
    - Full owner/service mapping for TASK-WF-004 and TASK-WF-005
    
    ---
    
    ## 5. TASK-INF-NEW-002 — Inference core chat/completion serving with truthful provider attribution
    
    ### 5.1 Identity
    
    ```
    task_id: TASK-INF-NEW-002
    task_id_status: PROPOSAL_ONLY
    proposed_sequence_number: "002"
    title: "Inference core chat/completion serving with truthful provider attribution"
    legacy_id: TASK-INF-001
    legacy_source_ids: [TASK-INF-001]
    original_status: IN_PROGRESS
    legacy_board_owner: claude
    legacy_board_title: "Audit both Oracle VMs and service/resource posture"
    relabelled_design_title: "Core Inference chat/completion routing and serving"
    source_design_file: "SET4_DESIGNS.md"
    source_design_file_access: BLOCKED_SOURCE
    source_record_url: "BLOCKED_SOURCE — canonical original design/board URL unavailable"
    source_board_state: IN_PROGRESS
    recreation_batch: SET4-TIER1-RELABEL
    source_snapshot_hash: "BLOCKED_SOURCE — Muse must attach the exact classification/source snapshot hash"
    schema_version: "TASK-STANDARD-v1.1 + RE_LABEL overlay"
    record_disposition: ACTIVE_RECREATE
    record_purpose: RE_LABEL
    relabelled_from: TASK-INF-001
    duplicate_of: null
    supersedes: null
    created_at: "2026-12-04"
    ```
    
    Lineage: `relabelled_from: TASK-INF-001`; classification reason as in §3.2; `old_board_record_retained: true`; old board record disposition: "Retain TASK-INF-001 as its original Oracle VM/service-resource audit board record."; `companion_reproof_task_id: TASK-RP-INF-001`; companion purpose: "Re-prove the original TASK-INF-001 board-row behaviour: audit both Oracle VMs and their service/resource posture."; `implementation_design_identity: "New TASK-INF-NEW-002"`; `identity_status: "PROPOSAL_ONLY — live collision/sequence check required"`.
    
    **Identity distinction (must be stated in the filed record):** The original board export describes TASK-INF-001 as "Audit both Oracle VMs and service/resource posture." That is not the implementation design being moved. The new task covers the core Inference chat/completion behaviour from the Set 4 design brief. The audit behaviour remains with the old ID and its proposed companion re-proof record.
    
    **Source to recover from:** Full design body — SOURCE_NOT_IDENTIFIED (see §1). The design lives in `SET4_DESIGNS.md`; no conversation, document location, URL or snapshot identifying where that file lives is given in the pack. Brief-level behaviour only is available from `Pasted text(20261203-151113).txt`; old ID/status/owner/title from `board_export_inference.md`.
    
    ### 5.2 Ownership
    
    Lane: INFERENCE. Affected agents: INFERENCE. Component: "Core chat/completion gateway, provider routing, response attribution, and error handling". Task type: implementation. Priority: P1. Author: "ChatGPT — Systems & Evidence Architect". Worker queue: "inference". Assigned worker: "". Target host: FRIDAY-Server.
    
    ### 5.3 Problem, impact, outcome
    
    **Problem statement:** The core Inference gateway must route and serve chat/completion requests with accurate model/provider attribution and clean error handling. A response alone does not prove that it came from the expected route or that the gateway reports the actual provider/model used.
    
    **User impact:** Callers can receive an answer with misleading provider attribution, fail to distinguish a real completion from an invalid fallback, or receive raw provider failures rather than a clean gateway-level error.
    
    **Desired outcome:** The core live completion path returns valid completion content, truthful routing metadata, and controlled error outcomes that match the real provider execution.
    
    **Original claim:** "Inference routes and serves core chat/completion requests reliably with accurate model/provider attribution and clean error handling."
    
    **Canonical claim:** When a caller submits a valid chat/completion request to the live Inference gateway with an explicit or policy-selected model/provider route, the system must execute the request through an eligible provider and return the completion with accurate model/provider attribution and clean, contract-compliant error handling, satisfying the request/response and attribution assertions, without silently misreporting the serving provider or leaking raw provider failures.
    
    **Claim status:** SOURCE_SUPPORTED_AT_BRIEF_LEVEL. The core behaviour is present in the accessible Set 4 brief. Exact endpoint/schema details, provider eligibility rules, response attribution fields, and the original test matrix must be checked against SET4_DESIGNS.md before implementation acceptance.
    
    **Scope in:** Real chat/completion requests through Inference; provider/model routing for the submitted request; actual completion content and completion outcome; accurate model/provider attribution; clean handling of provider/gateway failures; real end-to-end behaviour on FRIDAY-Server.
    
    **Scope out:** Re-proof of the old Oracle VM/service-resource audit board row; re-implementation of adaptive-routing policy outside the relevant gateway contract; any claim that the service is reliable based solely on a health response; mock-provider responses as proof of production provider routing; exposing provider credentials or raw provider exceptions to callers.
    
    **Expected deliverables:** Core chat/completion implementation under the new ID; request/response and routing attribution tests; provider-failure/error-path tests; deployment on FRIDAY-Server; live completion probe and five-piece evidence pack.
    
    ### 5.4 Dependencies — what must be recovered
    
    | Dependency | Owning lane/resource | Required state and exact prerequisite | Independence |
    |---|---|---|---|
    | FRIDAY-Server Inference runtime | INFERENCE / FRIDAY-Server:8001 | The target runtime and live request entrypoint must be available for integration and production proof | Independent deployment prerequisite |
    | Provider credentials | INFERENCE / configured provider integrations | Required provider credentials must be available to the service in the approved secret mechanism | The task consumes existing authorised credentials; it must not expose or invent them |
    
    `dependency_status: PARTIAL_SOURCE` — the original brief names the runtime and provider credentials. Exact provider list, secret references, required authentication scope, and endpoint contract are BLOCKED_SOURCE pending the original design and current service configuration.
    
    ### 5.5 Sizing and execution — what must be recovered
    
    ```
    estimated_worker_hours: BLOCKED_SOURCE
    size_band: BLOCKED_SOURCE
    sizing_rationale: "Must be copied from the original TASK-INF-001 design in SET4_DESIGNS.md. The complete design body is unavailable, so no replacement estimate is supplied."
    affected_files_or_services: "BLOCKED_SOURCE — exact file/service list must be copied from SET4_DESIGNS.md"
    risk_level: HIGH
    ```
    
    **Implementation approach (recover, then follow):** Recover the original design's implementation scope and exact file/service list; confirm the existing Inference request and response contract; implement/retain the core live chat/completion route and provider attribution according to the design; validate successful completion and controlled error behaviour using approved provider cases; deploy to FRIDAY-Server and prove real provider execution.
    
    **Test fixtures — status BLOCKED_SOURCE; all of the following must be recovered, none invented:**
    
    - Original successful chat/completion input fixture.
    - Expected response schema and attribution fields.
    - Provider-routing matrix.
    - Approved failure/error fixtures and expected gateway outcomes.
    
    **Resource requirements:** FRIDAY-Server Inference service on `:8001`; approved provider credentials; access to routing/response traces and sanitised provider result metadata.
    
    **Rollback plan:** Use the approved repository and FRIDAY-Server deployment rollback procedure; restore the last known good Inference gateway revision if routing or completion behaviour regresses; exact rollback command and operational runbook: BLOCKED_SOURCE pending SET4_DESIGNS.md and the current service deployment procedure.
    
    ### 5.6 Acceptance criteria
    
    **AC-1 — Real chat/completion request is served.** Given: The Inference service is running on FRIDAY-Server and the approved provider credentials are available. When: The verifier submits a valid chat/completion request through the real gateway entrypoint. Then: Inference returns a valid completion response according to the gateway contract. Measurable assertion: The response satisfies the required response schema and contains the expected application-level completion outcome. Evidence to capture: Sanitised request and response, request ID, route trace, provider result reference. Failure condition: The request is not served by a real provider, the response violates the contract, or only a health/process result is available.
    
    **AC-2 — Model/provider attribution is truthful.** Given: AC-1 has produced a real completion and the route/provider trace is available. When: The verifier compares the caller-facing attribution with the actual selected and serving model/provider. Then: The response and its trace accurately identify the real model/provider used under the deployed attribution contract. Measurable assertion: Every required attribution field matches the corresponding live route/provider receipt. Evidence to capture: Caller-facing attribution, selected route, serving provider/model receipt, and correlation ID. Failure condition: Attribution is missing, contradictory, stale, or claims a provider/model that did not serve the request.
    
    **AC-3 — Provider failures are handled cleanly.** Given: The approved provider failure cases and expected gateway error/fallback contract are available. When: A real request traverses the gateway under an approved provider failure condition. Then: Inference returns the defined safe fallback or clean terminal error. Measurable assertion: Each source-defined failure case has an attributable caller-visible outcome; raw provider exceptions and secret material are not exposed. Evidence to capture: Failure fixture ID, provider/gateway trace, caller-visible status/body, fallback attribution where applicable. Failure condition: The gateway leaks raw provider errors, silently reports success without a completion, or fails to produce the required terminal outcome.
    
    ### 5.7 Live proof route
    
    ```
    proof_route_id: INF-NEW-002-LIVE-01
    proof_mode: PRODUCTION_LIVE
    target_server: FRIDAY-Server
    target_service: "Inference core chat/completion gateway on :8001"
    target_environment: production
    entrypoint: "The real Inference chat/completion request endpoint; exact route and payload schema to be carried over from SET4_DESIGNS.md"
    trigger: "Submit an approved real completion request, inspect provider/model attribution, then exercise the approved failure/error case"
    input_fixture: "BLOCKED_SOURCE — exact original request, response schema, provider matrix, and failure fixtures"
    expected_observable_result: "Valid completion with truthful actual model/provider attribution, plus clean contract-compliant error/fallback behaviour on the defined failure case"
    verification_method: "Correlate caller request/response with live routing and provider receipts; validate attribution and error contract"
    evidence_destination: "SET4/RELABEL/TASK-INF-NEW-002/"
    safety_constraints:
      - "No mocked provider response as live proof."
      - "No provider credentials or raw secrets in logs/evidence."
      - "No false-success response where the provider did not complete the request."
      - "Use only approved bounded request/failure fixtures."
    cleanup_procedure: "No persistent test state should remain; redact sensitive request/provider data and retain only the approved evidence trace."
    ```
    
    ### 5.8 Evidence and lifecycle
    
    Five-piece evidence contract as in §3.7, with piece 3 = FRIDAY-Server deployment receipt binding the deployed Inference build to the merged SHA, and piece 4 = real chat/completion execution, actual provider attribution, and approved clean error-handling case (PENDING — raw live request/response and provider trace). Lifecycle as in §3.6; `readiness: BLOCKED_SOURCE`. Blocked items:
    
    - Original SET4_DESIGNS.md implementation body, affected files, and sizing
    - Exact gateway endpoint and request/response schema
    - Provider routing/attribution field contract
    - Approved provider failure fixtures and expected outcomes
    
    ---
    
    ## 6. TASK-INF-NEW-003 — Inference Wave 5 routing and execution under live load
    
    ### 6.1 Identity
    
    ```
    task_id: TASK-INF-NEW-003
    task_id_status: PROPOSAL_ONLY
    proposed_sequence_number: "003"
    title: "Inference Wave 5 routing and execution under live load"
    legacy_id: TASK-INF-003-W5
    legacy_source_ids: [TASK-INF-003-W5]
    original_status: IN_REVIEW
    legacy_board_owner: muse_ai
    legacy_board_title: "Wave 5: Inference key-pool health monitor — per-key live/dead/exhausted probing, third-party pool separate, fingerprints only"
    relabelled_design_title: "Wave 5 Inference routing and execution standard under live load"
    source_design_file: "SET4_DESIGNS.md"
    source_design_file_access: BLOCKED_SOURCE
    source_record_url: "BLOCKED_SOURCE — canonical original design/board URL unavailable"
    source_board_state: IN_REVIEW
    recreation_batch: SET4-TIER1-RELABEL
    source_snapshot_hash: "BLOCKED_SOURCE — Muse must attach the exact classification/source snapshot hash"
    schema_version: "TASK-STANDARD-v1.1 + RE_LABEL overlay"
    record_disposition: ACTIVE_RECREATE
    record_purpose: RE_LABEL
    relabelled_from: TASK-INF-003-W5
    duplicate_of: null
    supersedes: null
    created_at: "2026-12-04"
    ```
    
    Lineage: `relabelled_from: TASK-INF-003-W5`; classification reason as in §3.2; `old_board_record_retained: true`; old board record disposition: "Retain TASK-INF-003-W5 as the original Wave 5 key-pool health-monitor board record."; `companion_reproof_task_id: TASK-RP-INF-003-W5`; companion purpose: "Re-prove the original TASK-INF-003-W5 board-row behaviour: per-key live/dead/exhausted probing, separation of the third-party pool, and fingerprints-only identity."; `implementation_design_identity: "New TASK-INF-NEW-003"`; `identity_status: "PROPOSAL_ONLY — live collision/sequence check required"`.
    
    **Identity distinction (must be stated in the filed record):** The existing board title for TASK-INF-003-W5 is a Wave 5 key-pool health monitor. The implementation design being re-labelled is the Wave 5 routing and execution design under live load. These are distinct objectives. The companion re-proof record covers the former; the new ID carries the latter.
    
    **Source to recover from:** Full design body — SOURCE_NOT_IDENTIFIED (see §1). The design lives in `SET4_DESIGNS.md`; no conversation, document location, URL or snapshot identifying where that file lives is given in the pack. Brief-level behaviour only is available from `Pasted text(20261203-151113).txt`; old ID/status/owner/title from `board_export_inference.md`.
    
    ### 6.2 Ownership
    
    Lane: INFERENCE. Affected agents: INFERENCE. Component: "Wave 5 routing and live execution path". Task type: implementation. Priority: P1. Author: "ChatGPT — Systems & Evidence Architect". Worker queue: "inference". Assigned worker: "". Target host: FRIDAY-Server.
    
    ### 6.3 Problem, impact, outcome
    
    **Problem statement:** The Wave 5 Inference routing and execution behaviour must meet its applicable standard under live load, with observable completion behaviour and latency telemetry. A route-selection unit test or synthetic-only benchmark does not establish that real Inference traffic is routed and completed correctly under the Wave 5 live conditions.
    
    **User impact:** Requests can be routed incorrectly, fail to complete, or appear successful without usable latency/completion evidence under the intended live conditions.
    
    **Desired outcome:** Execute the original Wave 5 live probe through Inference, establish its routing and completion behaviour, and capture the corresponding latency telemetry against the approved Wave 5 criteria.
    
    **Original claim:** "Inference meets its Wave 5 routing and execution standard under live load with observable latency and completion behaviour."
    
    **Canonical claim:** When Inference processes the approved Wave 5 request set under the Wave 5 live-load conditions, the system must route and execute those requests according to the approved routing standard and produce valid completion outcomes with attributable latency telemetry, satisfying the Wave 5 routing, completion, and latency assertions, without silently misrouting requests or reporting incomplete executions as successful.
    
    **Claim status:** SOURCE_SUPPORTED_AT_BRIEF_LEVEL. The high-level behaviour is available in the original Set 4 brief. The exact load profile, request population, routing oracle, latency thresholds, and completion acceptance rules remain BLOCKED_SOURCE until the full original design and Wave 5 standard are recovered.
    
    **Scope in:** Wave 5 Inference routing and execution behaviour; approved Wave 5 live request/probe population; real execution and completion outcome; observable latency telemetry; comparison against the approved Wave 5 routing/execution standard.
    
    **Scope out:** The old board row's per-key live/dead/exhausted health monitor, which remains under TASK-INF-003-W5 and is covered by TASK-RP-INF-003-W5; replacing or redefining the adaptive-routing policy; inventing a load profile, latency threshold, or expected model-selection result; using synthetic-only execution as the final live proof; claiming completion quality from latency alone.
    
    **Expected deliverables:** Wave 5 implementation changes under the new task identity; tests for routing and execution behaviour against the approved Wave 5 contract; live-load probe definition and results; completion and latency telemetry; deployment on FRIDAY-Server; raw live behavioural probe and five-piece evidence pack.
    
    ### 6.4 Dependencies — what must be recovered
    
    | Dependency | Owning lane/resource | Required state and exact prerequisite | Independence |
    |---|---|---|---|
    | TASK-INF-016 | INFERENCE / FRIDAY-Server:8001 | The current adaptive-routing policy must be available and its expected model/tier decisions must be used where relevant to the Wave 5 routing standard | This task consumes the routing policy; it does not replace or redefine it |
    | TASK-INF-CANON-01 | INFERENCE / FRIDAY-Server:8001 | The canonical Inference routing/execution contract referenced by the original design must be available | This design must implement against the canonical contract rather than creating a parallel rule |
    
    `dependency_status: BLOCKED_SOURCE_FOR_CANONICAL_DETAIL` — dependency IDs are present in the Set 4 brief. The full prerequisite state, canonical contract details, and exact Wave 5 live-load conditions must be recovered from their source records and the original design.
    
    ### 6.5 Sizing and execution — what must be recovered
    
    ```
    estimated_worker_hours: BLOCKED_SOURCE
    size_band: BLOCKED_SOURCE
    sizing_rationale: "Must be carried over from the original TASK-INF-003-W5 design in SET4_DESIGNS.md. The full original design and estimate are not accessible here."
    affected_files_or_services: "BLOCKED_SOURCE — copy exact original design list from SET4_DESIGNS.md"
    risk_level: HIGH
    ```
    
    **Implementation approach (recover, then follow):** Recover the original Wave 5 design's implementation approach, size, and affected-file list; read TASK-INF-016 and TASK-INF-CANON-01 and identify the Wave 5 contract they establish; recover the approved Wave 5 request population and live-load profile; implement the routing/execution behaviour under the original approved design; measure live completion outcomes and latency against the recovered Wave 5 criteria.
    
    **Test fixtures — status BLOCKED_SOURCE; all of the following must be recovered, none invented:**
    
    - Wave 5 request population and fixture definitions.
    - Approved live-load profile and concurrency/request cadence.
    - Routing oracle and expected selection/result per case.
    - Approved latency thresholds and measurement method.
    - Completion success/failure criteria.
    
    **Resource requirements:** FRIDAY-Server Inference service on `:8001`; access to TASK-INF-016 and TASK-INF-CANON-01; approved Wave 5 live-load fixture and latency telemetry; safe production test window and bounded canary traffic.
    
    **Rollback plan:** Use the approved repository and FRIDAY-Server deployment rollback procedure; restore the prior known-good routing/execution revision if the change causes routing or completion regressions; stop the live-load probe if it affects unrelated production callers or exceeds the approved load boundary; exact rollback command and runbook: BLOCKED_SOURCE pending the original design and service deployment procedure.
    
    ### 6.6 Acceptance criteria
    
    **AC-1 — Routing follows the Wave 5 standard.** Given: The approved Wave 5 case set, routing oracle, and applicable TASK-INF-016/TASK-INF-CANON-01 contracts are available. When: Each approved Wave 5 request is submitted through the live Inference routing path. Then: The selected route/model/tier matches the expected Wave 5 routing result for that case. Measurable assertion: Every case in the recovered Wave 5 routing matrix has an attributable route result and comparison outcome; no unapproved route is accepted. Evidence to capture: Case ID, input fixture, expected route, actual route, request trace, comparison result. Failure condition: Any case is silently misrouted, lacks an attributable routing result, or is judged against an invented expectation.
    
    **AC-2 — Live executions produce valid completion outcomes.** Given: The approved Wave 5 live execution fixtures and completion criteria are available. When: The Wave 5 request set is executed through the real Inference service under the approved live-load profile. Then: Each request produces the valid completion or explicit terminal outcome specified by the Wave 5 contract. Measurable assertion: All requests have attributable terminal outcomes; every result marked successful satisfies the recovered completion contract. Evidence to capture: Request/correlation IDs, completion outcomes, response validation, and failure/terminal-state records. Failure condition: Any request is silently dropped, falsely reported as complete, or has no attributable terminal outcome.
    
    **AC-3 — Latency telemetry is observable and evaluated.** Given: The approved Wave 5 latency measurement method and thresholds have been recovered. When: The live execution probe runs and captures per-request latency. Then: The required latency telemetry is attributable to the Wave 5 requests and is evaluated against the approved criteria. Measurable assertion: Every request included in the Wave 5 latency population has a valid measurement and a PASS/FAIL comparison against its applicable approved limit. Evidence to capture: Measurement method/version, request population, per-request latency, aggregate result, and comparison to approved thresholds. Failure condition: Measurements are absent, not attributable, collected from synthetic-only runs, or compared against an invented threshold.
    
    ### 6.7 Live proof route
    
    ```
    proof_route_id: INF-NEW-003-LIVE-01
    proof_mode: PRODUCTION_LIVE
    target_server: FRIDAY-Server
    target_service: "Inference Wave 5 routing and execution path on :8001"
    target_environment: production
    entrypoint: "The real Inference routing/completion path exercised by the Wave 5 live probe; exact route details BLOCKED_SOURCE pending SET4_DESIGNS.md"
    trigger: "Run the approved Wave 5 request population through the live routing/execution path under the approved load profile"
    input_fixture: "BLOCKED_SOURCE — exact Wave 5 fixture set, live-load profile, routing oracle, latency limits, and completion acceptance contract"
    expected_observable_result: "Wave 5 requests follow their approved route, complete with valid terminal outcomes, and emit attributable latency telemetry meeting the approved criteria"
    verification_method: "Correlate each live request with its expected route, actual route, completion result, and latency measurement; compare with the recovered Wave 5 standard"
    evidence_destination: "SET4/RELABEL/TASK-INF-NEW-003/"
    safety_constraints:
      - "No invented load profile or latency threshold."
      - "Run only within the approved production load boundary."
      - "No health-only or synthetic-only proof."
      - "Stop if the probe degrades unrelated production traffic."
    cleanup_procedure: "Stop the bounded live-load probe after the approved population is complete; remove temporary canary artefacts only; retain telemetry and traces for evidence."
    ```
    
    ### 6.8 Evidence and lifecycle
    
    Five-piece evidence contract as in §3.7, with piece 4 = live Wave 5 routing, completion, and latency results against the approved Wave 5 population and standards (PENDING — raw live probe and telemetry), and piece 5 = named non-author verdict reviewing the source criteria, merged SHA, CI, deployment, and live evidence. Lifecycle as in §3.6; `readiness: BLOCKED_SOURCE`. Blocked items:
    
    - Original SET4_DESIGNS.md implementation body, affected files, and sizing
    - Wave 5 live-load profile and approved request population
    - Routing oracle, completion criteria, and latency thresholds
    - Full TASK-INF-CANON-01 contract and prerequisite details
    
    ---
    
    ## 7. TASK-INF-NEW-004 — Inference token, budget, and context bounds for long/heavy prompts
    
    ### 7.1 Identity
    
    ```
    task_id: TASK-INF-NEW-004
    task_id_status: PROPOSAL_ONLY
    proposed_sequence_number: "004"
    title: "Inference token, budget, and context bounds for long/heavy prompts"
    legacy_id: TASK-INF-005
    legacy_source_ids: [TASK-INF-005]
    original_status: DEPLOYED
    legacy_board_owner: muse_ai
    legacy_board_title: "Inference model quality benchmark: fixed test set scored across the verified catalogue"
    relabelled_design_title: "Accurate token/budget/context bounds for long and heavy Inference prompts"
    source_design_file: "SET4_DESIGNS.md"
    source_design_file_access: BLOCKED_SOURCE
    source_record_url: "BLOCKED_SOURCE — canonical original design/board URL unavailable"
    source_board_state: DEPLOYED
    recreation_batch: SET4-TIER1-RELABEL
    source_snapshot_hash: "BLOCKED_SOURCE — Muse must attach the exact classification/source snapshot hash"
    schema_version: "TASK-STANDARD-v1.1 + RE_LABEL overlay"
    record_disposition: ACTIVE_RECREATE
    record_purpose: RE_LABEL
    relabelled_from: TASK-INF-005
    duplicate_of: null
    supersedes: null
    created_at: "2026-12-04"
    ```
    
    Lineage: `relabelled_from: TASK-INF-005`; classification reason as in §3.2; `old_board_record_retained: true`; old board record disposition: "Retain TASK-INF-005 as the original model-quality benchmark board record."; `companion_reproof_task_id: TASK-RP-INF-005`; companion purpose: "Re-prove the original TASK-INF-005 board-row behaviour: fixed test-set model quality benchmarking across the verified catalogue."; `implementation_design_identity: "New TASK-INF-NEW-004"`; `identity_status: "PROPOSAL_ONLY — live collision/sequence check required"`.
    
    **Identity distinction (must be stated in the filed record):** The old board record TASK-INF-005 describes a fixed test-set model quality benchmark across the verified catalogue. The implementation design being re-labelled concerns token, budget, and context bounds for long/heavy prompts. The old benchmark row remains attached to its own ID and companion re-proof proposal.
    
    **Source to recover from:** Full design body — SOURCE_NOT_IDENTIFIED (see §1). The design lives in `SET4_DESIGNS.md`; no conversation, document location, URL or snapshot identifying where that file lives is given in the pack. Brief-level behaviour only is available from `Pasted text(20261203-151113).txt`; old ID/status/owner/title from `board_export_inference.md`.
    
    ### 7.2 Ownership
    
    Lane: INFERENCE. Affected agents: INFERENCE. Component: "Token accounting, caller-visible output budgets, context-fit enforcement, and resource bounds". Task type: implementation. Priority: P1. Author: "ChatGPT — Systems & Evidence Architect". Worker queue: "inference". Assigned worker: "". Target host: FRIDAY-Server.
    
    ### 7.3 Problem, impact, outcome
    
    **Problem statement:** Inference must enforce token, budget, and context bounds accurately for long or heavy prompts. The relevant failure classes include silent truncation below the caller's requested budget and excessive latency or memory consumption. A short prompt test does not demonstrate correct behaviour near the relevant budget/context boundaries.
    
    **User impact:** A caller can receive an unexpectedly truncated completion, request a context that cannot fit the selected model, or trigger excessive resource use without a clear disclosure.
    
    **Desired outcome:** Real bounded long/heavy requests must be checked against the caller's token/budget settings and the selected model's declared context limits. The service must either execute within the applicable bounds or explicitly disclose a limit/overflow outcome.
    
    **Original claim:** "Inference enforces token/budget/context bounds accurately so long or heavy prompts neither silently truncate nor blow out latency/memory."
    
    **Canonical claim:** When Inference receives an approved long or heavy request with an explicit caller budget and a declared model context limit, the system must enforce the applicable token and context bounds and report the actual completion/resource outcome, satisfying the approved budget, context, truncation, latency, and memory assertions, without silently shortening the caller-visible completion or exceeding the approved resource limits.
    
    **Claim status:** SOURCE_SUPPORTED_AT_BRIEF_LEVEL. The behaviour is present in the original Set 4 brief. The exact numeric budgets, context-boundary fixtures, latency/memory limits, tokenizer contract, and truncation disclosure schema are not accessible and remain BLOCKED_SOURCE.
    
    **Scope in:** Token/budget accounting for long/heavy requests; caller-requested visible completion budget; context-fit checks for the selected model; explicit overflow/no-fit handling; truncation detection/disclosure; observable latency and memory behaviour for the approved request set.
    
    **Scope out:** Re-proof of the old fixed test-set model-quality benchmark; inventing context windows, output budgets, latency ceilings, or memory thresholds; changing provider-specific maximums without source requirements; treating a successful HTTP response as proof of correct token accounting; claiming that model quality has been established by this budget/context task.
    
    **Expected deliverables:** Implementation under TASK-INF-NEW-004; boundary tests for token, output-budget, and context checks; real long/heavy request tests; explicit truncation/overflow outcome handling; observable latency and memory evidence; deployment to FRIDAY-Server and a complete five-piece evidence pack.
    
    ### 7.4 Dependencies — what must be recovered
    
    | Dependency | Owning lane/resource | Required state and exact prerequisite | Independence |
    |---|---|---|---|
    | TASK-INF-013 | INFERENCE / FRIDAY-Server:8001 | The model='auto' route must avoid silently applying the 60-token fast-lane default so the caller's explicit budget can be tested through the actual selection path | This record consumes the corrected auto-route behaviour; it does not redefine it |
    | TASK-INF-CANON-01 | INFERENCE / FRIDAY-Server:8001 | The canonical token/context/budget rules referenced by the original design must be available before implementing the acceptance boundaries | This implementation must align to the canonical rules rather than introducing an independent policy |
    
    `dependency_status: BLOCKED_SOURCE_FOR_BOUNDARY_VALUES` — dependency IDs are in the original brief. Exact required states, numeric thresholds, tokenizer version, and canonical boundary rules must be recovered from the source task records and SET4_DESIGNS.md.
    
    ### 7.5 Sizing and execution — what must be recovered
    
    ```
    estimated_worker_hours: BLOCKED_SOURCE
    size_band: BLOCKED_SOURCE
    sizing_rationale: "Must be carried over from the original TASK-INF-005 design in SET4_DESIGNS.md. The full implementation design and size are unavailable here."
    affected_files_or_services: "BLOCKED_SOURCE — copy exact original design list from SET4_DESIGNS.md"
    risk_level: HIGH
    ```
    
    **Implementation approach (recover, then follow):** Recover the original implementation plan and affected-file list; recover the approved token, output-budget, context, latency, and memory rules; verify the TASK-INF-013 and TASK-INF-CANON-01 prerequisites; implement the token/context/budget enforcement and explicit limit outcomes specified by the original design; test bounded long/heavy requests through real Inference generation; capture token usage, visible completion, truncation/overflow status, latency, and memory observations.
    
    **Test fixtures — status BLOCKED_SOURCE; all of the following must be recovered, none invented:**
    
    - Original long/heavy request fixtures.
    - Approved caller-visible output-budget values.
    - Tokenizer identity and token-counting rules.
    - Approved model context-window fixture/metadata.
    - Latency and memory acceptance thresholds.
    - Expected truncation/overflow disclosure schema.
    
    **Resource requirements:** FRIDAY-Server Inference service on `:8001`; access to TASK-INF-013 and TASK-INF-CANON-01; approved provider/model for bounded live completion tests; ability to observe token usage, completion metadata, latency, and memory.
    
    **Rollback plan:** Use the approved repository and FRIDAY-Server deployment rollback procedure; restore the last known good budget/context behaviour if the implementation causes truncation, routing, or resource regressions; keep all live requests within approved resource boundaries; exact rollback command and service runbook: BLOCKED_SOURCE pending SET4_DESIGNS.md and the active deployment procedure.
    
    ### 7.6 Acceptance criteria
    
    **AC-1 — Caller budget is enforced truthfully.** Given: The approved long/heavy request fixtures and explicit caller-visible output-budget values are available. When: The verifier submits each request through live Inference with its declared budget. Then: Inference honours the applicable visible-output budget and reports the actual completion usage/outcome. Measurable assertion: The caller's requested budget is preserved in the request path; returned usage and completion metadata reconcile under the approved token-counting contract. Evidence to capture: Input budget, token-counting result, returned completion, visible-output usage, completion metadata. Failure condition: The caller's budget is silently reduced, usage is misreported, or an unexplained truncation occurs.
    
    **AC-2 — Context limits are enforced for long/heavy prompts.** Given: The deployed tokenizer and approved model context-window metadata are available. When: The verifier submits the approved prompt cases at the recovered context boundaries through the live selection/completion path. Then: Inference selects only a model that can fit the request under the applicable declared context rules, or explicitly discloses that no eligible model can fit. Measurable assertion: Each selected model's declared context limit satisfies the applicable tokenised request size; every no-fit case returns the approved overflow/limit outcome. Evidence to capture: Tokenizer identity, request token count, model context metadata, selected route, overflow result. Failure condition: An ineligible model is selected or the request overflows without explicit disclosure.
    
    **AC-3 — Truncation, latency, and memory outcomes are observable.** Given: The approved long/heavy cases and resource acceptance thresholds have been recovered. When: Those cases are executed through real Inference generation. Then: Completion truncation and resource outcomes are observable and evaluated against the approved limits. Measurable assertion: Each request has a terminal completion/truncation result, a latency measurement, and a memory/resource observation that can be compared with its source-defined limit. Evidence to capture: Raw completion/finish metadata, truncation status, latency measurements, memory observations, and threshold comparison. Failure condition: Any request is silently truncated, lacks required resource telemetry, or breaches an approved threshold without the defined safe outcome.
    
    ### 7.7 Live proof route
    
    ```
    proof_route_id: INF-NEW-004-LIVE-01
    proof_mode: PRODUCTION_LIVE
    target_server: FRIDAY-Server
    target_service: "Inference token/budget/context enforcement and completion path on :8001"
    target_environment: production
    entrypoint: "The real Inference chat/completion path with explicit caller budget and selected model/context metadata"
    trigger: "Submit the approved bounded long/heavy request set, including recovered budget/context boundary cases"
    input_fixture: "BLOCKED_SOURCE — original long/heavy fixtures, numeric budget/context values, tokenizer contract, and resource thresholds"
    expected_observable_result: "Caller budget remains truthful, context-fit selection or explicit overflow is correct, and truncation/latency/memory outcomes are observable and within approved policy"
    verification_method: "Compare caller budget, tokenised request size, selected model context, completion usage/finish metadata, latency, and memory against the recovered policy"
    evidence_destination: "SET4/RELABEL/TASK-INF-NEW-004/"
    safety_constraints:
      - "No guessed numeric limits or model context windows."
      - "Use only bounded approved live fixtures."
      - "Do not continue a request if the approved resource safety boundary is exceeded."
      - "No success claim based solely on HTTP status."
    cleanup_procedure: "Terminate the bounded probe after its approved cases; remove temporary canary artefacts only; preserve sanitised traces and resource telemetry."
    ```
    
    ### 7.8 Evidence and lifecycle
    
    Five-piece evidence contract as in §3.7, with piece 3 = FRIDAY-Server deployment receipt proving the new implementation build is live, piece 4 = real long/heavy completion probes validating caller budget, context fit/overflow, truncation, latency, and memory assertions (PENDING — raw live probe, request traces, and resource telemetry), and piece 5 = named non-author verdict on the implementation SHA, CI, deployment, live boundary tests, and resource evidence. Lifecycle as in §3.6; `readiness: BLOCKED_SOURCE`. Blocked items:
    
    - Original SET4_DESIGNS.md implementation body, affected files, and sizing
    - Approved token/budget/context numeric limits and tokenizer contract
    - Approved latency and memory thresholds
    - Exact truncation and overflow response contract
    
    ---
    
    ## 8. Consolidated register — what is recovered, what is closed
    
    | Piece | Record | Disposition | New implementation ID / companion | Sizing | Outstanding source dependency |
    |---|---|---|---|---|---|
    | 1 | Workflow contract design under TASK-WF-015-INFERENCE-001 | RE-LABEL | Proposed TASK-INF-NEW-001; companion TASK-RP-WF-015-INFERENCE-001 | BLOCKED_SOURCE | Full design body, original estimate, detailed workflow contracts/fixtures |
    | 2 | Core chat/completion design under TASK-INF-001 | RE-LABEL | Proposed TASK-INF-NEW-002; companion TASK-RP-INF-001 | BLOCKED_SOURCE | Full design body, original estimate, endpoint/schema and provider test matrix |
    | 3 | Wave 5 routing/execution design under TASK-INF-003-W5 | RE-LABEL | Proposed TASK-INF-NEW-003; companion TASK-RP-INF-003-W5 | BLOCKED_SOURCE | Full design body, original estimate, Wave 5 load profile and latency criteria |
    | 4 | Token/budget/context design under TASK-INF-005 | RE-LABEL | Proposed TASK-INF-NEW-004; companion TASK-RP-INF-005 | BLOCKED_SOURCE | Full design body, original estimate, numeric policy limits and tokenizer contract |
    | 5 | IG-INF-04 local/on-device assessment | CLOSE | CLOSED_COMPLETED_RECORD; no successor | Not applicable | None beyond preserving board history |
    | 6 | IG-INF-05 corpus disposition | CLOSE | CLOSED_COMPLETED_RECORD; no successor | Not applicable | None beyond preserving board history |
    
    ## 9. IG-INF-04 and IG-INF-05 — closed; do not reopen
    
    This recovery specification does not reopen, re-prove, re-size, or create a successor for IG-INF-04 or IG-INF-05. Both remain CLOSED_COMPLETED_RECORD. No TASK-INF-NEW-001..004 record is part of these closures; those four IDs are PROPOSAL_ONLY and are not part of the closures.
    
    **Record 5 — TASK-IG-INF-04 — "Local/on-device inference assessment and disposition."** `legacy_id: TASK-IG-INF-04`; `legacy_source_ids: [TASK-IG-INF-04]`; `original_status: DEPLOYED`; `legacy_board_owner: muse_ai`; `source_board_state: DEPLOYED`; `source_record_url: "BLOCKED_SOURCE — canonical board URL unavailable; original row is in board_export_inference.md"`; `recreation_batch: SET4-TIER1-RELABEL`; `record_disposition: CLOSED_COMPLETED_RECORD`; `record_disposition_extension: "Classification-specific completed-record closure code"`; `duplicate_of: null`; `supersedes: null`; `successor_id: null`; `companion_reproof_id: null`; `created_at: "2026-12-04"`; `schema_version: "TASK-STANDARD-v1.1 + completed-record closure extension"`; `closure_state: CLOSED`. Closure note: Close TASK-IG-INF-04 as CLOSED_COMPLETED_RECORD. This is a completed one-time assessment and disposition, not an outstanding implementation objective: the source board history records that the server-side local-inference rung was not viable because of RAM constraints; the owner-hardware rung had already shipped through the local provider and IG-INF-02; Strata and Kaggle were rejected as recorded in the card; and the Needle pilot recorded 6/6 routing with two design constraints and a client-side fast-path specification. Preserve the original assessment and its recorded conclusions in the board history. No successor implementation task is created, no companion re-proof is required, and no further evidence is owed beyond the existing board history. Closure: reason: "Completed one-time local/on-device inference assessment and disposition."; completed findings: "Server-side local inference rung assessed as not viable because of RAM."; "Owner-hardware rung already shipped through local provider + IG-INF-02."; "Strata and Kaggle rejected per the original card."; "Needle pilot recorded 6/6 routing, two design constraints, and a client-side fast-path specification."; `successor_id: null`; `reproof_required: false`; `additional_evidence_owed: false`; `evidence_boundary: "Existing board history is the complete retained evidence obligation for this completed assessment."`; `decision_maker: "Set 4 identity classification / programme owner"`; `decision_timestamp: "2026-12-04"`; `archive_action: "Preserve the original record and its history; do not delete or rewrite it."`
    
    **Record 6 — TASK-IG-INF-05 — "Corpus disposition — free-token cluster, subscription pooling, and reference-only options."** `legacy_id: TASK-IG-INF-05`; `legacy_source_ids: [TASK-IG-INF-05]`; `original_status: DEPLOYED`; `legacy_board_owner: muse_ai`; `source_board_state: DEPLOYED`; `source_record_url: "BLOCKED_SOURCE — canonical board URL unavailable; original row is in board_export_inference.md"`; `recreation_batch: SET4-TIER1-RELABEL`; `record_disposition: CLOSED_COMPLETED_RECORD`; `record_disposition_extension: "Classification-specific completed-record closure code"`; `duplicate_of: null`; `supersedes: null`; `successor_id: null`; `companion_reproof_id: null`; `created_at: "2026-12-04"`; `schema_version: "TASK-STANDARD-v1.1 + completed-record closure extension"`; `closure_state: CLOSED`. Closure note: Close TASK-IG-INF-05 as CLOSED_COMPLETED_RECORD. This is a completed one-time corpus disposition record, not an outstanding implementation task: the source history records that the free-token cluster was checked and none was wired; subscription pooling was not adopted; seven already-implemented items were verified against code; and FreeLLMAPI and OmniRoute were retained as reference-only options. Preserve those findings and the rationale in the original board history. No successor implementation task is created, no companion re-proof is required, and no further evidence is owed beyond the existing board history. Closure: reason: "Completed one-time corpus assessment and disposition."; completed findings: "Free-token cluster checked; none wired."; "Subscription pooling not adopted."; "Seven already-implemented items verified against code."; "FreeLLMAPI and OmniRoute retained as reference-only."; `successor_id: null`; `reproof_required: false`; `additional_evidence_owed: false`; `evidence_boundary: "Existing board history is the complete retained evidence obligation for this completed disposition."`; `decision_maker: "Set 4 identity classification / programme owner"`; `decision_timestamp: "2026-12-04"`; `archive_action: "Preserve the original record and its history; do not delete or rewrite it."`
    
    **Validation already recorded for the closures (do not re-run as recovery):** (a) Structural validation — both Record 5 and Record 6 YAML blocks were extracted from the filed pack and parsed with `yaml.safe_load` — BOTH PARSE CLEAN, with required fields present in both: `task_id`, `title`, `legacy_id`, `legacy_source_ids`, `original_status` (DEPLOYED), `source_board_state` (DEPLOYED), `recreation_batch` (SET4-TIER1-RELABEL), `record_disposition` (CLOSED_COMPLETED_RECORD), `created_at` ("2026-12-04"), `schema_version` ("TASK-STANDARD-v1.1 + completed-record closure extension"), `closure_state` (CLOSED), `successor_id` (null), `companion_reproof_id` (null). (b) Live collision check — TASK-IG-INF-04 and TASK-IG-INF-05 both exist in UNIVERSAL_TASKS.yaml as DEPLOYED board records (Set 4 batch list, lines ~7879/7884; the IG-INF-04 reason and IG-INF-05 reason in the board match the closure notes' findings verbatim). The closures introduce NO new IDs, so no collision arises. TASK-IG-INF-04 also appears a second time in the file as a full record entry (line ~14772, "Integrate IG-INF-04 with truthful output semantics", INFERENCE, FRIDAY-Server) — a pre-existing board structure matter, not a collision introduced by these closures; the closure disposition applies to the board record. Filing status: both closures are READY. Applying the disposition to the board (flipping the existing records to CLOSED_COMPLETED_RECORD) rides a future board update; this filing records the dispositions.
    
    ## 10. Gate procedure to apply when the recovered designs are filed
    
    Apply this procedure, in order, to each filed TASK-INF-NEW-001..004 record. A record passes only when every step passes. A failure at any step returns the record to BLOCKED_SOURCE or REVISE as stated; do not file it as passed, do not treat a brief-level skeleton as a recovered design, and do not reopen IG-INF-04/05 at any step.
    
    **Step 1 — Source recovery check.** Require the recovered SET4_DESIGNS.md itself, or a named, verifiable replacement source identified by the owner/classification authority that supplies the same fields. Verify that the source actually contains, for that design: the complete design title; original sizing; affected files/services; fixtures; dependencies; rollback; and any design-specific acceptance-criterion details not present in the accessible Set 4 brief. If the source is still SOURCE_NOT_IDENTIFIED or BLOCKED_SOURCE, the gate verdict remains BLOCKED_SOURCE. The brief-level text in `Pasted text(20261203-151113).txt` alone does not satisfy this step.
    
    **Step 2 — Field-by-field recovery check.** For each BLOCKED_SOURCE field in §4–§7 for that design — sizing (`estimated_worker_hours`, `size_band`), `affected_files_or_services`, `test_fixtures` (every missing item listed), `source_record_url`, `source_snapshot_hash`, entrypoint / input fixture / cleanup / rollback command for its live-proof route, dependency owner/service mapping and exact prerequisites, and every numeric limit, threshold, schema, parameter inventory, routing oracle, tokenizer contract, and disclosure schema named as missing — check that the filed value is copied from the recovered source, is named and dated, and is not invented, estimated by convenience, or carried over from a companion re-proof task. Any field still BLOCKED_SOURCE, guessed, or re-estimated fails this step.
    
    **Step 3 — Live ID sequence and collision check.** Inspect the live WORK_BOARD.yaml (and UNIVERSAL_TASKS.yaml where the board records live) and check whether TASK-INF-NEW-001 through TASK-INF-NEW-004 are unused. If any proposed number is already in use, require Muse to select the next unused number and preserve the old-to-new lineage in the record. Do not overwrite an existing task. Confirm that no filed record collides with TASK-IG-INF-04, TASK-IG-INF-05, or any TASK-RP-* ID. Only after this check may `task_id_status` change from PROPOSAL_ONLY and `identity_status` from "PROPOSAL_ONLY — live collision/sequence check required".
    
    **Step 4 — Identity and lineage check.** Verify the §3.2 identity block is complete and exact; that the old board record is retained under its original ID, status, and history with its original board-row behaviour; that the implementation design is carried only under the new ID; that the companion re-proof ID and purpose are stated but the companion record itself is not merged into the implementation record; and that `duplicate_of` and `supersedes` are null. Any conflation of the old row's claim with the new design's claim fails this step.
    
    **Step 5 — Lineage/source reference check.** Verify that every BLOCKED_SOURCE URL and source snapshot hash has been replaced with a canonical reference and the exact identity-classification snapshot, and that the source design file is cited as the recovered SET4_DESIGNS.md with its location. A filed record that still carries "BLOCKED_SOURCE — canonical original design/board URL unavailable" or a BLOCKED_SOURCE snapshot hash fails this step.
    
    **Step 6 — Sizing check.** Verify sizing was carried forward from the original design, not re-estimated. Compare `estimated_worker_hours` and `size_band` against the recovered original; if the original cannot be recovered, the estimate and size remain blocked until the owner/classification authority resolves the source gap. A newly invented estimate fails this step.
    
    **Step 7 — Acceptance-criteria check.** Verify AC-1 to AC-3 for that design are present in Given / When / Then form with a measurable assertion, evidence to capture, and failure condition, exactly as specified in §4.6, §5.6, §6.6 or §7.6, with every source-named field, case, parameter, threshold, or limit filled from the recovered source. A criterion whose assertion depends on an invented expectation, threshold, load profile, context window, budget, or routing oracle fails this step. A criterion provable only by a mock, a health response, a synthetic-only run, or an HTTP status fails this step.
    
    **Step 8 — Structural validation.** Extract each filed YAML block and parse it (for example with `yaml.safe_load`). Require clean parsing and the presence of every required field named in §3.1–§3.3 and in the per-design identity blocks, including `task_id`, `title`, `legacy_id`, `legacy_source_ids`, `original_status`, `source_board_state`, `recreation_batch`, `record_disposition`, `record_purpose`, `created_at`, `schema_version`, `closure_state` where applicable, and the lifecycle block. No linter run is claimed in this specification; the gate must record the linter/parse run actually performed at filing.
    
    **Step 9 — Live proof and five-piece evidence check (at implementation, not at recovery filing).** At recovery filing, verify only that the live-proof route (§3.8 and the per-design route) is fully specified with its named pin (`INF-NEW-001-LIVE-01`, `INF-NEW-002-LIVE-01`, `INF-NEW-003-LIVE-01`, or `INF-NEW-004-LIVE-01`), `PRODUCTION_LIVE` mode, FRIDAY-Server `:8001` target, evidence destination `SET4/RELABEL/TASK-INF-NEW-00X/`, safety constraints, and cleanup procedure. At implementation, require all five pieces in §3.7 with exact SHA match between piece 1 and piece 2, a deployment receipt binding that SHA to FRIDAY-Server for piece 3, raw live probe evidence for piece 4, and a named non-author verdict for piece 5. Any piece PENDING at the time of a pass claim fails this step. Keep implementation evidence separate from re-proof evidence.
    
    **Step 10 — Closure non-reopening check.** Verify that filing the recovered designs does not modify, supersede, re-prove, or create a successor for TASK-IG-INF-04 or TASK-IG-INF-05; that neither closure's `successor_id`, `companion_reproof_id`, `reproof_required`, or `additional_evidence_owed` has changed; and that the original records and history are preserved and not deleted or rewritten. Any filing that touches those closures fails this step and must be withdrawn.
    
    **Step 11 — Verdict.** Record one verdict per design: PASS (all steps 1–10 pass; lifecycle and evidence then proceed under §3.6–§3.7); REVISE (state the exact changes required, by step and field, as in a gate ruling; the record returns to draft and is re-gated after the changes); or BLOCKED_SOURCE (step 1 or 2 fails; `readiness` and `design_status` remain BLOCKED_SOURCE; no implementation, sizing, or pass claim may proceed on that design until the source gap is resolved by the owner/classification authority). Record the gate date, the source actually used, the live board check actually run, and the structural validation actually run with each verdict. Do not file a design as fully source-faithful until it has passed steps 1–8.
    
    **End of specification.**