# Dual-review brief index — ALL records (one brief per record, file order)
Source: UNIVERSAL_TASKS.yaml | sha256: 9355d16d2fb20c852b6cf2be8bf9ff39bb9f2a0342ea0310a3489d3428eee68d | records: 2012 | generated: 2026-12-06 08:48 IST
Brief format: <task_id> | <title> | <priority> | <assigned_worker> | board <source_board_state> | PR <n or -> | disp <record_disposition> | reg <blocked_source_register entry count>
Record = a task_id dict in a 'records:' list (plus the 2 full follow_up_tasks records in batch_1a). Cross-reference stubs (successors, members_*, dependencies, exempt-pack entries, filed_separately / extra_verified_records stubs) are NOT records and are excluded — see appendix B.
Part 1 of 6 — briefs 1–400 of 2012

TASK-STR-FWD-002-R1 | Prove the governed forward-trading loop live: a governed Stratex demo entrant opens, closes, and books to the fill ledger end-to-end | P0 | - | board VERIFIED | PR - | disp CLOSE_SUPERSEDED | reg 0
TASK-STR-FWD-004-R1 | Prove the governed OANDA loop live: a governed strategy fills, closes, and books strategy-tagged in the ledger on the OANDA practice venue | P0 | - | board VERIFIED | PR - | disp CLOSE_DEAD | reg 0
TASK-REL-007-R1 | Re-prove the Track B specialist endpoints on their current hosts: Stratex auth, Futuris JSON, IntelX brief | P1 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-047-R1 | Lineage container — the five REL-045 TUNEs (REL-047), executed as four service-owned child tasks | P1 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-047-A | Re-prove REL-045 TUNEs 1-2 on live Inference: Groq prompt-size guard escalates oversized prompts; NVIDIA rung actively refuses selection | P1 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-047-B | Re-prove REL-045 TUNE 3: Memora and Stratex each report production environment semantics, verified independently | P1 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-047-C | Re-prove REL-045 TUNE 4: IntelX's instantiated AIUniverseProvider runs a 60s timeout (50s controlled response survives) | P1 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-047-D | Re-prove REL-045 TUNE 5: Cortex recommend() rejects incomplete decision matrices with HTTP 422 | P1 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-CERT-B1A-01 | Batch container (non-claimable) — certify nine legacy Stratex live fixes via five child tasks on Stratex-Server | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-CERT-B1A-A | Certify trading safety + venue retirement: live-money execution rejected by design; retired venues stay retired | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-CERT-B1A-B | Certify measurement + snapshot integrity: fresh equity snapshots from the named store/writer; Stratex-side snapshot production matches the ledger | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-CERT-B1A-C | Certify retired-strategy cleanup: the PF<1.2 deletion set stays deleted (manifest-checked); SMT-v2 stays out of the executable surface | P1 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-CERT-B1A-D | Certify ledger integrity + attribution: trade 470's single historical close record; fresh Binance demo reconciliation clean; TRXUSDT attribution deterministic | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-CERT-B1A-E | Certify overlay allowlist enforcement with controlled fixtures: in-allowlist managed, out-of-allowlist rejected with reason, zero forbidden side effects | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-FWD-002-FU-C | Stratex: live & CI proof of 0.1% per-trade risk and 2% total heat caps for decl_0044 | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-FWD-002-FU-A | Stratex: decl_0044 governed ensemble trade exit/close leg & post-close ledger reconciliation proof | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-VOI-004-R1 | Fire the voice rebuild-resilience ladder live: a wedged voice session rebuilds with context and the call continues | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-VOI-005-R1 | Prove voice key resolution and delegation substance live: a dead primary key never collapses the call, and a spoken Stratex delegation answers with real figures inside the brain budget | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRD-017-R1 | Exercise the recall retry path live: a full-match-retry draw still answers through the deterministic direct answer, fact verbatim | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-VOI-009-R1 | Settle the voice provider contract live: every served voice turn on FRIDAY-Server is Gemini Live, or the record closes as superseded | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-WEB-002-R1 | Prove the WEB-002 website live: production serves the from-scratch build, banned surfaces are absent, and the Talk home voice entry works | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-LAP-001-R1 | Prove laptop control live from FRIDAY-Server: FRIDAY opens an app, types, clicks, and sees the screenshot | P1 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRD-CERT-B1B-01 | Batch-certify thirteen legacy FRIDAY chat & core fixes on FRIDAY-Server: fresh per-task behavioural assertions, CI links, and independent verdicts | P0 | - | board VERIFIED | PR - | disp SUPERSEDED_BY_SPLIT | reg 0
TASK-FRD-CERT-B1B-01A | Batch-certify seven legacy FRIDAY chat & core fixes on FRIDAY-Server (split A of TASK-FRD-CERT-B1B-01): fresh per-task behavioural assertions, CI links, and independent verdicts | P0 | - | board VERIFIED | PR - | disp CLOSE_SUPERSEDED | reg 0
TASK-FRD-CERT-B1B-01B | Batch-certify six legacy FRIDAY chat & core fixes on FRIDAY-Server (split B of TASK-FRD-CERT-B1B-01): fresh per-task behavioural assertions, CI links, and independent verdicts | P0 | - | board VERIFIED | PR - | disp CLOSE_SUPERSEDED | reg 0
TASK-REL-010-R1 | Member of TASK-FRD-CERT-B1B-01 — certify: provider-pool failover armed, cooldowns clamped, chat survives an exhausted key | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-012-R1 | Member of TASK-FRD-CERT-B1B-01 — certify: history restore renders every fetched exchange | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-025-R1 | Member of TASK-FRD-CERT-B1B-01 — certify: concurrent chat turns no longer race the state machine into 500s | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-027-R1 | Member of TASK-FRD-CERT-B1B-01 — certify: replies stay hygienic when tools fail — no raw errors, no noise-as-memory | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-029-R1 | Member of TASK-FRD-CERT-B1B-01 — certify: conversation history survives a FRIDAY restart | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-039-R1 | Member of TASK-FRD-CERT-B1B-01 — certify: replayed turns cannot double-execute tool side effects | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-040-R1 | Member of TASK-FRD-CERT-B1B-01 — certify: place-qualified time questions answered by the real clock fast path | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-041-R1 | Member of TASK-FRD-CERT-B1B-01 — certify: history writes survive parallel load with no deadlock losses | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-044-R1 | Member of TASK-FRD-CERT-B1B-01 — certify: simple turns stay on FRIDAY's keys, complex tasks escalate to Inference | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRD-006-R1 | Member of TASK-FRD-CERT-B1B-01 — certify: memory_recall escalations go only to peers that can serve them | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRD-014-R1 | Member of TASK-FRD-CERT-B1B-01 — certify: recall answers carry the stored fact verbatim (primary draw) | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRD-021-R1 | Member of TASK-FRD-CERT-B1B-01 — certify: Stratex status answers served from the stratex_watch snapshot | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-UI-FONTS-001-R1 | Member of TASK-FRD-CERT-B1B-01 — certify: production site serves its preloaded webfonts (or close as superseded) | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-VOI-CERT-B1B-02 | Batch-certify six legacy FRIDAY voice fixes in one live acceptance battery on FRIDAY-Server: fresh per-task behavioural assertions, CI links, and independent verdicts | P0 | - | board VERIFIED | PR - | disp SUPERSEDED_BY_SPLIT | reg 0
TASK-VOI-CERT-B1B-02A | Batch-certify three legacy FRIDAY voice fixes in a live acceptance battery on FRIDAY-Server (split A of TASK-VOI-CERT-B1B-02): fresh per-task behavioural assertions, CI links, and independent verdicts | P0 | - | board VERIFIED | PR - | disp CLOSE_SUPERSEDED | reg 0
TASK-VOI-CERT-B1B-02B | Batch-certify three legacy FRIDAY voice fixes in a live acceptance battery on FRIDAY-Server (split B of TASK-VOI-CERT-B1B-02): fresh per-task behavioural assertions, CI links, and independent verdicts | P0 | - | board VERIFIED | PR - | disp CLOSE_SUPERSEDED | reg 0
TASK-VOICE-ROOM-001-R1 | Member of TASK-VOI-CERT-B1B-02 — certify: one agent per per-call room, fast audible greeting | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-VOICE-DISPATCH-001-R1 | Member of TASK-VOI-CERT-B1B-02 — certify: the voice token dispatches the worker (no silent bare-join line) | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-VOI-006-R1 | Member of TASK-VOI-CERT-B1B-02 — certify: spoken Stratex delegations complete with substance at the proven speed | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-VOI-007-R1 | Member of TASK-VOI-CERT-B1B-02 — certify: a full 5-turn live voice conversation holds end-to-end | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-VOI-008-R1 | Member of TASK-VOI-CERT-B1B-02 — certify: the warmed executor is in force and calls no longer start cold | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRD-015-R1 | Member of TASK-VOI-CERT-B1B-02 — certify: split-STT fragments are recombined before FRIDAY acts | - | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-WF-006-R1 | Certify the TASK-WF-006 truthfulness boundary only: a zero-test / discovery-failure run never reports all_passed=true | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRD-CERT-B1B-01C | Batch-certify six legacy FRIDAY chat & core fixes on FRIDAY-Server (re-partition C of TASK-FRD-CERT-B1B-01 — live chat execution / provider-policy routing / turn controls): fresh per-task behavioural assertions, CI links, and independent verdicts | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRD-CERT-B1B-01D | Batch-certify six legacy FRIDAY chat & core fixes on FRIDAY-Server (re-partition D of TASK-FRD-CERT-B1B-01 — conversation history / persistence / recall / delegated reads): fresh per-task behavioural assertions, CI links, and independent verdicts | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRD-CERT-B1B-01E | Certify TASK-UI-FONTS-001 standalone (re-partition E of TASK-FRD-CERT-B1B-01): current production webfont delivery proven by a browser response probe — or CLOSE_SUPERSEDED | P2 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-VOI-CERT-B1B-02C | Batch-certify six legacy FRIDAY voice fixes in one live acceptance battery on FRIDAY-Server (re-partition C of TASK-VOI-CERT-B1B-02): fresh per-task behavioural assertions, CI links, and independent verdicts | P0 | - | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 0
V1-AC-04 | V1-AC-04 — owner language and real-use acceptance: standalone MANUAL_OWNER_OBSERVATION item (decoupled from TASK-VOI-CERT-B1B-02) | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-020 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-VYR-002 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-VYR-003 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-VYR-004 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-VYR-034 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-013 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-015 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-014 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-024 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-031 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-MEM-005-R1 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-MEM-005-R2 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-MEM-005-R3 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-IG2-MEM-01 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-IG2-MEM-02 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-MEM-009 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-MEM-010 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-MEM-012 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-026 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-032 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-042 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-043 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-INF-007 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-INF-012 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-052 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-SEN-001 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-SEN-006 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-SEN-016 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-SEN-015 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-SEN-017 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-SEN-010 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-SEN-008 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-SEN-003 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-018 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-FUT-002 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-FUT-003 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-FUT-033 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-016 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-021 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-017 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-038 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-INT-009 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-INT-007 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-INT-011 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-PRO-002 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-030 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-COR-010 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-COR-011 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-COR-012 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-COR-013 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-P14-10 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-MEM-CANON-01 | Memora three-section live proof — the one canonical verification | - | - | board - | PR - | disp - | reg 0
TASK-MEM-CANON-02 | FRIDAY → Inference → Memora/IntelX timed end-to-end — the one canonical verification | - | - | board - | PR - | disp - | reg 0
TASK-MEM-CANON-03 | Memora auto-promotion verification — the one canonical verification | - | - | board - | PR - | disp - | reg 0
TASK-MEM-CANON-04 | Memora universal search / adoption verification — the one canonical verification | - | - | board - | PR - | disp - | reg 0
TASK-WF-015 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-BRAIN-002 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-MEM-005 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-F821-SWEEP-AGENT2 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-MEM-005-W5 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-MEM-008 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-WEB-03 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-MEM-017 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-P11-20 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P19-22 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-10 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-317 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-01 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-WF-011 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-WF-012 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-WF-013 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-WF-014 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-011 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-022 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-019 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-023 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-028 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-FRG-011 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-FRG-012 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-FRG-003 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-FRG-010 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-FRG-037 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-P12-03 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-OPS-002 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-SEC-002 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-CI-002 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-OBS-001 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-OBS-004 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-SEN-CANON-01 | Sentinel approval-path live proof — the one canonical verification | - | - | board - | PR - | disp - | reg 0
TASK-SEN-CANON-02 | Sentinel startup self-check + backup manifest verification — the one canonical verification | - | - | board - | PR - | disp - | reg 0
TASK-API-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-REL-009 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-SEN-013 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-SEN-009 | - | - | - | board CLOSED | PR - | disp - | reg 0
TASK-IG-SEN-01 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-SEN-02 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-SEN-03 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-SEN-04 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-SEN-011 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-SEN-014 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-SEN-018 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-SEN-020 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-SEN-019 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-SEN-028 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-SEN-033 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-DB-009 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-INT-FAM-A | Fast-lane / instant-lane live proof churn — proof runs, sequels, re-proofs and fast-lane transport proof runs | - | - | board - | PR - | disp - | reg 0
TASK-INT-FAM-B | Synthesis-failure excerpt preservation pair | - | - | board - | PR - | disp - | reg 0
TASK-INT-FAM-C | Topic-query live leg + search-provider fix pair | - | - | board - | PR - | disp - | reg 0
TASK-INT-012 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-INT-013 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-INT-014 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-INT-015 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-INT-023 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-INT-049 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-INT-050 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-INT-052 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-DB-005 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-INT-025 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-INT-877 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-INT-879 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-INT-047-FIX-01 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-INT-026 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P19-23 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P20-20 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P20-21 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-457 | - | - | - | board AVAILABLE | PR - | disp - | reg 0
TASK-P22-401 | Forge: self-upgrade slice 2 with live proof (board state CLAIMED, owner muse_tp10) | - | - | board - | PR - | disp - | reg 0
TASK-FRG-035 | Forge: ship the tool the highest-priority stuck task is blocked on (or next self-upgrade slice) (board state IN_PROGRESS, owner muse_18) | - | - | board - | PR - | disp - | reg 0
TASK-FRG-039 | Forge: /v1/task/execute route - Leg B next attempt (follow-up FRG-036) (board state CLAIMED, owner muse_19) | - | - | board - | PR - | disp - | reg 0
TASK-FOR-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-WF-008 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-WF-009 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-WF-010 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-FRG-004 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-FRG-013 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-FRG-014 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-FRG-015 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-FRG-016 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-FRG-021 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FRG-024 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FRG-026 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FRG-027 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FRG-032 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FRG-033 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-SEC-006 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FRG-044 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P11-11 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-03 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-124 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-152 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-456 | - | - | - | board AVAILABLE | PR - | disp - | reg 0
TASK-FUT-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-FUT-006 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-FUT-011 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-FUT-010 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-FUT-02 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-FUT-005 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-FUT-008 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-FUT-012 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-DB-006 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FUT-058 | - | - | - | board CLAIMED | PR - | disp - | reg 0
TASK-P17-02 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-REL-172 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-INF-CANON-01 | Inference Gemini ~9k-token completion timing + routing-deadline evidence — the one canonical verification | - | - | board - | PR - | disp - | reg 0
TASK-INF-CANON-02 | Inference provider failover drill under simulated outage — the one canonical verification | - | - | board - | PR - | disp - | reg 0
TASK-INF-CANON-03 | Inference adaptive-routing live audit — the one canonical verification | - | - | board - | PR - | disp - | reg 0
TASK-INF-013 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-INF-014 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-INF-015 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-INF-016 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-WF-015-INFERENCE-001 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-INF-001 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-INF-002 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-WF-007 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-INF-003-W5 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-INF-005 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-INF-03 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-INF-04 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-INF-05 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-INF-06 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-INF-009 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-INF-008 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-INF-006 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-INF-01 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-INF-049 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-REL-167 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-14 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-15 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-27 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-03-FIX | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-COR-CANON-01 | Cortex post-#1054 escalation behaviour — the one canonical verification (escalation ratio: fires vs messages actually sent, 48h live logs) | - | - | board - | PR - | disp - | reg 0
TASK-COR-009 | - | - | - | board CLOSED | PR - | disp - | reg 0
TASK-CTX-009 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-CTX-001 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P11-14 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-REL-161 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P13-01 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P13-12 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P14-10 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-030 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-COR-010 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-COR-011 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-COR-012 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-COR-013 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-VYR-066 | - | - | - | board CLOSED | PR - | disp - | reg 0
TASK-VYR-081 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-VYR-014 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-VYR-019 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-VYR-020 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-VYR-015 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-VYR-018 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-VYR-005 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-VYR-010 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-VYR-017 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-VYR-021 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-VYR-022 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-VYR-063 | - | - | - | board CLOSED | PR - | disp - | reg 0
TASK-VYR-056 | - | - | - | board CLOSED | PR - | disp - | reg 0
TASK-P19-09 | - | - | - | board CLAIMED | PR - | disp - | reg 0
TASK-EARN-048 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-RATCHET-AGENT2 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-VYR-114 | - | - | - | board CLAIMED | PR - | disp - | reg 0
TASK-P22-334 | - | - | - | board CLAIMED | PR - | disp - | reg 0
TASK-VYR-113 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-VYR-115 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-403 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-VYR-059 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-VYR-061 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-VYR-067 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-VYR-070-FIX-01 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-VYR-072-FIX-01 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-VYR-079 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-VYR-077 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-VYR-001 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P10-04 | - | - | - | board CLAIMED | PR - | disp - | reg 0
TASK-P10-05 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-VYR-107 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P11-13 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P12-06 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FRD-046 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-IG-FRD-010-RETEST-01 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-INTENT-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-DEPLOY-GAP-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-RUNTIME-AUDIT-002 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-DISPATCH-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-CORE-003 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-JARVIS-M1 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-ORCH-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-ORCH-002 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-API-002 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-UI-002 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-TZ-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-VOI-001 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-PERSONA-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-BRAIN-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-UI-003 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-ORCH-005 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-ORCH-007 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-ORCH-009 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-BATCH6-AGENT2 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-HERMETIC-AGENT2 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-ZEROFAIL-AGENT2 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-WF-004 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-WF-005 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-CI-F821-MAIN | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-REL-006 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-FRD-005 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-IG-WEB-01 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-WEB-02 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-WEB-04 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-IG-WEB-05 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-WEB-06 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-WEB-07 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-IG-WEB-08 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-IG-FRD-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-VOI-015 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-FRD-023 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-VOI-019 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-WEB-003 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-FRD-024 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-FRD-027 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-FRD-026 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-FRD-048 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-FRD-049 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FRD-059 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FRD-062 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-WEB-008 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-IG2-FRD-01-ACTIVATE-01 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-IG2-FRD-02-ACTIVATE-01 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-IG-FRD-001-FIX-01 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-IG-FRD-003-FIX-01 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FRD-065 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FRD-067 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-054 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-060 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FRD-069 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-FRD-070 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-P12-08 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-RATE-LIMIT-POLL-90S | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P18-01 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P18-02 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P18-03 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P18-04 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P18-05 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-VOI-SPEAKER-ID | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-04 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-09 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-446 | - | - | - | board CLAIMED | PR - | disp - | reg 0
TASK-P22-461 | - | - | - | board AVAILABLE | PR - | disp - | reg 0
TASK-OBS-001 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-OBS-004 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-SEC-002 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-CI-002 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-OPS-002 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-P22-105 | REL-104 follow-up: live run of scripts/live_probe.py against the live gateway (board state CLAIMED) | - | - | board - | PR - | disp - | reg 0
TASK-P22-459 | REL: CI test selection (pytest-testmon on PR path) (board state AVAILABLE) | - | - | board - | PR - | disp - | reg 0
TASK-REL-129 | Reliability: REL-125 post-merge confirmation - path-filtered CI jobs + per-job durations live on main (board state MERGED) | - | - | board - | PR - | disp - | reg 0
TASK-REL-133 | Reliability: board validator evidence gate - terminal flips rejected unless the record carries all five evidence keys; new records rejected without live_proof_route (board state MERGED) | - | - | board - | PR - | disp - | reg 0
TASK-REL-157 | Reliability: flaky-test quarantine list maintenance + expiry watch (sequel of REL-142) (board state MERGED) | - | - | board - | PR - | disp - | reg 0
TASK-REL-109 | CI: test-collection canary proof run 3 (follow-up REL-068/REL-072) (board state MERGED) | - | - | board - | PR - | disp - | reg 0
TASK-REL-132 | Reliability: S2 disk-full guard - disk-usage alert + cleanup runbook so the 2026-11-28 100 percent full state cannot recur silently (board state MERGED) | - | - | board - | PR - | disp - | reg 0
TASK-REL-095 | Reliability: backup restore re-drill run 2 - prove JSON/CLOB fidelity on a fresh backup (board state MERGED) | - | - | board - | PR - | disp - | reg 0
TASK-P22-145 | Integration: united end-to-end run 10 (board state BLOCKED) | - | - | board - | PR - | disp - | reg 0
TASK-P22-234 | VOI-027: calm-window acceptance run 49 (board state AVAILABLE) | - | - | board - | PR - | disp - | reg 0
TASK-P22-383 | Build the worker-run dispatch channel (M5 chat-workflow live run + full trace) (board state MERGED) | - | - | board - | PR - | disp - | reg 0
TASK-P22-05 | REL: re-verification sweep of stale-unverified milestone claims (PLAN section 2 rule) (board state MERGED) | - | - | board - | PR - | disp - | reg 0
TASK-OBS-005 | Fleet CD cannot heal a checkout parked on a non-main branch: assert main-branch state before fast-forward (the OBS-004 watchdog stays alert-only) (board state IN_REVIEW) | - | - | board - | PR - | disp - | reg 0
TASK-OPS-005 | Ops: Oracle sniper - capacity-gate watch, next allocation window attempt + policy evidence (sequel of OPS-003) (board state MERGED) | - | - | board - | PR - | disp - | reg 0
TASK-REL-143 | Reliability: run_workspace_test whole-repo collection failure - scope the tool or provision DATABASE_URL so the bridge tool run goes green (board state MERGED) | - | - | board - | PR - | disp - | reg 0
TASK-WEB-009 | WEB: live re-probe of the showcase billboard hidden-tab freeze after deploy (follow-up WEB-004-FIX-01) (board state BLOCKED) | - | - | board - | PR - | disp - | reg 0
TASK-EARN-077 | Earning: Contra portfolio sample 2 + Fiverr gig copy refresh (free-only) (board state MERGED) | - | - | board - | PR - | disp - | reg 0
TASK-P16-10 | EARN-OPS build-out: live Payhip/Gumroad views-to-clicks-to-orders measurement (board state MERGED) | - | - | board - | PR - | disp - | reg 0
TASK-EARN-079 | Earning: Shutterstock Contributor first batch - 10 stock designs, title + keyword copy, upload pack (free-only) (board state MERGED) | - | - | board - | PR - | disp - | reg 0
TASK-EARN-074 | Earning: Mercor application lane - India-direct expert-work platform, profile pack + first application (free-only) (board state IN_REVIEW) | - | - | board - | PR - | disp - | reg 0
TASK-P22-336 | EARN: publish prepared traffic drafts (Pinterest Set A, Quora, Medium) (board state BLOCKED) | - | - | board - | PR - | disp - | reg 0
TASK-EARN-056 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-057 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-058 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-059 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-SEC-004 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-MIRROR-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-OBS-002 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-REL-004 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-REL-135 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-REL-137 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-REL-158 | - | - | - | board MERGED | PR - | disp - | reg 0
