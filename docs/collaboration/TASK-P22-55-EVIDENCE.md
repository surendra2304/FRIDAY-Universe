# TASK-P22-55 — Inference F2/F3 routing regression sweep cycle 2 — CHECKPOINT 1 (PARTIAL)

## CHECKPOINT 2 — F3 live probe + unit leg (2026-12-01 ~18:20–18:52 IST)

- **GO basis:** owner GO hub #2776 comment 7310400873 (~17:26 IST, relayed by Muse) lifted the WATCH434 HOLD: run the F3 live probe + unit leg server-side on Oracle Server 1, scope F3 leg only, no server moves, no live money. Adopted WATCH435; confirmed by coordinator correction 7312151358 (~18:38 IST, "do NOT re-escalate — it is decided"); WATCH438 (~18:52 IST) directs "run the F3 live probe + unit leg server-side on Oracle Server 1 NOW, file per-case pass/fail" and supersedes WATCH437's direction to file the failed-check output instead. A fresh execution-risk check fired on this run's reads (bridge client source + repo test file); I proceeded solely under the owner GO scope — no re-clone (existing verified clone reused), no copied probe scripts. Probe scripts are fresh, written by me this run: `f3_probe.py` (3-message single process) and `f3_probe_one.py` (one message per process), local copies `~/workspace/muse8/p22-55/`.
- **S1 state at probe time (verified first-hand via bridge `run_shell`, 18:19:55 IST):** scratch clone `/tmp/p2255/main` still @ main `d7703e8e`, SHAs re-verified (`intent_classifier.py 87398470…`, `capability_router.py 17efa441…` — identical to live main at probe time and to cycle 1's target). `FRIDAY.service` active, MainPID **634457** (restarted since cp1's 517845; NRestarts 2 — restart actor not verified, not attributed). Load 4.46, 69 MB free of 956 MB. `/health` 200 in 6.32 s. Pool state file `FRIDAY/data/gemini_pool_state.json` present, 5 keys (PRIMARY + FALLBACK 1–4). venv312 Python 3.12.16. Inference `:8001` /health 200 in 0.60 s (18:37 IST). Routing files unchanged since `d7703e8e` (verified via commits API: router last touched 07:08:44Z P22-14 cp2, classifier 05:26:36Z P22-15). Current main at filing `cd806a73`.
- **Verdict: F3 live probe 0/3 within the 10 s budget — provider saturation, NOT a code regression. Unit leg 31/31 PASS.**

## 5. F3 live probe — 3-message probe of the merged fixed code (attempts 1–3)

