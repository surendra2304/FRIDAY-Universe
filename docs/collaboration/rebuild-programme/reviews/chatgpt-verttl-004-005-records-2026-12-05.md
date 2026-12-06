# VER-TTL-004 / VER-TTL-005 Source Records (ChatGPT 5, 2026-12-05)

Coordinator header (filed 2026-12-05 ~06:12 IST from the CG5 browser handoff store file):
- Source: ChatGPT 5 ("VER-TTL Records", chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8).
  Both records delivered as the task's final output 05:30–06:10 IST (run 05:30–06:10 IST,
  39m harness-measured). Filed verbatim below (dedented from the handoff store file only).
- RECORD 5 = TASK-VER-TTL-004 "Regression Issue Creation and Restoration Closure";
  RECORD 6 = TASK-VER-TTL-005 "Signed Production Cutover Executor". Both TASK-STANDARD-v1
  (preserved, not upgraded), 8h/L, P0, PLATFORM, target_host BLOCKED_SOURCE (sole remaining
  source blocker), NOT COMPLETE, design-gate status OPEN (Gemini confirmation gate has NOT
  confirmed either gate-clean).
- Settled build order confirmed in both records: PRB-001 -> VER-TTL-001 -> VER-TTL-000 ->
  VER-TTL-002 -> VER-TTL-004 -> VER-TTL-003 -> VER-TTL-005. VER-TTL-002 creates zero
  regression issues; VER-TTL-004 is the sole issue creator (exactly one issue per qualifying
  demotion, FAIL/CONTRACT_FAIL, VERIFIED_CURRENT -> STALE_UNVERIFIED; BLOCKED creates none;
  closure only after independently verified restoration under the exact read-time count
  rule); VER-TTL-005 is the terminal suite member (consumes VER-TTL-003's approved request,
  RECORD 4 authoritative; mutation only through VER-TTL-001; fail-closed; idempotent).
- Pinned board source commit main @ 0d3e7a4e4 VERIFIED first-hand in the local clone
  (git cat-file -t 0d3e7a4e4 = commit) — the pin exists; it is a reference only, not
  current-state evidence.
- GAPS carried honestly (both records): production registry host/service identity
  BLOCKED_SOURCE; the deterministic reject_reason list members + authoritative source
  UNRECOVERED (004-BS-003 / 005-BS-004); 004 issue-tracker identity/project/interface
  UNRECOVERED (004-BS-002); 005 signing authority/trusted key (005-BS-002) and approver
  identity (005-BS-003) UNRECOVERED; created_at/author/queue/legacy IDs not supplied for
  these newly created tasks; target_host enum note (v1.1 enum does not include BLOCKED_SOURCE
  — the user-mandated value is retained unchanged, gate unresolved rather than substituted).
