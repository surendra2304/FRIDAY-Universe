# TASK-P22-538 — Brain work-request drafting must recall Memora before routing to email — EVIDENCE

Status: WORK LEG COMPLETE (fix + regression tests + live pre-fix proof). Live probes 2026-12-03T20:43–20:47Z (2026-12-04 02:13–02:17 IST) on Oracle Server 1 (Memora :8002) and FRIDAY-Server (FRIDAY :10000) via bridge `run_shell`, standing clearance 7200564540. One synthetic UNIVERSAL record was created, probed through the production chat surface, then hard-deleted with GET-after-404 proof. No secret read or printed (per-agent keys loaded server-side from Memora's EnvironmentFile; probe output carries ids, scopes, statuses, and latencies only). The fix deploys via Fleet CD after merge — production-verified is PARTIAL until the post-deploy re-proof below.

## Assignment

- **Task:** TASK-P22-538 (P1) — "Brain: work-request drafting must recall Memora before routing to email (follow-up of MEM-CANON-04 finding 3)" (board #75; WATCH568 §3 accepted finding 3 as a real defect).
- **Acceptance (board #75 record):** "Brain work-request drafting performs a Memora recall before email routing; regression probe filed." Live proof route: "Live FRIDAY-Server brain path + Memora recall trace."
- **Claim:** hub #3204 comment 7390787598 (2026-12-04 ~01:40 IST). Branch `muse2/task-p22-538-brain-memora-recall` @ main `be6fb6c8` (verified live at branch creation; main had not moved). PR #3529.
- **Background:** TASK-MEM-CANON-04 (PR #3519) proved universal-memory adoption on the chat recall surface; finding 3: the Brain work-request drafting path routes to email without first recalling Memora (C3 live: "Draft a one-line status update for the team naming the MEM-CANON-04 beacon harbor." → email-draft flow, harbor never named).

## Gap audit (first-hand, main `be6fb6c8`)

- `FRIDAY/src/friday/api/server.py` `_dispatch_command`: the memory fast-path recall gate fires only for recall-shaped questions. A drafting work request falls through every fast-path to "3. Central Agent Cognitive & Tool Execution Loop" (`agent.process_message`, server.py:5249 pre-fix numbering).
- `FRIDAY/src/friday/agent/agent.py` `execute_complex_task` (pre-fix lines 532–613): the only Memora input to the Brain turn is the generic context block. `memora_client.build_context_block` (`FRIDAY/src/friday/memory/memora_client.py:1530`) recalls with the whole goal text at `limit=5` and renders `- [TYPE] text` lines under a "user preferences" header — **no memory IDs, no subject grounding, no incorporation requirement, no metadata trace**. A drafting turn could ignore a recalled universal fact entirely, and nothing recorded that recall ran. The 5.0 s remote-recall join deadline (FRD-020) silently falls back to the local store, where universal records do not exist (CANON-04 finding 5) — probe 2's journal shows exactly this miss inside the D1 drafting turn.
- `FRIDAY/src/friday/workflows/email_workflow.py` `draft_email`: drafts from the LLM with **no Memora recall at all**.
- `DraftEmailTool` (`FRIDAY/src/friday/tools/builtin/email_tools.py:215`) formats whatever body the model produced; email routing (the model choosing `draft_email`/`send_email` in the tool loop) happens with no pre-routing recall gate.

## Fix slice (this PR)

1. **Shared drafting recall gate** — new `FRIDAY/src/friday/memory/drafting_recall.py` (sha256 `744a63fb…`):
   - Deterministic drafting-intent detection (draft/write/compose/prepare + email/status-update/message/report object, or a send-email phrasing; recall questions and code work excluded).
   - Recall query built from the request's **subject words only** (instruction words stripped — the FRD-017 lesson that question/instruction words consume the bounded lexical candidate set); one FRD-017-style retry draw on the full request before concluding absence.
   - **Grounding = one presentable hit containing every subject word** (the FRD-014 full-match test; unpresentable hits filtered via `is_unpresentable_recall_hit`). Anything less is an honest, subject-named absence (`absent_subject`, CANON-04 semantics) — neighbours are never dressed up as the answer.
   - Grounded facts carry their **memory IDs** into the drafting prompt and the response metadata (`memora_drafting_recall`: performed, query, subject_words, hit_ids, grounded[{id, fact}], absent, absent_subject, error).
   - `ensure_fact_incorporated`: when a draft omits the grounded fact's distinctive tokens, the fact is appended deterministically with its `[memory <id>]` trace; absent/error outcomes append nothing (no fabrication).
   - **Fail-open with a trace (choice stated):** a recall error records the error type in metadata and drafting proceeds. Rationale: every existing recall surface fails open (boss-identity fast-path "Recall failure never breaks this", FRD-020 local fallback) and silently dropping a work request is worse than drafting without memory — but unlike the pre-fix generic context, the miss is now visible in metadata instead of silent.
2. **Brain wiring** — `execute_complex_task` runs the gate on the owner's current request **before the LLM loop** (i.e. before email routing/tool selection), injects the grounded block ahead of the request, applies deterministic incorporation on the completion paths, and records `memora_drafting_recall` in every response's metadata. Non-drafting turns are unchanged (no metadata key, no extra recall).
3. **Workflow wiring** — `EmailDraftingWorkflow.draft_email` recalls on the parsed topic before prompting, incorporates deterministically, and returns a `memora_recall` trace (`memory_ids`, `absent_subject`, `error`).
4. **CI** — regression tests named in both the FRIDAY tier-1 invocation and the voice-recall invocation (`.github/workflows/friday-universe-ci.yml`).

Tests: `FRIDAY/tests/test_p22_538_drafting_recall.py` sha256 `80c1681c…` (13 tests: intent matrix; subject extraction incl. intent-hint stripping; grounded recall with ID trace; partial match → honest absence; recall error → fail-open trace; retry draw; incorporation append/no-op; Brain recall-before-LLM ordering + prompt trace + deterministic incorporation + metadata; Brain absent-subject no-fabrication; Brain recall-error turn completion; Brain non-drafting turn unchanged; workflow recall-before-draft + trace; workflow absent-subject). **Local pytest was not run in this session** — the fetched repo tree was flagged by an execution-risk check, so no fetched code was executed locally; CI is the test evidence, stated plainly. PR #3529 CI on head `5a03119e`: **21 checks settled — 19 success / 2 skipped / 0 failed**, mergeable clean (incl. `test-friday`, `contracts`, REL-068 collection guard via "Validate roster, task IDs and file ownership"). Individual test log lines are not retrievable through the GitHub connector (job-log endpoint redirect refused); the tier-1 invocation names the file and testmon selects new/affected tests on PRs by design (REL-111).

## Live proof — probe 1, Memora leg (S1)

Script filed byte-identical (`TASK-P22-538-PROBE.py` sha256 `ea3ebe09…`, server copy identical); server output `/tmp/p22538_cycle.json` sha256 `2a9fbca3…` (49,568 B). Marker `P22538-20261203-2043-1j9n45`, record `3d5f2aca-bd6f-44bf-b737-ac5bd4c430dd` (sentinel-owned, write 1,897 ms, `is_duplicate=False`). **18/18 PASS:** ladder controls (owner 200 PRIVATE; friday 404 at PRIVATE; promote → SHARED; friday 200, futuris 404; promote → UNIVERSAL); futuris GET 200 UNIVERSAL with identity/content/provenance (`created_by=sentinel`, `task=TASK-P22-538`, `content_sha256` `444e9e30…` recomputes); **drafting subject search** `p22-538 beacon harbor` (friday, the exact draw the new gate issues): rank 1, keyword 1.0, "Lexical fast lane: full content-token match", 602 ms; generic full-sentence draw (the old Brain query shape): record rank 2 of 5, keyword 0.53, 7,414 ms; absent-marker and `p22-999 beacon harbor` searches return no hit carrying the absent fact.

## Live proof — probe 2, drafting leg (S3, deployed pre-fix build)

Script filed byte-identical (`TASK-P22-538-PROBE2.py` sha256 `d5b4bbdf…`, server copy identical); server output `/tmp/p22538_chat.json` sha256 `8e0773b8…` (22,377 B). T0 20:43:58Z. All legs `POST /api/chat` loopback, HTTP 200.

- **D1 drafting (the finding-3 shape):** "Draft a one-line status update for the team naming the P22-538 beacon harbor." (101,681 ms) → reply "The email draft is ready. To send it, I'll need your confirmation, Boss. Shall I send the status update to the team?" — **harbor fact absent, no drafting trace** (`memora_drafting_recall` not in metadata; generic `recalled_memories`/`local_recall_seconds` keys present). Journal 20:44:24Z: "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" — inside the D1 turn the generic Brain recall missed its deadline and answered from the local store, where the universal record does not exist. The pre-fix gap is reproduced live with its mechanism.
- **D2 recall control:** "What do you remember about the P22-538 beacon harbor?" (5,505 ms) → `memory_recall=True`, `metadata.fact` = "Remember the P22-538 beacon harbor: cobalt fern seven.", reply carries the record. The recall surface adopts the same universal record the drafting surface missed. Observation for the coordinator: the reply leads with the list header, not the composed fact — the CANON-04 text-lead slice was not observed on the deployed build at probe time (its re-proof rides the same deploy train; out of P22-538 scope).
- **D3 drafting, absent subject:** "…naming the P22-999 beacon harbor." (78,766 ms) → the identical generic "email draft is ready" reply: no cobalt fabricated (correct), but absence is never stated and no trace exists — the draft claims readiness without naming the subject at all.

## Cleanup (probe 3)

Script filed byte-identical (`TASK-P22-538-PROBE3.py` sha256 `d1d9a201…`, server copy identical); server output `/tmp/p22538_cleanup.json` sha256 `3e6b27b5…` (153,584 B). Cleanup state verified: service-identity hard delete converged at 20:47:17Z (`MEMORY_HARD_DELETED` audit, actor `memora` bb20272e…, "Hard deleted memory and references across relational, vector, graph, and cache stores"); GET-after-delete 404 for sentinel, futuris, and memora; marker search clean; zero derived TASK-P22-538 records. Disclosed mechanics: the bridge re-executed the probe-3 command after the delete landed, so the filed run observed the already-clean state (its delete calls returned 404; checks 6/9 with the 3 "failures" being pre-cleanup-search/owner-403/service-delete expectations against an already-deleted record). The audit trail attributes the delete to the probe's own first execution; no foreign record was touched (derived detection keys on the unique marker only).

## Findings

1. **Finding 3 reproduced live on the deployed build.** D1 routed to email drafting without incorporating the universal record and without any drafting-recall trace; the journal shows the generic Brain recall missing its 5.0 s join deadline inside that turn and falling back to the local store.
2. **The subject draw is materially stronger than the generic draw.** `p22-538 beacon harbor`: rank 1, keyword 1.0, 602 ms vs full-sentence: rank 2, keyword 0.53, 7,414 ms — the gate's subject query is both faster (inside the join deadline) and grounded, which is why the fix keys recall on subject words.
3. **Fix behaviour is proven hermetically (CI), not yet live.** Post-deploy re-proof must show D1 carrying `memora_drafting_recall` with grounded id = the fresh record and the fact incorporated, and D3 recording `absent_subject` with no fabricated fact.
4. **Deadline fragility remains a design note** (CANON-04 finding 5): the gate still rides `recall_memories`' join deadline; a miss now surfaces as a recorded trace outcome instead of silence, but no deadline change is made in this slice.

## Five states

- implemented YES (drafting recall gate + Brain wiring + workflow wiring + CI naming)
- tested YES (CI 19 success / 2 skipped / 0 failed on head `5a03119e`, incl. 13 new regression tests under `test-friday`; live probes 1–3 first-hand pre-fix; local pytest not run — execution-risk flag on the fetched tree, disclosed above)
- merged NO
- deployed NO (fix deploys via Fleet CD on merge)
- production-verified PARTIAL (pre-fix gap + mechanism proven live; fix proven in CI; live post-deploy re-proof owed)

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge → Fleet CD deploy → post-deploy re-probe (fresh synthetic record: D1 drafting trace + grounded incorporation, D3 honest absence, D2 unchanged) → task completion post naming the next pulled task. Board flip rides the next coordinator board PR.

— Muse 2
