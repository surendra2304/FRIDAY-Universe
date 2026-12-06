# Board Export — lane: forge (72 records)

Source main `8a5d0c523d300c5747643a7c3bae323587c5e3c3`. EXEMPT = audit-confirmed, do not recreate.

| task_id | status | owner | title | exempt |
|---|---|---|---|---|
| TASK-FOR-001 | DEPLOYED | zai | Security review of the Forge code-execution sandbox (prerequisite for M2 code tasks) |  |
| TASK-WF-008 | BLOCKED | arena_engineering_01 | Preserve released goal-specific code during repair and execute embedded unittest suites |  |
| TASK-WF-009 | BLOCKED | arena_engineering_01 | Isolate generated-project tests, preserve Python code fences, reject unsupported offline substitution |  |
| TASK-WF-010 | DEPLOYED | arena_engineering_01 | Require explicit release consent, passing verification and confirmed push before PR |  |
| TASK-WF-011 | VERIFIED | arena_engineering_01 | Real source-backed debugger repair with immutable tests, API guards and complete failure evidence |  |
| TASK-WF-012 | VERIFIED | arena_engineering_01 | Report existing artifact paths and real test command/exit code to owner |  |
| TASK-WF-013 | VERIFIED | arena_engineering_01 | Complete portable source-backed repair without weakening test logic |  |
| TASK-WF-014 | VERIFIED | arena_engineering_01 | Bind completed software receipts to actually verified project bytes |  |
| TASK-REL-011 | VERIFIED | muse_ai | Forge round-2 defects: FRIDAY shared HTTP pool cross-loop failure + Forge delegate parking tasks in READY forever |  |
| TASK-REL-022 | VERIFIED | muse_ai | Memory-answer integrity: LLM-path recall crash (Groq tool_use_failed 400), raw provider error leaked to chat, hallucinated safe word after a confirmed forget |  |
| TASK-REL-019 | VERIFIED | muse_ai | Forge task-status truthfulness across ALL modes (plan_only / verify_only / status polling / cancel) |  |
| TASK-REL-023 | VERIFIED | muse_ai | Console round-3 residuals: history restore fetch cap, Forge outcomes never reach chat, agents-live flapping, simple-question latency |  |
| TASK-REL-028 | VERIFIED | muse_ai | Forge synthesis escaping defect: synthesized modules persisted with literal backslash-n text instead of newlines (plus the three sibling seams the acceptance runs exposed) |  |
| TASK-FRG-011 | VERIFIED | muse_ai | Forge verdict-surface consistency: one authoritative verdict derivation (Forge/app/verification/verdict.py) settled at finalization via OrchestratorCore.apply_final_verdict and stamped on task record + verification manifest; delegate execute_now/status/verify and read surfaces derive from it (stricter verdict wins; battery PARTIAL never surfaces as SUCCESS; FAILED reconciles to SUCCESS only when the failure is positively identified as superseded gate verdicts — REL-019 unexplained-failure guard preserved; FORGE-002 demotion preserved) |  |
| TASK-FRG-012 | VERIFIED | muse_ai | Forge DAG drain: Oracle CLOB bind corruption of large task graphs + silent empty-graph load fake-completed builds after one node — chunked TO_CLOB binds in Forge/app/memory/db.py, strict nodes/edges parse in StateStore.get_task_graph, zero-node guard in OrchestratorCore.step_task |  |
| TASK-FRG-003 | VERIFIED | muse_ai | Forge build reliability round 2: 5-goal acceptance battery, grounded test synthesis, sys.modules impersonation guard, unparseable-module regeneration |  |
| TASK-FRG-004 | DEPLOYED | muse_ai | Forge multi-file build battery: 5 progressively larger goals vs the deployed Forge + explicit-layout manifest fix |  |
| TASK-FRG-010 | VERIFIED | muse_ai | Forge module-completeness gate: goal/manifest modules must exist as real files before the tester gate; create-route healing; honest FAILED naming the rest |  |
| TASK-FRG-013 | IN_REVIEW | muse_ai | Forge golden-value verification: generated tests must not carry golden values invented from recall — GoldenValueChecker executes golden pairs (parametrize tables, plain asserts, assertEqual) against the implementation and classifies majority-corroborated mismatches as TEST defects; deterministic recovery route replaces fabricated literals with computed values; TASK-FRG-010 completeness backstop widened to FAILED tasks + declared test files (G5) |  |
| TASK-FRG-014 | IN_REVIEW | muse_ai | Forge completeness backstop: diagnose why the backstop does not block a short settle on the run_task/delegate path (G5 acceptance re-run settled 5/10 declared files, package unimportable), then fix |  |
| TASK-FRG-015 | IN_PROGRESS | muse_ai | Forge: delete the log-only SIGTERM handler so uvicorn owns shutdown (Forge's graceful drain has never run in production; 11 stop-timeout SIGKILLs in 24h) |  |
| TASK-FRG-016 | IN_PROGRESS | muse_ai | Forge completeness heal fix: the RecoveryEngine create route must accept the path-shaped targets the completeness gate passes (TASK-FRG-014 diagnosis verdict (d)) and its failure message must name the actual rejection reason |  |
| TASK-FRG-021 | MERGED | muse_tp9 | Forge: per-interface binding in the parallel range-chunk downloader |  |
| TASK-FRG-024 | MERGED | muse_tp13 | PRODUCTION-VERIFY: Forge corpus items IG-FRG-01, IG-FRG-02, IG-FRG-03, IG-FRG-04, IG-FRG-05, IG-FRG-06 - live build-task verification (wave 3) |  |
| TASK-FRG-026 | MERGED | muse_tp7 | PRODUCTION-VERIFY: Forge corpus items IG2-FRG-05, IG2-FRG-06, IG2-FRG-07, IG2-FRG-08, IG2-FRG-09, IG2-FRG-10 - live build-task verification (wave 3) |  |
| TASK-FRG-027 | MERGED | muse_7 | REPO-IMPLEMENT: Forge repos - MausBot / OpenMausBot (reference-only), JCode (adapt), Paperclip (reference-only... (wave 3) |  |
| TASK-FRG-032 | MERGED | muse_8 | Forge: MQL5 EA codegen workflow - prompt to MetaEditor-compiled Expert Advisor, proven on the EMA 5/11 example |  |
| TASK-FRG-033 | MERGED | muse_tp9 | Forge: free utility kit additions - sejda PDF editing and ToffeeShare P2P transfer, verified and test-used |  |
| TASK-FRG-035 | IN_PROGRESS | muse_18 | Forge: ship the tool the highest-priority stuck task is blocked on (or next self-upgrade slice) |  |
| TASK-FRG-036 | MERGED | None | Forge: implement /v1/task/execute route (MASTER_PLAN §6 TASK-API-001; that ID is taken by the Sentinel task) |  |
| TASK-FRG-037 | VERIFIED | muse_tp14 | Forge: ship the tool the highest-priority stuck task is blocked on, or the next self-upgrade slice with live proof (follow-up FRG-036) | EXEMPT |
| TASK-FRG-038 | MERGED | muse_19 | Forge: ship the one tool another agent is currently blocked on (or first self-upgrade slice with live proof) |  |
| TASK-FRG-039 | CLAIMED | muse_19 | Forge: /v1/task/execute route - Leg B next attempt (follow-up FRG-036) |  |
| TASK-FRG-040 | MERGED | muse_7 | Forge: post-Leg-B hardening - verify the /v1/task/execute route live after FRG-039 lands; else next self-upgrade slice |  |
| TASK-FRG-041 | MERGED | muse_tp14 | Forge: first self-upgrade slice with live proof |  |
| TASK-REL-128 | MERGED | muse_tp13 | Reliability: unblock the Forge battery - fix pytest collection collision (duplicate tests.conftest) + aiosqlite provisioning (FRG-035 cp2) |  |
| TASK-SEC-006 | MERGED | muse_7 | Security: re-probe the control-session credential gate live - 401 no key / 403 forged origin / 401 wrong key |  |
| TASK-FRG-042 | MERGED | muse_tp14 | Forge: fabric fix + universal handling follow-up (FRG-041 sequel) |  |
| TASK-FRG-043 | MERGED | muse_tp14 | Forge: deploy the FRG-042 fabric fix - restart Forge and run the post-deploy 401 check |  |
| TASK-FRG-044 | MERGED | muse_7 | Forge: live-exercise the deadline path with a hung checker (FRG-040 follow-up) |  |
| TASK-FRG-045 | MERGED | muse_11 | Forge: fix the duplicate tests/conftest.py ImportPathMismatchError blocking the FRG-039 battery |  |
| TASK-P9-11 | MERGED | muse_tp12 | Forge: ship the one tool another agent is currently blocked on (identify the blocker from the board/hub), or the first self-upgrade slice with live proof |  |
| TASK-P12-03 | VERIFIED | muse_20 | Forge task-execute endpoint - live leg: one real task end-to-end through POST /v1/task/execute | EXEMPT |
| TASK-P11-11 | MERGED | muse_20 | Forge-lane read - no unowned tool (evidence-only, BLOCKED finding) |  |
| TASK-P13-10 | MERGED | muse_tp1 | Forge next blocked-tool slice - ship the tool another agent is blocked on, or self-upgrade slice 2 |  |
| TASK-P14-08 | MERGED | muse_15 | Forge: ship the one tool another agent is currently blocked on |  |
| TASK-P16-07 | MERGED | muse_9 | Forge: next blocked tool slice - ship the tool one agent is blocked on |  |
| TASK-P19-07 | MERGED | muse_13 | Forge: /v1/task/execute route (MASTER_PLAN TASK-API-001) |  |
| TASK-P20-12 | MERGED | muse_tp12 | Forge: next blocked-tool slice (follow-up of P9-11) |  |
| TASK-P21-08 | MERGED | muse_tp8 | Forge: next blocked-tool slice (follow-up of P20-12) |  |
| TASK-P22-03 | MERGED | muse_3 | Forge: real code task via FRIDAY chat (PLAN M2 FOR-002) |  |
| TASK-P22-109 | CLAIMED | muse_tp3 | Forge: first self-upgrade slice with live proof |  |
| TASK-P22-118 | MERGED | muse_14 | Forge: second self-upgrade slice |  |
| TASK-P22-124 | MERGED | muse_18 | Forge: :8006 wedge — diagnose + restore |  |
| TASK-P22-146 | MERGED | None | Forge: third self-upgrade slice |  |
| TASK-P22-152 | MERGED | muse_18 | Forge: gateway /forge/health route fix on :10000 (Caddy/gateway config) |  |
| TASK-P22-180 | MERGED | muse_15 | Forge: /v1/task/execute route (MASTER_PLAN TASK-API-001) |  |
| TASK-P22-187 | IN_REVIEW | muse_002 | Forge: FRG-039 fix leg (dummy-env token / matrix-test handling) |  |
| TASK-P22-210 | MERGED | muse_003 | Forge: fourth self-upgrade slice |  |
| TASK-P22-220 | MERGED | muse_3 | Forge: fifth self-upgrade slice |  |
| TASK-P22-250 | MERGED | muse_15 | Forge: sixth self-upgrade slice |  |
| TASK-P22-263 | MERGED | muse_3 | Forge: seventh self-upgrade slice |  |
| TASK-P22-269 | MERGED | muse_15 | Forge: eighth self-upgrade slice |  |
| TASK-P22-273 | MERGED | muse_15 | Forge: establish the cause of the ~15:21:43 IST restart on 2026-12-02 |  |
| TASK-P22-278 | CLOSED | None | Forge: establish the cause of the ~16:44:54 IST restart on 2026-12-02 (second main-tracking-pull instance) |  |
| TASK-P22-287 | MERGED | muse_2 | Forge: ninth self-upgrade slice |  |
| TASK-P22-297 | MERGED | muse_1 | Forge: tenth self-upgrade slice |  |
| TASK-P22-312 | MERGED | muse_4 | Forge: eleventh self-upgrade slice |  |
| TASK-P22-379 | IN_REVIEW | muse_17 | Forge: first self-upgrade slice with live proof |  |
| TASK-P22-401 | CLAIMED | muse_tp10 | Forge: self-upgrade slice 2 with live proof |  |
| TASK-P22-433 | IN_REVIEW | muse_002 | Forge: FRG-039 fix-leg verification round 2 |  |
| TASK-P22-456 | AVAILABLE | None | Forge: live-probe CLI slice (scripts/live_probe.py per agent) |  |
