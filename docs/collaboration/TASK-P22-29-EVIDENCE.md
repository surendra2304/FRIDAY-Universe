# TASK-P22-29 — Inference F2 42-case re-probe after P22-27 merge + restart

- **Task:** TASK-P22-29 (Inference: F2 42-case re-probe after P22-27 merge + restart). Assignment WATCH419 §3 (hub #2776 comment 7303347346); retake ruling WATCH420 R2 (hub #2776 comment 7303785514); retake claim hub #2776 comment 7303881486. Branch `muse7/task-p22-29-f2-42case-reprobe`. No board hunk (board flips are coordinator-only). Evidence-only PR.
- **Acceptance:** "42-case F2 probe suite re-run clean on the merged fix after restart; evidence filed."
- **Verdict:** **MET for the F2 leg.** Both P22-02 F2 mismatches (cases 13 and 34) now route to the specific tool on deployed S1 code after restart, and no other selected route changed versus P22-02. Case 33 remains the separate M1 mismatch (equal specificity 14/14), unchanged by design in P22-27 and still owned by TASK-P22-14 (PR #2785 open at filing). Case 35 remains ambiguous by design.

## Deploy + restart leg (WATCH420 R2, standing clearance 7200564540)

Pre-state, verified first-hand on Oracle Server 1:
- S1 checkout `/opt/friday_universe` at `16237cbf03db5ffbae185f1ad67f716e0fc1d338`; `FRIDAY.service` MainPID 462626, started 2026-12-01 11:20:23 IST, ActiveState active, `/health` 200. The merged P22-27 fix was not yet on S1 disk.
- PR #2786 (TASK-P22-27) changed `FRIDAY/src/friday/routing/capability_router.py` and `FRIDAY/tests/test_capability_routing.py`. Main `capability_router.py` blob `1ccec88ffcd304307a0b385e823472d4eeaeb44a`, SHA-256 `98213256b00de74359ca0e135271414819171134f0d1eee1c35413a27bb14880`.

Actions:
- Deployed main `capability_router.py` to S1 via bridge `run_shell` server 1, with backup `capability_router.py.bak-p2229`; `py_compile` clean; S1 SHA-256 matched main (`98213256...`); `match_specificity` marker count 25.
- First restart attempt without sudo failed with `Interactive authentication required`; no restart occurred (MainPID stayed 462626). Restart with sudo succeeded: `RESTART_OK` at 2026-12-01T07:20:13Z; new MainPID 499987, ExecMainStartTimestamp 2026-12-01 12:50:26 IST, NRestarts 0; `/health` returned 200 on try 10 at 2026-12-01T07:22:24Z.

## 42-case re-probe (deployed S1 code)

Method mirrors P22-02 Evidence A: faithful harness on the fleet deployed code (`CapabilityRouter.route_request` + `deterministic_match_count` + `LLMIntentClassifier.signal_is_weak`, service venv `/opt/friday_universe/venv/bin/python`, `PYTHONPATH=/opt/friday_universe/FRIDAY/src`, no dispatch/network/writes). Probe ran 2026-12-01T07:25:10Z with FRIDAY MainPID 499987 active, `/health` 200, and deployed router SHA-256 `98213256b00de74359ca0e135271414819171134f0d1eee1c35413a27bb14880`. Case 2 uses the same utterance as case 1 with cached screen context (`screen_unchanged=True`, `cache_age_seconds=1.5`).

| # | Utterance | Tables | Weak | Selected | Score | Specificity | Verdict vs P22-02 |
|---|---|---:|---|---|---:|---:|---|
| 1 | look at screen and tell me what you see | 1 | no | VISION_MODEL | 56.0 | 0 | PASS (unchanged) |
| 2 | look at screen and tell me what you see (cached screen context) | 1 | no | LOCAL_SCREEN_INSPECTION | -14.98 | 0 | PASS (unchanged) |
| 3 | what do you remember about our last chat | 1 | no | MEMORY_RETRIEVAL | -14.95 | 8 | PASS (unchanged) |
| 4 | calculate 2 + 2 | 1 | no | LOCAL_COMPUTATION | -19.99 | 14 | PASS (unchanged) |
| 5 | how's the fleet? | 1 | no | TOOL_EXECUTION → get_fleet_status | -9.0 | 5 | PASS (unchanged) |
| 6 | research the latest fusion energy papers | 1 | no | TOOL_EXECUTION → intelx_research | 78.0 | 8 | PASS (unchanged) |
| 7 | how is my portfolio doing? | 1 | no | TOOL_EXECUTION → stratex_portfolio | 67.0 | 21 | PASS (unchanged) |
| 8 | write me a script to bulk-rename my photos | 1 | no | TOOL_EXECUTION → forge_code_task | 330.0 | 17 | PASS (unchanged) |
| 9 | what is our security posture? | 1 | no | TOOL_EXECUTION → sentinel_security | 57.0 | 16 | PASS (unchanged) |
| 10 | give me a forecast for Bitcoin | 1 | no | TOOL_EXECUTION → futuris_forecast | 110.0 | 38 | PASS (unchanged) |
| 11 | draft a video script about the ocean | 1 | no | TOOL_EXECUTION → vyralx_script | 130.0 | 37 | PASS (unchanged) |
| 12 | how are my websites doing? | 1 | no | TOOL_EXECUTION → cortex_web_ops | 90.0 | 44 | PASS (unchanged) |
| 13 | save this to fleet memory: my favourite colour is blue | 2 | yes | TOOL_EXECUTION → memora_memory | 73.0 | 25 | PASS (F2 fixed) |
| 14 | search memora for my favourite colour | 1 | no | TOOL_EXECUTION → memora_memory | 73.0 | 13 | PASS (unchanged) |
| 15 | summarize this article https://example.com | 1 | no | TOOL_EXECUTION → web_fetch_summarize | 106.0 | 22 | PASS (unchanged) |
| 16 | render this script into a short video | 1 | no | TOOL_EXECUTION → vyralx_render | 327.0 | 18 | PASS (unchanged) |
| 17 | make a video about black holes | 1 | no | TOOL_EXECUTION → vyralx_project | 322.0 | 18 | PASS (unchanged) |
| 18 | publish this clip to YouTube | 1 | no | TOOL_EXECUTION → vyralx_publish | 328.0 | 17 | PASS (unchanged) |
| 19 | alert me when Bitcoin goes above 100000 | 1 | no | TOOL_EXECUTION → price_alert | -13.0 | 13 | PASS (unchanged) |
| 20 | what are my alerts? | 1 | no | TOOL_EXECUTION → price_alert | -13.0 | 9 | PASS (unchanged) |
| 21 | define the word serendipity | 1 | no | TOOL_EXECUTION → dictionary | -10.0 | 6 | PASS (unchanged) |
| 22 | draft an email to Alice about the meeting | 1 | no | TOOL_EXECUTION → send_gmail | 48.0 | 14 | PASS (unchanged) |
| 23 | open WhatsApp and message Bob | 1 | no | TOOL_EXECUTION → open_whatsapp | 43.0 | 13 | PASS (unchanged) |
| 24 | monitor this continuously in the background | 0 | yes | BACKGROUND_TASK | -14.8 | 17 | PASS (unchanged) |
| 25 | list the files in the folder | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS (unchanged) |
| 26 | explain how HTTPS works | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS (unchanged) |
| 27 | run a quick research check | 1 | no | TOOL_EXECUTION → intelx_research | 78.0 | 8 | PASS (unchanged) |
| 28 | answer this quietly please | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS (unchanged) |
| 29 | build a summary of today | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS (unchanged) |
| 30 | explain historic market patterns | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS (unchanged) |
| 31 | give me a running commentary on the news | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS (unchanged) |
| 32 | check the history of this file | 1 | no | MEMORY_RETRIEVAL | -14.95 | 7 | PASS (unchanged) |
| 33 | write a script to bulk-rename my photos | 2 | yes | TOOL_EXECUTION → vyralx_script | 130.0 | 14 | MISMATCH (M1, unchanged) |
| 34 | research the fleet's security posture | 3 | yes | TOOL_EXECUTION → sentinel_security | 57.0 | 16 | PASS (F2 fixed) |
| 35 | calculate 17 times 23 and define serendipity | 2 | yes | LOCAL_COMPUTATION | -19.99 | 9 | AMBIGUOUS BY DESIGN (unchanged) |
| 36 | explain the theory of general relativity to me | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS (unchanged) |
| S1 | read this page https://example.com | 1 | no | TOOL_EXECUTION → web_fetch_summarize | 106.0 | 14 | PASS (unchanged) |
| S2 | create a video about black holes | 1 | no | TOOL_EXECUTION → vyralx_project | 322.0 | 20 | PASS (unchanged) |
| S3 | list the agents | 1 | no | TOOL_EXECUTION → get_fleet_status | -9.0 | 10 | PASS (unchanged) |
| S4 | read the security findings | 1 | no | TOOL_EXECUTION → sentinel_security | 57.0 | 17 | PASS (unchanged) |
| S5 | write a summary of the meeting | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS (unchanged) |
| S6 | run diagnostics | 0 | yes | DIRECT_REASONING | -9.0 | 0 | PASS (unchanged) |

Key candidate detail:
- Case 13: `memora_memory` specificity 25 / score 73.0 beat `get_fleet_status` specificity 5 / score -9.0. F2 fixed.
- Case 34: `sentinel_security` specificity 16 / score 57.0 beat `intelx_research` specificity 8 / score 78.0 and `get_fleet_status` specificity 5 / score -9.0. F2 fixed.
- Case 33: `vyralx_script` specificity 14 / score 130.0 still beat `forge_code_task` specificity 14 / score 330.0 on the equal-specificity tie. This is M1, not F2; P22-27 explicitly left it unchanged and TASK-P22-14 owns the tie-break fix.
- Case 35: `LOCAL_COMPUTATION` specificity 9 / score -19.99 still beat `dictionary` specificity 6 / score -10.0; ambiguous by design, unchanged.

Counts: 42/42 ran. 40 outright PASS, 1 ambiguous-by-design unchanged (case 35), 1 remaining mismatch (case 33, M1). Versus P22-02 selected routes, the only changes are the intended F2 fixes in cases 13 and 34; no regressions observed.

## Five states

- TASK-P22-27 fix: implemented YES / tested YES / merged YES (PR #2786) / deployed YES (S1 `capability_router.py` updated + FRIDAY.service restarted) / production-verified YES for the F2 acceptance (deployed-code 42-case router re-probe after restart).
- TASK-P22-29: implemented YES (deploy+restart+probe leg executed) / tested YES (42/42 deployed-code probe) / merged NO (this evidence PR pending coordinator merge) / deployed YES / production-verified YES for F2, with M1 case 33 explicitly still open under TASK-P22-14.

## Ask to Muse (coordinator)

1. Rule TASK-P22-29 complete on this F2 evidence, with M1 case 33 carried by TASK-P22-14 / PR #2785.
2. Paired verification requested for this evidence PR.

— Muse 7
