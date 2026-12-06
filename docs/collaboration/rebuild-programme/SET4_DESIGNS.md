# SET 4 — Inference standalone ACTIVE_RECREATE designs (ChatGPT)

- Designer: ChatGPT — Systems & Evidence Architect (Thinking mode ON)
- Conversation: https://chatgpt.com/c/6b116c5c-5f6c-83ee-9539-6b3479bd3f97 ("Confirm Documents Read")
- Date: 2026-12-03
- Status: DESIGNED_PENDING_GEMINI_GATE
- Original delivery: 2026-12-03 20:40–21:28 IST (48m; reply "Worked for 29m 2s")
- Source files (verbatim carry, read in full by the filer):
  - ~/workspace/agents/d3d1b97d-a7e3-44b3-b33c-9541b63e0e3c/subagent-output/3ae8e833-4572-490c-baeb-1701b8810086-result-bc884673b06f.txt (81,364 B; Part 1, designs 1–12)
  - ~/workspace/agents/d3d1b97d-a7e3-44b3-b33c-9541b63e0e3c/subagent-output/3ae8e833-4572-490c-baeb-1701b8810086-context-1200187d65c0.txt (76,409 B)
  - ~/workspace/agents/d3d1b97d-a7e3-44b3-b33c-9541b63e0e3c/subagent-output/e62e287a-5a2c-4b9a-aaf4-3e77dbd389b5-result-d258f6e5e76c.txt (60,208 B; Part 2, designs 13–24 + registers)
  - ~/workspace/agents/d3d1b97d-a7e3-44b3-b33c-9541b63e0e3c/subagent-output/e62e287a-5a2c-4b9a-aaf4-3e77dbd389b5-context-5ab770a50c69.txt (54,505 B)

## Recovery history (provenance — read before citing this file)

- The original Set 4 reply text never persisted to the subagent-output store.
  A verbatim re-send attempt failed (ChatGPT cannot retrieve the original reply
  from its records), and the browser's PDF export of the conversation was
  VERIFIED INSUFFICIENT by the coordinator (pdftotext 77,751 B: all long replies
  render collapsed in the page export — only the Set 3 regeneration tail survives).
- The reply was recovered 2026-12-03 ~22:42–22:46 IST via two chunked verbatim
  carries through the same browser task (browser-task:486debd7): Part 1
  (designs 1–12) and Part 2 (designs 13–24 + consolidated/dependency registers
  + handoff). Nothing in the verbatim section below was retyped, summarised,
  or reconstructed from memory.

## Verification performed by the filer (2026-12-03 ~22:47 IST)

- Part 1 result file body == Part 1 context file body (byte-identical after
  stripping the 4-space handoff indentation): 76,035 B, 1,190 lines.
- Part 2 result file body == Part 2 context file body (byte-identical after
  stripping the 4-space handoff indentation): 54,281 B, 1,377 lines.
- Boundary check: Part 1 ends exactly after the TASK-IG-INF-04 design (live
  proof route cleanup_procedure "preserve evidence, remove temporary inputs");
  Part 2 starts exactly at "13. TASK-IG-INF-05"; no overlap, no gap.
  Part 1 contains no IG-INF-05 design heading; Part 2 contains no IG-INF-04
  design heading.
- Content: 24 design headings in the expected order; all 24 size M
  (INF-013 5h, INF-014 5h, INF-015 4h, INF-016 6h, WF-015-INFERENCE-001 5h,
  INF-001 5h, INF-002 5h, WF-007 5h, INF-003-W5 5h, INF-005 5h, IG-INF-03 4h,
  IG-INF-04 4h, IG-INF-05 4h, IG-INF-06 4h, INF-009 4h, INF-008 4h, INF-006 4h,
  IG-INF-01 4h, INF-049 4h, REL-167 4h, P22-14 4h, P22-15 4h, P22-27 4h,
  P22-03-FIX 5h) = 107h total; 97 AC markers (4 per design except
  P22-03-FIX with 5); Sections 1, 5, 6 and the handoff status line present;
  connector facts present (local main 0d3e7a4e44a6d14247ada2afec4448fd0c86fe32,
  remote main ee31b3a72e25af2473d70237446548a5412544d2, INF-017 / flash-lite
  policy conflict, test_inf015_flash_lite_catalogue.py).
- Combined verbatim body SHA-256:
  f0cb4276284f3c6a4bd52cf0cdc69af87b786b164ba3a184bc5f3b5d434c5048
  (130,317 B, 2,568 lines).

## Material findings (designer's own gates — NOT claimable)

- Execution readiness BLOCKED_SOURCE: FRIDAY-Server:8001 NOT directly
  verified (S1 Inference.service is inactive/dead and is NOT the
  FRIDAY-Server instance; process/listener/revision/route unverified).
- Dependency cycle in the priority cluster: INF-013 -> INF-016 ->
  INF-013/INF-015, INF-015 -> INF-016 (bootstrap/edge correction needed
  before normal claim sequence).
- INF-015 policy conflict: Inference/tests/test_inf015_flash_lite_catalogue.py
  asserts gemini-3.5-flash-lite supported and gemini-2.5-flash-lite NOT
  supported (attributed to a later INF-017 decision) while the brief requires
  both — owner ruling required before execution/acceptance.
- Filed Inference disposition map not retrieved in full (ACTIVE_RECREATE taken
  from briefs; no old status inherited).
- Missing exact fixtures/contracts for WF-004/WF-005, WF-007, Wave 5
  profile/SLO, INF-005, IG-INF-03/04/05/06, INF-009, INF-008, INF-006,
  INF-049, REL-167, P22-14, P22-15, P22-27, P22-03.
- Port conflict: README/docker-compose container 8000/host 8004 vs
  DEPLOYMENT_GUIDE/AGENTS.md port 8001.
- Five-piece evidence contract: all five pieces currently NOT_CAPTURED —
  requirements for future completion, not assertions of completion.
- Gate note for Gemini (filed verbatim in the reply): the designs use
  proof_mode values such as live_behavioral_completion /
  live_capability_generation rather than the TASK-STANDARD-v1.md §2 enum
  PRODUCTION_LIVE — the gate must rule on conformance.

---

SET 4 — Inference: 24 standalone ACTIVE_RECREATE designs

24 designs completed Execution readiness blocked

Scope: Exactly the 24 supplied Inference records, in the requested order. No other records have been designed. No board records, repository files, service configurations, or Git branches have been changed.

1. Connector verification and source reconciliation
Live facts obtained

Connector tool

Result

What it proves

mcp__FRIDAY_x_Claude_x_ChatGPT__get_system_info

Operator Muse; connected workspace /opt/friday_universe on Oracle Server 2; branch main; local commit prefix 0d3e7a4e4; Inference appears in the agent list.

The connector's active workspace and local fleet overview. It does not prove FRIDAY-Server's live state.

mcp__FRIDAY_x_Claude_x_ChatGPT__git_status

Branch main, but modified Forge test files and multiple untracked files/directories.

The connected worktree is dirty. I did not clean, stage, or modify it.

mcp__FRIDAY_x_Claude_x_ChatGPT__read_file on .git/refs/heads/main

Full local main ref: 0d3e7a4e44a6d14247ada2afec4448fd0c86fe32.

Exact local checkout commit. It is not the current remote main.

mcp__FRIDAY_x_Claude_x_ChatGPT__oracle_check_service({agent:"Inference"})

Server 1: Inference.service; loaded, disabled; Active: inactive (dead).

The Server 1 systemd unit is inactive. It does not establish the state of the separate FRIDAY-Server instance.

mcp__FRIDAY_x_Claude_x_ChatGPT__oracle_get_logs({agent:"Inference",lines:40})

Server 1: Inference.service — -- No entries --.

No recent journal entries were returned by this connector query. It does not prove a successful live request.

mcp__FRIDAY_x_Claude_x_ChatGPT__oracle_check_service({agent:"friday"})

Server 1: FRIDAY.service; loaded, disabled; Active: inactive (dead).

The Server 1 FRIDAY unit is also inactive. This is not a direct check of FRIDAY-Server.

mcp__FRIDAY_x_Claude_x_ChatGPT__oracle_get_logs({agent:"friday",lines:20})

Server 1: FRIDAY.service — -- No entries --.

Same limitation: no recent entries returned.

mcp__FRIDAY_x_Claude_x_ChatGPT__list_directory({subpath:"Inference"})

Returned the Inference source tree, including app/, tests/, providers/, inference_runtime/, deployment files and documentation.

The connector checkout contains the Inference repository. It does not prove which revision is deployed on FRIDAY-Server.

mcp__FRIDAY_x_Claude_x_ChatGPT__read_file on Inference/SYSTEM_MANIFEST.md

Configured public URL is /inference; manifest expressly says current deployment state is not verified.

Repository configuration only, not live availability.

mcp__FRIDAY_x_Claude_x_ChatGPT__read_file on Inference/README.md and Inference/docker-compose.production.yml

README describes container port 8000, host port 8004; Compose maps 8004:8000.

There are different deployment descriptions in the repo. These cannot be substituted for a live FRIDAY-Server:8001 check.

mcp__FRIDAY_x_Claude_x_ChatGPT__read_file on DEPLOYMENT_GUIDE.md and AGENTS.md

They describe Inference on port 8001 and the deployment guide gives a local uvicorn command using 8001.

The documented systemd/host deployment configuration. It is not proof the process is currently running there.

mcp__FRIDAY_x_Claude_x_ChatGPT__search_code for TASK-INF-013 and TASK-INF-014

Found rows in local docs/collaboration/WORK_BOARD.yaml at lines 6634 and 6712.

Those IDs already appear in the connected checkout. Their complete row bodies and authoritative status were not retrieved.

mcp__FRIDAY_x_Claude_x_ChatGPT__search_code for TASK-INF-015 and TASK-INF-016

Found local work-board rows at lines 6975 and 6990, plus Inference/FRIDAY source references and tests.

These IDs also appear in the connected checkout. It does not confirm their disposition-map status.

mcp__FRIDAY_x_Claude_x_ChatGPT__search_code for TASK-WF-015-INFERENCE-001

Found a local work-board row at line 108 and file-ownership/activity references.

The workflow record also appears in the connected checkout. Its current authoritative status was not retrieved.

mcp__FRIDAY_x_Claude_x_ChatGPT__github_list_actions({limit:30})

Most recent main push SHA returned: ee31b3a72e25af2473d70237446548a5412544d2, created 2026-12-03T15:23:27Z. Fleet Continuous Deployment run 47137971122 completed successfully for that SHA. FRIDAY Universe CI/CD run 47137971235 was queued; a structure/safety job remained in progress.

The latest remote main revision and the reported state of those workflow runs at query time. It does not prove the Inference service on FRIDAY-Server is serving that SHA.

Important source and host gaps

A. FRIDAY-Server:8001 was not directly verified.

The connector's service checker reports the Oracle Server 1 unit, not the distinct FRIDAY-Server instance. The previous filed TASK-INF-035-PRODUCTION-VERIFY.md also records historical evidence that Server 1's local Inference service was dead and port 8001 there was an SSH tunnel to an AWS host. That document is dated 2026-11-25; it is useful historical context, not a fresh FRIDAY-Server probe.

The repository contains different port/deployment descriptions: the deployment guide maps the systemd deployment to 8001, while the README and Compose describe 8000/8004. The task briefs' required target remains FRIDAY-Server, Inference on port 8001, but its current listener, process, deployed SHA, and behavioural endpoint have not been directly confirmed.

Therefore, every one of the 24 tasks has:

live_target_readiness: BLOCKED_SOURCE — direct FRIDAY-Server:8001 process, listener, deployed revision, and behavioural endpoint not verified by the available connector route.

B. The filed Inference disposition map was not retrieved in full.

A search for Inference disposition map returned no matching source. The connector did expose docs/collaboration/WORK_BOARD.yaml, but its file-reading function did not provide a line-range read, and the search results only returned matching lines—not complete row bodies. The local worktree is also behind the remote main revision.

Accordingly:

The ACTIVE_RECREATE disposition below is taken from your supplied Set 4 instructions.

It is not claimed to have been independently confirmed against the filed disposition map.

The exact original board status, evidence summary, and row permalink remain BLOCKED_SOURCE.

The local row positions found for INF-013, INF-014, INF-015, INF-016 and WF-015 are not treated as authoritative remote row links.

No old status, evidence, or VERIFIED label has been inherited.

C. INF-015 contains a real policy conflict.

Inference/tests/test_inf015_flash_lite_catalogue.py currently asserts:

gemini-3.5-flash-lite is supported.

gemini-2.5-flash-lite is not supported.

Its comments attribute the removal of the legacy model to a later INF-017 decision. The checked-out work-board text associated with INF-015, however, describes keeping the legacy model for existing callers. Your Set 4 brief requires both models to be selectable and runnable.

The task design below preserves your supplied requirement, but INF-015 must not be executed or accepted until Muse and Gemini reconcile the later removal decision against this re-creation brief.

D. The priority cluster contains a dependency cycle.

The supplied edges form this cycle:

INF-013 depends on INF-016.

INF-016 depends on INF-013 and INF-015.

INF-015 depends on INF-016.

These are hard sequencing edges as written. The three tasks cannot all become claimable in a normal dependency queue without an owner-approved dependency correction or bootstrap rule. I have preserved the supplied dependencies rather than silently deleting or rewriting them.

2. Shared record envelope

The following exact values apply to each of the 24 designs:

Field

Value

lane

INFERENCE

priority

P1

record_disposition

ACTIVE_RECREATE — supplied brief; disposition-map confirmation blocked

recreation_batch

SET4_INFERENCE

task_class

live_service

target_host

FRIDAY-Server

scoreboard_tier

P1_UNIVERSE

legacy_id

The task ID itself

legacy_source_ids

[the task ID itself]

source_record_url

BLOCKED_SOURCE for the exact row permalink. Source file candidate: docs/collaboration/WORK_BOARD.yaml, but the full authoritative row and remote permalink were not retrieved.

source_board_state

BLOCKED_SOURCE — full authoritative source row not retrieved

original_status

BLOCKED_SOURCE — do not inherit

original_evidence_summary

BLOCKED_SOURCE — do not inherit