- NEXT: insertion of both records into UNIVERSAL_TASKS.yaml per build order 004 -> 003 ->
  005 (VER-TTL-003's record exists as RECORD 4 in the records file) — via the dedicated
  filer, never two filers at once; then the Gemini confirmation gate for 004/005; then the
  §7.2 supply round to CG5 (execution plan / runbook / builder spec).

---
TASK-VER-TTL-004 — Regression Issue Creator

Source basis: New record authored from VER-TTL-001 RECORD 2, VER-TTL-002 RECORD 3, the settled VER-TTL suite rulings and TASK-STANDARD-v1. It is not a copy of an existing task record.

### §1. Identity and lineage

- **task_id:** TASK-VER-TTL-004
- **task_name:** Regression Issue Creation and Restoration Closure
- **standard:** TASK-STANDARD-v1
- **task_class:** live_service
- **lane:** PLATFORM
- **component:** Verification regression-issue lifecycle and demotion-event consumer
- **priority:** P0
- **target_host:** BLOCKED_SOURCE — production registry host/service identity, sole remaining source blocker, do not substitute
- **scoreboard_tier:** P0_SCOREBOARD
- **estimated_size:** 8h
- **size_band:** L
- **status at filing:** NOT COMPLETE
- **design-gate status:** OPEN — the Gemini confirmation gate has NOT confirmed VER-TTL-004 gate-clean

**Lineage:** VER-TTL-004 is the regression-issue creator in the production verification TTL suite. It consumes the committed demotion and immutable audit evidence produced by VER-TTL-002 through the canonical Git YAML registry and mutation/read interface provided by VER-TTL-001.

**Ownership split:** VER-TTL-002 retains sole ownership of scheduled probe orchestration, runner-result enforcement, CONTRACT_FAIL enforcement, demotion, read_only_verified updates and immutable audit-entry creation. VER-TTL-004 owns the downstream regression-issue lifecycle: one issue for each qualifying demotion event, idempotent creation, evidence linkage and issue closure after verified restoration.

VER-TTL-002 must create zero regression issues. VER-TTL-004 must not duplicate probe execution, make probe-result decisions independently, or change registry status on its own authority.

**Board source:** surendra2304/FRIDAY-Universe, docs/collaboration/WORK_BOARD.yaml, main @ 0d3e7a4e4. Source reference only, never current-state evidence.

### §2. Canonical claim

When VER-TTL-002 commits a qualifying demotion event through VER-TTL-001, VER-TTL-004 must create exactly one regression issue for that event, link the issue to the immutable audit evidence and failing assertions, suppress duplicate creation on retries, and close the issue only after the same verification entry is demonstrably restored to valid current status, without creating issues for BLOCKED outcomes, duplicating VER-TTL-002's enforcement responsibilities or altering the canonical registry independently.

### §3. Problem statement

The scheduler and enforcement controller can correctly demote an entry and record the reason, but the operational failure still needs a traceable issue that can be assigned and followed until restoration.

The responsibility is deliberately split:

- The shared runner detects probe behaviour and state mutation.
- VER-TTL-002 interprets the outcome, enforces the state transition and commits the immutable audit event through VER-TTL-001.
- VER-TTL-004 consumes that committed event and manages its corresponding regression issue.
- VER-TTL-001 remains the canonical registry and supported mutation interface.

Without a dedicated issue creator, a qualifying demotion can remain only in registry audit history without a corresponding regression-work item. Conversely, retries or duplicate event deliveries can create multiple issues for one failure unless the event-to-issue relationship is idempotent.

The issue must retain enough evidence for an independent reviewer to trace the failure back to the exact verification entry, probe version, outcome, failing assertions, before/after state and immutable audit reference.

An issue must not be closed merely because a later status field says VERIFIED_CURRENT. Restoration must satisfy the suite's actual signed-proof, identity and read-time currentness requirements.

### §4. Scope

#### 4.1. Demotion-event consumption

Consume committed VER-TTL-002 enforcement and audit evidence through VER-TTL-001. Do not use an independent or competing registry.

The qualifying event must identify:

- The affected verification entry.
- The applicable probe_hash.
- The actual outcome.
- The failing assertions.
- The before state.
- The after state.
- The immutable audit_reference.

The evidence must demonstrate the actual enforcement result, not merely a probe assertion or an uncommitted notification.

#### 4.2. Qualifying-event rule

Create a regression issue only for a qualifying demotion:

- The recorded before state is VERIFIED_CURRENT.
- VER-TTL-002 records the demotion to STALE_UNVERIFIED.
- The actual outcome is FAIL or CONTRACT_FAIL.
- The immutable event and audit evidence are available through VER-TTL-001.
- The event has not already been associated with an issue.

For CONTRACT_FAIL, preserve the runner's exit-code-3 classification. A behaviorally passing probe that produces a prohibited state mutation is not a normal PASS.

A BLOCKED outcome is not a demotion. It creates no regression issue.

An event that does not satisfy the qualifying-event rule must not be converted into an issue simply because its entry is missing, expired, rejected or unavailable.

#### 4.3. Exactly-one issue and idempotency

The issue identity must be associated with the immutable audit_reference for its qualifying demotion event.

The creator must:

1. Check whether an issue is already associated with that event.
2. Create an issue only when no issue exists.
3. Persist or otherwise durably establish the event-to-issue association.
4. Return the existing issue association on repeated delivery.
5. Prevent concurrent workers from creating two issues for the same event.
6. Recover safely when issue creation succeeds but the acknowledgement is lost.

The idempotency boundary is the demotion event, not merely the task or verification-entry ID. A later distinct qualifying demotion event for the same entry requires its own issue.

No duplicate may be created by replaying an event, retrying an operation, restarting the consumer or processing the same event concurrently.

#### 4.4. Required issue contents and evidence linkage

Every created issue must contain or link to all of the following:

| Required content | Source |
|---|---|
| Verification entry identity | VER-TTL-002 event and registry |
| probe_hash | Immutable event and registry |
| Outcome | Actual runner/enforcement result |
| Failing assertions | VER-TTL-002 audit evidence |
| Before state | Immutable event |
| After state | Immutable event |
| audit_reference | VER-TTL-001 immutable registry audit |
| Related evidence | Runner result, enforcement evidence and relevant signed proof references |

For a rejected verification entry, the status displayed across registry-facing and issue-facing surfaces must be STALE_UNVERIFIED. Its reject_reason must come from the one deterministic suite-wide reject-reason list. VER-TTL-004 must not invent local reason strings or introduce a separate rejection vocabulary.

The issue must preserve the original evidence linkage. It must not rewrite an immutable audit event to make its description easier to read.

#### 4.5. Restoration and issue closure

VER-TTL-004 may close an issue only after restoration is independently established from the canonical registry state.

Restoration requires:

- The same verification entry.
- The same pinned composite identity (target_host, probe_hash, expected_fixture_or_endpoint), unless a properly approved new probe version has been independently verified.
- Registry state VERIFIED_CURRENT.
- read_only_verified == true, written exclusively by VER-TTL-002 from the shared runner's pre/post fingerprint comparison.
- now ≤ next_due.
- Valid independent sign-off for the current probe hash.
- proof_date derived from the signed verifier/CI artifact timestamp.

The exact read-time count rule is:

status == VERIFIED_CURRENT AND read_only_verified == true AND now ≤ next_due

A closure attempt must fail when any condition is false.

For STR-094, if VER-TTL-002 is not live by the first due date (re-probe date + 7 days), the entry lapses to STALE_UNVERIFIED at read time. There is no grace period, and the corresponding regression issue must not be closed on the basis of an expired proof.

Closure must preserve the issue's history and its original audit reference. It must not delete or rewrite the original demotion evidence.

#### 4.6. Ownership and prohibited actions

VER-TTL-004 is the sole regression-issue creator for the suite.

It must not:

- Allow VER-TTL-002 to create or manage regression issues.
- Create issues for BLOCKED results.
- Create an issue without a qualifying committed demotion event.
- Set or promote read_only_verified = true.
- Perform probe execution or independently reinterpret runner results.
- Directly edit the canonical Git YAML registry.
- Treat an issue closure as proof of registry restoration.
- Modify the global reject_reason list.

VER-TTL-001 is the registry mutation authority. VER-TTL-002 is the enforcement authority. VER-TTL-004 is the issue-lifecycle authority.

#### 4.7. Tombstone and fixture safeguards

VYR-034 is a non-probe tombstone and is excluded from probing and regression-issue generation.

For every active entry with a declared fixture, fixture_hash must be the SHA-256 of that entry's committed fixture and must never be null. VER-TTL-004 must preserve the existing hash and evidence references; it must not replace or fabricate them.

### §5. Acceptance criteria (7)

#### AC-001 — Committed demotion evidence is consumed correctly

Given VER-TTL-002 has processed an actual probe outcome and committed its enforcement/audit evidence through VER-TTL-001.

When VER-TTL-004 receives or discovers that event.

Then it must consume the committed evidence and establish the event's identity and qualifying outcome before creating an issue.

Measurable assertions:

- The registry and immutable audit evidence can be read back through VER-TTL-001.
- The event identifies the entry, probe_hash, outcome, failing assertions, before state, after state and audit_reference.
- A qualifying event represents VERIFIED_CURRENT → STALE_UNVERIFIED.
- No issue is created from an uncommitted, incomplete or unresolvable event.

Evidence: Registry read receipt, immutable audit entry, event payload, consumer receipt and event-to-issue correlation record.

Failure condition: An issue is created without committed demotion evidence, or the required event fields cannot be established.

#### AC-002 — Exactly one issue is created for each qualifying demotion

Given a qualifying FAIL or CONTRACT_FAIL demotion event with no existing associated issue.

When VER-TTL-004 processes that event.

Then it creates exactly one regression issue associated with that immutable event.

Measurable assertions:

- One unique event-to-issue association exists.
- The issue references the exact audit_reference.
- Repeated event delivery does not create another issue.
- A new, distinct qualifying demotion event receives its own issue, even if it affects the same verification entry.
- No issue is created for a non-qualifying state change.

Evidence: Issue-system read-back, event reference, issue identity, creation receipt and duplicate-delivery test results.

Failure condition: A qualifying event has zero issues, more than one issue, or an issue associated with the wrong event.

#### AC-003 — Idempotency survives retries and concurrent processing

Given a qualifying event is being processed and the consumer may retry, restart or receive duplicate deliveries.

When the same audit_reference is processed again, including after an uncertain creation acknowledgement.

Then VER-TTL-004 must find and reuse the existing issue association rather than create another issue.

Measurable assertions:

- The same immutable event reference resolves to the same issue.
- Concurrent processing cannot produce duplicate issue creation.
- A successful create followed by a lost acknowledgement is recoverable without creating another issue.
- The event-to-issue association survives consumer restart.
- Idempotency is keyed to the event, not just the entry or task ID.

Evidence: Duplicate-delivery receipts, concurrent-processing results, restart/retry results and durable association read-back.

Failure condition: A retry or concurrent delivery produces a second issue for the same event, or the original association cannot be recovered.

#### AC-004 — Issue content and evidence linkage are complete

Given a qualifying demotion event with immutable audit evidence.

When VER-TTL-004 creates its regression issue.

Then the issue contains the required event details and links to the originating evidence.

Measurable assertions:

- Entry identity is present.
- probe_hash is present and matches the event.
- Outcome is preserved as FAIL or CONTRACT_FAIL without reclassification.
- Failing assertions are preserved.
- Before and after states are accurately represented.
- The immutable audit_reference is present.
- Runner and enforcement evidence can be followed to their source.
- Any reject_reason comes from the single authoritative deterministic list.

Evidence: Created issue read-back, linked registry audit entry, runner result, failing-assertion evidence and issue-to-event reconciliation.

Failure condition: Any required issue content or evidence link is missing, altered, incorrectly associated or fabricated.

#### AC-005 — BLOCKED and non-qualifying events create no issue

Given a due probe returns BLOCKED, or VER-TTL-004 receives an event that does not represent a qualifying demotion.

When VER-TTL-004 evaluates the event.

Then it must not create a regression issue.

Measurable assertions:

- A BLOCKED result remains distinct from FAIL and CONTRACT_FAIL.
- BLOCKED creates no demotion event and no issue.
- An entry that was not demoted from VERIFIED_CURRENT to STALE_UNVERIFIED does not qualify.
- Replaying an invalid or non-qualifying event cannot create an issue.
- VER-TTL-002 creates zero regression issues.
- VYR-034 remains excluded from probing and issue creation.

Evidence: Controlled runner outcomes, before/after registry read-back, audit-event inventory, issue-system query and VYR-034 exclusion result.

Failure condition: A BLOCKED or non-qualifying event creates an issue, or VER-TTL-002 creates or manages regression issues.

#### AC-006 — Issue closes only after independently verified restoration

Given a regression issue remains open for an earlier qualifying demotion event.

When the affected verification entry is restored and VER-TTL-004 evaluates the canonical registry state.

Then VER-TTL-004 closes the issue only if the exact read-time currentness predicate and the applicable signed-proof requirements pass.

Measurable assertions:

- Registry status is VERIFIED_CURRENT.
- read_only_verified == true is supported by the VER-TTL-002 runner pre/post fingerprint comparison.
- now ≤ next_due.
- The current (target_host, probe_hash, expected_fixture_or_endpoint) identity is verified.
- The independent sign-off applies to the current probe_hash.
- proof_date matches the signed verifier/CI artifact timestamp.
- A changed probe hash without fresh independent sign-off cannot restore the entry.
- STR-094 receives no grace after its first due date.
- Issue closure is recorded without modifying or deleting the original demotion audit event.

Evidence: VER-TTL-001 registry read-back, VER-TTL-002 enforcement receipt, fingerprint comparison, current signed verifier evidence, issue closure receipt and before/after issue history.

Failure condition: The issue closes while any currentness or signed-proof condition is false, or closure destroys the original audit/evidence history.

#### AC-007 — Exclusive authority and deterministic rejection behaviour are preserved

Given VER-TTL-002 produces enforcement events and the suite handles rejected or failed verification entries.

When the registry, issue creator and downstream consumers process those outcomes.

Then all surfaces must consistently use STALE_UNVERIFIED for rejected entries and use the single deterministic suite-wide reject_reason list, while preserving the established task ownership boundaries.

Measurable assertions:

- STALE_UNVERIFIED is used consistently; no separate REJECTED state is introduced.
- No task-local or issue-local alternative reject_reason vocabulary is created.
- VER-TTL-002 remains the sole enforcement and demotion owner.
- VER-TTL-004 remains the sole regression-issue creator.
- VER-TTL-001 remains the canonical registry interface.
- No actor other than VER-TTL-002 writes read_only_verified = true.
- Issue closure does not independently promote an entry.

Evidence: Cross-component status/reason read-back, permitted/denied writer tests, VER-TTL-002 issue-creation count, VER-TTL-004 issue-creation receipts and registry audit history.

Failure condition: A rejected entry receives a different status label or locally invented reason, authority is duplicated, or a non-VER-TTL-002 writer sets read_only_verified = true.

### §6. Dependencies

Settled suite build order: TASK-PRB-001 → TASK-VER-TTL-001 → TASK-VER-TTL-000 → TASK-VER-TTL-002 → TASK-VER-TTL-004 → TASK-VER-TTL-003 → TASK-VER-TTL-005

Required prerequisites for VER-TTL-004:

| Dependency | Lane / service | Required state |
|---|---|---|
| TASK-PRB-001 | PLATFORM / shared probe runner probes/lib/probe-runner.sh | PASS, merged and deployed |
| TASK-VER-TTL-001 | PLATFORM / canonical Git YAML registry and CLI | PASS, merged and deployed, including field ACLs |
| TASK-VER-TTL-000 | PLATFORM / one-time registry bootstrap | PASS; all six entries evaluated and initial state recorded |
| TASK-VER-TTL-002 | PLATFORM / scheduled probe orchestration and result-state enforcement | PASS, merged and deployed; committed demotion/audit evidence consumable through VER-TTL-001 |

Direct dependency: VER-TTL-002 produces the qualifying demotion and immutable audit evidence. VER-TTL-004 consumes it through VER-TTL-001. VER-TTL-004 does not implement or duplicate VER-TTL-002's runner, scheduler, demotion or audit authority.

Downstream dependency: TASK-VER-TTL-003 — PLATFORM / host-move request controller — requires VER-TTL-004 PASS. TASK-VER-TTL-005 follows VER-TTL-003 PASS.

A merge, issue-creator unit test or issue-system test alone does not satisfy a prerequisite's production PASS state.

### §7. Live proof route

- **proof_route_id:** PR-VER-TTL-004-LIVE-01
- **proof_mode:** PRODUCTION_LIVE
- **target_server:** BLOCKED_SOURCE — production registry host/service identity
- **target_service:** Deployed VER-TTL-004 regression-issue creator consuming committed VER-TTL-002 demotion/audit evidence through VER-TTL-001.
- **target_environment:** Production
- **entrypoint:** Actual deployed VER-TTL-004 event-consumption and issue-lifecycle entrypoint, including its supported integration with the production issue system. Exact runtime route is unrecovered; see GAPS.
- **trigger:** Actual committed production demotion events for FAIL and CONTRACT_FAIL, with controlled redelivery, duplicate delivery, concurrent processing, BLOCKED and restoration cases.
- **input_fixture:** Real VER-TTL-002 event and registry audit evidence, tied to the affected entry's committed fixture and fixture_hash where a fixture is declared. A fixture-bearing entry must never have a null fixture_hash.
- **expected_observable_result:** Exactly one regression issue per qualifying event; complete event and evidence linkage; no duplicate issue on retry; zero issues for BLOCKED; issue closure only after independently verified restoration; no issue creation by VER-TTL-002.
- **verification_method:** Inspect the deployed event consumer and its actual event source; trace a committed VER-TTL-002 demotion through VER-TTL-001 into the issue-system record; exercise delivery retry and concurrency; read back the immutable audit reference and issue correlation; test BLOCKED and non-qualifying outcomes; restore an entry through VER-TTL-002 and VER-TTL-001; verify closure against the exact count predicate and current signed evidence; verify VYR-034 exclusion; reconcile issue counts with unique qualifying audit references.
- **evidence_destination:** Production issue record and issue history; canonical Git YAML registry/audit evidence; event-consumer receipts; production task evidence pack.
- **safety_constraints:** No manual registry edits; no direct writes bypassing VER-TTL-001; no probe execution or outcome enforcement by VER-TTL-004; no duplicate issue creation; no issue on BLOCKED; no manual status promotion; no read_only_verified = true outside VER-TTL-002; preserve immutable audit history; do not expose credentials in issue descriptions or evidence.
- **cleanup_procedure:** Use controlled, non-destructive production test entries where approved; close controlled test issues through the supported issue lifecycle; restore any controlled registry entry through VER-TTL-002 and VER-TTL-001; preserve original audit entries, issue history and correlation evidence. Never delete audit history or directly edit the registry to clean up a test.

Required five-piece evidence contract:

1. merged_commit_sha — actual merged commit for the VER-TTL-004 implementation; include reference, timestamp and result.
2. ci_run_url — actual CI run URL for the merged implementation and idempotency/issue-lifecycle tests; include reference, timestamp and result.
3. deploy_proof — actual deployed VER-TTL-004 revision and resolved production service identity; include reference, timestamp and result.
4. live_behavioral_probe — actual event-to-issue creation, duplicate-delivery suppression, BLOCKED no-issue and restoration closure evidence; include reference, timestamp and result.
5. independent_verdict — non-author reviewer verifies the production event-to-issue lifecycle, evidence linkage and closure behaviour. The evidence-pack signer must be independent of the original probe author. Include reference, timestamp and result.

A local mock issue, successful API response without a persisted issue read-back, or a merge alone is not production proof.

### §8. BLOCKED_SOURCE register

VER-TTL-004-BS-001 — PRODUCTION_REGISTRY_HOST_SERVICE_IDENTITY: BLOCKED_SOURCE. Retrieve the exact production registry host and deployed service identity from the live host/deployment record and bind it to the TASK-STANDARD-v1 target-host value. Do not substitute a host, IP address or service unit.

VER-TTL-004-BS-002 — REGRESSION_ISSUE_TRACKER_AND_PROJECT: BLOCKED_SOURCE. The production issue-tracker identity, project/workspace, supported integration interface and deployed service identity are not supplied. Retrieve the actual values before implementation or live proof. Do not invent an issue-tracker name, URL, project, API endpoint or integration credential.

VER-TTL-004-BS-003 — DETERMINISTIC_REJECT_REASON_REGISTER: BLOCKED_SOURCE. The governing ruling requires one deterministic suite-wide reject_reason list, but its actual members and authoritative source location are not present in the available record material. Retrieve the existing list verbatim. Do not create a replacement list, add local values or translate reasons into another vocabulary.

Pinned board source — reference only, not current-state evidence:

- Repository: surendra2304/FRIDAY-Universe
- File: docs/collaboration/WORK_BOARD.yaml
- Pinned revision: main @ 0d3e7a4e4

No issue-tracker identity, project, integration endpoint, host or service-unit value is invented here.

### §9. Sizing breakdown — 8h, L band

| Work item | Estimate |
|---|---|
| VER-TTL-002 event contract and VER-TTL-001 evidence consumption | 1.0h |
| Qualifying demotion and non-qualifying outcome enforcement | 0.75h |
| Event-to-issue idempotency, retry and concurrency controls | 1.25h |
| Required issue content and evidence linkage | 1.0h |
| Restoration evaluation and issue closure | 1.25h |
| Negative, duplicate-delivery, BLOCKED and lifecycle regression tests | 1.25h |
| Production integration, live behavioural proof and evidence handoff | 1.5h |
| TOTAL | 8.0h |

The estimate excludes building the shared probe runner, changing VER-TTL-002 enforcement, implementing the canonical registry or inventing a separate registry store.

### §10. Completion decision

NOT COMPLETE AT FILING.

VER-TTL-004 is complete only when:

- It consumes committed VER-TTL-002 demotion/audit evidence through VER-TTL-001.
- Every qualifying demotion event creates exactly one regression issue.
- Event retries, concurrent deliveries and uncertain acknowledgements cannot create duplicate issues.
- Each issue contains the complete required event information and evidence linkage.
- FAIL and CONTRACT_FAIL are handled as qualifying outcomes when the required demotion is recorded.
- BLOCKED creates no issue.
- VER-TTL-002 creates zero regression issues.
- No issue is created outside a qualifying demotion event.
- Rejected entries consistently use STALE_UNVERIFIED and the authoritative deterministic reject_reason list.
- Issue closure occurs only after the same entry is independently proven restored under the exact read-time count rule and the applicable signed-proof rules.
- VYR-034 remains excluded.
- The five-piece evidence contract is complete, including an independent non-author verdict and an evidence-pack signer independent of the probe author.
- The implementation is deployed on the resolved production service and passes its live behavioural proof.

Design-gate status remains OPEN until Gemini confirms the record gate-clean. Implementation approval and production verification remain separate decisions.

### GAPS — VER-TTL-004

1. The actual issue-tracker name, URL, project/workspace, integration endpoint, authentication mechanism and deployed service identity are UNRECOVERED.
2. The exact durable storage mechanism for the event-to-issue idempotency association is UNRECOVERED. The required behaviour is fixed; the implementation must not invent a competing authoritative registry.
3. The exact suite-wide deterministic reject_reason members and their authoritative source are UNRECOVERED.
4. The deployed runtime event-consumer entrypoint and integration configuration are UNRECOVERED.
5. The production registry host/service identity is BLOCKED_SOURCE.
6. created_at, named author, worker queue, assigned worker, source-record URL, recreation batch, legacy source IDs and original source-board state are not supplied for this newly created task.
7. affected_agents and any additional task-type or worker-assignment fields required by the eventual filing schema must be populated from the programme's authoritative task record, not invented here.
8. TASK-STANDARD-v1.1 lists a strict target_host enum that does not include BLOCKED_SOURCE. The user-mandated BLOCKED_SOURCE value is retained unchanged; the target-host gate must remain unresolved rather than substituting an enum member.

---

TASK-VER-TTL-005 — Signed Cutover Executor

Source basis: New terminal suite record authored from the VER-TTL-001/002 registry and enforcement contracts, the settled suite build order and the stated VER-TTL-003 dependency. The existing VER-TTL-003 RECORD 4 remains the authority for its host-move request controller; this record does not replace or redefine it.

### §1. Identity and lineage

- **task_id:** TASK-VER-TTL-005
- **task_name:** Signed Production Cutover Executor
- **standard:** TASK-STANDARD-v1
- **task_class:** live_service
- **lane:** PLATFORM
- **component:** Signed production verification-registry cutover executor
- **priority:** P0
- **target_host:** BLOCKED_SOURCE — production registry host/service identity, sole remaining source blocker, do not substitute
- **scoreboard_tier:** P0_SCOREBOARD
- **estimated_size:** 8h
- **size_band:** L
- **status at filing:** NOT COMPLETE
- **design-gate status:** OPEN — the Gemini confirmation gate has NOT confirmed VER-TTL-005 gate-clean

**Lineage:** VER-TTL-005 is the final member of the production verification TTL suite. It executes the signed production cutover only after the prior suite members have passed and the upstream VER-TTL-003 host-move request controller has returned PASS.

**Authority boundary:**

- VER-TTL-001 owns the canonical Git YAML registry and supported mutation interface.
- VER-TTL-002 owns scheduled probe execution, result enforcement, demotion, immutable audit events and read_only_verified = true.
- VER-TTL-004 owns regression-issue creation, idempotency and restoration closure.
- VER-TTL-003 owns the host-move request controller and its defined upstream request/PASS contract.
- VER-TTL-005 owns execution of the separately authorized signed cutover using the registry mutation path provided by VER-TTL-001.

VER-TTL-005 must not bypass VER-TTL-003, independently invent a host-move request, or directly edit the canonical registry.

**Board source:** surendra2304/FRIDAY-Universe, docs/collaboration/WORK_BOARD.yaml, main @ 0d3e7a4e4. Source reference only, never current-state evidence.

### §2. Canonical claim

When VER-TTL-003 has passed and produced its approved host-move request, and every earlier member of the VER-TTL suite has independently achieved its required PASS state, VER-TTL-005 must verify the request's signed authorization and approval evidence, obtain independent non-author verification, and execute only the authorized production registry mutation through VER-TTL-001's supported mutation path, recording the complete five-piece evidence contract, without bypassing the registry, weakening proof rules, changing unrelated registry data or proceeding when any required suite state or authorization is missing.

### §3. Problem statement

The registry and verification services can be built, deployed and individually verified, but a production cutover is a separate consequential operation. A host-move request being prepared or accepted is not itself authorization to perform the final mutation.

The final suite member must ensure that:

1. The complete upstream suite has passed.
2. VER-TTL-003 has passed and its approved request is the request being executed.
3. The cutover has valid signature and approval evidence bound to the exact request.
4. The signer and evidence-pack verifier satisfy the independence requirements.
5. The production registry is changed only through VER-TTL-001's supported mutation path.
6. The resulting registry state is read back and independently verified.
7. The final execution evidence is retained as the terminal suite proof.

A cutover executed without the complete suite PASS states, a valid signed approval or a reliable registry read-back would bypass the programme's verification controls. Therefore, the executor must fail closed and must not treat a successful merge, deployment, signature file or API response alone as proof that cutover succeeded.

The terminal task is complete only when the approved cutover has actually been executed and the final five-piece evidence contract and independent verdict are present.

### §4. Scope

#### 4.1. Complete-suite preflight gate

Before any production mutation, VER-TTL-005 must verify PASS for every prior member in the settled build order:

1. TASK-PRB-001 — shared probe runner.
2. TASK-VER-TTL-001 — production verification registry and CLI.
3. TASK-VER-TTL-000 — one-time registry bootstrap.
4. TASK-VER-TTL-002 — scheduled probe orchestration and result-state enforcement.
5. TASK-VER-TTL-004 — regression-issue creator.
6. TASK-VER-TTL-003 — host-move request controller.

The gate must inspect each prerequisite's actual completion state and required evidence. A task record's insertion into UNIVERSAL_TASKS.yaml, a YAML file hash, a merge, an implementation claim or a local test is not a substitute for the required PASS state.

The executor must fail closed if any prerequisite:

- Is missing.
- Is not PASS.
- Has incomplete required evidence.
- Has stale or invalid production proof.
- Has an unresolved dependency or authorization condition.

VER-TTL-005 itself becomes PASS only after its own cutover execution and independent verification succeed. It must not treat its future PASS as a precondition.

#### 4.2. VER-TTL-003 request consumption

VER-TTL-005 consumes the approved host-move request and PASS outcome from the existing VER-TTL-003 host-move request controller.

The existing VER-TTL-003 RECORD 4 remains authoritative for that controller's request fields, validation behaviour, approval flow and output contract.

VER-TTL-005 must:

- Verify that the request comes from the passed VER-TTL-003 path.
- Consume the approved request without silently modifying its intended scope.
- Confirm that the signature and approval evidence apply to that exact request.
- Execute only the authorized mutation described by that request.
- Retain the original request and its verification evidence.

VER-TTL-005 must not create a second host-move request controller or redefine the contents of RECORD 4.

#### 4.3. Signed cutover and approval verification

Before cutover, verify all of the following:

- A signed cutover authorization exists.
- The signature is verifiable against the approved signing authority and trusted verification material.
- The signature is bound to the exact request being executed, not merely to a general authorization or an earlier request.
- The required approval evidence exists and applies to the same request.
- The approving authority is authorized under the governing programme process.
- The evidence package is complete.
- The evidence-pack signer is independent of the original probe author.
- The independent verdict is supplied by a non-author reviewer, not the cutover implementer or the person whose probe is being relied upon.

A signature file without a verified signature-to-request binding is insufficient. A general approval without a reference to the actual request is insufficient. An implementer's self-verdict is insufficient.

No signing key, signing algorithm, approver identity or approval URL is presumed by this record.

#### 4.4. Registry mutation boundary

The final production registry mutation must use VER-TTL-001's supported registry mutation path.

VER-TTL-005 is the cutover executor; it is not a second registry implementation.

It must:

- Submit only the mutation authorized by the verified VER-TTL-003 request.
- Use the canonical Git YAML registry and its supported mutation interface.
- Confirm the mutation result through an authoritative registry read-back.
- Preserve existing registry audit history.
- Record the actual before/after state and the request/audit references.
- Refuse direct edits to the Git YAML store or any alternate state store.

It must not:

- Directly rewrite registry files.
- Bypass the VER-TTL-001 interface or field ACLs.
- Create another registry or shadow store.
- Change unrelated entries or fields.
- Manually promote an entry to VERIFIED_CURRENT.
- Write or promote read_only_verified = true.
- Change fixture_hash, probe_hash or proof_class outside the governing approved probe-version or owner-signed process.

read_only_verified = true remains exclusively owned by VER-TTL-002 and must originate from the shared runner's pre/post fingerprint comparison.

#### 4.5. Suite policy preservation

The cutover executor must preserve the suite's settled verification rules:

**Status and rejection**

- Rejected entries are labelled STALE_UNVERIFIED everywhere.
- reject_reason comes from one deterministic suite-wide list.
- VER-TTL-005 must not introduce another rejection status or its own reason vocabulary.

**Currentness**

The exact read-time count rule remains:

status == VERIFIED_CURRENT AND read_only_verified == true AND now ≤ next_due

Cutover does not bypass this predicate or restore an expired entry.

**Proof classes**

- LEDGER_FINANCIAL: 7-day TTL, including STR-094.
- STANDARD_PRODUCTION: 30-day TTL, including FRG-037, FUT-033, P12-03 and P14-10.

Financial entries must not silently receive the standard 30-day treatment.

**First-due boundary**

If VER-TTL-002 is not live by STR-094's first due date (re-probe date + 7 days), STR-094 becomes STALE_UNVERIFIED at read time. No grace period is permitted.

**Composite identity**

The executor must preserve the identity tuple:

(target_host, probe_hash, expected_fixture_or_endpoint)

A cutover must not transfer proof between different hosts, probe hashes, expected fixtures or endpoints without the required new proof.

**Fixture identity**

Where a committed fixture is declared, fixture_hash must equal its SHA-256 and must never be null.

**Tombstone**

VYR-034 remains a tombstone excluded from probing and normal verification count. The cutover must not turn it into an active probe or countable entry.

#### 4.6. Fail-closed execution and idempotency

The same approved request must not be executed more than once as a new cutover.

VER-TTL-005 must retain a durable association between the approved request and its execution result, so a restart or retry can identify an already completed execution and return its original result rather than repeat the mutation.

If the request, signature, approval, suite state, registry state or target identity cannot be verified, no mutation may begin.

If execution produces an uncertain or partial result:

- Stop further mutation attempts.
- Preserve the request, execution and registry read-back evidence.
- Record the outcome as unresolved rather than PASS.
- Do not issue a second mutation to guess the intended state.
- Resolve the state through the supported, authorized registry mutation path.

#### 4.7. Rollback and safety boundary

A failed preflight requires no production mutation.

If an execution failure occurs after mutation begins, VER-TTL-005 must preserve the before/after evidence and stop. Any rollback must be explicitly authorized and performed through the supported VER-TTL-001 mutation path, using the applicable signed approval.

No manual registry rewrite, direct Git edit or unapproved reverse mutation is permitted.

The task must retain sufficient evidence to reconstruct what request was authorized, what mutation was attempted, what registry state was observed and whether restoration was independently verified.

#### 4.8. Scope exclusions

VER-TTL-005 does not:

- Implement the shared runner.
- Run scheduled probes.
- Enforce probe outcomes or create demotion events.
- Create or close regression issues.
- Recreate or replace VER-TTL-003's host-move request controller.
- Change the registry schema or introduce another registry.
- Relax proof-class, currentness, signature or identity requirements.
- Treat a merge, deployment or successful API response as proof of cutover.

Those responsibilities remain with their respective suite members.

### §5. Acceptance criteria (7)

#### AC-001 — Every prior suite member must PASS before cutover

Given a production cutover request is ready for execution.

When VER-TTL-005 evaluates the suite preflight gate.

Then it must confirm PASS for every prior suite member in the exact build order before permitting any production mutation.

Measurable assertions:

- TASK-PRB-001 is PASS.
- TASK-VER-TTL-001 is PASS.
- TASK-VER-TTL-000 is PASS.
- TASK-VER-TTL-002 is PASS.
- TASK-VER-TTL-004 is PASS.
- TASK-VER-TTL-003 is PASS.
- Each prerequisite's required production evidence is available and independently checkable.
- Missing, stale, incomplete or non-PASS prerequisite evidence prevents execution.
- Insertion or verification of the UNIVERSAL_TASKS.yaml file does not substitute for a task's production PASS.

Evidence: Authoritative suite state read-back, each prerequisite's task/evidence reference, preflight result and cutover refusal tests.

Failure condition: Any cutover mutation is attempted while a prior suite member is not PASS or its required evidence is incomplete.

#### AC-002 — Only the approved VER-TTL-003 request can be executed

Given VER-TTL-003 has returned PASS and produced its approved host-move request.

When VER-TTL-005 prepares the cutover.

Then it must consume and execute that approved request without changing its authorized scope.

Measurable assertions:

- The request is traceable to VER-TTL-003.
- VER-TTL-003's PASS is verified.
- The request's original content and approval references are preserved.
- The executed mutation matches the approved request.
- A missing, rejected, modified or unverifiable request is refused.
- No substitute request or independently invented host-move operation is accepted.

Evidence: VER-TTL-003 PASS record, original approved request, request read-back, validation result and executor correlation receipt.

Failure condition: VER-TTL-005 executes a request that did not originate from the passed VER-TTL-003 contract, or mutates beyond the approved request.

#### AC-003 — Signature and approval evidence are valid and independent

Given a VER-TTL-003 request is ready for signed cutover.

When VER-TTL-005 validates the signature and approval package.

Then it must establish that the required authorization applies to the exact request and that the independent evidence requirements are met.

Measurable assertions:

- The signed request is available for verification.
- The signature is cryptographically verified against the approved trusted verification material.
- The signature is bound to the exact request being executed.
- Required approval evidence references the same request.
- The approver is authorized under the governing programme process.
- The evidence-pack signer is independent of the probe author.
- independent_verdict is supplied by a non-author reviewer.
- A missing, invalid, mismatched or untrusted signature or approval prevents cutover.

Evidence: Original signed request, signature-verification receipt, approval reference, signer identity/authorization evidence and independent-verdict receipt.

Failure condition: Cutover proceeds without verifiable request-bound authorization, valid approval or the required independent verification.

#### AC-004 — Registry mutation uses only VER-TTL-001

Given all preflight and signature checks have passed.

When VER-TTL-005 executes the approved cutover.

Then it must perform the mutation exclusively through VER-TTL-001's supported registry mutation path and verify the result by authoritative read-back.

Measurable assertions:

- The mutation is submitted through VER-TTL-001.
- The actual request and mutation match.
- The production registry read-back confirms the approved result.
- No direct Git YAML edit or alternate registry is used.
- No unrelated registry record is altered.
- No unauthorized fixture_hash, probe_hash or proof_class change occurs.
- No actor other than VER-TTL-002 writes read_only_verified = true.

Evidence: VER-TTL-001 mutation receipt, authenticated writer identity, registry before/after read-back, Git YAML change history and audit evidence.

Failure condition: Any mutation bypasses VER-TTL-001, changes an unrelated field or cannot be confirmed from the canonical registry.

#### AC-005 — Cutover fails closed and cannot execute twice

Given a request is missing a prerequisite, its authorization is invalid, or the executor is retrying an earlier execution.

When VER-TTL-005 evaluates or retries that operation.

Then it must refuse an unauthorized execution or return the original completed result without repeating an already completed mutation.

Measurable assertions:

- Incomplete suite PASS states prevent mutation.
- Missing or invalid signature/approval prevents mutation.
- A duplicate execution of the same approved request produces no second cutover.
- An uncertain/partial result is recorded as unresolved, not PASS.
- The executor does not guess the intended state or issue an unapproved corrective mutation.
- Any rollback follows the separately authorized signature and VER-TTL-001 mutation path.

Evidence: Preflight and signature rejection results, duplicate-request/restart tests, execution receipts, registry read-backs and rollback authorization evidence where exercised.

Failure condition: An invalid request mutates production, a completed request executes twice, or an uncertain execution is reported as successful.

#### AC-006 — Existing registry verification rules remain unchanged

Given the production registry is being cut over.

When VER-TTL-005 applies the approved mutation and verifies the resulting state.

Then the suite's status, rejection, identity, fixture, proof-class and currentness rules remain enforced.

Measurable assertions:

- Rejected entries use STALE_UNVERIFIED everywhere.
- reject_reason comes from the single deterministic suite-wide list.
- The exact read-time currentness predicate remains unchanged.
- LEDGER_FINANCIAL retains the 7-day TTL and STANDARD_PRODUCTION retains the 30-day TTL.
- STR-094's first-due zero-grace rule remains enforced.
- Composite identity (target_host, probe_hash, expected_fixture_or_endpoint) remains bound.
- A declared committed fixture has its correct SHA-256 fixture_hash; it is never null.
- VYR-034 remains excluded from probing and the verified count.
- VER-TTL-005 never writes read_only_verified = true.

Evidence: Pre/post registry comparisons, currentness and proof-class read-back, rejection/status checks, fixture-hash verification, STR-094 due-boundary result and VYR-034 exclusion result.

Failure condition: Cutover weakens any existing suite rule, transfers proof to a different identity, modifies an unauthorized field, or promotes an entry outside VER-TTL-002.

#### AC-007 — Final suite closure has complete production evidence

Given the approved cutover has been executed through VER-TTL-001.

When VER-TTL-005 evaluates final completion.

Then it may report PASS only after the production mutation, authoritative read-back, five-piece evidence contract and independent verdict are all complete.

Measurable assertions:

- All prior suite members remain PASS.
- The cutover request and approval are traceable.
- The deployed result matches the approved request.
- The canonical registry read-back confirms the executed result.
- The full five-piece evidence contract is present.
- Each piece contains its actual reference, timestamp and result.
- independent_verdict is a non-author result.
- The evidence-pack signer is independent of the probe author.
- VER-TTL-005's own terminal PASS is not recorded before its live behavioural proof passes.

Evidence: Complete suite PASS ledger, signed request, VER-TTL-001 mutation/read-back receipt, cutover execution record, five-piece evidence pack and independent verdict.

Failure condition: The suite is declared complete without a verified cutover, a missing evidence piece, an author self-verdict or an incomplete upstream PASS state.

### §6. Dependencies

Settled build order: TASK-PRB-001 → TASK-VER-TTL-001 → TASK-VER-TTL-000 → TASK-VER-TTL-002 → TASK-VER-TTL-004 → TASK-VER-TTL-003 → TASK-VER-TTL-005

Required prerequisites:

| Dependency | Lane / service | Required state |
|---|---|---|
| TASK-PRB-001 | PLATFORM / shared probe runner | PASS, merged and deployed |
| TASK-VER-TTL-001 | PLATFORM / canonical Git YAML registry and CLI | PASS, merged and deployed, including field ACLs |
| TASK-VER-TTL-000 | PLATFORM / one-time registry bootstrap | PASS; all six entries evaluated and initial state recorded |
| TASK-VER-TTL-002 | PLATFORM / scheduled probe orchestration and result-state enforcement | PASS, merged and deployed |
| TASK-VER-TTL-004 | PLATFORM / regression-issue creator | PASS, merged and deployed; event-to-issue and restoration lifecycle proven |
| TASK-VER-TTL-003 | PLATFORM / host-move request controller | PASS; its approved request and output contract are the sole upstream request source |

Direct dependencies: VER-TTL-005 requires both VER-TTL-004 PASS and VER-TTL-003 PASS. It also rechecks every earlier suite member's PASS and evidence before mutation. VER-TTL-001 is the sole supported registry mutation path used by the executor.

VER-TTL-003 boundary: The existing RECORD 4 is the authoritative definition of the host-move request controller. VER-TTL-005 consumes its PASS and approved request; it does not recreate or alter RECORD 4's internal contract.

Final sequence rule: VER-TTL-005 is the terminal suite member. The suite is complete only after every prior member has PASS and VER-TTL-005 itself achieves PASS following signed execution and independent production verification.

### §7. Live proof route

- **proof_route_id:** PR-VER-TTL-005-LIVE-01
- **proof_mode:** PRODUCTION_LIVE
- **target_server:** BLOCKED_SOURCE — production registry host/service identity
- **target_service:** Deployed VER-TTL-005 signed cutover executor using the VER-TTL-001 canonical registry mutation path
- **target_environment:** Production
- **entrypoint:** Actual deployed signed-request acceptance, authorization-verification and cutover-execution entrypoint, invoking the supported VER-TTL-001 mutation interface. Exact deployed runtime path is unrecovered; see GAPS.
- **trigger:** A real approved VER-TTL-003 host-move request after all six prior suite prerequisites have achieved PASS with complete evidence.
- **input_fixture:** The actual approved VER-TTL-003 request; request-bound signature and approval evidence; all prior suite PASS records; canonical registry before-state; required committed fixtures and their recorded hashes. No invented target, host or request payload may be substituted.
- **expected_observable_result:** The executor verifies every prerequisite and signed authorization, performs exactly the approved production registry mutation through VER-TTL-001, reads back the canonical registry state, preserves existing verification invariants and audit history, and produces the complete five-piece evidence package with an independent verdict. No unauthorized or duplicate cutover occurs.
- **verification_method:** Inspect deployed VER-TTL-005 revision and actual entrypoint; verify all prior suite PASS records and evidence; inspect the original VER-TTL-003 request and its PASS; verify the signature and approval binding to that exact request; verify signer and reviewer independence; trace the executor's mutation through VER-TTL-001; compare request, mutation receipt and canonical registry before/after read-back; run duplicate-request and fail-closed cases; verify the preserved currentness, proof-class, identity and tombstone rules; reconcile all five evidence pieces; obtain a non-author independent verdict.
- **evidence_destination:** Canonical Git YAML registry and its audit/change history; signed cutover approval/request record; actual executor and mutation receipts; complete production task evidence pack; independent-verdict record.
- **safety_constraints:** No cutover without all required prior suite PASS states; no unsigned or unapproved request; no unverified signer; no self-verdict; no direct registry edits; no mutation bypassing VER-TTL-001; no additional registry; no manual status promotion; no read_only_verified = true outside VER-TTL-002; no relaxed proof-class or identity rules; no fixture-hash substitution; no secret material in evidence.
- **cleanup_procedure:** Before mutation, an unsuccessful preflight results in no production write. After a mutation begins, preserve the exact request, authorization, execution receipt, registry read-back and audit evidence. For an uncertain or partial result, stop and do not retry blindly. Any required rollback must have separate valid authorization and use the supported VER-TTL-001 mutation path. Never manually rewrite the registry or erase cutover/audit history.

Required five-piece evidence contract:

1. merged_commit_sha — actual merged commit for VER-TTL-005 and the cutover implementation; reference, timestamp and result required.
2. ci_run_url — real CI run tied to the merged implementation, including authorization, suite-gate, mutation and failure-safety tests; reference, timestamp and result required.
3. deploy_proof — actual deployed VER-TTL-005 revision and resolved production service identity; reference, timestamp and result required.
4. live_behavioral_probe — real signed request, complete-suite preflight, actual VER-TTL-001 mutation receipt, canonical registry read-back and final state; reference, timestamp and result required.
5. independent_verdict — a non-author reviewer verifies the signature/approval boundary, all prior PASS states, actual production mutation and registry read-back. The evidence-pack signer must be independent of the probe author. Reference, timestamp and result required.

A signed document without verified execution is insufficient. A successful mutation without canonical registry read-back is insufficient. A local test or merged commit alone is insufficient.

### §8. BLOCKED_SOURCE register

VER-TTL-005-BS-001 — PRODUCTION_REGISTRY_HOST_SERVICE_IDENTITY: BLOCKED_SOURCE. Retrieve the exact production registry host and deployed service identity from the live host/deployment record and bind it to the TASK-STANDARD-v1 target-host value. Do not substitute a host, IP address or service unit.

VER-TTL-005-BS-002 — CUTOVER_SIGNING_AUTHORITY_AND_TRUSTED_VERIFICATION_KEY: BLOCKED_SOURCE. Retrieve the approved signing authority, trusted signature-verification material and exact verification procedure. Do not invent a signing key, key identifier, cryptographic algorithm, trust root or signature-verification endpoint.

VER-TTL-005-BS-003 — CUTOVER_APPROVER_IDENTITY_AND_AUTHORITY: BLOCKED_SOURCE. Retrieve the authorized cutover approver identity and the governing approval evidence/authority. The record requires signed approval, but no named approver identity is supplied. Do not invent one.

VER-TTL-005-BS-004 — DETERMINISTIC_REJECT_REASON_REGISTER: BLOCKED_SOURCE. Retrieve the existing suite-wide deterministic reject_reason list and its authoritative source. All rejected entries must use STALE_UNVERIFIED everywhere and reasons from that single list. VER-TTL-005 must not add or substitute reason values.

Pinned board source — reference only, not current-state evidence:

- Repository: surendra2304/FRIDAY-Universe
- File: docs/collaboration/WORK_BOARD.yaml
- Pinned revision: main @ 0d3e7a4e4

No production host, signing key, approver identity or other external value is invented here.

### §9. Sizing breakdown — 8h, L band

| Work item | Estimate |
|---|---|
| Complete-suite PASS preflight and evidence validation | 1.0h |
| VER-TTL-003 request ingestion and approved-scope validation | 1.0h |
| Signature, approval and independent-signer verification | 1.0h |
| VER-TTL-001 mutation-path integration | 1.5h |
| Fail-closed, idempotency, recovery and rollback controls | 1.0h |
| Registry policy/invariant checks and authoritative read-back | 1.0h |
| Production integration, live behavioural proof and five-piece evidence handoff | 1.5h |
| TOTAL | 8.0h |

The estimate excludes the shared runner, registry implementation, scheduled probe enforcement, regression-issue creation and VER-TTL-003 request-controller implementation. Those belong to their respective suite members.

### §10. Completion decision

NOT COMPLETE AT FILING.

VER-TTL-005 is complete only when:

- Every preceding suite member has achieved PASS with its required evidence.
- VER-TTL-003 has achieved PASS and supplied the approved host-move request.
- The exact request's signature and approval are successfully verified.
- The signature is bound to the exact request executed.
- The evidence-pack signer is independent of the probe author.
- An independent non-author verdict is present.
- The approved production mutation is executed exclusively through VER-TTL-001.
- The authoritative registry read-back matches the approved request.
- No unrelated registry entry or field is modified.
- All existing status, rejection, proof-class, TTL, identity, fixture-hash, zero-grace and tombstone rules remain unchanged.
- The execution is idempotent and all uncertain/failed cases remain fail-closed.
- The five-piece evidence contract is complete, with reference, timestamp and result for every piece.
- The production service and live behavioural result are independently verified.

Final suite closure: VER-TTL-005 is the terminal suite member. The suite is complete only when the entire settled build order has PASS and VER-TTL-005's own signed cutover, canonical read-back and independent verdict are accepted.

Design-gate status remains OPEN until Gemini confirms the record gate-clean. Implementation approval and production verification remain separate decisions.

### GAPS — VER-TTL-005

1. Production registry host and deployed service identity are BLOCKED_SOURCE.
2. Cutover signing authority, trusted verification key/material and signature-verification procedure are UNRECOVERED.
3. Named cutover approver and its authority evidence are UNRECOVERED.
4. The exact deterministic reject_reason list and authoritative source are UNRECOVERED.
5. The exact deployed VER-TTL-005 runtime entrypoint and its service/deployment identity are UNRECOVERED.
6. The exact VER-TTL-001 mutation command/interface invocation is not reproduced because its precise command was not supplied in the record material. The required boundary remains the supported VER-TTL-001 registry mutation path.
7. The actual VER-TTL-003 request schema, host-move fields and approved-request output contract remain governed by its existing RECORD 4. This record deliberately does not invent or replace those contents.
8. The exact production rollback/recovery procedure and approval reference remain to be bound to the authoritative operational process; no direct-edit or unapproved rollback path is permitted.
9. created_at, named author, worker queue, assigned worker, source-record URL, source-board state, recreation batch and legacy source IDs are not supplied for this newly created task.
10. affected_agents and any additional task-type or worker-assignment fields required by the eventual filing schema must be populated from the authoritative task record, not invented.
11. TASK-STANDARD-v1.1 lists a strict target_host enum that does not include BLOCKED_SOURCE. The user-mandated BLOCKED_SOURCE value is retained unchanged; the target-host gate must remain unresolved rather than substituting an enum member.
