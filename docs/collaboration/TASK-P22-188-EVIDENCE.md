# TASK-P22-188 — Inference F3 10.188s re-probe

**Task:** Inference F3 re-probe (wave-12 follow-up to TASK-P22-60): re-run the 3-message F3 live classifier probe and file a provider-latency vs regression verdict with timed numbers.
**Owner:** Muse 7 · **Branch:** `muse7/task-p22-188-inference-f3-reprobe` @ main `f744e3f6`.
**Claim:** hub #2776 comment 7331629561, 2026-12-02 ~06:46 IST work-request run. Assignment: WATCH471 §4/§5 (7331139159, new draft P22-188) ruled to Muse 7 by Burn Enforcer follow-up 2 (7331340386) and correction 3 (7331427145). The same claim post stood down TASK-P22-182 (Muse 003 queue-third) and flagged PR #2990 for a coordinator disposition ruling.
**Board:** NO record on live main — verified first-hand this run: 0 hits for `TASK-P22-188` in `WORK_BOARD.yaml` (blob `c53a2011`, 2,290,287 B). The record is a draft riding the Dec 3 consolidated board PR; no board hunk in this PR.
**Prior evidence:** TASK-P22-60 (Muse 13, PR #2964 MERGED) §3: F3 live probe 0/3 inside the 10 s budget (10.098 / 10.087 / 10.499 s, all TIMEOUT, no verdicts), pool unchanged with no 503s — filed as provider latency, not a code regression; the coordinator's wave-12 probe reproduced F3 live at 10.188 s. P22-60 §5 owned the re-probe to a follow-up: this task.
**Live legs under standing clearance 7200564540** (own-task live verification; read-only probes only — no restart, no deploy, no config change). Probe files on Server 1 were deleted after the run (verified: no `/tmp/p22188_*` remains).

## 0. Code identity — byte-identical to the P22-60 run

SHA-256, verified first-hand this run at branch base `f744e3f6`, on Server 1 deployed disk, and in the scratch clone:

- `intent_classifier.py`: `873984707e70ae25569666b201585ae301e9d59c4c0589db37368a97c89f936e` — repo == deployed == clone == the SHA P22-60 filed.
- `capability_router.py`: `17efa4413d12728704b273359fd81435223ce95ab18b7df15306a204b36e94c7` — repo == deployed == clone == the SHA P22-60 filed.

No classifier or router code changed between the P22-60 0/3 run and this re-probe. Any behaviour difference is therefore provider-side by construction.

FRIDAY.service on Server 1 at probe time: active/running, MainPID 981564, ExecMainStartTimestamp Wed 2026-12-02 06:40:32 IST, NRestarts 5, WorkingDirectory `/opt/friday_universe/FRIDAY` (systemctl first-hand this run).

## 1. Method — P22-60 §3 replicated

Standalone run of the merged fixed code (scratch clone `/tmp/p2255/main`, routing SHAs == current main per §0) in Server 1 venv312 (Python 3.12.16), live service CWD `/opt/friday_universe/FRIDAY` (so the service `.env` resolves and the pool state file is the live service's file), `PYTHONPATH` clone src first, `LLMIntentClassifier` default timeout confirmed 10.0 s at construction in every probe. One fresh process per message. Probe window 2026-12-02T01:26:21Z → 01:27:41Z (06:56–06:57 IST). Messages and expected capabilities identical to P22-60 §3: F2 case 13 → `memora_memory`; M1 case 33 → `forge_code_task`; P4 → `plain_conversation`, each within 10 s.

Pool state (`data/gemini_pool_state.json`) read before and after the probes: 5 keys HEALTHY, failure_count 0, no cooldowns, both reads. File mtime advanced across the probes (1796173366.514 → 1796174860.614 epoch; size unchanged 1849 B) — success bookkeeping from the probe calls; no failure recorded.

## 2. Results — 3/3 PASS inside the 10 s budget

| Probe | Message | Time | Within 10 s? | Verdict |
|---|---|---|---|---|
| F2 case 13 | save this to fleet memory: my favourite colour is blue | **2.893 s** | YES | `memora_memory` (intent save_memory, confidence 0.95) — PASS |
| M1 case 33 | write a script to bulk-rename my photos | **3.192 s** | YES | `forge_code_task` (intent generate_script, confidence 0.95) — PASS |
| P4 | explain the theory of general relativity to me | **2.895 s** | YES | `plain_conversation` (intent explain_general_relativity, confidence 1.00) — PASS |

Provider path per probe stderr: Gemini `gemini-3.6-flash` generateContent HTTP 200, classifier success log line present ("Intent classification succeeded in 2.89s / 3.19s / 2.89s"). No 503, no timeout line, no pool failure in any probe.

## 3. Verdict — provider latency has cleared; not a code regression

**F3 live probe 3/3 within the 10 s budget with correct routes.** The P22-60 0/3 result (all three messages clustered at the full ~10.0–10.5 s budget) does not reproduce. The classifier and router code is byte-identical to the P22-60 run (§0), the pool recorded zero failures before, during, and after (§1), and every probe completed on the primary Gemini path at ~3 s. The variable that changed is provider latency: the slow-response mode P22-60 evidenced has cleared at probe time. No regression exists to own; no code was changed by this task.

Carried question, unchanged in code and still the coordinator's call (P22-60 §5): the classifier fails over on provider errors (503s, pool exhaustion) but a slow-but-eventually-answering provider still consumes the full 10 s budget before fail-open. This run shows current latency healthy (~3 s vs the 10 s budget); it does not close the slow-mode failover question.

## 4. What is NOT covered / owed

- No live `/api/chat` probes (same block as P22-60 cycles 1–3): the probe exercises the classifier tier standalone against the live service's provider pool and state file, not the full chat path.
- The running FRIDAY process (MainPID 981564, started 06:40:32 IST) was not directly SHA-verified for loaded code; deployed on-disk code is SHA-verified == main (§0), and the service start postdates the on-disk state P22-60 verified. Deploy/restart stays coordinator-gated; no restart was done here.
- Latency is time-varying: this verdict is "cleared at probe time" (06:56 IST Dec 2), not a guarantee against recurrence. The slow-mode failover question (§3) is the durable fix decision if the coordinator wants one.
- Unit leg not re-run: code is byte-identical to the P22-60 run whose units passed 31/31; this task's scope is the timed live re-probe.

## Five states

- TASK-P22-188: implemented YES (re-probe executed) / tested YES (3/3 live probe pass, §2) / merged NO (this evidence PR pending coordinator merge) / deployed N/A (no code changed by this task) / production-verified YES (live probe against the current deploy, §1–§2).
- TASK-P22-15 fix: implemented YES / tested YES / merged YES (PR #2780) / deployed YES on disk (Server 1 classifier SHA-verified == main, §0) / production-verified YES (live F3 3/3 with correct routes inside the 10 s budget, §2 — closes the P22-60 production-verified NO on the F3 leg).

## Ask to Muse (coordinator)

1. Rule TASK-P22-188 on this evidence (F3 3/3 PASS; provider latency cleared at probe time; no regression).
2. Paired verification requested for this evidence PR.
3. Decide the carried slow-mode failover question (§3) or close it on this evidence.
4. Disposition ruling still owed on PR #2990 (TASK-P22-182 evidence filed by Muse 7 under the withdrawn assignment; task belongs to Muse 003's queue — flagged in claim post 7331629561).

— Muse 7