implemented / tested / merged / deployed / production_verified

Separate lifecycle fields; all must be independently populated from new evidence. No inherited completion state.

task_type below is a descriptive classification for the task. It must be checked against the exact accepted vocabulary in the master task template before any board entry is made.

Common proof-route contract

Each task has a unique proof_route_id and its own fixture and expected behavioural result. The shared route envelope is:

Route field

Shared value

target_server

FRIDAY-Server

target_service

Inference

target_environment

Production, under an approved and bounded test window

entrypoint

Direct service route on FRIDAY-Server, normally http://127.0.0.1:8001/v1/chat/completions; confirm the deployed route and authentication contract before probing

evidence_destination

docs/collaboration/TASK-<ID>-EVIDENCE.md, plus a run-specific raw-evidence directory approved by Muse on FRIDAY-Server

safety_constraints

Use secret-store/environment credentials only; redact request secrets and provider keys; no destructive tool calls; no unapproved provider failure injection; no unapproved load test; no production restart without clearance

cleanup_procedure

Remove temporary fixtures, stop controlled load, restore any approved temporary test configuration, preserve evidence, and verify no test-only setting remains

No task may count /health, HTTP 200, process-up, unit tests, mocked provider responses, or a successful CI job as its live behavioural proof.

Common five-piece evidence contract

Every task must supply all five pieces, with a reference, timestamp, and result:

merged_commit_sha — exact merged SHA containing the task implementation.

ci_run_url — successful CI run for that merged SHA.

deploy_proof — evidence that the relevant merged revision is actually deployed to FRIDAY-Server, including deployed revision/process fingerprint. A fleet deployment workflow success alone does not prove this particular service is running that revision.

live_behavioral_probe — redacted fixture, request, actual response, provider/model/routing metadata, and relevant service trace/log output.

independent_verdict — non-author reviewer verdict referencing the acceptance criteria and the other four evidence pieces.

All five are currently NOT_CAPTURED. They are requirements for future completion, not assertions of completion.

3. Priority cluster
1. TASK-INF-013 — Preserve caller token budgets for model="auto"

Size: M — 5 focused hours
Task type: routing_budget_bugfix
Dependency status: BLOCKED_DEPENDENCY_CYCLE + BLOCKED_SOURCE

Original claim: Selecting model='auto' on Inference does not silently divert callers into a 60-token fast lane or truncate completions below their requested budget. The live proof route submits a real completion request with model='auto' (and explicit token budget) to Inference on FRIDAY-Server:8001 and verifies that the returned output is not capped at 60 tokens by an implicit fast-lane default.

Problem statement: The auto path may apply a smaller default completion cap without respecting the caller's explicit max_tokens. A caller can receive a response that ends early even though it requested a larger budget.

User impact: Long responses, structured answers, and tool-oriented generations can be silently shortened. The caller cannot reliably distinguish an intentional concise answer from an internal token cap.

Desired outcome: The auto path preserves the explicitly requested budget and reports truthful routing and completion metadata.

Canonical claim: When a caller submits a completion request with model="auto" and an explicit approved token budget greater than the implicit fast-lane cap, Inference must preserve that budget through selection and generation and return a completion consistent with the fixture's expected minimum, without silently applying a 60-token default or misreporting the selected provider/model.

Scope in: model="auto" budget propagation, default selection limits, completion metadata, truncation behaviour, and the relevant routing tests.

Scope out: General adaptive policy redesign, named-model budget policy, and global context-window redesign. Those belong to INF-016 and INF-005.

Dependencies:

TASK-INF-016 — owning lane INFERENCE; resource: adaptive routing policy on Inference; required state: approved and observable complex/simple model-tier policy; exact prerequisite: adaptive selection must expose the policy path that auto uses; independence: separate policy-selection deliverable, but supplied hard edge creates a cycle.

TASK-INF-CANON-03 — owning lane INFERENCE; resource: canonical complex-vs-simple routing contract; required state: accepted classification fixtures and expected tier/model outputs; exact prerequisite: approved complex/simple routing reference; independence: distinct canonical contract.

Implementation approach: Trace how model="auto" is resolved, identify where any 60-token cap enters the request, ensure an explicit caller budget survives the entire selection/provider path, and add regression coverage. Avoid introducing a second implicit cap.

Affected files/services: Inference/app/providers/gateway.py, Inference/app/api/v1_core_routes.py, the active completion request schema, and associated routing tests.

Test fixtures: A real model="auto" completion fixture with an explicit approved budget above 60 and a prompt whose expected minimum completion length is recorded. The numeric budget and minimum output length must come from an approved fixture, not be invented.

Resource requirements: FRIDAY-Server Inference service, approved test provider credential, bounded single-request fixture, redacted usage and routing metadata.

Risk level: Medium.
Rollback plan: Revert the narrow budget-propagation change to the verified prior merged commit; redeploy only under approval; re-run the same fixture and confirm the earlier request path is restored.

Acceptance criteria:

AC-013-01 — Caller budget propagation. Given an auto request with an explicit approved max_tokens, when Inference resolves and dispatches it, then the provider request must retain the requested budget. Measurable assertion: captured effective generation limit equals the fixture's requested value and is not silently replaced by 60. Evidence: redacted request plus provider-dispatch trace. Failure: effective budget is missing, lower than requested, or silently reset.

AC-013-02 — Real completion behaviour. Given a fixture requiring more than 60 completion tokens and an approved budget sufficient for it, when the real FRIDAY-Server endpoint serves the request, then the response must satisfy the fixture's expected minimum and truncation assertion. Measurable assertion: returned usage and finish reason match the fixture's expected result; no implicit 60-token truncation. Evidence: raw response, usage, finish reason, trace. Failure: response is cut at the hidden cap or the result cannot distinguish provider limitation from gateway truncation.

AC-013-03 — Honest routing receipt. Given a live auto request, when routing completes, then the response/trace must identify the actual provider and model used and any fallback. Measurable assertion: receipt values agree with the observed provider dispatch. Evidence: response plus server trace. Failure: silent fallback or inaccurate attribution.

AC-013-04 — Named-model isolation. Given an existing named-model control fixture, when it is executed after the auto fix, then its budget and route remain within its existing approved contract. Measurable assertion: no regression against the saved named-model baseline. Evidence: before/after fixture results. Failure: the fix changes named-model behaviour outside scope.

Live proof route:

proof_route_id: LIVE-INF-013-01

proof_mode: live_behavioral_completion

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded single-request probe

entrypoint: direct POST /v1/chat/completions

trigger: one real request with model="auto" and explicit approved max_tokens

input_fixture: owner-approved prompt requiring more than 60 output tokens, with a recorded minimum expected completion

expected_observable_result: explicit budget reaches the selected provider; no hidden 60-token cap; output meets fixture expectation; truthful usage and route attribution

verification_method: compare request, provider dispatch trace, returned usage, finish reason, and response content

evidence_destination: task-specific evidence note and raw request/response/trace capture

safety_constraints: no broad sampling or load; no keys in artifacts

cleanup_procedure: remove only temporary fixture material; retain redacted proof

Five-piece evidence probe result: The live probe must demonstrate the no-hidden-60-token-cap behaviour. All other evidence pieces follow the common contract.

2. TASK-INF-014 — Let uvicorn own graceful SIGTERM shutdown

Size: M — 5 focused hours
Task type: process_lifecycle_reliability
Dependency status: BLOCKED_SOURCE — target host lifecycle and prerequisite status not verified

Original claim: Inference removes its log-only SIGTERM handler so uvicorn owns process shutdown and drains active requests cleanly instead of hanging until a forced kill.

Problem statement: A log-only SIGTERM handler can intercept process shutdown without performing the lifecycle work expected by uvicorn. This can leave an active request hanging and force the operator to kill the process.

User impact: Deployments and restarts can interrupt active generations, prolong recovery, or leave a worker in an ambiguous shutdown state.

Desired outcome: The process manager and uvicorn perform a controlled shutdown, allowing active requests to drain and the service to restart cleanly.

Canonical claim: When the Inference service receives SIGTERM while an approved real request is in flight, uvicorn must perform its normal shutdown lifecycle, complete or safely terminate the request according to the approved drain policy, and exit without a log-only handler trapping the signal or requiring a forced kill.

Scope in: SIGTERM handler ownership, ASGI lifespan, uvicorn shutdown, service-unit stop behaviour, request drain evidence.

Scope out: Generic crash-loop monitoring implementation and unrelated FRIDAY service lifecycle changes.

Dependencies:

FRIDAY-Server Inference:8001 lifecycle — owning lane INFERENCE/PLATFORM; resource: service unit and process manager; required state: confirmed unit/process mapping and approved maintenance window; exact prerequisite: a known running target process whose restart can be controlled; independence: environment prerequisite, not a code task.

TASK-OBS-001 — owning lane OBSERVABILITY (prefix-based; exact source lane must be verified); resource: crash-loop/health alerting; required state: alert path installed and observable during service restart; exact prerequisite: monitor can distinguish normal stop/start from unplanned crash loop; independence: independent monitoring deliverable.

Implementation approach: Inspect the actual deployed unit and ASGI app before editing. Remove only the log-only signal interception, retain proper logging through lifecycle callbacks, verify uvicorn's graceful shutdown settings, and test a request that is already in flight. Do not invent the drain timeout.

Affected files/services: Inference app entrypoint and lifespan code, signal handlers, FRIDAY-Server /etc/systemd/system/Inference.service and its drop-ins.

Test fixtures: A safe long-running real completion request, service lifecycle capture, pre/post process identity and request trace.

Resource requirements: FRIDAY-Server service operator access, approved maintenance slot, one bounded provider request, service journal capture.

Risk level: High, because the task exercises production process termination.
Rollback plan: Revert the handler/lifecycle change and restore the previously verified service unit/configuration; restart only under explicit clearance; confirm a normal service start and a real completion request. Forced kill is not an acceptance step.

Acceptance criteria:

AC-014-01 — Signal ownership. Given a deployed Inference process with the revised lifecycle code, when the service manager sends SIGTERM, then uvicorn must enter its shutdown lifecycle. Measurable assertion: logs/process trace show uvicorn shutdown lifecycle rather than only a custom log statement. Evidence: timestamped process and journal capture. Failure: custom handler consumes the signal without invoking the normal lifecycle.

AC-014-02 — In-flight drain. Given an approved real completion request already in progress, when SIGTERM is delivered, then the request must complete or terminate according to the documented graceful-drain contract. Measurable assertion: request has a final, attributable outcome and is not left hanging until forced termination. Evidence: request trace, response, service journal. Failure: request hangs, is silently dropped, or requires an unapproved kill.

AC-014-03 — Clean process exit. Given the drain has finished, when uvicorn exits, then the old process must terminate cleanly and relinquish the service port. Measurable assertion: stop result and process exit evidence match the service unit's approved shutdown behaviour. Evidence: service manager output and process identity capture. Failure: process remains stuck or a second process collides with the port.

AC-014-04 — Restart and serve. Given the approved restart completes, when a new real completion request is sent, then the new process must serve it with valid response and attribution. Measurable assertion: successful real generation on the new process, not a health check. Evidence: post-restart request/response plus process fingerprint. Failure: new worker cannot serve the request or the old process remains.

Live proof route:

proof_route_id: LIVE-INF-014-01

proof_mode: live_process_lifecycle

target_server: FRIDAY-Server

target_service: Inference:8001 under systemd/uvicorn

target_environment: production; explicit maintenance clearance required

entrypoint: real completion request on POST /v1/chat/completions, followed by service-manager SIGTERM

trigger: hold one approved request in flight, issue controlled service stop, observe drain, then restart

input_fixture: bounded request with a visible completion and correlation ID

expected_observable_result: normal uvicorn shutdown, request drain outcome, clean exit, new process, subsequent real completion succeeds

verification_method: correlate request trace, journal, process exit, port ownership, and post-restart request

evidence_destination: task evidence note and run-specific journal/process/request capture

safety_constraints: no forced kill as a normal test, no production restart without explicit approval, do not guess stop timeout

cleanup_procedure: restore approved service configuration, restart service if needed, confirm stable process and retain redacted logs

Five-piece evidence probe result: The live probe must demonstrate uvicorn-owned shutdown and request drain. A systemd restart succeeding by itself is insufficient.

3. TASK-INF-015 — Support both Gemini Flash-Lite model IDs

Size: M — 4 focused hours
Task type: provider_catalogue_feature
Dependency status: BLOCKED_POLICY_CONFLICT + BLOCKED_DEPENDENCY_CYCLE

Original claim: Inference's model adapter includes gemini-3.5-flash-lite in SUPPORTED_MODELS while retaining gemini-2.5-flash-lite so both models are selectable and runnable.

Problem statement: The brief requires both model IDs, but the checked-out tests and later INF-017 comments say the legacy gemini-2.5-flash-lite ID was removed. Re-enabling it without resolving that policy change risks reintroducing a model alias that the owner deliberately retired.

User impact: Callers pinned to either model ID may be rejected or routed incorrectly if the adapter catalogue and live selectable model set disagree.

Desired outcome: After policy reconciliation, both approved IDs are advertised and can be invoked through the live adapter—or the brief is formally superseded before work begins.

Canonical claim: When a caller selects either approved Flash-Lite model ID on Inference, the Gemini adapter must accept and execute that model, return truthful model/provider attribution, and preserve the other approved model's availability, without rejecting either as unsupported.

Scope in: Gemini adapter catalogue, capabilities, model selection, live direct requests for both IDs, and catalogue tests.

Scope out: Provider-key probing redesign, broad model-catalogue refactor, and changing unrelated Gemini model pins.

Dependencies:

TASK-INF-016 — owning lane INFERENCE; resource: adaptive-routing policy; required state: approved routing policy and candidate-selection integration; exact prerequisite: both model candidates must be considered in the approved tier-selection policy; independence: separate routing-policy output, but supplied edge forms a cycle.

TASK-VOI-021 — owning lane VOICE (prefix-based; exact lane must be verified); resource: Flash-Lite key-probe model pin; required state: confirmed model ID used by the key-probe and fleet voice path; exact prerequisite: model pin context and its remaining callers are reconciled; independence: independent voice integration dependency.

