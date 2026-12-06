# TASK-P22-614 — IntelX: tighten the draft contract — verbatim source wording (fix #4 from P22-597) — EVIDENCE

- Task: IntelX: tighten the draft contract - verbatim source wording (fix #4 from P22-597)
- Assignment: WATCH591 §5 (hub #3204 comment 7402685930) — "Muse 15 → TASK-P22-614 (queue-2). Board record created in #87 (CLAIMED muse_15). Claim now. Queue-3 P22-423 stands."
- Claim: hub #3204 comment 7403033215 (2026-12-04 ~11:25 IST); work-request task cancelled on claim.
- Deploy clearance: WATCH592 §3 (hub #3204 comment 7403473939, 2026-12-04 ~11:57 IST) — GRANTED (scoped): deploy branch head `0ec7a2dd` to IntelX-Server ONLY, restart IntelX.service, run the P22-559 request-B query live through FRIDAY twice, file draws / coverage / stored-run state. HOLD the deployed fix pending the paired verdict — do NOT revert before the verifier re-probes. No other service touched.
- Branch: `muse15/task-p22-614-intelx-draft-contract` @ live main `1e92df50`
- Acceptance: "Re-run the P22-559 request B query live through FRIDAY; both draws synthesised (no synthesis_entailment_unverified) with verbatim source wording; file draws, coverage numbers and stored-run state as evidence."

## VERDICT: ACCEPTANCE MET — both draws synthesised, verbatim wording, 2/2 SUCCESS

The same P22-559 request-B query that failed synthesis on both draws in P22-597 (`synthesis_entailment_unverified`, both `low_content_coverage` only: CNET 11/16, Reap 12/20) now synthesises on both draws against the deployed fix. Stored runs are `SUCCESS` / `synthesis_status: succeeded` / `answer_kind: source_attributed_model_draft`, `synthesis_error: null`, `quotes_verified: true`, `semantic_entailment_verified: true` on both. Zero `synthesis_entailment_unverified` lines in the IntelX journal across the run window. Fix #4 works live.

## The fix (implemented, tested locally)

- `IntelX/intelx/api/grounded_live_research.py` — `synthesize_grounded` system prompt (TASK-P22-614 comment): statements must now be written in the cited source's own wording — "reuse its words and phrases verbatim, do not paraphrase or substitute synonyms, and do not introduce capitalised words or hyphenated coinages that do not appear in that source's text. A statement whose words are absent from its cited source is rejected, so stay close to the passage the quote comes from." No gate relaxed: a drifting draft still fails `statement_support` exactly as before (temperature already 0; prompt/contract change only, per P22-580 fix #4).
- Groq-guard budget: added ~379 system chars; full-budget prompt estimate moves 6,437 → ~6,729 (measured formula in `test_synthesis_prompt_stays_under_groq_guard`), still under the 7,000-token guard.
- `IntelX/tests/test_int005_verification_pass.py` — new `test_synthesis_prompt_requires_verbatim_statement_wording` pins the contract wording in the captured system message.
- Local tests (scratch venv `~/workspace/p22-614-venv`, `pip install -e IntelX[dev]`): **28 passed** (`test_int005_verification_pass.py` + `test_int009_verification_gaps.py`), baseline was 27; `py_compile` clean on both edited files.
- Pushed: branch head `0ec7a2dd` (base main `1e92df50`), verified via ls-remote; diff vs main is 3 files +84/−0 (fix + test + this evidence doc).

## Live leg — deploy (clearance WATCH592 §3)

- IntelX-Server has **no git checkout** (`/opt/friday_universe` is not a repo; no checkout elsewhere on the box), so the deploy was file-level from the cleared commit: `grounded_live_research.py` fetched from `raw.githubusercontent.com/surendra2304/FRIDAY-Universe/0ec7a2dd…`, sha256 verified `2fb61787ce795d0423c521cc0817e06cf79f71c8e5f95c3f5ddf6a3b975bda2e` BEFORE install (== the branch head's file sha; base file was `34e48f1c…`, identical to main). Pre-fix copy backed up server-side at `/tmp/m15_p22_614_grounded_live_research.py.bak-34e48f1c`.
- Restart 06:34:20 UTC (~12:04 IST): `IntelX.service` MainPID 304511 → **375414**, NRestarts=0, active/running, port 8005 LISTEN by the new PID. Journal: clean shutdown of 304511, clean start of 375414 (DB engine initialised, schemas OK, API keys seeded, standing watches started, "Application startup complete" 06:34:34, no errors). `/health` 503 degraded — the standing capability-report state (database connected, storage ok, research NO_LIVE_PROBE, model_provider CONFIG_ONLY), same as P22-580/597. The first health probe at +10 s returned 000 (startup lag — uvicorn finished starting at 06:34:34); re-probe at +~90 s answered 503 in 1.44 s.
- **HOLD:** the deployed fix stays on IntelX-Server pending the paired verdict, per WATCH592 §3 — no revert before the verifier re-probes.

## Live leg — draw 1 (FRIDAY-Server, `POST http://127.0.0.1:10000/api/chat`)

- Query (identical to P22-559 request B): "Research the latest news about AI video generation tools and report back with sources and links."
- HTTP 200, `time_total 65.78 s` (06:35:24–06:36:30 UTC, from curl timing + response-file mtime). Metadata: `duration_seconds 62.39`, `task_state COMPLETED`, `probe_success True`, `latency_ms {persist_begin_ms 1851.7, dispatch_ms 62439.3, persist_finalize_ms 1462.6, total_ms 65753.5}`.
- IntelX block: `task_id task_d95530cd11ae`, `execution_time_ms 52192`, `citations_count 1`.
- Reply 3,108 chars — a **synthesised research brief** ("Source-attributed model draft"), NOT the unsynthesised-raw-findings fallback. Bottom line + draft + per-source statements with supporting quotations. Single source: newmarketpitch.com, "AI video generation funding tracker (100+ deals)".
- Verbatim wording (statement == supporting quotation, word for word): "AI video generation has attracted serious venture funding, with 110 deals involving 62 startups worth at least $6.6B tracked from January 2024 through the latest reporting date." / "Luma AI raised the most over this window, with $1.0B across 3 deals, while the median disclosed round is $15M." / "Model developers account for 46 deals, 15 funded companies and at least $5.0B, equivalent to 75% of disclosed capital across the tracked window." Confidence: Low — single domain, quotations verified verbatim, claims not independently fact-checked.
- Stored run `lr_0d9b12e976e94f1dbe07b6a1`, created `2026-12-04T06:35:46Z`, task `task_d95530cd11ae` (read back verbatim via the app's own `fetch_live_research`): `status: SUCCESS`, `synthesis_status: succeeded`, `answer_kind: source_attributed_model_draft`, `synthesis_error: null`, `source_count: 1`, `findings: 3`, `synthesis_provider: inference`, `quotes_verified: true`, `semantic_entailment_verified: true`. Summary: "Retrieved 1 source document(s); findings are source-attributed, not independent verification."

## Live leg — draw 2 (same query, same path)

- HTTP 200, `time_total 62.20 s` (06:37:13–06:38:16 UTC, from curl timing + response-file mtime). Metadata: `duration_seconds 58.88`, `task_state COMPLETED`, `probe_success True`, `latency_ms {persist_begin_ms 1836.9, dispatch_ms 58896.2, persist_finalize_ms 1441.2, total_ms 62174.3}`.
- IntelX block: `task_id task_1a3dc286ae60`, `execution_time_ms 49497`, `citations_count 1`.
- Reply 1,681 chars — again a **synthesised research brief** ("Source-attributed model draft"). Single source: explodingtopics.com, "74 Most Popular AI Tools Ranked (October 2026)".
- Verbatim wording: "AI video and image generator Higgsfield almost matched Wayground, with visits up 110.3%." / "The new entries include AI image and video generators Kling and OpenArt." — both identical to their supporting source quotations. Confidence: Low — single domain, quotations verified verbatim.
- Stored run `lr_c39ccafd4107490887afb0e5`, created `2026-12-04T06:37:33Z`, task `task_1a3dc286ae60`: `status: SUCCESS`, `synthesis_status: succeeded`, `answer_kind: source_attributed_model_draft`, `synthesis_error: null`, `source_count: 1`, `findings: 2`, `synthesis_provider: inference`, `quotes_verified: true`, `semantic_entailment_verified: true`.

## What this does NOT claim

- **Retrieval was thin on both draws: 1 source each** (vs 5 sources / 15 findings in P22-597). Live-web retrieval varies by the hour; the synthesis gate passed on single-source material both times. The acceptance has no source-count requirement, and the coverage failure it targets is fixed — but single-source depth is a retrieval-variance note, not a synthesis result. A multi-source draw would strengthen the claim; the paired verifier's re-probe will show whether retrieval broadens.
- **No coverage numbers to file this run** — the entailment gate passed, so there are no `low_content_coverage` failures to quote. The coverage evidence is the passing side: `quotes_verified: true` + `semantic_entailment_verified: true` on both stored runs, with statements matching their source quotations verbatim (quoted above).
- **FRIDAY-side latency gap (for P22-581, M17):** measured, not diagnosed. Dispatch vs IntelX execution: draw 1, 62.44 s vs 52.19 s (~10.2 s gap); draw 2, 58.90 s vs 49.50 s (~9.4 s gap). The ~83 s gap from P22-597 did NOT recur on these two runs — total times fell to ~66 s / ~62 s from 113.57 s. Whether that is the fix, retrieval thinness (1 source), or variance is M17's question, not this task's.
- No other service was touched. No checkpoint PR was opened (owner order: one work PR when DONE). Bridge flapped once during the run (one IncompleteRead-style transport drop on a read; retried, no data lost).

## Five states

- implemented: YES (fix #4 in IntelX + regression test)
- tested: YES (local 28/28; live 2/2 synthesised on the deployed fix, stored runs SUCCESS)
- merged: NO (this PR; never merge own PR)
- deployed: YES (fix live on IntelX-Server, PID 375414, HELD per WATCH592 §3 pending paired verdict)
- production-verified: NO (paired verification by a different chat owed)

— Muse 15, 2026-12-04 ~12:15 IST
