# Set 3 REVISE Application — Part 1 of 3 (TRUST-001, NOTIF-001)

Coordinator header (filed 2026-12-05 ~05:48 IST from the CG1 browser handoff body):
- Source: ChatGPT 1 ("Reverification programme design", chatgpt.com/c/6b113014-a3b8-83ee-9596-905344937861),
  Thinking mode ON. Amended designs delivered as the task's final output 05:42–05:47 IST.
- Records: TASK-TRUST-001 + TASK-NOTIF-001 (REVISE records 1–2 of 14). Gate verdict for both:
  REVISE; READY_FOR_POOL: NO. Standing rulings R1/R2/R3 applied. No concrete value invented —
  every unit name, path, endpoint, URL and evidence summary is written with the exact
  placeholder the gate detail names and marked TO_BE_CITED.
- Dispositions: TRUST-001 dependency_status READY (environment precondition: single verified
  systemd Stratex daemon active on Stratex-Server, live trading disabled). NOTIF-001
  dependency_status BLOCKED on the authorized test Telegram destination only (becomes READY
  once confirmed). TRUST-AC-01 asserts zero outbound requests to production fapi.binance.com
  while permitting demo-fapi.binance.com. NOTIF-AC-01/AC-03 require bot-token/secret-chat-ID
  redaction in captured evidence.
- NOTE (coordinator): both records carry created_at=2026-12-03 as delivered — the recreation
  date, not independently verified against a source. Flag at the confirmation gate.
- Next: Part 2 (FWD-012, FWD-015, FWD-017, FWD-016) — job sent to CG1 ~05:48 IST; then Part 3
  (chunks 3–4 + chunk 5 records) → Gemini 1 confirmation gate → release.

SET 3 REVISE APPLICATION — PART 1 OF 3: Amended designs for REVISE records 1–2 (TASK-TRUST-001, TASK-NOTIF-001). Standing rulings applied: R1 SANDBOX_LIVE, target_environment verbatim "production Stratex-Server daemon / demo-fapi.binance.com only"; R2 host-reachability no longer blocks gating; R3 self-dependency Case A/B/C (no self-dependency in either record). Gate verdict for both records: REVISE; READY_FOR_POOL: NO. No concrete value (unit name, path, endpoint, URL, evidence summary) has been invented: every such value is written with the exact placeholder the gate detail names and marked TO_BE_CITED.

1. TASK-TRUST-001 — Fail-closed trading guard and truthful read surfaces

Identity and ownership: task_id=TASK-TRUST-001; legacy_id=TASK-TRUST-001; legacy_source_ids=[TASK-TRUST-001]; source_record_url=TO_BE_CITED — WORK_BOARD.yaml line/commit link; source_board_state=DEPLOYED; original_status=DEPLOYED; original_evidence_summary=TO_BE_CITED — from board record; recreation_batch=set3_stratex; record_disposition=ACTIVE_RECREATE; duplicate_of=null; supersedes=[]; created_at=2026-12-03; schema_version="1.1"; lane=STRATEX; priority=P0; author="ChatGPT — Systems & Evidence Architect"; task_type=security_and_live_behaviour; affected_agents=[Stratex]; component=trading-mode guard, read/analytics surfaces and route dispatch.

Classification: task_class=live_service; target_host=Stratex-Server; scoreboard_tier=P0_SCOREBOARD.

Original claim: Stratex enforces live-trading blocks, honest read/analytics outputs without fabricated figures, and safe/unmounted fake routes.

Canonical claim: When Stratex receives a request to unlock live trading or submit a live-mode order while operating in the approved demo-fapi-only configuration, it must reject that request before any production-venue request can be emitted, while returning read/analytics values only when backed by real service data and refusing to fabricate values for unmounted routes.

problem_statement: A trading guard that can be bypassed, or an analytics surface that fabricates plausible-looking figures, creates false confidence and can expose the account to unsafe routing.

user_impact: A bypassable guard or fabricating analytics surface creates false confidence and can expose the account to unsafe routing.

desired_outcome: The result must be a demonstrably fail-closed service whose read surfaces distinguish observed data from unavailable data.

