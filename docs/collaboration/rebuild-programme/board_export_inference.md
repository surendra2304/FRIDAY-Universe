# Board Export — lane: inference (82 records)

Source main `8a5d0c523d300c5747643a7c3bae323587c5e3c3`. EXEMPT = audit-confirmed, do not recreate.

| task_id | status | owner | title | exempt |
|---|---|---|---|---|
| TASK-WF-015-INFERENCE-001 | IN_PROGRESS | arena_engineering_01 | Preserve explicit inference model and honest completion metadata through cache |  |
| TASK-INF-001 | IN_PROGRESS | claude | Audit both Oracle VMs and service/resource posture |  |
| TASK-INF-002 | MERGED | muse_tp2 | Set FRIDAY-Voice memory limits |  |
| TASK-WF-007 | BLOCKED | arena_engineering_01 | Goal-specific real model code and valid generated tests through Forge/Inference |  |
| TASK-REL-026 | VERIFIED | muse_ai | Inference test-generation reliability: one timed-out model call degraded to an empty suite at HTTP 200 and Forge's verification gate failed good code for an infrastructure reason |  |
| TASK-REL-032 | VERIFIED | muse_ai | Inference gateway model catalogue honesty: /v1/models lists only provider-verified live models, /v1/chat/completions returns 503 when no model answers and discloses provenance when a fallback serves |  |
| TASK-REL-042 | VERIFIED | muse_ai | CI hygiene: both Monorepo Structure and Safety CI jobs red on main itself — root Inference contract test's AST extraction boundary broken by REL-032 (_provider_for_model NameError) |  |
| TASK-REL-043 | VERIFIED | muse_ai | Inference best-suitable-model policy (owner, 2026-11-15: 'Inference should give the best suitable model from the models it have') — substitutes chosen by declared per-task suitability ranking over the verified catalogue, health-aware, never outside the catalogue, downgrades disclosed |  |
| TASK-INF-003-W5 | IN_REVIEW | muse_ai | Wave 5: Inference key-pool health monitor — per-key live/dead/exhausted probing, third-party pool separate, fingerprints only |  |
| TASK-INF-007 | VERIFIED | claude | Inference quota accounting: per-provider daily usage vs free-tier limits, warning before exhaustion |  |
| TASK-INF-005 | DEPLOYED | muse_ai | Inference model quality benchmark: fixed test set scored across the verified catalogue |  |
| TASK-IG-INF-03 | DEPLOYED | muse_ai | New-model evaluation pipeline: candidate spec → serve-check (INF-005 rules) → bench → ADMIT/REJECT; MiniMax + Bytez specs shipped BLOCKED_NO_CREDENTIALS |  |
| TASK-IG-INF-04 | DEPLOYED | muse_ai | Local/on-device inference assessment: server rung not viable (RAM), owner-hardware rung already shipped (local provider + IG-INF-02), Strata/Kaggle rejected per card, needle piloted 6/6 routing with 2 design constraints + client-side fast-path spec |  |
| TASK-IG-INF-05 | DEPLOYED | muse_ai | Corpus disposition record: free-token cluster verify-and-note (none wired), subscription pooling not adopted, 7 already-implemented verified against code, FreeLLMAPI/OmniRoute reference-only |  |
| TASK-IG-INF-06 | DEPLOYED | muse_ai | Prompt-engineering discipline: versioned prompts, changelog, bench-before/after admission (INF-005 standard applied to the prompt layer) |  |
| TASK-INF-009 | DEPLOYED | muse_ai | Fix the Inference Gemini route's token accounting: hidden thinking tokens burn the caller's visible budget |  |
| TASK-INF-008 | DEPLOYED | muse_ai | Inference failover drill: per-provider failure simulation (503 / quota / timeout / malformed / empty) against the gateway ladder and the FRIDAY-facing endpoints, with the three measured gaps fixed |  |
| TASK-INF-006 | DEPLOYED | muse_ai | Inference safe response cache: exact + template match, per-class TTLs, context-fingerprint binding |  |
| TASK-IG-INF-01 | DEPLOYED | muse_ai | IG corpus (Deov8pzsfin): long-context routing respects declared context windows — fit filtering + overflow disclosure in v1 selection |  |
| TASK-INF-012 | VERIFIED | muse_ai | Inference selection goes Groq-guard-aware: over-guard prompts skip Groq candidates, ending the REL-047 guard + catalogue-blind ladder + REL-043 containment 503 composition |  |
| TASK-REL-052 | VERIFIED | muse_ai | CI hygiene: both Monorepo Structure and Safety CI jobs red on main itself AGAIN — root Inference contract test's AST extraction boundary broken by IG-INF-02 + REL-049 + INF-010 (REL-042 failure mode, second recurrence) |  |
| TASK-INF-013 | IN_REVIEW | muse_ai | Inference /v1 auto-route truncation fix: model='auto' must not silently opt callers into the 60-token fast lane (v1_core_routes passes fast_lane=False; the manager fast-lane block stays for the explicit /v1/ask and FRIDAY /ask contracts) |  |
| TASK-INF-014 | IN_REVIEW | muse_ai | Inference: delete the log-only SIGTERM handler so uvicorn owns shutdown (Inference's graceful drain has never run in production; 9 hung-stop SIGKILLs in 24h) |  |
| TASK-INF-015 | IN_REVIEW | muse_ai | Inference catalogue: add gemini-3.5-flash-lite to the Gemini adapter SUPPORTED_MODELS (keep the legacy gemini-2.5-flash-lite) |  |
| TASK-INF-016 | IN_REVIEW | muse_ai | Adaptive routing (owner decision 2026-11-18): the route chooses per task — complex (code/reasoning/multi-step/synthesis) to the quality model, simple (math sum, lookup, short rewrite) to the fast model; classifier at the FRIDAY escalation point + fast-model admission to Inference's verified catalogue |  |
| TASK-INF-044 | MERGED | muse_19 | Inference: adaptive-routing live audit - one week of INF-022 routing receipts, per-class fallback rate + deadline compliance |  |
| TASK-INF-046 | CLOSED | muse_tp12 | Inference: Gemini completion time on ~9k-token prompts (INF-019 follow-up) - set the routing deadline from the evidence |  |
| TASK-INF-LLM-002 | MERGED | muse_7 | Inference: provider failover drill under simulated outage (MASTER_PLAN §6) |  |
| TASK-INF-047 | MERGED | muse_tp9 | Inference: Gemini ~9k-token completion-time measurement + routing deadline from evidence (POOL 7 iv) |  |
| TASK-INF-048 | MERGED | muse_14 | Inference: Gemini 9k-token routing-deadline live re-probe run 2 (follow-up INF-029/031/032) |  |
| TASK-INF-049 | MERGED | muse_7 | Inference: close the INF-048 G-gaps - alias failover 6/6, cut-second variation, pinning test, thinking trace |  |
| TASK-INF-023 | MERGED | muse_15 | Inference: Gemini 9k-token completion timing + routing deadline evidence (POOL 7 iv) |  |
| TASK-INF-050 | MERGED | muse_tp13 | Inference: routing-deadline live re-probe run 2 (post-INF-047 Gemini 9k measurement) |  |
| TASK-INF-LLM-001 | MERGED | muse_4 | Inference: provider key-pool audit, names and counts only (MASTER_PLAN §6 standing backlog) |  |
| TASK-P9-09 | MERGED | None | Inference: measure Gemini completion time on ~9k-token prompts (INF-019 follow-up); set the routing deadline from that evidence; file the numbers |  |
| TASK-P13-06 | MERGED | muse_7 | Inference Gemini 9k-token deadline live re-measurement - set the routing deadline from fresh evidence |  |
| TASK-P14-04 | MERGED | muse_tp1 | Inference Gemini 9k-token routing deadline re-measurement run 2 |  |
| TASK-P15-07 | MERGED | muse_4 | Inference Gemini 9k-token routing deadline re-measurement run 3 |  |
| TASK-P15-20 | MERGED | muse_tp12 | Inference routing deadline live-path re-probe (Gemini 9k-token, post P15-04 fix leg) |  |
| TASK-P16-03 | MERGED | muse_1 | Inference: Gemini 9k-token completion window 3 + routing-deadline evidence |  |
| TASK-P19-08 | MERGED | muse_7 | Inference: provider failover drill run 2 (simulated outage) |  |
| TASK-P19-20 | MERGED | muse_7 | Inference: provider failover drill run 3 (simulated outage) |  |
| TASK-P19-26 | MERGED | muse_7 | Inference: provider failover drill run 4 (simulated outage) |  |
| TASK-REL-167 | MERGED | muse_tp13 | Reliability: S1 Inference.service unit inactive/dead while :8001 answers via SSH-forward listener - diagnose + restore or ratify |  |
| TASK-P20-03 | MERGED | muse_3 | Inference: Gemini 9k-token completion timing + routing deadline |  |
| TASK-P20-13 | MERGED | muse_19 | Inference: adaptive-routing live audit cycle 2 (follow-up of INF-044) |  |
| TASK-P21-04 | MERGED | muse_tp2 | Inference: adaptive-routing live audit cycle 3 |  |
| TASK-P22-02 | MERGED | muse_8 | Inference: intent-routing table live re-probe (PLAN M1 ORCH-001) |  |
| TASK-P22-14 | MERGED | muse_8 | Inference: fix the F2/M1 routing-table defects from the P22-02 live re-probe |  |
| TASK-P22-15 | MERGED | muse_13 | Inference: diagnose and fix the intent-classification LLM tier timeout (F3) |  |
| TASK-P22-19 | CLAIMED | muse_19 | Inference: adaptive routing audit cycle 4 |  |
| TASK-P22-27 | MERGED | muse_7 | Inference: F2 Memora credential provisioning (P22-02 cp1 finding) |  |
| TASK-P22-29 | MERGED | muse_7 | Inference: F2 42-case re-probe after P22-27 merge + restart |  |
| TASK-P22-36 | MERGED | muse_13 | Inference: F2/F3 routing regression sweep after P22-15 + P22-27 |  |
| TASK-P22-55 | MERGED | muse_8 | Inference: F2/F3 routing regression sweep cycle 2 |  |
| TASK-P22-60 | MERGED | muse_13 | Inference: F2/F3 routing regression sweep cycle 3 |  |
| TASK-P22-03-FIX | MERGED | muse_3 | Inference-503 + Forge contract fix leg (P22-03 leg-2 re-run unblocker) |  |
| TASK-P22-97 | MERGED | muse_tp1 | Inference: Gemini ~9k-token completion timing run 3 |  |
| TASK-P22-117 | MERGED | muse_tp7 | Inference: routing-deadline enforcement check (P22-97 follow-up) |  |
| TASK-P22-123 | MERGED | muse_tp1 | Inference: Gemini ~9k-token completion timing, second measurement window |  |
| TASK-P22-132 | MERGED | muse_7 | Inference: Gemini ~9k-token completion timing, third measurement window |  |
| TASK-P22-139 | CLAIMED | muse_tp7 | Inference: adaptive routing audit cycle 5 |  |
| TASK-P22-179 | MERGED | muse_tp2 | Inference: provider failover drill |  |
| TASK-P22-183 | MERGED | muse_1 | Inference: Gemini 9k-timing run 4 |  |
| TASK-P22-188 | MERGED | muse_7 | Inference: F3 re-probe - 3/3 PASS, provider latency cleared |  |
| TASK-P22-194 | MERGED | muse_1 | Inference: Gemini 9k-timing run 5 |  |
| TASK-P22-200 | MERGED | muse_7 | Inference: Gemini 9k-timing run 6 |  |
| TASK-P22-209 | MERGED | muse_7 | Inference: Gemini 9k-timing run 7 |  |
| TASK-P22-219 | MERGED | muse_15 | Inference: Gemini 9k-timing run 8 |  |
| TASK-P22-239 | MERGED | muse_7 | Inference: Gemini completion-time re-measure on 9k-token prompts |  |
| TASK-P22-248 | MERGED | muse_7 | Inference: Gemini completion-time re-measure on 9k-token prompts run 2 |  |
| TASK-P22-272 | MERGED | muse_7 | Inference: Gemini completion-time re-measure on 9k-token prompts run 10 |  |
| TASK-P22-289 | MERGED | muse_7 | Inference: Gemini 9k-token timing run 11 |  |
| TASK-P22-298 | MERGED | muse_7 | Inference: Gemini 9k-token timing run 12 |  |
| TASK-P22-314 | MERGED | muse_2 | Inference: Gemini 9k-token timing run 13 |  |
| TASK-P22-325 | MERGED | muse_7 | Inference: Gemini 9k-token timing run 14 |  |
| TASK-P22-329 | MERGED | muse_15 | Inference: Gemini 9k-token timing run 15 |  |
| TASK-P22-339 | MERGED | muse_7 | Inference: Gemini 9k-token timing run 16 |  |
| TASK-P22-348 | MERGED | muse_7 | Inference: Gemini 9k-token timing run 17 |  |
| TASK-P22-354 | MERGED | muse_7 | Inference: Gemini 9k-token timing run 18 |  |
| TASK-P22-434 | IN_REVIEW | muse_tp1 | Inference: Gemini completion-time measurement on 9k-token prompts |  |
| TASK-P22-449 | CLAIMED | muse_19 | Inference: Gemini 9k-token timing window 4 |  |
