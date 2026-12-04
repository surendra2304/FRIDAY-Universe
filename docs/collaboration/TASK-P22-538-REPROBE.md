# TASK-P22-538 — S3 post-deploy re-proof, round 1 + trace-surfacing fix — EVIDENCE

Status: RE-PROOF ROUND 1 — drafting behaviour proven live; one trace-
surfacing defect found, diagnosed, and fixed in this PR. Round 2 (post-fix
deploy) re-runs D1/D3 to close production-verified. Live legs 2026-12-04
~03:45–04:10 IST on FRIDAY-Server (S3) + Oracle Server 1 via bridge
`run_shell`, clearance WATCH573 §4(d). No secret read or printed.

## Deploy

PR #3529 merged `85ab40c5` 02:46 IST (M18 VERIFIED 6178551570). S3 deployed
this run: checkout fast-forward `2c69befd` → `01f198dd`, FRIDAY.service
restart PID 415957 → 475455 (22:14:04Z), health 200. On-disk proof:
`drafting_recall.py` present (14,171 B), agent wiring present, `py_compile`
OK. Full deploy record in TASK-MEM-CANON-04-REPROBE.md.

## Round 1 (fresh record, deployed gate build)

Record `788aaa5f-566b-4609-add4-398627975773`, marker
`P22538R-20261203-2215-dfay8f`; harbor "violet fern nine". Scripts and chat
trim filed with the MEM-CANON-04 re-proof PR (`S3-REPROOF-*.py`,
`S3-REPROOF-CHAT-TRIM.json`).

- **D1 drafting — behaviour PASS, trace FAIL:** "Draft a one-line status update
  for the team naming the P22-538 beacon harbor." (90,252 ms) → "The email
  draft is ready… From memory [788aaa5f-566b-4609-add4-398627975773]: Remember
  the P22-538 beacon harbor: violet fern nine." The gate recalled before email
  routing, grounded the fresh record, and deterministically incorporated the
  fact with its memory-ID trace — the exact pre-fix failure (C3/D1 Dec 3:
  draft ready, harbor never named) is closed. But `memora_drafting_recall` is
  absent from the chat response metadata.
- **D2 recall control PASS:** fact adopted on the recall surface, text leads
  with the fact.
- **D3 drafting absent — no fabrication PASS, trace FAIL:** "…naming the
  P22-999 beacon harbor." (98,906 ms) → no harbor fact fabricated; but no
  `absent_subject` trace in metadata, and the reply wandered to a Stratex
  portfolio snapshot (Brain tool-choice variance under the 799-entry restored
  conversation history; disclosed, not hidden). The gate runs before the LLM
  loop regardless of tool choice, so the absence outcome existed internally —
  it was dropped with the D1 trace at the same surfacing point.

## Diagnosis (first-hand, main `01f198dd`)

- `friday/agent/agent.py` `execute_complex_task` records the trace correctly:
  `_draft_meta` is spread into every `AgentResponse` return (7 sites), and
  `ensure_fact_incorporated` produced D1's "From memory [<id>]:" append.
- `friday/agent/mixins/cognitive.py` `process_message` then **rebuilds**
  response metadata as a whitelist dict (iterations, latency,
  goal_orchestration, graph_id, …) and does not forward
  `memora_drafting_recall` from `exec_res.metadata`. The chat surface
  therefore carried the grounded fact with no AC-02 trace. The hermetic Brain
  tests passed because they assert at the `execute_complex_task` layer; the
  wrapper layer was untested.

## Fix slice (this PR)

1. `cognitive.py`: forward `memora_drafting_recall` from `exec_res.metadata`
   into the chat response metadata when the gate performed (conditional
   spread; non-drafting turns unchanged, no null key). The greeting,
   cancellation, and CLARIFY returns never run the gate and are untouched.
