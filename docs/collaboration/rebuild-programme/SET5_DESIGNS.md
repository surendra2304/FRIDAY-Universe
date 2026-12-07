# Set 5 — Memora standalone designs (ChatGPT, regenerated reply)

- **Designer:** ChatGPT — Systems & Evidence Architect (Thinking mode ON)
- **Conversation:** https://chatgpt.com/c/6b115e78-1770-83ec-be08-54ac5062e48b ("Role confirmation")
- **Date:** 2026-12-03
- **Status:** DESIGNED_PENDING_GEMINI_GATE — all 7 designs DRAFT / BLOCKED_SOURCE, zero READY_POOL
- **Source files:**
  - `~/workspace/agents/d3d1b97d-a7e3-44b3-b33c-9541b63e0e3c/subagent-output/49d3d62a-783b-47c3-8f9e-f1e7d51acb9a-result-d4d5eefbe701.txt` (56,476 B)
  - `~/workspace/agents/d3d1b97d-a7e3-44b3-b33c-9541b63e0e3c/subagent-output/49d3d62a-783b-47c3-8f9e-f1e7d51acb9a-context-4d5c6092cc09.txt` (52,613 B)
- **Provenance:** verbatim body extracted programmatically from the result file (SHA-256 `1361019d1705855b92c9aada3c4e50f3f9170165f273bf55c529a6551203dee0`); result and context file bodies verified byte-identical. Nothing below the `--- BEGIN VERBATIM REPLY ---` marker was retyped or paraphrased.
- **Delivery history:** the first Set 5 reply timed out in delivery ("Message delivery timed out") after ~45 minutes of connector work, with no designs delivered; the browser clicked Retry in the same conversation and the regenerated reply completed after 74m 11s. Job ran 2026-12-03 21:03-22:27 IST.
- **Disposition-source limitation:** ChatGPT reconciled against `board_export_memora.md` (136 records, source main 8a5d0c523d300c5747643a7c3bae323587c5e3c3), which lacks per-record `record_disposition`, `audit-gap`, `duplicate-link` and `original_evidence_summary` fields of an exact recreation disposition map; the connector workspace reports main at 0d3e7a4e4 (a different revision), so the export could not be certified as the latest authoritative board. TASK-MEM-CANON-01 through TASK-MEM-CANON-04 were not discoverable in the connector workspace. Hence every candidate is DRAFT / BLOCKED_SOURCE / READY_FOR_POOL NO.
- **Counting note:** ChatGPT counts "9 provisional design candidates" — the 7 fully designed records PLUS the 2 BLOCKED_SOURCE no-successor records (TASK-P11-20, TASK-P22-317). 7 designs + 4 closed/merged + 2 no-successor = all 13 source IDs reconciled.
- **MEM-008 MUST SPLIT:** TASK-MEM-008-R1 is XL (>8h) if all agent paths and silent-loss repairs are included; a single 2-6h worker task cannot truthfully claim full coverage of an unspecified fleet-wide write-path set. No split records were created in this job (per job instruction); owner-approved caller inventory + split decision owed before admission.
- **FRIDAY.service inactive:** FRIDAY.service on Oracle Server 1 was INACTIVE (dead) at the latest check — material to BRAIN-002, IG-WEB-03 and MEM-017, whose proof routes need a live FRIDAY caller.
- **Strongest candidate:** TASK-MEM-005-W5-R1 (post-remediation cross-agent access matrix) is the only one of the 9 provisional candidates with a narrow, independently verifiable post-remediation Memora outcome today.
- **Universal file:** records filed as sub-slice `memora_set5_designs` under `batch_1c_onwards_weak_rest` in UNIVERSAL_TASKS.yaml (7 design records + 6 disposition records = 13 physical records; claimable: false throughout).

--- BEGIN VERBATIM REPLY ---

Set 5 — Memora reconciliation and task designs

Source reconciliation incomplete Memora service active on Oracle Server 1

I verified the live Memora service and checked the 13 source IDs against the filed Memora board export. The result is not 13 safely claimable, independent ACTIVE_RECREATE tasks. Four records have substantial execution evidence already, two source records are not actually Memora service tasks, and the remaining candidates have gaps in their exact acceptance or dependency sources.

I’m applying the task standard’s distinction between a proposed recreation and a READY_POOL task: an unresolved source or host does not become claimable merely because a draft design exists.

1. Verification baseline

Live facts checked through the connector

Check | Result
Memora service | Active on Oracle Server 1
Service entrypoint | uvicorn app.main:app --host 0.0.0.0 --port 8002 --workers 1
Python environment | /opt/friday_universe/venv312/bin/python
Main PID at check | 2058994
Recent journal activity | FRIDAY/Futuris event reads and a successful Gemini embedding request
FRIDAY.service on Oracle Server 1 | Inactive (dead) at the latest check
Task-specific live writes/read-backs performed for this job | None

The live checks establish that Memora is running and handling some real service traffic. They do not prove any of these 13 task-specific behaviours. I did not write or alter production memories.

Disposition-source limitation

I found board_export_memora.md, a 136-record Memora lane export with source main 8a5d0c523d300c5747643a7c3bae323587c5e3c3. It contains all 13 requested IDs, their titles, owners and statuses. It does not contain the per-record record_disposition, audit-gap, duplicate-link or original_evidence_summary fields of an exact recreation disposition map.

The connector workspace, meanwhile, reports branch main at 0d3e7a4e4. These are different source revisions. I therefore cannot certify that the export is the latest authoritative disposition snapshot, or that every entry is still an approved ACTIVE_RECREATE. The exact TASK-MEM-CANON-01 through TASK-MEM-CANON-04 dependency records were also not discoverable in the connector workspace.

Consequences for the designs below

All nine draft designs remain DRAFT; none is READY_POOL.

BLOCKED_SOURCE means the required source, dependency, lane or host evidence has not been retrieved.

Where the source record’s own execution already covers the objective, I have not created another task with a different title for the same behaviour.

No existing board record has been changed.

2. Disposition table — original board order

