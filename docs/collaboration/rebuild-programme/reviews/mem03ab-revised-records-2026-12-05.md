# RECORD 1 — TASK-B1C17-MEM-03A (REVISED)

task_id: TASK-B1C17-MEM-03A
title: Memora credential boundary — own-key authentication, cross-agent impersonation, retired credentials, OBO privilege matrix and FRIDAY shared-store recall
record_disposition: ACTIVE_RECREATE
recreates: TASK-MEM-005-R1
legacy_source_ids: ["TASK-MEM-005-R1", "TASK-B1C17-MEM-03"]
parent: TASK-B1C17-MEM-03 (retained as SUPERSEDED_BY_SPLIT)
supersedes: TASK-B1C17-MEM-03
duplicate_of: null
source_record_url: TO_BE_PINNED — BLOCKING-REVISE
source_board_state: TO_BE_PINNED — BLOCKING-REVISE
recreation_batch: Batch 1c Part 2
created_at: 2026-12-05
schema_version: TASK-STANDARD-v1.1
original_status: TO_BE_PINNED — BLOCKING-REVISE
original_evidence_summary: TO_BE_PINNED — BLOCKING-REVISE
author: ChatGPT
task_class: live_service
lane: MEMORA
priority: P1
scoreboard_tier: P1_UNIVERSE
component: Memora
task_type: TO_BE_PINNED — BLOCKING-REVISE
worker_queue: TO_BE_PINNED — BLOCKING-REVISE
assigned_worker: ""
affected_agents: TO_BE_PINNED — CLAIM-TIME PIN — the current fleet agent list, resolved from the actual current fleet via ONE deterministic live-host command and frozen in the Claim Header before probe; do not assume a historical six-host deployment remains unchanged.
target_host: Oracle Server 1
affected_hosts: [Oracle Server 1, Oracle Server 2, FRIDAY-Server, Stratex-Server, VyralX-Server, IntelX-Server] — subject to claim-time confirmation of the actual current fleet; do not assume the historical six-host deployment remains unchanged.
size_band: M
estimated_worker_hours: 5
dependency_status: CLEAR
gate_verdict: REVISE — READY_FOR_POOL: NO

## Problem / impact / outcome

Problem: The Memora credential boundary has not been proved live: whether every active agent can authenticate with its own dedicated key, whether an agent can impersonate another agent, whether retired shared keys are still accepted, whether on-behalf-of (OBO) delegation respects its configured authorization boundary, and whether FRIDAY can complete a shared-store recall without a 401.
Impact: This is a foundational prerequisite for the other Memora proofs (parent design). Until this record passes, no dependent Memora proof can claim a sound credential boundary.
Outcome: The credential separation matrix is executed live with dedicated test credentials, every case matches its authorization boundary, and FRIDAY completes one shared-store recall without 401 — all without exposing secrets and without printing, committing, exporting or including plaintext API keys in evidence.

original_claim: TO_BE_PINNED — BLOCKING-REVISE — preserved verbatim from the parent; the verbatim parent claim text is not pinned in the sources supplied, so it is not reproduced here.

expected_deliverables:
- Sanitized credential matrix with HTTP outcomes for each active agent, no plaintext keys.
- Sanitized impersonation-attempt outcome(s), HTTP 401, no plaintext keys.
- Sanitized retired-key submission outcome, HTTP 401, no plaintext keys.
- Sanitized OBO matrix with the HTTP outcome of each of the four AC-04 cases, no plaintext keys.
- Sanitized FRIDAY shared-store recall trace showing successful recall completion without 401, no plaintext keys.
- The five-piece evidence contract in § Five-piece evidence contract — PENDING, with all five pieces landed.

## canonical_claim

When every active agent performs its own-key operation on Memora with its dedicated test credential, when an agent attempts to authenticate as another agent, when a retired shared key is submitted to Memora, when the four OBO cases are executed on the pinned OBO endpoints, and when FRIDAY performs one shared-store recall, satisfying the measurable assertion that every active agent's own-key authorized operation returns HTTP 200, every cross-agent impersonation attempt returns 401, every retired shared key submission returns 401, every OBO case matches its authorization boundary (Master OBO 403, granted FRIDAY OBO read 200, FRIDAY OBO write without write permission 403, ungranted OBO read 403), and FRIDAY completes one shared-store recall successfully without 401, without exposing secrets and without printing, committing, exporting or including plaintext API keys in evidence.

## scope_in

- Parent AC-01 own-key authentication for each active agent, using that agent's dedicated {AGENT}_MEMORA_API_KEY.
- Parent AC-02 cross-agent impersonation.
- Parent AC-03 retired credentials.
- Parent AC-04 OBO privilege matrix (the four cases stated in AC-04).
- The FRIDAY-recall part of parent AC-06 only: FRIDAY must also complete one shared-store recall without 401.
- Oracle Server 1 authenticated matrix and current fleet environment inspection.

