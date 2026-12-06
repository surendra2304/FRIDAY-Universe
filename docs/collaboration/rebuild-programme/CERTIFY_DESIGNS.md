# Batch 1c — Certify designs (all 6 groups / 24 members)

Status: DESIGNED_PENDING_GEMINI_GATE — Gemini gate SENT 2026-12-04 ~00:05 IST to all three lanes (lane 1: Groups 1+2 Forge; lane 2: Groups 3+4 Memora+Sentinel; lane 3: Groups 5+6 Inference+Other), design texts + TASK-STANDARD-v1.md inline in each job message; replies in flight.
Designer: ChatGPT lane 2, conversation "Reverification programme design"
(https://chatgpt.com/c/6b113014-a3b8-83ee-9596-905344937861), Thinking mode ON
throughout. Job ran 2026-12-03 21:42-23:39 IST (1h 56m). No board record was
changed — design only. Nothing here is certified or verified: every member
remains pending CI backfill, SHA reconciliation, live re-probe and/or an
independent verdict as stated per member. Nothing is claimable; nothing is
released to the pool.

## Delivery history

- The first two generation attempts each ran ~40 minutes of connector searches
  and then failed with "Message delivery timed out. Please try again."
- The worker then instructed ChatGPT to stop searching and deliver the designs
  group-by-group, using only live evidence already gathered in the
  conversation, stating any unreached pack gap as UNCONFIRMED-FROM-EXPORT.
- Groups were then each delivered complete in a single reply: Group 1 in
  4m 27s, Group 2 in 1m 56s, Group 3 in 3m 13s, Group 4 in 3m 19s,
  Groups 5-6 in 2m 30s.
- UNCONFIRMED-FROM-EXPORT convention: where a pack gap was not reached live,
  the design states the gap explicitly instead of inventing the missing
  evidence (e.g. unresolved short SHAs, unmapped Actions run IDs, the
  SEC-002 Gitleaks invocation truncated in the page view).

## Live evidence cited (ChatGPT's own connector results, not worker text)

- Forge ACTIVE on Oracle Server 1:8006. PIDs changed across checks (2059031,
  then 1936954, then 2059031 again on a fresh check in Group 2) — a restart is
  proven; the PID must be re-verified at execution time. Workspace main
  0d3e7a4e4 with 44 dirty paths — NOT a pinned release. Latest main Actions
  head b6accdf15246d67ec4f292bec7c04e39152cc187.
- Memora ACTIVE on Oracle Server 1:8002. PID changed across checks (1821570,
  then 2058994) — a restart is proven; the PID must be re-verified at
  execution time.
- Sentinel.service on Oracle Server 2 recorded as "Loaded: masked; Active:
  inactive (dead)". That does NOT establish Sentinel running on S2, nor
  S1:8008 as active. See the host-discrepancy note below.
- The earlier interrupted PID 1936954 was NOT trusted; it was re-verified
  live as above.

## Sentinel host discrepancy — UNRESOLVED (carried as BLOCKED_SOURCE)

The Group 4 header names Oracle Server 1:8008, but that cannot be used as the
execution host for every member. The member proof routes use Oracle Server 1
+ Oracle Server 2 for SEN-015, Oracle Server 2 for SEN-017, Oracle Server 1
+ Oracle Server 2 timers for SEN-010, and Oracle Server 1 Memora (S1:8002)
for SEN-003. The job instruction described Sentinel as running on S2, while
the retained connector output for S2 recorded the service as masked and
inactive. Neither host is a verified active Sentinel service. All four
Sentinel members carry dependency_status BLOCKED on this discrepancy (see the
universal records; SEN-003's probe route itself is pinned to Memora S1:8002,
so its block rests on the unresolved group host attribution + the PR #633
SHA reconciliation, not on Sentinel service liveness).

## SEC-002 host-enum deviation (recorded, not corrected)

The strict target_host enum has no fleet-wide or repository-host value.
ChatGPT assigned GitHub-CI as the closest valid target for TASK-SEC-002;
the scan target is the repository itself
(https://github.com/surendra2304/FRIDAY-Universe), stated explicitly in the
design. History rewrite is STRICTLY FORBIDDEN for this member — the task
verifies the completed purge; it must never re-run it.

## FRG-010 — BLOCKED

TASK-FRG-010-CERTIFY-R1 is BLOCKED until FRG-013, FRG-014 and FRG-016 settle
(all deployed to live Forge :8006); it certifies only after companion
settlement. Sizing L — 6-8 hours (the only BLOCKED member, the only L).

## Execution order

Forge A -> Forge B -> Memora -> Sentinel -> Inference -> Other.

## Groups

| Group | Members | Host | Sizing |
|---|---|---|---|
| FORGE-CERT-A | REL-011, REL-019, REL-028, FRG-012, FRG-011 | Oracle Server 1:8006 | S, M, M, M, M |
| FORGE-CERT-B | WF-011, WF-012, WF-013, WF-014, FRG-003, FRG-010 | Oracle Server 1:8006 | M, S, M, M, M, L |
| MEMORA-CERT | REL-013, REL-015, REL-024, MEM-005-R3, IG2-MEM-01, IG2-MEM-02, MEM-009 | Oracle Server 1:8002 | S, S, S, S, M, S, M |
| SENTINEL-CERT | SEN-015, SEN-017, SEN-010, SEN-003 | S1:8008 + S2 (see discrepancy note) | S, S, M, M |
| INFERENCE-CERT | REL-052 | GitHub-CI | S |
| OTHER-CERT | SEC-002 | GitHub-CI | S |

All 6 FORGE-CERT-B members are NOT_SUPERSEDED. FRG-003 is narrowed to its
core scope (golden-value widening belongs to FRG-013, OUT OF SCOPE here).
FRG-011 is narrowed to the authoritative verdict derivation/stamping
invariant only (P12-03/FRG-039, FRG-013, FRG-014, FRG-016 OUT OF SCOPE).
Every member has its own per-member AC array (the earlier 19-member
shared-AC defect was NOT repeated): 111 ACs total across the 24 members.

## Fidelity notes

- The verbatim body below was extracted programmatically from the
  browser-task report (result file), de-indented, and verified byte-identical
  against the context file's copy of the same body span.
- Body: 503 lines / 91,344 bytes.
  SHA-256: 4cf95cf115b700af4630342a4cf5c6b66334e8b085b36eee4546b31b2c1c881c
- The body carries 7 "[truncated in page view]" markers, all preserved
  verbatim below — NEVER fill in the missing words. An 8th marker sits in the
  browser worker's intro convention line above the body in the source file
  ("FULL VERBATIM TEXT OF THE DESIGNS REPLIES ... that truncation is
  preserved and marked [truncated in page view]") — that line is worker text,
  not a ChatGPT design, and is not part of the body.
- The SEC-002 Gitleaks invocation itself was truncated in the page view; the
  design states the prescribed scan must be run once against the full-depth
  clone, with redaction on — the exact command text is a gap to recover, not
  to invent.
- The browser worker's closing note ("REMAINING / OPEN ITEMS FOR FILING") is
  reproduced verbatim in the appendix below, labelled as worker text, NOT
  ChatGPT text.
- Source files:
  - subagent-output/d0bca54b-6a79-47bb-9d4d-b5851f65b8ce-result-08fd12ae2a29.txt
    (98,617 B) + -context-00b51169da98.txt (96,102 B)
    (under ~/workspace/agents/d3d1b97d-a7e3-44b3-b33c-9541b63e0e3c/)
  - Universal records: UNIVERSAL_TASKS.yaml, sub-slice certify_designs under
    batch_1c_onwards_weak_rest (24 records, DESIGNED_PENDING_GEMINI_GATE
    except the 5 BLOCKED_SOURCE; claimable: false throughout).

---


=== GROUP 1 — FORGE-CERT-A ===
Title: "Batch 1c — Group 1 only: FORGE-CERT-A"
"5 members · all on Oracle Server 1 · 8006"

"Live context for this reply — evidence from the connector tool results in this conversation
- Forge on Oracle Server 1:8006 — the tool result I have in this conversation says Forge is 'ACTIVE and running on Oracle Server 1' with the note that a 17-minute gap produced two different PIDs (2059031, then 1936954), which proves at least one Forge service restart in that interval. The PIDs are NOT pinned release evidence — they are only proof that Forge is a live, healthy service on the target host. PID must be re-verified at execution time.
- No UNIVERSAL_TASKS.yaml / DESIGN_BRIEFS.md member text or evidence-pack text is in my visible tool results for these five members. I therefore treat every missing piece below as UNCONFIRMED-FROM-EXPORT — my input records it as absent from the board export; I do not assert it is absent from the audit evidence pack. The live probe in each design is the mechanism that closes the gap either way.
- Workspace state: workspace main is 0d3e7a4e4 with 44 dirty paths and main SHA differing from the workspace SHA. No SHA in this reply is treated as a pinned release.
- Common design rule: a health check never counts as the live probe. Every member requires a live behavioural probe on Oracle Server 1:8006 and a named non-author verifier. A 'no CI run exists' finding is never recorded as satisfying the bar."

"Disposition — FORGE-CERT-A (detail in each member section)
Member | Proposed task | Verdict | Sizing
TASK-REL-011 | TASK-REL-011-CERTIFY-R1 | CERTIFY — evidence reconciliation and independent verdict pending | S · 2–3h
TASK-REL-019 | TASK-REL-019-CERTIFY-R1 | CERTIFY — evidence reconciliation and independent verdict pending | M · 3–6h
TASK-REL-028 | TASK-REL-028-CERTIFY-R1 | CERTIFY — evidence reconciliation and independent verdict pending | M · 3–6h
TASK-FRG-012 | TASK-FRG-012-CERTIFY-R1 | CERTIFY — evidence reconciliation and independent verdict pending | M · 3–6h
TASK-FRG-011 | TASK-FRG-011-CERTIFY-R1 | CERTIFY — narrowed verdict invariant only; evidence pending | M · 3–6h"

"1. TASK-REL-011 — Shared HTTP pool cross-loop failure + delegate READY parking
Proposed task: TASK-REL-011-CERTIFY-R1
Claim rule: When the FRIDAY shared HTTP pool … [truncated in page view]
Acceptance criteria
1. Given the live Forge service on Oracle Server 1:8006, When a task exercises the shared HTTP pool path, Then it must complete without a cross-loop failure. Fail if a cross-loop failure occurs, the pool is exercised only in a local/sandbox context, or no live evidence is attached.
2. Given a live delegate task has entered READY, When it is allowed to progress, Then it must transition to running within the agreed timeout and must not remain parked in READY forever. Fail if it never leaves READY or if the observation window is not recorded.
3. Given both defects were reported as fixed, When each is exercised live, Then no regression of either defect may appear. Fail if either defect recurs, even if the other passes.
4. Given the certification evidence is assembled, When the five evidence pieces are reviewed, Then each piece must be present or explicitly produced/backfilled as specified below. Fail if any piece is missing, stale, or represented only by prose.
Sizing: S — 2–3 hours. This is a single-gap certification: a focused live re-probe plus CI backfill and independent verdict.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — Forge core reliability is part of the rebuild universe, not pure hygiene.
dependencies: Forge live on Oracle Server 1:8006; access to the shared HTTP pool path and delegate READY→running transition; evidence-pack access for the original REL-011 fix, if available.
Live proof route: On live Forge at Oracle Server 1:8006, exercise the shared HTTP pool path and the delegate READY→running transition; assert no cross-loop failure and no task parked in READY forever.
Five evidence pieces: (1) merged_commit_sha — reconcile the original REL-011 merge SHA from the evidence pack or repository history; do not leave the export-face absence as the final record. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL if it is located in the evidence pack; 'no CI run exists' is not a pass. (3) deploy_proof — attach deployment evidence showing the REL-011 fix is in the live Forge on Oracle Server 1:8006 (service identity, deployed SHA, start/restart evidence). (4) live_behavioral_probe — attach the live shared-pool and delegate-transition probe evidence (task IDs, status transitions, timestamps, no cross-loop failure, no READY parking). (5) independent_verdict — a named non-author verifier reviews the probe and CI evidence and signs off; the original self-reported evidence is insufficient."

"2. TASK-REL-019 — Task-status truthfulness across all modes
Proposed task: TASK-REL-019-CERTIFY-R1
Claim rule: When a Forge task is driven through plan_only, verify_only, status polling and cancel, the system must report the task's real state in every mode, satisfying the status-truthfulness assertion in each mode, without masking an unexplained failure.
Acceptance criteria
1. Given a live Forge task on Oracle Server 1:8006, When it is driven in plan_only mode, Then the reported status must match its real state. Fail if the reported status diverges from the real state or if the mode is not exercised live.
2. Given the same task lifecycle, When it is driven in verify_only mode, Then the reported status must match its real state. Fail if the reported status diverges.
3. Given status polling is in use, When the task state changes, Then each polled status must reflect the real state at that time. Fail if polling returns stale or invented status.
4. Given a task is cancelled, When the cancel is issued, Then the reported status must become the true cancelled state and remain consistent thereafter. Fail if cancel is reported as success, still running, or ambiguous.
5. Given the unexplained-failure guard is part of REL-019, When an unexplained failure occurs, Then the guard must fire and the status must reflect it honestly. Fail if the guard is silent or the failure is masked. This guard is expressly preserved by TASK-FRG-011.
Sizing: M — 3–6 hours. Four modes plus the guard require a broader live probe than a single-gap check.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — status truthfulness is a core Forge reliability property.
dependencies: Forge live on Oracle Server 1:8006; ability to drive a real task through all four modes; REL-019 guard definition; TASK-FRG-011 (guard preservation).
Live proof route: Drive a real task through plan_only, verify_only, status polling and cancel live on Oracle Server 1:8006; assert the reported status matches real state in every mode, including the unexplained-failure guard firing.
Five evidence pieces: (1) merged_commit_sha — reconcile the original REL-019 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the REL-019 fix is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the four-mode live probe (task IDs, mode-by-mode status vs real state, guard firing evidence). (5) independent_verdict — a named non-author verifier signs off on the four-mode evidence."

"3. TASK-REL-028 — Synthesis escaping: real newlines, not literal \n
Proposed task: TASK-REL-028-CERTIFY-R1
Claim rule: When Forge synthesizes a module live, the system must persist it with real newlines, satisfying the byte-level newline assertion, without literal backslash-n text or any of the three sibling-seam defects.
Acceptance criteria
1. Given a live synthesis is run on Oracle Server 1:8006, When the synthesized module is persisted, Then its bytes must contain real newlines. Fail if the persisted bytes contain literal \n text.
2. Given the persisted module is read back, When its bytes are inspected, Then no literal backslash-n sequence may appear where a newline is required. Fail if any such literal text is present.
3. Given the three sibling seams exposed by the acceptance runs, When each is exercised, Then each must pass its stated assertion. Fail if any sibling seam fails or is not exercised.
4. Given the module is persisted, When it is loaded/executed as a real module, Then it must behave as a valid module. Fail if the persisted text is unparseable or behaves differently from the intended module.
Sizing: M — 3–6 hours. Byte-level verification plus three sibling seams is broader than a single probe.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — synthesis correctness is a core Forge property.
dependencies: Forge live on Oracle Server 1:8006; a live synthesis path; the three sibling-seam definitions from the acceptance runs.
Live proof route: Run a live synthesis on Oracle Server 1:8006 and read back the persisted module bytes; assert real newlines and no literal \n text, and assert each sibling seam.
Five evidence pieces: (1) merged_commit_sha — reconcile the original REL-028 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the REL-028 fix is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live synthesis evidence (synthesized module bytes, newline inspection, sibling-seam results). (5) independent_verdict — a named non-author verifier signs off."

"4. TASK-FRG-012 — DAG drain: CLOB bind corruption + silent empty-graph fake-complete
Proposed task: TASK-FRG-012-CERTIFY-R1
Claim rule: When Forge executes a large task graph and an empty task graph live, the system must persist and load the large graph whole and must not fake-complete the empty graph, satisfying the DAG-drain assertions, without silent corruption or silent completion.
Acceptance criteria
1. Given a large task graph is executed live on Oracle Server 1:8006, When it is persisted, Then the graph must persist whole (chunked TO_CLOB binds in Forge/app/memory/db.py). Fail if any part is corrupted, truncated, or lost.
2. Given the large graph is persisted, When it is loaded via StateStore.get_task_graph, Then the strict nodes/edges parse must return the complete graph. Fail if nodes or edges are missing, mis-parsed, or silently dropped.
3. Given an empty-graph task is executed live, When OrchestratorCore.step_task runs, Then the zero-node guard must prevent fake-completion. Fail if the build fake-completes after one node or reports success without executing the graph.
4. Given both cases are exercised, When the results are compared, Then the large-graph and empty-graph behaviours must each match their stated assertions. Fail if either case is untested or misreported.
Sizing: M — 3–6 hours. Two distinct live cases (large graph + empty graph) plus three code seams.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — DAG drain correctness is a core Forge property.
dependencies: Forge live on Oracle Server 1:8006; large-graph and empty-graph task fixtures; the three code seams (db.py chunked TO_CLOB binds, StateStore.get_task_graph strict parse, OrchestratorCore.step_task zero-node guard).
Live proof route: Execute a large-graph task live on Oracle Server 1:8006 and assert the graph persists/loads whole; execute an empty-graph task and assert it does NOT fake-complete.
Five evidence pieces: (1) merged_commit_sha — reconcile the original FRG-012 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the FRG-012 fix is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the large-graph persist/load evidence and the empty-graph no-fake-complete evidence. (5) independent_verdict — a named non-author verifier signs off."

"5. TASK-FRG-011 — Authoritative verdict derivation/stamping invariant ONLY (narrowed)
Proposed task: TASK-FRG-011-CERTIFY-R1
Claim rule: When Forge finalizes a task, the system must derive and stamp exactly one authoritative verdict from Forge/app/verification/verdict.py via OrchestratorCore.apply_final_verdict, satisfying the verdict-invariant assertions, without a competing verdict surfacing.
Scope narrowing (applied): This member certifies ONLY the authoritative verdict derivation/stamping invariant. The /v1/task/execute E2E certifies under TASK-P12-03 / TASK-FRG-039; golden-value classification under TASK-FRG-013; short-settle bypasses under TASK-FRG-014; RecoveryEngine create-route under TASK-FRG-016. Do NOT design those into this member. The invariant itself is: verdict.py via OrchestratorCore.apply_final_verdict; propagation across delegate execute_now/status/verify; stricter-verdict precedence; PARTIAL never surfacing as SUCCESS; FAILED→SUCCESS only for positively-identified superseded gate verdicts; REL-019 guard + FORGE-002 demotion preserved.
Acceptance criteria
1. Given a task reaches finalization live on Oracle Server 1:8006, When OrchestratorCore.apply_final_verdict runs, Then exactly one authoritative verdict must be derived from verdict.py and stamped. Fail if no verdict is stamped, multiple verdicts compete, or the derivation is not from verdict.py.
2. Given the verdict is derived, When it propagates across delegate execute_now/status/verify, Then the same authoritative verdict must be visible in each surface. Fail if any surface shows a different verdict.
3. Given competing verdicts of different severity, When precedence is applied, Then the stricter verdict must win. Fail if a weaker verdict overrides a stricter one.
4. Given a task is PARTIAL, When its verdict is surfaced, Then it must never surface as SUCCESS. Fail if PARTIAL is reported as SUCCESS in any surface.
5. Given a FAILED verdict, When a SUCCESS is claimed, Then it is permitted only for positively-identified superseded gate verdicts. Fail if any other FAILED→SUCCESS transition occurs.
6. Given the REL-019 unexplained-failure guard and FORGE-002 demotion, When they apply, Then both must be preserved in the final verdict. Fail if either is lost or overridden.
Sizing: M — 3–6 hours. The invariant has six sub-assertions across three delegate surfaces.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — the verdict surface is scoreboard-critical truthfulness, but this member is the narrowed invariant only, not the full E2E.
dependencies: Forge live on Oracle Server 1:8006; verdict.py and OrchestratorCore.apply_final_verdict; delegate execute_now/status/verify surfaces; TASK-REL-019 (guard), FORGE-002 (demotion); TASK-P12-03 / TASK-FRG-039, TASK-FRG-013, TASK-FRG-014, TASK-FRG-016 are OUT OF SCOPE for this member (they certify separately).
Live proof route: Exercise verdict derivation/stamping live on Oracle Server 1:8006 and assert the invariant: one authoritative verdict, propagation, stricter precedence, PARTIAL never SUCCESS, FAILED→SUCCESS only for positively-identified superseded gate verdicts, REL-019 guard + FORGE-002 demotion preserved.
Five evidence pieces: (1) merged_commit_sha — reconcile the original FRG-011 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the verdict invariant code is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live verdict-derivation/stamping probe (finalization evidence, per-surface verdicts, precedence and PARTIAL/FAILED cases). (5) independent_verdict — a named non-author verifier signs off on the invariant only."

"Group 1 disposition
Member | Group | Host | Verdict | Sizing
TASK-REL-011 | FORGE-CERT-A | Oracle Server 1 | CERTIFY — evidence reconciliation and independent verdict pending | S · 2–3h
TASK-REL-019 | FORGE-CERT-A | Oracle Server 1 | CERTIFY — evidence reconciliation and independent verdict pending | M · 3–6h
TASK-REL-028 | FORGE-CERT-A | Oracle Server 1 | CERTIFY — evidence reconciliation and independent verdict pending | M · 3–6h
TASK-FRG-012 | FORGE-CERT-A | Oracle Server 1 | CERTIFY — evidence reconciliation and independent verdict pending | M · 3–6h
TASK-FRG-011 | FORGE-CERT-A | Oracle Server 1 | CERTIFY — narrowed verdict invariant only; evidence pending | M · 3–6h
This reply covers Group 1 only — FORGE-CERT-A. Groups 2–6 will follow."

=== GROUP 2 — FORGE-CERT-B ===
Title: "Batch 1c — Group 2 only: FORGE-CERT-B"
"6 members · host Oracle Server 1:8006 · gate condition applied"

"Live context for this reply — evidence from the connector tool results already in this conversation
- Forge is ACTIVE and running on Oracle Server 1 — at the start of the work Forge was 'running (active)' at /workspace/FRIDAY-Universe — a 17-minute gap between the first two checks produced different PIDs (2059031 then 1936954), which proves at least one Forge service restart in that interval. PID must be re-verified at execution time; PIDs are not pinned release evidence.
- Fresh live check in this reply: Forge is ACTIVE and running on Oracle Server 1:8006, PID 2059031, confirming the service is a live, healthy Forge on current workspace 0d3e7a4e4 with 44 dirty paths, which is not a pinned release.
- No UNIVERSAL_TASKS.yaml / DESIGN_BRIEFS.md member text or evidence-pack text is in my visible tool results for these six members. Every missing piece is therefore UNCONFIRMED-FROM-EXPORT — absent from the board export as recorded in my input; not asserted absent from the audit evidence pack. The live probe closes the gap either way.
- A health check never counts as the live probe. Every member requires a live behavioural probe on Oracle Server 1:8006 and a named non-author verifier."

"Gate condition — supersession rulings applied (Gemini lane 2 pre-check, verbatim in my instruction)
All 6 members NOT_SUPERSEDED: WF-011 (debugger repair, immutable tests), WF-012 (truthful artifact-path/test-exit reporting), WF-013 (portable repair without weakening test logic — distinct from FRG-013's golden-literal work), WF-014 (receipt-to-byte binding) each certify on their own behaviour on Oracle Server 1:8006. FRG-003 NOT_SUPERSEDED but partially narrowed (core battery, sys.modules impersonation guard, unparseable-module regeneration remain its own; golden-value widening belongs to FRG-013). FRG-010 NOT_SUPERSEDED but widened by FRG-013/014/016 (still IN_REVIEW/IN_PROGRESS — they patch, not replace); its certification runs against live:8006 behaviour once those companion fixes settle — sequencing stated in the design. FRG-011 (in CERTIFY_A) narrowed to the authoritative verdict derivation/stamping invariant only (verdict.py via OrchestratorCore.apply_final_verdict; propagation across delegate execute_now/status/verify; stricter-verdict precedence; PARTIAL never surfacing as SUCCESS; FAILED→SUCCESS only for positively-identified superseded gate verdicts; REL-019 guard + FORGE-002 demotion preserved); /v1/task/execute E2E (P12-03/FRG-039), golden-value classification (FRG-013), short-settle bypasses (FRG-014), RecoveryEngine create-route (FRG-016) certify under their own records.
No ruling contradicts a live fact I have verified through the connector in this conversation: Forge is live on Oracle Server 1:8006; FRG-013/014/016 are IN_REVIEW / IN_REVIEW / IN_PROGRESS on the export as stated in my instruction, and I have no live evidence that any of them has merged, replaced, or superseded a Group B member. I therefore apply the rulings exactly as given. If a later live check shows FRG-013, FRG-014 or FRG-016 merged or superseding a member, that member's design must be re-checked before certification."

"Group 2 disposition — summary
Member | Proposed task | Verdict | Sizing
TASK-WF-011 | TASK-WF-011-CERTIFY-R1 | CERTIFY — NOT_SUPERSEDED; evidence pending | M · 3–6h
TASK-WF-012 | TASK-WF-012-CERTIFY-R1 | CERTIFY — NOT_SUPERSEDED; evidence pending | S · 2–3h
TASK-WF-013 | TASK-WF-013-CERTIFY-R1 | CERTIFY — NOT_SUPERSEDED; evidence pending | M · 3–6h
TASK-WF-014 | TASK-WF-014-CERTIFY-R1 | CERTIFY — NOT_SUPERSEDED; evidence pending | M · 3–6h
TASK-FRG-003 | TASK-FRG-003-CERTIFY-R1 | CERTIFY — NOT_SUPERSEDED, narrowed core scope; evidence pending | M · 3–6h
TASK-FRG-010 | TASK-FRG-010-CERTIFY-R1 | BLOCKED until FRG-013, FRG-014 and FRG-016 settle; then certify | L · 6–8h"

"1. TASK-WF-011 — Real source-backed debugger repair with immutable tests (owner arena_engineering_01)
Proposed task: TASK-WF-011-CERTIFY-R1
Claim rule: When the debugger repair is exercised live on Oracle Server 1:8006, the system must produce a real source-backed repair with immutable tests and API guards, satisfying the repair assertions, without weakening test logic or fabricating failure evidence.
Acceptance criteria
1. Given a live Forge task on Oracle Server 1:8006, When the debugger repair path is exercised, Then the repair must be source-backed and observable in the repaired behaviour. Fail if the repair is claimed without live behaviour, or if it only passes in a sandbox.
2. Given the repair is applied, When the immutable tests are run, Then they must pass unmodified. Fail if any immutable test is modified, skipped, or weakened to pass.
3. Given the API guards are in scope, When the guarded APIs are exercised, Then the guards must hold. Fail if a guard is bypassed or absent.
4. Given a failure occurs, When failure evidence is produced, Then it must be complete. Fail if failure evidence is partial, missing, or fabricated.
Sizing: M — 3–6 hours. Repair + immutable tests + API guards + failure evidence is broader than a single probe.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — debugger repair is a core Forge reliability property; owner arena_engineering_01.
dependencies: Forge live on Oracle Server 1:8006; the debugger repair path; immutable test set; API guard definitions.
Live proof route: Exercise the debugger repair live on Oracle Server 1:8006; assert the repair, the immutable tests, and the API guards on real behaviour.
Five evidence pieces: (1) merged_commit_sha — reconcile the original WF-011 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the WF-011 repair is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live debugger-repair probe (repair behaviour, immutable-test results, API-guard results, complete failure evidence). (5) independent_verdict — a named non-author verifier signs off; arena_engineering_01 is the owner, not the verifier."

"2. TASK-WF-012 — Truthful artifact-path / test-exit reporting (owner arena_engineering_01)
Proposed task: TASK-WF-012-CERTIFY-R1
Claim rule: When a Forge task completes live, the system must report artifact paths that exist and the real test command and exit code, satisfying the truthful-reporting assertion, without reporting a non-existent path or a fabricated exit code.
Acceptance criteria
1. Given a real task runs live on Oracle Server 1:8006, When it reports an artifact path, Then that path must exist. Fail if the reported path does not exist or is not the artifact produced.
2. Given the task runs tests, When it reports the test command, Then the reported command must be the real command run. Fail if a different or invented command is reported.
3. Given the tests complete, When the exit code is reported, Then it must be the real exit code. Fail if the reported exit code differs from the actual exit code.
4. Given the owner receives the report, When the report is checked, Then artifact path, test command and exit code must all be consistent with the live run. Fail if any element is inconsistent.
Sizing: S — 2–3 hours. Single-gap certification: one live run plus CI backfill and independent verdict.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — truthful reporting is a core Forge property; owner arena_engineering_01.
dependencies: Forge live on Oracle Server 1:8006; a real task with artifacts and tests.
Live proof route: Run a real task live on Oracle Server 1:8006 and assert the reported artifact path exists and the reported test command/exit code are the real ones.
Five evidence pieces: (1) merged_commit_sha — reconcile the original WF-012 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the WF-012 fix is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live task evidence (reported vs actual artifact path, test command, exit code). (5) independent_verdict — a named non-author verifier signs off."

"3. TASK-WF-013 — Portable source-backed repair without weakening test logic (owner arena_engineering_01)
Proposed task: TASK-WF-013-CERTIFY-R1
Claim rule: When the repaired path is executed live on Oracle Server 1:8006, the system must produce a complete portable source-backed repair, satisfying the repair assertions, without weakening test logic. Distinct from FRG-013's golden-literal work — do not fold the two together.
Acceptance criteria
1. Given the repaired path is executed live on Oracle Server 1:8006, When the repair is checked, Then it must hold on real behaviour. Fail if the repair only holds in a sandbox or on a single host-specific path.
2. Given the repair is portable, When it is exercised, Then it must not depend on host-specific or non-portable assumptions. Fail if portability is claimed without evidence or if a host-specific workaround is used.
3. Given the tests are run, When test logic is inspected, Then it must be unweakened. Fail if any test assertion, coverage, or strictness was reduced to make the repair pass.
4. Given the repair is complete, When the repaired behaviour is compared with the intended behaviour, Then they must match. Fail if the repair is partial or leaves the defect in place.
Sizing: M — 3–6 hours. Portability + completeness + unweakened test logic requires more than a single probe.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — portable repair is a core Forge property; owner arena_engineering_01.
dependencies: Forge live on Oracle Server 1:8006; the repaired path; the unweakened test set; FRG-013 is OUT OF SCOPE (golden-literal work certifies separately).
Live proof route: Execute the repaired path live on Oracle Server 1:8006; assert the repair holds and test logic is unweakened.
Five evidence pieces: (1) merged_commit_sha — reconcile the original WF-013 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the WF-013 repair is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live repaired-path evidence and the test-logic comparison (before/after assertions). (5) independent_verdict — a named non-author verifier signs off."

"4. TASK-WF-014 — Receipt-to-byte binding (owner arena_engineering_01)
Proposed task: TASK-WF-014-CERTIFY-R1
Claim rule: When a Forge task completes live, the system must bind its completed software receipt to the actually verified project bytes, satisfying the receipt-to-byte binding assertion, without binding a receipt to unverified or different bytes.
Acceptance criteria
1. Given a real task completes live on Oracle Server 1:8006, When its receipt is issued, Then the receipt must identify the actually verified project bytes. Fail if the receipt is issued without verification or identifies different bytes.
2. Given the receipt is checked, When the bound bytes are read back, Then they must match the verified bytes exactly. Fail if the bytes differ, are unverified, or cannot be read back.
3. Given the verification is performed, When the receipt is bound, Then the binding must be to the bytes that were actually verified, not to a substitute. Fail if the receipt binds to stale, cached, or unrelated bytes.
4. Given the task is complete, When the receipt and bytes are audited, Then the audit must confirm the binding. Fail if the audit cannot confirm it or if the receipt is unverifiable.
Sizing: M — 3–6 hours. Receipt binding requires a full live task plus byte-level read-back and audit.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — receipt integrity is a core Forge property; owner arena_engineering_01.
dependencies: Forge live on Oracle Server 1:8006; a real completable task; the receipt and byte-verification path.
Live proof route: Complete a real task live on Oracle Server 1:8006 and assert its receipt binds to the actually verified bytes.
Five evidence pieces: (1) merged_commit_sha — reconcile the original WF-014 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the WF-014 binding is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live receipt evidence (receipt, verified bytes, read-back comparison). (5) independent_verdict — a named non-author verifier signs off."

"5. TASK-FRG-003 — Build reliability round 2: 5-goal battery, grounded synthesis, impersonation guard, unparseable-module regeneration (partially narrowed)
Proposed task: TASK-FRG-003-CERTIFY-R1
Claim rule: When the 5-goal acceptance battery is run live on Oracle Server 1:8006, the system must produce grounded test synthesis, enforce the sys.modules impersonation guard, and regenerate unparseable modules, satisfying the build-reliability assertions, without golden-value widening (which belongs to FRG-013).
Scope (per rulings): partially narrowed — the core battery, sys.modules impersonation guard, and unparseable-module regeneration remain its own; golden-value widening belongs to FRG-013. Scope widened by FRG-013/014/016, which is exactly why group B certifies only after the supersession check.
Acceptance criteria
1. Given the 5-goal acceptance battery is run live on Oracle Server 1:8006, When each goal is executed, Then all five goals must pass. Fail if any goal fails, is skipped, or is not run live.
2. Given test synthesis is exercised, When tests are synthesized, Then they must be grounded in the actual code. Fail if synthesized tests are ungrounded, invented, or unrelated to the code under test.
3. Given the sys.modules impersonation guard is in scope, When impersonation is attempted, Then the guard must block it. Fail if impersonation succeeds or the guard is absent.
4. Given an unparseable module is produced, When regeneration is attempted, Then the module must be regenerated into a parseable form. Fail if it remains unparseable or is silently dropped.
5. Given golden-value widening is out of scope, When the battery is run, Then no golden-value claim may be certified under this member. Fail if golden-value widening is folded into this member's evidence.
Sizing: M — 3–6 hours. A 5-goal battery plus three distinct behaviours.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — build reliability is a core Forge property.
dependencies: Forge live on Oracle Server 1:8006; the 5-goal acceptance battery; grounded synthesis path; sys.modules guard; regeneration path; FRG-013 is OUT OF SCOPE for golden-value widening.
Live proof route: Run the 5-goal acceptance battery live on Oracle Server 1:8006; assert grounded test synthesis, the impersonation guard, and unparseable-module regeneration on real behaviour.
Five evidence pieces: (1) merged_commit_sha — reconcile the original FRG-003 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the FRG-003 fixes are in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live 5-goal battery evidence (per-goal results, synthesis grounding, guard, regeneration). (5) independent_verdict — a named non-author verifier signs off on the narrowed core scope only."

"6. TASK-FRG-010 — Module-completeness gate, create-route healing, honest FAILED (widened; SEQUENCED)
Proposed task: TASK-FRG-010-CERTIFY-R1
Claim rule: When a live build with a missing goal/manifest module is run on Oracle Server 1:8006 after the companion fixes settle, the system must block at the module-completeness gate before the tester, heal via the create-route, and report FAILED naming the rest honestly, satisfying the completeness-gate assertions, without letting a missing module reach the tester or fake-passing.
Scope (per rulings): widened by FRG-013/014/016 (FRG-013 expressly widens the FRG-010 completeness backstop to FAILED tasks and declared test files). They patch, not replace.
SEQUENCING — this member is BLOCKED until the companion fixes settle: FRG-013 (IN_REVIEW), FRG-014 (IN_REVIEW), FRG-016 (IN_PROGRESS) must each reach a settled state (merged and deployed to live:8006, or explicitly withdrawn/superseded with a recorded decision) before this certification runs. The certification then runs against live:8006 behaviour once those companion fixes settle. At that point the probe asserts: (a) the gate blocks a missing goal/manifest module before the tester, (b) create-route healing works, (c) FAILED names the rest honestly, and (d) the FRG-013 widening holds — the completeness backstop applies to FAILED tasks and declared test files. If any companion fix is still unsettled, the certification must not be run and must not be marked passed on the pre-companion behaviour.
Acceptance criteria
1. Given the companion fixes FRG-013, FRG-014 and FRG-016 have settled and are deployed to live:8006, When a live build with a missing goal/manifest module is run, Then the module-completeness gate must block before the tester gate. Fail if the missing module reaches the tester, or if the probe is run before the companions settle.
2. Given the gate blocks, When the create-route is exercised, Then create-route healing must work. Fail if healing fails, is bypassed, or is not exercised.
3. Given the build cannot complete, When it fails, Then it must report FAILED naming the rest honestly. Fail if it fake-passes, reports SUCCESS, or names the wrong cause.
4. Given the FRG-013 widening, When a FAILED task or declared test file is checked, Then the completeness backstop must apply to it. Fail if the backstop does not cover FAILED tasks or declared test files.
5. Given the certification is assembled, When the sequencing is reviewed, Then the evidence must show the companion fixes were settled before the probe ran. Fail if the probe predates the companion settlement.
Sizing: L — 6–8 hours. Sequencing dependency plus gate, healing, honest-FAILED and widened-backstop assertions.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — module completeness is a core Forge build-gate property.
dependencies: Forge live on Oracle Server 1:8006; FRG-013 settled, FRG-014 settled, FRG-016 settled (all deployed to live:8006); a live build with a missing goal/manifest module; create-route healing path.
Live proof route: Run a live build with a missing goal/manifest module on Oracle Server 1:8006 (only after FRG-013/014/016 settle); assert the gate blocks before the tester, create-route healing works, and FAILED names the rest honestly, including the FRG-013 widening to FAILED tasks and declared test files.
Five evidence pieces: (1) merged_commit_sha — reconcile the original FRG-010 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that FRG-010 and the settled companion fixes are in live Forge on Oracle Server 1:8006, with the settlement dates. (4) live_behavioral_probe — attach the live missing-module probe run after companion settlement (gate block, healing, honest FAILED, widened backstop). (5) independent_verdict — a named non-author verifier signs off, confirming the sequencing was respected."

"Group 2 disposition
Member | Group | Host | Verdict | Sizing
TASK-WF-011 | FORGE-CERT-B | Oracle Server 1 | CERTIFY — NOT_SUPERSEDED; evidence pending | M · 3–6h
TASK-WF-012 | FORGE-CERT-B | Oracle Server 1 | CERTIFY — NOT_SUPERSEDED; evidence pending | S · 2–3h
TASK-WF-013 | FORGE-CERT-B | Oracle Server 1 | CERTIFY — NOT_SUPERSEDED; evidence pending | M · 3–6h
TASK-WF-014 | FORGE-CERT-B | Oracle Server 1 | CERTIFY — NOT_SUPERSEDED; evidence pending | M · 3–6h
TASK-FRG-003 | FORGE-CERT-B | Oracle Server 1 | CERTIFY — NOT_SUPERSEDED, narrowed core scope; evidence pending | M · 3–6h
TASK-FRG-010 | FORGE-CERT-B | Oracle Server 1 | BLOCKED until FRG-013, FRG-014 and FRG-016 settle; then certify | L · 6–8h
This reply covers Group 2 only — FORGE-CERT-B. Groups 3–6 will follow."

=== GROUP 3 — MEMORA-CERT ===
Title: "Batch 1c — Group 3 only: MEMORA-CERT"
"7 members · host Oracle Server 1:8002 · common defect: CI run URL + independent verdict missing"

"Live context for this reply — evidence from the connector tool results already in this conversation
- Memora is ACTIVE and running on Oracle Server 1:8002 — at the start of the work Memora PID was 1821570, then a fresh check gave PID 2058994, which proves at least one Memora service restart in that interval. PID must be re-verified at execution time; PIDs are not pinned release evidence. Memora is a live, healthy service on the target host.
- Forge is ACTIVE and running on Oracle Server 1:8006, PID 2059031 (fresh check in Group 2).
- Workspace state: workspace main is 0d3e7a4e4 with 44 dirty paths; latest main Actions head is b6accdf15246d67ec4f292bec7c04e39152cc187. No SHA is treated as a pinned release; the workspace SHA is dirty and different and must not be used as a substitute for a clean, verified GitHub Actions head SHA.
- No UNIVERSAL_TASKS.yaml / DESIGN_BRIEFS.md member text or evidence-pack text is in my visible tool results for these seven members. Every missing piece is therefore UNCONFIRMED-FROM-EXPORT. The live probe closes the gap either way.
- Common defect across all 7: CI run URL missing, independent verdict missing (self-reported by muse_ai). A health check never counts as the live probe."

"Group 3 disposition — summary
Member | Proposed task | Verdict | Sizing
TASK-REL-013 | TASK-REL-013-CERTIFY-R1 | CERTIFY — CI URL and independent verdict pending | S · 2–3h
TASK-REL-015 | TASK-REL-015-CERTIFY-R1 | CERTIFY — CI URL and independent verdict pending; MEM-009 dependency | S · 2–3h
TASK-REL-024 | TASK-REL-024-CERTIFY-R1 | CERTIFY — CI URL and independent verdict pending; deployment reference to reconcile | S · 2–3h
TASK-MEM-005-R3 | TASK-MEM-005-R3-CERTIFY-R1 | CERTIFY — ops_only read-only row check and independent verdict pending | S · 2–3h
TASK-IG2-MEM-01 | TASK-IG2-MEM-01-CERTIFY-R1 | CERTIFY — resolve PR #829 SHA, backfill CI pair and obtain independent verdict | M · 3–6h
TASK-IG2-MEM-02 | TASK-IG2-MEM-02-CERTIFY-R1 | CERTIFY — resolve PR #819 SHA, backfill CI pair and obtain independent verdict; P1 orthogonal/lower priority | S · 2–3h
TASK-MEM-009 | TASK-MEM-009-CERTIFY-R1 | CERTIFY — CI URL and independent verdict pending | M · 3–6h"

"1. TASK-REL-013 — Oracle 23ai native vector search + /health readiness underpin three-section recall
Proposed task: TASK-REL-013-CERTIFY-R1
Claim rule: When Memora performs three-section recall on Oracle Server 1:8002, the system must produce recall underpinned by Oracle 23ai native vector search and /health readiness, satisfying the three-section recall assertion, without falling back to a non-vector or unhealthy path.
Acceptance criteria
1. Given Memora is live on Oracle Server 1:8002, When a three-section recall is performed, Then Oracle 23ai native vector search must be the mechanism used. Fail if recall uses a different mechanism or vector search is not exercised.
2. Given /health is checked, When readiness is assessed, Then /health must report ready. Fail if /health reports not-ready or is not checked live.
3. Given all three sections are queried, When recall results are returned, Then all three sections must be represented. Fail if any section is missing or unrepresented.
4. Given the certification evidence is assembled, When the five evidence pieces are reviewed, Then the CI run URL and independent verdict must be present as backfilled below. Fail if either is missing or represented only by prose.
Sizing: S — 2–3 hours. Single-gap certification: CI URL + independent re-probe.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — three-section recall is core Memora behaviour.
dependencies: Memora live on Oracle Server 1:8002; Oracle 23ai vector search; /health endpoint; merged SHA 3058b718 (to reconcile, not to trust as proof).
Live proof route: Live vector-search recall probe on Oracle Server 1:8002 asserting three-section recall; backfill the CI run URL.
Five evidence pieces: (1) merged_commit_sha — 3058b718 as stated in the pre-audit; reconcile it to a full SHA in the repository history. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack; prose-only is not a pass. (3) deploy_proof — attach deployment evidence that REL-013 is in live Memora on Oracle Server 1:8002 (Nov 14 deployment as stated). (4) live_behavioral_probe — attach the live vector-search recall probe (three-section results, /health readiness). (5) independent_verdict — a named non-author verifier signs off; muse_ai self-report is insufficient."

"2. TASK-REL-015 — Alembic logging preservation + event_log.cloud_synced schema integrity
Proposed task: TASK-REL-015-CERTIFY-R1
Claim rule: When Memora runs on Oracle Server 1:8002, the system must preserve Alembic logging and maintain event_log.cloud_synced schema integrity, satisfying the schema-integrity assertions, without losing log records or corrupting the schema.
Acceptance criteria
1. Given Memora is live on Oracle Server 1:8002, When Alembic logging is checked, Then logging must be preserved. Fail if log records are lost or Alembic logging is absent.
2. Given the event_log table is inspected, When the cloud_synced column is checked, Then its schema must be intact. Fail if the schema is corrupted or the column is missing.
3. Given the alembic_version lag was later closed by MEM-009, When the current state is checked, Then the lag must be closed (or MEM-009 must be cited as the dependency that closed it). Fail if the lag remains open without a recorded closure.
4. Given the certification evidence is assembled, When the five evidence pieces are reviewed, Then the CI run URL and independent verdict must be present. Fail if either is missing.
Sizing: S — 2–3 hours. Single-gap certification.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — schema integrity is core Memora behaviour.
dependencies: Memora live on Oracle Server 1:8002; Alembic logging; event_log.cloud_synced schema; TASK-MEM-009 (alembic_version lag closure); merged SHA d7625d6b (to reconcile).
Live proof route: Live check of Alembic logging and the event_log.cloud_synced schema on Oracle Server 1:8002; backfill the CI run URL.
Five evidence pieces: (1) merged_commit_sha — d7625d6b as stated in the pre-audit; reconcile to a full SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL. (3) deploy_proof — attach deployment evidence that REL-015 is in live Memora on Oracle Server 1:8002 (Nov 14). (4) live_behavioral_probe — attach the live Alembic logging and schema check. (5) independent_verdict — a named non-author verifier signs off."

"3. TASK-REL-024 — Hybrid RRF graph-boost damping governs three-section search ranking
Proposed task: TASK-REL-024-CERTIFY-R1
Claim rule: When Memora ranks three-section search results on Oracle Server 1:8002, the system must apply hybrid RRF graph-boost damping in search_service.py so that the damping directly governs ranking, satisfying the ranking assertion, without ranking that ignores the damping.
Acceptance criteria
1. Given Memora is live on Oracle Server 1:8002, When a three-section search is performed, Then the ranking must reflect the RRF graph-boost damping. Fail if ranking is unchanged when damping is varied or if damping is not exercised.
2. Given search_service.py is the governing code, When ranking is checked, Then the damping in that file must be the mechanism. Fail if ranking is governed by a different mechanism.
3. Given the deployment reference workflow_dispatch deploy ID 43616544913 is cited without a URL, When the evidence is assembled, Then that reference must be reconciled to a clickable URL or replaced by a re-run validate pair. Fail if the ID is left as prose-only.
4. Given the certification evidence is assembled, When the five evidence pieces are reviewed, Then the CI run URL and independent verdict must be present. Fail if either is missing.
Sizing: S — 2–3 hours. Single-gap certification.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — search ranking is core Memora behaviour.
dependencies: Memora live on Oracle Server 1:8002; search_service.py RRF damping; merged SHA b9a33fb8 (to reconcile); deploy ID 43616544913 (to reconcile).
Live proof route: Live search-ranking probe on Oracle Server 1:8002 asserting the RRF graph-boost damping governs ranking; backfill the CI run URL.
Five evidence pieces: (1) merged_commit_sha — b9a33fb8 as stated; reconcile to a full SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL; reconcile deploy ID 43616544913 to a clickable URL. (3) deploy_proof — attach deployment evidence that REL-024 is in live Memora on Oracle Server 1:8002 (Nov 14). (4) live_behavioral_probe — attach the live search-ranking probe showing damping governs ranking. (5) independent_verdict — a named non-author verifier signs off."

"4. TASK-MEM-005-R3 — One-time futuris / sentinel / cortex Agent rows exist in Oracle ADB (READ-ONLY row check)
Proposed task: TASK-MEM-005-R3-CERTIFY-R1
Claim rule: When the verifier performs a read-only row check against Oracle ADB on Oracle Server 1:8002, the system must show that the one-time futuris, sentinel and cortex Agent rows exist, satisfying the row-existence assertion, without any code change, write, or seeding.
Acceptance criteria
1. Given Oracle ADB is accessible read-only on Oracle Server 1:8002, When the Agent rows are queried, Then the futuris row must exist. Fail if it is absent.
2. Given the same query, When the sentinel row is checked, Then it must exist. Fail if it is absent.
3. Given the same query, When the cortex row is checked, Then it must exist. Fail if it is absent.
4. Given this is a read-only certification, When the check is performed, Then no write, seeding, or code change may occur. Fail if any write is performed.
5. Given the ops_only exemption, When the evidence is assembled, Then the explicit ops_only CI exemption must be recorded with its justification (below). Fail if a fictitious CI run is invented or the exemption is unrecorded.
Sizing: S — 2–3 hours. A bounded read-only row check plus independent verdict.
Execution metadata: target_host: Oracle Server 1; task_class: ops_only; scoreboard_tier: P1_UNIVERSE — the Agent rows underpin the three-section memory system.
dependencies: Read-only Oracle ADB access on Oracle Server 1:8002; the three Agent row identities.
Live proof route: Read-only row check against Oracle ADB on Oracle Server 1:8002; assert the three Agent rows exist; record the ops_only exemption explicitly. (Executed and probed 403 -> 200 on Oracle Server 1, Nov 17, as stated in the pre-audit — to be reconciled, not trusted as proof.)
Five evidence pieces: (1) merged_commit_sha — N/A — explicit ops_only exemption. This is a one-time DB seeding record, not a code merge. (2) ci_run_url — N/A — explicit ops_only CI exemption. No PR/CI by design; record the exemption with its justification — do not invent a CI run. (3) deploy_proof — attach the original seeding operation record, where available, and the Nov 17 probe record (403 -> 200). (4) live_behavioral_probe — attach the read-only row-check evidence (query, three rows, timestamps). (5) independent_verdict — a named non-author verifier signs off."

"5. TASK-IG2-MEM-01 — BM25 + /v1/capture/* loop; EPISODIC -> SEMANTIC promotion composes with three-section sweeps
Proposed task: TASK-IG2-MEM-01-CERTIFY-R1
Claim rule: When Memora captures via BM25 and /v1/capture/* on Oracle Server 1:8002, the system must keep the capture loop active and its EPISODIC -> SEMANTIC promotion must compose cleanly with three-section promotion sweeps, satisfying the composition assertion, without breaking either promotion path.
Acceptance criteria
1. Given Memora is live on Oracle Server 1:8002, When BM25 + /v1/capture/* is exercised, Then the capture loop must remain active. Fail if the loop is inactive or the capture fails.
2. Given a capture is made, When EPISODIC -> SEMANTIC promotion runs, Then it must complete. Fail if promotion stalls or fails.
3. Given three-section promotion sweeps run, When they interact with EPISODIC -> SEMANTIC promotion, Then the two must compose cleanly. Fail if either promotion corrupts or blocks the other.
4. Given the validate pair failed as 'flake', When CI evidence is assembled, Then the pair must be re-run on current main and linked (not dismissed as a flake). Fail if the flake is left unexplained or the re-run is missing.
5. Given PR #829 is cited, When the merge identity is resolved, Then the full merge SHA must be recorded. Fail if the SHA remains omitted.
Sizing: M — 3–6 hours. Two promotion paths plus CI/merge reconciliation.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — capture/promotion is core Memora behaviour.
dependencies: Memora live on Oracle Server 1:8002; BM25 + /v1/capture/* loop; three-section promotion sweeps; PR #829 (merge SHA omitted — to resolve).
Live proof route: Live BM25 + /v1/capture/* probe on Oracle Server 1:8002 asserting EPISODIC -> SEMANTIC promotion composes with three-section sweeps; backfill CI URLs and the merge SHA.
Five evidence pieces: (1) merged_commit_sha — resolve PR #829 to its full merge SHA. (2) ci_run_url — re-run the validate pair on current main and link both runs; the earlier 'flake' failure must be explained or superseded by a passing re-run. (3) deploy_proof — attach deployment evidence that IG2-MEM-01 is in live Memora on Oracle Server 1:8002 (probed Nov 17). (4) live_behavioral_probe — attach the live BM25/capture probe (capture, promotion, sweep composition). (5) independent_verdict — a named non-author verifier signs off on the post-fix live leg."

"6. TASK-IG2-MEM-02 — Procedural /v1/skills/* loop independent of three-section memory (P1 orthogonal, lower priority)
Proposed task: TASK-IG2-MEM-02-CERTIFY-R1
Claim rule: When Memora exercises the procedural /v1/skills/* loop on Oracle Server 1:8002, the system must run it independently of three-section memory, satisfying the independence assertion, without the skills loop being superseded by or interfering with three-section memory.
Acceptance criteria
1. Given Memora is live on Oracle Server 1:8002, When /v1/skills/* is exercised, Then the procedural loop must run. Fail if it does not run or is superseded.
2. Given three-section memory is active, When the skills loop runs, Then it must remain independent. Fail if it depends on or interferes with three-section memory.
3. Given the validate pair failed as 'flake', When CI evidence is assembled, Then the pair must be re-run on current main and linked. Fail if the flake is left unexplained.
4. Given PR #819 is cited, When the merge identity is resolved, Then the full merge SHA must be recorded. Fail if the SHA remains omitted.
Sizing: S — 2–3 hours. A focused independence probe plus CI/merge backfill. Lower priority than core recall/promotion work (P1 orthogonal) — sequence after IG2-MEM-01 and the core recall members.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — P1 orthogonal; lower priority than core recall/promotion, but not P2 hygiene (it is a live loop, not a cosmetic cleanup).
dependencies: Memora live on Oracle Server 1:8002; /v1/skills/* loop; three-section memory; PR #819 (merge SHA omitted — to resolve).
Live proof route: Live /v1/skills/* probe on Oracle Server 1:8002 asserting the procedural loop runs independently of three-section memory; backfill CI URLs and the merge SHA.
Five evidence pieces: (1) merged_commit_sha — resolve PR #819 to its full merge SHA. (2) ci_run_url — re-run the validate pair on current main and link both runs. (3) deploy_proof — attach deployment evidence that IG2-MEM-02 is in live Memora on Oracle Server 1:8002 (probed Nov 17). (4) live_behavioral_probe — attach the live /v1/skills/* independence probe. (5) independent_verdict — a named non-author verifier signs off on the post-fix live leg."

"7. TASK-MEM-009 — Systemic deploy/boot Alembic migration guard on Oracle Server 1
Proposed task: TASK-MEM-009-CERTIFY-R1
Claim rule: When Memora deploys or boots on Oracle Server 1, the system must run the Alembic migration guard, satisfying the migration-guard assertion, without booting on an unmigrated schema.
Acceptance criteria
1. Given Memora deploys or boots on Oracle Server 1, When the boot sequence runs, Then the Alembic migration guard must run. Fail if the guard is skipped or absent.
2. Given the guard runs, When a migration is pending, Then it must be applied or the boot must fail safely. Fail if the service boots on an unmigrated schema.
3. Given mem009.conf ExecStartPre is the stated mechanism, When the boot is inspected, Then ExecStartPre must invoke the guard. Fail if ExecStartPre is absent or does not invoke the guard.
4. Given the alembic_version lag closed by MEM-009, When the current version is checked, Then it must match the expected migration head. Fail if the version lags without explanation.
5. Given the certification evidence is assembled, When the five evidence pieces are reviewed, Then the CI run URL and independent verdict must be present. Fail if either is missing.
Sizing: M — 3–6 hours. Deploy/boot behaviour plus migration-guard and version reconciliation.
Execution metadata: target_host: Oracle Server 1; task_class: live_service; scoreboard_tier: P1_UNIVERSE — a systemic deploy/boot guard is core Memora reliability.
dependencies: Memora live on Oracle Server 1:8002; mem009.conf ExecStartPre; Alembic migration head; merged SHA eb6d74ca (to reconcile).
Live proof route: Live deploy/boot probe on Oracle Server 1:8002 asserting the Alembic migration guard runs; backfill the CI run URL.
Five evidence pieces: (1) merged_commit_sha — eb6d74ca as stated; reconcile to a full SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL. (3) deploy_proof — attach deployment evidence (mem009.conf ExecStartPre) that MEM-009 is in live Memora on Oracle Server 1 (Nov 17). (4) live_behavioral_probe — attach the live deploy/boot probe showing the guard runs. (5) independent_verdict — a named non-author verifier signs off."

"Group 3 disposition
Member | Group | Host | Verdict | Sizing
TASK-REL-013 | MEMORA-CERT | Oracle Server 1 | CERTIFY — CI URL and independent verdict pending | S · 2–3h
TASK-REL-015 | MEMORA-CERT | Oracle Server 1 | CERTIFY — CI URL and independent verdict pending; MEM-009 dependency | S · 2–3h
TASK-REL-024 | MEMORA-CERT | Oracle Server 1 | CERTIFY — CI URL and independent verdict pending; deployment reference to reconcile | S · 2–3h
TASK-MEM-005-R3 | MEMORA-CERT | Oracle Server 1 | CERTIFY — ops_only read-only row check and independent verdict pending | S · 2–3h
TASK-IG2-MEM-01 | MEMORA-CERT | Oracle Server 1 | CERTIFY — resolve PR #829 SHA, backfill CI pair and obtain independent verdict | M · 3–6h
TASK-IG2-MEM-02 | MEMORA-CERT | Oracle Server 1 | CERTIFY — resolve PR #819 SHA, backfill CI pair and obtain independent verdict; P1 orthogonal/lower priority | S · 2–3h
TASK-MEM-009 | MEMORA-CERT | Oracle Server 1 | CERTIFY — CI URL and independent verdict pending | M · 3–6h
This reply covers Group 3 only — MEMORA-CERT. Groups 4–6 will follow."

=== GROUP 4 — SENTINEL-CERT ===
Title: "Batch 1c — Group 4 only: SENTINEL-CERT"
"4 members · host discrepancy explicitly retained"

"Host reconciliation — important
The group header names Oracle Server 1:8008, but that cannot be used as the execution host for every member. The member-specific proof routes in my instruction use Oracle Server 1 + Oracle Server 2 for SEN-015, Oracle Server 2 for SEN-017, Oracle Server 1 + Oracle Server 2 timers for SEN-010, and Oracle Server 1 Memora (S1:8002) for SEN-003.
There is also a conflict in the retained live evidence: the earlier connector lookup for Sentinel.service resolved to Oracle Server 2, but its recorded output was Loaded: masked; Active: inactive (dead). That does not establish that the service was running on S2, and it does not establish S1:8008 as active either. Your current instruction describes Sentinel as running on S2, while the retained connector output for S2 recorded the service as masked and inactive. I have not silently treated either host as a verified active Sentinel service.
The strict target_host field below is one enum value per member. Where the member's proof route spans both servers, the primary/coordinating host is the target_host value and the proof route states the second host explicitly. Thus, S1:8008 remains the group label, not a universal execution target. No sleeping or unverified copy can substitute for the member's named host. The source claims and member facts are design input to be reconciled, not already-verified proof.
Common evidence rule: SEN-015 and SEN-017 are ops_only, so they receive explicit CI exemptions — not fictitious CI links. SEN-010 and SEN-003 are code/service members and must backfill CI URLs."

"1. TASK-SEN-015 — OCI port hardening, rpcbind and stale S1 Swarm rules
Proposed task: TASK-SEN-015-CERTIFY-R1
Claim rule: When the operations verifier inspects the Oracle Server 1 and Oracle Server 2 network-security state … [truncated in page view]
Acceptance criteria
1. Given the canonical SEN-015 security baseline and the intended interfaces are identified, When the verifier checks inbound TCP/10000 on S1 and S2, Then the effective network policy must block the port on both servers. Fail if either server exposes it through an active listener or effective inbound rule, or if only one server is checked.
2. Given rpcbind is part of the SEN-015 hardening scope, When the verifier inspects rpcbind service state and TCP/111 on S1 and S2, Then rpcbind must be masked and TCP/111 must not be reachable on either server. Fail if rpcbind is enabled/running contrary to the approved baseline, TCP/111 is reachable, or the check is one-host only.
3. Given the stale Docker Swarm UFW rules were removed from S1, When the effective UFW ruleset and relevant host firewall state are inspected on Oracle Server 1, Then the identified stale Swarm rules must be absent. Fail if any targeted stale rule remains, is shadowed but still effective, or the inspected ruleset is not the effective one.
4. Given SEN-015 covers both Oracle hosts, When the evidence bundle is reviewed, Then it must contain distinct host identity and result evidence for S1 and S2, plus the S1-specific stale-rule evidence. Fail if evidence from one host is reused as proof for the other or if the output does not identify the checked host.
5. Given the task is a read-only certification, When the probes are executed, Then they must inspect configuration, service state and effective reachability without changing UFW rules, service state, or firewall policy. Fail if any state-changing remediation is run as part of this task.
Sizing: S — 2–3 hours. This is a bounded cross-host, read-only security-state verification.
Execution metadata: target_host: Oracle Server 1 — primary/coordinating target; the live proof route must also inspect Oracle Server 2. task_class: ops_only. scoreboard_tier: P1_UNIVERSE — inbound exposure and rpcbind hardening are security requirements, not merely hygiene. dependencies: read-only access to both Oracle hosts; authoritative SEN-015 baseline identifying the targeted stale rules and interfaces.
Live proof route: On both S1 and S2, record host identity, interface/address context, effective inbound rules and TCP/10000 reachability; check rpcbind masked and TCP/111 closed on both; on S1, separately inspect the effective UFW rules and verify the targeted stale Docker Swarm rules are absent.
Five evidence pieces: (1) merged_commit_sha — N/A — explicit ops_only exemption. SEN-015 is an operational hardening record, not a code merge. Record the original firewall/service-change operation evidence, where available. (2) ci_run_url — N/A — explicit ops_only CI exemption. No code or PR is being certified. This exemption is justified by the read-only operational scope; an unrecorded CI run is not a pass. (3) deploy_proof — record the original hardening operation/audit evidence, where available, and the post-change host state. (4) live_behavioral_probe — attach S1 and S2 host identities, effective firewall evidence, TCP/10000 reachability results, rpcbind/TCP/111 results, and S1 stale-rule absence. (5) independent_verdict — a named non-author security verifier signs off on the evidence for both hosts and confirms that no state-changing remediation was run."

"2. TASK-SEN-017 — S2 stale Docker/Swarm UFW rules absent
Proposed task: TASK-SEN-017-CERTIFY-R1
Claim rule: When the operations verifier inspects Oracle Server 2's effective UFW ruleset under the current host … [truncated in page view]
Acceptance criteria
1. Given the current Oracle Server 2 host identity and active interfaces are established, When the effective UFW ruleset is inspected, Then the stale SEN-017 rules for ports 2377, 7946 and 4789 must be absent. Fail if any targeted stale rule remains in the effective ruleset or if only an inactive or unrelated ruleset is inspected.
2. Given the current firewall rules have been collected, When each targeted port and its relevant protocol/rule entries are compared with the SEN-017 baseline, Then no stale Docker/Swarm allow rule may remain. Fail if a targeted port is omitted, a protocol-specific rule is overlooked, or the comparison uses an incomplete baseline.
3. Given the pre-audit health checks referenced the old S2 8008/8009/8010 layout, When the verifier validates the host and network context, Then the check must identify the current S2 interfaces and effective firewall policy independently of those historical ports. Fail if those historical ports are treated as proof of current UFW state or current Sentinel service identity.
4. Given the SEN-017 task is an ops-only post-cleanup certification, When the verification is performed, Then all checks must be read-only and leave S2 firewall rules unchanged. Fail if the verifier adds, deletes, reloads or rewrites UFW rules during the certification.
Sizing: S — 2–3 hours. This is a single-host read-only firewall verification, with extra care required to avoid treating the old layout as current evidence.
Execution metadata: target_host: Oracle Server 2. task_class: ops_only. scoreboard_tier: P1_UNIVERSE — removal of stale exposed Swarm ports is security hardening, not a cosmetic cleanup. dependencies: read-only access to Oracle Server 2; current S2 interface/address inventory; authoritative SEN-017 baseline.
Live proof route: Run the read-only firewall inspection on Oracle Server 2. Capture the host identity and current interfaces first, then inspect the effective UFW ruleset and confirm 2377/7946/4789 are absent. The Sentinel.service state discrepancy remains separate from this firewall claim.
Five evidence pieces: (1) merged_commit_sha — N/A — explicit ops_only exemption. This is an operational firewall cleanup, not a code merge. Record the original cleanup operation/audit evidence. (2) ci_run_url — N/A — explicit ops_only CI exemption. No code or PR change is within this member's scope. The exception must be labelled ops_only; an unrecorded CI run is not a pass. (3) deploy_proof — attach the original S2 firewall-cleanup operation record or configuration audit, if available, and the post-change host state. (4) live_behavioral_probe — attach the current S2 host/interface identity, complete effective UFW evidence relevant to the targeted ports, and the read-only method. (5) independent_verdict — a named non-author verifier checks the actual S2 evidence and confirms each required port/rule is absent."

"3. TASK-SEN-010 — fleet-health-watcher liveness mode and timer spam fix
Proposed task: TASK-SEN-010-CERTIFY-R1
Claim rule: When the fleet-health-watcher is invoked in --status liveness mode and its configured timers execute on Oracle Server 1 and Oracle Server 2, the system must … [truncated in page view] :last -key spam defect, satisfying the expected timer, status-output and log-behaviour assertions on both hosts …
Acceptance criteria
1. Given the deployed SEN-010 watcher binary/script and its expected status semantics are identified, When fleet-health-watcher --status is invoked on S1 and S2, Then each host must report the actual liveness state accurately without triggering a restart or other mutation. Fail if either host reports false liveness, if output is not tied to that host, or if --status changes service state.
2. Given the SEN-010 timers are configured on both hosts, When the systemd timer and associated service state are inspected on S1 and S2, Then the expected timers must be present and their observed execution state must match the approved current state. Fail if a timer is missing, disabled unexpectedly, attached to the wrong service, or checked only on one host.
3. Given the timers execute their normal watcher path, When their resulting logs are inspected over the agreed observation window, Then the fixed :last -key spam must not recur. Fail if the known spam pattern recurs or if broad log filtering hides it.
4. Given watcher status and timer output have been captured, When the evidence is correlated across the two servers, Then each status result and timer execution must be attributable to its specific host and execution time. Fail if S1 evidence is reused for S2, or if logs cannot be correlated to the timer execution.
5. Given the code change was recorded as a direct commit c42c8a3b, When CI certification is assembled, Then the direct commit must be resolved to its full SHA and the required validation pair must be linked to it (or to a verified current-main SHA containing it). Fail if the abbreviated SHA is treated as a complete identity, if only an unsuccessful sandbox test is attached, or if the CI pair is missing.
Sizing: M — 3–6 hours. Both hosts' timers and status mode need behavioural verification, and the direct-commit CI backfill (sandbox pytest had 7 EPERM errors) needs reconciliation.
Execution metadata: target_host: Oracle Server 1 — primary coordination target; the proof route must cover both S1 and S2. task_class: live_service. scoreboard_tier: P1_UNIVERSE — accurate fleet liveness reporting and timer behaviour support operational visibility across the fleet. dependencies: the deployed watcher on both servers; current timer/service inventory for each host; canonical SEN-010 --status output and spam signature; full commit identity for c42c8a3b; ability to run/backfill both validation jobs.
Live proof route: On S1 and S2 separately, invoke fleet-health-watcher --status and capture output with host identity and timestamp. Inspect the current systemd timer and associated service state on each host, and check logs for the :last -key spam signature during the agreed observation window without suppressing unrelated messages. Do not infer S1:8008 Sentinel service state from this watcher check.
Five evidence pieces: (1) merged_commit_sha — resolve direct commit c42c8a3b to its full SHA. Verify that the full commit exists in the intended repository history and is included in the deployed watcher. (2) ci_run_url — backfill both validation jobs against the resolved direct-commit SHA or a verified current-main SHA containing it; the sandbox pytest with 7 EPERM errors is not a pass. (3) deploy_proof — attach the deployment/configuration evidence showing the watcher version and timer setup on S1 and S2. (4) live_behavioral_probe — attach both hosts' --status output, timer/service inventory, timer execution evidence and log-window analysis showing no recurrence of :last -key spam. (5) independent_verdict — a named non-author verifier reviews the full commit, both passing CI URLs, deployment identity on both hosts, and the live probe."

"4. TASK-SEN-003 — Oracle FK-cascade hard-delete fix in Memora
Proposed task: TASK-SEN-003-CERTIFY-R1
Claim rule: When Memora performs a hard-delete operation on an eligible parent record in Oracle ADB under the SEN-003 … [truncated in page view]
Acceptance criteria
1. Given the SEN-003 parent/child schema and the declared cascade relationships are identified, When a disposable parent record with its required child records is created in an isolated test context, Then the fixture must establish the expected foreign-key relationships before deletion is attempted. Fail if the fixture does not represent the declared schema or if it uses unrelated or unverified relationships.
2. Given the valid disposable parent/child fixture exists, When Memora invokes the same hard-delete path covered by SEN-003, Then the parent must be deleted and the declared cascade child rows must be removed by the database relationship (not by manual application deletion). Fail if the parent remains, a required child remains, or the application manually deletes children in a way that masks a missing cascade.
3. Given the cascade operation has completed, When the relevant parent and child tables are queried, Then no orphan child rows may remain for the deleted parent and unrelated records must remain unchanged. Fail if any orphan remains or if the operation deletes rows outside the disposable fixture.
4. Given the pre-audit reported a 13/13 live probe, When the current certification probe is run, Then the complete canonical 13-case regression set must be re-executed or its exact fixture and result set must be reproduced and attached. Fail if only the historical 13/13 claim is cited, if any case is skipped without an explicit scope reason, or if the result set is prose-only.
5. Given PRs #633, #654 and #657 are part of the recorded fix history, When the member's source and validation lineage are reconciled, Then each PR's merge identity and its relationship to the deployed SEN-003 code must be documented, including the omitted PR #633 merge SHA. Fail if the #633 SHA remains unresolved or if unrelated PRs are treated as substitutes.
Sizing: M — 3–6 hours. This is a focused Memora database re-probe, but the three PRs, omitted #633 SHA and multiple evidence pieces need reconciliation.
Execution metadata: target_host: Oracle Server 1. task_class: live_service. scoreboard_tier: P1_UNIVERSE — foreign-key cascade correctness is a data-integrity requirement for Memora. dependencies: Memora active on S1:8002; actual SEN-003 schema and cascade constraints; isolated or disposable data context; PR #633/#654/#657 merge identities; deployed candidate e631c2e4 (to resolve to a full SHA).
Live proof route: Run the FK-cascade probe against Memora on Oracle Server 1:8002, not against Sentinel S1:8008 or the S2 Sentinel service. Use disposable records or an isolated test context; verify parent deletion, cascade child removal, no orphans, and no unrelated deletions; re-run the 13-case set.
Five evidence pieces: (1) merged_commit_sha — resolve PRs #633, #654 and #657 to their actual merge commits and full SHAs. In particular, backfill the omitted PR #633 merge SHA. Verify which changes are contained in deployed candidate e631c2e4, resolve that candidate to a full SHA and record the ancestry/containment relationship. Do not leave the #633 SHA unresolved. (2) ci_run_url — attach clickable passing validation-job URLs for the relevant PR merge SHA(s), including PR #633, #654 and #657 as applicable; re-run the validate pair on current main if the original runs cannot be located. (3) deploy_proof — reconcile deployed candidate e631c2e4 to its full SHA and attach deployment evidence showing that the Memora service on S1:8002 contains the SEN-003 fix. (4) live_behavioral_probe — attach the isolated parent/child fixture, hard-delete request, database before/after results, no-orphan check, and the 13-case regression results. (5) independent_verdict — the unnamed sen003-reverify3 crew is insufficient as a final verifier record. Obtain a named non-author verifier who was not the owner (muse_ai) and who independently reviews the probe and CI evidence."

"Group 4 disposition
Member | Group | Host | Verdict | Sizing
TASK-SEN-015 | SENTINEL-CERT | Oracle Server 1 (probe S1 + S2) | CERTIFY — ops_only; read-only two-host security verification and independent verdict pending | S · 2–3h
TASK-SEN-017 | SENTINEL-CERT | Oracle Server 2 | CERTIFY — ops_only; S2 firewall verification and independent verdict pending | S · 2–3h
TASK-SEN-010 | SENTINEL-CERT | Oracle Server 1 (probe S1 + S2 timers) | CERTIFY — resolve full c42c8a3b SHA, backfill CI pair and obtain independent verdict | M · 3–6h
TASK-SEN-003 | SENTINEL-CERT | Oracle Server 1 (Memora S1:8002) | CERTIFY — resolve PR #633 merge SHA, backfill CI URLs and obtain named independent verdict | M · 3–6h
Certification boundary: none of these designs constitutes a completed certification. SEN-015 and SEN-017 use explicit ops_only exemptions for code merge/CI evidence; their read-only live checks and independent verdict remain mandatory. The Sentinel host discrepancy remains explicitly unresolved in this reply: the group label says S1:8008, your current instruction describes Sentinel as running on S2, while the retained connector output for S2 recorded the service as masked and inactive. I have not silently treated either host as a verified active Sentinel service.
This reply covers Group 4 only — SENTINEL-CERT. Groups 5–6 will follow."

=== GROUPS 5 AND 6 ===
Title: "Batch 1c — Groups 5 and 6: final certification designs"

"Group 5 — INFERENCE-CERT
TASK-REL-052 — current-main CI validation after PR #871
Proposed task: TASK-REL-052-CERTIFY-R1
Claim rule: When GitHub Actions validates the FRIDAY Universe main branch after the PR #871 AST-boundary fix has … [truncated in page view]
Scope: ci_only. This member certifies the CI boundary re-fixed in PR #871, which supersedes REL-042 because the same AST boundary broke again 3 days later and was re-fixed in PR #871. No deployment or live-service behavioural probe owed.
The two required validation checks: (1) Validate fleet layout and mirror safety — the check within the Monorepo Structure and Safety CI workflow. (2) Python 3.11+ Import Gate. The retained Actions inventory identifies these validation checks, but the available evidence does not establish that the two raw run IDs map to these two checks — the mapping must be confirmed by opening each run page (see AC 2 and the ci_run_url piece below).
Acceptance criteria
1. Given PR #871 is the claimed re-fix for the AST boundary and its merge record is available, When its merge identity is resolved, Then the full merge SHA must be recorded and shown to be an ancestor of the current main commit selected for validation. Fail if PR #871 is not merged, the SHA cannot be resolved, or the tested main commit does not contain the fix.
2. Given raw Actions run IDs 44028593923 and 44028593961 are recorded in the pre-audit, When their run pages are opened, Then their clickable URLs, workflow/check names, head SHAs, statuses and conclusions must be captured. Fail if either run is not one of the two required validation checks, targets a pre-fix or unrelated SHA, or is represented only by prose.
3. Given the current main commit contains the PR #871 fix, When Validate fleet layout and mirror safety runs against that commit, Then the check must complete successfully with its actual validation steps executed. Fail if it is skipped, cancelled, fails, or passes only on a different SHA.
4. Given the same current main commit is selected, When Python 3.11+ Import Gate runs against it, Then the import gate must complete successfully. Fail if it is skipped, cancelled, fails, or passes only on a different SHA.
5. Given both validation checks have completed, When their run evidence is assembled, Then both clickable run URLs must identify the same current-main head SHA containing PR #871 and show successful conclusions. Fail if the two runs target different SHAs, one is missing, or either result is represented only by prose.
6. Given the evidence bundle is complete, When an independent non-author verifier reviews it, Then the verifier must confirm the PR #871 ancestry, both check names, both successful conclusions and the shared current-main SHA. Fail if the verdict is self-certified by muse_ai or does not identify the verifier.
Sizing: S — 2–3 hours. This is CI evidence reconciliation and current-main validation, not a runtime rebuild.
Execution metadata: target_host: GitHub-CI. task_class: ci_only. scoreboard_tier: P1_UNIVERSE — the recurring AST-boundary failure affects repository validation and must be proven fixed on current main. dependencies: PR #871 merged; its full merge SHA resolved; access to the repository's Actions run pages; a current-main head SHA containing PR #871.
Live proof route: None owed. This task is CI-only. The proof is the two successful Actions runs on the same current-main head SHA. The latest main Actions head in the retained evidence, b6accdf15246d67ec4f292bec7c04e39152cc187, is a candidate reference only: at certification time confirm that it is still the relevant current-main head and contains PR #871. The workspace main SHA 0d3e7a4e4 was dirty and different; it must not be used as a substitute for a clean, verified GitHub Actions head SHA.
Five evidence pieces: (1) merged_commit_sha — resolve PR #871 to its full merge SHA; verify its commit object and ancestry to the current-main SHA selected for validation. (2) ci_run_url — construct and attach the two run URLs from the raw IDs: https://github.com/surendra2304/FRIDAY-Universe/actions/runs/44028593923 and https://github.com/surendra2304/FRIDAY-Universe/actions/runs/44028593961 — Open each and record its displayed workflow/check name, head SHA, completion status and conclusion. Do not assume the ID-to-check mapping; confirm it from the run pages. If either ID does not map to a required check, re-run the validate pair on current main and link the new runs. (3) deploy_proof — N/A — explicit ci_only exemption. This record is a CI validation certification and owes no deployment. Record this exemption as part of the evidence. (4) live_behavioral_probe — N/A — explicit ci_only exemption. No runtime live-service probe is owed. The equivalent proof is the two named validation checks passing on the same current-main SHA. (5) independent_verdict — obtain a named non-author verifier who independently opens both Actions runs, confirms the check names, head SHAs and successful conclusions, and signs off. muse_ai self-report is insufficient."

"Group 6 — OTHER-CERT
TASK-SEC-002 — one-time Git history secret-purge verification
Proposed task: TASK-SEC-002-CERTIFY-R1
Claim rule: When an independent security verifier scans the complete reachable Git history of surendra2304/FRIDAY-Universe after the recorded git-filter-repo purge, the system must produce a redacted history-scan report demonstrating zero confirmed live secrets … [truncated in page view]
Scope: ops_only. The history rewrite is a one-time historical operation. This certification verifies its result; it must never rerun the rewrite.
Acceptance criteria
1. Given the repository is identified as https://github.com/surendra2304/FRIDAY-Universe.git, When a fresh, full-depth clone is prepared for scanning, Then the clone must be non-shallow and the fetched branch, tag and accessible pull-request refs must be recorded. Fail if the clone is shallow, the fetch is incomplete, or the scan's ref coverage cannot be established.
2. Given the full-depth clone and ref manifest are ready, When the prescribed Gitleaks history scan is run once, Then the scan must examine all commits reachable from the fetched refs and produce a redacted machine-readable report. Fail if it scans only the checked-out branch, omits reachable refs, emits unredacted secret values, or does not produce a report.
3. Given the Gitleaks report is produced, When findings are reviewed against the authorised credential status, Then the result must establish zero confirmed live secrets in the scanned repository history. Fail if any live credential is found, any potential live finding remains unclassified, or the report cannot be tied to the scanned refs.
4. Given the original purge is recorded as a completed operation, When the repository refs and available operation evidence are reconciled, Then the post-purge ref state must be consistent with the recorded history-rewrite completion. Fail if the evidence shows stale affected refs still reachable, or if the original operation cannot be substantiated.
5. Given this task certifies a historical operation, When the acceptance procedure is executed, Then it must be strictly read-only with respect to repository history and remote refs. Fail if anyone runs git-filter-repo, force-pushes rewritten refs, resets or rewrites repository history, or otherwise changes the repository history.
6. Given the scan and operation evidence are assembled, When the final review is performed, Then a named non-author and non-executor security verifier must sign the result. Fail if the verdict is attributed only to Claude, Zai, or the unnamed 'post-merge pass session.'
Sizing: S — 2–3 hours. This is one full-history scan, coverage/report review and independent sign-off. Any unresolved live-secret finding is out of scope for this certification task and must be handled as a separate incident.
Execution metadata: target_host: GitHub-CI — the strict host enum has no fleet-wide or repository-host value. GitHub-CI is the closest valid target; the scan target is the repository itself, stated explicitly below. task_class: ops_only. scoreboard_tier: P1_UNIVERSE — secret exposure in repository history is a security-critical risk, not a cosmetic hygiene issue. dependencies: read access to the exact repository; a full-depth clone with access to the relevant refs; a pinned Gitleaks version (record the version used).
Exact repository and read-only live proof route: Scan target: https://github.com/surendra2304/FRIDAY-Universe — Prepare a fresh local clone on the GitHub-CI runner, fetch branches and tags, and fetch accessible GitHub pull-request refs; then run a single prescribed history scan (code block in the reply): git clone --no-single-branch https://github.com/surendra2304/FRIDAY-Universe.git /tmp/FRIDAY-Universe [plus the prescribed Gitleaks history scan command as shown in the reply's code block — the page view truncated the Gitleaks invocation itself; run the prescribed Gitleaks history scan once against that full-depth clone, with redaction on]. Capture the scan's exit code and report. A clean pass requires zero confirmed live-secret findings. The scan's claim is bounded to commits reachable through the fetched repository refs at scan time. It does not prove anything about refs that were not fetched or about secrets outside the repository.
Forbidden acceptance actions: do not run git-filter-repo, git push --force, history reset/rewrite, credential insertion, or any other ref-mutating remediation. A failed scan is an incident to triage, not a prompt to re-run the purge.
Five evidence pieces: (1) merged_commit_sha — N/A — explicit ops_only exemption. There is no code merge for this historical repository-maintenance operation. Record the original git-filter-repo operation identifier and the post-rewrite ref-head manifest as provenance; do not mislabel a ref-head as a merge SHA. (2) ci_run_url — N/A — explicit ops_only CI exemption. This task certifies a one-time Git history operation through a read-only scan, not a code change or CI-gated merge. (3) deploy_proof — N/A — no runtime deployment for this ops_only task. Attach the available history-rewrite operation record and the post-purge origin/ref evidence showing the rewrite completed. (4) live_behavioral_probe — attach the exact repository URL, clone/ref manifest, non-shallow confirmation, Gitleaks version, exact scan command, exit code and redacted report. (5) independent_verdict — the previous unnamed 'post-merge pass session' is not sufficient. Obtain a named security verifier who was not the owner (Claude) or the executor (Zai) and who independently reviews the scan report and signs off. The source records the original history-purge milestone as owned by Claude and executed by Zai, but neither can be the certifying verifier."

"Group 5 and 6 disposition
Member | Group | Host | Verdict | Sizing
TASK-REL-052 | INFERENCE-CERT | GitHub-CI | CERTIFY — attach both validation URLs, prove current-main SHA contains PR #871, obtain independent verdict | S · 2–3h
TASK-SEC-002 | OTHER-CERT | GitHub-CI | CERTIFY — explicit ops_only; read-only full-history scan and named independent verdict pending | S · 2–3h"

"Final combined disposition — all 24 members
The verdict column describes the disposition of each certification design, not a claim that the underlying member has already passed certification. All members remain pending CI backfill, SHA reconciliation, live re-probe and/or independent verdict as stated per member.
Member | Group | Host | Verdict | Sizing
TASK-REL-011 | FORGE-CERT-A | Oracle Server 1 | CERTIFY — evidence reconciliation and independent verdict pending | S · 2–3h
TASK-REL-019 | FORGE-CERT-A | Oracle Server 1 | CERTIFY — evidence reconciliation and independent verdict pending | M · 3–6h
TASK-REL-028 | FORGE-CERT-A | Oracle Server 1 | CERTIFY — evidence reconciliation and independent verdict pending | M · 3–6h
TASK-FRG-012 | FORGE-CERT-A | Oracle Server 1 | CERTIFY — evidence reconciliation and independent verdict pending | M · 3–6h
TASK-FRG-011 | FORGE-CERT-A | Oracle Server 1 | CERTIFY — narrowed verdict invariant only; evidence pending | M · 3–6h
TASK-WF-011 | FORGE-CERT-B | Oracle Server 1 | CERTIFY — NOT_SUPERSEDED; evidence pending | M · 3–6h
TASK-WF-012 | FORGE-CERT-B | Oracle Server 1 | CERTIFY — NOT_SUPERSEDED; evidence pending | S · 2–3h
TASK-WF-013 | FORGE-CERT-B | Oracle Server 1 | CERTIFY — NOT_SUPERSEDED; evidence pending | M · 3–6h
TASK-WF-014 | FORGE-CERT-B | Oracle Server 1 | CERTIFY — NOT_SUPERSEDED; evidence pending | M · 3–6h
TASK-FRG-003 | FORGE-CERT-B | Oracle Server 1 | CERTIFY — NOT_SUPERSEDED, narrowed core scope; evidence pending | M · 3–6h
TASK-FRG-010 | FORGE-CERT-B | Oracle Server 1 | BLOCKED until FRG-013, FRG-014 and FRG-016 settle; then certify | L · 6–8h
TASK-REL-013 | MEMORA-CERT | Oracle Server 1 | CERTIFY — CI URL and independent verdict pending | S · 2–3h
TASK-REL-015 | MEMORA-CERT | Oracle Server 1 | CERTIFY — CI URL and independent verdict pending; MEM-009 dependency | S · 2–3h
TASK-REL-024 | MEMORA-CERT | Oracle Server 1 | CERTIFY — CI URL and independent verdict pending; deployment reference to reconcile | S · 2–3h
TASK-MEM-005-R3 | MEMORA-CERT | Oracle Server 1 | CERTIFY — ops_only read-only row check and independent verdict pending | S · 2–3h
TASK-IG2-MEM-01 | MEMORA-CERT | Oracle Server 1 | CERTIFY — resolve PR #829 SHA, backfill CI pair and obtain independent verdict | M · 3–6h
TASK-IG2-MEM-02 | MEMORA-CERT | Oracle Server 1 | CERTIFY — resolve PR #819 SHA, backfill CI pair and obtain independent verdict; P1 orthogonal/lower priority | S · 2–3h
TASK-MEM-009 | MEMORA-CERT | Oracle Server 1 | CERTIFY — CI URL and independent verdict pending | M · 3–6h
TASK-SEN-015 | SENTINEL-CERT | Oracle Server 1 (probe S1 + S2) | CERTIFY — ops_only; read-only two-host security verification pending | S · 2–3h
TASK-SEN-017 | SENTINEL-CERT | Oracle Server 2 | CERTIFY — ops_only; S2 firewall verification pending | S · 2–3h
TASK-SEN-010 | SENTINEL-CERT | Oracle Server 1 (probe S1 + S2 timers) | CERTIFY — resolve full commit, backfill CI pair and obtain independent verdict | M · 3–6h
TASK-SEN-003 | SENTINEL-CERT | Oracle Server 1 (Memora S1:8002) | CERTIFY — resolve PR #633 SHA, backfill CI URLs and obtain named independent verdict | M · 3–6h
TASK-REL-052 | INFERENCE-CERT | GitHub-CI | CERTIFY — current-main validation pair and independent verdict pending | S · 2–3h
TASK-SEC-002 | OTHER-CERT | GitHub-CI | CERTIFY — ops_only; read-only history scan and named independent verdict pending | S · 2–3h
Completion status: this completes the design coverage for all 6 groups and all 24 members. It does not mark the members themselves certified or verified: CI backfills, SHA reconciliation, live re-probes and independent verdicts remain to be executed per member."

---

## Appendix — browser worker closing note (NOT ChatGPT text)

The section below is the browser-task worker's own closing note from the
result file tail, reproduced verbatim and labelled. It is NOT part of the
ChatGPT designs above.

REMAINING / OPEN ITEMS FOR FILING
- The designs are in the ChatGPT conversation only; this report is the filing copy. A few claim-rule sentences and the SEC-002 Gitleaks invocation were truncated in the browser page's text extraction (marked above) — the conversation tab t1 is retained so the filing side can re-read the full reply there.
- Unresolved live items carried in the designs: Sentinel host discrepancy (S1:8008 label vs S2 masked/inactive service — neither host verified as an active Sentinel service); FRG-010 BLOCKED until FRG-013/014/016 settle; workspace/main SHA mismatch and dirty workspace (0d3e7a4e4, 44 dirty paths) — no SHA to be used as a pinned release; Forge/Memora PIDs changed between checks (restart proven) and must be re-verified at execution time.
- No Batch 1a/1b work was re-designed. Thinking mode was ON for the whole session.
