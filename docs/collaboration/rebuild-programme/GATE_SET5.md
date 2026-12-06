# GATE — Set 5 Memora designs (Gemini gate, 2026-12-03)

- Status: GATE_DELIVERED
- Gaters: Gemini lane 2 (designs 1–4, conversation "Parallel Lane Initialization", https://gemini.google.com/app/55e507330c02ac70) + Gemini lane 3 (designs 5–7, conversation "FRIDAY Parallel Lane Briefing", https://gemini.google.com/app/16ad7274ab02e421)
- Date: 2026-12-03 ~22:44–22:48 IST
- Sources: SET5_DESIGNS.md + TASK-STANDARD-v1.md (v1.1 amendments)
- Headline: **0 of 7 READY_FOR_POOL — all 7 BLOCKED_SOURCE (0 APPROVE, 0 REVISE). Nothing claimable; no hub post.**

## Provenance

- Half A (designs 5–7 + rulings) filed verbatim from the subagent-output store files `fc580e26-323c-4a59-8016-b425de37f98d-result-eea1b7a4a968.txt` (17,858 B) + `-context-1bbf0f975b06.txt` (17,253 B). The verbatim body was extracted programmatically and verified byte-identical across both files after stripping the 4-space handoff indentation (15,818 chars).
- Half B (designs 1–4 + rulings) PROVENANCE FLAG: no store file was located for this half (the subagent-output store was searched by ID and distinctive strings; only the older Set 5 design files matched). The full reply below is filed from the delivered handoff text as received, embedded in the filing task; recorded here verbatim as delivered.
- A "Limit reached · Resets 10:51 PM" banner was visible in both Gemini composers but did not block sending or generation of either reply.

## Headline table

| Task | Verdict | Checklist | READY_FOR_POOL |
|---|---|---|---|
| TASK-WF-015-MEM-R1 | BLOCKED_SOURCE | 1:P 2:F 3:P 4:P 5:P 6:P 7:F 8:P 9:P 10:P 11:U 12:P | NO |
| TASK-BRAIN-002-R1 | BLOCKED_SOURCE | 1:P 2:P 3:P 4:P 5:P 6:P 7:F 8:P 9:P 10:P 11:U 12:P | NO |
| TASK-F821-SWEEP-AGENT2-R1 | BLOCKED_SOURCE | 1:P 2:P 3:P 4:P 5:P 6:P 7:F 8:P 9:P 10:P 11:U 12:P | NO |
| TASK-MEM-005-W5-R1 | BLOCKED_SOURCE | 1:P 2:P 3:P 4:P 5:P 6:P 7:F 8:P 9:P 10:P 11:U 12:P | NO |
| TASK-MEM-008-R1 | BLOCKED_SOURCE | 1:P 2:F 3:F 4:P 5:P 6:P 7:F 8:F 9:P 10:P 11:P 12:P | NO |
| TASK-IG-WEB-03-R1 | BLOCKED_SOURCE | 1:P 2:F 3:P 4:P 5:P 6:F 7:F 8:P 9:P 10:P 11:P 12:P | NO |
| TASK-MEM-017-R1 | BLOCKED_SOURCE | 1:P 2:F 3:P 4:P 5:P 6:F 7:F 8:P 9:P 10:P 11:P 12:P | NO |

## Rulings (combined, both lanes agree)

- **TASK-MEM-008-R1 split: CONFIRMED — not claimable in any form as filed** (XL >8h unsplit, record_disposition OWNER_DECISION_REQUIRED, MEM-008 caller inventory missing). Split boundary — lane 2: (1) core memory-store/backend implementation & persistence verification on Oracle Server 1:8002 vs (2) downstream caller integration / cross-surface read-back & cleanup verification, each child with its own 3–7 falsifiable ACs + complete five-piece evidence contract. Lane 3: split by caller-group/batch (bounded 2–6h tasks by caller or functional group; BATCH_CERTIFY of 5–15 related active items on the same host with per-ID JSON receipts where applicable) + separate silent-loss repair tasks by phase. The two lanes agree on the split requirement; the boundary shape is a coordinator decision at split time.
- **TASK-IG-WEB-03-R1 target host/service: WRONG / INCOMPLETE as filed** — /api/memory/browser is a FRIDAY-owned endpoint (FRIDAY/src/friday/api/server.py, FRIDAY/tests/test_memory_browser_gate.py) backed by Memora (8002); FRIDAY.service on Oracle Server 1 is inactive (dead). Required: confirm + pin the actual target_host where FRIDAY + /api/memory/browser are deployed/active (v1.1 Amendment 2 strict enum); list both the FRIDAY browser endpoint service and Memora.service (Oracle Server 1:8002) in target_service / affected_agents.
- **Disposition-source holding verdict: CONFIRMED** — DRAFT / BLOCKED_SOURCE (READY_FOR_POOL: NO) is the right holding verdict for all 7 until a true disposition map is filed (board_export_memora.md main 8a5d0c52 lacks per-record disposition/audit-gap/duplicate-link/evidence-summary fields; connector workspace reports main 0d3e7a4e4; TASK-MEM-CANON-01..04 not discoverable).
- **Closed / merged / no-successor dispositions: ALL 6 CONFIRMED** — TASK-MEM-005 CLOSE_SUPERSEDED; TASK-P19-22 MERGE_DUPLICATE into TASK-P22-10; TASK-P22-10 CLOSE_SUPERSEDED; TASK-P22-01 CLOSE_SUPERSEDED; TASK-P11-20 BLOCKED_SOURCE (no Memora successor); TASK-P22-317 BLOCKED_SOURCE (no Memora successor). One line of reasoning each is in the verbatim gate text below.

## Half B — Gemini lane 2 gate (designs 1–4)

Rulings on (a) TASK-MEM-008-R1 Split Rule & (b) Disposition-Source Limitation

(a) TASK-MEM-008-R1 XL Split Requirement & Boundary: Under v1.1 sizing rules, any task estimated at XL (>8h) must be split into bounded sub-tasks within S (2–3h), M (3–6h), or L (6–8h) before entering the pool. Because TASK-MEM-008-R1 is not being gated in this half, no checklist or verdict is issued for it here; however, the split boundary should separate (1) the core memory-store/backend implementation & persistence verification on Oracle Server 1:8002 from (2) downstream caller integration / cross-surface read-back & cleanup verification, giving each child task its own 3–7 falsifiable acceptance criteria and its own complete five-piece evidence contract.

(b) Disposition-Source Holding Verdict (DRAFT / BLOCKED_SOURCE): Because board_export_memora.md (136 records on main 8a5d0c52) lacks per-record disposition, audit-gap, duplicate-link, and evidence-summary fields, the connector workspace reports main at 0d3e7a4e4, and TASK-MEM-CANON-01 through TASK-MEM-CANON-04 were not discoverable in the connector workspace, holding all designs in DRAFT / BLOCKED_SOURCE (READY_FOR_POOL: NO) until a true disposition map and the missing contracts/source artifacts are filed is the right holding verdict.

Design 1 — TASK-WF-015-MEM-R1

TASK ID: TASK-WF-015-MEM-R1

PRIMARY VERDICT: BLOCKED_SOURCE

CHECKLIST (12 items):

Identity/lineage: PASS

Lane/ownership: FAIL

Outcome: PASS

Claim quality: PASS

Acceptance criteria: PASS

Live-proof route: PASS

Dependencies: FAIL

Sizing: PASS

Technical safety: PASS

Lifecycle/evidence: PASS

Duplicate/dead inspection: UNKNOWN

Product value: PASS

REQUIRED MODIFICATIONS:

Dependencies / source contract | Current problem: Authoritative WF-015 workflow contract, payload/recipient rules, IN_PROGRESS ownership, and TASK-MEM-CANON-01 are missing from the workspace/connector | Required change: Retrieve and attach the authoritative WF-015 workflow spec, confirm IN_PROGRESS ownership, and locate TASK-MEM-CANON-01 before pool admission | Reason: Missing source contract and ownership state block concrete verification and disposition checks (BLOCKED_SOURCE).

Duplicate/dead inspection | Current problem: Disposition map lacks per-record lineage, audit-gap, and duplicate-link fields (UNKNOWN) | Required change: Cross-check against the filed Memora disposition map once available and confirm no duplicate/superseded task already covers this exact WF-015 leg | Reason: Never approve UNKNOWN lineage or duplicate status without source confirmation.

READY_FOR_POOL: NO

Design 2 — TASK-BRAIN-002-R1

TASK ID: TASK-BRAIN-002-R1

PRIMARY VERDICT: BLOCKED_SOURCE

CHECKLIST (12 items):

Identity/lineage: PASS

Lane/ownership: PASS

Outcome: PASS

Claim quality: PASS

Acceptance criteria: PASS

Live-proof route: PASS

Dependencies: FAIL

Sizing: PASS

Technical safety: PASS

Lifecycle/evidence: PASS

Duplicate/dead inspection: UNKNOWN

Product value: PASS

REQUIRED MODIFICATIONS:

Dependencies / source contracts & runtime | Current problem: TASK-BRAIN-001 identity contract/precedence rules and TASK-MEM-CANON-01 are unavailable, and FRIDAY.service on Oracle Server 1 was found inactive (dead) in live preflight | Required change: Retrieve TASK-BRAIN-001 and TASK-MEM-CANON-01, and verify an active, approved FRIDAY chat/voice route on Oracle Server 1 before executing the live probe | Reason: Expected identity assertions and cross-surface voice/chat execution cannot be verified without the source contract and an active FRIDAY path on Oracle Server 1.

Duplicate/dead inspection | Current problem: Filed export lacks per-record disposition and duplicate-link metadata (UNKNOWN) | Required change: Confirm ACTIVE_RECREATE status and absence of duplicate/superseding records in the filed Memora disposition map | Reason: UNKNOWN disposition/duplicate state blocks pool admission.

READY_FOR_POOL: NO

Design 3 — TASK-F821-SWEEP-AGENT2-R1

TASK ID: TASK-F821-SWEEP-AGENT2-R1

PRIMARY VERDICT: BLOCKED_SOURCE

CHECKLIST (12 items):

Identity/lineage: PASS

Lane/ownership: PASS

Outcome: PASS

Claim quality: PASS

Acceptance criteria: PASS

Live-proof route: PASS

Dependencies: FAIL

Sizing: PASS

Technical safety: PASS

Lifecycle/evidence: PASS

Duplicate/dead inspection: UNKNOWN

Product value: PASS

REQUIRED MODIFICATIONS:

Dependencies / F821 workflow & source list | Current problem: Exact TASK-CI-F821-MAIN workflow invocation, source commit, and changed Memora file list were not exposed by the connector search | Required change: Retrieve the exact F821 workflow definition, source commit SHA, and approved Memora file set before running AC-01 | Reason: Static F821 verification cannot be certified against an unretrieved workflow and unconfirmed file list.

Duplicate/dead inspection | Current problem: Disposition map lacks per-record disposition and duplicate-link metadata (UNKNOWN) | Required change: Reconcile against the filed Memora disposition map to confirm ACTIVE_RECREATE scope and rule out duplicate coverage | Reason: UNKNOWN disposition/duplicate state must be resolved prior to pool entry.

READY_FOR_POOL: NO

Design 4 — TASK-MEM-005-W5-R1

TASK ID: TASK-MEM-005-W5-R1

PRIMARY VERDICT: BLOCKED_SOURCE

CHECKLIST (12 items):

Identity/lineage: PASS

Lane/ownership: PASS

Outcome: PASS

Claim quality: PASS

Acceptance criteria: PASS

Live-proof route: PASS

Dependencies: FAIL

Sizing: PASS

Technical safety: PASS

Lifecycle/evidence: PASS

Duplicate/dead inspection: UNKNOWN

Product value: PASS

REQUIRED MODIFICATIONS:

Dependencies / canonical scope contract & deployment proof | Current problem: TASK-MEM-CANON-01 was not found in the connector workspace, and live deployment of TASK-MEM-005-R1, R2, R3, and MEM-016 on Oracle Server 1:8002 is not yet verified in evidence (board VERIFIED labels do not prove deployment) | Required change: Retrieve TASK-MEM-CANON-01 and verify live deployment of R1, R2, R3, and MEM-016 on the running Memora.service (:8002) process before execution | Reason: Matrix assertions depend on the exact canonical scope contract and confirmed live deployment of the prerequisite fixes.

Duplicate/dead inspection | Current problem: Filed export lacks per-record disposition and duplicate-link metadata (UNKNOWN) | Required change: Confirm ACTIVE_RECREATE disposition and cross-check against the filed Memora disposition map | Reason: UNKNOWN disposition/duplicate state prevents pool approval.

READY_FOR_POOL: NO

Note (browser worker, not Gemini's text): the "Limit reached · Resets 10:51 PM" banner was showing in the composer before sending, but the message still sent and Gemini generated the full gate reply above. No board record was changed.

## Half A — Gemini lane 3 gate (designs 5–7)

Design 5: TASK-MEM-008-R1

- TASK ID: TASK-MEM-008-R1
- PRIMARY VERDICT: BLOCKED_SOURCE (with required split/owner decision before pool admission)
- CHECKLIST (12-point checklist):
  1. Identity/lineage: PASS — task_id: TASK-MEM-008-R1, legacy_source_ids: [TASK-MEM-008], recreation_batch: B1-MEMORA-SET-05, schema_version: 1.1, created_at: 2026-12-03, author: ChatGPT — Systems & Evidence Architect, source_record_url provided, and original_status: DEPLOYED plus original_evidence_summary are documented.
  2. Lane/ownership: FAIL — lane: MEMORA, priority: P1, worker_queue: MEMORA, assigned_worker empty, and affected_agents names Memora and each caller in the approved write-path inventory, but the exact caller inventory and owner-approved split are missing.
  3. Outcome: FAIL — Desired outcome and scope_in depend on recovering the original MEM-008 caller/write-path inventory, which is absent from the board export and connector.
  4. Claim quality: PASS — Follows the [actor/system] ... [action] ... [conditions] ... [observable result] ... [measurable assertion] ... without [forbidden side effect] structure and avoids silent write-loss or local-only fallback claims.
  5. Acceptance criteria: PASS — AC-01, AC-02, and AC-03 are atomic, include given / when / then, measurable assertions, captured evidence, and failure conditions, with cleanup (GET-style absence / deletion receipts).
  6. Live-proof route: PASS — Defines PROOF-MEM008-R1 (PRODUCTION_LIVE on Oracle Server 1, Memora.service port 8002) with real caller write/read-back, unique synthetic markers per caller/path, evidence file destination, safety constraints, and cleanup procedure.
  7. Dependencies: FAIL — Names owning lanes, services, and prerequisites, but MEM-008 source inventory, TASK-MEM-CANON-01, and TASK-MEM-CANON-04 are missing/undiscoverable in the workspace and block exact coverage assertions.
  8. Sizing: FAIL — Explicitly sized as XL (> 8h) across all agent paths and silent-loss repairs; standard §4 requires splitting XL (> 8h) tasks into 2–6h single-worker assignments (or BATCH_CERTIFY where eligible under v1.1 Amendment 1).
  9. Technical safety: PASS — Prohibits writes outside approved test fixtures, bans credentials in evidence, and mandates deletion of test records while leaving unrelated data untouched.
  10. Lifecycle/evidence: PASS — Tracks DRAFT with implemented / tested / merged / deployed / production_verified all false and specifies the five-piece evidence contract (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict).
  11. Duplicate/dead inspection: PASS — Reconciles TASK-MEM-008 (DEPLOYED on board) without inheriting unverified status and restricts scope to recovered MEM-008 paths.
  12. Product value: PASS — Eliminating silent write loss and verifying durable Oracle persistence across real agent write paths directly protects Memora reliability.
- REQUIRED MODIFICATIONS:
  - record_disposition & task split: Currently set to OWNER_DECISION_REQUIRED on an XL (> 8h) unsplit task; must be split into bounded 2–6h worker tasks (or an approved split set) once the MEM-008 caller inventory is recovered and the split boundary is approved, because TASK-STANDARD-v1.md §4 prohibits unsplit XL (> 8h) worker assignments.
  - dependencies (MEM-008 source inventory, TASK-MEM-CANON-01, TASK-MEM-CANON-04) & scope_in: Currently missing source artifacts in the workspace; must populate the concrete caller/endpoint list and canonical contracts before the worker can claim or execute the task.
- READY_FOR_POOL: NO

Design 6: TASK-IG-WEB-03-R1

- TASK ID: TASK-IG-WEB-03-R1
- PRIMARY VERDICT: BLOCKED_SOURCE
- CHECKLIST (12-point checklist):
  1. Identity/lineage: PASS — task_id: TASK-IG-WEB-03-R1, legacy_source_ids: [TASK-IG-WEB-03], recreation_batch: B1-MEMORA-SET-05, schema_version: 1.1, created_at: 2026-12-03, author: ChatGPT — Systems & Evidence Architect, source_record_url, original_status: DEPLOYED, and original_evidence_summary are present.
  2. Lane/ownership: FAIL — Assigned to lane: MEMORA with target_host: Oracle Server 1, whereas /api/memory/browser is owned by FRIDAY (FRIDAY/src/friday/api/server.py, FRIDAY/tests/test_memory_browser_gate.py) and FRIDAY.service on Oracle Server 1 is inactive (dead).
  3. Outcome: PASS — Clearly defines verifying Memora-backed browser records, truthful source/thread provenance and scope, and no stale/placeholder output.
  4. Claim quality: PASS — States observable browser endpoint behaviour, provenance/scope assertions, and prohibition on fabricated labels or private data exposure.
  5. Acceptance criteria: PASS — AC-01, AC-02, and AC-03 cover real Memora-backed record retrieval, honest labelling and negative-scope/private-canary isolation, and post-deletion absence with measurable assertions and evidence.
  6. Live-proof route: FAIL — PROOF-IGWEB03-R1 specifies PRODUCTION_LIVE across Memora 8002 and FRIDAY /api/memory/browser, but FRIDAY.service on Oracle Server 1 is currently inactive (dead) and the browser endpoint's current host/deployment revision and schema/origin rules (FRIDAY/tests/test_memory_browser_gate.py, TASK-MEM-CANON-04) are unconfirmed.
  7. Dependencies: FAIL — Key source/runtime dependencies (FRIDAY endpoint host/revision confirmation, FRIDAY/tests/test_memory_browser_gate.py, TASK-MEM-CANON-04, and active FRIDAY service) are either unverified or currently inactive.
  8. Sizing: PASS — Sized at M (4.0 hours), which falls squarely within the standard's M (3–6h) target range for one bounded verification task once blockers clear.
  9. Technical safety: PASS — Prohibits private-memory enumeration or UI publication and specifies cleanup deleting only the test marker and verifying absence.
  10. Lifecycle/evidence: PASS — Tracks DRAFT with all five lifecycle booleans false and defines the five-piece evidence contract for both endpoint host and Memora.
  11. Duplicate/dead inspection: PASS — Does not inherit legacy DEPLOYED status without proof and distinguishes Memora 8002 storage from FRIDAY's /api/memory/browser endpoint.
  12. Product value: PASS — Ensures Memory Galaxy displays real, accurately attributed Memora records without stale markers, placeholders, or cross-scope/private leaks.
- REQUIRED MODIFICATIONS:
  - target_host, target_service, & lane / affected_agents: Currently target_host is Oracle Server 1 (marked subject to confirmation) with target_service: Memora.service port 8002 / Memora 8002 and FRIDAY /api/memory/browser under lane: MEMORA; must confirm the actual host running FRIDAY and /api/memory/browser (and align lane / cross-lane ownership with FRIDAY while keeping Memora 8002 as the backing store), because /api/memory/browser is a FRIDAY endpoint and FRIDAY.service on Oracle Server 1 is inactive (dead).
  - dependencies & pre-admission source blockers: Currently missing TASK-MEM-CANON-04, FRIDAY/tests/test_memory_browser_gate.py contract confirmation, and active FRIDAY service on the target host; must supply those contracts and bring up/verify the target FRIDAY service before live proof can execute.
- READY_FOR_POOL: NO

Design 7: TASK-MEM-017-R1

- TASK ID: TASK-MEM-017-R1
- PRIMARY VERDICT: BLOCKED_SOURCE
- CHECKLIST (12-point checklist):
  1. Identity/lineage: PASS — task_id: TASK-MEM-017-R1, legacy_source_ids: [TASK-MEM-017], recreation_batch: B1-MEMORA-SET-05, schema_version: 1.1, created_at: 2026-12-03, author: ChatGPT — Systems & Evidence Architect, source_record_url, original_status: BLOCKED, and original_evidence_summary are documented.
  2. Lane/ownership: FAIL — Routed through FRIDAY's memory tool on Oracle Server 1 (lane: MEMORA, affected_agents: FRIDAY, Memora), where FRIDAY.service is inactive (dead) and the active FRIDAY caller/route on Oracle Server 1 is unconfirmed.
  3. Outcome: PASS — Specifies three independent store/recall cycles across separate sessions using three unique markers and an approved owner identity.
  4. Claim quality: PASS — States action, conditions (session A store to session B recall through the actual Memora path), observable 3/3 recall result, and explicit prohibition on local-only fallback, stale substitution, or cross-owner leakage.
  5. Acceptance criteria: PASS — AC-01, AC-02, and AC-03 are atomic and test three distinct writes, 3/3 later-session recalls, and Memora attribution + outsider denial + cleanup.
  6. Live-proof route: FAIL — PROOF-MEM017-R1 requires FRIDAY chat memory tool → Memora write/search/read APIs (PRODUCTION_LIVE on Oracle Server 1), which cannot execute while FRIDAY.service on Oracle Server 1 is inactive (dead) and no active FRIDAY caller route is confirmed.
  7. Dependencies: FAIL — TASK-MEM-CANON-01, TASK-MEM-CANON-04, and an active FRIDAY caller/chat path on Oracle Server 1 are missing/unconfirmed in the workspace.
  8. Sizing: PASS — Sized at M (6.0 hours), within the standard's M (3–6h) ceiling for three sequential store/recall cycles, verification, and cleanup.
  9. Technical safety: PASS — Excludes personal secrets and existing user memory edits, includes outsider access denial and cleanup of the three test markers.
  10. Lifecycle/evidence: PASS — Tracks DRAFT with all five lifecycle booleans false and requires five-piece evidence (merged_commit_sha if fix/harness needed, ci_run_url, deploy proof for FRIDAY/Memora, all three live cycles, and non-author verification of all three chains).
  11. Duplicate/dead inspection: PASS — Explicitly notes TASK-P22-01 proved only one cross-session cycle and does not satisfy the three-consecutive-run requirement of TASK-MEM-017.
  12. Product value: PASS — Verifying three consecutive cross-session recalls through FRIDAY into Memora with exact seeded markers directly proves the original BLOCKED requirement.
- REQUIRED MODIFICATIONS:
  - dependencies (TASK-MEM-CANON-01, TASK-MEM-CANON-04) & live-proof caller route: Currently undiscoverable in the workspace and blocked by inactive FRIDAY.service on Oracle Server 1; must retrieve TASK-MEM-CANON-01 and TASK-MEM-CANON-04 and restore/confirm an active FRIDAY memory-tool path on Oracle Server 1 (or owner-approved route to the caller) before live proof can execute.
- READY_FOR_POOL: NO

Rulings on (a) MEM-008 Split, (b) IG-WEB-03 Target-Service Mismatch, and (c) Closed / Merged / No-Successor Dispositions

(a) TASK-MEM-008-R1 Split Requirement & Claimability

- Split confirmation: CONFIRMED — At XL (> 8h) across every agent write path into Oracle plus silent-loss fixes, TASK-MEM-008-R1 exceeds the standard's 2–6h task sizing rule (XL > 8h must split) and cannot be admitted as a single worker assignment.
- Split boundary: Split by caller-group / batch (e.g., grouping related caller write paths into bounded 2–6h tasks by caller or functional group; use a BATCH_CERTIFY task of 5–15 related active items on the same host with per-ID JSON receipts where applicable—and separate silent-loss repair tasks by phase).
- Claimability as filed: NOT claimable in any form while record_disposition is OWNER_DECISION_REQUIRED, XL (> 8h) is unsplit, and the MEM-008 caller inventory is missing.

(b) TASK-IG-WEB-03-R1 Target-Service Mismatch

- Target-host & target-service status: WRONG / INCOMPLETE as currently filed for Oracle Server 1 / Memora.service alone — /api/memory/browser is a FRIDAY-owned endpoint (FRIDAY/src/friday/api/server.py, FRIDAY/tests/test_memory_browser_gate.py) backed by Memora (8002), and FRIDAY.service on Oracle Server 1 is currently inactive (dead).
- Required values: Confirm and pin the actual target_host where FRIDAY and /api/memory/browser are deployed/active (under v1.1 Amendment 2's strict enum: Oracle Server 1 | Oracle Server 2 | FRIDAY-Server | Stratex-Server | VyralX-Server | IntelX-Server | GitHub-CI), list both the FRIDAY browser endpoint service (FRIDAY /api/memory/browser) and Memora.service (Oracle Server 1:8002) in target_service / affected_agents, and hold admission until the endpoint's active host, deployment revision, and FRIDAY/tests/test_memory_browser_gate.py + TASK-MEM-CANON-04 contracts are verified.

(c) Closed / Merged / No-Successor Dispositions (One Line of Reasoning Each)

- TASK-MEM-005 (CLOSE_SUPERSEDED): CONFIRMED — Its B9/B10 forget and correction-supersede behaviour was already live-verified in ACTIVITY_LOG.md (2026-11-11, 34/34 tests), so it should be preserved as closed/superseded rather than recreated as a generic write/read task.
- TASK-P19-22 (MERGE_DUPLICATE into TASK-P22-10): CONFIRMED — Both address the same Memora 401 agent-credential/auth-header defect resolved and verified through TASK-P22-10, so history should be merged/preserved without recreating duplicate work.
- TASK-P22-10 (CLOSE_SUPERSEDED for the specific 401 repair): CONFIRMED — The specific 401 credential/override fix and real bus query with three Memora records returned are evidenced, so the specific repair should close as superseded rather than be recreated.
- TASK-P22-01 (CLOSE_SUPERSEDED): CONFIRMED — Proactive cross-session recall (memory_recall=true, remembered_count=4) is already evidenced, so it should close as superseded rather than spawning a generic write/read task.
- TASK-P11-20 (BLOCKED_SOURCE, no Memora successor): CONFIRMED — It belongs to Forge's DAG self-upgrade slice rather than a standalone Memora task, and the TASK-P11-20-EVIDENCE.md ("live proof merged NO / deployed NO") vs. board MERGED discrepancy must be reconciled before any follow-up.
- TASK-P22-317 (BLOCKED_SOURCE, no Memora successor): CONFIRMED — It is a FRIDAY-Server Memora credential fix (WAVE 54 #3133 FAIL) rather than a standalone Memora task, and missing evidence, the exact F1 failing request, and the current FRIDAY-Server credential contract block further action.

Holding Verdict Confirmation & Exact Recovery Steps

- Is DRAFT / BLOCKED_SOURCE (READY_FOR_POOL: NO) the right holding verdict for all 7 until a true disposition map is filed? CONFIRMED — Under TASK-STANDARD-v1.md Part C, Part D, and v1.1 (never approve UNKNOWNs, never invent missing info, never inherit status without proof, and enforce strict enum/host/source rules), DRAFT / BLOCKED_SOURCE (READY_FOR_POOL: NO) is the right holding stance until the board_export_memora.md (main 8a5d0c52) vs. workspace (0d3e7a4e4) discrepancy and missing per-record disposition/evidence fields are resolved in an authoritative disposition map.
- Exact recovery steps:
  1. Reconcile board export vs. workspace & file a true disposition map: Resolve the board_export_memora.md (main 8a5d0c52, 136 records) vs. connector workspace (0d3e7a4e4) state and populate per-record record_disposition, audit gaps, duplicate links, and original_evidence_summary across the board export.
  2. Locate missing canonical specs & contracts: Retrieve TASK-MEM-CANON-01 through TASK-MEM-CANON-04 and resolve the remaining source blockers (WF-015 authoritative record/owner/branch/shared-memory steps, IG-WEB-03 active host/revision/test_memory_browser_gate.py contract, P22-317 evidence/F1 request/FRIDAY-Server credential contract, and MEM-008 caller/write-path inventory).
  3. Verify target service runtime state: Confirm which host runs an active FRIDAY service (FRIDAY.service on Oracle Server 1 was inactive/dead at check) for TASK-IG-WEB-03-R1 and TASK-MEM-017-R1, while keeping Memora.service (Oracle Server 1:8002) active and verified.
  4. Split TASK-MEM-008-R1 & align TASK-IG-WEB-03-R1 fields: Split TASK-MEM-008-R1 (XL > 8h) into 2–6h worker tasks (or approved BATCH_CERTIFY units) once the caller inventory is recovered, and update TASK-IG-WEB-03-R1's target_host / target_service / ownership before re-gating for pool admission.

Summary: 0 of the 3 standalone designs are APPROVE, 0 are REVISE, and 3 are BLOCKED_SOURCE (TASK-MEM-008-R1, TASK-IG-WEB-03-R1, and TASK-MEM-017-R1 — all READY_FOR_POOL: NO).