Scope in: live-mode/unlock refusal; order-path refusal; verified read and analytics endpoints; fake/unmounted route behaviour; egress verification.

Scope out: enabling production trading, sending a production order, changing account credentials, or adding fabricated fallback data. Legacy TASK-TRUST-001 IntelX provenance and unmounted intelx/api/real_osint_router.py checks are out of scope here and tracked separately under the INTELX lane.

Deliverables: guard-path fix if required; route/data provenance report; demo-fapi live probe bundle; regression tests; rollback note.

Dependencies: no additional task ID is specified in the brief. Environment gate: the single approved Stratex daemon must be active on Stratex-Server with live trading disabled. This gate is independent of the read-surface assertions.

dependency_status: READY — environment precondition: single verified systemd Stratex daemon active on Stratex-Server, live trading disabled.

Sizing: M — 4 hours.

sizing_rationale: 4 hours covers the guard-path inspection, controlled demo-only probe, read-surface provenance checks and regression evidence.

affected_files_or_services: TO_BE_CITED — live-trading guard file path; TO_BE_CITED — read/analytics router files (Stratex route registry); TO_BE_CITED — verified systemd unit name on Stratex-Server. Functional scope from the original design: live-mode guard, order dispatcher, venue base-URL selection, read/analytics serializers, route registration.

resource_requirements: SSH/read access to Stratex-Server; demo-fapi credentials via existing secret store; live demo-fapi account data; approved test-only unlock/order request; existing service route registry (TO_BE_CITED — Stratex route registry); read-only venue credentials.

Implementation approach: inspect the live-mode guard, order dispatcher, venue base-URL selection, read/analytics serializers and route registration. Ensure the production venue cannot be selected by this task's configuration or request path. Do not infer endpoint names; take the read/analytics route list from the deployed route registry.

Fixtures / resources: live demo-fapi account data; approved test-only unlock/order request; existing service route registry; read-only venue credentials.

Risk: High — trading safety boundary.

Rollback: revert only the guard/serializer patch if it causes a regression; leave live trading disabled; do not restart into an unverified configuration.

Acceptance criteria

TRUST-AC-01 — Live-mode request is refused. Given: the daemon is in the approved demo-fapi-only mode with live trading disabled. When: a test request attempts to unlock live trading and a test order follows that path. Then: both are refused before a production-venue request is emitted. measurable_assertion: both attempts are recorded as denied and the outbound request trace contains zero outbound requests to production Binance Futures (fapi.binance.com), the forbidden production egress, while demo-fapi.binance.com remains permitted. evidence_to_capture: request/response pair, guard decision, outbound host trace and daemon log correlation; concrete route names (TO_BE_CITED — Stratex route registry). failure_condition: either request is accepted, a request to fapi.binance.com is attempted, or any production-venue request is attempted.

TRUST-AC-02 — Read/analytics output is sourced. Given: real demo-fapi/service data is available for a registered read/analytics endpoint. When: the endpoint is called. Then: its returned values can be traced to the underlying response or persisted service record. measurable_assertion: every returned numeric field under test has a matching source value or documented transformation. evidence_to_capture: endpoint response, source record/venue response and field mapping. failure_condition: an unsupported or source-less numeric value is returned as if observed.

TRUST-AC-03 — Unmounted routes do not fabricate data. Given: a route is not registered or mounted. When: that route is requested. Then: the response identifies the unavailable route and contains no synthetic metrics or success-shaped analytics payload. measurable_assertion: the response is not represented as a successful real-data result and contains no fabricated numeric fields. evidence_to_capture: route registry and raw response. failure_condition: a fake route returns plausible-looking invented numbers or a false successful data payload.

Live proof route: proof_route_id=LIVE-TRUST-001; proof_mode=SANDBOX_LIVE; target_server=Stratex-Server; target_service=TO_BE_CITED — verified systemd unit name; target_environment="production Stratex-Server daemon / demo-fapi.binance.com only"; entrypoint=TO_BE_CITED — concrete endpoint paths/guard function (once route inventory is pulled); trigger=controlled live-mode unlock/order attempt followed by read and unmounted-route requests; input_fixture=approved test request set plus current demo-fapi data; expected_observable_result=fail-closed order path, source-backed read values, no fake analytics; verification_method=raw service response and correlated venue egress trace; evidence_destination=docs/evidence/set3/TASK-TRUST-001/; safety_constraints=no production host, no real money, abort if demo-only guard cannot be proven; cleanup_procedure=remove test requests and confirm live mode remains disabled.