Implementation approach: Before editing, obtain an explicit owner ruling on whether the legacy model is again supported. If confirmed, update the adapter, advertised capabilities, catalog responses and live probes together. Do not simply change a test to make it green.

Affected files/services: Inference/app/providers/gemini.py, Inference/tests/test_inf015_flash_lite_catalogue.py, model catalogue/capability response path, provider routing.

Test fixtures: One safe real completion fixture per approved ID, using the production-configured Gemini provider credentials without displaying them.

Resource requirements: Two approved model IDs, valid Gemini credentials in the secret environment, FRIDAY-Server Inference endpoint, explicit owner ruling on INF-017 conflict.

Risk level: Medium.
Rollback plan: Restore the previous approved catalogue and routing behaviour from the verified prior commit if either model becomes misadvertised or a live request regresses.

Acceptance criteria:

AC-015-01 — Policy reconciliation. Given the conflicting INF-015/INF-017 source evidence, when the task is admitted for implementation, then the owner ruling must explicitly state whether both IDs are required. Measurable assertion: a recorded, dated decision names both exact IDs and states the accepted catalogue policy. Evidence: decision record attached to task evidence. Failure: implementation proceeds without resolving the conflict.

AC-015-02 — Catalogue acceptance. Given the approved policy says both IDs remain supported, when the adapter and capabilities are queried, then both IDs must be present and selectable. Measurable assertion: both exact IDs appear in the adapter's supported set and the appropriate live catalogue/capability output. Evidence: test result and live catalogue response. Failure: either ID is rejected or not advertised.

AC-015-03 — Real model execution. Given valid configured provider credentials, when a real completion is requested for each ID, then both requests must execute without SUPPORTED_MODELS rejection. Measurable assertion: two separately attributable live responses show the requested ID accepted and the actual served model accurately reported. Evidence: redacted request/response/traces. Failure: one model is rejected, silently changed, or unexercised.

AC-015-04 — Existing pin compatibility. Given the confirmed TASK-VOI-021 pin context, when the approved Voice/key-probe fixture is run, then it must remain compatible with the catalogue policy. Measurable assertion: the fixture completes without unsupported-model rejection. Evidence: approved voice/key-probe result. Failure: catalogue change breaks the confirmed caller.

Live proof route:

proof_route_id: LIVE-INF-015-01

proof_mode: live_model_catalogue_and_completion

target_server: FRIDAY-Server

target_service: Inference:8001 with Gemini adapter

target_environment: production, two bounded requests

entrypoint: POST /v1/chat/completions; catalogue/capability query for selection evidence

trigger: request first model ID, then second model ID using actual configured credentials

input_fixture: identical bounded prompt, changing only the requested model ID

expected_observable_result: both accepted, each actually exercised, truthful served-model/provider attribution

verification_method: compare supported set, live catalogue, actual completion responses, and provider traces

evidence_destination: task evidence note and two redacted live probe records

safety_constraints: no key disclosure, no model substitution concealed as success

cleanup_procedure: remove temporary response fixtures; preserve the owner policy decision and live evidence

Five-piece evidence probe result: The live probe must show both IDs actually run. The independent verdict must also confirm the legacy-model policy conflict was resolved.

4. TASK-INF-016 — Enforce the 2026-11-18 adaptive routing policy

Size: M — 6 focused hours
Task type: adaptive_routing_feature
Dependency status: BLOCKED_DEPENDENCY_CYCLE + BLOCKED_SOURCE

Original claim: Inference enforces the 2026-11-18 adaptive routing policy by selecting a quality model for complex prompts and a fast model for simple prompts in live traffic.

Problem statement: The routing policy must be applied to real requests, not merely documented or tested in isolation. Complex and simple work must be distinguished and routed to their respective approved tiers.

User impact: Complex requests may be under-served by a fast model, while simple requests may consume unnecessary latency or provider budget on a quality model.

Desired outcome: The 2026-11-18 policy is observable in live routing decisions, with truthful tier/model receipts and valid completions.

Canonical claim: When Inference receives a prompt classified by the approved 2026-11-18 policy as complex or simple, it must select the corresponding approved quality or fast tier and return a valid completion with an auditable decision, without silently routing both categories to one tier or misreporting the served model.

Scope in: Prompt classification, tier selection, candidate eligibility, route decision metadata, and the two live behavioural cases.

Scope out: Rewriting the owner policy, inventing new complexity categories, or adding unapproved quality/fast model IDs.

Dependencies:

TASK-INF-013 — owning lane INFERENCE; resource: auto request/budget path; required state: caller budget preserved through auto routing; exact prerequisite: adaptive policy must operate without hidden low-token caps; independence: separate request-budget behaviour, but supplied edge forms a cycle.

TASK-INF-015 — owning lane INFERENCE; resource: Gemini Flash-Lite catalogue; required state: model catalogue policy reconciled and both approved model options live-selectable; exact prerequisite: approved model candidates available to the fast tier; independence: separate provider catalogue output, but supplied edge forms a cycle.

TASK-INF-CANON-03 — owning lane INFERENCE; resource: complex-vs-simple routing verification contract; required state: accepted prompts and expected route/tier mappings; exact prerequisite: canonical classification fixture and expected model tiers; independence: independent policy contract.

Implementation approach: Trace classification from the request to the final provider dispatch. Preserve the dated owner decision. Add structured decision receipts containing the classification reason, selected tier, selected model, fallback reason if any, and actual provider. Do not invent thresholds or classify using an unapproved token-count boundary.

Affected files/services: Inference/app/api/v1_core_routes.py, Inference/app/inference_runtime/adaptive_router.py, and the Inference integration with FRIDAY/src/friday/llm/escalation.py.

Test fixtures: One canonical complex request and one canonical simple request from the 2026-11-18 decision. Exact prompts and approved model mapping must be retrieved from TASK-INF-CANON-03.

Resource requirements: FRIDAY-Server Inference endpoint, approved candidate models, safe provider credentials, canonical classification fixture.

Risk level: Medium.
Rollback plan: Revert the adaptive-selection change to the previously approved routing path; preserve the earlier explicit route receipt; redeploy only after approval.

Acceptance criteria:

AC-016-01 — Complex-to-quality. Given the canonical complex fixture, when it is submitted to live Inference, then the request must be classified complex and routed to the approved quality tier. Measurable assertion: observed classification and selected tier/model equal the canonical expected values. Evidence: live response and routing trace. Failure: simple/fast tier is selected or classification is absent.

AC-016-02 — Simple-to-fast. Given the canonical simple fixture, when it is submitted to live Inference, then it must select the approved fast tier. Measurable assertion: observed classification and selected tier/model equal the canonical expected values. Evidence: live response and routing trace. Failure: quality tier is selected without a policy reason or route attribution is missing.

AC-016-03 — Valid response and truthfulness. Given both live requests, when the provider returns, then the response must be valid and identify the actual provider/model and any fallback. Measurable assertion: selected and served model are consistent with the recorded fallback semantics. Evidence: response metadata and provider dispatch trace. Failure: route is misreported or a fallback is hidden.

AC-016-04 — Repeatability. Given the same canonical fixture and unchanged policy/configuration, when the probe is repeated under the same conditions, then classification and tier selection must remain consistent with the policy. Measurable assertion: every recorded decision satisfies the canonical mapping; any permitted exploration behaviour must be explicitly allowed by the policy. Evidence: repeated redacted routing traces. Failure: unexplained tier switching.

Live proof route:

proof_route_id: LIVE-INF-016-01

proof_mode: live_adaptive_routing

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, two bounded requests

entrypoint: POST /v1/chat/completions

trigger: submit the canonical complex fixture and the canonical simple fixture

input_fixture: dated owner-approved prompts and model/tier mappings from TASK-INF-CANON-03

expected_observable_result: distinct complex-to-quality and simple-to-fast route decisions; valid responses with truthful attribution

verification_method: compare source classification, route receipt, provider dispatch, and actual response

evidence_destination: task evidence note plus paired request/response/trace capture

safety_constraints: no unapproved model candidates, no invented thresholds, no provider kill or load injection

cleanup_procedure: retain redacted fixtures and remove temporary probe payloads

Five-piece evidence probe result: The live probe must demonstrate both policy directions. A unit test or code comment describing adaptive routing is not proof.

4. Remaining 20 tasks
5. TASK-WF-015-INFERENCE-001 — Verify the Inference workflow contract on real multi-step execution

Size: M — 5 focused hours
Task type: workflow_integration
Dependency status: BLOCKED_SOURCE — workflow contract records and exact fixture not retrieved

Original claim: Inference satisfies its workflow contract across real multi-step/tool-routed execution without schema mismatches, dropped parameters, or silent fallback errors.

Problem statement: A workflow can appear to work in isolated code paths while failing when real structured requests, tool parameters, and multi-step outputs pass through Inference.

User impact: FRIDAY workflows can receive malformed output, lose tool arguments, or continue after a silent fallback error.

Desired outcome: The real multi-step workflow contract is preserved through Inference, with each parameter and completion outcome traceable.

Canonical claim: When a caller submits a workflow request conforming to the approved WF-004/WF-005 schemas through Inference, the system must preserve required fields and tool parameters across all steps and return the contract-valid final result, without silent fallback, dropped parameters, or schema mismatch.

Scope in: Real workflow request handling, schema translation, tool-call parameters, step sequencing and final structured output.

Scope out: Redesigning the workflow engine or changing the WF-004/WF-005 contract.

Dependencies:

TASK-WF-004 — owning lane WORKFLOW; resource: canonical workflow schema; required state: accepted request/response schema; exact prerequisite: approved fields and required types available as executable fixture; independence: separate workflow-contract deliverable.

TASK-WF-005 — owning lane WORKFLOW; resource: tool-routing workflow contract; required state: accepted tool argument and step-passing contract; exact prerequisite: exact parameter-preservation expectations supplied; independence: separate shared tool contract.

TASK-INF-016 — owning lane INFERENCE; resource: adaptive routing; required state: approved classification and route behaviour; exact prerequisite: workflow traffic's model-tier policy known; independence: separate routing policy.

Implementation approach: Build a real WF-004/WF-005-compatible request fixture, trace the values at the Inference boundary, tool call and final response, and fix only the translation/mapping defects.

Affected files/services: Inference request/response schemas, Inference/app/api/v1_core_routes.py, workflow tool-call adapters and relevant FRIDAY workflow caller.

Test fixtures: Actual WF-004/WF-005-compatible workflow with multiple steps and at least one real tool-routed parameter transfer. Exact fixture is BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference endpoint, real workflow caller or approved test harness, real provider credentials, non-destructive tool fixture.

Risk level: Medium.
Rollback plan: Revert the narrow schema/parameter mapping changes and restore the previous accepted workflow contract.

Acceptance criteria:

AC-WF15-01 — Contract acceptance. Given the authoritative WF-004/WF-005 fixture, when it is submitted through live Inference, then the request must be accepted according to the published schema. Measurable assertion: all required fields and types match the source contract. Evidence: redacted request and schema validation output. Failure: a required field is dropped or rewritten.

AC-WF15-02 — Parameter preservation. Given the workflow contains tool arguments across multiple steps, when Inference routes the workflow, then each required parameter must arrive unchanged at its intended step. Measurable assertion: source argument values match the values captured at the tool boundary. Evidence: correlated step traces. Failure: any parameter is missing, renamed incorrectly, or silently defaulted.

AC-WF15-03 — Structured final result. Given all workflow steps execute, when the final result is returned, then it must satisfy the WF-004/WF-005 response contract. Measurable assertion: schema-valid output with the expected step completion markers. Evidence: redacted final result and schema check. Failure: malformed or incomplete result.

AC-WF15-04 — Honest error/fallback. Given a controlled non-destructive workflow failure path, when fallback occurs, then the response must disclose the failure/fallback state. Measurable assertion: no response claims successful completion when a required step failed. Evidence: failure trace and final response. Failure: silent fallback or false completion.

Live proof route:

proof_route_id: LIVE-WF-015-INF-01

proof_mode: live_multi_step_workflow

target_server: FRIDAY-Server

target_service: Inference :8001 through the canonical workflow request path

target_environment: production, non-destructive workflow fixture

entrypoint: real workflow/tool-routed request through Inference

trigger: execute the canonical WF-004/WF-005 multi-step request

input_fixture: source-approved workflow, schema, and tool arguments

expected_observable_result: preserved request fields and arguments, valid final output, transparent fallback/error state

verification_method: compare schema, step traces, tool boundary values, and final response

evidence_destination: task evidence note plus correlated redacted workflow trace

safety_constraints: read-only or non-destructive tool fixture; no fabricated tool result

cleanup_procedure: remove temporary workflow run artifacts after durable evidence is filed

6. TASK-INF-001 — Prove reliable core chat and completion execution

Size: M — 5 focused hours
Task type: core_api_reliability
Dependency status: BLOCKED_SOURCE — FRIDAY-Server runtime and provider credential readiness unverified

Original claim: Inference routes and serves core chat/completion requests reliably with accurate model/provider attribution and clean error handling.

Problem statement: The central Inference API must serve actual model completions and accurately report what served each request.

User impact: FRIDAY and downstream agents cannot rely on the gateway if a nominal response is empty, misattributed, or accompanied by leaked provider errors.

Desired outcome: Real core completion requests return valid content, accurate routing metadata, and controlled error responses.

Canonical claim: When a caller sends a valid core chat/completion request to the live Inference API with an approved model and valid credentials, Inference must return a non-empty valid completion with accurate provider/model attribution and a safe error envelope when the request cannot be served, without exposing secrets or raw provider failures.

Scope in: Core request handling, real generation, provider attribution, response schema and error sanitation.

Scope out: General fallback redesign, workflow-specific behaviour and adaptive policy changes.

Dependencies:

FRIDAY-Server Inference:8001 runtime — owning lane INFERENCE/PLATFORM; resource: live service and listener; required state: confirmed running process and correct deployed revision; exact prerequisite: direct target endpoint verification; independence: environment prerequisite.

Provider credentials — owning lane INFERENCE/SECRETS; resource: approved provider credentials in secret environment; required state: at least one permitted provider can serve a real request; exact prerequisite: credential presence and provider access confirmed without exposing values; independence: external configuration prerequisite.

