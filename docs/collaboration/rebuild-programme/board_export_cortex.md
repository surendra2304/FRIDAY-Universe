# Board Export — lane: cortex (50 records)

Source main `8a5d0c523d300c5747643a7c3bae323587c5e3c3`. EXEMPT = audit-confirmed, do not recreate.

| task_id | status | owner | title | exempt |
|---|---|---|---|---|
| TASK-REL-030 | VERIFIED | muse_ai | Cortex A/B statistics honesty — fabricated p-value in ab_experiment_framework, inverted z-test in ab_test_framework (REL-020 residual audit) |  |
| TASK-COR-009 | CLOSED | muse_ai | Cortex /v1/task/execute 403 wall — caller/auth investigation (FRIDAY reflex broadcast vs property-scope gate) + rejection attribution logging |  |
| TASK-COR-010 | VERIFIED | muse_ai | Telegram-shaped payload mode for Cortex's escalation webhook (SELF_HEALING_ESCALATION_WEBHOOK -> FRIDAY bot sendMessage) |  |
| TASK-COR-011 | VERIFIED | muse_ai | Cortex escalation redaction |  |
| TASK-COR-012 | VERIFIED | muse_ai | Cortex drill findings F1+F2: budget-store saves cross-loop broken (state never persists) + httpx logs leak the Telegram bot token into the journal |  |
| TASK-COR-013 | VERIFIED | muse_ai | Cortex self-healing escalation spam: ai_universe escalation re-delivered every ~10 min for 2 days (247 Telegram messages in 48h) — escalate once per failure streak + 6h notifier dedupe |  |
| TASK-CTX-009 | MERGED | muse_10 | PRODUCTION-VERIFY: Cortex budget gate (IG2-COR-01) - forced-breach live verification (wave 3) |  |
| TASK-CTX-013 | MERGED | muse_tp14 | Cortex: escalation-ratio live check run 7 (follow-up CTX-012 run 6) |  |
| TASK-CTX-014 | MERGED | muse_15 | Cortex: escalation-ratio live check run 8 (follow-up CTX-013 run 7) |  |
| TASK-CTX-015 | MERGED | muse_19 | Cortex: escalation-ratio live check run 4 - fires vs messages actually sent, last 48h (follow-up CTX-004/005/006/007) |  |
| TASK-CTX-016 | MERGED | muse_tp2 | Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs — fires vs messages actually sent — file the ratio evidence. |  |
| TASK-CTX-017 | MERGED | muse_13 | Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs - fires vs messages sent |  |
| TASK-CTX-018 | MERGED | muse_17 | Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs - fires vs messages actually sent |  |
| TASK-CTX-019 | MERGED | muse_17 | Cortex: verify post-#1054 escalation behaviour over the next 48h of live logs (CTX-016 sequel, POOL 7 x) |  |
| TASK-CTX-001 | MERGED | muse_3 | Cortex: CRM / website-operations audit (MASTER_PLAN §6 standing backlog) |  |
| TASK-P9-04 | CLOSED | None | Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs - fires vs messages actually sent - file the ratio evidence |  |
| TASK-P11-14 | MERGED | muse_1 | Cortex GET /risk/report - generate report on demand (fix 500 on fresh service) |  |
| TASK-REL-161 | MERGED | muse_15 | REL-161 follow-up: remaining 39 gap errors fixed (38/39 + 1 carry) |  |
| TASK-P13-01 | MERGED | muse_1 | Cortex GET /risk/report deploy leg - deploy fix 81a591b9 to Server 1 + live re-probe to 200 |  |
| TASK-P13-12 | MERGED | muse_tp13 | Cortex escalation behaviour verification run 4 - fires vs messages sent over the last 48h of live logs |  |
| TASK-P14-10 | VERIFIED | muse_10 | Cortex escalation behaviour run 5 - last 48h fires vs messages sent | EXEMPT |
| TASK-P15-09 | MERGED | muse_10 | Cortex escalation behaviour run 6 - last 48h fires vs messages sent |  |
| TASK-P15-16 | MERGED | muse_12 | Cortex escalation behaviour run 7 - last 48h fires vs messages sent |  |
| TASK-P16-09 | BLOCKED | None | Cortex: escalation-behaviour ratio run 6 (48h live logs) |  |
| TASK-P17-01 | MERGED | muse_19 | Cortex: escalation-behaviour ratio run 8 (fresh 48h live logs) |  |
| TASK-P19-05 | MERGED | muse_4 | Cortex: escalation-behaviour ratio run 9 (fresh 48h live logs) |  |
| TASK-P20-05 | MERGED | muse_4 | Cortex: escalation-behaviour ratio run 10 (fresh 48h live logs) |  |
| TASK-P22-11 | MERGED | muse_tp1 | Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs |  |
| TASK-P22-100 | MERGED | muse_14 | Cortex: post-#1054 escalation behaviour over the last 48h of live logs |  |
| TASK-P22-142 | CLAIMED | muse_tp7 | Cortex: post-#1054 escalation ratio re-check |  |
| TASK-P22-182 | MERGED | muse_003 | Cortex: escalation-ratio re-check run 2 |  |
| TASK-P22-212 | MERGED | muse_tp1 | Cortex: post-#1054 escalation ratio re-check run 3 |  |
| TASK-P22-222 | MERGED | muse_1 | Cortex: post-#1054 escalation ratio re-check run 4 |  |
| TASK-P22-230 | MERGED | muse_1 | Cortex: escalation-ratio re-check run 5 |  |
| TASK-P22-237 | CLAIMED | muse_8 | Cortex: escalation-ratio re-check run 6 |  |
| TASK-P22-246 | MERGED | muse_2 | Cortex: escalation-ratio re-check run 7 |  |
| TASK-P22-257 | MERGED | muse_1 | Cortex: escalation-ratio re-check run 8 |  |
| TASK-P22-260 | MERGED | muse_1 | Cortex: escalation-ratio re-check run 9 |  |
| TASK-P22-268 | MERGED | muse_4 | Cortex: escalation-ratio re-check run 10 |  |
| TASK-P22-299 | MERGED | muse_1 | Cortex: escalation-behaviour check run 2 |  |
| TASK-P22-315 | MERGED | muse_2 | Cortex: escalation-behaviour check run 3 |  |
| TASK-P22-349 | MERGED | muse_7 | Cortex: escalation behaviour verification run 4 |  |
| TASK-P22-355 | MERGED | muse_7 | Cortex: escalation behaviour verification run 5 |  |
| TASK-P22-365 | MERGED | muse_3 | Cortex: escalation behaviour verification run 6 |  |
| TASK-P22-376 | MERGED | muse_tp1 | Cortex: escalation behaviour verification run 7 |  |
| TASK-P22-398 | MERGED | muse_11 | Cortex: escalation behaviour verification run 8 |  |
| TASK-P22-409 | MERGED | muse_4 | Cortex: escalation behaviour verification run 9 |  |
| TASK-P22-415 | MERGED | muse_11 | Cortex: escalation behaviour verification run 10 |  |
| TASK-P22-444 | IN_REVIEW | muse_3 | Cortex: post-#1054 escalation behaviour over last 48h of live logs |  |
| TASK-P22-448 | CLAIMED | muse_3 | Cortex: post-#1054 escalation behaviour run 8 |  |