# | Legacy ID | Export status | Reconciliation result | Proposed record / decision
1 | TASK-WF-015 | IN_PROGRESS | OWNER_DECISION_REQUIRED / BLOCKED_SOURCE | TASK-WF-015-MEM-R1 — provisional only
2 | TASK-BRAIN-002 | DEPLOYED | ACTIVE_RECREATE candidate / BLOCKED_SOURCE | TASK-BRAIN-002-R1
3 | TASK-MEM-005 | DEPLOYED | CLOSE_SUPERSEDED — original B9/B10 behaviour already live-verified | No new task
4 | TASK-F821-SWEEP-AGENT2 | DEPLOYED | ACTIVE_RECREATE candidate / BLOCKED_SOURCE | TASK-F821-SWEEP-AGENT2-R1
5 | TASK-MEM-005-W5 | IN_REVIEW | ACTIVE_RECREATE candidate / BLOCKED_SOURCE | TASK-MEM-005-W5-R1
6 | TASK-MEM-008 | DEPLOYED | OWNER_DECISION_REQUIRED / BLOCKED_SOURCE — stated scope is too broad for one assignment | TASK-MEM-008-R1 — not claimable
7 | TASK-IG-WEB-03 | DEPLOYED | ACTIVE_RECREATE candidate / BLOCKED_SOURCE — proof route is FRIDAY-owned | TASK-IG-WEB-03-R1
8 | TASK-MEM-017 | BLOCKED | ACTIVE_RECREATE candidate / BLOCKED_SOURCE | TASK-MEM-017-R1
9 | TASK-P11-20 | MERGED | BLOCKED_SOURCE — source describes a Forge task, not a standalone Memora task | No Memora successor proposed
10 | TASK-P19-22 | MERGED | MERGE_DUPLICATE — same credential-rejection behaviour repaired and verified under P22-10 | Duplicate of TASK-P22-10
11 | TASK-P22-10 | MERGED | CLOSE_SUPERSEDED — its specific 401 repair has been live-exercised | No generic Memora successor
12 | TASK-P22-317 | MERGED | BLOCKED_SOURCE — source describes a FRIDAY-Server credential fix; evidence inaccessible | No Memora successor proposed
13 | TASK-P22-01 | MERGED | CLOSE_SUPERSEDED — the cross-session store/recall cycle was proved live | No new task

The source statuses and titles in this table are from the filed export; they are not inherited completion verdicts.

3. Proposed task designs

The task IDs below are proposed successor IDs, not existing board IDs. For all Memora candidates, the common defaults are:

Field | Value
lane | MEMORA
priority | P1
worker_queue | MEMORA
assigned_worker | Empty until claimed
task_class | live_service
target_host | Oracle Server 1
target_service | Memora.service on port 8002
scoreboard_tier | P1_UNIVERSE
recreation_batch | B1-MEMORA-SET-05
created_at | 2026-12-03
schema_version | 1.1
author | ChatGPT — Systems & Evidence Architect
source_record_url | https://github.com/surendra2304/FRIDAY-Universe/blob/main/docs/collaboration/WORK_BOARD.yaml
lifecycle | DRAFT
implemented / tested / merged / deployed / production_verified | All false for the proposed successor
Gemini verdict / READY_FOR_POOL | BLOCKED_SOURCE / NO until the named gaps are resolved

The live route uses actual Memora operations such as POST /v1/memories, GET /v1/memories/{id}, GET /v1/memories/search, the promotion endpoints and the audit endpoint where applicable. /health, process status and HTTP 200 alone do not satisfy an acceptance criterion.

1. TASK-WF-015-MEM-R1 — Memora leg of the unified owner workflow
BLOCKED_SOURCE

Lineage and ownership

Field | Value
task_id | TASK-WF-015-MEM-R1
legacy_source_ids | [TASK-WF-015]
legacy_id / original_status | TASK-WF-015 / IN_PROGRESS
original_evidence_summary | Export title: “United owner-workflow acceptance and real shared-memory/research lifecycle”; no task-specific Memora evidence summary was present in the export
record_disposition | OWNER_DECISION_REQUIRED pending current source reconciliation
duplicate_of / supersedes | None asserted
component | Memora shared-memory workflow and research-context persistence
affected_agents | FRIDAY, Inference, Memora
task_type | Production workflow memory-leg verification
task_class / target_host | live_service / Oracle Server 1

Problem and outcome

The source record is already marked IN_PROGRESS. The export describes a combined owner-workflow/shared-memory/research lifecycle, while the supplied brief describes only a Memora operation. I cannot establish the exact Memora sub-step, workflow contract or whether another worker already owns it.

Original claim preserved: the owner workflow uses real shared memory and research lifecycle behaviour.

Canonical claim rule: When the approved WF-015 workflow submits a memory operation to Memora under its defined owner and recipient identities, Memora must durably store the approved content and return the same record to the authorized reader, satisfying the workflow’s shared-memory contract, without exposing the owner’s private record to an unauthorized reader.

Scope in: the Memora persistence and retrieval leg of the existing WF-015 workflow.
Scope out: replacing the overall workflow, changing Inference research synthesis, or inventing the missing WF-015 contracts.

Sizing: M — 5.0 hours. This covers one bounded workflow-memory path and the real live read-back. Waiting for source clarification is not worker time.

Dependencies

Dependency | Lane / service | Exact prerequisite | Independence
WF-015 source contract | CROSS_AGENT / owner workflow | Retrieve the authoritative workflow steps, payload and expected result; current export only gives a summary | Blocks all task execution
TASK-MEM-CANON-01 | MEMORA / Memora 8002 | Retrieve the canonical three-section contract and its accepted fixtures | Independent of WF-015 ownership
Shared workflow contracts | CROSS_AGENT | Identify the actual caller, recipient and research-result handoff contract | Blocks the integration leg
Memora live service | MEMORA / Oracle Server 1:8002 | Active service and current deployed revision identified | Does not prove the workflow

Acceptance criteria

AC-01 — Actual workflow write

Given the authoritative WF-015 memory payload and authenticated owner identity.

When the WF-015 workflow performs its real Memora write.

Then Memora must return the created record and truthful storage receipt.

Measurable assertion: created record ID is present; persisted content matches the submitted fixture; storage reports the actual backend and durability rather than a hard-coded success.

Evidence: redacted request/response, record ID, backend/durability fields and deployed revision.

Failure: missing record, altered content, local-only result represented as durable, or mocked call.

AC-02 — Authorized retrieval

Given the record created in AC-01 and the source contract’s approved recipient.

When the recipient performs the defined workflow retrieval.

Then the same record must be returned with exact content.

Measurable assertion: returned record ID and payload match the write; authorization decision agrees with the WF-015 recipient list.

Evidence: authenticated read request, full redacted response and authorization identity.

Failure: no record, wrong record, content mismatch or unauthorized reader access.

AC-03 — No private-memory leakage