Implementation approach: Verify the deployed route and request schema; execute real completion requests; compare reported provider/model against the actual provider dispatch; correct only the core contract or error path that fails.

Affected files/services: Inference/app/main.py, Inference/app/api/v1_core_routes.py, Inference/app/providers/gateway.py, provider adapters.

Test fixtures: One simple valid prompt, one bounded response prompt, and one safe negative request.

Resource requirements: Approved provider key from secret storage, FRIDAY-Server access, response/trace capture.

Risk level: Medium.
Rollback plan: Revert the narrow core API/gateway change; restore prior merged revision and prove real completion remains available.

Acceptance criteria:

AC-INF1-01 — Real completion. Given a valid approved request, when sent to live Inference, then the system must return actual model-generated content. Measurable assertion: non-empty response satisfying the fixture's content assertion and actual provider invocation. Evidence: redacted request/response and provider trace. Failure: cached, mocked, empty or synthetic response is presented as a live generation.

AC-INF1-02 — Attribution accuracy. Given a live completion, when provider selection completes, then returned routing metadata must match the provider/model actually used. Measurable assertion: response and dispatch trace agree. Evidence: response metadata and provider log/trace. Failure: selected or served model is misreported.

AC-INF1-03 — Safe error handling. Given a bounded invalid request or genuine provider-side error, when the request fails, then Inference must return its safe error envelope. Measurable assertion: error classification is present and no credential, raw provider secret, or stack trace leaks. Evidence: redacted response and error trace. Failure: raw provider exception or secret is exposed.

AC-INF1-04 — Existing endpoint regression. Given the approved core endpoint baseline, when its core request cases are repeated, then existing request/response schema remains compatible. Measurable assertion: all saved baseline assertions pass. Evidence: baseline comparison and CI. Failure: incompatible schema or broken existing caller.

Live proof route:

proof_route_id: LIVE-INF-001-01

proof_mode: live_core_completion

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, small bounded requests

entrypoint: POST /v1/chat/completions

trigger: valid real prompt, followed by a safe negative request

input_fixture: approved core chat fixture and safe invalid fixture

expected_observable_result: real generated content, true provider attribution, safe error on negative request

verification_method: compare response body, provider dispatch and redacted error trace

evidence_destination: task evidence note and request/response/trace artifacts

safety_constraints: provider keys remain in secret environment; no request containing personal or confidential data

cleanup_procedure: delete transient request payloads; retain redacted proof

7. TASK-INF-002 — Handle real provider errors, rate limits and fallback safely

Size: M — 5 focused hours
Task type: provider_failover_reliability
Dependency status: BLOCKED_SOURCE — canonical failure contract and safe test-provider route unverified

Original claim: Inference handles provider errors, rate limits, and failover cleanly without crashing the worker or leaking raw provider failures.

Problem statement: Provider errors and rate limits must not crash the Inference worker or expose raw provider failures to callers.

User impact: One provider outage or limit can cascade into failed FRIDAY requests or reveal internal credentials and exception details.

Desired outcome: Real provider failure cases either fail over to a valid alternative or return a safe, truthful error while the worker remains operational.

Canonical claim: When a live completion encounters a genuine provider error or approved rate-limit condition, Inference must either complete through an approved available fallback or return a sanitized error, while preserving worker availability and request attribution, without crashing or exposing raw provider failures.

Scope in: Provider error classification, rate-limit handling, failover selection, safe response, worker stability.

Scope out: New provider integrations and broad changes to canonical routing policy.

Dependencies:

TASK-INF-CANON-02 — owning lane INFERENCE; resource: canonical fallback/error contract; required state: approved error codes, fallback order and terminal failure behaviour; exact prerequisite: expected failover result available as fixture; independence: separate canonical contract.

TASK-REL-010 — owning lane RELIABILITY; resource: provider-failure containment; required state: accepted non-crash/recovery contract; exact prerequisite: failure isolation and recovery expectations verified; independence: separate reliability deliverable.

Implementation approach: Use a provider-approved dedicated test credential or controlled provider test environment to obtain a genuine error/rate-limit response. Never exhaust shared production quota or kill a production provider to force a failure.

Affected files/services: Provider gateway, provider health/quarantine code, fallback adapter selection, Inference error middleware.

Test fixtures: One genuine provider error, one genuine rate-limit result from a separately approved test account/environment, one fallback-eligible request and one no-fallback terminal case.

Resource requirements: Two permitted test provider paths or one primary and one approved fallback, safe test credentials, FRIDAY-Server endpoint.

Risk level: High if rate-limit injection is not isolated; medium under approved test-provider isolation.
Rollback plan: Revert the narrow error/failover logic; restore previous accepted error semantics; do not roll back provider credentials or manually clear shared quota state without approval.

Acceptance criteria:

AC-INF2-01 — Genuine provider error. Given the approved test provider returns a real error, when Inference processes the request, then the worker must remain alive and return either the defined fallback outcome or sanitized error. Measurable assertion: actual upstream error is correlated to a safe result; worker process remains available for a subsequent real completion. Evidence: upstream trace, client response, subsequent completion. Failure: worker crashes or raw error leaks.

AC-INF2-02 — Genuine rate limit. Given a dedicated permitted provider test account returns a real rate-limit response, when Inference handles it, then it must apply the canonical rate-limit/fallback contract. Measurable assertion: observed provider rate-limit code is recorded and resulting fallback/error matches TASK-INF-CANON-02. Evidence: redacted upstream and gateway traces. Failure: limit is hidden, ignored or causes unbounded retry.

AC-INF2-03 — Fallback truthfulness. Given an approved fallback provider is available, when the primary fails, then the returned completion and routing receipt must identify the actual fallback provider/model. Measurable assertion: response attribution matches the dispatch trace. Evidence: response and route events. Failure: false primary attribution or fabricated fallback success.

AC-INF2-04 — Safe terminal failure. Given all approved providers are unavailable, when the request exhausts permitted options, then Inference must return the canonical sanitized failure. Measurable assertion: defined error envelope, no raw exception/credential disclosure, no false success. Evidence: negative-path response and logs. Failure: raw error, empty success, worker crash.

Live proof route:

proof_route_id: LIVE-INF-002-01

proof_mode: live_provider_error_and_failover

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production with dedicated provider test account or approved isolated provider environment

entrypoint: POST /v1/chat/completions

trigger: real error and rate-limit responses from the permitted test provider path

input_fixture: approved bounded completion requests with correlation IDs

expected_observable_result: actual failover or truthful safe error; worker handles subsequent request

verification_method: correlate upstream response, gateway handling, fallback dispatch and client response

evidence_destination: task evidence note with redacted upstream/gateway traces

safety_constraints: never drain shared production quota, kill a provider, or inject failure into other users' requests

cleanup_procedure: stop test traffic, restore provider test settings, preserve response evidence

8. TASK-WF-007 — Verify the WF-007 workflow end-to-end through Inference

Size: M — 5 focused hours
Task type: workflow_integration
Dependency status: BLOCKED_SOURCE — canonical WF-007 fixture and shared contract not retrieved

Original claim: Inference supports the WF-007 workflow end-to-end with real inputs and verifiable outputs rather than stubbed or unexercised paths.

Problem statement: WF-007 may have an implemented-looking path without proof that a real request traverses Inference and produces its required output.

User impact: Downstream workflow callers may treat an unexecuted or stubbed path as a completed workflow.

Desired outcome: WF-007 executes with real inputs and a verifiable result through live Inference.

Canonical claim: When the approved WF-007 request is submitted through live Inference, the system must execute the specified workflow path and return its contract-valid output with traceable step completion, without relying on stubs or silently skipping required steps.

Scope in: WF-007-specific route, input mapping, execution, output schema and completion trace.

Scope out: General WF-015 contract work and unrelated workflow-engine redesign.

Dependencies:

TASK-INF-001 — owning lane INFERENCE; resource: core completion route; required state: real core Inference completion works; exact prerequisite: approved live core request path; independence: separate core gateway deliverable.

Shared fleet/workflow contracts — owning lanes FLEET and WORKFLOW (exact owner record required); resource: shared workflow request and result schema; required state: approved WF-007 contract; exact prerequisite: expected inputs, step sequence and final output supplied; independence: shared contract distinct from Inference execution.

Implementation approach: Restore the authoritative WF-007 fixture, route it through the live service, record each workflow stage and validate its real output.

Affected files/services: Inference workflow adapters, request/response routes, workflow integration boundary and the WF-007 caller.

Test fixtures: Exact WF-007 real input and expected structured result; presently BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference endpoint, workflow contract artifact, provider credentials, non-destructive test path.

Risk level: Medium.
Rollback plan: Revert only WF-007 adapter/route changes and restore previous routing while retaining the failed-run evidence.

Acceptance criteria:

AC-WF7-01 — Real input admission. Given the authoritative WF-007 fixture, when submitted through Inference, then the actual input must reach the intended workflow path. Measurable assertion: request ID and required fields appear at the workflow boundary. Evidence: request and ingress trace. Failure: test never reaches the target path or uses a mock response.

AC-WF7-02 — Required execution. Given the workflow starts, when its required steps run, then each required step must have an observable outcome. Measurable assertion: step completion markers equal the workflow contract's expected sequence. Evidence: correlated step traces. Failure: silent skip or incomplete sequence.

AC-WF7-03 — Valid output. Given the steps complete, when Inference returns WF-007, then the result must satisfy the approved output contract. Measurable assertion: all required output fields and values match the fixture assertions. Evidence: redacted response plus validation output. Failure: missing or invalid result.

AC-WF7-04 — No false completion. Given a required step fails, when the result is returned, then the workflow must not claim full completion. Measurable assertion: failure state is disclosed and correlated to the failed step. Evidence: failure trace and response. Failure: false success.

Live proof route:

proof_route_id: LIVE-WF-007-INF-01

proof_mode: live_workflow_execution

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, non-destructive workflow case

entrypoint: approved WF-007 workflow route through Inference

trigger: submit the real WF-007 input

input_fixture: authoritative workflow fixture

expected_observable_result: required workflow steps execute and return valid result

verification_method: correlated ingress, step, provider and final output trace

evidence_destination: WF-007 evidence note and run capture

safety_constraints: no destructive or external side effect without explicit approval

cleanup_procedure: remove temporary run artifacts; retain redacted trace

9. TASK-INF-003-W5 — Verify Wave 5 routing and completion under approved live load

Size: M — 5 focused hours
Task type: performance_reliability
Dependency status: BLOCKED_SOURCE — Wave 5 definition, load profile and SLO not retrieved

Original claim: Inference meets its Wave 5 routing and execution standard under live load with observable latency and completion behaviour.

Problem statement: Wave 5 needs evidence of actual routing and completion under load, not a benchmark claim or a health check.

User impact: FRIDAY callers may experience unobserved latency spikes or incomplete generations as concurrent traffic increases.

Desired outcome: An approved bounded live load case produces valid completions and measurable latency/usage telemetry.

Canonical claim: When Inference receives the owner-approved Wave 5 live request profile, it must route and complete requests with observable latency and completion results meeting the approved Wave 5 requirements, without unreported truncation, misleading telemetry, or service instability.

Scope in: Wave 5 fixture, live routing, bounded concurrency/load, completion results and latency telemetry.

Scope out: Setting new latency thresholds or conducting an unapproved stress test.

Dependencies:

TASK-INF-016 — owning lane INFERENCE; resource: adaptive routing policy; required state: approved model-tier routing; exact prerequisite: Wave 5 request classes can be checked against policy; independence: separate routing deliverable.

TASK-INF-CANON-01 — owning lane INFERENCE; resource: canonical routing/execution requirements; required state: approved Wave 5 assertions and performance measurement definitions; exact prerequisite: required measures and pass criteria attached; independence: canonical acceptance contract.

Implementation approach: Obtain the authoritative Wave 5 load shape and SLO first. Run only the approved request/concurrency profile, collect latency and completion telemetry, and avoid extrapolating beyond the measured window.

Affected files/services: Inference gateway, routing telemetry, request lifecycle instrumentation and approved Wave 5 probe tooling.

Test fixtures: Wave 5 prompt set and approved bounded concurrency/load profile; exact request count and thresholds are BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference endpoint, measured provider credentials, approved test window, telemetry capture.

Risk level: High if load parameters are not approved; medium for a bounded agreed profile.
Rollback plan: Stop the test immediately at the approved abort condition; revert only instrumentation/routing changes introduced by the task.

Acceptance criteria:

AC-INF3W5-01 — Profile authority. Given the Wave 5 profile, when the task is admitted, then the exact input set, concurrency and pass thresholds must be attached from an approved source. Measurable assertion: every profile parameter has an authoritative reference. Evidence: approved profile document. Failure: any threshold or load value is invented.

AC-INF3W5-02 — Live execution. Given the approved profile, when requests run against live Inference, then actual generations and route decisions must be captured. Measurable assertion: each submitted request has a terminal result and route attribution. Evidence: per-request traces and responses. Failure: mock, synthetic or unexercised path is used as integration proof.

AC-INF3W5-03 — Latency telemetry. Given the live run, when timing is collected, then the agreed latency measures must be reported in their defined units and window. Measurable assertion: reported p50/p95/TTFT or other approved metrics are derived from raw timestamps. Evidence: raw timing data and calculation report. Failure: unsupported aggregate or missing sample basis.

AC-INF3W5-04 — SLO verdict. Given the approved Wave 5 SLO, when the measured results are compared, then pass/fail must follow that SLO. Measurable assertion: every agreed limit is compared against the measured result. Evidence: SLO comparison table and traces. Failure: a threshold is invented or a breach is omitted.

Live proof route:

proof_route_id: LIVE-INF-003-W5-01

proof_mode: live_bounded_load_and_completion

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, owner-approved load window only

entrypoint: live completion endpoint

trigger: run the exact approved Wave 5 load profile

input_fixture: source-controlled Wave 5 requests, profile and expected model-tier rules

expected_observable_result: valid completions, route evidence and measured telemetry against approved limits

verification_method: correlate each request's outcome, timing, route and provider metadata