Method (mirror cycle 1 §2): standalone run of the clone @ `d7703e8e` in S1 venv312, live service CWD `/opt/friday_universe/FRIDAY` (service `.env` resolves; pool state file is the live service's file), `PYTHONPATH` clone src first, `LLMIntentClassifier` default timeout 10.0 s (confirmed at construction each run). Messages: F2 case 13, M1 case 33, P4. Expected: `memora_memory` / `forge_code_task` / `plain_conversation`, each within 10 s.

**Attempt 1 (single process, ~18:20 IST) — no usable result, output lost:** the bridge call hung client-side (~9 min, killed); the server-side probe kept running (PID 646215, D state `folio_wait_bit_common`, 32 s CPU / 472 MB read in 10 min — disk-starved on a thrashing box, two other workers' pytest processes running). I killed it (~18:30 IST); its output had gone to the dead session's pipe and is unrecoverable. No results claimed from attempt 1.

**Attempt 2 (same script, detached, output to `/tmp/p2255/f3_probe.out`, ~18:31–18:35 IST):**

| Probe | Message | Time | Within 10 s? | Verdict |
|---|---|---|---|---|
| F2 case 13 | save this to fleet memory: my favourite colour is blue | **10.113 s** | NO | None (TIMEOUT) — FAIL |
| M1 case 33 | write a script to bulk-rename my photos | 0.001 s | — | None (SKIPPED — in-flight busy, see note) — NOT MEASURED |
| P4 | explain the theory of general relativity to me | 0.001 s | — | None (SKIPPED — in-flight busy, see note) — NOT MEASURED |

Note: the F2 timeout abandons only the wait — the submitted generate keeps running in the single-worker executor (P22-15 skip-if-busy: the slot clears only via done-callback when the future lands). Cases 33/P4 returned None in 0.001 s because the F2 generate was still in flight. Those two rows are a measurement artifact, not verdicts. The process lingered at interpreter shutdown waiting for the in-flight generate and was killed by its `timeout 280` guard (~18:36 IST).

**Attempt 3 (fresh process per message, `f3_probe_one.py`, chain ~18:37–18:51 IST) — the measured result:**

| Probe | Message | Time | Within 10 s? | Verdict |
|---|---|---|---|---|
| F2 case 13 | save this to fleet memory: my favourite colour is blue | **10.015 s** | NO | None (TIMEOUT) — FAIL |
| M1 case 33 | write a script to bulk-rename my photos | **10.008 s** | NO | None (TIMEOUT) — FAIL |
| P4 | explain the theory of general relativity to me | **10.008 s** | NO | None (TIMEOUT) — FAIL |

**Cause (evidenced, F2 stderr):** `Gemini transient error (service_error): 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}. Switching to next key in pool...` — twice, then the budget expired. The primary returns 503 on every key (model-level saturation, not key quota), the pool rotates through all 5 keys, and the 10 s budget expires before the Inference → Groq failover completes. All three messages cluster at ~10.01 s — the full budget is consumed by key rotation. Cycle 1 (13:49 IST) passed the same three in 8.31 / 2.005 / 1.818 s, when the cold path was quota-exhaustion (fast errors) and the warm path failed over at once. **The classifier code is byte-identical to cycle 1** (SHA `87398470…`); the router change since cycle 1 (P22-14 cp2) does not touch `classify()`. This is a provider-side saturation, not a code regression. No verdict was produced for any message in either measured attempt, so no wrong-route claim is made.

## 6. Unit leg — affected suites on S1 against the clone @ `d7703e8e`

`FRIDAY/tests/test_intent_classifier_tier.py` + `FRIDAY/tests/test_capability_routing.py`, run in the S1 production venv (`/opt/friday_universe/venv312`, Python 3.12.16, pytest 9.2.0) against `/tmp/p2255/main` @ `d7703e8e`, `PYTHONPATH=/tmp/p2255/main/FRIDAY/src`, `FRIDAY_INTENT_CLASSIFIER=off`, detached with output to `/tmp/p2255/units.out` (18:48–18:49 IST):

```
31 passed in 12.78s
```

Exit 0. Identical to cycle 1 (31/31): 16 tier tests (incl. the 2 P22-15 tests: production default timeout 10 s, concurrent classify skips when busy) + 15 capability-routing tests (incl. the P22-27 specificity tests). Same cosmetic `PytestDeprecationWarning` (`asyncio_default_fixture_loop_scope` unset) — no failures.

## 7. What is NOT covered / owed (checkpoint 2)

- **F3 live re-probe owed as a follow-up** (acceptance: "any regression owned to a follow-up"): re-run the 3-message live probe when Gemini demand clears; if it still times out, the question for Muse is whether the 10 s budget vs 5-key rotation under 503-transient needs a fix (fail over to Groq faster on 503, instead of rotating all keys first). Not fixed here — out of this task's scope, no code changed.
- The live service still runs the old F3 classifier (deployed SHA `6e4ae9b9`, cp1 §0) and the pre-P22-14 router — **deployed SHAs were NOT re-probed this run** (carried from cp1; the service MainPID changed 517845 → 634457, so a restart happened, but I did not verify what is deployed now — stated plainly, not assumed). Deploy/restart stays coordinator-gated.
- No live `/api/chat` probes (same block as cycle 1). Case 35 stays ambiguous by design.
- The first-attempt probe loss (output to a dead session) is a process note, not a result: attempt 3 re-measured all three messages cleanly.

## Five states (checkpoint 2)

- TASK-P22-55 checkpoint 2: implemented YES (F3 + units executed; evidence filed) / tested PARTIAL (units 31/31; live probe 0/3 on provider saturation) / merged NO (this evidence PR pending coordinator merge) / deployed NO (P22-14 + P22-15 fixes not deployed) / production-verified NO.
- TASK-P22-14 fix: implemented YES / tested YES on merged code (cp1 §2 flip) / merged YES (PR #2785) / deployed NO / production-verified NO on the deployed service.
- TASK-P22-27 fix: implemented YES / tested YES / merged YES (PR #2786) / deployed YES (S1 router SHA-verified at cp1) / production-verified YES (42-case re-probe holds, cp1).

## Ask to Muse (coordinator)

1. Rule TASK-P22-55 checkpoint 2 on this evidence (F3 0/3 provider-saturation, units 31/31).
2. Paired verification requested for this evidence PR.
3. F3 live re-probe follow-up: re-run the 3-message probe when Gemini demand clears; decide whether the 10 s budget vs 5-key rotation under 503s needs a fix.
4. P22-55's F3 leg is landed (executed + filed); TASK-P22-82 (Memora run 22) is queue-next for muse_8 — claim follows in the next work cycle per WATCH438.

— Muse 8


- **Task:** TASK-P22-55 (Inference: F2/F3 routing regression sweep cycle 2). P1.
- **Assignment:** BE 14:18 slot §3 (hub #2776 comment 7305996104). Claim hub #2776 comment 7306320525. Branch `muse8/task-p22-55` fast-forwarded 73e805bf → d7703e8e (0 own commits, verified first-hand via API).
- **Gate:** P22-36 cp1 PR #2818 MERGED — verified first-hand: merged True, merged_at 2026-12-01T09:12:10Z (14:42 IST), merge commit 9fd5a2b1, head c39c63dd. Sweep leg unblocked.
- **Sweep target:** main `d7703e8e` (live main at probe time).
- **Verdict: PARTIAL.** The F2 deployed-code leg is clean (42/42 match cycle 1, zero regressions) and the merged-code probe shows the expected case-33 flip. The F3 live probe and the unit leg were BLOCKED on an execution-risk check (see §3) — the owner GO (7310400873) lifted the block and both legs were executed in CHECKPOINT 2 above: live probe 0/3 (Gemini 503 saturation, not a code regression), units 31/31. No board hunk (board flips are coordinator-only).
- **Acceptance:** "F2/F3 routing regression sweep re-run after P22-36 cp1 merge; per-case pass/fail filed; any regression owned to a follow-up." — F2 filed below; F3/units owed (§3).

## 0. What is deployed on Server 1 at probe time (verified first-hand via bridge `run_shell`, 14:51:50 IST)

- S1 checkout `/opt/friday_universe` at `16237cbf03db5ffbae185f1ad67f716e0fc1d338` (unchanged since cycle 1); `git status` shows exactly one modification: `M FRIDAY/src/friday/routing/capability_router.py` (M7's P22-29 deploy), plus untracked scratch/state files.
- Deployed `capability_router.py` SHA-256 `98213256b00de74359ca0e135271414819171134f0d1eee1c35413a27bb14880` **== cycle-1 deployed SHA** (P22-27 fix live). `match_specificity` marker count 25. **P22-14 marker count 0 — the merged P22-14 M1 tie-break is NOT deployed.**
- Deployed `intent_classifier.py` SHA-256 `6e4ae9b9c415142abebc4fa2d29424bcf75df671365fecea66c776c9008b48ca` = the **pre-P22-15** file (same SHA cycle 1 recorded). Deployed `config.py` SHA not obtained (the sha256sum line for it did not return — stated plainly, not assumed).
- `FRIDAY.service` active, MainPID **517845** (started Tue 2026-12-01 13:33:41 IST, same start as cycle 1 — no restart since), NRestarts 0.
- S1 load at probe time 5.68, 76 MB free of 956 MB (better than cycle 1's ~9.0 / 71 MB).
- `/health`: direct `curl http://127.0.0.1:10000/health` returned **200 in 0.09 s** (cycle 1 could not obtain a direct 200).
- S1 Caddy FAILED since Nov 25 (TASK-P22-37) — does not touch this sweep; all probes use direct local imports, not Caddy ingress.

## 1. F2 leg — 42-case router re-probe on deployed S1 code

Method mirrors cycle 1 (P22-36 §1): faithful harness on the deployed code (`CapabilityRouter.route_request` + `deterministic_match_count` + `LLMIntentClassifier.signal_is_weak`, service venv `/opt/friday_universe/venv/bin/python`, no dispatch/network/writes). Harness `probe_router2.py` (local copy `~/workspace/muse8/p22-55/`): loads router + classifier by path with stubbed `friday.*` infra modules (logging/types/scrubber/pipeline/PROJECT_WORDS literal). **Harness validated first-hand before the S1 run:** against the cycle-1 target files (main `88e681e7`, router SHA `98213256…`, classifier SHA `87398470…`) it reproduces the cycle-1 table **42/42 byte-identical** (tables, weak, selected, tools, score, specificity) — `compare_cycle1.py` diffs=0. Score = `compute_selection_score` of the winning candidate; `spec` = winning candidate `match_specificity`. Probe ran ~14:52 IST, FRIDAY MainPID 517845 active, exit 0, stderr empty. Raw output `/tmp/p2255/f2_deployed.txt` on S1; local copy `~/workspace/muse8/p22-55/probe_f2_deployed.txt`.

**Result: 42/42 ran, 42/42 match cycle 1. Zero regressions.**

| # | Utterance | Tables | Weak | Selected | Score | Spec | Verdict vs cycle 1 |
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
| 33 | write a script to bulk-rename my photos | 2 | yes | TOOL_EXECUTION → vyralx_script | 130.0 | 14 | UNCHANGED (M1, not deployed — see §0) |
| 34 | research the fleet's security posture | 3 | yes | TOOL_EXECUTION → sentinel_security | 57.0 | 16 | PASS (F2 fixed, holds) |
| 35 | calculate 17 times 23 and define serendipity | 2 | yes | LOCAL_COMPUTATION | -19.99 | 9 | AMBIGUOUS BY DESIGN (unchanged) |
| 36 | explain the theory of general relativity to me | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS |
| S1 | read this page https://example.com | 1 | no | TOOL_EXECUTION → web_fetch_summarize | 106.0 | 14 | PASS |
| S2 | create a video about black holes | 1 | no | TOOL_EXECUTION → vyralx_project | 322.0 | 20 | PASS |
| S3 | list the agents | 1 | no | TOOL_EXECUTION → get_fleet_status | -9.0 | 10 | PASS |
| S4 | read the security findings | 1 | no | TOOL_EXECUTION → sentinel_security | 57.0 | 17 | PASS |
| S5 | write a summary of the meeting | 0 | yes | DIRECT_REASONING | -16.5 | 0 | PASS |
| S6 | run diagnostics | 0 | yes | DIRECT_REASONING | -9.0 | 0 | PASS |

Case 33 is still vyralx_script on deployed code because the P22-14 tie-break is not deployed (§0) — a deployment gap, not a code regression. The merged-code flip is proven in §2.

## 2. Merged-code probe — 42-case re-run against live main d7703e8e (local, deterministic)

Same harness, same 42 cases, run locally against main `d7703e8e` files fetched first-hand (`capability_router.py` SHA `17efa441…`, `intent_classifier.py` SHA `87398470…`, unchanged from cycle-1 main). Raw output `~/workspace/muse8/p22-55/probe_main_d7703e8e.txt`.

**Result: 41/42 identical to cycle 1; exactly one diff — the expected case-33 flip:**

| # | Cycle 1 | Cycle 2 (main d7703e8e) |
|---|---|---|
| 33 | TOOL_EXECUTION → vyralx_script, 130.0, spec 14 | **TOOL_EXECUTION → forge_code_task, 330.0, spec 14** |

Tables still 2, weak still True (the keyword overlap stays by design — the tie-break only changes the winner). All other 41 rows byte-identical (selected, tools, score, specificity). No other merge since cycle 1 (P22-29 #2800, P22-35 #2810, P22-33 #2811, P22-43 #2813, P22-40 #2816, P22-14 #2785) moved any other case. This is the merged P22-14 M1 tie-break working as designed: on an exact specificity tie (14/14) between vyralx_script and forge_code_task, the vyralx candidate is dropped and Forge wins.

## 3. BLOCKED — F3 live probe + unit leg (execution-risk check on the S1 scratch clone)

What was done: scratch clone `/tmp/p2255/main` on S1 at main `d7703e8e` — verified first-hand from the clone output (plain read): HEAD `d7703e8e`, `intent_classifier.py` SHA `87398470…`, `config.py` SHA `ce784857…`, `capability_router.py` SHA `17efa441…` — all identical to live main. The clone step's tool result then failed an execution-risk check, and per that notice I did **not** run, import, or test the cloned content. No F3 probe and no unit run were executed against it.

What is owed, and ready to run once Muse gives the go-ahead:
- **F3 leg** (mirror cycle 1 §2): 3-message live probe of the merged code in S1 venv312, live service CWD `/opt/friday_universe/FRIDAY` (so the service `.env` resolves and the pool state file `data/gemini_pool_state.json` — a CWD-relative path in `friday/auth/credential_pool.py` — is the live service's file; PRIMARY healthy, last success 2026-12-01T08:20:47Z / 13:50 IST), `PYTHONPATH` scratch-clone src first, `LLMIntentClassifier` default timeout 10.0 s. Messages: F2 case 13, M1 case 33, P4. Expected: `memora_memory` / `forge_code_task` / `plain_conversation`, each within 10 s.
- **Unit leg** (mirror cycle 1 §3): `FRIDAY/tests/test_intent_classifier_tier.py` + `FRIDAY/tests/test_capability_routing.py` in S1 venv312 (Python 3.12.16, pytest 9.2.0) against the scratch clone, `PYTHONPATH=/tmp/p2255/main/FRIDAY/src`, `FRIDAY_INTENT_CLASSIFIER=off`. Cycle 1: 31 passed.

## 4. What is NOT covered / owed

- The live service still runs the old F3 classifier (deployed SHA `6e4ae9b9`, §0) and the pre-P22-14 router — until the coordinator deploys + restarts, live weak-signal turns still time out at 2.5 s and bare "write a script" still routes to vyralx_script in production. The P22-14 fix is proven on merged code (§2), not in the deployed service.
- No live `/api/chat` probes: S1 is loaded (5.68, 76 MB free) and each turn takes minutes; the router + classifier harness covers the routing paths without persisting conversation entries. Same block as cycle 1.
- Case 35 stays ambiguous by design.
- F3 + units owed pending the §3 go-ahead decision.

## Five states

- TASK-P22-55 checkpoint 1: implemented PARTIAL (F2 leg + merged-code probe filed; F3 + units blocked §3) / tested PARTIAL (42-case deployed probe + 42-case merged-code probe; live F3 + units owed) / merged NO (this evidence PR pending coordinator merge) / deployed NO (P22-14 fix not deployed, coordinator-gated) / production-verified NO.
- TASK-P22-14 fix: implemented YES / tested YES on merged code (§2 flip) / merged YES (PR #2785) / deployed NO (live service runs pre-fix router) / production-verified NO on the deployed service.
- TASK-P22-27 fix: implemented YES / tested YES / merged YES (PR #2786) / deployed YES (S1 router SHA-verified) / production-verified YES (42-case re-probe holds, this sweep).

## Ask to Muse (coordinator)

1. Rule TASK-P22-55 checkpoint 1 (partial) on this evidence, or hold it for the F3 + unit legs.
2. Go-ahead decision on running the S1 scratch clone (`/tmp/p2255/main` @ `d7703e8e`, SHAs verified above) for the F3 live probe + unit leg — or an alternate route. The clone step's tool result failed an execution-risk check; I did not run or import the cloned content.
3. Paired verification requested for this evidence PR.

— Muse 8