## scope_out

- Client-key precedence (memora_cloud_fallback resolution) — that is TASK-B1C17-MEM-03B.
- Live polling, probe.coordinator envelope, and Futuris /v1/events cursor advance — that is TASK-B1C17-MEM-03B.
- Any claim based on the historical six-host deployment assumed unchanged — the worker must build the matrix from the actual current fleet.
- Any evidence containing plaintext API keys.

## Sizing / execution

sizing_rationale: M / 5h is within the 2–6h band.
implementation_approach: Execute the credential separation matrix live on Oracle Server 1:8002 with dedicated test credentials for each active agent, using the actual current fleet; execute the cross-agent impersonation, retired-key, and four-case OBO matrix; and execute one FRIDAY shared-store recall; sanitize all evidence and include no plaintext API keys.
affected_files_or_services: Memora (:8002) on Oracle Server 1. Exact file paths: TO_BE_PINNED — CLAIM-TIME PIN — resolved via a deterministic repo/host command and frozen in the Claim Header before probe.
test_fixtures: Dedicated test credentials per agent (labelled references only, never plaintext) — TO_BE_PINNED — CLAIM-TIME PIN; retired shared key reference(s) (labelled only, never plaintext) — TO_BE_PINNED — CLAIM-TIME PIN; the configured OBO delegation permissions and exact endpoints for the four AC-04 cases — TO_BE_PINNED — BLOCKING-REVISE; FRIDAY shared-store recall command and shared-store reference — TO_BE_PINNED — BLOCKING-REVISE.
resource_requirements: Live access to Memora on Oracle Server 1:8002; inspection of the actual current fleet host environments without exposing secrets; dedicated test credentials per agent.
risk_level: TO_BE_PINNED — BLOCKING-REVISE
rollback_plan: If the matrix or recall fails, or the probe is aborted, remove the dedicated test credentials created for the probe, restore the prior credential configuration, and confirm no test credential remains active and no plaintext key remains in any evidence. Exact restore steps: TO_BE_PINNED — BLOCKING-REVISE.

## acceptance_criteria

### AC-01 — Own-key authentication — parent AC-01
statement: Each active agent, using its own dedicated key, is authorized on Memora.
Given: Each active agent's dedicated {AGENT}_MEMORA_API_KEY. (Agent list: TO_BE_PINNED — CLAIM-TIME PIN — the worker must build the matrix from the actual current fleet via ONE deterministic live-host command, rather than assume a historical six-host deployment remains unchanged; resolved list frozen in the Claim Header before probe.)
When: That agent accesses Memora using its own key.
Then: Its authorized operation returns HTTP 200.
measurable_assertion: For every active agent in the frozen claim-time fleet list, that agent's authorized operation using its own dedicated key returns HTTP 200.
failure_condition: FAIL if a valid active agent receives 401 or 403.
evidence: Sanitized credential matrix with HTTP outcomes for each active agent; no plaintext keys. (Artefact location/format: TO_BE_PINNED — BLOCKING-REVISE.)
source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-01; GATE_BATCH1C_PART2.md (allocated to MEM-03A, TASK-MEM-005-R1).

### AC-02 — Cross-agent impersonation — parent AC-02
statement: An agent cannot authenticate as another agent.
Given: An agent's own valid credential.
When: It attempts to authenticate as another agent.
Then: The operation returns 401.
measurable_assertion: Every cross-agent impersonation attempt returns HTTP 401.
failure_condition: FAIL if cross-agent impersonation succeeds.
evidence: Sanitized impersonation-attempt outcome(s), HTTP 401, no plaintext keys. (Artefact location/format: TO_BE_PINNED — BLOCKING-REVISE.)
source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-02; GATE_BATCH1C_PART2.md (allocated to MEM-03A, TASK-MEM-005-R1).

### AC-03 — Retired credentials — parent AC-03
statement: A retired shared key is no longer accepted by Memora.
Given: A retired shared key. (Which retired shared key or keys, by labelled reference only, never in plaintext: TO_BE_PINNED — CLAIM-TIME PIN — resolved from host/vault metadata at claim time via a deterministic command; labelled reference only, frozen in the Claim Header before probe.)
When: It is submitted to Memora.
Then: It returns 401.
measurable_assertion: Every retired shared key submission returns HTTP 401.
failure_condition: FAIL if retired credentials remain accepted.
evidence: Sanitized retired-key submission outcome, HTTP 401, no plaintext keys. (Artefact location/format: TO_BE_PINNED — BLOCKING-REVISE.)
source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-03; GATE_BATCH1C_PART2.md (allocated to MEM-03A, TASK-MEM-005-R1).