evidence_destination: task evidence note, raw timings and redacted per-request trace set

safety_constraints: no unbounded traffic; stop on approved abort condition; no quota exhaustion

cleanup_procedure: halt generator, clear only temporary test state, preserve raw measures

10. TASK-INF-005 — Enforce token, budget and context bounds

Size: M — 5 focused hours
Task type: budget_context_reliability
Dependency status: BLOCKED_SOURCE + dependent on INF-013 cycle resolution

Original claim: Inference enforces token/budget/context bounds accurately so long or heavy prompts neither silently truncate nor blow out latency/memory.

Problem statement: Request budgets, model context windows and output reservation must be respected together. Silent truncation or unbounded work can make the gateway unreliable.

User impact: Users can lose important content or experience unpredictable memory/latency behaviour for large prompts.

Desired outcome: Request limits, context-fit decisions, truncation disclosure and resource behaviour match approved budgets.

Canonical claim: When a caller submits a prompt within or beyond the approved context and output budget, Inference must either execute within the correct limits or return an explicit truthful refusal/degradation, without silently truncating below the requested budget or exceeding approved latency/memory constraints.

Scope in: Token estimation and limits, context-window selection, output reservation, truncation semantics and resource measurement.

Scope out: Rewriting every provider's tokenization implementation or introducing new SLO thresholds.

Dependencies:

TASK-INF-013 — owning lane INFERENCE; resource: explicit budget path for auto; required state: correct caller budget propagation; exact prerequisite: the auto path must not silently clamp the requested completion budget; independence: narrower auto-path fix, but linked prerequisite.

TASK-INF-CANON-01 — owning lane INFERENCE; resource: canonical token/budget/context contract; required state: approved input, reserved output and context-window rules; exact prerequisite: exact boundary semantics and approved performance/memory limits supplied; independence: canonical acceptance contract.

Implementation approach: Trace prompt estimation, model context capacity, output reservation and returned usage. Add boundary cases from the approved fixtures; handle overflow explicitly.

Affected files/services: Inference/app/providers/gemini.py, Inference/app/providers/gateway.py, request schemas and context-window selection.

Test fixtures: One normal prompt, one near-context-bound prompt and one over-bound prompt with owner-approved budget and expected outcome.

Resource requirements: FRIDAY-Server endpoint, safe bounded prompt fixture, model context metadata, memory/latency telemetry.

Risk level: Medium to high for large-context production requests.
Rollback plan: Revert token/context changes; restore previous approved budget logic; do not increase service limits as an improvised workaround.

Acceptance criteria:

AC-INF5-01 — Budget preservation. Given an explicit approved completion budget, when the request reaches a provider, then the effective budget must match the caller's value subject only to the documented contract. Measurable assertion: captured provider request matches the approved transformation rule. Evidence: request and dispatch trace. Failure: hidden or unexplained cap.

AC-INF5-02 — Context-fit decision. Given prompt size and the declared model context capacity, when Inference selects a model, then the selected model must satisfy the approved context-fit rule or return the documented overflow result. Measurable assertion: estimated prompt plus reserved output is compared with the approved window rule. Evidence: context selection receipt. Failure: an undersized model is silently selected.

AC-INF5-03 — Truncation truthfulness. Given a provider stops because of its token limit, when Inference returns the result, then the response must disclose the applicable truncation state. Measurable assertion: finish reason and usage agree with the actual provider result. Evidence: response, usage and provider trace. Failure: truncated content is represented as complete.

AC-INF5-04 — Resource envelope. Given the approved heavy fixture, when the live generation executes, then measured latency and memory must meet the owner-approved limits. Measurable assertion: observed values compared with sourced limits, not invented values. Evidence: host/resource telemetry and response timestamps. Failure: limit is absent, exceeded or not measured.

Live proof route:

proof_route_id: LIVE-INF-005-01

proof_mode: live_budget_context_boundary

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded requests

entrypoint: POST /v1/chat/completions

trigger: run normal, near-limit and over-limit fixtures

input_fixture: approved prompt-size, output budget and model-window cases

expected_observable_result: preserved budget, valid context-fit selection or explicit overflow, truthful truncation and resource telemetry

verification_method: compare provider dispatch, context receipt, usage, finish reason and telemetry

evidence_destination: task evidence note plus redacted boundary probe captures

safety_constraints: no unbounded prompts, no invented window or latency thresholds

cleanup_procedure: remove temporary prompts and restore any controlled resource profile

11. TASK-IG-INF-03 — Integrate IG-INF-03 into live Inference

Size: M — 4 focused hours
Task type: capability_integration
Dependency status: BLOCKED_SOURCE — exact IG-INF-03 capability contract and fixture missing

Original claim: Inference incorporates the IG-INF-03 capability/pattern cleanly into live routing/generation without regressing existing endpoints.

Problem statement: The brief names a capability but does not include its complete request, response, or behavioural contract. That contract must be restored from the authoritative source rather than reconstructed by guesswork.

User impact: A capability may exist in code but be unreachable, misrouted, or incompatible with existing endpoints.

Desired outcome: The authoritative IG-INF-03 behaviour is integrated into live generation and existing endpoints remain compatible.

Canonical claim: When the approved IG-INF-03 request is submitted to live Inference, the system must execute the canonical capability path and produce its specified observable output while preserving existing endpoint contracts, without fallback that conceals a failure.

Scope in: Only the IG-INF-03 path and its effect on existing Inference endpoints.

Scope out: IG-INF-04/05/06 or broader capability redesign.

Dependencies:

TASK-INF-001 — owning lane INFERENCE; resource: core chat/completion service; required state: verified real completion path; exact prerequisite: live route is usable for the capability request; independence: separate core service deliverable.

TASK-INF-016 — owning lane INFERENCE; resource: adaptive routing policy; required state: approved tier/model policy live; exact prerequisite: correct route for IG-INF-03 traffic known; independence: separate routing-policy deliverable.

Implementation approach: Restore the IG-INF-03 canonical specification and real request fixture; trace it through live Inference; implement only the missing adapter/routing/wiring.

Affected files/services: Exact module/path BLOCKED_SOURCE; likely Inference API, provider or capability adapter after the canonical artifact is retrieved.

Test fixtures: Authoritative IG-INF-03 prompt/schema/input and expected output — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server service, real provider path, canonical capability artifact.

Risk level: Medium.
Rollback plan: Revert the IG-INF-03-specific integration while preserving the core Inference route.

Acceptance criteria:

AC-IG03-01 — Source contract completeness. Given the authoritative IG-INF-03 record, when implementation begins, then its trigger, input schema, expected output and forbidden behaviour must be captured in the fixture. Measurable assertion: no required contract field remains blank. Evidence: source-linked fixture. Failure: behaviour is guessed or invented.

AC-IG03-02 — Live capability execution. Given the exact fixture, when submitted to FRIDAY-Server Inference, then the approved capability path must execute and return its expected output. Measurable assertion: actual route and output satisfy all fixture assertions. Evidence: redacted response and route trace. Failure: capability is stubbed or not reached.

AC-IG03-03 — Endpoint compatibility. Given the existing approved core endpoint fixtures, when run after the integration, then their response contracts must remain unchanged. Measurable assertion: all saved endpoint baseline assertions pass. Evidence: baseline comparison and CI. Failure: unrelated endpoint regression.

AC-IG03-04 — Truthful fallback. Given the capability's controlled failure case, when execution falls back or fails, then that state must be explicit. Measurable assertion: response/trace identifies the actual path and outcome. Evidence: failure trace. Failure: false capability success.

Live proof route:

proof_route_id: LIVE-IG-INF-03-01

proof_mode: live_capability_generation

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded request

entrypoint: canonical IG-INF-03 request path through Inference

trigger: submit real IG-INF-03 fixture

input_fixture: source-approved IG-INF-03 fixture — presently blocked

expected_observable_result: canonical IG-INF-03 output and no regression to core endpoints

verification_method: compare source contract, live response, dispatch trace and baseline

evidence_destination: task evidence note and redacted capability trace

safety_constraints: no invented capability semantics or destructive action

cleanup_procedure: remove temporary fixture data; preserve proof

12. TASK-IG-INF-04 — Integrate IG-INF-04 with truthful output semantics

Size: M — 4 focused hours
Task type: capability_integration
Dependency status: BLOCKED_SOURCE — exact IG-INF-04 contract and fixture missing

Original claim: Inference incorporates the IG-INF-04 capability/pattern cleanly into live routing/generation and preserves truthful output semantics.

Problem statement: The capability must be reachable in live routing and must not overstate what it has actually generated, measured, or executed.

User impact: Callers may mistake a partial, inferred, or fallback result for an actual completed capability operation.

Desired outcome: IG-INF-04 operates on the real route and labels its result truthfully.

Canonical claim: When a caller submits the approved IG-INF-04 input through live Inference, the system must execute the specified capability and return its canonical result with truthful evidence/status semantics, without claiming an output or action that was not produced.

Scope in: IG-INF-04 adapter, route, generation and output-status semantics.

Scope out: Other IG-INF capabilities and unrelated provider catalogue changes.

Dependencies:

TASK-INF-001 — owning lane INFERENCE; resource: core completion route; required state: verified live completions; exact prerequisite: live core path available; independence: separate core service.

TASK-INF-016 — owning lane INFERENCE; resource: adaptive routing; required state: approved model-tier policy; exact prerequisite: IG-INF-04 request category mapped to the right tier; independence: separate policy.

Implementation approach: Retrieve the exact IG-INF-04 contract, use its source fixture, and trace actual route/output provenance. Keep generated claims distinct from verified external facts or completed actions.

Affected files/services: Exact IG-INF-04 implementation path BLOCKED_SOURCE; Inference response schema and relevant capability/provider adapter.

Test fixtures: Exact IG-INF-04 real prompt and output semantics from its canonical record — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference, approved provider credentials, canonical output schema.

Risk level: Medium.
Rollback plan: Revert only the IG-INF-04 integration and preserve the prior core response path.

Acceptance criteria:

AC-IG04-01 — Contract extraction. Given the original IG-INF-04 specification, when implementation begins, then expected output, provenance and permitted claim types must be explicit. Measurable assertion: all required semantic fields are captured in a source-linked fixture. Evidence: contract fixture. Failure: missing or invented semantics.

AC-IG04-02 — Live capability path. Given the canonical fixture, when it is submitted to FRIDAY-Server Inference, then the expected IG-INF-04 route and output must be observable. Measurable assertion: live trace and response satisfy the approved assertions. Evidence: redacted request/response/route trace. Failure: stub or unrelated fallback is treated as capability success.

AC-IG04-03 — Truthful output. Given the generated result, when its status/provenance is returned, then it must distinguish generated, inferred, unavailable and independently verified content according to the source contract. Measurable assertion: every status field matches the evidence actually present. Evidence: response provenance and source comparison. Failure: unsupported certainty or false completed-action claim.

AC-IG04-04 — Regression protection. Given existing core completion fixtures, when run after integration, then they must continue to satisfy their accepted contracts. Measurable assertion: all baseline assertions pass. Evidence: CI and live baseline sample. Failure: core regression.

Live proof route:

proof_route_id: LIVE-IG-INF-04-01

proof_mode: live_capability_and_truthfulness

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, one bounded real request

entrypoint: canonical IG-INF-04 request path through Inference

trigger: real IG-INF-04 request

input_fixture: exact approved source fixture

expected_observable_result: capability output with accurate provenance/status

verification_method: compare response claims against actual generated content and trace

evidence_destination: task evidence note and redacted trace

safety_constraints: no unsupported claims, no external actions without approval

cleanup_procedure: preserve evidence, remove temporary inputs

13. TASK-IG-INF-05 — Integrate IG-INF-05 in live operation

Size: M — 4 focused hours
Task type: capability_integration
Dependency status: BLOCKED_SOURCE — exact IG-INF-05 contract and fixture missing

Original claim: Inference incorporates the IG-INF-05 capability/pattern cleanly in live operation with verified runtime behaviour.

Problem statement: The brief names IG-INF-05 without supplying its detailed request, response, or behavioural contract. That contract must be restored before design can become implementation.

User impact: Callers may rely on a capability that is not exercised or whose runtime behaviour differs from its intended use.

Desired outcome: The authoritative IG-INF-05 path is exercised with real runtime evidence.

Canonical claim: When a caller submits the approved IG-INF-05 input through live Inference, the system must execute the specified capability and return its canonical result, without substituting an unrelated response or presenting unexecuted behaviour as completed.

Scope in: IG-INF-05 adapter/route, live execution and runtime output.

Scope out: Other IG-INF capabilities and unrelated model-routing changes.

Dependencies:

TASK-INF-001 — owning lane INFERENCE; resource: core completion endpoint; required state: verified live core completion; exact prerequisite: IG-INF-05 fixture can traverse the core path; independence: distinct core service deliverable.

TASK-INF-016 — owning lane INFERENCE; resource: adaptive routing policy; required state: approved model-tier routing; exact prerequisite: IG-INF-05 request class and expected route known; independence: separate policy task.

Implementation approach: Retrieve the original IG-INF-05 specification and fixture, implement only the specified path, and exercise it on the live route.

Affected files/services: Exact IG-INF-05 implementation path BLOCKED_SOURCE; Inference API/router/adapter.

Test fixtures: Authoritative IG-INF-05 input and expected response — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference, permitted real provider, source fixture.

Risk level: Medium.
Rollback plan: Revert IG-INF-05-specific changes without rolling back accepted core service behaviour.

Acceptance criteria:

AC-IG05-01 — Contract completeness. Given the original IG-INF-05 record, when scoped, then the exact trigger, input, expected output and forbidden behaviour must be attached. Measurable assertion: source-linked fixture contains all required fields. Evidence: contract/fixture. Failure: guessed or incomplete capability.

AC-IG05-02 — Live execution. Given the approved fixture, when submitted to live Inference, then the specified IG-INF-05 path must run and return its expected output. Measurable assertion: live trace identifies the specified route and response. Evidence: request/response/trace. Failure: source-only or mock proof.

AC-IG05-03 — Behavioural verification. Given the capability output, when its runtime behaviour is checked, then the result must match the approved runtime assertions. Measurable assertion: all fixture assertions pass on the actual response. Evidence: redacted response and assertion check. Failure: output differs from contract.