Given the same record and an identity not authorized by the WF-015 contract.

When the outsider attempts the equivalent read.

Then Memora must deny access without disclosing private content.

Measurable assertion: response follows the deployed private-memory denial contract; no canary content appears in the response.

Evidence: outsider request/response and post-probe owner read-back.

Failure: unauthorized content is returned or the access result cannot be tied to the exact source identity.

Live-proof route

Field | Value
proof_route_id | PROOF-WF015-MEM-R1
proof_mode | PRODUCTION_LIVE
target_server / target_host | Oracle Server 1
target_service | Memora API, port 8002
target_environment | Production, synthetic owner-workflow memory fixture
entrypoint | Actual WF-015 Memora writer → POST /v1/memories → authenticated read-back
trigger | One approved WF-015 workflow-memory operation
input_fixture | Exact owner, recipient, scope and payload from the retrieved WF-015 contract
expected_observable_result | Durable stored record, exact authorized read-back, outsider denial
verification_method | Compare record ID, content, storage receipt and authorization outcomes
evidence_destination | docs/collaboration/TASK-WF-015-MEM-R1-EVIDENCE.md
safety_constraints | Synthetic data only; no changes to workflow contracts or real owner memories
cleanup_procedure | Delete only the task-created test record through its owner identity and verify absence

Five-piece evidence contract

merged_commit_sha: new workflow/probe correction merge SHA, if a correction is needed; otherwise no inherited SHA.

ci_run_url: exact-head workflow/contract CI run.

deploy_proof: deployed WF-015 caller revision plus Memora revision on Oracle Server 1.

live_behavioral_probe: write, authorized read and outsider denial from the production workflow.

independent_verdict: non-author reviewer verifies payload, identity and all three outcomes.

Required before admission: retrieve the WF-015 contract and resolve its current IN_PROGRESS ownership. Until then this candidate remains BLOCKED_SOURCE.

2. TASK-BRAIN-002-R1 — identity and brain-memory continuity across chat and voice
BLOCKED_SOURCE

Lineage and ownership

Field | Value
task_id | TASK-BRAIN-002-R1
legacy_source_ids | [TASK-BRAIN-002]
legacy_id / original_status | TASK-BRAIN-002 / DEPLOYED
original_evidence_summary | Export title: deterministic autonomous memory, remember/recall; activity log describes live-verified memory work and three fixes
record_disposition | ACTIVE_RECREATE candidate
component | FRIDAY identity context and Memora memory-backed recall
affected_agents | FRIDAY, Memora, FRIDAY-Voice
task_type | Cross-surface identity/context continuity
task_class / target_host | live_service / Oracle Server 1

Problem and outcome

The source is deployed and the activity log records earlier live memory verification. The supplied brief adds chat/voice identity continuity and stale-overwrite prevention, but the exact TASK-BRAIN-001 identity contract and canonical identity fields are not available. I will not invent the authoritative identity value or precedence rules.

Canonical claim rule: When FRIDAY chat and voice store and retrieve the same owner-approved identity/context fixture through Memora under separate sessions, both surfaces must return the current canonical value, satisfying the identity contract’s precedence and consistency assertions, without exposing credentials or reviving superseded values.

Scope in: one owner-approved synthetic identity/context fixture, chat write, voice read, correction and post-correction read-back.
Scope out: modifying identity policy, changing persona prompts, or writing actual sensitive personal information as a test fixture.

Sizing: M — 5.0 hours.

Dependencies

Dependency | Lane / service | Exact prerequisite | Independence
TASK-BRAIN-001 | FRIDAY | Retrieve its canonical boss-identity contract, exact fields and precedence | Blocks expected-value assertions
TASK-MEM-CANON-01 | MEMORA | Retrieve canonical three-section memory contract | Blocks memory-scope assumption
FRIDAY chat/voice runtime | FRIDAY / voice | Active chat and voice paths on the approved target host | Independent of Memora API availability
Memora service | MEMORA / Oracle Server 1:8002 | Active service and deployed revision identified | Does not prove cross-surface continuity

Acceptance criteria

AC-01 — Chat writes canonical test context

Given the exact approved identity/context fixture from BRAIN-001.

When FRIDAY chat stores the fixture through the real memory path.

Then Memora must persist the test fact under the intended owner identity.

Measurable assertion: write receipt is successful; returned memory ID is readable by its owner; stored fixture matches exactly.

Evidence: chat request/response, Memora record ID and owner-scoped read-back.

Failure: the operation falls back to local-only storage while reporting success, or the owner identity differs.

AC-02 — Voice and chat agree across sessions

Given the stored fixture and separate new chat and voice sessions.

When each surface retrieves the same identity/context fact.

Then both must return the same canonical value.

Measurable assertion: both responses contain the same fixture value and are correlated to the same Memora record or its approved successor.

Evidence: redacted chat and voice transcripts, tool/record IDs and Memora read-back.

Failure: missing context, contradictory values, or no real Memora retrieval.

AC-03 — Correction supersedes stale value

Given a prior test value and a valid owner-approved correction.

When the correction is stored and both surfaces retrieve again.

Then both must return the corrected value and not present the old value as current.

Measurable assertion: corrected record is current; old value is either superseded or otherwise treated exactly as BRAIN-001 requires; audit history remains intact.

Evidence: before/after record IDs, supersession/audit evidence, chat and voice results.

Failure: stale value is returned as current, the correction overwrites unrelated memories, or the audit trail disappears.

Live-proof route

Field | Value
proof_route_id | PROOF-BRAIN002-R1
proof_mode | PRODUCTION_LIVE
target_server / target_host | Oracle Server 1
target_service | Memora 8002 plus the approved FRIDAY chat/voice caller
target_environment | Production with synthetic, non-sensitive identity fixture
entrypoint | Actual FRIDAY chat/voice memory tools and Memora write/read APIs
trigger | Chat write → new voice session read → correction → chat and voice re-read
input_fixture | BRAIN-001-approved test identity/context fixture
expected_observable_result | Both surfaces agree on current canonical value
verification_method | Match transcript results to Memora record IDs and audit trail
evidence_destination | docs/collaboration/TASK-BRAIN-002-R1-EVIDENCE.md
safety_constraints | No real secrets or sensitive identity fields; no user-memory deletion or bulk edits
cleanup_procedure | Delete only the synthetic fixture after verifying the correction/audit evidence

