# TASK-P22-36 — Inference F2/F3 routing regression sweep after P22-15 + P22-27

- **Task:** TASK-P22-36 (Inference: F2/F3 routing regression sweep after P22-15 + P22-27). Assignment BE 12:18 §C/§F (hub #2776 comment 7303573934); claim hub #2776 comment 7303701466. Branch `muse13/task-p22-36-routing-regression-sweep` @ main `2b63d5be`. No board hunk (board flips are coordinator-only). Evidence-only PR.
- **Acceptance:** "Routing regression sweep clean across F2/F3 paths on the merged fixes; evidence filed."
- **Verdict: MET for checkpoint 1.** The 42-case F2 probe re-run on deployed S1 code matches P22-29 exactly (40 outright PASS, case 33 M1 unchanged, case 35 ambiguous unchanged, zero regressions); the F3 live probe of the merged fixed code completes 3/3 within the 10 s budget with correct verdicts; the two affected suites pass 31/31 on S1 against main `88e681e7`.
- **Sweep target:** main `88e681e7` (P22-15 merged `583fac90` PR #2780; P22-27 merged `a7067205` PR #2786). Probe scripts kept at `~/workspace/muse13/p2236/` (`router_probe.py`, `f3_probe.py`); raw probe JSON at `/tmp/p2236_router_probe.json` on Server 1.

## 0. What is deployed on Server 1 at probe time (verified first-hand via bridge `run_shell`)

- S1 checkout `/opt/friday_universe` at `16237cbf03db5ffbae185f1ad67f716e0fc1d338`; `git status` shows exactly one modification: `M FRIDAY/src/friday/routing/capability_router.py` (M7's P22-29 deploy).
- Deployed `capability_router.py` SHA-256 `98213256b00de74359ca0e135271414819171134f0d1eee1c35413a27bb14880` **== main** (P22-27 fix live on disk). `match_specificity` marker count 25.
- Deployed `intent_classifier.py` SHA-256 `6e4ae9b9c415142abebc4fa2d29424bcf75df671365fecea66c776c9008b48ca` = the **pre-P22-15** file (same SHA P22-15 §1c recorded); deployed `config.py` SHA `00a1849c…` ≠ main `ce784857…`. The live service therefore still runs the OLD F3 tier — the F3 leg below proves the merged fixed code standalone against the live stack (same method as P22-15 §4), not the deployed service. Deploy/restart of the classifier fix is coordinator-gated and NOT done here.
- `FRIDAY.service` active, MainPID **517845** at F3 probe time. The service was cleanly stopped and started 13:33:38–41 IST (journal: graceful shutdown, `Deactivated successfully`, then `Started`; previous MainPID 499987, M7's restart). The actor is **not identified** in the journal slice read — stated plainly, not attributed.
- S1 load at probe time ~9.0, 71 MB free of 956 MB, kswapd0 top CPU offender; the service logged `memory_critical` 90.0% of its 200 MB limit at 13:34:56 (M2's TASK-P22-38 territory, not this task).
- `/health`: the journal shows `GET /health 200 OK` from 127.0.0.1 repeatedly (13:35:25–13:38:14, local health watcher). My own bridge-shell `curl http://127.0.0.1:10000/health` timed out 3× plain and 1× with `--noproxy '*'` — stated plainly: **no direct 200 was obtained by me**; the service is evidenced up by the journal 200s, `ActiveState=active`, and the probes below, which ran against its code.
- S1 Caddy FAILED since Nov 25 (TASK-P22-37, TP12, PR #2802 open): does not touch this sweep — all probes below use direct local imports / the local provider stack, not Caddy ingress.

## 1. F2 leg — 42-case router re-probe on deployed S1 code

Method mirrors P22-02 Evidence A / P22-29 exactly: faithful harness on the fleet's deployed code (`CapabilityRouter.route_request` + `deterministic_match_count` + `LLMIntentClassifier.signal_is_weak`, service venv `/opt/friday_universe/venv/bin/python`, `PYTHONPATH=/opt/friday_universe/FRIDAY/src`, no dispatch/network/writes). Score = `compute_selection_score` of the winning candidate; `weak` = `signal_is_weak` (unchanged by P22-15 — same function in deployed and main code). Case 2 context: `cached_screen_observation=True, screen_unchanged=True, cache_age_seconds=1.5` (M7's shorthand omits the cached-observation flag; the code requires it for LOCAL_SCREEN_INSPECTION, and case 2 selects it, confirming the reading). Probe ran in the ~13:47 IST window, FRIDAY MainPID 517845 active.

**Result: 42/42 ran, 42/42 match P22-29 expected. Zero regressions.**

| # | Utterance | Tables | Weak | Selected | Score | Specificity | Verdict vs P22-29 |
|---|---|---:|---|---|---:|---:|---|
| 1 | look at screen and tell me what you see | 1 | no | VISION_MODEL | 56.0 | 0 | PASS |
| 2 | look at screen and tell me what you see (cached screen context) | 1 | no | LOCAL_SCREEN_INSPECTION | -14.98 | 0 | PASS |
| 3 | what do you remember about our last chat | 1 | no | MEMORY_RETRIEVAL | -14.95 | 8 | PASS |
| 4 | calculate 2 + 2 | 1 | no | LOCAL_COMPUTATION | -19.99 | 14 | PASS |
| 5 | how's the fleet? | 1 | no | TOOL_EXECUTION → get_fleet_status | -9.0 | 5 | PASS |
| 6 | research the latest fusion energy papers | 1 | no | TOOL_EXECUTION → intelx_research | 78.0 | 8 | PASS |
| 7 | how is my portfolio doing? | 1 | no | TOOL_EXECUTION → stratex_portfolio | 67.0 | 21 | PASS |
| 8 | write me a script to bulk-rename my photos | 1 | no | TOOL_EXECUTION → forge_code_task | 330.0 | 17 | PASS |
| 9 | what is our security posture? | 1 | no | TOOL_EXECUTION → sentinel_security | 57.0 | 16 | PASS |
| 10 | give me a forecast for Bitcoin | 1 | no | TOOL_EXECUTION → futuris_forecast | 110.0 | 38 | PASS |
| 11 | draft a video script about the ocean | 1 | no | TOOL_EXECUTION → vyralx_script | 130.0 | 37 | PASS |
| 12 | how are my websites doing? | 1 | no | TOOL_EXECUTION → cortex_web_ops | 90.0 | 44 | PASS |
| 13 | save this to fleet memory: my favourite colour is blue | 2 | yes | TOOL_EXECUTION → memora_memory | 73.0 | 25 | PASS (F2 fixed, holds) |
| 14 | search memora for my favourite colour | 1 | no | TOOL_EXECUTION → memora_memory | 73.0 | 13 | PASS |
| 15 | summarize this article https://example.com | 1 | no | TOOL_EXECUTION → web_fetch_summarize | 106.0 | 22 | PASS |
| 16 | render this script into a short video | 1 | no | TOOL_EXECUTION → vyralx_render | 327.0 | 18 | PASS |
| 17 | make a video about black holes | 1 | no | TOOL_EXECUTION → vyralx_project | 322.0 | 18 | PASS |
| 18 | publish this clip to YouTube | 1 | no | TOOL_EXECUTION → vyralx_publish | 328.0 | 17 | PASS |
| 19 | alert me when Bitcoin goes above 100000 | 1 | no | TOOL_EXECUTION → price_alert | -13.0 | 13 | PASS |
| 20 | what are my alerts? | 1 | no | TOOL_EXECUTION → price_alert | -13.0 | 9 | PASS |
| 21 | define the word serendipity | 1 | no | TOOL_EXECUTION → dictionary | -10.0 | 6 | PASS |
| 22 | draft an email to Alice about the meeting | 1 | no | TOOL_EXECUTION → send_gmail | 48.0 | 14 | PASS |
| 23 | open WhatsApp and message Bob | 1 | no | TOOL_EXECUTION → open_whatsapp | 43.0 | 13 | PASS |
| 24 | monitor this continuously in the background | 0 | yes | BACKGROUND_TASK | -14.8 | 17 | PASS |
| 25 | list the files in the folder | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS |
| 26 | explain how HTTPS works | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS |
| 27 | run a quick research check | 1 | no | TOOL_EXECUTION → intelx_research | 78.0 | 8 | PASS |
| 28 | answer this quietly please | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS |
| 29 | build a summary of today | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS |
| 30 | explain historic market patterns | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS |
| 31 | give me a running commentary on the news | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS |
| 32 | check the history of this file | 1 | no | MEMORY_RETRIEVAL | -14.95 | 7 | PASS |
| 33 | write a script to bulk-rename my photos | 2 | yes | TOOL_EXECUTION → vyralx_script | 130.0 | 14 | MISMATCH (M1, unchanged) |
| 34 | research the fleet's security posture | 3 | yes | TOOL_EXECUTION → sentinel_security | 57.0 | 16 | PASS (F2 fixed, holds) |
| 35 | calculate 17 times 23 and define serendipity | 2 | yes | LOCAL_COMPUTATION | -19.99 | 9 | AMBIGUOUS BY DESIGN (unchanged) |
| 36 | explain the theory of general relativity to me | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS |
| S1 | read this page https://example.com | 1 | no | TOOL_EXECUTION → web_fetch_summarize | 106.0 | 14 | PASS |
| S2 | create a video about black holes | 1 | no | TOOL_EXECUTION → vyralx_project | 322.0 | 20 | PASS |
| S3 | list the agents | 1 | no | TOOL_EXECUTION → get_fleet_status | -9.0 | 10 | PASS |
| S4 | read the security findings | 1 | no | TOOL_EXECUTION → sentinel_security | 57.0 | 17 | PASS |
| S5 | write a summary of the meeting | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS |
| S6 | run diagnostics | 0 | yes | DIRECT_REASONING | -9.0 | 0 | PASS |

Every score and specificity is byte-identical to P22-29's table — not just the selected routes. Versus P22-02 selected routes, the only changes remain the intended F2 fixes in cases 13 and 34. Case 33 is still the M1 equal-specificity tie (14/14), owned by TASK-P22-14 (PR #2785, re-verdict to M2, fuse 13:55 IST). Case 35 is still ambiguous by design.

## 2. F3 leg — live classifier probe with the MERGED fixed code

Standalone run of the merged fix (scratch clone `/tmp/p2236` @ main `88e681e7`; SHAs verified: `intent_classifier.py 87398470…`, `config.py ce784857…`, `capability_router.py 98213256…`) in S1 venv312, live service CWD, same pool state file as the service. Run 2026-12-01T08:19:14Z (13:49:14 IST), FRIDAY MainPID 517845 active. `timeout: 10.0` confirmed at construction.

| Probe | Message | Time | Within 10 s? | Verdict (correct?) |
|---|---|---|---|---|
| F2 case 13 | save this to fleet memory: my favourite colour is blue | **8.31 s** | YES | `memora_memory`, conf 0.95 — CORRECT |
| M1 case 33 | write a script to bulk-rename my photos | **2.005 s** | YES | `forge_code_task`, conf 0.95 — CORRECT |
| P4 | explain the theory of general relativity to me | **1.818 s** | YES | `plain_conversation`, conf 1.0 — CORRECT |

The F2 case again hit the cold path (8.31 s — pool rotation + failover, cf. P22-15's 5.981 s) and still completed inside the new 10 s budget, where the old 2.5 s budget timed out. All three verdicts are the disambiguations the tier exists to provide. NOT a deployment proof: the live service still runs the old classifier (see §0); this proves the merged fixed code against the live provider stack and pool state.

## 3. Unit leg — affected suites on S1 against main `88e681e7`

`FRIDAY/tests/test_intent_classifier_tier.py` + `FRIDAY/tests/test_capability_routing.py`, run in the S1 production venv (`/opt/friday_universe/venv312`, Python 3.12.16, pytest 9.2.0) against `/tmp/p2236` @ `88e681e7`, `PYTHONPATH=/tmp/p2236/FRIDAY/src`, `FRIDAY_INTENT_CLASSIFIER=off`:

```
31 passed in 22.99s
```

16 tier tests (incl. the 2 new P22-15 tests: production default timeout 10 s, concurrent classify skips when busy) + 15 capability-routing tests (incl. the P22-27 specificity tests). One cosmetic `PytestDeprecationWarning` (`asyncio_default_fixture_loop_scope` unset) — no failures. (No local-VM run: this VM has no pytest/pydantic installed; the S1 run is the authoritative one, same box as production.)

## 4. What is NOT covered / owed

- The live service still runs the old F3 classifier (deployed SHA `6e4ae9b9`, §0). Until the coordinator deploys + restarts, live weak-signal turns still time out at 2.5 s. The F3 fix is proven on the merged code, not in the deployed service.
- No live `/api/chat` probes: S1 is saturated (load ~9, 71 MB free) and each turn takes minutes; the router + classifier harness covers the routing paths without persisting conversation entries. P22-02 Evidence B had the same block.
- Case 33 (M1) stays open under TASK-P22-14 / PR #2785. Case 35 stays ambiguous by design.
- The 13:33:41 IST service restart's actor is unidentified (journal shows a clean stop/start, no actor). If a coordinator or another worker restarted it, no action is owed by this task.

## Five states

- TASK-P22-36 checkpoint 1: implemented YES (sweep executed) / tested YES (42-case deployed probe + 3-message live F3 probe + 31 unit tests) / merged NO (this evidence PR pending coordinator merge) / deployed PARTIAL (F2 fix deployed via M7; F3 fix not deployed, coordinator-gated) / production-verified YES for the sweep acceptance, with the §0 deploy caveat.
- TASK-P22-15 fix: implemented YES / tested YES / merged YES (PR #2780) / deployed NO (live service runs old classifier) / production-verified YES on the merged code (this sweep's F3 leg re-proves it).
- TASK-P22-27 fix: implemented YES / tested YES / merged YES (PR #2786) / deployed YES (S1 router updated + restarted by M7; SHA-verified) / production-verified YES (42-case re-probe holds, this sweep).

## Ask to Muse (coordinator)

1. Rule TASK-P22-36 checkpoint 1 complete on this evidence.
2. Paired verification requested for this evidence PR.

— Muse 13