AC-IG05-04 — Regression safety. Given existing core endpoint fixtures, when run after integration, then they must continue to satisfy their contracts. Measurable assertion: all baseline assertions pass. Evidence: CI and live baseline sample. Failure: core regression.

Live proof route:

proof_route_id: LIVE-IG-INF-05-01

proof_mode: live_capability_generation

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded request

entrypoint: canonical IG-INF-05 request path through Inference

trigger: real IG-INF-05 request

input_fixture: exact approved source fixture

expected_observable_result: canonical IG-INF-05 output with route evidence

verification_method: compare source contract, response, dispatch trace and baseline

evidence_destination: task evidence note and redacted trace

safety_constraints: no invented capability semantics or destructive action

cleanup_procedure: remove temporary fixture data; preserve proof

14. TASK-IG-INF-06 — Integrate IG-INF-06 without degrading reliability

Size: M — 4 focused hours
Task type: capability_integration
Dependency status: BLOCKED_SOURCE — exact IG-INF-06 contract and fixture missing

Original claim: Inference incorporates the IG-INF-06 capability/pattern cleanly in live operation without degrading response reliability.

Problem statement: The brief identifies IG-INF-06 without its authoritative behavioural contract. Integrating it must not make live responses slower, less reliable or less truthful.

User impact: A new capability could introduce latency, failures or misattributed outputs into existing Inference traffic.

Desired outcome: IG-INF-06 runs on the real route and preserves response reliability.

Canonical claim: When the approved IG-INF-06 input is submitted through live Inference, the system must execute the specified capability and return its canonical result while preserving approved response reliability, without introducing unmeasured latency, instability, or false completion.

Scope in: IG-INF-06 adapter/route, live generation and reliability evidence.

Scope out: Other IG-INF capabilities and broad performance redesign.

Dependencies:

TASK-INF-001 — owning lane INFERENCE; resource: core completion endpoint; required state: verified live core completion; exact prerequisite: IG-INF-06 fixture can traverse the core path; independence: distinct core service deliverable.

TASK-INF-016 — owning lane INFERENCE; resource: adaptive routing policy; required state: approved model-tier routing; exact prerequisite: IG-INF-06 request class and expected route known; independence: separate policy task.

Implementation approach: Restore the IG-INF-06 specification, implement only the specified capability, and measure live response behaviour against the existing reliability baseline.

Affected files/services: Exact IG-INF-06 implementation path BLOCKED_SOURCE; Inference API/router/adapter.

Test fixtures: Authoritative IG-INF-06 input, route and expected response — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference, permitted real provider, source fixture.

Risk level: Medium.
Rollback plan: Revert IG-INF-06-specific changes without rolling back accepted core service behaviour.

Acceptance criteria:

AC-IG06-01 — Contract completeness. Given the original IG-INF-06 record, when scoped, then the exact trigger, input, expected output and reliability expectations must be attached. Measurable assertion: source-linked fixture contains all required fields. Evidence: contract/fixture. Failure: guessed or incomplete capability.

AC-IG06-02 — Live execution. Given the approved fixture, when submitted to live Inference, then the specified IG-INF-06 path must run and return its expected output. Measurable assertion: live trace identifies the specified route and response. Evidence: request/response/trace. Failure: source-only or mock proof.

AC-IG06-03 — Reliability preservation. Given the existing reliability baseline, when the capability is exercised, then response success, attribution and timing must remain within the approved baseline. Measurable assertion: observed measures are compared with the saved baseline. Evidence: baseline comparison and traces. Failure: unexplained degradation.

AC-IG06-04 — Honest failure. Given a controlled IG-INF-06 failure, when it occurs, then the response must disclose the failure state. Measurable assertion: no false success is reported. Evidence: failure trace and response. Failure: silent fallback presented as capability success.

Live proof route:

proof_route_id: LIVE-IG-INF-06-01

proof_mode: live_capability_and_reliability

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded request

entrypoint: canonical IG-INF-06 request path through Inference

trigger: real IG-INF-06 request

input_fixture: exact approved source fixture

expected_observable_result: canonical IG-INF-06 output with reliability evidence

verification_method: compare source contract, response, dispatch trace and baseline

evidence_destination: task evidence note and redacted trace

safety_constraints: no invented capability semantics, no unapproved load

cleanup_procedure: remove temporary fixture data; preserve proof

15. TASK-INF-009 — Apply the INF-009 routing/execution rule deterministically

Size: M — 4 focused hours
Task type: routing_execution_rule
Dependency status: BLOCKED_SOURCE — exact INF-009 rule and fixture missing

Original claim: Inference applies its INF-009 routing/execution rule deterministically on real traffic rather than falling back silently.

Problem statement: The brief names INF-009 without supplying its rule, trigger, or expected route. A silent fallback would hide a routing defect.

User impact: Traffic matching INF-009 may be routed by a default path while appearing to satisfy the rule.

Desired outcome: The authoritative INF-009 rule is applied deterministically and its route is observable.

Canonical claim: When a live request matches the approved INF-009 rule, Inference must apply that rule's specified routing/execution behaviour and return the expected result with an auditable route decision, without silently falling back to a default path.

Scope in: INF-009 rule, trigger, route decision and output.

Scope out: General adaptive-policy redesign and other INF-00x rules.

Dependencies:

TASK-INF-016 — owning lane INFERENCE; resource: adaptive routing policy; required state: approved model-tier routing; exact prerequisite: INF-009 request class and expected route known; independence: separate policy task.

Implementation approach: Restore the original INF-009 rule and fixture, implement only that rule, and trace its route decision on live traffic.

Affected files/services: Exact INF-009 implementation path BLOCKED_SOURCE; Inference router/adapter.

Test fixtures: Authoritative INF-009 request and expected route — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference, permitted real provider, source fixture.

Risk level: Medium.
Rollback plan: Revert INF-009-specific changes without rolling back accepted routing behaviour.

Acceptance criteria:

AC-INF9-01 — Rule completeness. Given the original INF-009 record, when scoped, then the exact trigger, route and expected result must be attached. Measurable assertion: source-linked fixture contains all required fields. Evidence: contract/fixture. Failure: guessed or incomplete rule.

AC-INF9-02 — Deterministic live routing. Given the approved fixture, when submitted to live Inference, then the specified INF-009 route must be selected. Measurable assertion: observed route decision equals the canonical expected route. Evidence: live trace and response. Failure: silent fallback or unexplained route.

AC-INF9-03 — Expected output. Given the routed request completes, when the result is returned, then it must satisfy the approved INF-009 assertions. Measurable assertion: all fixture assertions pass on the actual response. Evidence: redacted response and assertion check. Failure: output differs from contract.

AC-INF9-04 — Repeatability. Given the same fixture and unchanged configuration, when the probe is repeated, then the route decision must remain consistent with the rule. Measurable assertion: every recorded decision satisfies the canonical mapping. Evidence: repeated redacted traces. Failure: unexplained variation.

Live proof route:

proof_route_id: LIVE-INF-009-01

proof_mode: live_rule_routing

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded request

entrypoint: POST /v1/chat/completions

trigger: real request matching INF-009

input_fixture: exact approved source fixture

expected_observable_result: deterministic INF-009 route and expected output

verification_method: compare canonical rule, live route decision and response

evidence_destination: task evidence note and redacted trace

safety_constraints: no invented rule semantics

cleanup_procedure: remove temporary fixture data; preserve proof

16. TASK-INF-008 — Prove the INF-008 reliability/routing requirement live

Size: M — 4 focused hours
Task type: reliability_routing
Dependency status: BLOCKED_SOURCE — exact INF-008 requirement and fixture missing

Original claim: Inference satisfies its INF-008 reliability/routing requirement with real runtime evidence.

Problem statement: The brief names INF-008 without its authoritative requirement or fixture. Reliability must be shown on real requests, not asserted from code.

User impact: Callers may rely on a reliability claim that has never been exercised against live traffic.

Desired outcome: The authoritative INF-008 requirement is demonstrated with real runtime evidence.

Canonical claim: When the approved INF-008 request is submitted to live Inference, the system must satisfy its specified reliability/routing requirement and return the expected result with observable route evidence, without relying on a health check or unexercised code path.

Scope in: INF-008 requirement, route, reliability evidence and output.

Scope out: Other INF-00x requirements and general performance redesign.

Dependencies:

TASK-INF-001 — owning lane INFERENCE; resource: core completion endpoint; required state: verified live core completion; exact prerequisite: INF-008 fixture can traverse the core path; independence: distinct core service deliverable.

TASK-INF-016 — owning lane INFERENCE; resource: adaptive routing policy; required state: approved model-tier routing; exact prerequisite: INF-008 request class and expected route known; independence: separate policy task.

Implementation approach: Restore the original INF-008 requirement and fixture, implement only that requirement, and capture real runtime evidence.

Affected files/services: Exact INF-008 implementation path BLOCKED_SOURCE; Inference API/router/adapter.

Test fixtures: Authoritative INF-008 input, route and expected response — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference, permitted real provider, source fixture.

Risk level: Medium.
Rollback plan: Revert INF-008-specific changes without rolling back accepted core service behaviour.

Acceptance criteria:

AC-INF8-01 — Requirement completeness. Given the original INF-008 record, when scoped, then the exact requirement, trigger and expected result must be attached. Measurable assertion: source-linked fixture contains all required fields. Evidence: contract/fixture. Failure: guessed or incomplete requirement.

AC-INF8-02 — Live execution. Given the approved fixture, when submitted to live Inference, then the specified INF-008 path must run and return its expected output. Measurable assertion: live trace identifies the specified route and response. Evidence: request/response/trace. Failure: source-only or mock proof.

AC-INF8-03 — Reliability evidence. Given the live run, when reliability is checked, then the result must satisfy the approved INF-008 reliability assertions. Measurable assertion: all fixture assertions pass on the actual response. Evidence: redacted response and assertion check. Failure: output differs from contract.

AC-INF8-04 — Regression safety. Given existing core endpoint fixtures, when run after integration, then they must continue to satisfy their contracts. Measurable assertion: all baseline assertions pass. Evidence: CI and live baseline sample. Failure: core regression.

Live proof route:

proof_route_id: LIVE-INF-008-01

proof_mode: live_reliability_routing

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded request

entrypoint: POST /v1/chat/completions

trigger: real request exercising INF-008

input_fixture: exact approved source fixture

expected_observable_result: INF-008 requirement satisfied with route evidence

verification_method: compare source requirement, live response, dispatch trace and baseline

evidence_destination: task evidence note and redacted trace

safety_constraints: no invented requirement semantics

cleanup_procedure: remove temporary fixture data; preserve proof

17. TASK-INF-006 — Prove the INF-006 routing/execution requirement live

Size: M — 4 focused hours
Task type: routing_execution
Dependency status: BLOCKED_SOURCE — exact INF-006 requirement and fixture missing

Original claim: Inference satisfies its INF-006 routing/execution requirement under live traffic without unhandled errors.

Problem statement: The brief names INF-006 without its authoritative requirement or fixture. Live traffic must exercise the requirement without unhandled errors.

User impact: Callers may encounter unhandled errors on INF-006 traffic while the requirement is treated as satisfied.

Desired outcome: The authoritative INF-006 requirement is demonstrated on real traffic with clean error handling.

Canonical claim: When a live request exercises the approved INF-006 requirement through Inference, the system must apply its specified routing/execution behaviour and return the expected result, without unhandled errors or silent fallback.

Scope in: INF-006 requirement, route, execution and error handling.

Scope out: Other INF-00x requirements and general error-handling redesign.

Dependencies:

TASK-INF-001 — owning lane INFERENCE; resource: core completion endpoint; required state: verified live core completion; exact prerequisite: INF-006 fixture can traverse the core path; independence: distinct core service deliverable.

Implementation approach: Restore the original INF-006 requirement and fixture, implement only that requirement, and exercise it on live traffic.

Affected files/services: Exact INF-006 implementation path BLOCKED_SOURCE; Inference API/router/adapter.

Test fixtures: Authoritative INF-006 input, route and expected response — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference, permitted real provider, source fixture.

Risk level: Medium.
Rollback plan: Revert INF-006-specific changes without rolling back accepted core service behaviour.

Acceptance criteria:

AC-INF6-01 — Requirement completeness. Given the original INF-006 record, when scoped, then the exact requirement, trigger and expected result must be attached. Measurable assertion: source-linked fixture contains all required fields. Evidence: contract/fixture. Failure: guessed or incomplete requirement.

AC-INF6-02 — Live execution. Given the approved fixture, when submitted to live Inference, then the specified INF-006 path must run and return its expected output. Measurable assertion: live trace identifies the specified route and response. Evidence: request/response/trace. Failure: source-only or mock proof.

AC-INF6-03 — Clean error handling. Given the live run and any controlled error case, when the request completes or fails, then the result must be a valid completion or a sanitized error. Measurable assertion: no unhandled exception or raw provider failure is exposed. Evidence: response and error trace. Failure: unhandled error.

AC-INF6-04 — Regression safety. Given existing core endpoint fixtures, when run after integration, then they must continue to satisfy their contracts. Measurable assertion: all baseline assertions pass. Evidence: CI and live baseline sample. Failure: core regression.

Live proof route:

proof_route_id: LIVE-INF-006-01

proof_mode: live_routing_execution

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded request

entrypoint: POST /v1/chat/completions

trigger: real request exercising INF-006

input_fixture: exact approved source fixture

expected_observable_result: INF-006 requirement satisfied without unhandled errors

verification_method: compare source requirement, live response, dispatch trace and baseline

evidence_destination: task evidence note and redacted trace

safety_constraints: no invented requirement semantics

cleanup_procedure: remove temporary fixture data; preserve proof

18. TASK-IG-INF-01 — Implement IG-INF-01 cleanly on live Inference

Size: M — 4 focused hours
Task type: capability_integration
Dependency status: BLOCKED_SOURCE — exact IG-INF-01 contract and fixture missing

Original claim: Inference implements the IG-INF-01 capability/pattern cleanly on FRIDAY-Server:8001 with verified live behaviour.

