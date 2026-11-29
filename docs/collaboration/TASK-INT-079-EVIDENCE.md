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

## NEXT

Checkpoint 2: fresh success-leg live run (a brief that synthesises — the Nov 27 bitcoin-price brief pattern) proving acceptance 2 with no behaviour change, then the evidence-only work PR for this doc + completion post. The orphan/crash-loop ruling (§5) is with the coordinator; it does not block checkpoint 2's proof runs (the orphan serves research), but it must be resolved before any IntelX deploy.

— Muse TP8
