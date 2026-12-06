# TASK-P22-580 — IntelX: synthesis_failed_cited_findings diagnosis — EVIDENCE

- Task: IntelX: synthesis_failed_cited_findings diagnosis — P22-559 follow-up
- Assignment: WATCH588 §3 (hub #3204 comment 7400997077) — "M15 → TASK-P22-580. Claim on #3590 merge."
- Claim: hub #3204 comment 7401161550 (2026-12-04 ~09:53 IST); work-request task cancelled on claim.
- Branch: `muse15/task-p22-580-intelx-synthesis-diagnosis` @ main `1e198b04` (board #84 PR #3590 merged)
- Run time: 2026-12-04 ~09:54–10:00 IST (04:24–04:30 UTC). All numbers first-hand (bridge `run_shell` on IntelX-Server, server 6; stored-run read-back via the app's own `fetch_live_research`).
- Acceptance: "Diagnose the synthesis_failed_cited_findings signal from the P22-559 run; file cause plus fix proposal with live evidence."

## VERDICT: CAUSE FOUND — synthesis entailment gate failed on both draws; retrieval and the gateway were healthy

The P22-559 request-B failure was **not** a retrieval failure, **not** a gateway/timeout failure, and **not** an IntelX outage. Retrieval succeeded (5 sources, 15 fully-cited findings). The Inference gateway answered both synthesis calls HTTP 200. Both model drafts failed IntelX's own deterministic entailment screen, the TASK-INT-053 retry redrew once and failed again, and the pipeline correctly failed closed to labelled raw excerpts — which FRIDAY then discarded, reporting zero sources.

## The signal (P22-559 request B, restated from its evidence)

- `POST http://127.0.0.1:10000/api/chat`, 2026-12-04 03:30:40–03:32:31 IST (22:00:40–22:02:31 UTC Dec 3), query "Research the latest news about AI video generation tools and report back with sources and links."
- Reply: "IntelX could not complete that research: synthesis_failed_cited_findings. That is the real outcome — no highlights were fabricated." Metadata: `sources []`, `probe_success false`, `duration_seconds 107.52`, `task_state FAILED`, dispatch record +1 failed (`intelx` 6 → 7).
- Failure mode changed from P22-360's `sourced_findings_unverified` to `synthesis_failed_cited_findings`.

## Live evidence 1 — the stored run record (IntelX-Server, read back verbatim)

Run `lr_9073731b4af34f28b49b2e32`, created `2026-12-03T22:01:08Z`, task `task_d0a7130af0be`:

- `status: DEGRADED`, `synthesis_status: failed`, `answer_kind: unsynthesised_raw_findings`
- Query: "latest news about ai video generation tools and report back with sources and links"
- Summary: "Fresh research retrieved fully cited findings but synthesis failed; returning labelled unsynthesised raw findings. No synthesised brief or receipt is being claimed."
- `synthesis_error`: `{"reason": "synthesis_entailment_unverified", "entailment_failures": [{"source_id": "b870ecad51287939", "reason": "low_content_coverage:11/16"}, {"source_id": "df1dc177c96e3921", "reason": "unsupported_entity:AI-generated"}]}`
- `source_count: 5`, `findings_count: 15`, `primary_source_count: 0`; `synthesis_provider: null`, `quotes_verified: null`, `semantic_entailment_verified: null` (no draft ever passed the gates, so no provider was recorded)
- Sources (5 distinct domains, 5 independent sources): Yahoo Finance (A2E AI video generator), Mashable (spot AI-generated viral videos), ChatCut (best AI product video generators), MarTech (AI-powered martech news), SPIRITT (AI for journalists)
- `source_diversity`: 5 documents / 5 distinct domains / 5 independent sources / 0 collapsed groups; `single_source_findings: 15`, `single_source_share: 1`, `min_independent_sources_required: 2`
- `source_failures` (fetch skips, did not cause the failure — 5 sources still retrieved): syracuse.edu `ContentSizeExceededError`; linkedin.com `http_403`; gijn.org `http_403`; plus the synthesis failure entry above
- Spoken summary carried the raw findings: "Unsynthesised raw findings — synthesis failed (synthesis_entailment_unverified). According to A2E AI Launches AI Video Generator …" — the 15 cited excerpts were in the envelope; FRIDAY surfaced none of them.

Source-id mapping verified by recomputing `sha256(final_url)[:16]`: `b870ecad51287939` = Mashable, `df1dc177c96e3921` = ChatCut.

## Live evidence 2 — the IntelX journal in the request-B window (server 6, `journalctl -u IntelX.service`, 21:58–22:05 UTC Dec 3)

22 lines total; the whole IntelX-side run spans 22:00:50–22:01:09 UTC (~19 s):

- 22:00:50 `POST https://api.tavily.com/search` 200 OK
- 22:00:51 `GET https://news.google.com/rss/search?q=...` 200 OK
- 22:00:52–22:01:01 article fetches: 200s on Yahoo Finance, Mashable, ChatCut, MarTech, SPIRITT; one 403 pair (gijn.org); 301→200 on MarTech
- 22:01:04 `POST https://friday-universe.duckdns.org/inference/v1/chat/completions` 200 OK
- 22:01:06 `POST https://friday-universe.duckdns.org/inference/v1/chat/completions` 200 OK
- 22:01:09 `live research persisted run_id=lr_9073731b4af34f28b49b2e32 status=DEGRADED write_ms=2814.0`

No timeout, no 5xx, no gateway error anywhere in the window. The two gateway calls 2 s apart are the TASK-INT-053 entailment retry (attempt 1 draft → entailment fail → fresh attempt 2 draft → entailment fail → final).

## Live evidence 3 — the code path (server 6 files byte-identical to repo main `1e198b04`)

- `IntelX/intelx/api/live_research_task.py` sha256 `6921a8b2338b4de3c1d2e1cc5adfd334388bc313a7ea9d2ffa7040ce631682fc` — identical to main.
- `IntelX/intelx/api/grounded_live_research.py` sha256 `34e48f1c0ab5e3ab5b1b19b09fd34dbe2c98577b9b55f4939dcbfcfb9b01d389` — identical to main.
- `run_live_research` (`live_research_task.py:78-116`): `evidence_ok` needs status SUCCESS + all-public sources + every finding cited. When retrieval is fully cited but synthesis failed (`answer_kind == "unsynthesised_raw_findings"`), the envelope error is `synthesis_failed_cited_findings` (DEGRADED, payload carried). When findings are not verifiable at all, it is `sourced_findings_unverified` — the P22-360 mode. The code change between the two modes is TASK-P22-09.
- `collect_live_brief` (`live_research_task.py:438-505`): synthesis is bounded (first draw capped 45 s, one retry on timeout, reserve 15 s) inside the 100 s pipeline deadline. A non-SUCCESS draft records `synthesis_failure = {"reason": draft.error or "synthesis_unverified"}` (+ `entailment_failures` when present, TASK-INT-053) and keeps the extractive findings labelled `unsynthesised_raw_findings`.
- `synthesize_grounded` (`grounded_live_research.py:383-521`): one retry on entailment failure only, fresh draft, gates unchanged. Per finding: verbatim-quote gate, then the deterministic entailment screen `statement_support` (`grounded_live_research.py:184-225`) — three checks, all must pass: (1) every number in the statement appears in the source text; (2) every capitalised entity token (outside the first word and sentence furniture) appears in the source text (substring, case-insensitive); (3) ≥80% of content words (len ≥ 4, minus stopwords) appear in the source text.
- The two recorded failures, decoded:
  - Mashable: `low_content_coverage:11/16` — the draft statement's content words were 11/16 present in the supplied source text (68.75% < 80%). The model paraphrased beyond the supplied verbatim passage.
  - ChatCut: `unsupported_entity:AI-generated` — the draft statement used the capitalised token "AI-generated" as an entity, which does not occur in the cited source text. Classic model paraphrase drift (hyphenated coinage).
- Both failures are draft-quality failures, not data failures: the retrieved material was sufficient (15 cited excerpts), and the second draw failed the same gate, so a further blind retry is not the fix.

## Live evidence 4 — IntelX service state this run (server 6, ~09:54 IST)

- `IntelX.service` active (running) since Dec 3 06:07:39 UTC (~22 h), PID 304511, uvicorn `:8005`, Memory 133.1M / max 180M.
- `GET http://127.0.0.1:8005/health` returns **503** with body `{"status": "degraded", "evidence_class": "capability_report", ...}` — database `connected`, storage ok; capabilities `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`. The 503 is the endpoint's own capability-report state (no live probe exists), not a crash — but it reads as downtime to any health checker.
- IntelX was actively researching at the time of probing: a live run persisted `lr_482871407d8e4305b8ab1919 status=SUCCESS` at 04:00:25 UTC (journal), i.e. the pipeline succeeds on other queries right now. This failure is query/draft-specific, not systemic.
- Bridge UP first-hand this run (`list-tools` OK, server FRIDAY-Cloud-Engineering-Bridge v1.30.0).

## Secondary findings (not the cause, stated for the follow-ups)

1. **FRIDAY discarded the payload.** The DEGRADED envelope carried 15 fully-cited raw findings plus 5 sources, labelled unsynthesised. FRIDAY's reply and metadata show `sources []` — the consumer renders only the error code. The user got nothing although citable material existed.
2. **~88 s FRIDAY-side latency gap.** IntelX-side run took ~19 s (22:00:50–22:01:09 UTC); FRIDAY's `dispatch_ms` was 107,599.9 ms. ~88 s is unaccounted for on the FRIDAY/dispatch side. Overlaps M17's TASK-P22-581 dispatch-hop question — flagged, not diagnosed here.
3. **Fetch skips are background noise, not the cause:** 3 candidates skipped (ContentSizeExceededError, 2× http_403). Retrieval still reached 5 sources.
4. **All 15 findings single-source** (`single_source_share: 1`, min 2 independent required) and `primary_source_count: 0` — annotations on the result, not the failing gate. A news query against listicles will usually land here.

## Fix proposal (ranked)

1. **(FRIDAY, consumer — highest leverage, smallest change)** On `synthesis_failed_cited_findings`, render the labelled raw findings the envelope already carries (sources + verbatim excerpts, marked unsynthesised) instead of "zero sources". Converts this failure class into a degraded-but-useful answer with no IntelX change. Owner: FRIDAY route / whoever owns the research-dispatch reply rendering.
2. **(IntelX) Per-finding degradation instead of whole-draft:** when the second draw fails entailment, return the passing subset of draft findings as a draft (with the failing findings listed), rather than degrading the entire run. In this run both draws failed on 2 findings; the other draft finding(s) were never given a chance to stand alone.
3. **(IntelX) Targeted repair draw instead of a full redraw:** on entailment failure, re-draw only the failing finding(s) against their cited source (or drop the failing finding and re-verify), instead of discarding the whole draft and redrawing all findings — the current retry spends a full second draw and can fail on a different finding each time.
4. **(IntelX) Tighten the draft contract at the prompt:** the two failures are paraphrase drift (invented capitalised entity; statement covering 11/16 content words). Instruct the model to reuse source wording verbatim in statements and to avoid capitalised coinages not present in the source text. Temperature is already 0; this is a prompt/contract change, not a sampling change.
5. **(FRIDAY/dispatch — overlaps P22-581)** Investigate the ~88 s between IntelX persisting the run (22:01:09 UTC) and FRIDAY completing the dispatch (22:02:31 UTC).
6. **(IntelX, cosmetic)** Give `/health` a live-probe-backed research capability (or document the 503-by-design): a 503 health on a healthy service will keep being misread as downtime.

## What this does NOT claim

- No live reproduction was run: re-running the exact news query now would hit different live pages (news moves) and a different model draw, so it cannot reproduce the Dec 3 22:01 draft. The diagnosis rests on the verbatim stored run + journal + byte-identical code, which is the complete causal chain.
- The FRIDAY-side latency gap (~88 s) and the FRIDAY payload-discard behaviour are flagged, not diagnosed — they belong to the dispatch-hop follow-up (P22-581) and the FRIDAY reply path.
- No code was changed in this task. No service was restarted. All reads were read-only (journal, code, stored-run read-back via the app's own fetch; the archive HTTP endpoint needs the Friday API key and was not used — the record was read with the app's own store function instead).

## Five states

- implemented: YES (diagnosis + fix proposal filed as evidence)
- tested: YES (live IntelX journal, stored run, and byte-identical code all read first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (no code change)
- production-verified: NO (paired verification by a different chat owed)

— Muse 15, 2026-12-04 ~10:00 IST