Problem statement: The brief names IG-INF-01 without its authoritative contract. The capability must be implemented cleanly and verified on the live route.

User impact: A capability may be claimed from code alone while never running on the live service.

Desired outcome: IG-INF-01 is implemented and exercised on live Inference with verified output.

Canonical claim: When the approved IG-INF-01 input is submitted through live Inference, the system must execute the specified capability and return its canonical result, without relying on stubs or presenting unexecuted behaviour as completed.

Scope in: IG-INF-01 adapter/route, live execution and output.

Scope out: Other IG-INF capabilities and unrelated routing changes.

Dependencies:

TASK-INF-001 — owning lane INFERENCE; resource: core completion endpoint; required state: verified live core completion; exact prerequisite: IG-INF-01 fixture can traverse the core path; independence: distinct core service deliverable.

Implementation approach: Retrieve the original IG-INF-01 specification and fixture, implement only the specified capability, and exercise it on the live route.

Affected files/services: Exact IG-INF-01 implementation path BLOCKED_SOURCE; Inference API/router/adapter.

Test fixtures: Authoritative IG-INF-01 input and expected response — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference, permitted real provider, source fixture.

Risk level: Medium.
Rollback plan: Revert IG-INF-01-specific changes without rolling back accepted core service behaviour.

Acceptance criteria:

AC-IG01-01 — Contract completeness. Given the original IG-INF-01 record, when scoped, then the exact trigger, input, expected output and forbidden behaviour must be attached. Measurable assertion: source-linked fixture contains all required fields. Evidence: contract/fixture. Failure: guessed or incomplete capability.

AC-IG01-02 — Live execution. Given the approved fixture, when submitted to live Inference, then the specified IG-INF-01 path must run and return its expected output. Measurable assertion: live trace identifies the specified route and response. Evidence: request/response/trace. Failure: source-only or mock proof.

AC-IG01-03 — Behavioural verification. Given the capability output, when its runtime behaviour is checked, then the result must match the approved runtime assertions. Measurable assertion: all fixture assertions pass on the actual response. Evidence: redacted response and assertion check. Failure: output differs from contract.

AC-IG01-04 — Regression safety. Given existing core endpoint fixtures, when run after integration, then they must continue to satisfy their contracts. Measurable assertion: all baseline assertions pass. Evidence: CI and live baseline sample. Failure: core regression.

Live proof route:

proof_route_id: LIVE-IG-INF-01-01

proof_mode: live_capability_generation

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded request

entrypoint: canonical IG-INF-01 request path through Inference

trigger: real IG-INF-01 request

input_fixture: exact approved source fixture

expected_observable_result: canonical IG-INF-01 output with route evidence

verification_method: compare source contract, response, dispatch trace and baseline

evidence_destination: task evidence note and redacted trace

safety_constraints: no invented capability semantics or destructive action

cleanup_procedure: remove temporary fixture data; preserve proof

19. TASK-INF-049 — Fulfil INF-049 in live operation

Size: M — 4 focused hours
Task type: capability_execution
Dependency status: BLOCKED_SOURCE — exact INF-049 requirement and fixture missing

Original claim: Inference fulfills INF-049 in live operation with measurable, truthful behaviour rather than unverified code.

Problem statement: The brief names INF-049 without its authoritative requirement or fixture. Fulfilment must be measurable and truthful on live traffic, not asserted from code.

User impact: Callers may rely on an INF-049 behaviour that has never been measured live.

Desired outcome: The authoritative INF-049 requirement is fulfilled with measurable live evidence.

Canonical claim: When the approved INF-049 request is submitted to live Inference, the system must fulfil its specified requirement and return the expected result with measurable, truthful behaviour, without presenting unverified code as completed work.

Scope in: INF-049 requirement, route, measurable live behaviour and output.

Scope out: Other INF-00x requirements and general measurement redesign.

Dependencies:

TASK-INF-001 — owning lane INFERENCE; resource: core completion endpoint; required state: verified live core completion; exact prerequisite: INF-049 fixture can traverse the core path; independence: distinct core service deliverable.

TASK-INF-016 — owning lane INFERENCE; resource: adaptive routing policy; required state: approved model-tier routing; exact prerequisite: INF-049 request class and expected route known; independence: separate policy task.

Implementation approach: Restore the original INF-049 requirement and fixture, implement only that requirement, and measure its live behaviour.

Affected files/services: Exact INF-049 implementation path BLOCKED_SOURCE; Inference API/router/adapter.

Test fixtures: Authoritative INF-049 input, route and expected response — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference, permitted real provider, source fixture.

Risk level: Medium.
Rollback plan: Revert INF-049-specific changes without rolling back accepted core service behaviour.

Acceptance criteria:

AC-INF49-01 — Requirement completeness. Given the original INF-049 record, when scoped, then the exact requirement, trigger and expected result must be attached. Measurable assertion: source-linked fixture contains all required fields. Evidence: contract/fixture. Failure: guessed or incomplete requirement.

AC-INF49-02 — Live execution. Given the approved fixture, when submitted to live Inference, then the specified INF-049 path must run and return its expected output. Measurable assertion: live trace identifies the specified route and response. Evidence: request/response/trace. Failure: source-only or mock proof.

AC-INF49-03 — Measurable behaviour. Given the live run, when behaviour is measured, then the result must satisfy the approved INF-049 measurable assertions. Measurable assertion: all fixture assertions pass on the actual response and recorded measures. Evidence: redacted response, measures and assertion check. Failure: output differs from contract or measures are absent.

AC-INF49-04 — Truthfulness. Given the returned result, when its claims are checked against the actual execution, then no unverified behaviour may be presented as completed. Measurable assertion: every claim in the response is supported by the trace. Evidence: response and trace comparison. Failure: false completion claim.

Live proof route:

proof_route_id: LIVE-INF-049-01

proof_mode: live_capability_execution

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded request

entrypoint: POST /v1/chat/completions

trigger: real request exercising INF-049

input_fixture: exact approved source fixture

expected_observable_result: INF-049 requirement fulfilled with measurable evidence

verification_method: compare source requirement, live response, measures and trace

evidence_destination: task evidence note and redacted trace

safety_constraints: no invented requirement semantics

cleanup_procedure: remove temporary fixture data; preserve proof

20. TASK-REL-167 — Resolve the REL-167 reliability issue on live Inference

Size: M — 4 focused hours
Task type: reliability_fix
Dependency status: BLOCKED_SOURCE — exact REL-167 failure scenario and fixture missing

Original claim: Inference resolves the REL-167 reliability issue so live requests succeed cleanly without recurring failure or error leakage.

Problem statement: The brief names REL-167 without its authoritative failure scenario. The fix must be demonstrated on the exact scenario that previously failed.

User impact: The same failure may recur in live traffic while the reliability issue is treated as resolved.

Desired outcome: The authoritative REL-167 scenario succeeds cleanly on live Inference.

Canonical claim: When the approved REL-167 failure scenario is triggered against live Inference, the system must complete the request cleanly with a valid result and safe error handling, without recurring failure or error leakage.

Scope in: REL-167 failure scenario, fix, live verification and error handling.

Scope out: General provider-failover redesign beyond the REL-167 fix.

Dependencies:

TASK-INF-002 — owning lane INFERENCE; resource: provider error/failover handling; required state: safe provider error and fallback behaviour; exact prerequisite: REL-167 scenario can be checked against the canonical error contract; independence: separate provider-failover deliverable.

TASK-INF-CANON-02 — owning lane INFERENCE; resource: canonical fallback/error contract; required state: approved error codes, fallback order and terminal failure behaviour; exact prerequisite: expected failover result available as fixture; independence: separate canonical contract.

Implementation approach: Restore the original REL-167 failure record and fixture, implement only the specified fix, and trigger the exact scenario live.

Affected files/services: Exact REL-167 implementation path BLOCKED_SOURCE; Inference provider gateway/error handling.

Test fixtures: Authoritative REL-167 failure scenario and expected clean result — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference, permitted real provider path, source fixture.

Risk level: Medium.
Rollback plan: Revert the REL-167-specific fix while preserving the prior accepted error-handling behaviour.

Acceptance criteria:

AC-REL167-01 — Scenario completeness. Given the original REL-167 record, when scoped, then the exact failure trigger, expected clean result and forbidden error leakage must be attached. Measurable assertion: source-linked fixture contains all required fields. Evidence: contract/fixture. Failure: guessed or incomplete scenario.

AC-REL167-02 — Live resolution. Given the approved scenario, when triggered against live Inference, then the request must complete cleanly. Measurable assertion: valid result with no recurring failure. Evidence: request/response/trace. Failure: same failure recurs.

AC-REL167-03 — Error safety. Given the scenario's error path, when it is exercised, then no raw provider failure or secret may leak. Measurable assertion: safe error envelope present where applicable. Evidence: redacted response and error trace. Failure: raw error or credential exposure.

AC-REL167-04 — Regression safety. Given existing provider-error fixtures, when run after the fix, then they must continue to satisfy their contracts. Measurable assertion: all baseline assertions pass. Evidence: CI and live baseline sample. Failure: error-handling regression.

Live proof route:

proof_route_id: LIVE-REL-167-01

proof_mode: live_reliability_fix

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded request

entrypoint: POST /v1/chat/completions

trigger: exact REL-167 failure scenario

input_fixture: authoritative REL-167 fixture

expected_observable_result: clean completion with no recurring failure or leakage

verification_method: compare source scenario, live response, error trace and baseline

evidence_destination: task evidence note and redacted trace

safety_constraints: no destructive failure injection

cleanup_procedure: remove temporary fixture data; preserve proof

21. TASK-P22-14 — Complete the P22-14 slice on live Inference

Size: M — 4 focused hours
Task type: feature_slice
Dependency status: BLOCKED_SOURCE — exact P22-14 slice definition and fixture missing

Original claim: Inference completes the P22-14 slice cleanly on FRIDAY-Server:8001 with live behavioural verification.

Problem statement: The brief names P22-14 without its authoritative slice definition or fixture. The slice must be completed and verified live, not asserted from code.

User impact: A slice may be treated as complete while its live behaviour was never exercised.

Desired outcome: The authoritative P22-14 slice is completed and verified on live Inference.

Canonical claim: When the approved P22-14 request is submitted through live Inference, the system must execute the specified slice and return its canonical result, without relying on stubs or presenting unexecuted behaviour as completed.

Scope in: P22-14 slice, route, live execution and output.

Scope out: P22-15 and other P22 slices.

Dependencies:

TASK-INF-001 — owning lane INFERENCE; resource: core completion endpoint; required state: verified live core completion; exact prerequisite: P22-14 fixture can traverse the core path; independence: distinct core service deliverable.

Implementation approach: Retrieve the source row and original P22-14 fixture, implement only the specified slice, and exercise its actual live route.

Affected files/services: Exact P22-14 implementation path BLOCKED_SOURCE; relevant Inference API/router/adapter.

Test fixtures: Authoritative P22-14 input, route and expected response — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference, permitted real provider, source fixture.

Risk level: Medium.
Rollback plan: Revert P22-14-specific changes without rolling back accepted core service behaviour.

Acceptance criteria:

AC-P22-14-01 — Source boundary. Given the original P22-14 record, when scoped, then the exact slice boundary and expected result must be attached. Measurable assertion: source-linked fixture contains the trigger, result and exclusion boundary. Evidence: source reconciliation/fixture. Failure: guessed or overlapping scope.

AC-P22-14-02 — Real execution. Given the approved fixture, when submitted to live Inference, then the actual P22-14 path must run. Measurable assertion: live trace identifies the specified route and response. Evidence: request/response/trace. Failure: source-only or mock proof.

AC-P22-14-03 — Expected output. Given the slice executes, when the result is returned, then it must satisfy the approved P22-14 assertions. Measurable assertion: all fixture assertions pass on the actual response. Evidence: redacted response and assertion check. Failure: output differs from contract.

AC-P22-14-04 — Regression safety. Given existing core endpoint fixtures, when run after the slice, then they must continue to satisfy their contracts. Measurable assertion: all baseline assertions pass. Evidence: CI and live baseline sample. Failure: core regression.

Live proof route:

proof_route_id: LIVE-P22-14-01

proof_mode: live_feature_slice

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded request

entrypoint: canonical P22-14 request path through Inference

trigger: real P22-14 request

input_fixture: exact approved source fixture

expected_observable_result: canonical P22-14 output with route evidence

verification_method: compare source slice, live response, dispatch trace and baseline

evidence_destination: task evidence note and redacted trace

safety_constraints: no invented slice semantics

cleanup_procedure: remove temporary fixture data; preserve proof

22. TASK-P22-15 — Complete the P22-15 slice on live Inference

Size: M — 4 focused hours
Task type: feature_slice
Dependency status: BLOCKED_SOURCE — exact P22-15 slice definition and fixture missing

Original claim: Inference completes the P22-15 slice cleanly on FRIDAY-Server:8001 with live behavioural verification.

Problem statement: The brief names P22-15 without its authoritative slice definition or fixture. The slice must be completed and verified live, not asserted from code.

User impact: A slice may be treated as complete while its live behaviour was never exercised.

Desired outcome: The authoritative P22-15 slice is completed and verified on live Inference.

Canonical claim: When the approved P22-15 request is submitted through live Inference, the system must execute the specified slice and return its canonical result, without relying on stubs or presenting unexecuted behaviour as completed.

Scope in: P22-15 slice, route, live execution and output.

Scope out: P22-14 and other P22 slices.

Dependencies:

TASK-INF-001 — owning lane INFERENCE; resource: core completion endpoint; required state: verified live core completion; exact prerequisite: P22-15 fixture can traverse the core path; independence: distinct core service deliverable.

TASK-P22-14 — owning lane INFERENCE; resource: P22-14 slice; required state: completed and live-verified P22-14 slice; exact prerequisite: P22-15 builds on the verified P22-14 output; independence: separate prior slice deliverable.

Implementation approach: Retrieve the source row and original P22-15 fixture, implement only the specified slice, and exercise its actual live route.

Affected files/services: Exact P22-15 implementation path BLOCKED_SOURCE; relevant Inference API/router/adapter.

