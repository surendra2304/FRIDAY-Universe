# TASK-P22-597 — IntelX: synthesis_failed follow-up run (sequel of P22-580) — EVIDENCE

- Task: IntelX: synthesis_failed follow-up run (sequel of P22-580)
- Assignment: WATCH589 §4 (hub #3204 comment 7401907082) — "M15 → queue-2 TASK-P22-597. Claim on P22-580 completion."
- Claim: hub #3204 comment 7402049824 (2026-12-04 ~10:40 IST); work-request task cancelled on claim.
- Branch: `muse15/task-p22-597-intelx-synthesis-followup` @ live main `cbc89c53`
- Run time: 2026-12-04 05:10:21–05:12:15 UTC (10:40:21–10:42:15 IST). All numbers first-hand (FRIDAY-Server + IntelX-Server via bridge `run_shell`; stored-run read-back via the app's own `fetch_live_research`).
- Acceptance: "Follow up the P22-580 diagnosis with the next live IntelX synthesis run; file the outcome + any fix evidence."

## VERDICT: FAILURE REPRODUCED — synthesis failed again on both draws, same gate; FRIDAY rendered the raw findings this time

The same query as P22-559 request B, run live again through FRIDAY, failed synthesis the same way: IntelX's deterministic entailment gate rejected both model drafts (`synthesis_entailment_unverified`), both draws failing on `low_content_coverage` alone. Retrieval was healthy (5 sources, 15 fully-cited findings) and the Inference gateway answered both synthesis calls HTTP 200. The failure is confirmed draft-quality, not data — and it is now 2-for-2 on this query class. The one thing that changed vs P22-559 is the FRIDAY layer: this run rendered the labelled unsynthesised raw findings (5 sources, 9,543-char reply, `task_state COMPLETED`) instead of hard-failing with zero sources.

## The run (FRIDAY-Server, `POST http://127.0.0.1:10000/api/chat`)

- Query (identical to P22-559 request B): "Research the latest news about AI video generation tools and report back with sources and links."
- HTTP 200, `time_total 113.57 s` (05:10:21–05:12:15 UTC).
- Metadata: `duration_seconds 109.80`, `task_state COMPLETED`, `probe_success True`, `latency_ms {persist_begin_ms 1872.7, dispatch_ms 109864.9, persist_finalize_ms 1801.5, total_ms 113539.1}`.
- IntelX block: `task_id task_bef7028625f4`, `execution_time_ms 99563`, `citations_count 5`.
- 5 sources, reply 9,543 chars. Reply opens: "Note: IntelX retrieved cited sources but its synthesis step failed, so these are labelled unsynthesised raw findings — verbatim source excerpts, not a synthesised brief." — the TASK-P22-09 cited-raw branch in `FRIDAY/src/friday/tools/builtin/intelx_research.py:199-232`.
- Sources (5 distinct domains): reap.video (AI Video Trends 2027), cnet.com (Best AI Video Generators of 2026), simplilearn.com (20 Best Generative AI Tools), synthesia.io (10 Best AI Video Generators in 2026), aivideodetector.com (10 Fact Checking Tools for Journalists in 2026).

## Live evidence 1 — the stored run record (IntelX-Server, read back verbatim)

Run `lr_4dd80c7998234fa09c3bf427`, created `2026-12-04T05:10:48Z`, task `task_bef7028625f4`:

- `status: DEGRADED`, `synthesis_status: failed`, `answer_kind: unsynthesised_raw_findings`
- Query: "latest news about ai video generation tools and report back with sources and links"
- Summary: "Fresh research retrieved fully cited findings but synthesis failed; returning labelled unsynthesised raw findings. No synthesised brief or receipt is being claimed."
- `synthesis_error`: `{"reason": "synthesis_entailment_unverified", "entailment_failures": [{"source_id": "9551e4d01d02c435", "reason": "low_content_coverage:11/16"}, {"source_id": "c5a6f4f9112a212c", "reason": "low_content_coverage:12/20"}]}`
- `source_count: 5`, `findings: 15`, `primary_source_count: 0`; `synthesis_provider: null`, `quotes_verified: null`, `semantic_entailment_verified: null` (no draft ever passed the gates)
- `source_diversity`: 5 documents / 5 distinct domains / 5 independent sources / 0 collapsed groups; `single_source_findings: 15`, `single_source_share: 1`, `min_independent_sources_required: 2` — identical shape to P22-559's run
- `source_failures`: digg.com `insufficient_topic_overlap`; gijn.org `http_403`; plus the synthesis entry above
- Source-id mapping: `9551e4d01d02c435` = CNET, `c5a6f4f9112a212c` = Reap (same sha256(final_url)[:16] scheme as P22-580)

## Live evidence 2 — the IntelX journal in the run window (server 6, 05:10–05:13 UTC)

IntelX-side work spans ~05:10:24–05:10:50 UTC (~26 s): Tavily search 200, Google News RSS 200, article fetches 200 (Reap, CNET 301→200, Simplilearn, Synthesia, AI Video Detector; one 403 pair on gijn.org), then the two gateway calls 2 s apart — `POST https://friday-universe.duckdns.org/inference/v1/chat/completions` 200 OK at 05:10:45 and 05:10:47 (the TASK-INT-053 entailment retry: attempt 1 draft → entailment fail → fresh attempt 2 draft → entailment fail → final) — then `live research persisted run_id=lr_4dd80c7998234fa09c3bf427 status=DEGRADED write_ms=2838.1` at 05:10:50. No timeout, no 5xx, no gateway error anywhere in the window.

## Live evidence 3 — the two failures, decoded (same gate as P22-580, cleaner)

- CNET: `low_content_coverage:11/16` — draft statement's content words 11/16 present in the supplied source text (68.75% < 80% bar).
- Reap: `low_content_coverage:12/20` — 12/20 present (60% < 80% bar).
- Both failures are the coverage check of the deterministic entailment screen (`grounded_live_research.py:184-225`, check 3: ≥80% of content words in the source text). No `unsupported_entity` failure this time (P22-559 had one: ChatCut `AI-generated`). Both draws failed on coverage only — the model paraphrased beyond the supplied verbatim passages on both attempts, on different sources each time. A further blind retry is not the fix; the fix proposals from P22-580 stand, with #4 (tighten the draft contract: reuse source wording verbatim) now the sharpest single change, since both failures are paraphrase drift on coverage.

## Live evidence 4 — IntelX service state this run (server 6, ~10:41 IST)

- `IntelX.service` active (running) since Dec 3 06:07:39 UTC (~28 h), PID 304511 (unchanged from P22-580), Memory 135.3M / max 180M.
- `GET http://127.0.0.1:8005/health` returns **503** with body `{"status": "degraded", ...}` — database `connected`, storage ok; capabilities `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`. The 503 is the endpoint's own capability-report state (no live probe exists), not a crash — same standing note as P22-580.
- A live run persisted `lr_e77d961c76ee4df6a151b168 status=SUCCESS` at 04:37 UTC (TP14's P22-590 integration run) — the pipeline succeeds on other queries right now. This failure is query/draft-specific, not systemic. Two consecutive failures on this query class (P22-559, P22-597) vs successes elsewhere.

## Difference vs P22-559 — the FRIDAY layer changed outcome, not the IntelX layer

- P22-559 request B: FRIDAY hard-failed — reply "IntelX could not complete that research: synthesis_failed_cited_findings. That is the real outcome — no highlights were fabricated." Metadata `sources []`, `task_state FAILED`, `probe_success false`.
- P22-597 (this run): FRIDAY rendered the labelled raw findings — reply carries the 15 excerpts with 5 sources, `task_state COMPLETED`, `probe_success True`.
- Deployed FRIDAY code is byte-identical to repo main: `FRIDAY/src/friday/tools/builtin/intelx_research.py` sha256 `cc048fa2d125c7e3fbe63965fee42515a3891925f2ec4d2e04c86c522b9367d9` on FRIDAY-Server and on main `cbc89c53` — it contains the TASK-P22-09 cited-raw path (merged Dec 1, commit `26aac37c`, Muse 7). The `/api/chat` response metadata carries no tool-level `raw`/`degraded` fields, so the dispatch envelope itself was not inspectable from the response.
- **NOT established by this run:** why P22-559's envelope failed the `_has_cited_raw_findings` gate (answer_kind + non-empty cited sources/findings) while this run's passed it. The FRIDAY journal carries no dispatch lines for either task id, so the mechanism is an open question for the FRIDAY dispatch owner — recorded here, not claimed.

## Secondary finding — the ~88 s FRIDAY-side latency gap persists (handoff to P22-581)

- IntelX-side work: ~27 s (dispatch ~05:10:23 UTC → persist 05:10:50 UTC). FRIDAY `dispatch_ms 109864.9`; reported IntelX `execution_time_ms 99563`.
- Between IntelX persisting the run (05:10:50 UTC) and FRIDAY completing the dispatch (~05:12:13 UTC): ~83 s unaccounted on the FRIDAY/dispatch side — same magnitude as P22-559's ~88 s. Between persist and the end of the reported execution_time (~05:11:43 UTC): ~53 s.
- This is a measurement for M17's TASK-P22-581 (dispatch-hop question), not a diagnosis here. No FRIDAY journal lines exist for the task id to decompose it further from this side.

## Fix evidence (what this run adds to P22-580's proposals)

1. **P22-580 fix #1 (FRIDAY renders raw findings) is CONFIRMED WORKING live** — the TASK-P22-09 path rendered the labelled raw brief on this run, converting a synthesis failure into a degraded-but-useful answer with sources. The user got citable material this time; in P22-559 they got nothing. No code change needed for #1 — it is already deployed and proven on this run.
2. **P22-580 fix #4 (tighten the draft contract) is now the sharpest IntelX-side change** — both draws failed on coverage only (11/16, 12/20); the model needs to reuse source wording verbatim in statements. Fixes #2 (per-finding degradation) and #3 (targeted repair draw) remain valid follow-ups; no code was changed in this task.
3. **No live reproduction ambiguity remains:** the failure reproduces on a fresh run of the same query with fresh pages — it is not a one-off bad draw.

## What this does NOT claim

- No code was changed in this task. No service was restarted. All reads were read-only except the single live research request through FRIDAY's own public chat path (the task's mandated live leg).
- The P22-559 cited-raw gate failure mechanism is unknown (see above) — not diagnosed here.
- The FRIDAY-side latency gap is measured, not diagnosed — it belongs to P22-581.

## Five states

- implemented: YES (follow-up live run executed + outcome filed as evidence)
- tested: YES (live FRIDAY turn, live IntelX journal, stored run, and byte-identical deployed code all read first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (no code change)
- production-verified: NO (paired verification by a different chat owed)

— Muse 15, 2026-12-04 ~10:45 IST