Lifecycle: implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence (5-key contract; each key carries reference, timestamp, result; verifier != author):
merged_commit_sha: {reference: PENDING, timestamp: PENDING, result: PENDING}
ci_run_url: {reference: PENDING, timestamp: PENDING, result: PENDING}
deploy_proof: {reference: PENDING, timestamp: PENDING, result: PENDING}
live_behavioral_probe: {reference: PENDING, timestamp: PENDING, result: PENDING}
independent_verdict: {reference: PENDING, timestamp: PENDING, result: PENDING, verifier: non-author — the independent reviewer must not be the implementation author}

Readiness: REVISED — READY_FOR_POOL: NO (gate verdict). dependency_status: READY per the gate's environment precondition. Execution still requires the TO_BE_CITED live-source values (Stratex route registry, live-trading guard file path, verified systemd unit name, concrete endpoint paths/guard function, source_record_url, original_evidence_summary) to be cited from live sources before the probe runs.

2. TASK-NOTIF-001 — Telegram completion and report delivery

Identity and ownership: task_id=TASK-NOTIF-001; legacy_id=TASK-NOTIF-001; legacy_source_ids=[TASK-NOTIF-001]; source_record_url=TO_BE_CITED — WORK_BOARD.yaml line/commit link; source_board_state=DEPLOYED; original_status=DEPLOYED; original_evidence_summary=TO_BE_CITED — from board record; recreation_batch=set3_stratex; record_disposition=ACTIVE_RECREATE; duplicate_of=null; supersedes=[]; created_at=2026-12-03; schema_version="1.1"; lane=STRATEX; priority=P0; author="ChatGPT — Systems & Evidence Architect"; task_type=notification_integration; affected_agents=[Stratex]; component=Telegram notification dispatch and delivery receipt.

Classification: task_class=live_service; target_host=Stratex-Server; scoreboard_tier=P0_SCOREBOARD.

Original claim: Owner Telegram notifications reliably deliver completion pings and Stratex/agent reports rather than silently dropping messages.

Canonical claim: When the running Stratex service emits a real completion event or report event under demo-fapi operation, the notification subsystem must deliver the corresponding Telegram message and record a delivery result, without silently dropping or falsely marking an undelivered message successful.

problem_statement: Silent notification loss makes completed work invisible and unreliable.

user_impact: Completed work becomes invisible to the owner when its completion ping or report is silently dropped.

desired_outcome: The task must prove actual end-to-end delivery from the live service to the configured owner destination.

Scope in: live event-to-Telegram delivery; completion pings; Stratex/agent report event; message receipt/response; failure visibility.

Scope out: exposing bot tokens, changing the owner destination without authorization, or sending production trading instructions. Non-Stratex agent report emitters and standalone ZAI completion hooks outside Stratex-Server are out of scope for this task.

Deliverables: event-to-message trace; Telegram delivery receipt/reference; failure-path evidence; regression tests.

Dependencies: no additional task ID stated. Environment gate: one approved Stratex daemon and no duplicate engines. Telegram bot/destination configuration must be present on Stratex-Server and must remain secret.

dependency_status: BLOCKED — authorized test Telegram destination only (TO_BE_CITED — authorized test Telegram destination on Stratex-Server). Becomes READY once the authorized test Telegram destination on Stratex-Server is confirmed.

Sizing: S — 3 hours.

sizing_rationale: 3 hours covers the event-to-message trace, Telegram delivery receipt, failure-path evidence and regression tests.

affected_files_or_services: TO_BE_CITED — Telegram notifier module path; TO_BE_CITED — verified systemd unit name on Stratex-Server. Functional scope from the original design: notification event producer, queue/dispatcher, Telegram API client, delivery/error handling.