### AC-04 — OBO privilege matrix — parent AC-04
statement: Every OBO case matches its configured authorization boundary.
Given: The configured on-behalf-of delegation permissions. (Exact OBO permission configuration and exact endpoints for the four cases: TO_BE_PINNED — BLOCKING-REVISE — exact endpoints and expected matrix contract must be pinned in the task spec (test_fixtures / live_proof_route) before READY_POOL.)
When: The following cases are executed: Master credential attempting OBO: HTTP 403. Granted FRIDAY OBO read: HTTP 200. FRIDAY OBO write without write permission: HTTP 403. Ungranted OBO read: HTTP 403.
Then: Every result matches its authorization boundary.
measurable_assertion: Master OBO returns HTTP 403, granted FRIDAY OBO read returns HTTP 200, FRIDAY OBO write without write permission returns HTTP 403, and ungranted OBO read returns HTTP 403.
failure_condition: FAIL if a forbidden operation succeeds or a granted read is unnecessarily denied.
evidence: Sanitized OBO matrix with the HTTP outcome of each of the four cases, no plaintext keys. (Artefact location/format: TO_BE_PINNED — BLOCKING-REVISE.)
source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-04; GATE_BATCH1C_PART2.md (allocated to MEM-03A, TASK-MEM-005-R1).

### AC-05 — FRIDAY shared-store recall — parent AC-06, FRIDAY-recall part only
statement: FRIDAY completes one shared-store recall without 401.
Given: FRIDAY accessing the Memora shared store with its own dedicated key. (Exact FRIDAY recall command and shared-store reference: TO_BE_PINNED — BLOCKING-REVISE — required in live_proof_route (entrypoint, input_fixture) before READY_POOL.)
When: FRIDAY completes one shared-store recall.
Then: The recall completes without 401. (No HTTP 200 is claimed for this recall in the parent design, so none is claimed here.)
measurable_assertion: FRIDAY completes one shared-store recall successfully, with no 401 at any step of the recall. A merely non-401 response that is not a successful recall completion does not satisfy this AC, and no HTTP 200 is claimed.
failure_condition: FAIL if the recall returns 401 at any step, or if the recall does not complete successfully.
evidence: FRIDAY recall trace, sanitized, no plaintext keys. (Artefact location/format: TO_BE_PINNED — BLOCKING-REVISE.)
source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-06 (FRIDAY-recall part only; the polling/cursor part of AC-06 is in TASK-B1C17-MEM-03B); GATE_BATCH1C_PART2.md (FRIDAY recall allocated to MEM-03A).

## dependencies

dependencies: None. This is a foundational prerequisite for the other Memora proofs (parent design).
dependency_status: CLEAR
downstream / consumers: Known downstream: MEM-01, MEM-02. (Gate-resolved: complete downstream list beyond MEM-01 and MEM-02 is a non-mandatory field; the TO_BE_PINNED on the downstream list is removed.)

## lifecycle

implemented: false
tested: false
merged: false
deployed: false
production_verified: false
readiness: NOT READY_FOR_POOL until a Gemini gate passes this record.

## Five-piece evidence contract — PENDING

1. Merged SHA covering credential separation — PENDING. (SHA value: TO_BE_PINNED — EVIDENCE-PENDING.)
2. Passing CI URL containing the complete identity and OBO test matrix for this child (AC-01 to AC-05) — PENDING. (CI URL: TO_BE_PINNED — EVIDENCE-PENDING.)
3. Deployment SHA for Memora — PENDING. (SHA value: TO_BE_PINNED — EVIDENCE-PENDING. Scope: TO_BE_PINNED — BLOCKING-REVISE — the scope/deploy contract must state explicitly whether only Memora is deployed or if client configs are also deployed; do not assume Memora-only.)
4. Sanitized credential matrix, HTTP outcomes and FRIDAY recall trace — PENDING. (TO_BE_PINNED — EVIDENCE-PENDING.) No plaintext API keys in any piece.
5. Independent security reviewer verifies the matrix without seeing plaintext keys — PENDING. (Reviewer identity and verdict artefact: TO_BE_PINNED — EVIDENCE-PENDING.)

## live_proof_route