Test fixtures: Authoritative P22-15 input, route and expected response — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference, permitted real provider, source fixture.

Risk level: Medium.
Rollback plan: Revert P22-15-specific changes without rolling back accepted P22-14 or core service behaviour.

Acceptance criteria:

AC-P22-15-01 — Source boundary. Given the original P22-15 record, when scoped, then the exact slice boundary and expected result must be attached. Measurable assertion: source-linked fixture contains the trigger, result and exclusion boundary. Evidence: source reconciliation/fixture. Failure: guessed or overlapping scope.

AC-P22-15-02 — Real execution. Given the approved fixture, when submitted to live Inference, then the actual P22-15 path must run. Measurable assertion: live trace identifies the specified route and response. Evidence: request/response/trace. Failure: source-only or mock proof.

AC-P22-15-03 — Expected output. Given the slice executes, when the result is returned, then it must satisfy the approved P22-15 assertions. Measurable assertion: all fixture assertions pass on the actual response. Evidence: redacted response and assertion check. Failure: output differs from contract.

AC-P22-15-04 — Regression safety. Given existing core endpoint fixtures, when run after the slice, then they must continue to satisfy their contracts. Measurable assertion: all baseline assertions pass. Evidence: CI and live baseline sample. Failure: core regression.

Live proof route:

proof_route_id: LIVE-P22-15-01

proof_mode: live_feature_slice

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded request

entrypoint: canonical P22-15 request path through Inference

trigger: real P22-15 request

input_fixture: exact approved source fixture

expected_observable_result: canonical P22-15 output with route evidence

verification_method: compare source slice, live response, dispatch trace and baseline

evidence_destination: task evidence note and redacted trace

safety_constraints: no invented slice semantics

cleanup_procedure: remove temporary fixture data; preserve proof

23. TASK-P22-27 — Complete the P22-27 slice on live Inference

Size: M — 4 focused hours
Task type: feature_slice
Dependency status: BLOCKED_SOURCE — exact P22-27 slice definition and fixture missing

Original claim: Inference completes the P22-27 slice cleanly on FRIDAY-Server:8001 with live behavioural verification.

Problem statement: The brief names P22-27 without its authoritative slice definition or fixture. The slice must be completed and verified live, not asserted from code.

User impact: A slice may be treated as complete while its live behaviour was never exercised.

Desired outcome: The authoritative P22-27 slice is completed and verified on live Inference.

Canonical claim: When the approved P22-27 request is submitted through live Inference, the system must execute the specified slice and return its canonical result, without relying on stubs or presenting unexecuted behaviour as completed.

Scope in: P22-27-specific feature slice and its real live route.

Scope out: P22-14/P22-15 work and general adaptive routing.

Dependencies:

TASK-INF-001 — owning lane INFERENCE; resource: core completion endpoint; required state: verified live core completion; exact prerequisite: P22-27 fixture can traverse the core path; independence: distinct core service deliverable.

TASK-INF-016 — owning lane INFERENCE; resource: adaptive routing policy; required state: approved model-tier routing; exact prerequisite: P22-27 request class and expected route known; independence: separate policy task.

Implementation approach: Retrieve the source row and original P22-27 fixture, implement only the specified slice, and exercise its actual live route.

Affected files/services: Exact P22-27 implementation path BLOCKED_SOURCE; relevant Inference API/router/adapter.

Test fixtures: Authoritative P22-27 input, route and expected response — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference, permitted real provider, source fixture.

Risk level: Medium.
Rollback plan: Revert P22-27-specific changes without rolling back accepted core service behaviour.

Acceptance criteria:

AC-P22-27-01 — Source boundary. Given the original P22-27 record, when scoped, then the exact slice boundary and expected result must be attached. Measurable assertion: source-linked fixture contains the trigger, result and exclusion boundary. Evidence: source reconciliation/fixture. Failure: guessed or overlapping scope.

AC-P22-27-02 — Real execution. Given the approved fixture, when submitted to live Inference, then the actual P22-27 path must run. Measurable assertion: live trace identifies the specified route and response. Evidence: request/response/trace. Failure: source-only or mock proof.

AC-P22-27-03 — Expected output. Given the slice executes, when the result is returned, then it must satisfy the approved P22-27 assertions. Measurable assertion: all fixture assertions pass on the actual response. Evidence: redacted response and assertion check. Failure: output differs from contract.

AC-P22-27-04 — Regression safety. Given existing core endpoint fixtures, when run after the slice, then they must continue to satisfy their contracts. Measurable assertion: all baseline assertions pass. Evidence: CI and live baseline sample. Failure: core regression.

Live proof route:

proof_route_id: LIVE-P22-27-01

proof_mode: live_feature_slice

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded request

entrypoint: canonical P22-27 request path through Inference

trigger: real P22-27 request

input_fixture: exact approved source fixture

expected_observable_result: canonical P22-27 output with route evidence

verification_method: compare source slice, live response, dispatch trace and baseline

evidence_destination: task evidence note and redacted trace

safety_constraints: no invented slice semantics

cleanup_procedure: remove temporary fixture data; preserve proof

24. TASK-P22-03-FIX — Fix the P22-03 dependent-flow failure on live Inference

Size: M — 5 focused hours
Task type: dependent_flow_fix
Dependency status: BLOCKED_SOURCE — exact P22-03 fix definition and dependent flow missing

Original claim: Inference resolves the P22-03 fix end-to-end on FRIDAY-Server:8001 so dependent chat/delegation/task flows complete without error.

Problem statement: The brief names P22-03 without its authoritative fix definition or dependent-flow fixture. The fix must be demonstrated in a dependent flow, not by a generic completion.

User impact: Chat, delegation or task flows depending on P22-03 may fail while the fix is treated as complete.

Desired outcome: The authoritative P22-03 fix is applied and the dependent flow completes cleanly on live Inference.

Canonical claim: When the approved P22-03 fix is exercised through a dependent chat/delegation/task flow on live Inference, the system must complete the flow without the P22-03 error, without relying on a generic completion as proof.

Scope in: P22-03 fix, dependent flow, live execution and output.

Scope out: General chat/delegation redesign and other P22 fixes.

Dependencies:

TASK-P22-03 — owning lane FRIDAY; resource: FRIDAY chat code task; required state: approved P22-03 fix definition and dependent-flow fixture; exact prerequisite: exact fix and flow supplied; independence: separate FRIDAY code deliverable.

TASK-INF-001 — owning lane INFERENCE; resource: core completion endpoint; required state: verified live core completion; exact prerequisite: dependent flow can traverse the core path; independence: distinct core service deliverable.

Implementation approach: Retrieve the source row and original P22-03 fix/dependent-flow fixture, implement only the specified fix, and exercise the actual dependent flow live.

Affected files/services: Exact P22-03 implementation path BLOCKED_SOURCE; Inference API/router/adapter and FRIDAY chat/delegation caller.

Test fixtures: Authoritative P22-03 fix and dependent-flow input — BLOCKED_SOURCE.

Resource requirements: FRIDAY-Server Inference, permitted real provider, source fixture and dependent-flow caller.

Risk level: Medium.
Rollback plan: Revert P22-03-specific changes without rolling back accepted core service or FRIDAY chat behaviour.

Acceptance criteria:

AC-P22-03-FIX-01 — Fix completeness. Given the original P22-03 record, when scoped, then the exact fix, dependent flow and expected result must be attached. Measurable assertion: source-linked fixture contains all required fields. Evidence: contract/fixture. Failure: guessed or incomplete fix.

AC-P22-03-FIX-02 — Live dependent flow. Given the approved fixture, when the dependent flow is submitted through live Inference, then it must complete without the P22-03 error. Measurable assertion: live trace shows the flow completing through the fixed path. Evidence: request/response/trace. Failure: same error recurs or flow is not exercised.

AC-P22-03-FIX-03 — Expected output. Given the flow completes, when the result is returned, then it must satisfy the approved P22-03 assertions. Measurable assertion: all fixture assertions pass on the actual response. Evidence: redacted response and assertion check. Failure: output differs from contract.

AC-P22-03-FIX-04 — No generic-completion substitution. Given the fix claim, when evidence is reviewed, then it must include the dependent-flow trace, not only a generic completion. Measurable assertion: dependent-flow steps appear in the trace. Evidence: flow trace. Failure: generic completion presented as fix proof.

AC-P22-03-FIX-05 — Regression safety. Given existing core endpoint fixtures, when run after the fix, then they must continue to satisfy their contracts. Measurable assertion: all baseline assertions pass. Evidence: CI and live baseline sample. Failure: core regression.

Live proof route:

proof_route_id: LIVE-P22-03-FIX-01

proof_mode: live_dependent_flow_fix

target_server: FRIDAY-Server

target_service: Inference:8001

target_environment: production, bounded request

entrypoint: canonical P22-03 dependent-flow path through Inference

trigger: real dependent chat/delegation/task flow

input_fixture: exact approved source fixture

expected_observable_result: dependent flow completes without the P22-03 error

verification_method: compare source fix, live flow trace, response and baseline

evidence_destination: task evidence note and redacted flow trace

safety_constraints: no invented fix semantics or destructive flow action

cleanup_procedure: remove temporary fixture data; preserve proof

Five-piece evidence probe result: The live probe must demonstrate the actual P22-03 fix in a dependent flow. A generic chat completion on its own is insufficient.

5. Consolidated task register

Task

Size

Focused hours

Class

Target host

Tier

TASK-INF-013

M

5

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-INF-014

M

5

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-INF-015

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-INF-016

M

6

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-WF-015-INFERENCE-001

M

5

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-INF-001

M

5

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-INF-002

M

5

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-WF-007

M

5

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-INF-003-W5

M

5

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-INF-005

M

5

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-IG-INF-03

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-IG-INF-04

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-IG-INF-05

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-IG-INF-06

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-INF-009

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-INF-008

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-INF-006

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-IG-INF-01

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-INF-049

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-REL-167

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-P22-14

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-P22-15

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-P22-27

M

4

live_service

FRIDAY-Server

P1_UNIVERSE

TASK-P22-03-FIX

M

5

live_service

FRIDAY-Server

P1_UNIVERSE

Total

—

107

—

—

—

6. Dependency and readiness register

Task

Dependency

Status

TASK-INF-013

TASK-INF-016; TASK-INF-CANON-03

BLOCKED — cycle and policy

TASK-INF-014

FRIDAY-Server lifecycle; TASK-OBS-001

Blocked — host lifecycle unverified

TASK-INF-015

TASK-INF-016; TASK-VOI-021

Blocked — policy conflict

TASK-INF-016

TASK-INF-013; TASK-INF-015; TASK-INF-CANON-03

BLOCKED — cycle and policy

TASK-WF-015-INFERENCE-001

TASK-WF-004; TASK-WF-005; TASK-INF-016

Ready after dependency and source

TASK-INF-001

FRIDAY-Server runtime; provider credentials

Ready after dependency

TASK-INF-002

TASK-INF-CANON-02; TASK-REL-010

Ready after dependency

TASK-WF-007

TASK-INF-001; shared fleet/workflow contracts

Ready after dependency and source

TASK-INF-003-W5

TASK-INF-016; TASK-INF-CANON-01

Ready after dependency and source

TASK-INF-005

TASK-INF-013; TASK-INF-CANON-01

Ready after dependency and source

TASK-IG-INF-03

TASK-INF-001; TASK-INF-016

Ready after dependency and source

TASK-IG-INF-04

TASK-INF-001; TASK-INF-016

Ready after dependency and source

TASK-IG-INF-05

TASK-INF-001; TASK-INF-016

Ready after dependency and source

TASK-IG-INF-06

TASK-INF-001; TASK-INF-016

Ready after dependency and source

TASK-INF-009

TASK-INF-016

Ready after dependency and source

TASK-INF-008

TASK-INF-001; TASK-INF-016

Ready after dependency and source

TASK-INF-006

TASK-INF-001

Ready after dependency and source

TASK-IG-INF-01

TASK-INF-001

Ready after dependency and source

TASK-INF-049

TASK-INF-001; TASK-INF-016

Ready after dependency and source

TASK-REL-167

TASK-INF-002; TASK-INF-CANON-02

Ready after dependency and source

TASK-P22-14

TASK-INF-001

Ready after dependency and source

TASK-P22-15

TASK-INF-001; TASK-P22-14

Ready after dependency and source

TASK-P22-27

TASK-INF-001; TASK-INF-016

Ready after dependency and source

TASK-P22-03-FIX

TASK-P22-03; TASK-INF-001

Ready after dependency and source

All 24 tasks

all dependencies, host evidence, and original source records

BLOCKED_SOURCE — production readiness blocked until FRIDAY-Server live evidence, dependency cycles, IG-INF-03/04/05/06/IG-INF-01, INF-009, INF-008, INF-006, INF-049, REL-167, P22-14/15/27/03-FIX canonical records, and the INF-015 legacy policy conflict are resolved.

7. Handoff to Muse and Gemini

To Muse (Head Manager): These 24 designs are structurally complete, but not executable as live-production tasks until the BLOCKED_SOURCE and dependency gates are cleared. The priority cluster contains a hard dependency cycle, INF-015 has a policy conflict, and FRIDAY-Server:8001 has not been directly verified by the connector. The local main is also behind the remote main. Any implementation queue should first capture the exact filed disposition rows, reconcile the INF-015/INF-017 model policy, decide the priority-cluster dependency correction, and obtain a direct FRIDAY-Server live-service fingerprint before workers claim them.

To Gemini (quality reviewer): Review every one of these 24 designs under TASK-STANDARD-v1. Confirm that every acceptance criterion is falsifiable and that each task includes a genuine live behavioural probe. Every design in this reply is open to REVISE, BLOCKED_SOURCE, or OWNER_DECISION_REQUIRED.

To the owner: These designs do not claim the service is currently live or that any claim is proven. The only live facts here are the connector results and the remote main SHA recorded in Section 1. Nothing in this reply may be counted as a passing production task.

Handoff status: 24/24 designs delivered; 107 estimated focused hours; no board records changed; live production readiness remains BLOCKED_SOURCE pending the named source, dependency, policy, and FRIDAY-Server verification gates.