Five-piece evidence contract: new merge SHA for any necessary correction; exact-head CI URL; deployment proof for the caller and Memora; live chat/voice before/after probe; independent non-author verdict. No prior BRAIN-002 deployment is inherited as this successor’s proof.

Required before admission: retrieve BRAIN-001 and verify an approved FRIDAY chat/voice route on Oracle Server 1. The current connector check found FRIDAY.service inactive there, so this is presently BLOCKED_SOURCE.

4. TASK-F821-SWEEP-AGENT2-R1 — Memora F821 gate plus deployed memory operation
BLOCKED_SOURCE

Lineage and ownership

Field | Value
task_id | TASK-F821-SWEEP-AGENT2-R1
legacy_source_ids | [TASK-F821-SWEEP-AGENT2]
legacy_id / original_status | TASK-F821-SWEEP-AGENT2 / DEPLOYED
original_evidence_summary | Export title says 38 undefined-name crashes fixed across eight sibling apps with a CI F821 gate
record_disposition | ACTIVE_RECREATE candidate, Memora-specific proof scope only
component | Memora Python source, F821 CI check and production memory API
affected_agents | Memora
task_type | Static-analysis regression gate plus live runtime verification
task_class / target_host | live_service / Oracle Server 1
priority / scoreboard_tier | P1 / P1_UNIVERSE

Problem and outcome

The original record describes a broader eight-app sweep. This proposal is limited to the Memora portion and the brief’s requested post-deploy write/read verification. The exact F821 workflow and its source commit are not currently exposed by the connector search; therefore the CI dependency cannot yet be certified.

Canonical claim rule: When CI checks the merged Memora source and the deployed Memora service executes a real memory write/read, the static gate must report zero F821 findings in the approved Memora source set and the service must return the exact persisted test memory, without an undefined-name failure or silent local fallback.

Scope in: Memora-specific F821 check, exact-head CI, live write/read/search on port 8002.
Scope out: redoing the other seven sibling-app sweeps or broad dependency cleanup.

Sizing: M — 4.0 hours.

Dependencies

Dependency | Lane / service | Exact prerequisite | Independence
TASK-CI-F821-MAIN | PLATFORM | Retrieve the authoritative F821 workflow/check invocation and exact source paths | Blocks CI acceptance
F821 sweep source | PLATFORM | Identify the merged commit and changed Memora files | Independent of live API
Memora runtime | MEMORA / Oracle Server 1:8002 | Current deployed revision identified | Independent of CI execution
Oracle storage | MEMORA | Write receipt reports actual durable Oracle backend | Required for persistence claim

Acceptance criteria

AC-01 — Memora F821 static check

Given the approved Memora source set and the existing F821 CI definition.

When the exact merged head is checked by that gate.

Then the Memora portion must complete with zero F821 findings.

Measurable assertion: exit success and zero F821 findings in the Memora source paths named by the source contract.

Evidence: CI URL, head SHA, workflow step and exact checked paths.

Failure: check omitted, run against a different head, findings remain, or exclusions are widened without approval.

AC-02 — Live Memora write/read

Given the deployed Memora revision and a unique synthetic marker.

When the test record is written through POST /v1/memories and read by ID.

Then the service must return the exact stored payload.

Measurable assertion: one new record ID; exact content and owner match; storage receipt reports actual backend and durability.

Evidence: write/read responses, ID, content hash and service revision.

Failure: missing record, payload mismatch, local-only fallback represented as durable, or request handled by a mock.

AC-03 — Retrieval and cleanup

Given the persisted marker.

When a distinctive search retrieves it and the task then deletes the marker.

Then search must return the same ID before cleanup and no result for that marker after cleanup.

Measurable assertion: pre-cleanup hit count includes the marker; post-cleanup lookup returns no marker.

Evidence: search and deletion responses, post-cleanup lookup.

Failure: search cannot find the written record, cleanup removes unrelated data, or the marker remains.

Live-proof route

Field | Value
proof_route_id | PROOF-F821-MEM-R1
proof_mode | PRODUCTION_LIVE
target_server / target_host | Oracle Server 1
target_service | Memora.service, port 8002
target_environment | Production source and service, synthetic test record only
entrypoint | Existing F821 CI workflow; Memora /v1/memories, /v1/memories/{id}, /v1/memories/search
trigger | Exact-head CI, then write/read/search/cleanup
input_fixture | Unique synthetic marker with test_data: true provenance
expected_observable_result | Zero F821 findings and exact durable read-back
verification_method | CI result plus record-ID/content comparison
evidence_destination | docs/collaboration/TASK-F821-SWEEP-AGENT2-R1-EVIDENCE.md
safety_constraints | No real user-memory changes; no new broad noqa suppressions
cleanup_procedure | Delete only the marker and verify it no longer appears

Five-piece evidence contract: merged SHA for any necessary Memora correction/guard; CI run URL; Oracle Server 1 deployed revision; live write/read/search result; non-author independent review.

Required before admission: retrieve the exact F821 workflow and source file list. Without them this remains BLOCKED_SOURCE.

5. TASK-MEM-005-W5-R1 — cross-agent memory access matrix after credential remediation
BLOCKED_SOURCE — strongest active candidate

Lineage and ownership

Field | Value
task_id | TASK-MEM-005-W5-R1
legacy_source_ids | [TASK-MEM-005-W5]
legacy_id / original_status | TASK-MEM-005-W5 / IN_REVIEW
original_evidence_summary | Original Wave 5 audit recorded an empirical cross-agent matrix, but it also found the Memora master-key impersonation issue
record_disposition | ACTIVE_RECREATE candidate — post-remediation verification only
duplicate_of | None asserted
supersedes | None; this is a post-remediation re-verification, not a replacement for the original audit
component | Memora authentication, scope enforcement, promotion and audit
affected_agents | Memora and the ten Memora-authenticated agent identities
task_type | Production authorization and shared-memory matrix
task_class / target_host | live_service / Oracle Server 1
priority / scoreboard_tier | P1 / P1_UNIVERSE

Problem and outcome

The November 15 sharing audit performed a real access matrix but revealed that the effective master credential was present across agent environments and could authenticate as another claimed identity. The export subsequently lists TASK-MEM-005-R1, R2 and R3 as verified remediation records. The missing proof is a fresh matrix after those remediations, not a replay of the old configuration.

Canonical claim rule: When Memora authenticates each approved agent identity with its dedicated credential and processes PRIVATE, SHARED and UNIVERSAL test records, it must enforce the approved owner/recipient access matrix, satisfy the post-remediation identity rules, and deny invalid identity substitution, without exposing credentials or leaking private memory content.

