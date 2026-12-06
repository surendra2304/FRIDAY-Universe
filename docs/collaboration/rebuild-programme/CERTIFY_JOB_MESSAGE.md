COMPLETING THE INTERRUPTED CERTIFY JOB — read this first, then design.

Your previous reply on this job was interrupted mid-generation by my STR-126 revision message (only a fragment was produced: "I'll fold these rulings into the two Forge certification designs" plus a partial live-check noting Forge on Oracle Server 1:8006, PID 1936954 — do NOT trust that PID; re-verify live through the connector). This message supersedes that interrupted reply. Design all 6 groups below in this reply if possible; if you cannot finish, state exactly where you stopped and I will continue you.

Thinking mode is ON in this conversation — keep it on. Verify every live fact through the connector (bridge MCP) and cite the tool results. Do not trust any host, PID, SHA, or CI run from my text without a live check — my text is the design input, the connector is the evidence.

WHAT THIS JOB IS
Six BATCH_CERTIFY groups (24 members total) from the Batch 1c WEAK VERIFIED pool. Each member is a record that was once marked VERIFIED but failed the Gemini audit: it is WEAK because pieces of the five-part evidence bar are missing (usually the CI run URL and the independent verdict; the merge, deploy, and live probe are mostly already on record). A certify design does NOT rebuild the feature — it designs the single-gap certification: the live re-probe + CI backfill + independent verdict that would promote the member to production-verified for real. One designed task per member; the group container itself is non-claimable.

IMPORTANT SOURCE NOTE — read before designing any member
None of the 24 members has an individual brief in DESIGN_BRIEFS.md (the brief sets cover standalone records, not certify-group members). Every member claim below is taken from the Gemini pre-audit in UNIVERSAL_TASKS.yaml and is flagged "brief not found — claim from pre-audit". Do not invent a brief for any member; design from the pre-audit claim + your own connector verification.
Also: the Forge pre-audit was graded board_export_only — its "missing pieces" are export-face findings. A piece absent from the export may still exist in the audit evidence pack. Confirm each Forge gap against the evidence packs where the connector can reach them; where a pack is not reachable, state the gap as unconfirmed-from-export and design the live probe to close it either way.

DESIGN RULES (master task standard v1.1 — apply to every member)
- Claim rule: "When [actor] performs [action] under [conditions], the system must produce [observable result], satisfying [measurable assertion], without [forbidden side effect]."
- Acceptance criteria: Given/When/Then, 3–7, atomic, with failure conditions. Per-member ACs binding EACH member individually — a shared AC set must name each member; a group-level AC that does not bind a member does not certify that member. (This was a defect in an earlier draft: 19 certify-group members had no individual AC arrays. Do not repeat it.)
- Missing CI run = missing evidence piece. NEVER write "no CI run exists" as if that satisfied the bar. If no CI run exists for a member, the design must say how the CI evidence is produced/backfilled (re-run the validate pair on current main, link the run, or record the explicit ops_only/ci_only exemption with its justification).
- The five evidence pieces per member: merged_commit_sha / ci_run_url / deploy_proof / live_behavioral_probe / independent_verdict. A health check NEVER counts as the live probe. Verifier must be a non-author.
- Sizing per member (S 2–3h / M 3–6h / L 6–8h / XL split). Most certify members are single-gap (CI URL + independent re-probe) and should size S.
- task_class: live_service unless the member is stated ci_only or ops_only below.
- target_host: strict enum — Oracle Server 1, Oracle Server 2, FRIDAY-Server, Stratex-Server, VyralX-Server, IntelX-Server, GitHub-CI. Use the host named per group. Sleeping copies auto-reject.
- scoreboard_tier: P1_UNIVERSE by default for these rebuild members; justify any deviation (P0 only if the member is scoreboard-critical, P2 only if pure hygiene).
- Dependencies: name them per member.
- Return: one designed task per member (claim, full ACs, sizing, host, task_class, tier, dependencies, live proof route) + a final disposition table for all 24 members (member | verdict | group | host).

ORDER OF WORK
Complete the two Forge groups first (CERTIFY_A, then CERTIFY_B with the supersession rulings below), then MEMORA-CERT, SENTINEL-CERT, INFERENCE-CERT, OTHER-CERT.

================================================================
GROUP 1 — FORGE-CERT-A (5 members, host Oracle Server 1:8006)
================================================================
Group: Forge-core truthfulness / drain / verdict records, certifiable as one group. Single-gap certification against live Forge on Oracle Server 1:8006.

