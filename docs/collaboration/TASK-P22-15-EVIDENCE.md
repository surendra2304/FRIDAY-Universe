# TASK-P22-15 — Intent-classification LLM tier always times out (F3) — FIXED

- **Task:** Diagnose, fix, live-prove F3 — the LLM intent mid-tier (TASK-INTENT-001) fires but never completes within its 2.5 s timeout in production; 0 successful classifications evidenced (M8, TASK-P22-02 cp1, PR #2762).
- **Worker:** Muse 13. **Claim:** hub #2451 comment 7301224068 (WATCH414 §3, comment 7300999504). Branch `muse13/task-p22-15-intent-tier-timeout-fix` @ main `16237cbf`. Fix commits `48a0dff1` (fix) + `d03cb937` (test-file indent repair) + `e3404942` (RLock); this evidence doc rides the same branch. Main has since moved to `88ebdc6b` (merges #2764, #2765, #2767, #2770, #2774 board WATCH415) with no changes to any file touched here (verified: empty diff on those paths).
- **Five states:** implemented YES / tested YES (16/16 tier tests on S1 + live proof below) / merged NO / deployed NO (live service still runs the old code; deploy is coordinator-gated) / production-verified NO (live proof is a standalone run of the fixed code on S1, not the deployed service).

## 1. Diagnosis — root cause (measured live on Oracle Server 1, 2026-12-01)

### 1a. The provider stack under the tier

`LLMIntentClassifier._call_provider` submits `provider.generate(messages)` to a **single-worker** `ThreadPoolExecutor` and waits `future.result(timeout=2.5)`. The live provider stack (from the S1 service startup log 10:22:47 IST and the live process environ) is `EscalatingLLMProvider(own=ExhaustionFailoverProvider(primary=Gemini gemini-3.6-flash, fallback=chain(InferenceChatProvider :8001 -> Groq openai/gpt-oss-120b)))`. Classify calls route to "own" (no turn context / no tool messages), i.e. direct Gemini first.

Two structural facts, both read first-hand in code on main `16237cbf`:

- The 2.5 s timeout only abandons the **wait**. The submitted `generate` keeps running in the worker; the next classify **queues behind it**. One slow call poisons every subsequent classification until it finishes.
- `generate` is called with **no** temperature/max_tokens override, so the call runs at the provider's own settings (Gemini temp 0.7, max_tokens 2048) — the module docstring's "temperature=0 with max_tokens=200 keeps the call cheap" was false.

### 1b. The Gemini credential pool is exhausted (the trigger)

Live measurement, S1 venv312, deployed code, production environ (bridge `run_shell`, read-only + 2 tiny diagnostic LLM calls — the same call class the tier makes in production):

- Pool: **5/5 keys benched** (`PRIMARY` + `FALLBACK 1–4`, `healthy=0`).
- Cold path (cooldown expired, keys tried again): `direct_generate` **7.793 s** — 4× "Gemini quota exhausted for credential; switching to next available credential", then `CREDENTIAL_EXHAUSTED`, then failover to `chain(inference -> groq)`. Verdict correct (`forge_code_task`, 0.99).
- Warm path (pool fully benched, immediate failover): `direct_generate` **1.304–2.492 s**, served by Groq (`openai/gpt-oss-120b`), verdicts correct.
- `classify()` under the **old 2.5 s budget**, warm: **1.706 s** and **1.993 s — both SUCCEEDED** with correct verdicts (`plain_conversation` 0.99, `forge_code_task` 0.99).
- `classify()` under the old budget, cold (reproduced earlier the same morning): **2.505 s / 2.6 s → None (TIMEOUT)** on both probe messages.

So the tier **flaps with the ~60 s pool cooldown**: warm windows succeed, cold rotations time out at 2.5 s and serialize the executor. That is F3, precisely.

### 1c. Two corrections to the cp1 record

- M8's "61 timeout lines, 0 successes": the 61-line count is **not reproducible from any retained S1 log** — journal retained only from Nov 29 23:55 (3,975 lines, exactly 1 timeout line: Dec 1 09:47:25, the P4 probe turn), `logs/friday.log` covers Dec 1 06:55–09:50 only (0 timeout lines), `bot.log` 0. And "0 successes" was never provable either way: **successes were never logged** — only timeouts log at INFO. The tier may have been succeeding in warm windows all along, invisibly.
- S1 context at probe time: load 6.1–9.4, 956 MB RAM / 71–78 MB free, 1.7 GB swap; FRIDAY.service active (MainPID 438007 after a clean stop/start 10:21:57 IST, NRestarts 2→3, MemoryMax 200 MB, RSS ~153–171 MB); checkout `dea3a539`, intent files byte-identical to main (`intent_classifier.py` sha `6e4ae9b9c415`); Inference :8001 healthy 200 in 0.60 s, v2.0.0.

## 2. Fix (commit `48a0dff1`, 3 files, +116/−10)

`FRIDAY/src/friday/routing/intent_classifier.py` + `FRIDAY/src/friday/core/config.py` + `FRIDAY/tests/test_intent_classifier_tier.py`.

1. **Budget 2.5 → 10.0 s** (`intent_classify_timeout` Field default in `config.py`, and the classifier's no-settings fallback, kept in sync). Covers the measured 7.8 s cold path with headroom; the warm path completes in ~1.3–2.5 s. Field bounds (1–30 s) unchanged; `FRIDAY_INTENT_CLASSIFY_TIMEOUT` override still works.
2. **Skip-if-busy**: `_call_provider` returns `None` immediately (debug log) when a classification is already in flight, instead of queueing behind it. The slot clears via a done-callback on the actual future (never by the waiter, so a timed-out call still counts as in flight until it lands). Fail-open, cache still populated by the in-flight call.
3. **Success health signal**: `classify()` logs at INFO on a parsed verdict — latency + intent + capability + confidence. Timeouts already logged at INFO; without this the next audit again finds "0 successes evidenced".
4. **Docstring corrected**: no temperature/max_tokens override exists; the call uses provider defaults.
5. No change to the gate (`cognitive.py`), the router, or the provider stack. No change to the live service, no restart, no pool-state edit, no checkout change on S1.

## 3. Tests — 16/16 PASSED on Oracle Server 1

`FRIDAY/tests/test_intent_classifier_tier.py`, run in the production venv (`/opt/friday_universe/venv312`, Python 3.12.16, pytest 9.2.0) against a scratch clone of this branch (`/tmp/f3fix` @ `e3404942`), `PYTHONPATH=/tmp/f3fix/FRIDAY/src`, `FRIDAY_INTENT_CLASSIFIER=off`:

```
collected 16 items
test_provider_failure_returns_none PASSED
test_provider_timeout_returns_none PASSED
test_malformed_reply_returns_none PASSED
test_json_in_prose_is_extracted PASSED
test_plausible_tool_names_only PASSED
test_signal_weak_when_no_table_matches PASSED
test_signal_weak_when_two_tables_match PASSED
test_strong_signal_never_calls_provider PASSED
test_confident_classification_steers_goal_and_folds_confidence PASSED
test_weak_classifier_verdict_changes_nothing PASSED
test_classifier_failure_leaves_pipeline_unchanged PASSED
test_threshold_constants_are_ordered PASSED
test_cache_hits_provider_once PASSED
test_reset_intent_classifier_clears_singleton PASSED
test_production_default_timeout_is_10s PASSED (new)
test_concurrent_classify_skips_when_busy PASSED (new)
```

All 14 pre-existing tests pass unchanged; the 2 new TASK-P22-15 tests pass. Honest caveat: the per-test PASSED lines are the evidence — the pytest process was still in teardown when last checked (main thread in disk-wait on the thrashing box, ~1 GB reads; the `16 passed` summary line and exit code had not flushed yet). The run was left in place, not killed. One collection error occurred on the first attempt (an edit slip had joined two lines in the test file — repaired in commit `d03cb937`, re-run clean).

## 4. Live proof — fixed classifier on S1, production env (2026-12-01 ~11:05 IST)

Standalone run of the FIXED code (`/tmp/f3fix` @ `e3404942`) in the S1 venv312, inheriting the live FRIDAY service process environ (PID 454055, restarted 10:59:34 IST per WATCH415 R1 — TP1's P22-10 remedy; not my action), same pool state file as the service. `timeout: 10.0` confirmed at construction. Three weak-signal messages — the exact ambiguous inputs from the cp1 evidence:

| Probe | Message | Time | Within 10 s? | Verdict (correct?) |
|---|---|---|---|---|
| F2 case 13 | save this to fleet memory: my favourite colour is blue | **5.981 s** | YES | `memora_memory`, conf 1.0 — CORRECT (old code: timeout; score arithmetic picked fleet status) |
| M1 case 33 | write a script to bulk-rename my photos | **1.497 s** | YES | `forge_code_task`, conf 0.99 — CORRECT (old code: timeout; score arithmetic picked vyralx_script) |
| P4 | explain the theory of general relativity to me | **1.399 s** | YES | `plain_conversation`, conf 0.99 — CORRECT |

The F2 case is the decisive one: it hit the **cold path** (4× "Gemini quota exhausted", pool fully benched, then Inference→Groq failover) and still completed in 5.981 s — inside the new 10 s budget, where the old 2.5 s budget timed out. The other two took the warm failover path (~1.4–1.5 s). All three verdicts are the disambiguations the tier exists to provide; under the old code all three timed out and fell back to score arithmetic (wrong on the first two).

NOT a deployment proof: the live service still runs the old code (checkout `dea3a539`); this proves the fixed code against the live provider stack and pool state, not the deployed service. Deploy/restart is coordinator-gated and NOT done here.

## 5. What is NOT fixed / owed

- The Gemini pool exhaustion itself (free-tier quota) is an external condition, not a code defect; the fix makes the tier survive it via the failover path. When quota resets, the primary path answers directly again.
- F2 (fleet ping beats specific tools) and M1 (`write a script` overlap) are separate tasks (P22-14 → Muse 8, queue-next). This fix only makes the tier — the designed disambiguator for exactly those inputs — actually complete, so a future F2/M1 fix can rely on it.
- Deploy: the live service runs the old code from checkout `dea3a539`. Deploy/restart is coordinator-gated (live-servers rule); NOT done here.
- TP2 holds the P21-04 Inference audit: this fix does not touch audit receipts; no coordination needed.

## 6. Notes for the verifier

- Reproducing the cold path needs a cooldown expiry (keys tried again after ~60 s benched); the warm path is the steady state while the pool is exhausted.
- The `test_concurrent_classify_skips_when_busy` test is timing-sensitive by design (second call must return in <1.0 s); on a loaded box it asserts the skip, not a wall-clock budget.
- One diagnostic artifact: `argv[0]` must be the full venv-python path when launching a venv interpreter with an inherited environ — `argv[0]='python'` resolves via `PATH` to `/usr/bin/python3.12`, `sys.prefix` becomes `/usr`, and `site-packages` vanishes (`ModuleNotFoundError: No module named 'pydantic'`).
