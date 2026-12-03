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