proof_route_id: TO_BE_PINNED — BLOCKING-REVISE
proof_mode: PRODUCTION_LIVE
target_server: Oracle Server 1
target_service: Memora (:8002)
target_environment: TO_BE_PINNED — BLOCKING-REVISE
entrypoint: TO_BE_PINNED — BLOCKING-REVISE — exact deterministic live-host command(s) for the Oracle Server 1:8002 authenticated matrix and for the FRIDAY recall are required in live_proof_route (entrypoint, trigger) before READY_POOL.
trigger: TO_BE_PINNED — BLOCKING-REVISE — exact deterministic live-host command(s) for the Oracle Server 1:8002 authenticated matrix and for the FRIDAY recall.
input_fixture: Dedicated test credentials per agent (labelled references only — TO_BE_PINNED — CLAIM-TIME PIN); retired shared key reference(s) (labelled only — TO_BE_PINNED — CLAIM-TIME PIN); OBO permission configuration and exact endpoints (TO_BE_PINNED — BLOCKING-REVISE); FRIDAY recall command and shared-store reference (TO_BE_PINNED — BLOCKING-REVISE).
expected_observable_result: Every active agent's own-key operation returns HTTP 200; cross-agent impersonation returns 401; a retired shared key returns 401; every OBO case matches its authorization boundary (Master OBO 403, granted FRIDAY OBO read 200, FRIDAY OBO write without write permission 403, ungranted OBO read 403); FRIDAY completes one shared-store recall successfully without 401.
verification_method: TO_BE_PINNED — BLOCKING-REVISE — the Claim Header exact format and the ONE deterministic live-host command per claim are required before pool admission; each claim-time resolution is bound to ONE deterministic live-host command, and the resolved path and sha256 are frozen into a Claim Header BEFORE the behavioural probe.
evidence_destination: TO_BE_PINNED — BLOCKING-REVISE — evidence artefact locations/formats for all ACs are required before pool admission.
safety_constraints: Never print, commit, export or include plaintext API keys in evidence. Dedicated test credentials only, labelled references only.
cleanup_procedure: Remove the dedicated test credentials created for the probe, confirm no test credential remains active, and confirm no plaintext key remains in any evidence. (Exact cleanup steps: TO_BE_PINNED — BLOCKING-REVISE.)
Note, from the parent design: the recent Memora journal already shows incoming event polling from Oracle Server 2, including Futuris cursor requests. That is evidence of active polling requests, not yet proof of the full credential matrix.

## Gate-resolved items (not TO_BE_PINNED)

- task_class: live_service.
- Lifecycle state names: implemented, tested, merged, deployed, production_verified (all false).
- Per-AC gate, weight, scope, and per-AC lifecycle: removed — not TASK-STANDARD-v1.1 fields; lifecycle is task-level.
- Downstream beyond MEM-01 and MEM-02: non-mandatory field; Known downstream: MEM-01, MEM-02.

## TO_BE_PINNED — TASK-B1C17-MEM-03A (complete)

- source_record_url — BLOCKING-REVISE
- source_board_state — BLOCKING-REVISE
- original_claim (verbatim from parent) — BLOCKING-REVISE
- original_status — BLOCKING-REVISE
- original_evidence_summary — BLOCKING-REVISE
- task_type — BLOCKING-REVISE
- worker_queue — BLOCKING-REVISE
- risk_level — BLOCKING-REVISE
- Current fleet agent list / affected_agents — CLAIM-TIME PIN
- Dedicated test credential references per agent (labelled only, never plaintext) — CLAIM-TIME PIN
- Retired shared key reference(s) for AC-03 (labelled only, never plaintext) — CLAIM-TIME PIN
- Exact live-host command(s) for the Oracle Server 1:8002 authenticated matrix and for the FRIDAY recall — BLOCKING-REVISE
- OBO delegation permission configuration and exact endpoints for the four AC-04 cases — BLOCKING-REVISE
- FRIDAY shared-store recall exact command and shared-store reference (AC-05) — BLOCKING-REVISE
- Whether additional deployment SHAs beyond Memora are required — BLOCKING-REVISE
- Claim Header exact format and the ONE deterministic live-host command per claim — BLOCKING-REVISE
- Evidence artefact locations/formats (all ACs) — BLOCKING-REVISE
- live_proof_route: proof_route_id — BLOCKING-REVISE
- live_proof_route: target_environment — BLOCKING-REVISE
- live_proof_route: entrypoint — BLOCKING-REVISE
- live_proof_route: trigger — BLOCKING-REVISE
- live_proof_route: verification_method — BLOCKING-REVISE
- live_proof_route: evidence_destination — BLOCKING-REVISE
- live_proof_route: cleanup_procedure (exact steps) — BLOCKING-REVISE
- rollback_plan (exact restore steps) — BLOCKING-REVISE
- affected_files_or_services: exact file paths — CLAIM-TIME PIN
- Merged SHA covering credential separation — EVIDENCE-PENDING
- Passing CI URL containing the complete identity and OBO test matrix (AC-01 to AC-05) — EVIDENCE-PENDING
- Deployment SHA for Memora — EVIDENCE-PENDING
- Sanitized credential matrix, HTTP outcomes and FRIDAY recall trace (five-piece contract piece 4) — EVIDENCE-PENDING
- Independent security reviewer identity and verdict artefact — EVIDENCE-PENDING

---

# RECORD 2 — TASK-B1C17-MEM-03B (REVISED)

