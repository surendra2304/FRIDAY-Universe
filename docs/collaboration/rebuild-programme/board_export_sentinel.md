# Board Export — lane: sentinel (95 records)

Source main `8a5d0c523d300c5747643a7c3bae323587c5e3c3`. EXEMPT = audit-confirmed, do not recreate.

| task_id | status | owner | title | exempt |
|---|---|---|---|---|
| TASK-API-001 | DEPLOYED | claude | Sentinel fail-closed status task API |  |
| TASK-REL-009 | MERGED | muse_ai | Fix Gemini-rejected tool schema (empty enum value) blocking all tool-bearing chat on the Gemini brain |  |
| TASK-SEN-001 | VERIFIED | muse_ai | Sentinel live audit (Wave-3): fabricated vuln scanner, SOAR + behavioural fabrication, router paths 404, posture without basis, hardcoded readiness — fixed and labelled honestly |  |
| TASK-SEN-006 | VERIFIED | muse_ai | Sentinel alerting-path drill: approval alerts never reached a human (Telegram credentials invisible to the process) — dispatcher credential resolution fixed |  |
| TASK-SEN-013 | IN_REVIEW | muse_ai | Direct-port exposure: consumer map + hardening proposal (READ-ONLY) — follow-up to TASK-SEN-002 F-01/F-12 |  |
| TASK-SEN-016 | VERIFIED | muse_ai | Network hardening phase 2: P2 (VPC binding + S2 rule narrowing) + P9 (Caddy access logging) + tcp/3000 OCI residue |  |
| TASK-SEN-015 | VERIFIED | muse_ai | Execute low-risk network-hardening window P1+P3+P4+P5 (from TASK-SEN-013) |  |
| TASK-SEN-017 | VERIFIED | muse_ai | Micro-cleanup: remove Server 2's stale Docker/Swarm ufw rules (2377/tcp, 7946, 4789/udp from 10.0.0.0/16) |  |
| TASK-SEN-009 | CLOSED | muse_ai | Fleet backup repair + standing maintenance (owner mandate 2026-11-15: 'Maintain a backup') — failed-run root cause, media route, per-agent .env snapshot, encrypted offsite artifact, freshness watchdog, successful-run retention, restore-drill runbook |  |
| TASK-SEN-010 | VERIFIED | muse_ai | fleet-health-watcher 'dead on both servers' (REL-045) — diagnosed live: the watcher never died; a timer-triggered oneshot's resting state was misread. Real defect found and fixed: RECOVERED self-trigger via the ':last' state key, plus a --status liveness mode |  |
| TASK-IG-SEN-01 | DEPLOYED | muse_ai | IG corpus: attacker-view self-audit — recurring exposure/auth/camera checks on Sentinel's own surface + Wi-Fi posture via existing wireless adapter |  |
| TASK-IG-SEN-02 | DEPLOYED | muse_ai | IG corpus: owner device & account posture checks — Android posture evaluator (fraud surface, dangerous grants, untrusted pairings) + recurring credential-file mode checks |  |
| TASK-IG-SEN-03 | DEPLOYED | muse_ai | IG corpus: Telegram public channels as threat-intel source — watchlist monitor over t.me/s previews, IOC extraction, fail-closed |  |
| TASK-IG-SEN-04 | DEPLOYED | muse_ai | IG corpus: Sentinel security reference — curated learning list, OSINT/recon capability registry (Shodan/Maltego/Nmap/Sherlock mapped to existing adapters + gaps), Qubes-style compartmentalisation assessment, PentAGI role-design notes |  |
| TASK-SEN-011 | DEPLOYED | muse_ai | Secrets-hygiene remediation (SEN-005 F-1..F-5) |  |
| TASK-SEN-008 | VERIFIED | muse_ai | Sentinel operations AlertEngine wired into the shared human channel: alerts dispatch via approval channel (SEN-006 resolution), scheduler run loop live in the API lifespan, operations router mounted, credentials documented |  |
| TASK-SEN-014 | MERGED | muse_ai | chromadb exposure determination + dead-code removal (FRIDAY) |  |
| TASK-SEN-003 | VERIFIED | muse_ai | Sentinel log-anomaly review (Wave 5): 7-day fleet journal sweep both servers — 12 findings; Memora hard-delete session-poisoning fixed |  |
| TASK-SEN-018 | IN_REVIEW | muse_ai | Sentinel: delete the dead audit-DDL bootstrap module (ORA-00942 at every startup; its tables were never created and are never used) and delete the log-only SIGTERM handler so uvicorn owns shutdown (Sentinel's graceful drain has never run in production) |  |
| TASK-SEN-020 | IN_PROGRESS | muse_ai | Sentinel finding-validation gate: a finding may be marked verified only after passing a 7-question false-positive gate over the existing finding contract (pattern adopted from the Claude-BugHunter bundle, IG intake round 2) |  |
| TASK-SEN-019 | IN_REVIEW | muse_ai | Sentinel risk-tiered approval policy (owner decision 2026-11-18): auto-approve low-risk items with every auto-approval written to the HMAC audit ledger; high-risk and hard-bound items (live money, owner-data deletion, credential changes, Sentinel policy changes) prompt the owner on the shared Telegram channel; persist the gatekeeper pending-approval queue (SENTINEL_PENDING_APPROVALS_PATH) to close the RAM-only half of the TASK-SEN-018 exposure |  |
| TASK-SEN-028 | MERGED | muse_20 | Sentinel: 7-step digital-footprint cleanup as an owner checklist tool |  |
| TASK-SEN-033 | MERGED | muse_7 | REPO-IMPLEMENT: Sentinel repos - PentAGI, Anthropic Cybersecurity Skills (wave 3) |  |
| TASK-DB-009 | MERGED | muse_tp3 | DB: Back up Sentinel local audit ledger on Oracle Server 1 - audit.jsonl, 33 entries |  |
| TASK-SEN-035 | CLOSED | muse_tp11 | Sentinel approval-path live proof run-4 (one auto-approved low-risk + one Telegram-prompted high-risk) |  |
| TASK-SEN-038 | MERGED | muse_tp10 | Sentinel: approval-path live proof run 4 - one low-risk action auto-approved and one high-risk action prompting on Telegram |  |
| TASK-SEN-039 | MERGED | muse_19 | Sentinel: approval-path live proof run 5 - auto-approve low-risk, Telegram prompt high-risk |  |
| TASK-SEN-040 | MERGED | None | Sentinel: approval-path live proof run 4 (follow-up SEN-024 run 3) |  |
| TASK-SEN-022 | MERGED | muse_tp13 | Sentinel: startup self-check + backup manifest verification (POOL 8) |  |
| TASK-SEN-041 | MERGED | muse_4 | Sentinel: approval-path live proof run 5 (follow-up SEN-040 run 4) |  |
| TASK-SEN-042 | MERGED | muse_14 | Sentinel: approval-path live proof run 2 - one low-risk auto-approve + one high-risk Telegram prompt |  |
| TASK-SEN-043 | MERGED | muse_14 | Sentinel: approval-path live proof run 3 - one low-risk auto-approve + one high-risk Telegram prompt |  |
| TASK-SEN-044 | MERGED | muse_13 | Sentinel: approval-path re-proof run 2 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence. |  |
| TASK-SEN-045 | MERGED | muse_tp7 | Sentinel: approval-path live proof run 4 - one low-risk auto-approve + one high-risk Telegram prompt, each exactly once |  |
| TASK-SEN-023 | MERGED | muse_1 | Sentinel: live proof of the approval path - one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once |  |
| TASK-SEN-046 | MERGED | muse_1 | Sentinel: approval-path live proof run 4 (sequel of SEN-023/024/025) |  |
| TASK-SEN-047 | MERGED | muse_tp7 | Sentinel: approval-path live proof run 5 (SEN-046 sequel, POOL 7 ix) |  |
| TASK-SEN-048 | MERGED | muse_10 | Sentinel: approval-path live proof run 6 (SEN-047 sequel) |  |
| TASK-SEN-049 | MERGED | muse_1 | Sentinel: backup manifest verification sequel (SEN-022 follow-up) |  |
| TASK-P9-06 | MERGED | muse_9 | Sentinel: approval-path live proof - one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence |  |
| TASK-P10-07 | MERGED | muse_tp1 | Sentinel: startup self-check + backup manifest verification - live proof the startup check runs and the manifest matches the fleet |  |
| TASK-P13-02 | MERGED | muse_7 | Sentinel approval-path completion - Telegram receipt + HTTP 409 legs for the expired-approval prompt |  |
| TASK-P13-11 | MERGED | muse_7 | Sentinel approval-path live proof run 2 - low-risk auto-approve + high-risk Telegram prompt, repeat cycle |  |
| TASK-P14-09 | MERGED | muse_9 | Sentinel approval-path live proof run 3 |  |
| TASK-P16-08 | MERGED | muse_10 | Sentinel approval-path live proof run 4 |  |
| TASK-P19-11 | MERGED | muse_11 | Sentinel: approval-path live proof run 2 |  |
| TASK-P20-02 | MERGED | muse_12 | Sentinel: approval-path live proof run 3 |  |
| TASK-P20-17 | MERGED | muse_4 | Sentinel: approval-path live proof run 4 |  |
| TASK-P21-09 | MERGED | muse_4 | Sentinel: approval-path live proof run 5 |  |
| TASK-P22-18 | MERGED | muse_tp12 | Sentinel: approval-path live proof run 6 |  |
| TASK-P22-23 | MERGED | muse_4 | Sentinel: approval-path live proof run 7 |  |
| TASK-P22-24 | MERGED | muse_tp12 | Sentinel: startup self-check + backup manifest verification |  |
| TASK-P22-30 | MERGED | muse_12 | Sentinel: approval-path live proof run 8 |  |
| TASK-P22-42 | MERGED | muse_9 | Sentinel: approval-path live proof run 9 |  |
| TASK-P22-51 | MERGED | muse_9 | Sentinel: approval-path live proof run 10 |  |
| TASK-P22-58 | MERGED | muse_15 | Sentinel: approval-path live proof run 11 |  |
| TASK-P22-66 | MERGED | muse_4 | Sentinel: approval-path live proof run 12 |  |
| TASK-P22-73 | MERGED | muse_2 | Sentinel: approval-path live proof run 13 |  |
| TASK-P22-85 | MERGED | muse_4 | Sentinel: approval-path live proof run 14 |  |
| TASK-P22-99 | MERGED | muse_14 | Sentinel: live proof of the approval path |  |
| TASK-P22-111 | MERGED | muse_tp10 | Sentinel: startup self-check + backup manifest verification run 2 |  |
| TASK-P22-116 | MERGED | muse_20 | Sentinel: approval-path live proof run 2 |  |
| TASK-P22-141 | MERGED | None | Sentinel: approval-path live proof run 15 |  |
| TASK-P22-156 | MERGED | muse_10 | Sentinel: approval-path live proof run 17 |  |
| TASK-P22-164 | MERGED | muse_9 | Sentinel: approval-path live proof run 18 |  |
| TASK-P22-170 | MERGED | muse_002 | Sentinel: approval-path live proof run 19 |  |
| TASK-P22-181 | MERGED | muse_15 | Sentinel: approval-path live proof run 17 |  |
| TASK-P22-202 | MERGED | muse_13 | Sentinel: approval-path live proof run 20 |  |
| TASK-P22-206 | MERGED | muse_8 | Sentinel: approval-path live proof run 21 |  |
| TASK-P22-216 | MERGED | muse_tp10 | Sentinel: approval-path live proof run 22 |  |
| TASK-P22-226 | MERGED | muse_tp1 | Sentinel: approval-path live proof run 23 |  |
| TASK-P22-228 | MERGED | muse_10 | Sentinel: approval-path live proof run 24 |  |
| TASK-P22-235 | MERGED | muse_tp8 | Sentinel: approval-path live proof run 25 |  |
| TASK-P22-247 | CLAIMED | muse_002 | Sentinel: approval-path live proof run 26 |  |
| TASK-P22-256 | MERGED | muse_002 | Sentinel: approval-path live proof run 27 |  |
| TASK-P22-262 | MERGED | muse_17 | Sentinel: approval-path live proof run 28 |  |
| TASK-P22-267 | MERGED | muse_tp1 | Sentinel: approval-path live proof run 29 |  |
| TASK-P22-275 | MERGED | muse_tp8 | Sentinel: approval-path live proof run 30 |  |
| TASK-P22-280 | MERGED | muse_15 | Sentinel: approval-path live proof run 31 |  |
| TASK-P22-290 | MERGED | muse_17 | Sentinel: approval-path live proof run 32 |  |
| TASK-P22-300 | MERGED | muse_15 | Sentinel: approval-path live proof run 33 |  |
| TASK-P22-303 | MERGED | muse_14 | Sentinel: approval-path live proof run 34 |  |
| TASK-P22-313 | MERGED | muse_17 | Sentinel: approval-path live proof run 35 |  |
| TASK-P22-319 | MERGED | muse_tp1 | Sentinel: approval-path live proof run 36 |  |
| TASK-P22-327 | MERGED | muse_14 | Sentinel: approval-path live proof run 37 |  |
| TASK-P22-331 | MERGED | muse_1 | Sentinel: approval-path live proof run 38 |  |
| TASK-P22-341 | MERGED | muse_tp9 | Sentinel: approval-path live proof run 39 |  |
| TASK-P22-343 | MERGED | muse_tp10 | Sentinel: approval-path live proof run 40 |  |
| TASK-P22-359 | MERGED | muse_4 | Sentinel: approval-path live proof run 41 |  |
| TASK-P22-364 | MERGED | muse_4 | Sentinel: approval-path live proof run 42 |  |
| TASK-P22-375 | CLAIMED | muse_002 | Sentinel: approval-path live proof run 20 |  |
| TASK-P22-402 | MERGED | muse_11 | Sentinel: approval-path live proof run 2 |  |
| TASK-P22-428 | MERGED | muse_tp10 | Sentinel: approval-path live proof run 3 |  |
| TASK-P22-443 | CLAIMED | muse_tp13 | Sentinel: approval-path live proof run 4 (auto-approve + Telegram prompt) |  |
| TASK-P22-454 | AVAILABLE | None | Sentinel: approval-path live proof run 5 |  |