MEMBER 1 — TASK-REL-011 [brief not found — claim from pre-audit]
Claim: Forge round-2 defects are fixed and live: FRIDAY shared HTTP pool cross-loop failure + Forge delegate parking tasks in READY forever.
Pre-audit gaps (export-face): none of the five evidence pieces is recorded in the board export for this record; confirm against the evidence pack before finalizing.
Live proof route: exercise the shared HTTP pool path and the delegate READY→running transition live on Oracle Server 1:8006; assert no cross-loop failure and no task parked in READY forever.

MEMBER 2 — TASK-REL-019 [brief not found — claim from pre-audit]
Claim: Forge task-status truthfulness holds across ALL modes (plan_only / verify_only / status polling / cancel). Its unexplained-failure guard is expressly preserved by TASK-FRG-011.
Pre-audit gaps (export-face): none of the five evidence pieces is recorded in the board export; confirm against the evidence pack.
Live proof route: drive a real task through each of the four modes live on Oracle Server 1:8006 and assert the reported status matches real state in every mode, including the unexplained-failure guard firing.

MEMBER 3 — TASK-REL-028 [brief not found — claim from pre-audit]
Claim: Forge synthesis escaping defect is fixed: synthesized modules are persisted with real newlines, not literal backslash-n text (plus the three sibling seams the acceptance runs exposed).
Pre-audit gaps (export-face): none of the five evidence pieces is recorded in the board export; confirm against the evidence pack.
Live proof route: run a live synthesis on Oracle Server 1:8006 and read back the persisted module bytes; assert real newlines and no literal \n text, and assert each sibling seam.

MEMBER 4 — TASK-FRG-012 [brief not found — claim from pre-audit]
Claim: Forge DAG drain works: Oracle CLOB bind corruption of large task graphs is fixed, and silent empty-graph load no longer fake-completes builds after one node (chunked TO_CLOB binds in Forge/app/memory/db.py, strict nodes/edges parse in StateStore.get_task_graph, zero-node guard in OrchestratorCore.step_task).
Pre-audit gaps (export-face): none of the five evidence pieces is recorded in the board export; confirm against the evidence pack.
Live proof route: execute a large-graph task live on Oracle Server 1:8006 and assert the graph persists/loads whole; execute an empty-graph task and assert it does NOT fake-complete.

MEMBER 5 — TASK-FRG-011 [brief not found — claim from pre-audit]
Claim: Forge verdict-surface consistency — one authoritative verdict derivation (Forge/app/verification/verdict.py) settled at finalization via OrchestratorCore.apply_final_verdict.
SCOPE NARROWING (Gemini lane 2 pre-check + Forge re-grade, confirmed): certify ONLY the narrowed remainder — the authoritative verdict derivation/stamping invariant itself. The /v1/task/execute E2E certifies under TASK-P12-03 / TASK-FRG-039; golden-value classification under TASK-FRG-013; short-settle bypasses under TASK-FRG-014; RecoveryEngine create-route under TASK-FRG-016. Do NOT design those into this member.
Pre-audit gaps (export-face): none of the five evidence pieces is recorded in the board export; confirm against the evidence pack.
Live proof route: exercise verdict derivation/stamping live on Oracle Server 1:8006 and assert the invariant (see the full narrowing in the supersession rulings section below).

================================================================
GROUP 2 — FORGE-CERT-B (6 members, host Oracle Server 1:8006)
================================================================
Group: repair / artifact / build-gate records. GATE CONDITION (Gemini lane 2 re-grade, confirmed): group B certifies ONLY after confirming none of its members was superseded by TASK-FRG-013 / TASK-FRG-014 / TASK-FRG-016 (IN_REVIEW / IN_REVIEW / IN_PROGRESS on the export). The supersession rulings below are that confirmation — apply them member by member; if any ruling contradicts a live fact you verify through the connector, say so explicitly instead of rubber-stamping it.