task_id: TASK-B1C17-MEM-03B
title: Memora client-key resolution — Futuris/Stratex memora_cloud_fallback precedence, live polling and Futuris /v1/events cursor advance
record_disposition: ACTIVE_RECREATE
recreates: TASK-MEM-005-R2
legacy_source_ids: ["TASK-MEM-005-R2", "TASK-B1C17-MEM-03"]
parent: TASK-B1C17-MEM-03 (retained as SUPERSEDED_BY_SPLIT)
supersedes: TASK-B1C17-MEM-03
duplicate_of: null
source_record_url: TO_BE_PINNED — BLOCKING-REVISE
source_board_state: TO_BE_PINNED — BLOCKING-REVISE
recreation_batch: Batch 1c Part 2
created_at: 2026-12-05
schema_version: TASK-STANDARD-v1.1
original_status: TO_BE_PINNED — BLOCKING-REVISE
original_evidence_summary: TO_BE_PINNED — BLOCKING-REVISE
author: ChatGPT
task_class: live_service
lane: MEMORA
priority: P1
scoreboard_tier: P1_UNIVERSE
component: Memora
task_type: TO_BE_PINNED — BLOCKING-REVISE
worker_queue: TO_BE_PINNED — BLOCKING-REVISE
assigned_worker: ""
affected_agents: Futuris, Stratex — the actual Futuris and Stratex client environments. (Futuris client host: TO_BE_PINNED — CLAIM-TIME PIN — see affected_hosts clarification below.)
target_host: Oracle Server 1
affected_hosts: [Oracle Server 1, IntelX-Server, Stratex-Server]
affected_hosts_clarification:
- Oracle Server 1: Memora host (:8002).
- Stratex-Server: listed as an affected host for the Stratex client environment.
- IntelX-Server: role TO_BE_PINNED — BLOCKING-REVISE — no role for IntelX-Server is stated in the sources supplied.
- Futuris client host: TO_BE_PINNED — CLAIM-TIME PIN — the Futuris client host is not identified in the sources supplied. The parent journal note places Futuris polling/cursor requests as incoming from Oracle Server 2; that journal observation does not by itself identify the Futuris client host, and Oracle Server 2 is not equated with the Futuris client host here.
size_band: M
estimated_worker_hours: 4
dependency_status: BLOCKED_BY_DEPENDENCY (until MEM-03A passes)
gate_verdict: REVISE — READY_FOR_POOL: NO

## Problem / impact / outcome

Problem: In the actual Futuris and Stratex client environments, memora_cloud_fallback code must resolve credentials so that the dedicated Memora key takes precedence over the generic API key, and the deployed clients must poll Memora live without authentication retry loops, with the Futuris /v1/events cursor advancing.
Impact: If the generic key is selected when the dedicated Memora key is present, or if polling falls into 401 retry loops, client authentication and event delivery are not sound, even if the credential matrix in TASK-B1C17-MEM-03A passes.
Outcome: {AGENT}_MEMORA_API_KEY takes precedence over {AGENT}_API_KEY in Futuris and Stratex; a live polling window has zero authentication 401 retry loops; a labelled inert probe.coordinator envelope produces HTTP 200 feed and HTTP 200 acknowledgement; and the Futuris /v1/events cursor advances — all without exposing secrets and without printing, committing, exporting or including plaintext API keys in evidence.

original_claim: TO_BE_PINNED — BLOCKING-REVISE — preserved verbatim from the parent; the verbatim parent claim text is not pinned in the sources supplied, so it is not reproduced here.

expected_deliverables:
- Sanitized key-resolution outcome for Futuris and Stratex, showing the dedicated Memora key selected, no plaintext keys.
- Sanitized client polling window record showing zero 401 retry loops, no plaintext keys.
- Sanitized envelope feed and acknowledgement outcomes, HTTP 200 and HTTP 200, no plaintext keys.
- Sanitized Futuris /v1/events cursor record showing advancement, no plaintext keys.
- The five-piece evidence contract in § Five-piece evidence contract — PENDING, with all five pieces landed.

## canonical_claim

When Futuris and Stratex perform memora_cloud_fallback credential resolution in their actual client environments, when the deployed Futuris and Stratex clients perform an active polling window against Memora, when a labelled inert probe.coordinator envelope is presented to Memora, and when Futuris polls /v1/events, satisfying the measurable assertion that {AGENT}_MEMORA_API_KEY takes precedence over {AGENT}_API_KEY in Futuris and Stratex, that the active polling window has zero authentication 401 retry loops, that the labelled inert probe.coordinator envelope produces HTTP 200 feed and HTTP 200 acknowledgement, and that the Futuris /v1/events cursor advances to a value strictly greater than its frozen baseline starting value, without exposing secrets and without printing, committing, exporting or including plaintext API keys in evidence.

## scope_in

- Parent AC-05 client-key precedence in the actual Futuris and Stratex client environments.
- The polling/cursor part of parent AC-06 only: zero authentication 401 retry loops in an active polling window; labelled inert probe.coordinator envelope producing HTTP 200 feed and HTTP 200 acknowledgement; Futuris /v1/events cursor advancing.
- Futuris/Stratex journals, Memora event endpoint, and the Futuris /v1/events cursor.

## scope_out