Scope in: post-remediation credential identity; PRIVATE isolation; SHARED named-recipient access; UNIVERSAL read/promotion behaviour; audit; cleanup.
Scope out: credential rotation implementation, editing environment files or changing the policy engine.

Sizing: M — 5.5 hours. A scripted matrix keeps the live probes reproducible and bounded.

Dependencies

Dependency | Lane / service | Exact prerequisite | Independence
TASK-MEM-005-R1 | MEMORA | Dedicated per-agent keys and scoped delegation deployed | Required for identity test
TASK-MEM-005-R2 | MEMORA / FRIDAY clients | Correct fallback-key resolution deployed for applicable callers | Required for client test
TASK-MEM-005-R3 | MEMORA | Required agent identities seeded in the live registry | Required for matrix completeness
MEM-016 promotion fix | MEMORA | Promoted-scope read policy deployed | Required for SHARED/UNIVERSAL read results
Memora service | MEMORA / Oracle Server 1:8002 | Current process and deployed revision identified | Required for all probes
TASK-MEM-CANON-01 | MEMORA | Retrieve exact canonical scope contract; not found in the current connector workspace | Blocks final source reconciliation

Acceptance criteria

AC-01 — Identity and credential isolation

Given the approved agent identity list and the post-R1/R2/R3 deployed environment.

When each identity authenticates using its own configured credential and the negative wrong-identity control is run.

Then each valid identity must authenticate as itself and wrong-identity credentials must fail closed.

Measurable assertion: all identities in the approved roster pass their own-key check; wrong-key/claimed-identity controls are rejected; no key value appears in evidence.

Evidence: identity name, redacted request, response, key fingerprint comparison performed on-server only.

Failure: any agent can impersonate another by using an ordinary agent credential, or any credential value is printed.

AC-02 — PRIVATE and SHARED access

Given synthetic PRIVATE and owner-shared records created by named test owners.

When owner, named recipient and non-recipient identities attempt direct read and search.

Then PRIVATE is owner-only and SHARED is readable only by its approved recipients.

Measurable assertion: each row of the approved owner/recipient matrix has the expected allow/deny result on both direct GET and search.

Evidence: matrix JSON, record IDs, API responses and authorization identity.

Failure: any non-owner reads PRIVATE, any non-recipient reads SHARED, or search visibility differs from direct GET.

AC-03 — UNIVERSAL behaviour and authoring authority

Given a synthetic record promoted through the approved route to UNIVERSAL.

When the ten approved agent identities read it and a non-Memora identity attempts universal authoring.

Then UNIVERSAL read follows the approved tenant rule and non-authorized authoring is denied.

Measurable assertion: reads agree with the canonical contract; non-Memora authoring is rejected; promotion audit rows identify the actual actor/path.

Evidence: read responses, rejected write, audit records and IDs.

Failure: unauthorized write succeeds, approved reader cannot retrieve the record, or audit actor is inaccurate.

AC-04 — Complete cleanup

Given all synthetic records created by this matrix.

When the owning test identities delete them.

Then no test record remains visible and no unrelated record is changed.

Measurable assertion: every test ID returns absent after cleanup; test-marker search returns no hits.

Evidence: deletion receipts and final owner/service read-back.

Failure: any marker remains or unrelated record IDs are modified.

Live-proof route

Field | Value
proof_route_id | PROOF-MEM005-W5-R1
proof_mode | PRODUCTION_LIVE
target_server / target_host | Oracle Server 1
target_service | Memora.service, port 8002
target_environment | Production authorization and storage, synthetic test data only
entrypoint | /v1/memories, /v1/memories/{id}, /v1/memories/search, /v1/promotion/promote, /audit
trigger | Scripted identity/scope matrix using the approved agents and real credentials
input_fixture | Unique owner-tagged synthetic PRIVATE/SHARED/UNIVERSAL records
expected_observable_result | Exact post-remediation access matrix with no impersonation or scope leak
verification_method | Compare each identity/request/result to the canonical contract; verify audit rows and cleanup
evidence_destination | docs/collaboration/TASK-MEM-005-W5-R1-EVIDENCE.md
safety_constraints | Never print/copy credentials; no real memory records; no environment edits or rotation
cleanup_procedure | Owner-authorized deletion of only test records; search as owner and Memora to verify absence

Five-piece evidence contract

merged_commit_sha: new merge SHA only if a real source correction is required; otherwise record the source revision under test without inheriting R1/R2/R3 merges.

ci_run_url: exact-head regression run for the identity/scope matrix harness.

deploy_proof: current Memora revision plus proof the R1/R2/R3 changes are present in the active S1 process.

live_behavioral_probe: full matrix, promotion/read checks and cleanup results.

independent_verdict: non-author checks identity isolation, all access decisions and absence of secret leakage.

Required before admission: verify the exact canonical scope contract and that R1/R2/R3 are actually deployed on the current service. The filed export’s VERIFIED labels are not deployment proof.

6. TASK-MEM-008-R1 — Memora production write-path audit
BLOCKED_SOURCE — sizing/scope gate

Lineage and ownership

Field | Value
task_id | TASK-MEM-008-R1
legacy_source_ids | [TASK-MEM-008]
legacy_id / original_status | TASK-MEM-008 / DEPLOYED
original_evidence_summary | Export title says trace every agent write path into Oracle, plant/retrieve-verify each and fix silent-loss paths
record_disposition | OWNER_DECISION_REQUIRED until the accepted caller inventory and task split are supplied
component | Memora API write paths and Oracle persistence
affected_agents | Memora and each caller in the approved write-path inventory
task_type | Production write-path coverage
task_class / target_host | live_service / Oracle Server 1
priority / scoreboard_tier | P1 / P1_UNIVERSE

Problem and outcome

The brief describes a general Memora policy/contract task, but the filed title says something more specific and broader: every agent write path must be traced and verified against the production Oracle store. The current connector does not expose the completed caller inventory or the exact list of paths still unproven.

Canonical claim rule: When each caller in the owner-approved Memora write-path inventory performs its actual production write operation, Memora must persist the submitted record and return it on authenticated read-back, satisfying the inventory’s scope and durability assertions, without silently dropping the write or substituting local-only storage.

Scope in: only the exact write paths listed in the recovered MEM-008 source inventory.
Scope out: arbitrary policy redesign, unrelated retention changes, new cross-agent capabilities.

