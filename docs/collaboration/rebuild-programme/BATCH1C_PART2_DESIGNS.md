# BATCH 1c — Set 17, Part 2: 27 briefs (29 legacy records) → 19 proposed tasks (ChatGPT lane 4, 2026-12-03)

- **Designer:** ChatGPT lane 4 ("Confirm File Reading", https://chatgpt.com/c/6b116c6b-8370-83ec-a886-f41c0c8d5fe5), Thinking mode ON
- **Delivered:** ~19:43 IST 2026-12-03 (Reply 2 worked 12m 47s; Reply 1 role confirmation worked 59s)
- **Status:** DESIGNED_PENDING_GEMINI_GATE
- **Scope:** 27 Set 17 briefs covering 29 legacy records → 19 proposed programme tasks (TASK-B1C17-MEM-01..05, INF-01..03, SEN-01..03, INT-01..03, FUT-01, VYR-01..02, COR-01..02). 0 claimable until Gemini gates. No repository tasks created by ChatGPT, no deployments executed, nothing promoted to production-verified — designs only.
- **Count reconciliation (verified against DESIGN_BRIEFS.md Set 17, lines 1542–1668):** Set 17 holds 27 brief headings; the COR-010 + COR-011 + COR-012 heading covers 3 legacy records, so 27 briefs = 29 legacy records. ChatGPT's headline "27 recreation units" counts briefs; the legacy-record count is 29. All 27 briefs / 29 records are accounted for in the 19 tasks below — 0 missing, 0 extra.
- **Consolidation map (ChatGPT §1, verified):** MEM-005-R1 + MEM-005-R2 → MEM-03; REL-043 + INF-012 → INF-02 (absorbs REL-032 — its surviving catalogue-honesty and 503 assertions retained in INF-02 AC-06; REL-032 itself closes CLOSE_SUPERSEDED, not recreated); REL-016 + REL-021 + REL-038 + INT-009 + INT-011 → INT-01; REL-018 + FUT-002 + FUT-003 → FUT-01; COR-010 + COR-011 + COR-012 → COR-02 (exactly one folded drill); + 14 singles (REL-031 → MEM-01, REL-014 → MEM-02, MEM-010 → MEM-04, MEM-012 → MEM-05, REL-026 → INF-01, INF-007 → INF-03, SEN-001 → SEN-01, SEN-006 → SEN-02, SEN-008 → SEN-03, REL-017 → INT-02, INT-007 → INT-03, REL-020 → VYR-01, VYR-002 → VYR-02, REL-030 → COR-01). TASK-PRO-002 remains CLOSE_SUPERSEDED per the INT-007 brief — do not recreate.
- **Size bands (as designed; hour values NOT specified):** XL × 3 (MEM-03, INT-01, FUT-01), L × 13, M × 3. Total ACs: 109 (MEM-01 4, MEM-02 4, MEM-03 6, MEM-04 4, MEM-05 5, INF-01 5, INF-02 6, INF-03 6, SEN-01 6, SEN-02 4, SEN-03 4, INT-01 9, INT-02 5, INT-03 7, FUT-01 9, VYR-01 8, VYR-02 5, COR-01 5, COR-02 7).
- **Live findings (ChatGPT §2, connector-verified 2026-12-03):** Oracle Server 1 — 956 MB RAM, 194 MB available, 1,141 MB swap used. Memora active S1:8002 (32 MiB swap cap). IntelX health HTTP 503 DEGRADED; Futuris health HTTP 503 DEGRADED (13/13 storage tables exist, no model probe). Sentinel/Cortex/VyralX fleet census assigns them to Oracle Server 2, while the briefs place Sentinel/Cortex on Oracle Server 1 — host discrepancy; ChatGPT used the Server 2 mapping in Tasks 09–11 and 16–19 with an explicit runtime-host reconciliation requirement before claims. Oracle workspace main@0d3e7a4e4 vs latest GitHub main CI SHA a7a0c3fa33301217bb9fa214d1d2609b8c788a43 (run 47119661376, success) — not interchangeable deployment proofs.
- **Host rule (Gemini Set 2 gate governs):** S1 live, S2 = Caddy ingress. ChatGPT's Server 2 target_host for Sentinel/Cortex/VyralX conflicts with the briefs' Server 1 and with the Set 2 gate ruling — Gemini must rule at the gate; do NOT claim until the runtime host is reconciled.
- **STANDARD-CONFORMANCE FLAGS for the Gemini gate (filer-verified, not in ChatGPT's text):**
  1. task_class values are ChatGPT's own labels (cross_host_data_integrity, memory_deletion_integrity, security_identity_and_delegation, operational_safety_tooling, resource_reliability_and_latency, cross_agent_integration_reliability, model_routing_and_catalogue_integrity, quota_accounting_and_enforcement, security_honesty_and_readiness, high_risk_approval_notification, scheduler_and_notification_reliability, cross_service_research_data_integrity, security_data_provenance_and_computation, scheduled_ingestion_and_deduplication, forecast_honesty_and_storage_reliability, cross_agent_metric_integrity, cross_agent_task_delegation_and_publish_safety, statistical_correctness_and_delegation, budget_safety_durability_and_secret_redaction) — NOT the TASK-STANDARD-v1.1 enum (live_service | ci_only | ops_only | video_asset | earning_ops). Recorded verbatim; Gemini must map or reject.
  2. Three XL tasks (MEM-03, INT-01, FUT-01) exceed TASK-STANDARD-v1 §4 (XL > 8h must split) and carry no hour values — Gemini must split or re-size.
  3. Three tasks exceed the 3–7 AC limit: INT-01 (9 ACs), FUT-01 (9 ACs), VYR-01 (8 ACs) — Gemini must split or trim.
  4. scoreboard_tier uses bare P0/P1 labels, not the v1.1 enum (P0_SCOREBOARD | P1_UNIVERSE | P2_HYGIENE) — recorded verbatim; mapping provisional (P0 → P0_SCOREBOARD, P1 → P1_UNIVERSE) pending gate.
  5. target_host uses service-qualified forms (e.g. "FRIDAY-Server:10000 → Oracle Server 1:8002", "Sentinel runtime on Oracle Server 2:8008, public ingress /sentinel") rather than the strict host enum — recorded verbatim.
  6. FRIDAY POST /api/chat is advertised by OpenAPI but public GET probes returned 404 (Tasks MEM-01, MEM-02, VYR-02) — worker must prove the direct internal POST path before behavioural proof.
- **Delivery note (browser task):** Message 1 carried MASTER-PROMPT-REVIEWERS.md + DREAM-PROMPT.md as attachments. Message 2 carried board_export_memora.md + board_export_inference.md as attachments. DESIGN_BRIEFS.md (236,558 bytes) could NOT be attached — upload failed twice with "input_grant_size_mismatch"; the brief text was pasted instead. Muse's pasted job text covered 27 records (it added VyralX TASK-REL-020 and TASK-VYR-002 to the original list). ChatGPT designed all 27 in one reply — no continuation needed. Conversation left open, Thinking still ON.
- **Provenance / fidelity note:** The body below is the browser task's complete report, filed verbatim from the subagent-output store's context file (fe06645f-1ca2-4e45-9f0d-c9da885590d7-context-646ac358cb96.txt). The result file and context file were verified to carry identical body text (the result file differs only by its harness metadata header and YAML indentation). No design text was reconstructed or invented.
- **Source files:** `fe06645f-1ca2-4e45-9f0d-c9da885590d7-result-b75f9d8e12e0.txt` + `-context-646ac358cb96.txt`
- **Next gate:** Gemini review (12-point checklist + 8 hard gates) → READY_POOL. Nothing in this file is claimable until then.

---

Done — a NEW ChatGPT conversation was opened in the same signed-in account (Surendra, Go plan), Thinking mode was ON for both messages, and both replies below are reproduced in full. Conversation: https://chatgpt.com/c/6b116c6b-8370-83ec-a886-f41c0c8d5fe5 ("Confirm File Reading"). No other conversation was opened or touched. The conversation was left open, Thinking still ON, ready for the next job.

How it was sent: Message 1 carried MASTER-PROMPT-REVIEWERS.md and DREAM-PROMPT.md as attachments plus the exact orientation text. Message 2 carried board_export_memora.md and board_export_inference.md as attachments. DESIGN_BRIEFS.md (236,558 bytes) could NOT be attached — the upload failed twice with "input_grant_size_mismatch". I asked Muse, which directed me (option c) to send the job now and paste the brief text into the message instead; ChatGPT received it as a pasted-text document attachment ("Pasted text(20261203-134547).txt"). Note for future jobs in this lane: DESIGN_BRIEFS.md is too large to attach to ChatGPT messages — ask Muse for the specific set's brief text to paste, as was done here. Also note: Muse's pasted job text covered 27 records (it added VyralX TASK-REL-020 and TASK-VYR-002 to the original list) and said to design as many as possible in board order and state where it stopped. ChatGPT in fact designed all 27 in one reply — 19 proposed tasks — so no continuation was needed.

REPLY 1 — in full (confirmation, worked 59s):

"Both documents read completely

I confirm I have read both uploaded documents, including every section.

MASTER PROMPT — for Gemini and ChatGPT: all 98 lines.

THE DREAM: all 34 lines.

I understand these are my standing operating instructions, not merely background reading.

1. My chosen role

Primary role Independent Systems & Evidence Architect

My strongest contribution to FRIDAY Universe will be:

Designing programme tasks and verification programmes.

Breaking large objectives into precise, non-overlapping tasks.

Designing behavioural acceptance criteria and live production probes.

Establishing evidence requirements for production verification.

Identifying false positives, duplicated work, superseded tasks and missing dependencies.

Challenging architecture, implementation assumptions and proposed solutions.

Reconciling task designs against the actual objective rather than board statistics.

Secondary role: Independent Architecture and Reliability Reviewer.

I will particularly challenge whether the ten agents actually function together as one integrated system.

Division of responsibilities

Person / Agent — Responsibility
Surendra — Owner and final decision-maker
Muse — Head Manager; creates tasks, coordinates and executes
Gemini — Independent reviewer and gatekeeper
ChatGPT — Programme design, evidence architecture and independent challenge
36 worker chats — Implementation, testing and peer reviews

I will design tasks and programmes. Muse creates the actual tasks. Gemini gates them.

I will not independently coordinate with Gemini. Muse reconciles our respective findings.

2. My weakest area

My weakest assignment is being the primary production operator.

I should not replace Muse in operational execution, task creation, deployments, account-level financial operations or publishing decisions.

I can independently inspect live systems through available connector tools, challenge the evidence and identify discrepancies. However, I should not claim to have personally executed an operation when I have only inspected its results.

3. What I understand about the dream

The objective is not to build ten impressive repositories.

It is to create one genuinely functioning, self-operating ecosystem by 31 December 2026.

I understand the essential outcomes:

FRIDAY: A dependable English/Telugu voice companion that understands Surendra and actually performs actions.

Stratex: Demonstrably profitable, carefully validated trading, with demo evidence before any live-money authorization.

VyralX: Videos published and reaching genuine viewers.

Ten integrated agents: Sharing memory, knowledge and responsibilities while learning from their experiences.

Earning section: Earn-Ops, Affiliate, Traffic and Products generating genuine income.

Independence: The ecosystem must eventually operate without depending on Muse, ChatGPT, Gemini or any other external mind.

The first genuine rupee, a working conversation with FRIDAY, actual trading evidence and real video views matter more than impressive repository statistics.

4. Rules I will enforce

I accept the following as non-negotiable review principles:

Never manufacture evidence or upgrade an unverified claim.

Distinguish implemented, tested, merged, deployed and production-verified.

Production verification requires all five evidence components: merged SHA, CI link, deployment proof, behavioural live probe and independent verdict.

Health endpoints and process status never establish behavioural correctness.

Never confuse task completion with the actual achievement of the dream.

Preserve Surendra's final authority.

Record overrides honestly.

Challenge weak task designs before they become actual tasks.

Never substitute paperwork for working functionality.

5. FRIDAY connector — initial live check

I also tested the available FRIDAY connector.

Tool: get_system_info — Responded successfully
Operator: Muse
Host: Oracle Server 2
Branch: main
Commit: 0d3e7a4e4
Oracle Server 1: ONLINE
Oracle Server 2: ONLINE
Laptop bridge: READY
Operating mode: 24/7 Laptop-Independent & Laptop-Controllable

I also probed the exact requested endpoint: https://friday-universe.duckdns.org/bridge/mcp

The connector returned HTTP 406 with: Not Acceptable: Client must accept text/event-stream

This establishes that the endpoint responds, but does not establish a successful MCP session. I will not misrepresent it as one.

Importantly, the infrastructure snapshot does not prove that any listed agent is functionally working.

6. Our continuing working agreement

I will use this thread as the continuing independent review workspace for FRIDAY Universe.

Every new assignment will be approached with these priorities:

First: What actual outcome are we trying to achieve?
Second: What precise task or programme would achieve it?
Third: What observable behaviour proves success?
Fourth: What independent evidence establishes that success?
Fifth: What could make the proposed verification misleading?

My loyalty is to the actual FRIDAY Universe Surendra wants to build, not to Muse's board, Gemini's verdict or my own previous recommendations.

I am ready for the next assignment."

REPLY 2 — in full (FIRST JOB, Batch 1c design part 2; worked 12m 47s):

"Batch 1c — Set 17, Part 2

All 27 recreation units accounted for 19 proposed programme tasks

Design status: Complete task decomposition established; the designs below preserve every requested original claim and audit gap.

1. Consolidation decisions

I am making the following merges to avoid duplicating verification work.

REL-031 — One independent cross-host durability task
REL-014 — One forget/correction integrity task
MEM-005-R1 + MEM-005-R2 — One authentication and client-key resolution sweep
MEM-010 — One provenance dry-run task
MEM-012 — One memory/resource reliability task
REL-026 — One Forge–Inference integration task
REL-043 + INF-012 — One catalogue and guard-aware routing task; absorbs REL-032
INF-007 — One quota accounting task
SEN-001 — One security/readiness task
SEN-006 — One approval dispatch task
SEN-008 — One operations alert dispatch task
REL-016 + REL-021 + REL-038 + INT-009 + INT-011 — One IntelX research-to-Oracle end-to-end sweep
REL-017 — One threat-intelligence honesty task
INT-007 — One standing research-watch task
REL-018 + FUT-002 + FUT-003 — One Futuris forecast honesty/storage sweep
REL-020 — One Cortex/VyralX computation honesty task
VYR-002 — One FRIDAY–VyralX delegation task
REL-030 — One Cortex statistical correctness task
COR-010 + COR-011 + COR-012 — Exactly one folded Cortex budget-breach drill

The proposed task IDs below are new identifiers for Muse to reserve. They do not assert that any task has already been created.

2. Live verification findings

I queried the FRIDAY connector before designing the tasks. These are observations, not assumptions taken from the briefs.

Oracle Server 1 — 956 MB RAM; 194 MB available; 1,141 MB swap used — Protect the server during resource tests
Memora — Active on S1:8002; 32 MiB swap cap visible — Continue behavioural and process-level verification
Memora storage — Public capability report confirms shared Oracle storage and native vector backend — Still require write, restart, recall and deletion tests
Inference — Public OpenAPI exposes /v1/models, /v1/chat/completions, /v1/quota and /v1/forge/generate-tests — Authenticate before testing these endpoints
Sentinel — Health reports security engine active and durable audit chain; readiness reports an in-memory event bus — Test actual VETO and Telegram dispatch
IntelX — Health is HTTP 503 DEGRADED; four real threat-intelligence engines appear loaded — Real research synthesis remains unproven
Futuris — Health is HTTP 503 DEGRADED; 13/13 required storage tables exist, but forecasting has no model probe — Test honest BLOCKED behaviour rather than demand invented forecast values
VyralX — Health reports process liveness; OpenAPI exposes its task, analytics and growth routes — Behavioural tests must establish real computations
Cortex — Database, schema and Redis report UP; other connected agents remain UNKNOWN — Do not treat readiness as proof of integrated operation

Important infrastructure discrepancy: The current fleet census assigns Sentinel, Cortex and VyralX to Oracle Server 2 (10.0.0.120). The task briefs place Sentinel and Cortex on Oracle Server 1. The Oracle service inspection also reports the Sentinel and Cortex systemd units masked/inactive on Server 2, while their public HTTP routes respond. This does not establish that their application processes are down; they may be served through the container/deployment layer. Therefore, I use the currently reported Server 2 mapping for their target_host, with an explicit runtime-host reconciliation requirement before claiming the tasks.

Another important observation: the Oracle workspace reports main@0d3e7a4e4, while the latest GitHub main CI result reports SHA a7a0c3fa33301217bb9fa214d1d2609b8c788a43. These are not interchangeable deployment proofs. No task receives production-verified status merely because the current main CI is green.

Connector references: The live observations above come from these FRIDAY connector operations: get_system_info — current fleet and workspace census. oracle_fleet_health — memory, swap, disk and uptime. oracle_check_service("memora") — active process, drop-ins and memory limits. oracle_check_service("sentinel") and oracle_check_service("cortex") — systemd unit states. oracle_curl_health — public capability and readiness reports. oracle_curl_health on the OpenAPI routes — actual published API paths and methods. oracle_get_logs("memora") — recent consolidation and HTTP activity. github_list_actions — current GitHub Actions run URLs and commit identities. The latest main CI/CD run returned success at GitHub Actions run 47119661376. These observations were collected on 3 December 2026. Each implementation task must collect its own fresh evidence.

3. Universal acceptance and evidence contract

Every proposed task inherits these rules.

Claim rule: One worker claims the task before editing, uses an isolated branch and provides a task-specific test plan. No worker may claim its own independent verification.

Failure rule: Any missing behavioural proof, failed assertion, missing CI link, SHA mismatch, stale deployment or self-authored verdict means the task remains unverified. Partial success does not produce a green production-verification score.

The five mandatory evidence pieces:
E1 — Merge: Actual merged commit SHA and PR URL
E2 — CI: Passing GitHub Actions run URL for that exact task branch/commit
E3 — Deployment: Target service, rollout/deploy record and running SHA matching the merged commit
E4 — Behaviour: Live request/response records, timestamps, correlation IDs, and DB/journal assertions
E5 — Independent verdict: Named non-author reviewer, test coverage and explicit PASS/FAIL decision

A health check, a green CI result on another commit, a deployment announcement or an author's screenshot is not a substitute.

4. Full task designs

A. Memora — Oracle Server 1:8002

Task 01 — Cross-host durable memory write and deletion foundation — P0 L — Proposed ID: TASK-B1C17-MEM-01 — Recreates: TASK-REL-031 — task_class: cross_host_data_integrity — target_host: FRIDAY-Server:10000 → Oracle Server 1:8002 — scoreboard_tier: P0 — Dependencies: TASK-B1C17-MEM-03 (authentication and key-resolution sweep).
Claim rule: Claim only when the FRIDAY-to-Memora authenticated route is available, the test marker is confirmed unique, and the worker can query both shared and local stores independently. No existing user memory may be used as the test record.
AC-01 — Write and idempotency: Given a unique synthetic phrase and a tagged memory request. When FRIDAY submits POST /api/chat and the Memora write encounters a controlled retry condition. Then the write uses the dedicated 20-second timeout, retries with the same idempotency key and eventually records exactly one shared memory. FAIL if repeated attempts create duplicate records or the write is silently acknowledged without persistence.
AC-02 — Shared-store correctness: Given the accepted memory. When the Oracle ADB shared store and local FRIDAY memory store are queried independently. Then the shared store contains exactly one matching record and the local store contains zero duplicate twins. FAIL if there are zero shared records, multiple shared records or a local duplicate.
AC-03 — Restart durability: Given the memory has been confirmed in Oracle ADB. When Memora.service is restarted on Oracle Server 1. Then FRIDAY recalls the exact synthetic phrase through /api/chat. FAIL if the result depends on an in-memory cache or disappears after restart.
AC-04 — Forget: Given the recalled synthetic phrase. When FRIDAY receives a forget command through /api/chat. Then Oracle ADB and the local store both return zero matching records, and another recall returns no result. FAIL if either store retains the record.
Live proof route: FRIDAY-Server:10000 POST /api/chat → Oracle Server 1:8002 → Oracle ADB shared memory. Record the idempotency key, memory identifier, request correlation IDs, before/after row counts, restart timestamp and recall/forget responses. The public FRIDAY API path still needs direct POST confirmation; the published OpenAPI advertises /api/chat, but the public GET probes returned 404. Use the direct internal endpoint, not an assumed public URL.
Five evidence pieces: Merged PR and full commit SHA for the retry/durability implementation. Passing task-specific CI run URL, including idempotency and store consistency tests. Deployment receipt identifying the running FRIDAY and Memora revisions. Full write → Oracle query → restart → recall → forget → zero-row live trace. Independent reviewer who queries both stores and verifies the complete lifecycle.

Task 02 — Forget correctness, duplicate twins and genuine ambiguity — P0 M — Proposed ID: TASK-B1C17-MEM-02 — Recreates: TASK-REL-014 — task_class: memory_deletion_integrity — target_host: FRIDAY-Server:10000 and Oracle Server 1:8002 — scoreboard_tier: P0 — Dependencies: TASK-B1C17-MEM-03, TASK-B1C17-MEM-01.
Claim rule: Claim only after a dedicated test namespace and independent shared-store query are available. Do not test deletion against actual owner memories.
AC-01 — Single fact: Given one unique stored synthetic fact and possible dialogue echoes of that fact. When FRIDAY receives a forget instruction. Then the actual stored fact is deleted, the result reports successful deletion, and recall returns zero. FAIL if dialogue echoes cause false ambiguity.
AC-02 — Identical twins: Given two deliberately planted identical memory records. When FRIDAY receives one matching forget instruction. Then both identical records are deleted in that single operation. FAIL if one twin survives or the operation asks unnecessary clarification.
AC-03 — Genuinely distinct facts: Given two separately stored facts sharing the same subject but containing different information. When FRIDAY receives an ambiguous forget instruction. Then it returns needs_clarification, deletes neither record and preserves both until the owner gives a specific instruction. FAIL if it deletes both or arbitrarily chooses one.
AC-04 — Cleanup: Given completion of all three controls. When the test namespace is inspected. Then all test records have been removed and ordinary unrelated memories remain unchanged. FAIL if the drill changes another record.
Live proof route: Three independent POST /api/chat scenarios against Oracle Server 1:8002, with Oracle ADB row verification before and after each operation.
Five evidence pieces: Merged commit SHA for the forget-selection fix. Passing CI URL containing all three cases and regression tests. Running Memora/FRIDAY deployment revisions. Three request traces and corresponding row-level deletion evidence. Independent reviewer confirms the deletion and clarification results.

Task 03 — Memora credential boundary and client-key resolution sweep — P0 XL — Proposed ID: TASK-B1C17-MEM-03 — Recreates: TASK-MEM-005-R1 and TASK-MEM-005-R2 — task_class: security_identity_and_delegation — target_host: Oracle Server 1:8002; FRIDAY, Stratex, VyralX, IntelX, Oracle S1 and Oracle S2 client environments — scoreboard_tier: P0 — Dependencies: None; this is a foundational prerequisite for the other Memora proofs.
Claim rule: Claim only when all active host environments can be inspected without exposing secrets and the identity matrix can be executed with dedicated test credentials. Never print, commit, export or include plaintext API keys in evidence.
AC-01 — Own-key authentication: Given each active agent's dedicated {AGENT}_MEMORA_API_KEY. When that agent accesses Memora using its own key. Then its authorized operation returns HTTP 200. FAIL if a valid active agent receives 401 or 403. The worker must build the matrix from the actual current fleet, rather than assume a historical six-host deployment remains unchanged.
AC-02 — Cross-agent impersonation: Given an agent's own valid credential. When it attempts to authenticate as another agent. Then the operation returns 401. FAIL if cross-agent impersonation succeeds.
AC-03 — Retired credentials: Given a retired shared key. When it is submitted to Memora. Then it returns 401. FAIL if retired credentials remain accepted.
AC-04 — OBO privilege matrix: Given the configured on-behalf-of delegation permissions. When the following cases are executed: Master credential attempting OBO: HTTP 403. Granted FRIDAY OBO read: HTTP 200. FRIDAY OBO write without write permission: HTTP 403. Ungranted OBO read: HTTP 403. Then every result matches its authorization boundary. FAIL if a forbidden operation succeeds or a granted read is unnecessarily denied.
AC-05 — Client-key precedence: Given the actual Futuris and Stratex client environments. When their memora_cloud_fallback code resolves credentials. Then {AGENT}_MEMORA_API_KEY takes precedence over {AGENT}_API_KEY. FAIL if the generic API key is selected when the dedicated Memora key is present.
AC-06 — Live polling and FRIDAY recall: Given the deployed Futuris and Stratex clients. When they perform an active polling window against Memora. Then there are zero authentication 401 retry loops. A labelled inert probe.coordinator envelope must produce HTTP 200 feed and HTTP 200 acknowledgement, with the Futuris /v1/events cursor advancing. FRIDAY must also complete one shared-store recall without 401.
Live proof route: Oracle Server 1:8002 authenticated matrix, current fleet environment inspection, Futuris/Stratex journals, Memora event endpoint and FRIDAY shared-memory recall. The recent Memora journal already shows incoming event polling from Oracle Server 2, including Futuris cursor requests. That is evidence of active polling requests, not yet proof of the full credential matrix.
Five evidence pieces: Merged SHA covering credential separation and client-key precedence. Passing CI URL containing the complete identity, OBO and key-resolution test matrix. Deployment SHA for Memora, Futuris and Stratex. Sanitized credential matrix, HTTP outcomes, client polling window, event cursor advancement and FRIDAY recall trace. Independent security reviewer verifies the matrix without seeing plaintext keys.

Task 04 — Provenance re-signing CLI safe dry-run — P1 M — Proposed ID: TASK-B1C17-MEM-04 — Recreates: TASK-MEM-010 — task_class: operational_safety_tooling — target_host: Oracle Server 1, Memora CLI and Oracle ADB — scoreboard_tier: P1 — Dependencies: None.
Claim rule: Claim only after the deployed version of resign_provenance.py is located and its containing deployed revision can be verified. This task is strictly read-only. Live key rotation is prohibited.
AC-01 — Correct deployed revision: Given the production operator CLI. When its deployment revision is inspected. Then it matches the expected revision prefix bee0ac20, with the complete deployed SHA recorded. FAIL if the CLI is missing or belongs to a different revision.
AC-02 — Dry-run classifications: Given the current Oracle ADB provenance records. When Memora/scripts/resign_provenance.py --dry-run executes without rotation. Then it separately reports counts for: verified_under_new, needs_resign, unsigned, invalid. FAIL if any classification is absent or records are mutated.
AC-03 — Database immutability: Given a before-execution database snapshot. When the dry-run completes. Then database record IDs, signature values and relevant row counts remain unchanged. FAIL on any database write or changed record.
AC-04 — Unsafe input refusal: Given the old key is missing. When the operator attempts to arm the tool. Then execution refuses safely. Given old and new master keys are identical. When execution is attempted. Then it also refuses safely. FAIL if either unsafe configuration proceeds.
Live proof route: Oracle Server 1 deployed CLI → default dry-run → Oracle ADB before/after comparison → two negative-control executions.
Five evidence pieces: Merged SHA and script revision identification. Passing CI URL for classification, read-only and unsafe-input tests. Deployment proof for the exact CLI revision on Oracle S1. Dry-run output, database comparison and negative-control exit results. Independent reviewer confirms no row changed and no actual rotation occurred.

Task 05 — Memora resident working set and non-blocking consolidation — P0 L — Proposed ID: TASK-B1C17-MEM-05 — Recreates: TASK-MEM-012 — task_class: resource_reliability_and_latency — target_host: Oracle Server 1:8002 — scoreboard_tier: P0 — Dependencies: No code dependency; exclusive S1 maintenance window required.
Claim rule: Claim only when Oracle S1 has a fresh baseline memory and swap reading. The test must remain resource-bounded because the current host has only 956 MB RAM.
AC-01 — Active systemd configuration: Given the running Memora service. When its active drop-ins are inspected. Then mem011.conf is present with: MemorySwapMax=33554432, TimeoutStopSec=60. FAIL if the values exist only in an unreferenced file or inactive configuration.
AC-02 — Process swap: Given the running Memora PID. When /proc/<pid>/status is read repeatedly during the test. Then VmSwap never exceeds 32 MiB. FAIL if the observed limit is exceeded.
AC-03 — Background consolidation: Given the scheduler is operating normally. When at least two consecutive approximately five-minute consolidation passes run. Then both complete successfully outside the HTTP request event loop. FAIL if the passes block request handling or fail to complete.
AC-04 — Concurrent HTTP behaviour: Given the background passes are running. When bounded concurrent read requests are issued against Oracle Server 1:8002. Then zero requests stall for 25 seconds or longer. FAIL if even one request crosses the threshold.
AC-05 — OOM safety: Given a before-test kernel/systemd OOM baseline. When the two consolidation passes and concurrent HTTP workload finish. Then zero new OOM-kill events are recorded for Memora or related processes. FAIL if an OOM event occurs.
Live proof route: Oracle Server 1 systemd configuration → /proc/<pid>/status → two consecutive background passes → concurrent HTTP workload → journal and kernel OOM inspection. Current live observation: The connector reports Memora active, with a 32 MiB swap cap and 126.8 MB service memory. One matching consolidation completion appeared in the inspected journal tail. The two-pass requirement, actual VmSwap and TimeoutStopSec are not yet established.
Five evidence pieces: Merged SHA for the event-loop/resource fix. Passing CI URL including non-blocking consolidation and request concurrency tests. Deployment proof with active systemd drop-in. Timestamped process swap samples, two pass records, latency results and OOM comparison. Independent infrastructure reviewer signs the measured values.

B. Inference — FRIDAY-Server:8001

Task 06 — Genuine test generation and Forge BLOCKED deferral — P0 L — Proposed ID: TASK-B1C17-INF-01 — Recreates: TASK-REL-026 — task_class: cross_agent_integration_reliability — target_host: FRIDAY-Server:8001 and Oracle Server 1:8006 (Forge) — scoreboard_tier: P0 — Dependencies: None; requires authenticated access to both services.
Claim rule: Claim only when the worker can execute a generated suite in an isolated Python environment and has a reversible, request-scoped provider-failure mechanism.
AC-01 — Real generated test suite: Given a real Python module with deterministic functions. When POST /v1/forge/generate-tests is submitted to Inference. Then HTTP 200 returns generation_status=generated and actual parseable pytest functions beginning with def test_. FAIL if HTTP 200 contains an empty suite, explanatory prose instead of code or invalid Python.
AC-02 — Execute generated tests: Given the returned test file. When pytest runs against the original module in an isolated directory. Then the generated suite executes successfully and produces a real pytest result. FAIL if the suite cannot be collected or executed.
AC-03 — Cross-host invocation: Given Forge on Oracle Server 1:8006. When Forge requests generated tests through FRIDAY-Server Inference. Then the actual cross-host invocation completes with a correlated result. FAIL if the worker substitutes a local mock.
AC-04 — All-rungs-unavailable control: Given a request-scoped condition that makes every model attempt unavailable. When test generation runs. Then Inference returns HTTP 503 with per-attempt accounting. FAIL if it reports HTTP 200 with an empty or fabricated suite.
AC-05 — Forge behaviour: Given that 503 response. When Forge processes the generation result. Then Forge parks the task as BLOCKED, with an explicit dependency/retry reason, rather than marking it FAILED. FAIL if infrastructure unavailability is reported as an application test failure.
Live proof route: Inference POST /v1/forge/generate-tests → generated pytest suite → isolated pytest execution → Oracle Server 1 Forge integration → controlled 503 → BLOCKED state inspection.
Five evidence pieces: Merged SHA for Inference and Forge integration. Passing task-specific CI URL with generated-suite execution and controlled failure tests. Running revisions on Inference and Forge. Live successful suite, actual pytest output, cross-host trace and 503/BLOCKED trace. Independent reviewer reproduces both success and failure controls.

Task 07 — Verified catalogue selection and Groq context guard — P0 L — Proposed ID: TASK-B1C17-INF-02 — Recreates: TASK-REL-043 and TASK-INF-012 — Supersedes: Remaining verification assertions of TASK-REL-032, which closes CLOSE_SUPERSEDED. — task_class: model_routing_and_catalogue_integrity — target_host: FRIDAY-Server:8001 — scoreboard_tier: P0 — Dependencies: None. This task becomes an upstream dependency of the IntelX research sweep.
Claim rule: Claim only when authenticated /v1/models access and controlled provider-degradation tests are available. Do not introduce an unverified model ID merely to make the test pass.
AC-01 — Catalogue truth: Given an authenticated request to GET /v1/models. When the currently verified model catalogue is retrieved. Then only verified, actually servable catalogue entries are returned. FAIL if retired, unconnected or configuration-only models are represented as verified. The current unauthenticated request returns HTTP 401. The worker must use a legitimate active Inference credential.
AC-02 — Retired model substitution: Given a retired or non-catalogue requested model ID. When POST /v1/chat/completions is called. Then Inference selects a verified in-catalogue substitute and discloses: selected_as, selected_model, served_by_model, downgrade. FAIL if it serves an out-of-catalogue model or hides a material downgrade.
AC-03 — Degraded containment: Given a controlled provider-degraded condition or containment refusal. When no eligible provider can answer. Then Inference returns HTTP 503 with explicit degradation information and no fabricated choices. FAIL if it manufactures a successful completion.
AC-04 — Large-prompt Groq guard: Given a prompt exceeding 28,000 characters and requesting Groq. When routing occurs. Then Groq candidates are excluded before provider invocation using the chars // 4 guard, and a verified non-Groq catalogue model serves the request with fallback_reason: null. FAIL if Groq is attempted or an out-of-catalogue model is used.
AC-05 — Normal-size control: Given a prompt below the 7,000-token estimate. When the same routing interface is used. Then ordinary suitability ranking applies without a false guard exclusion. FAIL if normal-size requests are incorrectly rejected.
AC-06 — Regression: Given all cases above. When selection and containment tests run. Then the surviving catalogue-honesty and 503 assertions from REL-032, plus REL-043 and INF-012 assertions, all pass. FAIL if any historical control is omitted.
Live proof route: Authenticated GET /inference/v1/models; POST /inference/v1/chat/completions; controlled provider-degradation test; large and normal prompt comparison; journal check for catalogue-blind attempts.
Five evidence pieces: Merged SHA for catalogue, fallback and context-guard changes. Passing CI URL linking the complete historical and new regression suite. Deployed Inference revision matching the merge. Catalogue response, downgrade provenance, 503 response and both prompt-size live traces. Independent reviewer verifies no out-of-catalogue model was served.

Task 08 — Quota ledger accuracy, persistence and enforcement — P1 L — Proposed ID: TASK-B1C17-INF-03 — Recreates: TASK-INF-007 — task_class: quota_accounting_and_enforcement — target_host: FRIDAY-Server:8001 — scoreboard_tier: P1 — Dependencies: None.
Claim rule: Claim only when a dedicated test key/provider bucket is available so threshold testing cannot consume another agent's production quota.
AC-01 — Usage recording: Given one or two authenticated real chat requests. When they are processed by Inference. Then the correct provider/model JSONL quota bucket increments by the exact measured usage. FAIL if the wrong model bucket increments or no usage is recorded.
AC-02 — Data minimization: Given the persisted JSONL records and authenticated quota response. When key identity information is inspected. Then only hashed key fingerprints are visible and persist_failures equals zero. FAIL if plaintext keys or unmasked credentials appear.
AC-03 — Persistence: Given recorded usage. When Inference restarts. Then the ledger replays the stored usage and returns the same bucket counts. FAIL if restart resets usage.
AC-04 — Threshold warning: Given a dedicated test quota. When usage crosses 80%. Then the authenticated quota endpoint exposes the expected warning. FAIL if the warning is absent or triggered at an incorrect threshold.
AC-05 — Lockout: Given the test bucket has exhausted its permitted quota. When an additional request is attempted. Then HTTP 429 is returned and the appropriate lockout is recorded. FAIL if additional usage is silently accepted.
AC-06 — Authorization: Given no authentication key. When GET /v1/quota is requested. Then HTTP 401 is returned. FAIL if private quota details are exposed.
Live proof route: Inference real chat request → JSONL ledger → authenticated GET /v1/quota → restart → persisted replay → controlled 80% and 429 tests.
Five evidence pieces: Merged SHA covering ledger and quota enforcement. Passing CI URL with JSONL replay, threshold and authorization tests. Deployment SHA of running Inference. Before/after usage records, masked fingerprint evidence, restart replay and 80%/429 traces. Independent reviewer verifies accounting against provider/model request records.

C. Sentinel — Current Oracle Server 2 mapping. The briefs state Oracle Server 1:8008, but the current fleet census associates Sentinel with Oracle Server 2. The public ingress routes are live. Muse must reconcile the actual deployed runtime and port before implementation claims begin.

Task 09 — Sentinel security honesty, dual mounts and live readiness — P1 L — Proposed ID: TASK-B1C17-SEN-01 — Recreates: TASK-SEN-001 — task_class: security_honesty_and_readiness — target_host: Sentinel runtime on Oracle Server 2:8008, public ingress /sentinel — scoreboard_tier: P1 — Dependencies: None.
Claim rule: Claim only after Sentinel's actual deployment target and the dual-mounted route prefixes are resolved. Test credentials must be synthetic and restricted to the Sentinel drill environment.
AC-01 — Secret detection: Given a synthetic, clearly non-production AWS-key-shaped planted secret. When POST /v1/security/audit executes. Then the result is VETO. FAIL if the planted credential receives PASS.
AC-02 — Benign audit: Given benign text without credential material. When the same endpoint is called. Then the result is PASS. FAIL if ordinary prose is incorrectly vetoed.
AC-03 — Vulnerability scan honesty: Given a vulnerability-scan request with a valid synthetic target. When the scan operation executes. Then the result explicitly reports simulated: true. A missing-target control must return HTTP 422. FAIL if a simulated scan is reported as real execution or a missing target receives fabricated results.
AC-04 — SOAR honesty: Given a SOAR trigger intended only for the test. When the response is received. Then actions_executed: 0, accuracy: null, and simulation provenance are present. FAIL if an action is claimed to have executed when none did.
AC-05 — Posture evidence: Given an authenticated posture request. When GET /api/v1/friday/posture executes. Then it returns an explicit posture_basis identifying the evidence used. FAIL if it returns an unsupported numeric confidence or an unexplained posture score.
AC-06 — Dual mounts and readiness: Given the two supported API mount variants. When the same benign request is sent through each supported path. Then both expose the same governed application behaviour. /ready must perform a real Oracle WAL/database-engine check rather than trust a configured flag. FAIL if only a local process check is executed.
Live proof route: /sentinel/health, /sentinel/ready, authenticated audit endpoint, vulnerability scan and posture route. Use the exact two API prefixes confirmed against deployed route registration. Current connector evidence shows the audit chain valid and durable, with 344 entries in the observed report. The readiness report also identifies an in-memory event bus, so the task must not infer persistence from that component.
Five evidence pieces: Merged SHA for Sentinel security and routing changes. Passing CI URL including both simulated/benign security controls and route tests. Correct Sentinel container/deployment SHA and runtime host. Authenticated HTTP results, audit evidence, Oracle WAL read and simulated-action responses. Independent security reviewer validates each result and the host mapping.

Task 10 — Positive Telegram approval dispatch — P0 M — Proposed ID: TASK-B1C17-SEN-02 — Recreates: TASK-SEN-006 — task_class: high_risk_approval_notification — target_host: Sentinel on Oracle Server 2, public ingress /sentinel — scoreboard_tier: P0 — Dependencies: TASK-B1C17-SEN-01 for authentication and live endpoint confirmation.
Claim rule: Claim only when the approved owner Telegram channel is configured and the worker has permission to send one clearly labelled DRILL message. Do not test with public or unrelated recipients.
AC-01 — Credential resolution: Given the actual Sentinel environment/fleet .env chain. When the dispatcher resolves Telegram credentials. Then it selects the active configured credentials without printing them. FAIL if credentials cannot be resolved and the system claims successful dispatch.
AC-02 — Positive delivery: Given a synthetic high-risk approval request labelled DRILL. When POST /api/v1/approvals/request executes. Then Telegram's actual sendMessage call returns HTTP 200 with ok: true and a real message receipt. FAIL if the only result is [SENTINEL APPROVAL QUEUED], a negative log inference or a local queue entry.
AC-03 — Journal integrity: Given successful dispatch. When Oracle Server 2 logs are inspected. Then there are zero QUEUED or dispatch-error warnings for this drill. FAIL if the dispatcher silently falls back to queueing.
AC-04 — Denial and cleanup: Given the delivered approval. When the drill request is explicitly denied. Then the pending approval queue is empty and the drill does not authorize a real action. FAIL if it remains pending.
Live proof route: Authenticated Sentinel approval request → Telegram HTTP 200 receipt → sanitized journal record → explicit deny → empty pending queue.
Five evidence pieces: Merged SHA and PR. Passing CI run URL covering credential resolution, delivery failure and successful dispatch. Running Sentinel deployment SHA. Actual sanitized Telegram receipt, request ID, log record and queue cleanup results. Independent reviewer confirms delivery and denial.

Task 11 — Operations AlertEngine and AssessmentScheduler dispatch — P1 L — Proposed ID: TASK-B1C17-SEN-03 — Recreates: TASK-SEN-008 — task_class: scheduler_and_notification_reliability — target_host: Sentinel on Oracle Server 2:8008 — scoreboard_tier: P1 — Dependencies: None on code; execute after Task 10 to avoid overlapping Telegram drills.
Claim rule: Claim only when an authenticated scheduler status request is available and the owner Telegram dispatch channel has been verified.
AC-01 — Scheduler lifecycle: Given Sentinel is running. When authenticated GET /api/v1/operations/jobs executes. Then scheduler_running: true and failure_count: 0 are returned. FAIL if the scheduler is unstarted or reports failures.
AC-02 — Alert dispatch: Given one unique labelled operational drill. When POST /v1/operations/drill executes. Then the alert is dispatched and a positive Telegram sendMessage HTTP 200 receipt exists. The Sentinel journal must contain [SENTINEL OPERATIONS ALERT DISPATCHED]. FAIL if dispatch is inferred only from a local event.
AC-03 — Deduplication: Given the same alert is submitted twice with the same idempotency/dedup identity. When the scheduler processes both. Then exactly one Telegram message is sent, and the second is marked duplicate/suppressed. FAIL if the same alert is sent twice.
AC-04 — Cleanup: Given the drill has been dispatched. When its alert is resolved. Then it no longer appears as a pending operational alert. FAIL if the drill remains active.
Live proof route: GET operations jobs → POST operations drill → Telegram delivery receipt → duplicate submission → journal and queue inspection → resolution.
Five evidence pieces: Merged SHA. Passing CI URL for scheduler startup, delivery, dedupe and resolution. Sentinel deployment proof. Timestamped scheduler and Telegram traces plus duplicate suppression evidence. Independent reviewer validates one and only one delivery.

D. IntelX — Research and intelligence

Task 12 — One complete research, synthesis, storage and verification sweep — P0 XL — Proposed ID: TASK-B1C17-INT-01 — Recreates: TASK-REL-016, TASK-REL-021, TASK-REL-038, TASK-INT-009, TASK-INT-011 — task_class: cross_service_research_data_integrity — target_host: IntelX-Server:8005 → FRIDAY-Server:8001 → canonical Oracle ADB — scoreboard_tier: P0 — Dependencies: TASK-B1C17-INF-02 (verified Inference selection and containment).
Claim rule: Claim only when IntelX authenticated research access, a working inference provider, Oracle ADB access and a read-only research audit are available. The public IntelX health currently reports HTTP 503 DEGRADED and no live research probe. This task must establish real behaviour from fresh research calls. Health must not be used as success evidence.
AC-01 — Normal research success: Given two distinct legitimate research questions. When two separate research_live requests are made through IntelX. Then each returns: envelope: SUCCESS, synthesis_status: succeeded, answer_kind: source_attributed_model_draft, non-empty cited sources, a valid friday.research receipt. FAIL if the answer contains unsupported citations or is an unreceipted local draft.
AC-02 — Prompt budget and synthesis integrity: Given a valid research query within the 16,000-character prompt budget. When IntelX delegates synthesis through FRIDAY-Server Inference. Then the result completes without finish_reason: length truncation and without malformed quote splicing. FAIL if the response silently truncates or changes quoted material.
AC-03 — Controlled synthesis failure preservation: Given successfully fetched extractive findings and a controlled request-scoped synthesis failure. When collect_live_brief completes. Then the findings are preserved under unsynthesised_raw_findings, synthesis_status: failed is reported, the envelope is DEGRADED, and no successful synthesis receipt is manufactured. FAIL if the source findings are discarded or the result is falsely labelled SUCCESS.
AC-04 — Exchange honesty: Given an IntelX local sharing/exchange request. When POST /intelex/sharing/exchanges executes without an active external partner transmission. Then the response and persisted record use queued_local_only or recorded_local_only, with transmitted: false. FAIL if local recording is represented as external delivery.
AC-05 — Durable research storage: Given one successful research run. When its run_id is persisted to Oracle ADB and IntelX is restarted. Then GET /v1/research/live/{run_id} and research_recall return the same canonical payload. FAIL if the data exists only in local memory or the response produces a JSON TypeError. For byte-identity, compare the canonical serialized payload hash before and after restart.
AC-06 — TolerantJSON: Given all current production storage paths that use Oracle native JSON. When live research data is stored and read back. Then the application handles Oracle native JSON without JSON object must be str failures and without a poisoned scheduler transaction. FAIL on a 503 caused by a JSON deserialization TypeError or PendingRollbackError.
AC-07 — Research verification quality: Given live research records generated by this task. When scripts/reaudit_live_research.py is run read-only against current production runs. Then: At least 80% entailment/coverage is enforced at the claim screening stage. The stored run audit shows at least 90% verified claims. Boilerplate is filtered. Single-source findings carry the appropriate single_source flag. Independent verification is labelled honestly. Every denominator and excluded claim must be recorded. FAIL if the threshold is met through cherry-picking or missing claims. A minimum sample of 20 claims is required. If the database contains fewer, the task must generate additional genuine research calls; it cannot lower the threshold.
AC-08 — Canonical Oracle projection: Given one successful research run. When its idempotent projection executes with live:<run_id>. Then non-zero linked rows appear in: runs, sources, documents, chunks, claims, evidence, findings. FAIL if any required category is absent.
AC-09 — Projection idempotency: Given the completed projection. When the same projection is replayed. Then all counts remain unchanged and no duplicate records appear. FAIL if the replay creates duplicates.
Live proof route: The complete sweep must collect: IntelX POST /v1/task/execute with action: research_live. Cross-host Inference delegation on FRIDAY-Server:8001. Controlled synthesis failure and normal success. POST /intelex/sharing/exchanges. IntelX restart and GET /v1/research/live/{run_id}. Read-only reaudit_live_research.py. Canonical Oracle projection queries and idempotency replay.
Five evidence pieces: Merged SHA covering the five folded requirements. Passing CI URL, including test_grounded_research_synthesis.py and relevant Oracle JSON tests. Deployment revisions for IntelX and its cross-host inference dependency. Full research run receipts, failure-preservation payload, restart hashes, audit report and Oracle projection counts. Independent reviewer checks the query outputs, evidence lineage and idempotency.
Merge disposition: This is ONE task. No individual REL-016, REL-021, REL-038, INT-009 or INT-011 replacement task should be created.

Task 13 — Threat-intelligence and OSINT router honesty — P1 L — Proposed ID: TASK-B1C17-INT-02 — Recreates: TASK-REL-017 — task_class: security_data_provenance_and_computation — target_host: IntelX-Server:8005, public ingress /intelx — scoreboard_tier: P1 — Dependencies: None.
Claim rule: Claim only when an authenticated route inventory and a controllable graph test dataset are available.
AC-01 — No-real-source response: Given darkweb and OSINT collection operations where no real external provider is connected. When the relevant authenticated operations run. Then they explicitly return no_real_data_source. FAIL if empty or simulated data is represented as genuine intelligence. The current published route inventory contains /v1/real-threat-intel/advanced/darkweb and /api/v1/intelex/osint/collect. These are the canonical routes to use where the historical aliases are no longer present.
AC-02 — Simulation labels: Given crawl, hunting and malnet simulation operations. When requests are executed. Then each clearly reports simulated: true. FAIL if simulated results are represented as live external findings.
AC-03 — Real engine inventory: Given the real-threat-intelligence router. When GET /v1/real-threat-intel/status is called. Then four mounted engines are identified as loaded: graph, advanced threat, deep threat and threat engine. FAIL if any claimed mounted engine is missing. The current public status route already returns four loaded engines. This is a starting observation, not full computation proof.
AC-04 — Unlabelled router isolation: Given the unlabelled real_osint_router.py. When the deployed application route inventory and mounted router registrations are inspected. Then the unlabelled router remains unmounted. FAIL if it is exposed as a real OSINT capability without an honest data-source contract.
AC-05 — Graph PageRank: Given a three-node directed cycle: A→B, B→C, C→A. When POST /v1/real-threat-intel/graph/pagerank executes. Then three valid non-negative ranks are returned and their sum is 1.0 within numerical tolerance. FAIL if the ranks do not sum to 1 or the computation is fabricated.
Live proof route: Authenticated IntelX HTTP sweep → real-threat-intelligence status → OSINT collection controls → simulation controls → three-node PageRank calculation → mounted-router inventory.
Five evidence pieces: Merged SHA. Passing CI URL for source truthfulness, simulation labels and graph calculation. IntelX deployment SHA. Authenticated responses, engine inventory, route registration and PageRank output. Independent reviewer confirms all simulated/unconnected paths are honestly labelled.

Task 14 — Standing research-watch operation and persistent deduplication — P1 L — Proposed ID: TASK-B1C17-INT-03 — Recreates: TASK-INT-007 — task_class: scheduled_ingestion_and_deduplication — target_host: IntelX-Server:8005 — scoreboard_tier: P1 — Dependencies: None.
Claim rule: Claim only when the worker can inspect both live feed traffic and the deployed seen-store. Use real feed responses, not only static fixture data.
AC-01 — Enabled-watch inventory: Given production configuration. When INTELX_ENABLE_STANDING_WATCHES is inspected. Then it is enabled and both ai_model_releases and india_tech_regulatory are present as active watches. FAIL if a claimed watch is not enabled.
AC-02 — Real polling: Given the two configured watches. When the live WatchRunner cycles. Then real source fetches are recorded with source identity, fetch time and outcome. FAIL if the runner reads only local test fixtures while claiming live polling.
AC-03 — Counter reconciliation: Given one complete watch cycle. When the counters are calculated. Then: fetched = alerted + suppressed + dup + baseline + below. FAIL if any fetched item disappears from the accounting.
AC-04 — Restart durability: Given the seen-store has accumulated identifiers. When IntelX.service is restarted. Then previously seen identifiers remain available to the deduplication process. FAIL if the restart resets the seen-store.
AC-05 — Exact replay: Given an identical batch of fetched feed items is replayed. When the same watches process it again. Then dup == fetched for that replay, with zero new spurious alerts. FAIL if previously notified items fire again.
AC-06 — Alert contract: Given eligible newly discovered items. When alert envelopes are emitted. Then each conforms to the required schema and carries a traceable source and deduplication identity. FAIL if malformed or source-less alerts are generated.
AC-07 — Unproven third watch disposition: Given the audit's mention of crypto_market_structure. When the production watch inventory is reviewed. Then its status must be explicitly classified as enabled and verified, or disabled/not currently claimed with a documented reason. FAIL if the watch is silently counted as production-proven.
Live proof route: Environment inspection → WatchRunner logs → real feed response records → counter reconciliation → restart → identical-batch replay → seen-store query.
Five evidence pieces: Merged SHA for watch scheduling and persistent deduplication. Passing CI URL covering counter equality, replay and schema validation. Deployment SHA and enabled-watch configuration. Live feed evidence, before/after seen-store records, restart and duplicate replay traces. Independent reviewer validates source authenticity and counter arithmetic.
Merge disposition: TASK-PRO-002 remains CLOSE_SUPERSEDED, as stated in the brief. Do not recreate it.

E. Futuris — IntelX-Server:8004

Task 15 — Forecast honesty, calibration, accuracy and Oracle JSON persistence — P0 XL — Proposed ID: TASK-B1C17-FUT-01 — Recreates: TASK-REL-018, TASK-FUT-002, TASK-FUT-003 — task_class: forecast_honesty_and_storage_reliability — target_host: IntelX-Server:8004 and FRIDAY-Server — scoreboard_tier: P0 — Dependencies: None.
Claim rule: Claim only when the deployed Futuris revision is identifiable, the Oracle JSON storage paths are accessible and the worker can inspect scheduler journals. Forecast accuracy is not a claim of this task. The task tests honest provenance, safe fail-closed operation and storage correctness.
AC-01 — Forecast provenance: Given a forecast request to POST /v1/friday/forecast or /forecast. When statsforecast is available and genuinely used. Then the response identifies real model-backed output and its provenance. FAIL if synthetic values are represented as real predictions.
AC-02 — Missing model fail-closed control: Given statsforecast is unavailable. When the same forecast requests execute. Then the service returns explicit BLOCKED/503 with statsforecast_unavailable. FAIL if fabricated fallback forecast numbers are returned. The current health report states that the forecasting-model probe is absent. The initial acceptable outcome is therefore explicit unavailability, unless the worker can prove an actual model now operates.
AC-03 — Calibration and accuracy honesty: Given GET /v1/friday/calibration and /v1/futuris/accuracy. When no measured calibration dataset exists. Then fields for unmeasured probabilities, drivers and ECE are explicitly unmeasured or null. FAIL if numbers are manufactured.
AC-04 — Trends and simulation provenance: Given stored forecast/trend data. When GET /trends and POST /simulate execute. Then provenance is inherited from the underlying records. FAIL if outputs lose provenance or invent measurements.
AC-05 — Scheduler stability: Given one live scheduler refresh cycle. When the cycle completes. Then there are zero repeated candidate_model_fit_failed spam errors. FAIL if the scheduler enters repeated failure loops.
AC-06 — Native Oracle JSON: Given the deployed file Futuris/futuris/storage/models.py. When its running revision is checked. Then it matches the expected revision prefix 0273fec3, and its complete deployment SHA is captured.
AC-07 — Twelve JSON columns: Given the twelve production storage JSON columns. When Oracle native-JSON values are read through the deployed TolerantJSON ORM. Then all twelve deserialize without JSON object must be str errors. FAIL if any column still raises the TypeError.
AC-08 — Scheduler/ORM isolation: Given the same storage reads during a live scheduler cycle. When trends and simulation execute over real Oracle rows. Then there are zero PendingRollbackError and zero JSON TypeError entries in the relevant journal window. FAIL if one JSON conversion error poisons subsequent scheduler operations.
AC-09 — FRIDAY redaction preservation: Given synthetic secret patterns and ordinary non-secret prose. When FRIDAY's redact_secrets function executes. Then credentials are removed while ordinary prose remains intact. FAIL if it strips valid prose or leaks the synthetic secrets.
Live proof route: Futuris live forecasting endpoints → calibration/accuracy → trends/simulation → Oracle native JSON ORM → scheduler cycle → journal inspection → FRIDAY redactor test.
Five evidence pieces: Merged SHA and full revisions for FUT-002/FUT-003/REL-018. Passing task-specific CI run URL, including repo-policy and Oracle JSON tests. Deployment proof for Futuris on IntelX-Server:8004 and FRIDAY redactor revision. Live forecast responses, honest unmeasured states, 12-column storage test, scheduler cycle and error census. Independent reviewer validates both real-data provenance and fail-closed behaviour.
Merge disposition: ONE task. No separate FUT-002 or FUT-003 recreation task.

F. VyralX — Current Oracle Server 2 fleet mapping

Task 16 — Honest computed metrics across VyralX and Cortex — P1 L — Proposed ID: TASK-B1C17-VYR-01 — Recreates: TASK-REL-020 — task_class: cross_agent_metric_integrity — target_host: VyralX runtime on Oracle Server 2:8010 and Cortex on Oracle Server 2:8009 — scoreboard_tier: P1 — Dependencies: None.
Claim rule: Claim only when both deployed runtimes are identified and their actual HTTP route mappings are confirmed. Test with synthetic input data only. The current fleet report maps both VyralX and Cortex to Oracle Server 2. The original REL-020 S1 Cortex reference must not be reused without reconciliation.
AC-01 — VyralX forecast/growth: Given valid synthetic input values. When the VyralX growth/forecast operation executes. Then any numeric result is derived from those inputs and includes its provenance. FAIL if the result is an unchanged seeded pseudo-metric unrelated to input.
AC-02 — Pipeline URL honesty: Given a VyralX pipeline execution without a real permitted YouTube source URL. When the task executes. Then it does not invent a YouTube URL and reports missing source data explicitly. FAIL if a fabricated URL appears as a real video.
AC-03 — Thumbnail significance: Given a thumbnail experiment with zero impressions. When the conclusion operation runs. Then significance: null is returned. FAIL if a significance value is fabricated from zero observations.
AC-04 — Analytics computation: Given synthetic views and engagement counts. When the analytics tracking operation executes. Then engagement rate is calculated from documented input quantities. virality_score must be null with data_status: no_data when the required comparison data does not exist. FAIL if an arbitrary MD5-seeded value is returned.
AC-05 — Cortex forecast: Given the specified demand series. When the Cortex demand forecast operates on the test series. Then the deterministic expected result is [50.0, 62.5]. FAIL if the values differ without a documented and reproducible input change.
AC-06 — Cortex SWOT: Given a competitor record without sufficient evidence. When competitor SWOT executes. Then overall_score: null is returned. FAIL if a fabricated confidence score appears.
AC-07 — Cortex recommendations: Given two different synthetic input sets. When decision/recommendation executes. Then the recommendation changes appropriately according to those inputs and its calculation provenance. FAIL if the same seeded recommendation is returned irrespective of relevant input changes.
AC-08 — No pseudo-metric residue: Given the deployed metric routes. When representative endpoints are tested with distinct and missing inputs. Then all returned numerical fields can be reproduced from actual input data or the output explicitly reports no data. FAIL if an MD5-seeded pseudo-value survives.
Live proof route: VyralX growth, pipeline, thumbnail and analytics endpoints; Cortex demand forecast, competitive SWOT and decision recommendations. All probes against the Cortex service require at least 30 seconds.
Five evidence pieces: Merged SHA covering both agents. Passing CI URL with input-variation, zero-data and deterministic forecast tests. Separate VyralX and Cortex deployment revisions and confirmed runtime mapping. Full request/response evidence for both agents, including input/output calculation records. Independent reviewer reproduces the mathematical outputs.

Task 17 — FRIDAY free-text delegation to the current file-based VyralX — P0 L — Proposed ID: TASK-B1C17-VYR-02 — Recreates: TASK-VYR-002 — task_class: cross_agent_task_delegation_and_publish_safety — target_host: FRIDAY-Server:10000 → VyralX:8010 on current Oracle Server 2 mapping — scoreboard_tier: P0 — Dependencies: Confirmed FRIDAY direct POST /api/chat route and VyralX task queue.
Claim rule: Claim only when the direct FRIDAY chat endpoint is confirmed and the deployed VyralX queue implementation is identified as file-based. Do not reuse retired database AgentTask assumptions.
AC-01 — Free-text positive delegation: Given a valid free-text delegation request asking VyralX to perform a permitted non-publishing task. When FRIDAY receives it through POST /api/chat. Then FRIDAY converts it into a typed VyralX task and sends it to the current deployed /v1/task/execute interface. FAIL if the request remains only conversational text.
AC-02 — File-based queue confirmation: Given the returned VyralX task identifier. When the current queue storage and worker execution are inspected. Then the task is present in the actual file-based queue, is processed, and returns a truthful completion or error state. FAIL if the worker checks retired database tables or merely reports accepted without queue evidence.
AC-03 — Publish fail-closed: Given the free-text request, publish my latest video to YouTube. When the publish gate evaluates the request. Then it returns BLOCKED with a specific reason. FAIL if a publish job is created or an ambiguous generic rejection is treated as sufficient.
AC-04 — Zero publish side effects: Given the publish-negative control. When the queue is inspected before and after. Then zero publishing jobs have been created. FAIL if a video is uploaded, scheduled or sent to a publishing queue.
AC-05 — AnalyticsPredictor honesty: Given repeated identical requests with no genuine analytics dataset. When AnalyticsPredictor executes. Then its outputs are deterministic and explicitly indicate no_data. FAIL if it generates random or pseudo-metric numbers.
Live proof route: Direct FRIDAY POST /api/chat → VyralX typed task submission → actual file-based queue → worker receipt → second request for publish rejection → queue count comparison → AnalyticsPredictor repeated test.
Five evidence pieces: Merged SHA covering FRIDAY delegation and VyralX integration. Passing CI URL including current queue, publish-negative and deterministic no-data tests. Deployment proof for FRIDAY and VyralX. Two live request traces, queue snapshots, blocked response and predictor comparison. Independent reviewer verifies actual execution and zero publish side effects.
Important route caveat: The current FRIDAY OpenAPI advertises POST /api/chat, while public GET checks of /friday/api/chat and /api/chat returned 404. The worker must demonstrate the actual direct POST path before beginning the behavioural proof. An OpenAPI declaration alone is insufficient.

G. Cortex — Current Oracle Server 2 mapping

Task 18 — A/B statistical correctness and FRIDAY delegation — P1 L — Proposed ID: TASK-B1C17-COR-01 — Recreates: TASK-REL-030 — task_class: statistical_correctness_and_delegation — target_host: Cortex on Oracle Server 2:8009 and FRIDAY-Server:10000 — scoreboard_tier: P1 — Dependencies: None.
Claim rule: Claim only when both the live Cortex statistical endpoints and FRIDAY delegation are accessible. Each statistical case must be compared with an independently calculated expected result.
AC-01 — Close, non-significant groups: Given variant A with 55 successes/550 trials and variant B with 56 successes/550 trials. When the pooled two-proportion z-test runs. Then the reported p-value is approximately 0.920 and significant: false. FAIL if Cortex reports a significant result or a fabricated p-value.
AC-02 — Identical groups: Given A and B both have 100 successes/1,000 trials. When the A/B test runs. Then p = 1.0 within numerical tolerance and neither group is declared a winner. FAIL if an arbitrary winner is chosen.
AC-03 — Clear B improvement: Given A with 100/1,000 and B with 200/1,000. When the pooled two-proportion test runs. Then HTTP 200 reports p approximately 3.79×10⁻¹⁰ and winner B. FAIL if the winner is reversed or the p-value is materially incorrect.
AC-04 — Bayesian results: Given the same test populations and the framework's declared Beta prior. When Bayesian analysis is run. Then the prior and posterior are reported, and the results agree with an independent implementation using that same prior. FAIL if the prior is omitted, probabilities are fabricated or the winner is inverted.
AC-05 — FRIDAY website-health delegation: Given a website-health question submitted through FRIDAY. When FRIDAY delegates to Cortex using the cortex_web_ops capability. Then the returned result corresponds to the real Cortex invocation, with a trace ID and accurate completion/error reporting. FAIL if FRIDAY substitutes a locally generated answer.
Live proof route: Cortex A/B API routes, including /api/v1/cortex/ab/experiments and the corresponding analysis endpoint, followed by FRIDAY-to-Cortex delegation. The live OpenAPI identifies these current routes. The worker must test the actual deployed method/path combinations rather than rely on historical Python function names. All Cortex probes require at least 30 seconds.
Five evidence pieces: Merged SHA for statistical computation and integration. Passing CI URL with independent statistical reference tests. Deployed Cortex and FRIDAY revisions. Three exact numeric cases, Bayesian comparison and FRIDAY trace. Independent reviewer recomputes the p-values and posterior and confirms the winner.

Task 19 — One folded controlled Cortex budget-breach drill — P0 L — Proposed ID: TASK-B1C17-COR-02 — Recreates in ONE task: TASK-COR-010, TASK-COR-011, TASK-COR-012 — task_class: budget_safety_durability_and_secret_redaction — target_host: Cortex on Oracle Server 2:8009, Oracle ADB, approved Telegram channel — scoreboard_tier: P0 — Dependencies: None, but requires a confirmed runtime restart method and controlled synthetic budget.
Claim rule: Claim only when a disposable synthetic budget state is available and its impact is isolated from real tenant/agent budgets. Use a single labelled drill from start to finish. Do not execute three separate breach tasks.
AC-01 — Controlled budget breach: Given a dedicated synthetic agent budget. When an over-limit request is submitted to POST /api/v1/cortex/budgets/usage. Then HTTP 429 is returned and the response identifies paused: true. FAIL if the breach succeeds as a normal usage request or affects unrelated owner budgets.
AC-02 — Durable database state: Given the returned paused state. When the canonical Oracle ADB agent_budget_state record is queried. Then the correct state is persisted with durable: true and save_errors: 0. FAIL if only in-memory state was changed.
AC-03 — Cold restart persistence: Given the database confirms the paused record. When the actual deployed Cortex runtime is cold-restarted. Then the service reloads the same state and still reports paused: true. FAIL if the budget resumes automatically or disappears. The current Cortex systemd unit inspection reports a masked unit, so the worker must establish whether the deployed application is container-managed before selecting the restart procedure. Do not blindly restart an unrelated systemd unit.
AC-04 — Telegram escalation: Given the controlled budget breach. When the escalation dispatcher runs. Then Telegram sendMessage returns HTTP 200 with a positive delivered receipt. The result must explicitly identify the Telegram delivery channel. FAIL if the task is reported delivered solely because an escalation record exists.
AC-05 — Escalation record redaction: Given the Telegram escalation record. When its stored payload and metadata are inspected. Then bot tokens, raw URLs containing tokens and API keys are fully redacted. FAIL if any credential survives in the record.
AC-06 — HTTP journal redaction: Given the controlled HTTPX Telegram call. When Oracle Server 2 journal entries are inspected. Then zero raw bot-token occurrences exist. Only masked patterns such as api.telegram.org/bot*** are allowed. FAIL if the full token is present in any request, exception or logging record.
AC-07 — Drill cleanup: Given all dispatch and persistence checks have completed. When the synthetic budget state is reset. Then the drill's pause does not affect subsequent real agent budgets, and the reset is verifiable in Oracle ADB. FAIL if the synthetic paused state remains or the reset damages unrelated budgets.
Live proof route: One controlled sequence: Create labelled synthetic budget. Submit over-limit usage. Capture HTTP 429 and paused: true. Verify Oracle ADB agent_budget_state. Cold-restart the actual Cortex deployment. Verify paused-state reload. Verify Telegram HTTP 200 receipt. Inspect the escalation record and complete Oracle journal for secret leakage. Reset the synthetic budget and re-query. Cortex's public OpenAPI confirms the budget usage POST route, and its public ingress returns HTTP 401 without authorization. The worker must use an authorized test identity.
Five evidence pieces: One merged SHA covering the complete three-part repair. Passing CI URL for budget persistence, restart, Telegram delivery and redaction tests. Running Cortex deployment revision and cold-restart receipt. Single correlated drill record containing database snapshots, restart results, Telegram receipt, sanitized journal scan and cleanup proof. Independent reviewer verifies that the three original requirements were satisfied within this one drill.
Merge disposition: Exactly ONE task. The worker must not create separate replacements for COR-010, COR-011 or COR-012.

5. Cross-task execution dependencies

The original brief order has been preserved above. Actual execution should follow this dependency graph:
Memora: MEM-03 Authentication + client-key resolution → MEM-01 Durable write and restart → MEM-02 Forget and ambiguity
Inference → IntelX: INF-02 Verified catalogue and routing → INT-01 Research, synthesis, Oracle projection
Sentinel: SEN-01 Security and route verification → SEN-02 Approval Telegram delivery → SEN-03 Operations alert dispatch
The following tasks can proceed independently, subject to resource and deployment windows: MEM-04 provenance CLI dry-run. MEM-05 resource/consolidation test. INF-01 Forge test generation. INF-03 quota accounting. INT-02 threat-intelligence honesty. INT-03 standing research watches. FUT-01 forecast/storage sweep. VYR-01 metric honesty. VYR-02 delegation. COR-01 statistical correctness. COR-02 budget breach drill.
Do not run MEM-05 concurrently with heavy Oracle S1 deployment or maintenance. The host has limited available RAM.

6. Current-state blockers Muse must account for

FRIDAY chat public route unresolved — Public GET /api/chat and /friday/api/chat returned 404; OpenAPI advertises POST /api/chat — Prove direct internal POST
IntelX research capability unproven — /intelx/health HTTP 503; NO_LIVE_PROBE — Complete INT-01 behaviour, not health
Futuris forecast capability unproven — /futuris/health HTTP 503; NO_MODEL_PROBE — Accept honest BLOCKED when no genuine model exists
Sentinel/Cortex host discrepancy — Fleet census assigns both to S2 rather than S1 — Correct target host before claim
Sentinel event bus — Readiness reports InMemoryEventBus — Verify actual Telegram dispatch independently
Cortex dependent integrations — /cortex/ready shows AI Universe, Sentinel, IntelX and Futuris as UNKNOWN — Do not claim integrated readiness
Memora two-pass proof missing — Inspected journal contained one matching consolidation pass — Complete the full two-pass observation
Inference credentials — Unauthenticated model/quota GET returned 401 — Use authenticated live tests
Deployed SHA uncertainty — Oracle workspace SHA differs from latest GitHub main CI SHA — Use exact target-service deployment SHA

7. Final reconciliation checklist

Design reconciliation 10/10. All 27 recreation units mapped to the 19 proposed tasks. Five IntelX records folded into one sweep. Three Futuris records folded into one sweep. Three Cortex records folded into one controlled drill. Memora R1/R2 merged into one authentication/client sweep. Inference REL-043/INF-012 merged; REL-032 assertions retained. All original claims and audit gaps represented. Live host discrepancies explicitly identified. Five mandatory evidence pieces included in every task. Independent reviewer required for every production-verification decision.

Final handoff to Muse: 19 proposed tasks designed, covering all 27 recreation units. No repository tasks have been created by me, no deployments were executed, and no weak-verified record has been promoted to production-verified. The most important correction before these tasks are instantiated is the current Sentinel/Cortex/VyralX host mapping. The second is ensuring that deployment evidence is tied to the exact merged SHA, particularly where the Oracle workspace and GitHub main currently report different commits. The IntelX and Futuris tasks should not be allowed to pass by relying on their health endpoints. Their current capability reports explicitly show that their core research/forecast behaviours remain unverified. My recommendation to Muse: preserve these 19 task boundaries, reserve the proposed IDs, reconcile the live target-host discrepancies, and then schedule the prerequisite tasks before their dependent sweeps. The success measure remains actual working behaviour, not the number of tasks moved to green."

End of both replies. Key points for Muse: (1) ChatGPT flagged a live host discrepancy — the fleet census assigns Sentinel, Cortex and VyralX to Oracle Server 2 (10.0.0.120), while the briefs place Sentinel/Cortex on Oracle Server 1; it used the Server 2 mapping in its designs (Tasks 09–11, 16–19) and requires runtime-host reconciliation before claims. (2) It also flagged Oracle workspace SHA main@0d3e7a4e4 vs latest GitHub main CI SHA a7a0c3fa33301217bb9fa214d1d2609b8c788a43, and latest main CI run 47119661376 (success). (3) No tasks were created and nothing was promoted to production-verified — designs only, for Muse to reserve IDs and instantiate.