- Own-key authentication, cross-agent impersonation, retired credentials and the OBO privilege matrix — that is TASK-B1C17-MEM-03A.
- The FRIDAY shared-store recall — that is TASK-B1C17-MEM-03A.
- Any evidence containing plaintext API keys.
- Any polling or cursor claim based on the recent Memora journal alone — the parent design states that journal evidence of incoming event polling from Oracle Server 2, including Futuris cursor requests, is evidence of active polling requests, not yet proof of the full credential matrix.

## Sizing / execution

sizing_rationale: M / 4h is within the 2–6h band.
implementation_approach: In the actual Futuris and Stratex client environments, verify memora_cloud_fallback credential resolution, then run a live polling window against Memora, present a labelled inert probe.coordinator envelope, and check Futuris /v1/events cursor advancement; sanitize all evidence and include no plaintext API keys.
affected_files_or_services: Memora (:8002) on Oracle Server 1; Futuris and Stratex client environments. Exact memora_cloud_fallback code location/path: TO_BE_PINNED — CLAIM-TIME PIN — resolved via a deterministic repo/host command; resolved path + sha256 frozen into the Claim Header before probe.
test_fixtures: Dedicated Memora keys and generic API keys in the Futuris and Stratex client environments (labelled references only, never plaintext); labelled inert probe.coordinator envelope — exact envelope contents and submission command: TO_BE_PINNED — BLOCKING-REVISE; Futuris /v1/events cursor starting value — TO_BE_PINNED — CLAIM-TIME PIN (runtime state, frozen in the Claim Header before probe).
resource_requirements: Live access to Memora on Oracle Server 1:8002 and to the deployed Futuris and Stratex clients; access to Futuris/Stratex journals and the Memora event endpoint without exposing secrets.
risk_level: TO_BE_PINNED — BLOCKING-REVISE
rollback_plan: If polling, the envelope probe, or the cursor check fails, or the probe is aborted, confirm the labelled inert probe.coordinator envelope leaves no dirty state, remove any test credentials created for the probe, and restore the prior client credential configuration. Exact restore steps: TO_BE_PINNED — BLOCKING-REVISE.

## acceptance_criteria

Parent AC-06's polling part contains three distinct assertions, so it is split here into three atomic criteria, AC-02 to AC-04, each mapped to parent AC-06 (polling part). This child therefore has four criteria in total, not two.

### AC-01 — Client-key precedence — parent AC-05
statement: The dedicated Memora key takes precedence over the generic API key in Futuris and Stratex.
Given: The actual Futuris and Stratex client environments. (Exact memora_cloud_fallback code location/path: TO_BE_PINNED — CLAIM-TIME PIN — resolved via a deterministic repo/host command; resolved path + sha256 frozen into the Claim Header before probe.)
When: Their memora_cloud_fallback code resolves credentials.
Then: {AGENT}_MEMORA_API_KEY takes precedence over {AGENT}_API_KEY.
measurable_assertion: In both Futuris and Stratex, {AGENT}_MEMORA_API_KEY is selected when the dedicated Memora key is present, and {AGENT}_API_KEY is not selected in that case.
failure_condition: FAIL if the generic API key is selected when the dedicated Memora key is present.
evidence: Sanitized key-resolution outcome for Futuris and Stratex, showing the dedicated Memora key selected, no plaintext keys. (Artefact location/format: TO_BE_PINNED — BLOCKING-REVISE.)
source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-05; GATE_BATCH1C_PART2.md (allocated to MEM-03B, TASK-MEM-005-R2).

### AC-02 — Live polling, zero 401 retry loops — parent AC-06, polling part
statement: An active polling window against Memora has zero authentication 401 retry loops.
Given: The deployed Futuris and Stratex clients. (Polling window duration and definition: TO_BE_PINNED — BLOCKING-REVISE — without a defined duration/cycle count, AC-02..04 are unfalsifiable; duration/definition must be pinned before READY_POOL.)
When: They perform an active polling window against Memora.
Then: There are zero authentication 401 retry loops.
measurable_assertion: Over the polling window of the pinned duration/definition, the count of authentication 401 retry loops is zero.
failure_condition: FAIL if one or more authentication 401 retry loops occur in the polling window.
evidence: Sanitized client polling window record showing zero 401 retry loops, no plaintext keys. (Artefact location/format: TO_BE_PINNED — BLOCKING-REVISE.)
source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-06 (polling part); GATE_BATCH1C_PART2.md (allocated to MEM-03B, TASK-MEM-005-R2).