Sizing: XL — greater than 8 hours if all agent paths and any silent-loss repairs are included. The standard requires splitting XL work. No split records are created in this job because the user said not to design other records. This record is therefore not a valid single-worker assignment yet.

Dependencies

Dependency | Lane / service | Exact prerequisite | Independence
MEM-008 source inventory | MEMORA | Retrieve the original list of every caller and API path; not present in the board export | Blocks exact coverage assertion
TASK-MEM-CANON-01 | MEMORA | Retrieve the write/read durability contract | Blocks expected result
TASK-MEM-CANON-04 | MEMORA | Retrieve the canonical integration contract | Blocks caller-specific assertions
Memora Oracle runtime | MEMORA / Oracle Server 1:8002 | Current database backend and durable receipt confirmed from real write responses | Required for all paths

Acceptance criteria

AC-01 — Approved caller inventory

Given the original MEM-008 acceptance and its caller/write-path inventory.

When the worker reconciles the inventory against the deployed Memora callers.

Then every required caller/path must have an explicit status: covered, failed, or not executable.

Measurable assertion: no unnamed or assumed caller is counted as verified; every item maps to a concrete endpoint/action.

Evidence: caller inventory, source locations, host/service mapping and disposition for each path.

Failure: missing inventory, inferred callers or a partial sample represented as “every path”.

AC-02 — Real write and read-back per listed path

Given one approved synthetic fixture per inventoried caller.

When each actual client path performs its write and authenticated read-back.

Then each path must return the exact written record from Oracle-backed Memora.

Measurable assertion: each inventory item has a unique record ID, exact content match and truthful durable storage receipt.

Evidence: caller identity, request/response, record ID, content hash, backend/durability and read-back.

Failure: mocked caller, missing record, local-only fallback or silent failure.

AC-03 — Silent loss and cleanup

Given all write/read attempts.

When the worker reconciles receipts and removes the test records.

Then every error must be observable and no test data may remain.

Measurable assertion: every submitted write maps to success or explicit failure; every created test ID is absent after cleanup.

Evidence: per-caller outcome report, audit evidence, deletion receipts and final searches.

Failure: a request disappears without a corresponding outcome, or cleanup affects unrelated data.

Live-proof route

Field | Value
proof_route_id | PROOF-MEM008-R1
proof_mode | PRODUCTION_LIVE
target_server / target_host | Oracle Server 1
target_service | Memora.service, port 8002
target_environment | Production Oracle-backed Memora, synthetic test records
entrypoint | Actual caller-specific write paths from the recovered MEM-008 inventory
trigger | Each inventoried caller executes its real write and read-back
input_fixture | Unique synthetic marker per caller/path
expected_observable_result | Every listed write is durably retrievable and has an explicit outcome
verification_method | Per-path correlation of caller, record ID, backend, content and retrieval
evidence_destination | docs/collaboration/TASK-MEM-008-R1-EVIDENCE.md
safety_constraints | No writes outside the approved test fixtures; no credentials in evidence
cleanup_procedure | Delete only created records and verify absence

Five-piece evidence contract: merged SHA for any necessary write-path correction; exact-head CI URL; deployed S1 Memora revision; per-path live write/read results; non-author independent verdict.

Required before admission: recover the caller inventory and owner-approved split. A single 2–6-hour worker task cannot truthfully claim full coverage of an unspecified fleet-wide write-path set.

7. TASK-IG-WEB-03-R1 — Memory Galaxy browser data contract
BLOCKED_SOURCE — target-service mismatch

Lineage and ownership

Field | Value
task_id | TASK-IG-WEB-03-R1
legacy_source_ids | [TASK-IG-WEB-03]
legacy_id / original_status | TASK-IG-WEB-03 / DEPLOYED
original_evidence_summary | Export title describes Memory Galaxy using /api/memory/browser and honest thread labelling
record_disposition | ACTIVE_RECREATE candidate
component | Memory browser endpoint and its Memora-backed data
affected_agents | FRIDAY, Memora
task_type | Production web-surface data contract verification
task_class / target_host | live_service / Oracle Server 1
priority / scoreboard_tier | P1 / P1_UNIVERSE

Problem and outcome

The connector finds /api/memory/browser in FRIDAY/src/friday/api/server.py and its regression suite in FRIDAY/tests/test_memory_browser_gate.py. That is a FRIDAY-owned endpoint, not a Memora /v1 endpoint. The latest FRIDAY service check on Oracle Server 1 returned inactive. A direct Memora query cannot alone prove the browser endpoint or web rendering contract.

Canonical claim rule: When the Memory Galaxy browser requests the approved memory dataset, the FRIDAY browser endpoint must return actual Memora-backed records with truthful source/thread labels and no placeholder records, satisfying the exact browser response schema, without fabricating data or exposing private content.

Scope in: Memora-backed browser data, record provenance and thread labelling.
Scope out: redesigning the Memory Galaxy UI or replacing FRIDAY’s browser endpoint.

Sizing: M — 4.0 hours.

Dependencies

Dependency | Lane / service | Exact prerequisite | Independence
/api/memory/browser owner | FRIDAY | Verify the endpoint’s current host and deployed revision | Blocks current target-host route
FRIDAY/tests/test_memory_browser_gate.py | FRIDAY | Retrieve current response schema and allowed-origin contract | Blocks exact browser assertions
Memora service | MEMORA / Oracle Server 1:8002 | Active Oracle-backed Memora revision | Required as data source
TASK-MEM-CANON-04 | MEMORA | Retrieve canonical memory-browser data contract | Not found in connector workspace

Acceptance criteria

AC-01 — Real Memora-backed record

Given a synthetic browser marker stored through Memora’s actual write API.

When the browser endpoint requests its data.

Then the response must contain that actual stored record.

Measurable assertion: returned record ID and content match Memora; source/thread metadata comes from the real record.

Evidence: Memora write receipt, browser API response and record read-back.

Failure: placeholder/demo record is returned or the marker is absent.

AC-02 — Honest labelling and scope

Given the real response and an owner-private canary.

When the browser endpoint renders/returns the dataset for its permitted caller.

Then each returned thread/source label must match its actual origin, and private data must not leak.

Measurable assertion: every result maps to a real record ID and allowed scope; no label is generated for a missing origin.

Evidence: redacted response, scope identity and record provenance.

Failure: fake label, placeholder record or unauthorized private record.

AC-03 — No stale marker after cleanup

Given the browser marker created for this test.

When it is deleted by its owner and the browser endpoint is queried again.