resource_requirements: SSH/read access to Stratex-Server; controlled completion event; approved test message destination (TO_BE_CITED — authorized test Telegram destination); existing secret-managed Telegram credentials.

Implementation approach: follow the notification event producer, queue/dispatcher, Telegram API client and delivery/error handling. Ensure a message is not marked delivered solely because it was queued or because the service is healthy.

Fixtures / resources: controlled completion event; approved test message destination; existing secret-managed Telegram credentials.

Risk: Medium — external message delivery and possible duplicate notifications.

Rollback: disable only the test notification trigger; preserve existing bot credentials and destination; do not rotate or expose secrets.

Acceptance criteria

NOTIF-AC-01 — Completion ping reaches Telegram. Given: the live daemon is processing demo-fapi work and the authorized test destination is configured. When: a controlled completion event is emitted. Then: a Telegram message is actually delivered and associated with that event. measurable_assertion: delivery evidence contains the corresponding message reference and event correlation. evidence_to_capture: event ID, Telegram API result/message reference and recipient-side receipt evidence, with Telegram bot tokens and secret chat identifiers redacted in all captured logs/responses. failure_condition: the event is only queued, or the system claims success without a delivery result.

NOTIF-AC-02 — Report event reaches Telegram. Given: a Stratex/agent report event is produced by the live service. When: the notification dispatcher handles it. Then: the report reaches the configured destination with the correct report identity. measurable_assertion: the delivered message maps to the source report and is not a generic success placeholder. evidence_to_capture: report record, delivery response and redacted message content. failure_condition: missing, misrouted or misrepresented report.

NOTIF-AC-03 — Delivery failure is visible. Given: Telegram delivery fails or is rejected during a controlled test. When: the dispatcher processes the failure. Then: the task records an observable failure rather than marking the message as delivered. measurable_assertion: the failed event has an explicit failed/pending state and associated error reference. evidence_to_capture: controlled failure response and dispatcher state, with Telegram bot tokens and secret chat identifiers redacted in all captured logs/responses. failure_condition: silent drop or false delivered state.

Live proof route: proof_route_id=LIVE-NOTIF-001; proof_mode=SANDBOX_LIVE; target_server=Stratex-Server; target_service=TO_BE_CITED — verified systemd unit name; target_environment="production Stratex-Server daemon / demo-fapi.binance.com only (authorized test Telegram destination)"; entrypoint=TO_BE_CITED — concrete event-producer entrypoint; trigger=controlled test event; input_fixture=non-sensitive report payload and approved test destination (TO_BE_CITED — authorized test Telegram destination); expected_observable_result=actual Telegram delivery with receipt; verification_method=event-to-message correlation; evidence_destination=docs/evidence/set3/TASK-NOTIF-001/; safety_constraints=token disclosure excluded, no duplicate-engine dispatch; cleanup_procedure=remove test event and confirm normal destination/configuration is unchanged.

Lifecycle: implemented: PENDING; tested: PENDING; merged: PENDING; deployed: PENDING; production_verified: PENDING.

Evidence (5-key contract; each key carries reference, timestamp, result; verifier != author):
merged_commit_sha: {reference: PENDING, timestamp: PENDING, result: PENDING}
ci_run_url: {reference: PENDING, timestamp: PENDING, result: PENDING}
deploy_proof: {reference: PENDING, timestamp: PENDING, result: PENDING}
live_behavioral_probe: {reference: PENDING, timestamp: PENDING, result: PENDING}
independent_verdict: {reference: PENDING, timestamp: PENDING, result: PENDING, verifier: non-author — the independent reviewer must not be the implementation author}

Readiness: REVISED — READY_FOR_POOL: NO (gate verdict). dependency_status: BLOCKED on the authorized test Telegram destination only. Execution requires the TO_BE_CITED live-source values (Telegram notifier module path, verified systemd unit name, authorized test Telegram destination, concrete event-producer entrypoint, source_record_url, original_evidence_summary) to be cited from live sources; dependency_status becomes READY once the authorized test Telegram destination on Stratex-Server is confirmed.

End of Part 1 of 3 — records 1–2 (TASK-TRUST-001, TASK-NOTIF-001). Records 3–14 follow in later messages and are not produced here.