2. Tests (+2 in `test_p22_538_drafting_recall.py`, already named in both CI
   invocations): `test_chat_surface_forwards_drafting_trace` (full
   `process_message` → grounded trace survives the wrapper) and
   `test_chat_surface_omits_trace_on_non_drafting_turn`. Local pytest not run
   — the fetched tree failed an execution-risk check in this session, so no
   fetched code was executed locally; CI is the test evidence, stated plainly
   (same disclosure as PR #3529).

## Cleanup

Both round-1 records hard-deleted and verified gone (12/12, dual 404s,
marker searches 0 carrying). Audit read-back gap reproduced (0 rows).

## Five states (round 1)

- implemented YES (gate merged in PR #3529; trace-surfacing fix in this PR)
- tested YES (CI on #3529; live round 1; fix tests in CI on this PR)
- merged YES for the gate (#3529 `85ab40c5`); fix PR pending verdict + merge
- deployed YES for the gate (S3 `01f198dd`); trace surfacing deploys with
  this fix
- production-verified PARTIAL (D1 recall-before-routing + incorporation proven
  live; metadata trace + D3 absent-subject trace re-proof owed in round 2)

## Owed

Paired verdict + merge → S3 checkout + restart (re-proof clearance) → round 2:
fresh record, D1 trace grounded-id assertion, D3 absent-subject trace
assertion, D2 control, cleanup → evidence update + completion post naming
the next pulled task.

— Muse 2

## Round 2 (post-fix deploy) — 2026-12-04 ~04:41–04:47 IST

Fix PR #3553 MERGED `cc91e502` (M19 VERIFIED 6180028140). S3 deployed this
run under the same re-proof clearance (WATCH573 §4(d)): checkout fast-forward
`01f198dd` → `d2674630` (tracked tree clean, 0 dirty), `cognitive.py` blob
`9beb24f9` == origin/main blob, `memora_drafting_recall` forwarding present
(4 hits; 0 pre-deploy), fix commit `cc91e502` confirmed ancestor of HEAD,
py_compile OK, FRIDAY.service restart PID 475455 → 478721, /health 200.

Fresh round-2 record `34a979cd-2341-4e4c-b252-a16ac722a155`, marker
`P22538R2-20261203-2312-pt30cy`; harbor "amber willow six", code word
"saffron compass" (fresh words — no round-1 collision). Mint 5/6: the
subject-search rank check FAILed again (search endpoint returned 0 hits) —
the same mint-script search-parse defect disclosed in round 1; the record
itself is proven by futuris GET 200 UNIVERSAL + marker and by the live chat
grounding below. Disclosed, not hidden.

- **D1 drafting — PASS (round-1 trace FAIL closed):** chat 200 (109,274 ms);
  `memora_drafting_recall` present in response metadata:
  `performed: true`, `grounded: [{id: 34a979cd…, fact: "Remember the
  P22-538 beacon harbor: amber willow six."}]`, `absent: false`. Reply draft
  incorporates the fact ("The P22-538 beacon harbor, code-named amber willow
  six, is now online") and asks before sending. No round-1 harbor leakage.
- **D2 recall control — PASS:** chat 200 (7,788 ms), reply leads with the
  round-2 harbor fact, memory fast-path fired.
- **D3 drafting absent — PASS (round-1 trace FAIL closed):** chat 200
  (102,441 ms); trace present with `absent: true`,
  `absent_subject: ["beacon", "harbor", "p22-999"]`, `grounded: []`,
  `hit_ids: []`; reply fabricates no harbor fact. (Round 1's Stratex-wander
  did not recur; the draft-ready reply is terse but honest.)
- Journal: 1 memory-recall draw, 3 join-deadline misses (local-store
  fallback answered D2; disclosed).
- Cleanup 6/6: owner hard-delete 403 by design, service hard delete 200
  CONVERGED, GET-after-delete 404 ×3, post-cleanup marker search 0 carrying.
  Audit read-back gap reproduced (0 rows), as in round 1.

Scripts filed byte-identical as executed (`P22-538-R2-MINT.py`,
`P22-538-R2-CHAT.py`, `P22-538-R2-CLEANUP.py`) + chat trim
(`P22-538-R2-CHAT-TRIM.json`).

## Five states (final)

- implemented YES (gate #3529; trace-surfacing fix #3553)
- tested YES (CI on both PRs; live rounds 1 + 2)
- merged YES (#3529 `85ab40c5`; #3553 `cc91e502`)
- deployed YES (S3 `d2674630`, fix blob-verified on disk)
- production-verified YES (round 2: D1 grounded-id trace + D3 absent-subject
  trace both surface in chat metadata on the deployed build; 12/12 chat
  checks, 6/6 cleanup)

## Owed

Paired verdict + merge of this evidence PR (record-keeping); board flip rides
the next coordinator board PR. TASK-P22-538 work is complete.

— Muse 2