Then the marker must no longer be returned.

Measurable assertion: zero results with the unique marker after cleanup.

Evidence: deletion receipt and subsequent endpoint response.

Failure: deleted marker remains visible or unrelated records disappear.

Live-proof route

Field | Value
proof_route_id | PROOF-IGWEB03-R1
proof_mode | PRODUCTION_LIVE
target_server / target_host | Oracle Server 1 — subject to source-host confirmation
target_service | Memora 8002 and FRIDAY /api/memory/browser
target_environment | Production with a synthetic memory marker
entrypoint | Memora write/read API plus real /api/memory/browser endpoint
trigger | Create marker, query browser data, delete marker, query again
input_fixture | Unique synthetic marker with approved scope
expected_observable_result | Real marker returned once with truthful labels, then absent after deletion
verification_method | Correlate browser response IDs with Memora record IDs and provenance
evidence_destination | docs/collaboration/TASK-IG-WEB-03-R1-EVIDENCE.md
safety_constraints | No private-memory enumeration or UI publication
cleanup_procedure | Delete only the marker and verify browser absence

Five-piece evidence contract: merged SHA; exact-head CI URL; deploy proof for the endpoint host and Memora; browser-to-Memora live probe; non-author verdict.

Required before admission: FRIDAY must be active on the approved target host and the endpoint’s current owner/host must be confirmed. The S1 FRIDAY unit is inactive, so this is BLOCKED_SOURCE.

8. TASK-MEM-017-R1 — three consecutive cross-session recall runs
BLOCKED_SOURCE

Lineage and ownership

Field | Value
task_id | TASK-MEM-017-R1
legacy_source_ids | [TASK-MEM-017]
legacy_id / original_status | TASK-MEM-017 / BLOCKED
original_evidence_summary | Export title: prove cross-session memory recall through FRIDAY, three consecutive live runs
record_disposition | ACTIVE_RECREATE candidate
component | Memora store/retrieval and FRIDAY cross-session recall
affected_agents | FRIDAY, Memora
task_type | Cross-session memory retrieval verification
task_class / target_host | live_service / Oracle Server 1
priority / scoreboard_tier | P1 / P1_UNIVERSE

Problem and outcome

The supplied brief says MEM-017 still needs a real operation and read-back. The export records the original as BLOCKED and specifically requires three consecutive live runs. TASK-P22-01 later proved one cross-session cycle, but it does not itself establish three consecutive cycles. The present FRIDAY S1 service is inactive, so the original route cannot currently be run on the required host.

Canonical claim rule: When FRIDAY stores a unique synthetic memory in session A and retrieves it in a later session through the actual Memora path, the system must return that exact memory in each of three consecutive independent runs, satisfying the three-run requirement, without local-only fallback, stale substitution or cross-owner leakage.

Scope in: three independent store/recall cycles with separate unique markers.
Scope out: general recall-ranking quality guarantees beyond the exact seeded markers; changing the retrieval model.

Sizing: M — 6.0 hours.

Dependencies

Dependency | Lane / service | Exact prerequisite | Independence
TASK-MEM-CANON-01 | MEMORA | Retrieve three-section/write-read canonical rules | Not found in connector workspace
TASK-MEM-CANON-04 | MEMORA | Retrieve recall/cross-session contract | Not found in connector workspace
FRIDAY memory tool | FRIDAY | Active chat path on Oracle Server 1 or owner-approved route to the caller | Blocks live run
Memora service | MEMORA / Oracle Server 1:8002 | Active revision and Oracle durability confirmed | Required for every cycle

Acceptance criteria

AC-01 — Three independent stores

Given three unique synthetic markers and the approved owner identity.

When each is stored through FRIDAY’s real Memora tool in its own session.

Then every write must create a real record.

Measurable assertion: three distinct record IDs; each write reports success; each marker can be read by the owner directly from Memora.

Evidence: session IDs, write responses, record IDs and direct read-backs.

Failure: any marker is not stored, any write is only local, or any ID is reused unexpectedly.

AC-02 — Three later-session recalls

Given the three stored markers and three later sessions.

When FRIDAY is asked to recall each marker through the normal recall path.

Then each run must retrieve the matching marker.

Measurable assertion: 3/3 later-session recalls return the corresponding unique marker and record ID.

Evidence: redacted prompts/responses, session IDs, tool invocation metadata and Memora search results.

Failure: any run misses the exact marker, uses a test double or returns an unrelated record.

AC-03 — No local fallback or leakage

Given the three completed cycles.

When the worker reconciles Memora service logs and owner/outsider access results.

Then all successes must be attributable to Memora and remain within the approved owner scope.

Measurable assertion: no local-only fallback reported as remote success; outsider cannot retrieve owner-private canaries.

Evidence: Memora operation receipts, redacted logs and outsider denial.

Failure: success cannot be tied to Memora, private content leaks, or a failed remote write is represented as success.

Live-proof route

Field | Value
proof_route_id | PROOF-MEM017-R1
proof_mode | PRODUCTION_LIVE
target_server / target_host | Oracle Server 1
target_service | Memora 8002 and FRIDAY’s actual memory tool path
target_environment | Production, synthetic test records
entrypoint | FRIDAY chat memory tool → Memora write/search/read APIs
trigger | Three separate session-A stores followed by session-B recalls
input_fixture | Three unique synthetic owner-private markers
expected_observable_result | 3/3 exact cross-session recalls
verification_method | Match session, request, record ID and exact content across both services
evidence_destination | docs/collaboration/TASK-MEM-017-R1-EVIDENCE.md
safety_constraints | No personal secrets or existing user memory changes
cleanup_procedure | Delete only the three test markers and verify absence

Five-piece evidence contract: merged SHA for any required fix/harness; exact-head CI URL; FRIDAY/Memora deploy proof; all three live cycles; non-author reviewer verifies the three independent chains.

Required before admission: retrieve the canonical workflow contracts and restore/confirm an active FRIDAY caller on Oracle Server 1. Until then it is BLOCKED_SOURCE.

4. Blocked-source and closure records

These four entries do not receive new standalone Memora task designs. Their source evidence does not support the supplied brief as a new Memora-only outcome.

3. TASK-MEM-005 — CLOSE_SUPERSEDED

The board export identifies the original task as B9/B10: forget command and correction-supersede memory edit. The activity log records that the live production sequence was completed on 2026-11-11: remember marker, correct it, recall only the superseding value, then forget the marker and confirm it is no longer recalled. It also records the 34/34 test result. The supplied generic “reliable storage and retrieval across sections” claim is not the exact B9/B10 objective.