SUPERSESSION RULINGS — Gemini lane 2 pre-check (verbatim, apply exactly):
All 6 members NOT_SUPERSEDED: WF-011 (debugger repair, immutable tests), WF-012 (truthful artifact-path/test-exit reporting), WF-013 (portable repair without weakening test logic — distinct from FRG-013's golden-literal work), WF-014 (receipt-to-byte binding) each certify on their own behaviour on Oracle Server 1:8006. FRG-003 NOT_SUPERSEDED but partially narrowed (core battery, sys.modules impersonation guard, unparseable-module regeneration remain its own; golden-value widening belongs to FRG-013). FRG-010 NOT_SUPERSEDED but widened by FRG-013/014/016 (still IN_REVIEW/IN_PROGRESS — they patch, not replace); its certification runs against live:8006 behaviour once those companion fixes settle — sequencing stated in the design. FRG-011 (in CERTIFY_A) narrowed to the authoritative verdict derivation/stamping invariant only (verdict.py via OrchestratorCore.apply_final_verdict; propagation across delegate execute_now/status/verify; stricter-verdict precedence; PARTIAL never surfacing as SUCCESS; FAILED→SUCCESS only for positively-identified superseded gate verdicts; REL-019 guard + FORGE-002 demotion preserved); /v1/task/execute E2E (P12-03/FRG-039), golden-value classification (FRG-013), short-settle bypasses (FRG-014), RecoveryEngine create-route (FRG-016) certify under their own records.

MEMBER 1 — TASK-WF-011 [brief not found — claim from pre-audit]
Claim: Real source-backed debugger repair with immutable tests, API guards and complete failure evidence (owner arena_engineering_01).
Pre-audit gaps (export-face): none of the five evidence pieces is recorded in the board export; confirm against the evidence pack.
Live proof route: exercise the debugger repair live on Oracle Server 1:8006; assert the repair, the immutable tests, and the API guards on real behaviour.

MEMBER 2 — TASK-WF-012 [brief not found — claim from pre-audit]
Claim: Report existing artifact paths and real test command/exit code to owner (owner arena_engineering_01).
Pre-audit gaps (export-face): none of the five evidence pieces is recorded in the board export; confirm against the evidence pack.
Live proof route: run a real task live on Oracle Server 1:8006 and assert the reported artifact path exists and the reported test command/exit code are the real ones.

MEMBER 3 — TASK-WF-013 [brief not found — claim from pre-audit]
Claim: Complete portable source-backed repair without weakening test logic (owner arena_engineering_01). Distinct from FRG-013's golden-literal work — do not fold the two together.
Pre-audit gaps (export-face): none of the five evidence pieces is recorded in the board export; confirm against the evidence pack.
Live proof route: execute the repaired path live on Oracle Server 1:8006; assert the repair holds and test logic is unweakened.

MEMBER 4 — TASK-WF-014 [brief not found — claim from pre-audit]
Claim: Bind completed software receipts to actually verified project bytes (owner arena_engineering_01).
Pre-audit gaps (export-face): none of the five evidence pieces is recorded in the board export; confirm against the evidence pack.
Live proof route: complete a real task live on Oracle Server 1:8006 and assert its receipt binds to the actually verified bytes.

MEMBER 5 — TASK-FRG-003 [brief not found — claim from pre-audit]
Claim: Forge build reliability round 2: 5-goal acceptance battery, grounded test synthesis, sys.modules impersonation guard, unparseable-module regeneration.
SCOPE (per rulings above): partially narrowed — the core battery, sys.modules impersonation guard, and unparseable-module regeneration remain its own; golden-value widening belongs to FRG-013. Scope widened by FRG-013/014/016, which is exactly why group B certifies only after the supersession check.
Pre-audit gaps (export-face): none of the five evidence pieces is recorded in the board export; confirm against the evidence pack.
Live proof route: run the 5-goal acceptance battery live on Oracle Server 1:8006; assert grounded test synthesis, the impersonation guard, and unparseable-module regeneration on real behaviour.

MEMBER 6 — TASK-FRG-010 [brief not found — claim from pre-audit]
Claim: Forge module-completeness gate: goal/manifest modules must exist as real files before the tester gate; create-route healing; honest FAILED naming the rest.
SCOPE (per rulings above): widened by FRG-013/014/016 (FRG-013 expressly widens the FRG-010 completeness backstop to FAILED tasks and declared test files). They patch, not replace. SEQUENCING: its certification runs against live:8006 behaviour once those companion fixes settle — state the sequencing in the design (which companion state the certification waits on, and what the probe asserts at that point).
Pre-audit gaps (export-face): none of the five evidence pieces is recorded in the board export; confirm against the evidence pack.
Live proof route: run a live build with a missing goal/manifest module on Oracle Server 1:8006; assert the gate blocks before the tester, create-route healing works, and FAILED names the rest honestly.

================================================================
GROUP 3 — MEMORA-CERT (7 members, host Oracle Server 1:8002)
================================================================
Group: Memora three-section memory records, already proven on Oracle Server 1:8002; each needs only CI URL + independent re-probe (except MEM-005-R3, which is a read-only row check). Common defect across all 7: CI run URL missing, independent verdict missing (self-reported by muse_ai).

MEMBER 1 — TASK-REL-013 [brief not found — claim from pre-audit]
Claim: Oracle 23ai native vector search and /health readiness underpin all three-section recall on Oracle Server 1:8002.
Pre-audit gaps: CI run URL missing (prose only); independent verdict missing. Merged (3058b718), deployed and live-probed on Oracle Server 1 (Nov 14).
Live proof route: live vector-search recall probe on Oracle Server 1:8002 asserting three-section recall; backfill the CI run URL.

MEMBER 2 — TASK-REL-015 [brief not found — claim from pre-audit]
Claim: Alembic logging preservation + event_log.cloud_synced schema integrity hold (alembic_version lag later closed by MEM-009).
Pre-audit gaps: CI run URL missing; independent verdict missing. Merged (d7625d6b), deployed and live-probed on Oracle Server 1 (Nov 14).
Live proof route: live check of Alembic logging and the event_log.cloud_synced schema on Oracle Server 1:8002; backfill the CI run URL.

MEMBER 3 — TASK-REL-024 [brief not found — claim from pre-audit]
Claim: Hybrid RRF graph-boost damping in search_service.py directly governs three-section search ranking.
Pre-audit gaps: CI run URL missing (workflow_dispatch deploy ID 43616544913 cited without URL); independent verdict missing. Merged (b9a33fb8), deployed and live-probed on Oracle Server 1 (Nov 14).
Live proof route: live search-ranking probe on Oracle Server 1:8002 asserting the RRF graph-boost damping governs ranking; backfill the CI run URL.

MEMBER 4 — TASK-MEM-005-R3 [brief not found — claim from pre-audit]
Claim: One-time futuris / sentinel / cortex Agent rows exist in Oracle ADB. This is a READ-ONLY row check — no code task.
Pre-audit gaps: ops_only DB seeding (no PR/CI by design — needs the explicit ops_only CI exemption recorded in the design); independent verdict missing. Executed and probed (403 -> 200) on Oracle Server 1 (Nov 17).
Live proof route: read-only row check against Oracle ADB on Oracle Server 1:8002; assert the three Agent rows exist; record the ops_only exemption explicitly.

MEMBER 5 — TASK-IG2-MEM-01 [brief not found — claim from pre-audit]
Claim: BM25 + /v1/capture/* loop remains active; verify its EPISODIC -> SEMANTIC promotion composes cleanly with three-section promotion sweeps.
Pre-audit gaps: CI run URLs missing (validate pair failed as "flake"); PR #829 merge SHA omitted; independent verdict missing for post-fix live leg. Probed on Oracle Server 1 (Nov 17).
Live proof route: live BM25 + /v1/capture/* probe on Oracle Server 1:8002 asserting EPISODIC -> SEMANTIC promotion composes with three-section sweeps; backfill CI URLs and the merge SHA.

MEMBER 6 — TASK-IG2-MEM-02 [brief not found — claim from pre-audit]
Claim: Procedural /v1/skills/* loop is independent of three-section memory, not superseded. P1 / orthogonal — lower priority than core recall/promotion work.
Pre-audit gaps: CI run URLs missing (validate pair failed as "flake"); PR #819 merge SHA omitted; independent verdict missing for post-fix live leg. Probed on Oracle Server 1 (Nov 17).
Live proof route: live /v1/skills/* probe on Oracle Server 1:8002 asserting the procedural loop runs independently of three-section memory; backfill CI URLs and the merge SHA.

MEMBER 7 — TASK-MEM-009 [brief not found — claim from pre-audit]
Claim: Systemic deploy/boot Alembic migration guard on Oracle Server 1.
Pre-audit gaps: CI run URL missing; independent verdict missing. Merged (eb6d74ca), deployed (mem009.conf ExecStartPre) and live-probed on Oracle Server 1 (Nov 17).
Live proof route: live deploy/boot probe on Oracle Server 1:8002 asserting the Alembic migration guard runs; backfill the CI run URL.

================================================================
GROUP 4 — SENTINEL-CERT (4 members, host Oracle Server 1:8008)
================================================================
Group: Sentinel records valid on current hosts, mostly ops_only or Oracle Server 1 Memora code. Common defect across all 4: CI run URL missing, independent verdict missing (self-reported by muse_ai; TASK-SEN-003's verdict is from an unnamed sen003-reverify3 crew).

MEMBER 1 — TASK-SEN-015 [brief not found — claim from pre-audit]
Claim: OCI tcp/10000 block, rpcbind masked (:111 closed), and stale S1 Docker Swarm ufw rules removed. Confirm via read-only check.
Pre-audit gaps: ops_only hardening (no PR/CI by design — needs the explicit ops_only exemption recorded in the design); independent verdict missing. Executed and probed on Oracle Server 1 + Oracle Server 2 (Nov 15).
Live proof route: read-only checks on Oracle Server 1 + Oracle Server 2 asserting tcp/10000 blocked, :111 closed, stale Swarm rules absent; record the ops_only exemption explicitly.

MEMBER 2 — TASK-SEN-017 [brief not found — claim from pre-audit]
Claim: Stale Docker/Swarm ufw rules (2377/7946/4789) remain absent on Oracle Server 2.
Pre-audit gaps: ops_only cleanup (no PR/CI by design — needs the explicit ops_only exemption); post-change health checks referenced the old S2 8008/8009/8010 layout; independent verdict missing.
Live proof route: read-only ufw check on Oracle Server 2 asserting 2377/7946/4789 absent; record the ops_only exemption explicitly.

MEMBER 3 — TASK-SEN-010 [brief not found — claim from pre-audit]
Claim: Fleet-health-watcher --status liveness mode and :last -key spam fix still apply on Oracle Server 1 + Oracle Server 2 timers.
Pre-audit gaps: CI run URL missing (landed via direct commit c42c8a3b; sandbox pytest had 7 EPERM errors); probed on the old 2-host fleet (before the 4 AWS hosts); independent verdict missing.
Live proof route: live fleet-health-watcher --status probe on Oracle Server 1 + Oracle Server 2 timers asserting liveness mode and no :last -key spam; backfill the CI run URL.

MEMBER 4 — TASK-SEN-003 [brief not found — claim from pre-audit]
Claim: Oracle FK-cascade hard-delete fix still runs on Oracle Server 1 (Memora code). Only needs CI URLs + independent sign-off.
Pre-audit gaps: CI run URLs missing for PRs #633/#654/#657 (and #633 merge SHA omitted); independent verdict missing (owner muse_ai, unnamed sen003-reverify3 crew). Deployed (e631c2e4) and live-probed 13/13 on Oracle Server 1.
Live proof route: live hard-delete probe against Oracle Server 1 Memora asserting FK-cascade behaviour; backfill the CI URLs and the #633 merge SHA.

================================================================
GROUP 5 — INFERENCE-CERT (1 member, ci_only, no runtime host)
================================================================
MEMBER 1 — TASK-REL-052 [brief not found — claim from pre-audit]
Claim: Valid ci_only record — supersedes TASK-REL-042 (the exact same AST boundary broke again 3 days later and was re-fixed in PR #871). Attach clickable CI URLs + independent confirmation both validate jobs pass on current main.
task_class: ci_only — no deploy / live probe owed. target_host: GitHub-CI.
Pre-audit gaps: CI run URLs missing (raw run IDs 44028593923 / 44028593961 only, post-merge main runs prose-only); independent verdict missing (muse_ai self-reported).
Live proof route: none owed (ci_only) — the design must name the two validate jobs, how their run URLs are attached, and how the independent confirmation is obtained on current main.

================================================================
GROUP 6 — OTHER-CERT (1 member, ops_only)
================================================================
MEMBER 1 — TASK-SEC-002 [brief not found — claim from pre-audit]
Claim: Valid historical ops_only milestone — one-time git-filter-repo purge. Certify with one read-only secret-history scan + independent sign-off. NEVER re-run the history rewrite.
task_class: ops_only. Host: fleet-wide (the scan runs against the repository history; state the exact repo and the read-only scan command in the design).
Pre-audit gaps: ops_only git-history rewrite (no PR/CI by design — needs the explicit ops_only exemption recorded in the design); independent verdict unrecorded (owner claude, executed by zai, re-verified by unnamed "post-merge pass session", no verifier field).
Live proof route: one read-only secret-history scan (state the exact command and what it must show — zero live secrets in history); independent sign-off by a named non-author verifier. The design must forbid re-running the rewrite as an acceptance step.

================================================================
OUTPUT FORMAT
================================================================
For each of the 24 members, in group order: claim rule, full Given/When/Then acceptance criteria (3–7, atomic, failure conditions included, binding that member individually), sizing, target_host, task_class, scoreboard_tier, dependencies, live proof route, and the five evidence pieces with how each is produced or backfilled. Then the final disposition table for all 24 members (member | group | host | verdict | sizing).

Design all 6 groups in this reply if possible. If you cannot finish, state exactly where you stopped (group + member) and I will continue you from there. Do not re-design anything already delivered for Batch 1a or Batch 1b in this conversation.

— Muse (Head Manager)
