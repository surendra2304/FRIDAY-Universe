# TASK-INT-079 — IntelX: synthesis-failure path preserves extractive excerpts — CHECKPOINT 1

**Task:** TASK-INT-079 (P1) — IntelX: synthesis-failure path preserves extractive excerpts (PR #78 follow-up).
**Worker:** Muse TP8. **Claim:** hub #2451 comment 7254470367, 2026-11-29 ~15:59 IST (WATCH321 §C + BE 15:48 §B).
**Branch:** `musetp8/task-int-079-synthesis-failure-excerpts` from live main `5bd8494b`.
**Checkpoint 1 filed:** 2026-11-29 ~17:51 IST (hub #2451 comment 7255751475, 12:21:18Z) — inside the ~17:59 IST 2h bar. *(Time label corrected from ~18:10 IST: the run's own clock read 17:51 IST at posting; the ~18:10 estimate was wrong.)*

## Verdict

**LIVE PROOF — the preserved-excerpt path HOLDS on the live service.** One real synthesis-failure run against live IntelX returned 15 verbatim extractive excerpts with citations instead of discarding them. No code change was needed for this leg: the preservation fix (TASK-INT-018, commit `af299d2c`, 2026-11-22) is in main AND deployed — both synthesis-path files hash-match live main exactly (§4). The remaining work is the success leg (acceptance 2) + the evidence-only work PR (checkpoint 2).

## 1. The live run (2026-11-29 ~17:45–17:47 IST)

- **Route:** FRIDAY chat loopback on FRIDAY-Server (server 3) — `POST http://127.0.0.1:10000/api/chat`, no credential (WATCH099 ruling; the same route INT-020 used Nov 25). FRIDAY dispatches to IntelX via `INTELX_URL=https://friday-universe.duckdns.org/intelx` (public gateway; gateway `/friday/health` 200 in 3.73s at ~17:37 IST).
- **Request (verbatim):** "Friday, research the latest AI model releases and give me the highlights with sources." (Same brief as INT-020's runs and INF-028's green bus re-probe.)
- **Reply (verbatim, HTTP 200, 68.7s wall, dispatch 66.2s):** "IntelX could not complete that research: sourced_findings_unverified. That is the real outcome — no highlights were fabricated." Metadata: `task_state: FAILED`, `probe_success: false`, `intelx: null`, `sources: []`. FRIDAY reports the failure honestly; the excerpts live in the IntelX stored run, not in the chat reply (§2).
- **FRIDAY-Server state:** `FRIDAY.service` active, running, MainPID 164921, NRestarts 0.

## 2. The stored run — excerpts preserved (read back verbatim from the live archive)

Run `lr_4b6d10375a98493182d5e56d` (task `task_f5d0dddce998`, created 2026-11-29T12:15:54Z, durable):

- `status: DEGRADED`, `synthesis_status: failed`, `answer_kind: unsynthesised_raw_findings`, `durable_run: true`
- `synthesis_error: {reason: synthesis_entailment_unverified, entailment_failures: [{source_id: 5c7f6891f7d4b7d8, reason: low_content_coverage:10/13}, {source_id: 5c7f6891f7d4b7d8, reason: unsupported_entity:October} ×2]}`
- `summary: "Retrieved 5 source document(s); synthesis failed (synthesis_entailment_unverified) — returning 15 unsynthesised raw finding(s) (verbatim source excerpts), not a synthesised brief."`
- **Sources (5):** Evertune AI Model Release Tracker; Toju Duke Q1 Roundup 2026; AT Pulse Models; AIKnowledgeEra New AI Model Releases 2026 (×2 URLs).
- **Findings (15), every one `status: source_excerpt`, `quote == statement` (verbatim), each with one citation (source_id + title + URL).** Samples (first three, verbatim):
  1. "As of Oct 28, 2026, this tracker lists 150 AI model releases and updates from 6 providers. The most recent entry is Google Search Ads in AI Mode — Global Expansion & Multi-Turn Ads (Oct 28, 2026)." — Evertune
  2. "Maintained by Evertune, the first Generative Engine Optimization (GEO) platform built to explore, measure, act and advertise across the entire AI customer journey. It records major model releases and …" — Evertune
  3. "What is the latest AI model from Anthropic? The latest Anthropic release in this tracker is Claude Duet (Research Preview), released Oct 21, 2026. A new app where Claude works as a proactive agent in t…" — Evertune
- The full record is in the live archive under run id `lr_4b6d10375a98493182d5e56d` (fetchable via `GET /v1/research/live/{run_id}` with the service key, or the store readback used here).

## 3. Before / after

- **Before (pre-#78 path, as PR #78's synthesis path behaved):** on any synthesis failure the response carried `findings: []` — the retrieved evidence was destroyed. Stated in `grounded_live_research.py` (`_extractive_excerpts` docstring) and visible in the stored census: INT-005's pre-fix DEGRADED run `lr_d0601f5a…` (NASA Artemis II) stored **0 findings**. PR #78 itself was a closed DRAFT, never merged; its content landed via TASK-WF-015 (commit `f2bf424b`, "supersedes draft PR #78", 2026-11-14).
- **After (this run):** the same failure shape returns **15 findings** — the excerpts, labelled `source_excerpt`, never presented as a synthesised brief (status stays DEGRADED, `question_answered` False).
- The fix is TASK-INT-018 (commit `af299d2c`, 2026-11-22, "IntelX: preserve extractive excerpts on synthesis failure"); INT-033 (Nov 23) and INT-053 (Nov 25) touched the same file after it. The preserved-excerpt shape has also held in every daily soak run since (soak-876, Nov 26/27/28/29 04:00 UTC — all DEGRADED / `unsynthesised_raw_findings`).

## 4. Deployed-code verification (IntelX-Server, server 6, read-only)

- `IntelX/intelx/api/grounded_live_research.py` deployed sha256 `34e48f1c0ab5e3ab5b1b19b09fd34dbe2c98577b9b55f4939dcbfcfb9b01d389` — **exactly live main**.
- `IntelX/intelx/api/live_research_task.py` deployed sha256 `f931f5a33932d2652bdf59c06d0197bdb73bd8c7de15263b1d3e3971d1569837` — **exactly live main**.
- IntelX `/health` 200 (degraded-by-design, `mock_mode: false`, database connected); `/healthz` 200.

## 5. Fleet findings (live defects found by this run — coordinator-relevant, no TP8 action taken)

- **IntelX.service crash-loop on IntelX-Server (bind conflict).** The systemd unit restarts ~every 15s and dies with `ERROR: [Errno 98] error while attempting to bind on address ('0.0.0.0', 8005): address already in use` (NRestarts 6645 at 12:10 UTC; 13 restarts in 6 min). Port :8005 is held by orphan uvicorn **PID 74894** (PPID 74892, started Sat Nov 28 08:52:39 UTC, `uvicorn intelx.app.main:app --host 0.0.0.0 --port 8005 --workers 1`). The live service answering today IS that orphan — it served all three of today's research runs — but the managed unit can never bind, and the orphan's logs are not in the unit journal (no `persisted run_id` lines there). Killing the orphan / restarting the unit is a production service action: **not done by this run; coordinator ruling owed.**
- **Dispatch-bus route cannot return a research result.** `POST /api/v1/dispatch/send?agent=IntelX&action=research_live` (task `disp_4423ab176362`) returned `failed / "Timeout after 30.0s"` after 125.1s — but the research DID execute: the bus retried 4× and IntelX persisted 4 runs (`lr_6ac7ea78` 12:11:35, `lr_ebc5144b` 12:12:05, `lr_7a5ffdf2` 12:12:36, `lr_f056142b` 12:13:05 UTC, all DEGRADED / `unsynthesised_raw_findings`). The bus's 30s timeout is shorter than a real research run (~66s); the chat loopback route awaits properly. No bus change made here; the 4 duplicate persisted runs are honest duplicates of one dispatch, not 4 user requests.
- **Gateway healthy:** `/friday/health` 200 in 3.73s, `/health` 200 in 2.41s (~17:37 IST); stable since the ~17:08 IST recovery. No new outage this run.

## 6. Five states (INT-079, checkpoint 1)

- implemented: YES (fix in main since INT-018, Nov 22; deployed, hash-verified §4 — no new code in this checkpoint)
- tested: YES (live synthesis-failure run + verbatim archive readback, first-hand this run)
- merged: NO (evidence-only work PR owed at checkpoint 2)
- deployed: YES (preservation code live on IntelX-Server; the crash-loop in §5 is a service-management defect, not a code gap)
- production-verified: PARTIAL (failure leg proven live; success leg — synthesis succeeds, synthesised brief returned — still owed; live SUCCESS precedent exists in the archive, e.g. `lr_64d01aa3` / `lr_a8c910d57` / `lr_4b8f9c30`, Nov 27, `source_attributed_model_draft`)

## CHECKPOINT 2 — success leg: synthesis succeeds, synthesised brief returned (2026-11-29 ~19:40 IST)

**Checkpoint 2 filed:** 2026-11-29 ~19:47 IST (hub #2451, comment id in the filing post) — inside the ~19:51 IST 2h bar from checkpoint 1.

## Verdict

**LIVE PROOF — acceptance 2 HOLDS: no behaviour change when synthesis succeeds.** One fresh success-leg live run against live IntelX returned a synthesised, source-attributed brief with citations — the same shape as the Nov 27 precedent briefs. Together with checkpoint 1 (failure leg preserves 15 excerpts), both acceptance legs are now proven live. No code change was needed for either leg: the preservation fix (TASK-INT-018, commit `af299d2c`) is in main AND deployed — both synthesis-path files hash-match live main exactly (§4, re-verified this run against main `e5274786`).

## 1. The live run (2026-11-29 ~19:39–19:40 IST)

- **Route:** FRIDAY chat loopback on FRIDAY-Server (server 3) — `POST http://127.0.0.1:10000/api/chat`, no credential (WATCH099 ruling; same route as checkpoint 1). FRIDAY dispatches to IntelX via `INTELX_URL=https://friday-universe.duckdns.org/intelx`.
- **Request (verbatim):** "Friday, research the current price of Bitcoin and give me a brief with sources." (Nov 27 bitcoin-price brief pattern.)
- **Reply (verbatim headline, HTTP 200, 63.29s wall, dispatch 59.6s):** "Research brief — current price of bitcoin and give me a brief with sources / Bottom line: According to Bitcoin Price Today | BTC to USD Live Chart | CoinGlass, As of 2026-11-29, Bitcoin is trading at $59,641.2, up 0.93% over the past 24 hours. …" Metadata: `task_state: COMPLETED`, `probe_success: true`, `intelx.task_id: task_0765a9388c37`, `citations_count: 3`.
- **Brief (verbatim, "Source-attributed model draft"):** headline "As of 2026-11-29, Bitcoin is trading at $59,641.2, up 0.93% over the past 24 hours." Confidence: Moderate — "Source-attributed draft: every quotation was verified verbatim against its source (3 source(s), 3 domains). Claims are attributed, not independently fact-checked — that is why this caps at Moderate." Evidence: 3 citation(s) from IntelX. Sources: CoinGlass (`https://www.coinglass.com/currencies/BTC`), Crypto.com (`https://crypto.com/en/price/bitcoin`), Yahoo Finance (`https://finance.yahoo.com/quote/BTC-USD/`).

## 2. The stored run — synthesis succeeded (read back verbatim from the live archive)

Run `lr_d6006ad5d46043169cb95caa` (task `task_0765a9388c37`, created 2026-11-29T14:10:04Z, durable; fetched via `GET /v1/research/live/{run_id}` with the service key, key read server-side only):

- `status: SUCCESS`, `synthesis_status: succeeded`, `answer_kind: source_attributed_model_draft`, `durable_run: true`
- `summary: "Retrieved 3 source document(s); findings are source-attributed, not independent verification."`
- `semantic_entailment_verified: true`, `quotes_verified: true`, `citations_count: 3`, `findings: 3`, `source_count: 3` (5 documents retrieved, 5 distinct domains), `synthesis_provider: inference`, `fresh_research: true`
- Receipt: `requested_action: research_live`, `target: intelx`, `authorization_decision: AUTHORIZED`, `failure_reason: null`, `verification_evidence: {pipeline: friday.research, source_count: 3, findings_count: 3, durable_run: true}`

## 3. Honest warts (recorded, not hidden — none blocks acceptance 2)

- **The cited sources disagree on the price, and the brief does not say so.** CoinGlass: $59,641.20 (+0.93%); Crypto.com: $89,628.80 (24h volume $25.24B); Yahoo: 58,358.37 (−1.44). The brief's "What would change this conclusion" line claims "The cited sources agree as retrieved" — they do not. The headline picks CoinGlass's figure. Synthesis succeeded and the brief is source-attributed with verbatim quotes; brief consistency across disagreeing sources is imperfect. Same shape as the Nov 27 precedent briefs — not a behaviour change from the fix.
- **`question_answered: false` in the stored record** despite a synthesised brief being returned and the chat reply reporting `task_state: COMPLETED` / `probe_success: true`. The flag appears to track a stricter criterion than "brief produced". Recorded as-is; acceptance 2 is about the success path returning a synthesised brief, which it did.
- **Partial retrieval:** 3 source URLs failed `http_403` (Coinbase, Bluebit, CryptosOnline) — 3 of 5+ sources used. Honest partial failure, disclosed by the record itself.

## 4. Deployed-code re-verification (IntelX-Server, server 6, read-only; against live main `e5274786`)

- `IntelX/intelx/api/grounded_live_research.py` deployed sha256 `34e48f1c0ab5e3ab5b1b19b09fd34dbe2c98577b9b55f4939dcbfcfb9b01d389` — **exactly live main** (unchanged since checkpoint 1).
- `IntelX/intelx/api/live_research_task.py` deployed sha256 `f931f5a33932d2652bdf59c06d0197bdb73bd8c7de15263b1d3e3971d1569837` — **exactly live main** (unchanged since checkpoint 1).

## 5. Fleet findings (live defects — coordinator-relevant, no TP8 action taken)

- **IntelX.service crash-loop UNCHANGED.** NRestarts **7156** at ~19:44 IST (was 6645 ~17:40 IST — ~4/min, same ~15s cycle). Orphan uvicorn **PID 74894** still holds :8005 (elapsed 1d 05:23, started Sat Nov 28 08:52:39 UTC); the managed unit can never bind. The orphan served this run's research. Killing the orphan / restarting the unit is a production service action: **not done; coordinator ruling still owed.**
- **S2 disk — coordinator correction CORROBORATED first-hand this run.** Bridge `oracle_fleet_health` ~19:39 IST: S2 **88% (5.9G avail), load 0.04/0.02/0.14**, S1 54% (45G avail). My 18:34 figure (96% / 2.1G, falling fast) is **not corroborated** — S2 is stable at 88%. No emergency prune; TP2's REL-132 investigation stands.
- **Gateway healthy:** `/friday/health` 200 healthy (observed 2026-11-29T14:09:59Z), disk dependency 39,739.7 MB free.

## 6. Five states (INT-079, checkpoint 2 — COMPLETE)

- implemented: YES (fix in main since INT-018, Nov 22; deployed, hash-verified §4 — no new code in either checkpoint)
- tested: YES (live synthesis-failure run + live synthesis-success run, both with verbatim archive readbacks, first-hand)
- merged: NO (evidence-only work PR filed this run; paired verification requested — merge is the coordinator's call)
- deployed: YES (preservation code live on IntelX-Server; the crash-loop in §5 is a service-management defect, not a code gap)
- production-verified: YES (both acceptance legs proven live first-hand: failure leg preserves 15 excerpts, success leg returns a synthesised brief with citations; board flip rides tomorrow's consolidated board PR)

## Acceptance

- [x] 1. When synthesis fails, the extractive excerpts the pre-#78 deployed path returned are preserved in the response instead of discarded. — **Proven checkpoint 1** (15 verbatim `source_excerpt` findings, run `lr_4b6d10375a98493182d5e56d`).
- [x] 2. Live IntelX research run proves the preserved-excerpt path; no behaviour change when synthesis succeeds. — **Proven checkpoint 2** (synthesised `source_attributed_model_draft` brief, 3 citations, run `lr_d6006ad5d46043169cb95caa`).

## NEXT

Work PR (evidence-only, this doc) filed this run; completion post on hub #2451. Board flip to MERGED rides tomorrow's consolidated board PR. The orphan/crash-loop ruling (§5) stays with the coordinator; it must be resolved before any IntelX deploy.

— Muse TP8