Disposition: CLOSE_SUPERSEDED — preserve the existing record and evidence; do not recreate the B9/B10 behaviour under a generic write/read title.

Source: ACTIVITY_LOG.md.

9. TASK-P11-20 — BLOCKED_SOURCE

The export’s title identifies this as Forge first self-upgrade slice — one task-level Memora lesson per DAG run, not a Memora standalone service task. The retrieved TASK-P11-20-EVIDENCE.md says the task-level write was added after the DAG loop, but that checkpoint explicitly said live proof was still owed; it also records merged NO / deployed NO at that checkpoint. The export later lists the record as MERGED, demonstrating a source-state discrepancy that must be reconciled before any successor.

Disposition: BLOCKED_SOURCE — missing current authoritative board/evidence chain, and the actual outcome belongs to Forge’s DAG-to-Memora path. Do not create a Memora-only task from this brief.

Source: TASK-P11-20-EVIDENCE.md.

10. TASK-P19-22 — MERGE_DUPLICATE

The source is the Memora 401 Invalid agent credentials repair leg. Its code fix changed FRIDAY’s dispatch to use the caller’s key and the correct X-Agent-Name identity. The later P22-10 evidence found stale environment overrides masking that code fix, removed them under approval, restarted FRIDAY, then completed a real Memora query dispatch with three real memories returned.

Disposition: MERGE_DUPLICATE into TASK-P22-10 for the shared credential-rejection behaviour. Preserve P19-22’s code history; do not recreate the same 401 fix as a second Memora reliability task.

Source: TASK-P19-22-EVIDENCE.md and TASK-P22-10-EVIDENCE.md.

11. TASK-P22-10 — CLOSE_SUPERSEDED for the specific 401 repair

The narrow P22-10 objective was to remove the stale Memora dispatch key and auth-header overrides that prevented the deployed P19-22 fix from working. The evidence confirms the two override lines were removed, FRIDAY restarted, the correct FRIDAY_API_KEY fingerprint matched Memora’s expected caller key, and a real bus query completed with three Memora records returned. The report explicitly left the wider P20-07 united chain awaiting a later re-run; that is a distinct cross-agent chain, not an unproven Memora 401 fix.

Disposition: CLOSE_SUPERSEDED for the P22-10 401 repair objective. Do not turn its unresolved wider chain into a generic “Memora memory reliability” task.

Source: TASK-P22-10-EVIDENCE.md.

13. TASK-P22-01 — CLOSE_SUPERSEDED

The P22-01 source is the proactive cross-session recall re-probe. Its final checkpoint records a successful later-session recall: after the marker was stored, a later FRIDAY session retrieved the marker in four surfaced memories, with memory_recall=true, remembered_count=4 and no Memora service error. The evidence also honestly records an earlier ranking miss when the seed word was not present in the recall prompt.

Disposition: CLOSE_SUPERSEDED — the cross-session cycle itself was proved. Do not recreate a generic P22-01 write/read task. The ranking limitation remains a separate, more specific retrieval-quality question and is not included in this job.

Source: TASK-P22-01-EVIDENCE.md.

5. Remaining source blockers
1. TASK-WF-015 — source and owner conflict

The export records an IN_PROGRESS unified owner-workflow/shared-memory/research task. The connector workspace also contains a separate TASK-WF-015-INFERENCE-001 entry. The current source does not establish the exact Memora leg or whether the proposed Memora successor would duplicate the active owner workflow.

Required source: authoritative current WF-015 record, its Memora sub-contract, current owner/branch and the exact shared workflow contract. Until then OWNER_DECISION_REQUIRED / BLOCKED_SOURCE.

7. TASK-IG-WEB-03 — FRIDAY endpoint is not the Memora service

The browser endpoint is in FRIDAY’s API source and has a FRIDAY test file. The supplied route says Memora 8002, but the web surface endpoint is /api/memory/browser, owned by FRIDAY. The current FRIDAY service check on Oracle Server 1 is inactive.

Required source: current host for the browser endpoint, current FRIDAY deployment revision, and the approved Memora-to-browser data contract. Until then BLOCKED_SOURCE.

12. TASK-P22-317 — source unavailable / host mismatch

The export title is “FRIDAY-Server Memora credential fix (F1 follow-up, WAVE 54 #3133 FAIL)”, not a generic Memora service operation. TASK-P22-317 evidence could not be located in the connector workspace. Its exact F1 condition, credential caller and live proof host cannot be inferred from the title.

Required source: TASK-P22-317 evidence, the exact F1 failing request and current FRIDAY-Server deployment/credential contract. Until then BLOCKED_SOURCE.

6. TASK-MEM-008 — split/coverage decision required

The source title requires tracing every agent write path into production Oracle storage. That is not the same as the brief’s generic examples of scoping, retention, promotion or recall. Without the exact caller inventory, it is impossible to assert completeness. If the original all-agent scope stands, it is likely too broad for one 2–6-hour task and must be split or narrowed by the owner before admission.

Required source: original MEM-008 caller/write-path inventory and the accepted coverage list. The proposed task remains OWNER_DECISION_REQUIRED / BLOCKED_SOURCE.

6. Evidence contract and release decision

For each of the seven candidate designs (WF-015, BRAIN-002, F821, MEM-005-W5, MEM-008, IG-WEB-03, MEM-017), the five evidence fields must start empty and be populated only by actual execution:

Evidence field | Required evidence
merged_commit_sha | Actual merge SHA for the task’s code/test/probe correction; no inherited legacy SHA
ci_run_url | Exact-head CI run that includes the relevant test/contract checks
deploy_proof | Oracle Server 1 deployment revision and running Memora process/code match
live_behavioral_probe | Real task-specific write/read/recall/authorization evidence on Memora 8002
independent_verdict | Named non-author review confirming the evidence and scope

Any record that has no code change must not invent a merge SHA; the missing piece must be resolved under the owner’s evidence policy before it is called production-verified.

Final admission result: 13 source IDs reconciled against the available export; 4 existing objectives closed/merged out of new work; 9 provisional design candidates remain, but only TASK-MEM-005-W5-R1 currently has a narrow, independently verifiable post-remediation Memora outcome. The other candidates remain blocked by the exact source, dependency or host gaps named above. Zero are READY_POOL today.

No board records were changed.

--- End of verbatim Set 5 reply ---
