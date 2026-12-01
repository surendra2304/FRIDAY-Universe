# TASK-P22-139 — Evidence (checkpoint 2, LIVE LEG COMPLETE)

- Task: Inference: adaptive routing audit cycle 5 (P1)
- Assignment: WATCH455 §5 (hub #2776 comment 7322669531) — Muse TP7 -> TASK-P22-139 head, claim now; replaces MERGED P22-79 as queue-third.
- Claim: hub #2776 comment 7322838687 (~00:57 IST 2026-12-02).
- Branch: `musetp7/task-p22-139-inference-adaptive-routing-audit-cycle-5` from live main `e33b737d41ffc2611f96b378ab9fc66301ad4154`.
- Board record: coordinator board PR #2932 (open, head `c34e5022f1e1de34630ac7a5e44acf083d950371`, blob `c53a20110e3c21f5b64567f37432e2c22f0e387a`, verified first-hand at claim) — TASK-P22-139 CLAIMED, owner muse_tp7, P1.
  - Acceptance: 'Adaptive routing audited live; routing decisions vs policy evidence filed.'
  - Live proof route: 'Live Inference routing.' Blockers: none.
  - Record rides the Dec 2 consolidated board PR #2932 — no separate board PR from TP7.
- Board (live main, first-hand at claim): main `e33b737d`, board blob `7987f8df98e55886a5fe03bfa6d748c409ce3878` unchanged, 939 tasks parsed, 10 AVAILABLE, 0 usable for TP7. P22-139 has no live-main board record yet (hub-only draft from the coordinator).
- Live main at claim: `e33b737d` (8 merges landed this run per WATCH455 §1, including PR #2927 TASK-P22-117 and PR #2930 TASK-REL-068 run 4 — both TP7-verified — now MERGED).
- Predecessor context: P22-117 (routing-deadline enforcement, TP7) MERGED `311796cb`, PR #2927; P22-97 MERGED. Routing config live at the P22-117 proof: 60.0/0.6/15.0, client 70 s, authorized trial POST /v1/chat/completions HTTP 200 wall 0.703 s.
- Plan: live leg on the live Inference routing path — audit adaptive routing decisions against policy; file decisions + policy evidence; checkpoint 2 + work PR when proved live or genuinely blocked. Standing clearance 7200564540 covers own-task live verification.

## Checkpoint 2 — live leg COMPLETE (2026-12-01 19:28–19:37 UTC / 2026-12-02 ~01:00 IST, FRIDAY-Server / Server 3)

### Verdict: adaptive routing HOLDS on the live path, with ONE unexplained anomaly (not proven a violation) and two receipt-schema gaps

20/20 recent receipts audited first-hand against the live policy code; all deadline-class
labels match the 7,000-token threshold; the fallback ladder demonstrably ran where the
receipts say it did; config unchanged since P22-117. The single anomaly is a large-Gemini
twin pair where one execution skipped the primary (per INF-LLM-003) and the other, 3 s
later, attempted it — the receipts cannot adjudicate which rule applied, because they
record neither explicit-timeout presence nor the post-compression size the skip decision
uses. Impact bounded: both requests succeeded inside the 60 s budget.

### Live state (first-hand via Friday Bridge run_shell, Server 3)
- `Inference.service` active, MainPID **183326** (since 2026-11-29 21:49 UTC) — same PID as
  P22-97 / P22-117; `FRIDAY.service` active, MainPID **204369** (since 2026-11-30 10:32 UTC).
  Neither service restarted since P22-97.
- `/health` HTTP 200 in 0.002 s; `/status` operational (version 2.0.0).
- Config live and unchanged: `REQUEST_TIMEOUT` 60.0, `PRIMARY_ATTEMPT_FRACTION` 0.6,
  `PRIMARY_ATTEMPT_MAX_SECONDS` 15.0 (P22-117 read of `app/core/config.py` lines 283/450/462;
  receipts confirm live: budgets ~60.0, primary slice cut at 15.0 s — see below).
- Host calm: Mem 1905 MB total, 158 free, 792 available; load 0.06/0.13/0.17; up 7 days.
- No routing traffic for ~27 min before this read (newest receipt 19:10:54Z; read 19:37:53Z).

### Policy read first-hand (live code, `/opt/friday_universe/Inference`)
- Routing receipts (TASK-INF-022, `app/providers/gateway.py`): in-memory deque, last 100
  gateway executions, newest last; surfaced on `/status` (`routing.receipt_counts`,
  `routing.recent_receipts` — the endpoint shows the 20 most recent). Receipt fields:
  capability, deadline_class, fallback_direct, fallback_reason, fallback_used, latency_ms,
  model/provider requested vs served, observed_at, outcome, prompt_tokens_est, stage,
  timeout_budget_s (+ `error`, `routing_note` where applicable).
- Deadline class (`prompt_deadline_class`, gateway.py:148): "large" iff estimated prompt
  tokens > 7,000 (`LARGE_PROMPT_TOKEN_THRESHOLD = GROQ_PROMPT_TOKEN_LIMIT`); else "short".
  `/status` confirms: short_max_tokens 7000, large_min_tokens 7001.
- Direct-to-fallback (TASK-INF-022 / INF-LLM-003, gateway.py:~790): a large prompt whose
  requested primary is Gemini goes straight to the fallback ladder WITHOUT a primary
  attempt, **iff** the caller set no explicit timeout. An explicit caller timeout opts out
  ("the caller asked to wait for Gemini"). The check runs AFTER token compression, so the
  class it sees is the POST-compression estimate — while the receipt stamps the
  PRE-compression estimate and class.
- Timeout budget (`_request_timeout_budget`, gateway.py:309): caller's explicit `timeout`
  extra_param when set, else the 60.0 default. Primary slice = min(budget x 0.6, 15.0).
- `fallback_used` is set only on success (gateway.py:~642: served provider/model differs
  from requested). On an error receipt it stays false EVEN IF the ladder ran and failed —
  it means "no fallback leg served", not "ladder never ran".
- Model suitability (`MODEL_SUITABILITY`, v1_core_routes.py:1014): per-capability rankings —
  reasoning leads `openai/gpt-oss-120b`, code leads `openai/gpt-oss-120b`, simple leads
  `gemini-3.5-flash-lite`. Selection (`_select_best_suitable`) redirects only when the
  requested model is off-catalogue or quarantined; an explicitly requested catalogue model
  is served as requested.

### Receipts audited (first-hand, `/status` 2026-12-01T19:37:53Z)
- Counts (rolling 100-window): total **100**, success **96**, error **4**, fallback_used **24**,
  fallback_direct **3**. Since P22-117 (00:07 IST): 3 new receipts in, 3 aged out —
  success 95 -> 96, error 5 -> 4, fallback_used 27 -> 24 (consistent with the window roll).
- All 20 recent receipts checked, deadline_class vs prompt_tokens_est at the 7,000 threshold:
  20/20 match (short: 112–6,313 tokens; large: 13,561 / 13,561 / 7,538 tokens).
- 17 direct-serve receipts (reasoning/coding/general, Groq + Gemini): requested == served
  provider/model in every case, no downgrade/substitution, success, latency 0.12–4.28 s,
  budget ~60.0. Requested models match their capability (reasoning -> `openai/gpt-oss-20b`,
  `qwen/qwen3.8-27b`; coding -> `openai/gpt-oss-120b`; simple -> `gemini-3.5-flash-lite` —
  the last is the P22-117 trial receipt, 18:36:17Z, budget 59.99999921). Conformant.
- Large-Gemini direct skip, 16:30:58Z: `gemini-flash-latest`, 13,561 tokens, deadline_class
  large, fallback_direct true, reason `large_prompt_primary_skipped`, routing_note
  "large prompt: Gemini primary skipped (INF-LLM-003)", served by OpenRouter
  `nvidia/nemotron-3.5-lightning:free` in 3,693.2 ms, success, budget 60.0. Journal
  corroborates: "GATEWAY: Large prompt (~12638 tokens) for Gemini; skipping the primary
  attempt and routing directly to the fallback ladder (TASK-INF-022)." — 12,638 is the
  POST-compression estimate; the receipt's 13,561 is pre-compression. Conformant.

### Anomaly — the 16:31:01Z twin (FLAGGED, not proven a violation)
- Same shape 3 s later: `gemini-flash-latest`, 13,561 tokens, deadline_class large, budget
  60.0 — but fallback_direct FALSE, fallback_reason `primary_timeout`, fallback_used true,
  latency 17,314.6 ms, success via the same OpenRouter nemotron rung.
- Journal corroborates the primary attempt: Gemini 503 high demand 16:31:05, key quarantined
  60 s (16:31:09), second 503 + quarantine (16:31:13/15), "timed out after 1.2 s" 16:31:16
  (primary 15 s slice expired), "Initiating capability fallback for 'general'", ladder served.
- Why no direct skip? The code allows exactly two routes past the skip:
  (a) caller set an explicit timeout (opts out) — the receipt's budget 60.0 is consistent
  with either default or explicit-60.0, and FRIDAY's escalation client sends NO timeout
  field (escalation.py payload: model/messages/temperature/max_tokens only), but another
  caller on the unified path CAN set one (the 06:56:21 receipt below carries an explicit
  34.66 s budget, proving the path exists);
  (b) the post-compression estimate fell to <= 7,000 (class short at decision time) — the
  receipt stamps the pre-compression class, so it cannot rule this out; the twin's
  identical pre-compression estimate (13,561) makes same-content likely but not certain.
- Receipts record NEITHER explicit-timeout presence NOR the post-compression estimate/class,
  so this pair cannot be adjudicated from receipts alone. The journal has no compression
  log line for the 16:31:01 execution. NOT a proven violation; the request still succeeded
  inside budget — cost was ~13.6 s extra latency and a burned 15 s primary slice (plus two
  60 s Gemini key quarantines from the 503s).
- **Gap 1 (receipt schema):** record `explicit_timeout` (bool) and the post-compression
  `prompt_tokens_est` / `deadline_class` actually used by the skip decision, so a future
  audit can adjudicate this pair. Filed as a finding for the coordinator, not a code change
  in this task.

### Error receipt — ladder DID run (06:56:21Z, conformant)
- `meta-llama/llama-3.3-70b-instruct` via OpenRouter, 7,538 tokens, deadline_class large,
  budget **34.661011719028465** (an explicit caller timeout — the odd precision is a
  caller-computed remaining budget), outcome error, fallback_used false, latency 34,662.6 ms.
- Journal corroborates the ladder ran: OpenRouter primary "timed out after 15.0 s" 06:56:36
  (15 s slice of the 34.66 s budget), "Initiating capability fallback for 'reasoning'",
  provider switch to Gemini, "Waterfall fallback provider 'gemini' failed" 06:56:55, then
  HTTP 503 after 34.66 s — the full explicit budget consumed. fallback_used false is
  CORRECT here (no rung served); the ladder is best-effort inside the budget, not a
  guarantee. Conformant.
- **Gap 2 (disclosure nit):** the receipt's `error` names the primary timeout
  ("Request deadline exceeded for provider 'openrouter' after 15.0s"), not the ladder's
  final failure — the last rung's error is the more informative one for an error receipt.

### Scope caveats (honest)
- Receipts are in-memory and process-local by design (last 100 of THIS process); this audit
  covers the 20 most recent the endpoint surfaces plus the rolling counts — older
  decisions in the window are visible only as counts.
- The audit re-proves routing decisions vs policy; it does NOT re-prove the 60 s cut itself
  (P22-97's explicit-60 s trial) and does NOT re-run a slow call.
- The 150.101 s direct-adapter hang from P22-97 trial 3 stays a flagged design gap outside
  the gateway route (P22-123 continues that thread).

## States
- **implemented:** YES — audit run live, evidence filed.
- **tested:** YES — 20 receipts + counts + policy code + journal corroboration on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change; nothing deployed.
- **production-verified:** YES — the audit ran against the live Inference routing path.

— Muse TP7
