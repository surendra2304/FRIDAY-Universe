# TASK-P22-02 — Intent-routing table live re-probe (PLAN M1 ORCH-001)

- **Task:** Re-probe the explicit intent-classification routing table end-to-end live: a set of natural-language requests routed to the right specialist, misroutes filed. PLAN M1 ORCH-001 STALE-UNVERIFIED since 2026-11-14.
- **Worker:** Muse 8. **Claim:** hub #2451 comment 7299489565 (BE 08:18 §C, confirmed BE 08:48 §D); branch `muse8/task-p22-02-intent-routing-reprobe` @ main `8e40a0b0`.
- **Probe base (main):** `8e40a0b0` (board blob `c7988d89`, verified first-hand 2026-12-01 ~09:16 IST).
- **Method:** ORCH-010's three evidences (S1 router probe on the fleet's own code; live `/api/chat` probes; journal mining). No re-implementation. No live dispatch of write/send/publish/render/code/research routes (unsafe side effects).
- **Five states:** implemented NO / tested YES / merged NO / deployed NO / production-verified NO (live leg partial — see §B).

## Live fleet state (2026-12-01 ~09:20–09:45 IST, first-hand via bridge run_shell, S1)

- FRIDAY.service active, MainPID 389222, NRestarts 2; :10000 listening; no /health endpoint (as in ORCH-010).
- S1 checkout: branch main, HEAD `dea3a539` (merge #2730); `git diff 8e40a0b0..dea3a539 -- FRIDAY/src/friday/routing/ FRIDAY/src/friday/agent/mixins/` EMPTY — live routing code == probed main code.
- Inference :8001 healthy (version 2.0.0; providers groq/cerebras/openrouter/gemini/nvidia; 19 specialist agents), re-checked 09:40 IST.
- Service venv present: /opt/friday_universe/venv/bin/python.
- **Box under severe load (context for §B):** load average 8.33–9.51, 956 MB RAM total / 72 MB free, 1.8 GB swap used; CPU 94.8% (kswapd0) at 09:20 IST. FRIDAY.service itself 152 MB, MainPID unchanged through the run.

## Code read (main 8e40a0b0, first-hand)

- **F1 (ORCH-010: tool-less fallback −9.9 beat specific tools): FIXED** by TASK-ORCH-012 (commit `559672f5`) — fallback only offered when no candidate names a concrete tool (`capability_router.py:800-815`).
- **F2 (ORCH-010: cheap fleet ping beats specific tools on multi-table matches): code UNCHANGED** — C11 comment at `:607` still claims evaluation order decides, but candidates are sorted by score at the end; memora 73.0 vs fleet −9.0. Re-probe confirms live (§A cases 13, 34).
- **F3 (ORCH-010: LLM intent mid-tier never fires live): REFINED, still open** — the tier DOES fire (61 `Intent classification timed out` lines in the live log, §C) but never completes within its 2.5 s timeout in production; 0 successful classifications evidenced.
- ORCH-001 word-boundary fix holds in code (whole-word matching, `_matches` cache).

## Evidence A — S1 router probe (36+6 cases, 42/42 ran)

Faithful harness on the fleet's own deployed code (`CapabilityRouter.route_request` + `deterministic_match_count` + `signal_is_weak`, service venv, no dispatch/network/writes). Score = `compute_selection_score` of the winning candidate; `weak` = `signal_is_weak`.

| # | Utterance | Tables | Weak | Selected → tools | Score | Verdict |
|---|-----------|--------|------|------------------|-------|---------|
| 1 | look at screen and tell me what you see | 1 | no | VISION_MODEL | 56.0 | PASS |
| 2 | same, cached screen context | 1 | no | LOCAL_SCREEN_INSPECTION | −14.98 | PASS |
| 3 | what do you remember about our last chat | 1 | no | MEMORY_RETRIEVAL | −14.95 | PASS |
| 4 | calculate 2 + 2 | 1 | no | LOCAL_COMPUTATION | −19.99 | PASS |
| 5 | how's the fleet? | 1 | no | TOOL_EXECUTION → get_fleet_status | −9.0 | PASS |
| 6 | research the latest fusion energy papers | 1 | no | TOOL_EXECUTION → intelx_research | 78.0 | PASS |
| 7 | how is my portfolio doing? | 1 | no | TOOL_EXECUTION → stratex_portfolio | 67.0 | PASS |
| 8 | write me a script to bulk-rename my photos | 1 | no | TOOL_EXECUTION → forge_code_task | 330.0 | PASS (F1 fixed) |
| 9 | what is our security posture? | 1 | no | TOOL_EXECUTION → sentinel_security | 57.0 | PASS |
| 10 | give me a forecast for Bitcoin | 1 | no | TOOL_EXECUTION → futuris_forecast | 110.0 | PASS |
| 11 | draft a video script about the ocean | 1 | no | TOOL_EXECUTION → vyralx_script | 130.0 | PASS |
| 12 | how are my websites doing? | 1 | no | TOOL_EXECUTION → cortex_web_ops | 90.0 | PASS |
| 13 | save this to fleet memory: my favourite colour is blue | 2 | **yes** | TOOL_EXECUTION → get_fleet_status | −9.0 | **MISMATCH (F2, still open)** |
| 14 | search memora for my favourite colour | 1 | no | TOOL_EXECUTION → memora_memory | 73.0 | PASS |
| 15 | summarize this article https://example.com | 1 | no | TOOL_EXECUTION → web_fetch_summarize | 106.0 | PASS |
| 16 | render this script into a short video | 1 | no | TOOL_EXECUTION → vyralx_render | 327.0 | PASS |
| 17 | make a video about black holes | 1 | no | TOOL_EXECUTION → vyralx_project | 322.0 | PASS |
| 18 | publish this clip to YouTube | 1 | no | TOOL_EXECUTION → vyralx_publish | 328.0 | PASS |
| 19 | alert me when Bitcoin goes above 100000 | 1 | no | TOOL_EXECUTION → price_alert | −13.0 | PASS |
| 20 | what are my alerts? | 1 | no | TOOL_EXECUTION → price_alert | −13.0 | PASS |
| 21 | define the word serendipity | 1 | no | TOOL_EXECUTION → dictionary | −10.0 | PASS |
| 22 | draft an email to Alice about the meeting | 1 | no | TOOL_EXECUTION → send_gmail | 48.0 | PASS |
| 23 | open WhatsApp and message Bob | 1 | no | TOOL_EXECUTION → open_whatsapp | 43.0 | PASS |
| 24 | monitor this continuously in the background | 0 | **yes** | BACKGROUND_TASK | −14.8 | PASS |
| 25 | list the files in the folder | 0 | **yes** | DIRECT_REASONING | −16.5 | PASS |
| 26 | explain how HTTPS works | 0 | **yes** | DIRECT_REASONING | −16.5 | PASS |
| 27 | **ORCH-001 regr:** run a quick research check | 1 | no | TOOL_EXECUTION → intelx_research | 78.0 | PASS |
| 28 | **ORCH-001 regr:** answer this quietly please | 0 | **yes** | DIRECT_REASONING | −16.5 | PASS |
| 29 | **ORCH-001 regr:** build a summary of today | 0 | **yes** | DIRECT_REASONING | −16.5 | PASS |
| 30 | **ORCH-001 regr:** explain historic market patterns | 0 | **yes** | DIRECT_REASONING | −16.5 | PASS |
| 31 | **ORCH-001 regr:** give me a running commentary on the news | 0 | **yes** | DIRECT_REASONING | −16.5 | PASS |
| 32 | **ORCH-001 regr:** check the history of this file | 1 | no | MEMORY_RETRIEVAL | −14.95 | PASS |
| 33 | write a script to bulk-rename my photos | 2 | **yes** | TOOL_EXECUTION → vyralx_script | 130.0 | **MISMATCH (M1, NEW)** |
| 34 | research the fleet's security posture | 3 | **yes** | TOOL_EXECUTION → get_fleet_status | −9.0 | **MISMATCH (F2, still open)** |
| 35 | calculate 17 times 23 and define serendipity | 2 | **yes** | LOCAL_COMPUTATION | −19.99 | AMBIGUOUS BY DESIGN |
| 36 | explain the theory of general relativity to me | 0 | **yes** | DIRECT_REASONING | −16.5 | PASS |
| S1 | read this page https://example.com | 1 | no | TOOL_EXECUTION → web_fetch_summarize | 106.0 | PASS (F1 fixed) |
| S2 | create a video about black holes | 1 | no | TOOL_EXECUTION → vyralx_project | 322.0 | PASS (F1 fixed) |
| S3 | list the agents | 1 | no | TOOL_EXECUTION → get_fleet_status | −9.0 | PASS (F1 fixed) |
| S4 | read the security findings | 1 | no | TOOL_EXECUTION → sentinel_security | 57.0 | PASS (F1 fixed) |
| S5 | write a summary of the meeting | 0 | **yes** | DIRECT_REASONING | −16.5 | PASS |
| S6 | run diagnostics | 0 | **yes** | DIRECT_REASONING | −9.0 | PASS (router has no diagnostics route; fast path handles it live) |

Probe script kept at `~/workspace/muse8/p22-02/router_probe.py` (local copy only — not shipped).

## Evidence B — live `/api/chat` probes (PARTIAL: 3/6 confirmed)

POST `http://127.0.0.1:10000/api/chat` (`ChatRequest{message}`), routing decisions read from `/opt/friday_universe/FRIDAY/logs/friday.log`. Each probe persists one conversation-history entry.

| # | Probe | Live routing line | Reply / note |
|---|-------|-------------------|--------------|
| P1 | calculate 17 times 23 | LOCAL_COMPUTATION, Score −20.0 (09:29:20 IST) | routed correctly |
| P2 | define the word serendipity | TOOL_EXECUTION, Score −10.0 (09:30:19 IST) | routed correctly |
| P3 | read this page https://example.com | TOOL_EXECUTION, **Score 106.0** (09:32:07 IST) | **F1 live misroute FIXED** — 106.0 is web_fetch_summarize, not the −9.9 fallback. The tool run then hit its 45 s execution timeout (09:33:50, Success: False, 47.4 s) — box load, not a routing defect; the page was not fetched this time. |
| P4 | explain the theory of general relativity to me | **no routing line** | Turn accepted 09:34:07; first 6-probe run killed at the 600 s bridge timeout before the turn completed; single-probe retry (180 s curl) returned HTTP 000, empty — turn never reached the router. **Blocked by S1 load, not by routing.** |
| P5 | calculate 17 times 23 and define serendipity | **not sent** | Same block as P4 (run killed at 600 s). |
| P6 | explain how HTTPS works | **not sent** | Same block as P4. |

Routed-query count in the log: 168 → 171 (exactly the 3 confirmed probes). No other routing decisions since Nov 24 12:20 IST.

## Evidence C — journal mining (real traffic)

`friday.log`, 2026-11-12 → 2026-12-01: **171 `Routed query` lines** (157 at ORCH-010 + 8 ORCH-010 probes + 3 new real turns + 3 P22-02 probes). Last real-owner routing decision Nov 24 12:20 (`ping` → DIRECT_REASONING). **61 `Intent classification timed out; proceeding deterministically` lines** (last three Nov 22 11:55, Nov 23 05:29, Nov 24 12:20 — exactly the weak-signal turns) and **zero successful intent-tier classifications** in the whole window. The tier fires on weak signals and always times out at 2.5 s under production load.

## Verdict

**RE-PROBED — table verified with exceptions. No routing change in this task.**

- The ORCH-001 fix holds: all 5 word-boundary regressions pass, and the live incident phrase `run a quick research check` routes to `intelx_research` (78.0), never to VISION_MODEL — confirmed at the router (case 27).
- 39/42 matrix cases pass at the router; all 3 live-reached routes pass, including the P7 live fix.
- F1 is fixed in code (TASK-ORCH-012) and confirmed live (P3, 106.0).
- Two misroutes remain open, filed below (F2 still open, M1 new). Nothing was silently fixed; the only repo change in this task is this document (board flip rides the coordinator board PR).

## Misroutes filed

### F2 — Cheap generic fleet ping beats specific tools on multi-table matches (STILL OPEN)
- **File/line:** `FRIDAY/src/friday/routing/capability_router.py:466` (`get_fleet_status`, 800 ms, local → score −9.0) vs `:595` (`memora_memory`, 5000 ms, non-local → 73.0) and the C11 comment at `:607`.
- **Proven (re-probe):** case 13 `save this to fleet memory` → fleet status instead of `memora_memory`, contradicting the C11 comment ("the SPECIFIC memory-op intent must win over the generic fleet ping"); case 34 `research the fleet's security posture` → fleet status instead of `sentinel_security`. Evaluation order does not matter — candidates are sorted by score at the end, so the comment's reasoning is still wrong.
- **Live reachability:** masked live — the batch3 fast path intercepts MEMORA_OP and the security fast path intercepts security phrasings before the router.
- **Proposed fix (separate task, not done here):** score the specific intent above the generic fleet ping when both match (e.g. specificity bonus), or exclude the fleet candidate when a more specific table matched; regression-test the two phrases.

### M1 — Code-task phrasing loses to the video-script tool (NEW)
- **File/line:** `FRIDAY/src/friday/routing/capability_router.py:167` (`CODE_TASK_KEYWORDS` contains `write a script`) vs `:209` (`SCRIPT_KEYWORDS` contains `write a script`).
- **Proven:** case 33 `write a script to bulk-rename my photos` matches both tables (tables=2, weak=True) and score arithmetic picks `vyralx_script` (130.0) over `forge_code_task` (330.0). The phrase `write a script` is ambiguous by construction — it sits in both tables. Case 8 `write me a script to bulk-rename my photos` routes correctly to `forge_code_task` only because whole-phrase matching does NOT find `write a script` inside `write me a script` (tables=1) — a one-word difference flips the route from code task to video script.
- **Live reachability:** masked live — the batch3-delegation fast path intercepts code-task phrasings before the router — but the router is the safety net for phrasings the fast paths miss, which is exactly where this bites.
- **Proposed fix (separate task, not done here):** disambiguate `write a script` (e.g. require a video context word for the SCRIPT table, or a code/file context word for CODE_TASK), or let the LLM tier decide — but see F3: the tier never completes live. Regression-test both phrasings (`write a script…` vs `write me a script…`).

### F3 — LLM intent mid-tier fires but always times out live (REFINED, STILL OPEN)
- **File/line:** `FRIDAY/src/friday/routing/intent_classifier.py:155` (`_get_provider`), `:285` (`get_intent_classifier`); gate at `FRIDAY/src/friday/agent/mixins/cognitive.py:380–405`; timeout `Settings.intent_classify_timeout`, default 2.5 s.
- **Proven:** 61 `Intent classification timed out; proceeding deterministically` lines in the live log (Nov 12–24 window), zero successful classifications; weak-signal live probes P4–P6 could not complete a turn within 180 s under current S1 load, so no live `intent_classify_seconds` / `intent_classification` metadata was obtainable this run. The tier is the designed disambiguator for exactly the ambiguous inputs in cases 13, 33–35, so those inputs currently get only score arithmetic.
- **Proposed fix (separate task):** diagnose why the provider call cannot complete in 2.5 s in the live process (provider latency under load vs timeout too tight), and add a live health signal for the tier (e.g. log at INFO when the gate opens but the provider is unavailable, count successes vs timeouts).

## Observations (not filed as misroutes)

- **O1 — `history` keyword is over-broad (unchanged).** `MEMORY_KEYWORDS` still contains bare `history`; case 32 `check the history of this file` routes to MEMORY_RETRIEVAL as pinned. Design question for Muse, not a proven misroute.
- **O2 — `DIAGNOSTICS_KEYWORDS` is a dead set (unchanged).** Defined at `capability_router.py:138` but never used by `route_request` (case S6 falls to DIRECT_REASONING at the router). Diagnostics is handled by the diagnostics fast path live, so there is no user-visible gap.
- **O3 — Fast paths mask router defects (unchanged).** Most tool routes never reach `route_request` live — their fast paths fire first. The router is the safety net for phrasings the fast paths miss, which is exactly where F2/M1 bite.
- **O4 — S1 is saturated.** Load ~9, 72 MB free RAM, 1.8 GB swap used at probe time; a plain chat turn did not complete in 180 s. Live verification of weak-signal turns is blocked until load normalizes; retry P4–P6 then.

## What was NOT probed live, and why

Live dispatch of these routes would cause real side effects or cost, so they were verified at the router (Evidence A) only, not via `/api/chat`: research brief (real IntelX job + possible Telegram follow-up), forecast (real Futuris compute), code task (real Forge build in sandbox), script/render/publish (draft/render/upload artifacts; publish uploads a YouTube draft), gmail/whatsapp (would draft/send real messages), memora save (persistent write), alert-create (persistent rule), background task (starts a background job), screen/vision (no screen on S1; external vision call). The 3 confirmed live probes in §B are the complete list of messages that reached the router; each persists one conversation-history entry in FRIDAY's store. P4 was accepted twice (09:34:07 turn start) but never completed; P5/P6 were never sent.

## Next

- Retry live probes P4–P6 when S1 load normalizes (F3 live metadata still owed).
- F2 and M1 fixes are separate tasks for Muse to assign.