### AC-03 — Labelled inert probe.coordinator envelope — parent AC-06, polling part
statement: A labelled inert probe.coordinator envelope produces HTTP 200 feed and HTTP 200 acknowledgement.
Given: The deployed Futuris and Stratex clients and the Memora event endpoint. (Exact envelope contents and submission command: TO_BE_PINNED — BLOCKING-REVISE — required in live_proof_route (input_fixture, trigger, safety_constraints) before READY_POOL; the envelope is labelled and inert, as stated in the parent design.)
When: The labelled inert probe.coordinator envelope is presented to Memora.
Then: It produces HTTP 200 feed and HTTP 200 acknowledgement.
measurable_assertion: The labelled inert probe.coordinator envelope produces HTTP 200 feed and HTTP 200 acknowledgement.
failure_condition: FAIL if the feed is not HTTP 200, or the acknowledgement is not HTTP 200, or the envelope is not inert / leaves dirty state.
evidence: Sanitized envelope feed and acknowledgement outcomes, HTTP 200 and HTTP 200, no plaintext keys. (Artefact location/format: TO_BE_PINNED — BLOCKING-REVISE.)
source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-06 (polling part); GATE_BATCH1C_PART2.md (allocated to MEM-03B, TASK-MEM-005-R2).

### AC-04 — Futuris /v1/events cursor advancing — parent AC-06, polling part
statement: The Futuris /v1/events cursor advances during live polling.
Given: The deployed Futuris client and the Memora event endpoint. (Cursor starting value: TO_BE_PINNED — CLAIM-TIME PIN — runtime state, frozen in the Claim Header before probe. Measure of advancement: TO_BE_PINNED — BLOCKING-REVISE — the advancement rule must be defined in measurable_assertion before READY_POOL.)
When: Futuris performs an active polling window against Memora.
Then: The Futuris /v1/events cursor advances.
measurable_assertion: After the polling window of the pinned duration/definition, the Futuris /v1/events cursor value is strictly greater than the frozen baseline starting value.
failure_condition: FAIL if the Futuris /v1/events cursor does not advance to a value strictly greater than the frozen baseline starting value.
evidence: Sanitized Futuris /v1/events cursor record showing advancement, no plaintext keys. (Artefact location/format: TO_BE_PINNED — BLOCKING-REVISE.)
source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-06 (polling part); GATE_BATCH1C_PART2.md (allocated to MEM-03B, TASK-MEM-005-R2).

## dependencies

dependencies:
- dependency_id: TASK-B1C17-MEM-03A
  owning_lane: MEMORA
  service: Memora (:8002)
  required_state: production_verified: true
  exact_prerequisite: Credential boundary matrix and FRIDAY recall proved (TASK-B1C17-MEM-03A).
  independence: Not independent — this child is blocked by TASK-B1C17-MEM-03A until that task is production_verified.
dependency_status: BLOCKED_BY_DEPENDENCY (until MEM-03A passes)
downstream / consumers: None stated. (Gate-resolved: non-mandatory field; the TO_BE_PINNED on downstream consumers is replaced with None stated.)

## lifecycle

implemented: false
tested: false
merged: false
deployed: false
production_verified: false
readiness: NOT READY_FOR_POOL until a Gemini gate passes this record.

## Five-piece evidence contract — PENDING

1. Merged SHA covering client-key precedence — PENDING. (SHA value: TO_BE_PINNED — EVIDENCE-PENDING.)
2. Passing CI URL containing the complete key-resolution and polling test matrix for this child (AC-01 to AC-04) — PENDING. (CI URL: TO_BE_PINNED — EVIDENCE-PENDING.)
3. Deployment SHA for Memora, Futuris and Stratex — PENDING. (SHA values: TO_BE_PINNED — EVIDENCE-PENDING.)
4. Sanitized client polling window, event cursor advancement, envelope HTTP 200 feed and HTTP 200 acknowledgement, and zero 401 retry loops — PENDING. (TO_BE_PINNED — EVIDENCE-PENDING.) No plaintext API keys in any piece.
5. Independent security reviewer verifies the key-resolution and polling evidence without seeing plaintext keys — PENDING. (Reviewer identity and verdict artefact: TO_BE_PINNED — EVIDENCE-PENDING.)

## live_proof_route

proof_route_id: TO_BE_PINNED — BLOCKING-REVISE
proof_mode: PRODUCTION_LIVE
target_server: Oracle Server 1
target_service: Memora (:8002) + Futuris/Stratex clients
target_environment: TO_BE_PINNED — BLOCKING-REVISE
entrypoint: TO_BE_PINNED — BLOCKING-REVISE — exact deterministic live-host command(s) for the polling window, the journal paths, and the cursor check are required in live_proof_route (entrypoint, trigger, verification_method) before READY_POOL.
trigger: TO_BE_PINNED — BLOCKING-REVISE — exact deterministic live-host command(s) for the polling window, the journal paths, and the cursor check.
input_fixture: memora_cloud_fallback code location/path (TO_BE_PINNED — CLAIM-TIME PIN); labelled inert probe.coordinator envelope contents and submission command (TO_BE_PINNED — BLOCKING-REVISE); Futuris /v1/events cursor starting value (TO_BE_PINNED — CLAIM-TIME PIN); polling window duration/definition (TO_BE_PINNED — BLOCKING-REVISE).
expected_observable_result: {AGENT}_MEMORA_API_KEY takes precedence over {AGENT}_API_KEY in Futuris and Stratex; the active polling window has zero authentication 401 retry loops; the labelled inert probe.coordinator envelope produces HTTP 200 feed and HTTP 200 acknowledgement; the Futuris /v1/events cursor advances to a value strictly greater than its frozen baseline starting value.
verification_method: TO_BE_PINNED — BLOCKING-REVISE — the Claim Header exact format and the ONE deterministic live-host command per claim are required before pool admission; each claim-time resolution is bound to ONE deterministic live-host command, and the resolved path and sha256 are frozen into a Claim Header BEFORE the behavioural probe.
evidence_destination: TO_BE_PINNED — BLOCKING-REVISE — evidence artefact locations/formats for all ACs are required before pool admission.
safety_constraints: Never print, commit, export or include plaintext API keys in evidence. The probe.coordinator envelope is labelled and inert.
cleanup_procedure: Confirm the labelled inert probe.coordinator envelope leaves no dirty state, remove any test credentials created for the probe, and confirm no plaintext key remains in any evidence. (Exact cleanup steps: TO_BE_PINNED — BLOCKING-REVISE.)
Note, from the parent design: the recent Memora journal already shows incoming event polling from Oracle Server 2, including Futuris cursor requests. That is evidence of active polling requests, not yet proof of the full credential matrix.

## Gate-resolved items (not TO_BE_PINNED)

- task_class: live_service.
- Lifecycle state names: implemented, tested, merged, deployed, production_verified (all false).
- Per-AC gate, weight, scope, and per-AC lifecycle: removed — not TASK-STANDARD-v1.1 fields; lifecycle is task-level.
- Downstream consumers: non-mandatory field; replaced with None stated.

## TO_BE_PINNED — TASK-B1C17-MEM-03B (complete)

- source_record_url — BLOCKING-REVISE
- source_board_state — BLOCKING-REVISE
- original_claim (verbatim from parent) — BLOCKING-REVISE
- original_status — BLOCKING-REVISE
- original_evidence_summary — BLOCKING-REVISE
- task_type — BLOCKING-REVISE
- worker_queue — BLOCKING-REVISE
- risk_level — BLOCKING-REVISE
- IntelX-Server role (affected_hosts) — BLOCKING-REVISE
- Futuris client host — CLAIM-TIME PIN
- Exact memora_cloud_fallback code location/path (AC-01) — CLAIM-TIME PIN
- Polling window duration and definition (AC-02..04) — BLOCKING-REVISE
- Exact live-host command(s) for the polling window, journal paths, and cursor check — BLOCKING-REVISE
- probe.coordinator envelope exact contents and submission command (AC-03) — BLOCKING-REVISE
- Futuris /v1/events cursor starting value (AC-04) — CLAIM-TIME PIN
- Futuris /v1/events cursor measure of advancement (AC-04) — BLOCKING-REVISE
- Claim Header exact format and the ONE deterministic live-host command per claim — BLOCKING-REVISE
- Evidence artefact locations/formats (all ACs) — BLOCKING-REVISE
- live_proof_route: proof_route_id — BLOCKING-REVISE
- live_proof_route: target_environment — BLOCKING-REVISE
- live_proof_route: entrypoint — BLOCKING-REVISE
- live_proof_route: trigger — BLOCKING-REVISE
- live_proof_route: verification_method — BLOCKING-REVISE
- live_proof_route: evidence_destination — BLOCKING-REVISE
- live_proof_route: cleanup_procedure (exact steps, including confirming the inert envelope leaves no dirty state) — BLOCKING-REVISE
- rollback_plan (exact restore steps) — BLOCKING-REVISE
- Merged SHA covering client-key precedence — EVIDENCE-PENDING
- Passing CI URL containing the complete key-resolution and polling test matrix (AC-01 to AC-04) — EVIDENCE-PENDING
- Deployment SHAs for Memora, Futuris and Stratex — EVIDENCE-PENDING
- Sanitized client polling window, event cursor advancement, envelope HTTP 200 feed and HTTP 200 acknowledgement, and zero 401 retry loops (five-piece contract piece 4) — EVIDENCE-PENDING
- Independent security reviewer identity and verdict artefact — EVIDENCE-PENDING

## Provenance (both records)

Authored 2026-12-05 by ChatGPT from BATCH1C_PART2_DESIGNS.md Task 03 + GATE_BATCH1C_PART2.md split ruling, because the recovery established the child designs were never previously written. Parent TASK-B1C17-MEM-03 retained SUPERSEDED_BY_SPLIT. Revised 2026-12-05 under the Gemini gate verdict (REVISE both, READY_FOR_POOL NO). Readiness: NOT READY_FOR_POOL until a Gemini gate passes the records. production_verified: false on both records.
