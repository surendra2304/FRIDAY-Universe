# Dual-review brief index — ALL records (one brief per record, file order)
Source: UNIVERSAL_TASKS.yaml | sha256: 9355d16d2fb20c852b6cf2be8bf9ff39bb9f2a0342ea0310a3489d3428eee68d | records: 2012 | generated: 2026-12-06 08:48 IST
Brief format: <task_id> | <title> | <priority> | <assigned_worker> | board <source_board_state> | PR <n or -> | disp <record_disposition> | reg <blocked_source_register entry count>
Record = a task_id dict in a 'records:' list (plus the 2 full follow_up_tasks records in batch_1a). Cross-reference stubs (successors, members_*, dependencies, exempt-pack entries, filed_separately / extra_verified_records stubs) are NOT records and are excluded — see appendix B.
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
TASK-REL-159 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-REL-166 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-38 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-387 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-LAP-002 | - | - | - | board CLAIMED | PR - | disp - | reg 0
TASK-LAP-004 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-ANNA | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-050 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-OBS-021 | - | - | - | board CLOSED | PR - | disp - | reg 0
TASK-OBS-022 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-DOC-SYNC-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-REGISTRY-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-CI-SECRETSCAN-002 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-REL-115 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P11-19 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P21-10 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-STR-CANON-01 | Stratex post-reconciliation live ledger verification — the one canonical check | - | - | board - | PR - | disp - | reg 0
TASK-STR-CANON-02 | Stratex self-experimentation trial progression, load-gate handling and polling cadence — the one canonical verification | - | - | board - | PR - | disp - | reg 0
STR-F3-RESEARCH-CLOSED | Family 3 — strategy R&D, backtest studies, indicator evaluations & corpus/repo research (no canonical production task) | - | - | board - | PR - | disp - | reg 0
STR-F4-OANDA-CLOSE-DEAD | Family 4 — retired OANDA venue records (never recreated) | - | - | board - | PR - | disp - | reg 0
TASK-STR-CANON-03 | Stratex decl_0044 fresh-fill ledger proof — the one canonical verification | - | - | board - | PR - | disp - | reg 0
TASK-TRUST-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-STRATEX-PORTFOLIO-002 | - | - | - | board CLOSED | PR - | disp - | reg 0
TASK-NOTIF-001 | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-STRATEX-PROFIT-GOVERNOR | - | - | - | board DEPLOYED | PR - | disp - | reg 0
TASK-STR-RD-017 | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-STR-FWD-012 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-STR-FWD-015 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-STR-RD-019-FIX | - | - | - | board IN_PROGRESS | PR - | disp - | reg 0
TASK-STR-DISC-004-FIX | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-STR-FWD-017 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-STR-FWD-016 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-STR-FWD-021 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-STR-FWD-022 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-STR-EXP-001 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-STR-EXP-002 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-STR-FWD-024 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-STR-FWD-025 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-REL-053 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-STR-FWD-026 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-DB-001 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-DB-004 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-IG2-WEB-04-FIX-01 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-STR-107 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-STR-121 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-REL-003 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P10-01 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-REL-171 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-274 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-335 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-P22-337 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-REL-007 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-SAFETY-001 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-PHASE2-001 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-RETIRE-001 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-CLEANUP-001 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-CLEANUP-002 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-ANS-001 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-FWD-002 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-FWD-004 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-RD-013 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-RD-007 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-RD-011 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-RD-012 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-RD-016 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-RD-014 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-IG-STR-06 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-REL-047 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-RD-006 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-FWD-007 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-IG2-STR-13 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-IG2-STR-14 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-FWD-009 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-RD-018 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-FWD-028 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-STR-094 | - | - | - | board VERIFIED | PR - | disp - | reg 0
TASK-EARN-056 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-057 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-058 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-059 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-067 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-072 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-078 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-075 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-074 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-EARN-076 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-001 | - | - | - | board CLOSED | PR - | disp - | reg 0
TASK-EARN-003 | - | - | - | board CLOSED | PR - | disp - | reg 0
TASK-EARN-032 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-040 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-041 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-043 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-044 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-046 | - | - | - | board CLOSED | PR - | disp - | reg 0
TASK-EARN-047 | - | - | - | board CLOSED | PR - | disp - | reg 0
TASK-EARN-077 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-015 | - | - | - | board CLAIMED | PR - | disp - | reg 0
TASK-EARN-030 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-035 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-037 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-038 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-039 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-042 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-045 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-049 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-073 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-EARN-022 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-064 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-070 | - | - | - | board IN_REVIEW | PR - | disp - | reg 0
TASK-EARN-020 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-033 | - | - | - | board CLOSED | PR - | disp - | reg 0
TASK-EARN-051 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-052 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-063 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-068 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-079 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-017 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-021 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-053 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-EARN-061 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-069 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-071 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-062 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-026 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-019 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-055 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-EARN-050 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-EARN-005 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-EARN-024 | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-EARN-065 | - | - | - | board BLOCKED | PR - | disp - | reg 0
TASK-EARN-066 | - | - | - | board CLAIMED | PR - | disp - | reg 0
TASK-EARN-ANNA | - | - | - | board MERGED | PR - | disp - | reg 0
TASK-STR-126 | Stratex venue-governed ledger reconciliation — merge the diverged Oracle Server 1 and Stratex-Server fill ledgers under Binance venue ground truth, repair the zero-booking defect figures, and install the single-daemon guard (container) | - | - | board - | PR - | disp - | reg 0
TASK-STR-126-A | STR-126 sequence A — reconciliation preconditions and freeze (AC-01 + AC-02) | - | - | board - | PR - | disp - | reg 0
TASK-STR-126-B | STR-126 sequence B — venue ground-truth build (AC-03) | - | - | board - | PR - | disp - | reg 0
TASK-STR-126-C1 | STR-126 sequence C1 — canonical reconstruction and staging validation (AC-04 staging half) | - | - | board - | PR - | disp - | reg 0
TASK-STR-126-C2 | STR-126 sequence C2 — controlled canonical promotion (AC-04 promotion half) | - | - | board - | PR - | disp - | reg 0
TASK-STR-126-D1 | STR-126 sequence D1 — independent accounting and position reconciliation (AC-05) | - | - | board - | PR - | disp - | reg 0
TASK-STR-126-D2 | STR-126 sequence D2 — permanent single-host safeguards and production verification (AC-06 + AC-01 re-verification) | - | - | board - | PR - | disp - | reg 0
TASK-STR-126-C | STR-126 sequence C — ledger merge under venue truth (AC-04) | - | - | board - | PR - | disp - | reg 0
TASK-STR-126-D | STR-126 sequence D — re-filed P&L, archive and single-daemon guard (AC-05 + AC-06) | - | - | board - | PR - | disp - | reg 0
TASK-FUT-006 | Futuris — Live Resolved-Forecast Scoring and Rolling Empirical Calibration | P2 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INT-015 | IntelX — Canonical Big-Break Instant Alerts, Digest Routing and End-to-End Suppression | P2 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-VYR-114 | VyralX — Production Subtitle-Only Short Render and Clean Publication from an Edited Source | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-P22-401 | Forge — Execute One Real Self-Upgrade on Its Own Codebase and Prove the Deployed Behaviour Change | P2 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRG-035 | Forge — Identify and Resolve One Concrete Highest-Priority Tool Blocker for Another Agent | P2 | - | board - | PR - | disp OWNER_DECISION_REQUIRED | reg 0
TASK-FRG-039 | Forge — Canonical Real /v1/task/execute Completion and Truthful Result Contract | P2 | - | board - | PR - | disp OWNER_DECISION_REQUIRED | reg 0
TASK-VOI-001 | FRIDAY — Owner-Accepted Live English/Telugu Voice Conversation, Understanding and Action | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-006 | FRIDAY — Sustained Production Voice/Chat Reliability, Bounded Latency and Oracle Duplicate Isolation | P0 | - | board - | PR - | disp OWNER_DECISION_REQUIRED | reg 0
TASK-MEM-CANON-01 | Prove Memora three-section persistence, isolation and promotion | - | - | board - | PR - | disp - | reg 0
TASK-MEM-CANON-02 | Prove FRIDAY–Inference–Memora–IntelX timed end-to-end execution | - | - | board - | PR - | disp - | reg 0
TASK-MEM-CANON-03 | Prove automatic learning promotion without fabricated or lost lessons | - | - | board - | PR - | disp - | reg 0
TASK-MEM-CANON-04 | Prove agents retrieve and adopt universal memory during real work | - | - | board - | PR - | disp - | reg 0
TASK-SEN-CANON-01 | Prove Sentinel single-fire risk decisions and Telegram approval delivery | - | - | board - | PR - | disp - | reg 0
TASK-SEN-CANON-02 | Prove Sentinel startup integrity checks and backup-manifest verification | - | - | board - | PR - | disp - | reg 0
TASK-INF-CANON-01 | Prove Inference routes a roughly 9,000-token input prompt past the 7,000-token Groq guard to Gemini within deadline | - | - | board - | PR - | disp - | reg 0
TASK-INF-CANON-02 | Prove clean Inference provider failover under simulated upstream outage | - | - | board - | PR - | disp - | reg 0
TASK-INF-CANON-03 | Prove adaptive quality-versus-speed model routing | - | - | board - | PR - | disp - | reg 0
TASK-COR-CANON-01 | Prove Cortex 48-hour escalation accuracy against messages sent | - | - | board - | PR - | disp - | reg 0
TASK-STR-CANON-01 | Prove Stratex demo ledger reconciles against live venue execution state | - | - | board - | PR - | disp - | reg 0
TASK-STR-CANON-02 | Prove safe Stratex self-experimentation and load-gate enforcement | - | - | board - | PR - | disp - | reg 0
TASK-STR-CANON-03 | Prove fresh decl_0044 ensemble entry-to-close-to-ledger execution | - | - | board - | PR - | disp - | reg 0
TASK-OBS-001 | Prove six-host crash-loop and health-failure detection with actionable alerts | - | - | board - | PR - | disp - | reg 0
TASK-OBS-004 | Prove continuous deploy-versus-HEAD drift detection across all six hosts | - | - | board - | PR - | disp - | reg 0
TASK-B1C17-MEM-01 | Cross-host durable memory write and deletion foundation | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-MEM-02 | Forget correctness, duplicate twins and genuine ambiguity | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-MEM-03 | Memora credential boundary and client-key resolution sweep | P0 | - | board - | PR - | disp SUPERSEDED_BY_SPLIT | reg 0
TASK-B1C17-MEM-03A | Memora credential boundary and client-key resolution sweep — Part A (MEM-005-R1) | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-MEM-03B | Memora credential boundary and client-key resolution sweep — Part B (MEM-005-R2) | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-MEM-04 | Provenance re-signing CLI safe dry-run | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-MEM-05 | Memora resident working set and non-blocking consolidation | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-INF-01 | Genuine test generation and Forge BLOCKED deferral | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-INF-02 | Verified catalogue selection and Groq context guard | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-INF-03 | Quota ledger accuracy, persistence and enforcement | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-SEN-01 | Sentinel security honesty, dual mounts and live readiness | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-SEN-02 | Positive Telegram approval dispatch | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-SEN-03 | Operations AlertEngine and AssessmentScheduler dispatch | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-INT-01 | One complete research, synthesis, storage and verification sweep | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-INT-02 | Threat-intelligence and OSINT router honesty | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-INT-03 | Standing research-watch operation and persistent deduplication | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-FUT-01 | Forecast honesty, calibration, accuracy and Oracle JSON persistence | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-VYR-01 | Honest computed metrics across VyralX and Cortex | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-VYR-02 | FRIDAY free-text delegation to the current file-based VyralX | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-COR-01 | A/B statistical correctness and FRIDAY delegation | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B1C17-COR-02 | One folded controlled Cortex budget-breach drill | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-DB-006-R1 | Futuris: create and restore-verify a fresh parquet snapshot backup on IntelX-Server | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-P17-02-R1 | Futuris: resolve the frozen synthetic single-series cohort and verify persisted scoring state | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-172-R1 | Futuris/IntelX: verify functional host endpoints and restore Cortex peer routing | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-WF-015-MEM-R1 | Memora leg of the unified owner workflow | P1 | - | board IN_PROGRESS | PR - | disp OWNER_DECISION_REQUIRED | reg 0
TASK-BRAIN-002-R1 | Identity and brain-memory continuity across chat and voice | P1 | - | board DEPLOYED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-F821-SWEEP-AGENT2-R1 | Memora F821 gate plus deployed memory operation | P1 | - | board DEPLOYED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-MEM-005-W5-R1 | Cross-agent memory access matrix after credential remediation | P1 | - | board IN_REVIEW | PR - | disp ACTIVE_RECREATE | reg 0
TASK-MEM-008-R1 | Memora production write-path audit | P1 | - | board DEPLOYED | PR - | disp OWNER_DECISION_REQUIRED | reg 0
TASK-IG-WEB-03-R1 | Memory Galaxy browser data contract | P1 | - | board DEPLOYED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-MEM-017-R1 | Three consecutive cross-session recall runs | P1 | - | board BLOCKED | PR - | disp ACTIVE_RECREATE | reg 0
TASK-MEM-005 | - | - | - | board DEPLOYED | PR - | disp CLOSE_SUPERSEDED | reg 0
TASK-P11-20 | - | - | - | board MERGED | PR - | disp BLOCKED_SOURCE | reg 0
TASK-P19-22 | - | - | - | board MERGED | PR - | disp MERGE_DUPLICATE | reg 0
TASK-P22-10 | - | - | - | board MERGED | PR - | disp CLOSE_SUPERSEDED | reg 0
TASK-P22-01 | - | - | - | board MERGED | PR - | disp CLOSE_SUPERSEDED | reg 0
TASK-P22-317 | - | - | - | board MERGED | PR - | disp BLOCKED_SOURCE | reg 0
TASK-INF-013 | Preserve caller token budgets for model="auto" | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-014 | Let uvicorn own graceful SIGTERM shutdown | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-015 | Support both Gemini Flash-Lite model IDs | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-016 | Enforce the 2026-11-18 adaptive routing policy | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-WF-015-INFERENCE-001 | Verify the Inference workflow contract on real multi-step execution | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-001 | Prove reliable core chat and completion execution | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-002 | Handle real provider errors, rate limits and fallback safely | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-WF-007 | Verify the WF-007 workflow end-to-end through Inference | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-003-W5 | Verify Wave 5 routing and completion under approved live load | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-005 | Enforce token, budget and context bounds | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-IG-INF-03 | Integrate IG-INF-03 into live Inference | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-IG-INF-04 | Integrate IG-INF-04 with truthful output semantics | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-IG-INF-05 | Integrate IG-INF-05 in live operation | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-IG-INF-06 | Integrate IG-INF-06 without degrading reliability | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-009 | Apply the INF-009 routing/execution rule deterministically | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-008 | Prove the INF-008 reliability/routing requirement live | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-006 | Prove the INF-006 routing/execution requirement live | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-IG-INF-01 | Implement IG-INF-01 cleanly on live Inference | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-049 | Fulfil INF-049 in live operation | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-167 | Resolve the REL-167 reliability issue on live Inference | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-P22-14 | Complete the P22-14 slice on live Inference | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-P22-15 | Complete the P22-15 slice on live Inference | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-P22-27 | Complete the P22-27 slice on live Inference | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-P22-03-FIX | Fix the P22-03 dependent-flow failure on live Inference | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-011-CERTIFY-R1 | Shared HTTP pool cross-loop failure + delegate READY parking | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-019-CERTIFY-R1 | Task-status truthfulness across all modes | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-028-CERTIFY-R1 | Synthesis escaping: real newlines, not literal \n | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRG-012-CERTIFY-R1 | DAG drain: CLOB bind corruption + silent empty-graph fake-complete | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRG-011-CERTIFY-R1 | Authoritative verdict derivation/stamping invariant ONLY (narrowed) | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-WF-011-CERTIFY-R1 | Real source-backed debugger repair with immutable tests (owner arena_engineering_01) | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-WF-012-CERTIFY-R1 | Truthful artifact-path / test-exit reporting (owner arena_engineering_01) | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-WF-013-CERTIFY-R1 | Portable source-backed repair without weakening test logic (owner arena_engineering_01) | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-WF-014-CERTIFY-R1 | Receipt-to-byte binding (owner arena_engineering_01) | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRG-003-CERTIFY-R1 | Build reliability round 2: 5-goal battery, grounded synthesis, impersonation guard, unparseable-module regeneration (partially narrowed) | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRG-010-CERTIFY-R1 | Module-completeness gate, create-route healing, honest FAILED (widened; SEQUENCED) | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-013-CERTIFY-R1 | Oracle 23ai native vector search + /health readiness underpin three-section recall | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-015-CERTIFY-R1 | Alembic logging preservation + event_log.cloud_synced schema integrity | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-024-CERTIFY-R1 | Hybrid RRF graph-boost damping governs three-section search ranking | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-MEM-005-R3-CERTIFY-R1 | One-time futuris / sentinel / cortex Agent rows exist in Oracle ADB (READ-ONLY row check) | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-IG2-MEM-01-CERTIFY-R1 | BM25 + /v1/capture/* loop; EPISODIC -> SEMANTIC promotion composes with three-section sweeps | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-IG2-MEM-02-CERTIFY-R1 | Procedural /v1/skills/* loop independent of three-section memory (P1 orthogonal, lower priority) | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-MEM-009-CERTIFY-R1 | Systemic deploy/boot Alembic migration guard on Oracle Server 1 | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-SEN-015-CERTIFY-R1 | OCI port hardening, rpcbind and stale S1 Swarm rules | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-SEN-017-CERTIFY-R1 | S2 stale Docker/Swarm UFW rules absent | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-SEN-010-CERTIFY-R1 | fleet-health-watcher liveness mode and timer spam fix | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-SEN-003-CERTIFY-R1 | Oracle FK-cascade hard-delete fix in Memora | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-052-CERTIFY-R1 | current-main CI validation after PR #871 | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-SEC-002-CERTIFY-R1 | one-time Git history secret-purge verification | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-TRUST-001 | Fail-closed trading guard and truthful read surfaces | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STRATEX-PORTFOLIO-002 | Breakout and mean-reversion engine pricing | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-NOTIF-001 | Telegram completion and report delivery | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STRATEX-PROFIT-GOVERNOR | Demo loss governor intervention | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-RD-017 | RD-009 s7 funding-carry forward paper simulation | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-FWD-012 | Per-strategy maximum stop override | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-FWD-015 | Independent daemon heartbeat pulse | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-RD-019-FIX | RD-019 missing-bars runner compatibility | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-DISC-004-FIX | DISC-004 pagination token correction | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-FWD-017 | Matched-close false-alert suppression | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-FWD-016 | Sleeve-versus-DOW timeframe confluence | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-FWD-021 | RD-014 two-tier overlay and drawdown brake | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-FWD-022 | Appendix-A walk-forward selection | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-EXP-001 | Self-experimentation slice 1: ledger, stream, counter and Memora | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-EXP-002 | Self-experimentation slice 2: eight PROVEN books in ensemble | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-FWD-024 | Panel-signal machinery and daemon ranking | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-FWD-025 | Resolution-independent forming-bar filter | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-053 | Pytest collection and Stratex suite execution | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-FWD-026 | Adopted position original entry timestamp restoration | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-DB-001 | MySQL HeatWave persistence read-back | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-DB-004 | Verifiable live-state backup and isolated restore | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-IG2-WEB-04-FIX-01 | Static asset and API root-path routing | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-107 | IG2-STR-09 live tax-export CSV population | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STR-121 | +77.74 historical discrepancy resolution | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-003 | Single-daemon operational continuity | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-P10-01 | Truthful capability report and 503 gating | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-171 | Consecutive-main test-stratex reliability | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-P22-274 | M12 circuit OPEN diagnosis and safe recovery | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-P22-335 | PR #3160 sticky-DEGRADED recovery verification | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-P22-337 | Preregistered decl_0045+ pipeline execution | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-SEN-009 | Sentinel startup self-check and backup-manifest verification (audit-FALSE — own evidence stated NOT deployed / NOT live-verified / NOT DONE behind alert | - | - | board - | PR - | disp - | reg 0
TASK-COR-009 | Cortex COR-009 logging/oversight behaviour under live traffic (audit-FALSE — logging never exercised by live traffic) | - | - | board - | PR - | disp - | reg 0
TASK-CORE-003 | Shared TaskRecordStore and task-tracking plumbing (audit-FALSE — unit tests against a double only) | - | - | board - | PR - | disp - | reg 0
TASK-VYR-061 | VyralX live render and publish/delivery verification (audit-FALSE — service-active + /health + file-hash only, zero live render/probe) | - | - | board - | PR - | disp - | reg 0
TASK-REL-009 | Sentinel live runtime gate enforcement (audit-FALSE — unit test only, no live probe) | - | - | board - | PR - | disp - | reg 0
TASK-SEN-014 | Sentinel live policy/approval gating (audit-FALSE — bare hygiene-sweep merge line, zero verification) | - | - | board - | PR - | disp - | reg 0
TASK-IG2-STR-19 | Stratex research/PR record (audit-FALSE — flipped VERIFIED while PR | - | - | board - | PR - | disp - | reg 0
TASK-STR-RD-001 | Stratex offline/research R&D record (audit-FALSE — empty evidence) | - | - | board - | PR - | disp - | reg 0
TASK-STR-RD-002 | Stratex offline/research R&D record (audit-FALSE — bare PR/issue pointer) | - | - | board - | PR - | disp - | reg 0
TASK-STR-RD-003 | Stratex offline/research R&D record (audit-FALSE — empty hygiene-sweep flip) | - | - | board - | PR - | disp - | reg 0
TASK-STR-RD-005 | Stratex offline/research R&D record (audit-FALSE — hygiene-sweep flip) | - | - | board - | PR - | disp - | reg 0
TASK-STR-BT-001 | Stratex offline/historical backtest record (audit-FALSE — backfilled git-log check only) | - | - | board - | PR - | disp - | reg 0
TASK-UI-MINIMAL-001 | FRIDAY minimal Console UI (audit-FALSE — local static-serve-only proof) | - | - | board - | PR - | disp - | reg 0
TASK-ORCH-003 | FRIDAY orchestration record (audit-FALSE — /status 200 + 401 check only) | - | - | board - | PR - | disp - | reg 0
TASK-FRD-002 | FRIDAY tool-sweep claim (audit-FALSE — claimed 90 tools exercised live with ~22 probes only) | - | - | board - | PR - | disp - | reg 0
TASK-FRD-001 | FRIDAY record (audit-FALSE — 2-sentence summary only) | - | - | board - | PR - | disp - | reg 0
TASK-SEN-009-R1 | Prove recurring Sentinel ledger backup and restore it to isolated Oracle scratch | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-COR-009-R1 | Prove production /v1/task/execute rejection logging and request correlation | P2 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-CORE-003-R1 | Prove one production task ID across router, peer dispatch, receipt and status | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-VYR-061-R1 | Prove deployed best-take gate on clean and blank renders | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-REL-009-R1 | Prove FRIDAY's complete builtin tool set works in a real Gemini tool call | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-SEN-014-R1 | Prove live FRIDAY memory retrieval runs without ChromaDB installed or imported | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-PRB-001 | Shared probe runner (probe-as-code) for the VER-TTL suite | - | - | board - | PR - | disp - | reg 0
TASK-VER-TTL-000 | - | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 1
TASK-VER-TTL-001 | - | P0 | - | board - | PR - | disp - | reg 1
TASK-VER-TTL-002 | - | P0 | - | board - | PR - | disp - | reg 1
TASK-VER-TTL-004 | - | P0 | - | board - | PR - | disp - | reg 3
TASK-VER-TTL-003 | - | P0 | - | board - | PR - | disp - | reg 1
TASK-VER-TTL-005 | - | P0 | - | board - | PR - | disp - | reg 4
TASK-VYR-CFG-001 | VyralX-Server subtitle configuration recovery — governing values for the live subtitle lane (probes P4-P9) | - | - | board - | PR - | disp - | reg 0
TASK-TRUST-001 | Fail-closed trading guard and truthful read surfaces | P0 | - | board - | PR - | disp - | reg 0
TASK-STR-FWD-012 | Per-strategy maximum stop override | P0 | - | board - | PR - | disp - | reg 0
TASK-STR-FWD-015 | Independent daemon heartbeat pulse | P0 | - | board - | PR - | disp - | reg 0
TASK-STR-FWD-016 | Sleeve-versus-DOW timeframe confluence | P0 | - | board - | PR - | disp - | reg 0
TASK-STR-FWD-024 | Panel-signal machinery and daemon ranking | P0 | - | board - | PR - | disp - | reg 0
TASK-STR-FWD-025 | Resolution-independent forming-bar filter | P0 | - | board - | PR - | disp - | reg 0
TASK-DB-004 | Verifiable live-state backup and isolated restore | P0 | - | board - | PR - | disp - | reg 0
TASK-IG2-WEB-04-FIX-01 | Static asset and API root-path routing | P0 | - | board - | PR - | disp - | reg 0
TASK-P10-01 | Truthful capability report and 503 gating | P0 | - | board - | PR - | disp - | reg 0
TASK-P22-335 | PR #3160 sticky-DEGRADED recovery verification | P0 | - | board - | PR - | disp - | reg 0
TASK-STA-002 | Trading-Liveness Proof | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-DEP-STA-002A | Test-Scoped Liveness Thresholds and Trailing-24h Report Trigger | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-DEP-STA-002B | Heartbeat-Preserving Zero-Order Injection Switch | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-STA-001A | Position-Age Sentinel (Read-Only) | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-DEP-STA-001A | Test-Scoped Sentinel Overrides and Exit-Prefix Fixture | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
CORTEX-CALL-001 | Tenant-Bound Inbound Session | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
CRM-004 | One Tenant-Scoped Outcome Record Per Call | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
FRG-NEXT-001 | Cross-Agent Tool-Build Lifecycle With Requester Demonstration | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
FRG-NEXT-002 | Public Product Build Slice | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
INTENT-002 | Speech to Structured Intent With Clarification/Escalation | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
RESOLVE-003 | Exactly-Once Resolution or Escalation | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
STRATEX-VAL-001 | Historical Backtest Harness and Cost-Adjusted Strategy Evaluation | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
STRATEX-VAL-002 | Continuous Binance Demo Forward Test and Operational Proof | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
STRATEX-VAL-003 | Strategy Failure Detection, Kill Rules and Retirement Governance | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-A-CALLER-MIGRATION-001 | Migrate Every Deployed Stratex Order-Submitting Caller to TASK A Authorization | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-A-STRATEX-CENTRAL-RISK-001 | Central Risk Engine and Mandatory Order-Control Enforcement (TASK A) | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B-1D | Turtle Provenance Baseline — Source System Reconstruction on Daily Spot (Parent, Pre-Split) | - | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B-1D1 | Turtle Provenance Baseline Part 1 — Spot Data, Shared Engine, Classic System 1 | - | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B-1D2 | Turtle Provenance Baseline Part 2 — System 2, Reversed-Skip Diagnostic, Claim Verdicts | - | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B-CORE | TASK B Core — Pure 4H Turtle System 1 Logic | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B-INTEGRATION | TASK B Integration — TASK A Authorization, Execution and Demo Deployment Proof | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B-STRATEX-TURTLE-DONCHIAN | Turtle Donchian 4H House Variant Implementation (TASK B) | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-B0-STRATEX-DONCHIAN-PIPELINE-SMOKE-001 | Modified Close-Only Donchian 1H Pipeline Smoke Test (TASK B0, House Spec) | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-C-STRATEX-DOUBLE-VWAP | Double VWAP Retest — Research and Specify a Reproducible Short-Side Strategy (TASK C) | P2 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-CI-003 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-COR-CRM-LIVE-01 | BLOCKED_SOURCE | P2 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-COR-VOICE-AGENT-LIVE-01 | BLOCKED_SOURCE | P2 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-D-STRATEX-BOLLINGER-RSI | Bollinger Squeeze + RSI — Research and Formalize Breakout Plus Multi-Bar RSI Regime Strategy (TASK D) | P3 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-DB-013 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-FRD-019 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FRD-020 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 10
TASK-FRD-022 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FRD-043 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FRD-063 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-FRD-064 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FRD-066 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FRD-068 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FRD-OOM-001 | FRIDAY OOM recovery | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 6
TASK-FRI-APPROVAL-004 | Approval Handling — Exact-Action Telegram Binding | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRI-DELEGATION-003 | Delegation Round-Trip | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRI-SPOKEN-RESULT-005 | Spoken-Result Fidelity | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRI-VOICE-RECALL-002 | Voice Recall Correctness | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FRI-VOICE-SESSION-001 | Voice Session Continuity | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FTA-001 | Weekly Venue-Reconciled Scorecard (Ensemble Forward Test) | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FTA-002 | Behaviour-Drift Monitor (Ensemble Forward Test) | - | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FUT-017 | Futuris: standing accuracy scoring + fit-cost cap (POOL 8). | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-018 | Futuris: forecast quality - verify the last 3 scheduler cycles produced real forecasts and score the oldest unscored forecasts against outcomes. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-01A | Certify Futuris scheduled forecast production and persistence: each scheduled cycle creates and stores forecasts with resolution dates | P2 | - | board BLOCKED_SOURCE: current board state of the parent record was not supplied | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FUT-01B | Certify Futuris scoring integrity: matured forecasts are scored against real outcomes and accuracy figures use only scored forecasts | P2 | - | board BLOCKED_SOURCE: current board state of the parent record was not supplied | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FUT-028 | Futuris: forecast accuracy scoring run 3 - score the next unscored forecast cohort. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 7
TASK-FUT-038 | Futuris: forecast accuracy scoring run 9 - score oldest unscored forecasts + verify scheduler cycles. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 7
TASK-FUT-039 | Futuris: forecast accuracy scoring run 8 (follow-up FUT-035 run 7). | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 7
TASK-FUT-040 | Futuris: forecast accuracy scoring run 9 (follow-up FUT-039 run 8). | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 7
TASK-FUT-041 | Futuris: forecast quality - score the oldest unscored forecasts against outcomes and file accuracy evidence. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 7
TASK-FUT-042 | Futuris: forecast accuracy scoring run 10 - score the next unscored forecasts + verify scheduler cycles (follow-up FUT-038 run 9). | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 7
TASK-FUT-043 | Futuris: live-class forecast interval coverage - fix the standing 0.0 coverage_90 on friday:fleet:forecast_demand_24h. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 7
TASK-FUT-044 | Futuris: forecast quality - score the oldest unscored forecasts against outcomes. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-045 | Futuris: forecast quality - score the next unscored batch + fit-cost cap check. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-046 | Futuris: forecast quality - score the following unscored batch + fit-cost cap check. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 7
TASK-FUT-047 | Futuris: forecast quality - score the next unscored batch after FUT-046 + fit-cost cap check. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 7
TASK-FUT-048 | Futuris: fix calibration-sweep ORA-02291 crash aborting Brier metrics + evaluation-run recording. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-049 | Futuris: forecast quality - score the next unscored batch after FUT-047 + fit-cost cap check. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 7
TASK-FUT-050 | Futuris: forecast quality - score the next unscored batch after FUT-047 + fit-cost cap check. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 7
TASK-FUT-051 | Futuris: forecast quality - score the next unscored batch after FUT-049 + scheduler-cycle health check. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-052 | Futuris: forecast fit-cost cap enforcement on the standing accuracy scorer (sequel of FUT-017). | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-053 | Futuris: forecast quality - score the next unscored batch after FUT-050 + fit-cost cap check. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-054 | Futuris: forecast quality - score the next unscored batch after FUT-053 (chain continues). | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-055 | Futuris: forecast quality - score the next unscored batch after FUT-054 (chain continues). | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-056 | Futuris: forecast quality - score the next unscored batch after FUT-055 (chain continues). | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-057 | Futuris: forecast quality sequel - verify latest 3 scheduler cycles + score oldest unscored (FUT-018 sequel, POOL 7 vi). | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-059 | Futuris: forecast accuracy scoring cycle 2 (sequel of FUT-057/058). | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-060 | Futuris: forecast accuracy scoring cycle 3 (sequel of FUT-059). | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-FUT-061 | Futuris: create and restore-verify a fresh parquet snapshot backup on IntelX-Server | P2 | - | board BLOCKED_SOURCE — see problem/lineage notes in source (value as given in design body) | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FUT-062 | Futuris: resolve the frozen synthetic single-series cohort and verify persisted scoring state | P2 | - | board BLOCKED_SOURCE — see problem/lineage notes in source (value as given in design body) | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FUT-063 | Futuris/IntelX: verify functional host endpoints and restore Cortex peer routing | P2 | - | board BLOCKED_SOURCE — see problem/lineage notes in source (value as given in design body) | PR - | disp ACTIVE_RECREATE | reg 0
TASK-IG-STR-01 | BLOCKED_SOURCE | P0 | - | board DEPLOYED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-IG-STR-02 | BLOCKED_SOURCE | P0 | - | board DEPLOYED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-IG-STR-03 | BLOCKED_SOURCE | P0 | - | board DEPLOYED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-IG-STR-04 | BLOCKED_SOURCE | P0 | - | board DEPLOYED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-IG-STR-05 | BLOCKED_SOURCE | P0 | - | board DEPLOYED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-IG-STR-07 | BLOCKED_SOURCE | P0 | - | board DEPLOYED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-IG-STR-09 | BLOCKED_SOURCE | P0 | - | board DEPLOYED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-IG-STR-11 | BLOCKED_SOURCE | P0 | - | board DEPLOYED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-IG-STR-12 | BLOCKED_SOURCE | P0 | - | board DEPLOYED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-INF-023 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INF-044 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INF-047 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INF-048 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INF-050 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INF-CONTRACT-001 | Versioned Task Contracts | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-EVALUATION-002 | Per-Class Evaluation Harness | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-EXPLANATION-004 | Deterministic Route Explanations | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-FALLBACK-003 | Provider Fallback With Contract Validation | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-LLM-001 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INF-LLM-002 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INF-NEW-001 | Inference workflow contract — real multi-step and tool-routed execution | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-NEW-002 | Inference core chat/completion serving with truthful provider attribution | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-NEW-003 | Inference Wave 5 routing and execution under live load | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INF-NEW-004 | Inference token, budget, and context bounds for long/heavy prompts | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INT-01A | Certify IntelX fast-lane live alert delivery end-to-end: real breaking-news event through detection to owner receipt | P2 | - | board BLOCKED_SOURCE: current board state of the parent record was not supplied | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INT-01B | Certify IntelX fast-lane negative controls: stale events, duplicate events, and engaged kill switch never alert the owner | P2 | - | board BLOCKED_SOURCE: current board state of the parent record was not supplied | PR - | disp ACTIVE_RECREATE | reg 0
TASK-INT-024 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-039 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-046-FIX-01 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-046 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-051 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-053 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-056 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-058 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-060 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-061 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-062 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-063 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-079 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-878 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-880 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INT-881 | BLOCKED_SOURCE | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-INTX-RECOVERY-001 | IntelX:8005 outage diagnosis and repair | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 7
TASK-LAP-006 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 11
TASK-MEM-026 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-027 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-028 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-035 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-036 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-037 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-038 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-039 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-040 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-041 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-042 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-043 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-044 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-045 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-046 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-047 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-048 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-049 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-050 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-051 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-052 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-053 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-055 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-057 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-MEM-PROMOTION-003 | Memory Promotion With Lineage | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-MEM-RETRIEVAL-002 | Retrieval-Boundary Enforcement | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-MEM-REVOCATION-004 | Memory Revocation Cascading to Descendants | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-MEM-SCHEMA-001 | Memory Schema — Visibility, Provenance, Versioning | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-OPS-003 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P10-02 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 12
TASK-P10-06 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P11-05 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P11-06 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P11-10 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P11-16 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P12-01 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P12-02 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P12-04 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P12-05 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P12-07 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P12-10 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P12-11 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P13-02 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp CLOSE_SUPERSEDED | reg 9
TASK-P13-04 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P13-05 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P13-06 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P13-07 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P13-08 | Futuris forecast accuracy scoring run 3 - last 3 scheduler cycles + oldest unscored forecasts. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P13-09 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P13-13 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P14-02 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P14-03 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P14-04 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P14-05 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P14-06 | Futuris forecast quality - score oldest unscored forecasts against outcomes. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P14-07 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P15-01 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P15-02 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P15-03 | Futuris OOM-kill: raise MemoryMax + restart + verify 3 clean hourly cycles. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P15-04 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P15-06 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P15-07 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P15-08 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P15-11 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P15-12 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P15-13 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P15-14 | Futuris: forecast accuracy scoring cycle 4 (sequel of FUT-060). | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P15-15 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P15-18 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P15-19 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P15-20 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P15-21 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P16-01 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P16-03 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P16-04 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P16-05 | Futuris: OOM-risk watch - 11:41+ cycles + RSS trend vs 512M MemoryMax. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P16-06 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P17-03 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P17-04 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P17-05 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P18-06 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P19-02 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P19-03 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P19-04 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P19-08 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P19-10 | Futuris: forecast accuracy scoring cycle 4. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P19-12 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P19-14 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P19-15 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P19-16 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P19-18 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P19-19 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P19-20 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P19-21 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P19-24 | Futuris: forecast accuracy scoring cycle 5. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P19-25 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P19-26 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P19-27 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P20-01 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P20-03 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P20-04 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P20-07 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P20-08 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P20-10 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P20-11 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P20-13 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P20-15 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P20-18 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P20-19 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P21-01 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P21-03 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P21-04 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P21-05 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P21-06 | Futuris: forecast accuracy scoring cycle 6. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P21-07 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-02 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-07 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-08 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-101 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-104 | Futuris: forecast accuracy scoring cycle 15. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-106 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-108 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-110 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-117 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-121 | Futuris: forecast accuracy scoring cycle 16. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-122 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-123 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-125 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P22-127 | Futuris: FUT-025 outcome-recording sweep catch-up. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-128 | Futuris: live-class calibration. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-13 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-131 | Futuris: forecast accuracy scoring cycle 17. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-132 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-133 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-134 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-136 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-137 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-144 | Futuris: forecast accuracy scoring cycle 18. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-150 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-157 | Futuris: forecast accuracy scoring cycle 19. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-159 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-161 | Futuris: forecast accuracy scoring cycle 20. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-168 | Futuris: forecast accuracy scoring cycle 21. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-17 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-173 | Futuris: forecast accuracy scoring cycle 23. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-177 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-179 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-183 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-184 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-188 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-189 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-190 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-192 | Futuris: forecast accuracy scoring cycle 22. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-193 | Futuris: FUT-043 mechanism read. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-194 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-196 | Futuris: forecast accuracy scoring cycle 24. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-199 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-200 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-203 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-207 | Futuris: forecast accuracy scoring cycle 25. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-209 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-21 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-211 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-213 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-217 | Futuris: forecast accuracy scoring cycle 26. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-219 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-221 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-223 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-227 | Futuris: forecast accuracy scoring cycle 27. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-229 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-231 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-233 | Futuris: forecast accuracy scoring cycle 28. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-236 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-238 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-239 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-240 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-241 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-243 | Futuris: forecast accuracy scoring cycle 29. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-245 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-248 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-249 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-25 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P22-251 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-252 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-254 | Futuris: forecast accuracy scoring cycle 30. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-255 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-261 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-264 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-265 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-266 | Futuris: forecast accuracy scoring cycle 31. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-270 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-272 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-277 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-279 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-28 | Futuris: forecast accuracy scoring cycle 7. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-281 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-283 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-284 | Futuris: forecast accuracy scoring cycle 31. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-288 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-289 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-29 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-291 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-293 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-294 | Futuris: forecast accuracy scoring cycle 32. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-295 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-298 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-301 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-304 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-307 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-308 | Futuris: forecast accuracy scoring cycle 33. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-309 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-311 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-314 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-320 | Futuris: forecast accuracy scoring cycle 35. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-322 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-323 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-325 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-326 | Futuris: forecast accuracy scoring cycle 36. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-329 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-33 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-330 | Futuris: forecast accuracy scoring cycle 37. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-332 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-339 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-34 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P22-340 | Futuris: forecast accuracy scoring cycle 38. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-342 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-344 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-346 | Futuris: forecast accuracy scoring cycle 39. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-348 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-352 | Futuris: forecast accuracy scoring cycle 40. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-354 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-358 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-36 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-360 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-362 | Futuris: forecast accuracy scoring cycle 41. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-366 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-369 | Futuris: forecast accuracy scoring cycle 42. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-37 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P22-371 | Futuris: forecast accuracy scoring cycle 43. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-377 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-378 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-380 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P22-386 | Futuris: forecast accuracy scoring cycle 43. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-390 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-391 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-395 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-397 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-399 | Futuris: forecast accuracy scoring cycle 44. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-405 | Futuris: forecast accuracy scoring cycle 45. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-407 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-408 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-41 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-410 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-411 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-412 | Futuris: forecast accuracy scoring cycle 46. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-414 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-418 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-421 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-422 | Futuris: forecast accuracy scoring cycle 47. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-424 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-425 | Futuris: forecast accuracy scoring cycle 48. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-43 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-46 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-49 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-52 | Futuris: forecast accuracy scoring cycle 8. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-53-CP2 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-53 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-55 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-60 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-61 | Futuris: forecast accuracy scoring cycle 9. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-62 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-63 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-65 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-68 | Futuris: forecast accuracy scoring cycle 10. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-71 | Futuris: forecast accuracy scoring cycle 11. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-72 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P22-77 | Futuris: forecast accuracy scoring cycle 12. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-79 | Futuris: forecast accuracy scoring cycle 13. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-82 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-84 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P22-86 | Futuris: forecast accuracy scoring cycle 14. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-95 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P22-97 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P22-98 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P9-02 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P9-03 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-P9-05 | Futuris: forecast quality - verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; file accuracy evidence. | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P9-07 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P9-09 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P9-10 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P9-12 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-P9-13 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-P9-14 | Futuris: calibration-sweep fault + duplicate-burst scoring resolution (FUT-048 merged-not-deployed; burst proven back). | P2 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-REL-001 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-002 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 10
TASK-REL-068 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 12
TASK-REL-069 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-070 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-090 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 9
TASK-REL-094 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-REL-104 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-REL-106 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-107 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-108 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-111 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 9
TASK-REL-112 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-113 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-116 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 12
TASK-REL-117 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-118 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-119 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-120 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-121 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-122 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-123 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-125 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 12
TASK-REL-127 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-REL-130 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-131 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-134 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-REL-136 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-138 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-140 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-141 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-142 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-147 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-REL-149 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 10
TASK-REL-152 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 10
TASK-REL-154 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-155 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-REL-159-SPEED | Bridge per-call latency floor — measure, attribute, fix | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 7
TASK-SEN-019-A | Action Envelope + Immutable Fingerprint | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-SEN-019-B | Telegram Decision Bound to the Exact Envelope | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-SEN-019-C | Enforcement at the Execution Boundary | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-SEN-019-D | Single-Use, Expiry and Replay Protection | P1 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-SEN-022 | BLOCKED_SOURCE | P1 | - | board MERGED | PR - | disp CLOSE_SUPERSEDED | reg 8
TASK-VAL-001 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 12
TASK-VAL-002 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-VOI-016 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-VOI-017 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-VOI-018 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-VOI-020 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-VOI-021 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-VOI-022 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-VOI-023 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-VOI-024 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-VOI-027 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VOI-029 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VOI-030 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VOI-031 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VOI-045 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VOI-046 | BLOCKED_SOURCE | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 8
TASK-VOI-047 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VOI-048 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VOI-049 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VOICE-E2E-003 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-01A | Certify VyralX render correctness: queued job produces a real video file passing caption, BGM, watermark, and loudness machine QA | P0 | - | board BLOCKED_SOURCE: current board state of the parent record was not supplied | PR - | disp ACTIVE_RECREATE | reg 0
TASK-VYR-01B | Certify VyralX publish-gate integrity: renders remain unlisted until every gate passes and failed-QA renders can never be published by the pipeline | P0 | - | board BLOCKED_SOURCE: current board state of the parent record was not supplied | PR - | disp ACTIVE_RECREATE | reg 0
TASK-VYR-046 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-052 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-086 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-088 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-089 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-090 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-091 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-092 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-093 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-094 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-095 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-096 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-097 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-098 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-099 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-100 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-101 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-102 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-103 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-104 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-105 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-106 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-108 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-109 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-110 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-111 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-VYR-112 | BLOCKED_SOURCE | P0 | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-WEB-004-FIX-01 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-WEB-004-FIX-02 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 9
TASK-WEB-004-FOLLOWUP-01 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board MERGED | PR - | disp ACTIVE_RECREATE | reg 11
TASK-WEB-007 | BLOCKED_SOURCE | BLOCKED_SOURCE | - | board - | PR - | disp CLOSE_SUPERSEDED | reg 11
VYR-NEXT-001 | Discovery + Format-Law Selection | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
VYR-NEXT-002 | Subtitle-First Render Pipeline + Audio Preservation | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
VYR-NEXT-003 | Full Watch + Gate-Controlled Publish | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
VYR-NEXT-004 | Performance Feedback Loop | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-CTX-013 | Cortex: escalation-ratio live check run 7 (follow-up CTX-012 run 6) | P2 | muse_tp14 | board MERGED | PR 2109 | disp ACTIVE_RECREATE | reg 8
TASK-CTX-014 | Cortex: escalation-ratio live check run 8 (follow-up CTX-013 run 7) | P2 | muse_15 | board MERGED | PR 2163 | disp ACTIVE_RECREATE | reg 8
TASK-CTX-015 | Cortex: escalation-ratio live check run 4 - fires vs messages actually sent, last 48h (follow-up CTX-004/005/006/007) | P1 | muse_19 | board MERGED | PR 2235 | disp ACTIVE_RECREATE | reg 8
TASK-CTX-016 | Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs — fires vs messages actually sent — file the ratio evidence. | P2 | muse_tp2 | board MERGED | PR 2334 | disp ACTIVE_RECREATE | reg 8
TASK-CTX-017 | Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs - fires vs messages sent | P2 | muse_13 | board MERGED | PR 2342 | disp ACTIVE_RECREATE | reg 8
TASK-CTX-018 | Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs - fires vs messages actually sent | P1 | muse_17 | board MERGED | PR 2406 | disp ACTIVE_RECREATE | reg 8
TASK-CTX-019 | Cortex: verify post-#1054 escalation behaviour over the next 48h of live logs (CTX-016 sequel, POOL 7 x) | P2 | muse_17 | board MERGED | PR 2435 | disp ACTIVE_RECREATE | reg 8
TASK-FRG-036 | Forge: implement /v1/task/execute route (MASTER_PLAN §6 TASK-API-001; that ID is taken by the Sentinel task) | P1 | null | board MERGED | PR 2220 | disp ACTIVE_RECREATE | reg 8
TASK-FRG-038 | Forge: ship the one tool another agent is currently blocked on (or first self-upgrade slice with live proof) | P1 | muse_19 | board MERGED | PR 2295 | disp ACTIVE_RECREATE | reg 8
TASK-FRG-040 | Forge: post-Leg-B hardening - verify the /v1/task/execute route live after FRG-039 lands; else next self-upgrade slice | P2 | muse_7 | board MERGED | PR 2434 | disp ACTIVE_RECREATE | reg 8
TASK-FRG-041 | Forge: first self-upgrade slice with live proof | P2 | muse_tp14 | board MERGED | PR 2373 | disp ACTIVE_RECREATE | reg 8
TASK-FRG-042 | Forge: fabric fix + universal handling follow-up (FRG-041 sequel) | P2 | muse_tp14 | board MERGED | PR 2395 | disp ACTIVE_RECREATE | reg 8
TASK-FRG-043 | Forge: deploy the FRG-042 fabric fix - restart Forge and run the post-deploy 401 check | P1 | muse_tp14 | board MERGED | PR 2427 | disp ACTIVE_RECREATE | reg 8
TASK-FRG-045 | Forge: fix the duplicate tests/conftest.py ImportPathMismatchError blocking the FRG-039 battery | P1 | muse_11 | board MERGED | PR 2562 | disp ACTIVE_RECREATE | reg 8
TASK-MEM-054 | Memora: three-section memory live proof run 5 (sequel of MEM-053 run 4) | P1 | muse_20 | board BLOCKED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-MEM-056 | Memora: three-section memory live proof run 7 (sequel of MEM-055 run 6) | P1 | muse_tp7 | board MERGED | PR 2862 | disp ACTIVE_RECREATE | reg 8
TASK-OBS-001-R1 | Prove six-host crash-loop and health-failure detection with actionable alerts (canon re-verification of TASK-OBS-001) | P1 | muse_tp9 | board MERGED | PR 3602 | disp ACTIVE_RECREATE | reg 8
TASK-OBS-004-R1 | Prove continuous deploy-versus-HEAD drift detection across all six hosts (canon re-verification of TASK-OBS-004) | P1 | muse_11 | board MERGED | PR 3574 | disp ACTIVE_RECREATE | reg 8
TASK-P0-STRATEX-DEPLOY | P0 STRATEX DEPLOY: deploy merged PR #3344 (decl_0044 ensemble module) | P1 | muse_tp1 | board MERGED | PR 3411 | disp ACTIVE_RECREATE | reg 8
TASK-P10-03 | Stratex: smallest safe fix for the self-experiment judging-leg stall (trial counter stuck at 4011), once TASK-STR-123 evidence lands | P1 | muse_17 | board MERGED | PR 2597 | disp ACTIVE_RECREATE | reg 8
TASK-P10-07 | Sentinel: startup self-check + backup manifest verification - live proof the startup check runs and the manifest matches the fleet | P1 | muse_tp1 | board MERGED | PR 3131 | disp ACTIVE_RECREATE | reg 8
TASK-P11-17 | Stratex live fill-ledger verification - RECONCILED, residual -0.0341 | P1 | muse_4 | board MERGED | PR 2544 | disp ACTIVE_RECREATE | reg 8
TASK-P11-18 | Stratex self-experiment judging leg - 60s poll + trial-rate evidence | P1 | muse_14 | board MERGED | PR 2546 | disp ACTIVE_RECREATE | reg 8
TASK-P12-09 | Stratex trial-rate probe - post-#2546-deploy 60s-poll rate vs baseline (trial 4013) | P1 | muse_17 | board MERGED | PR 2568 | disp ACTIVE_RECREATE | reg 8
TASK-P13-03 | Stratex forward-window fill-ledger reconciliation run 6 - ledger vs venue positions/history | P1 | muse_tp7 | board MERGED | PR 2576 | disp ACTIVE_RECREATE | reg 8
TASK-P13-10 | Forge next blocked-tool slice - ship the tool another agent is blocked on, or self-upgrade slice 2 | P1 | muse_tp1 | board MERGED | PR 2643 | disp ACTIVE_RECREATE | reg 8
TASK-P13-11 | Sentinel approval-path live proof run 2 - low-risk auto-approve + high-risk Telegram prompt, repeat cycle | P2 | muse_7 | board MERGED | PR 2621 | disp ACTIVE_RECREATE | reg 8
TASK-P13-14 | Stratex self-experiment judgement support run 2 - verify the latest trial or file the load-gate evidence | P2 | muse_18 | board MERGED | PR 2585 | disp ACTIVE_RECREATE | reg 8
TASK-P14-01 | Stratex forward-window fill-ledger reconciliation run 7 | P1 | muse_4 | board MERGED | PR 2598 | disp ACTIVE_RECREATE | reg 8
TASK-P14-08 | Forge: ship the one tool another agent is currently blocked on | P1 | muse_15 | board MERGED | PR 2610 | disp ACTIVE_RECREATE | reg 8
TASK-P14-09 | Sentinel approval-path live proof run 3 | P1 | muse_9 | board MERGED | PR 2648 | disp ACTIVE_RECREATE | reg 8
TASK-P15-05 | Stratex forward-window fill-ledger reconciliation run 8 | P1 | muse_tp2 | board MERGED | PR 2617 | disp ACTIVE_RECREATE | reg 8
TASK-P15-09 | Cortex escalation behaviour run 6 - last 48h fires vs messages sent | P1 | muse_10 | board MERGED | PR 2616 | disp ACTIVE_RECREATE | reg 8
TASK-P15-10 | Stratex self-experiment judgement support run 3 | P2 | muse_18 | board MERGED | PR 2670 | disp ACTIVE_RECREATE | reg 8
TASK-P15-16 | Cortex escalation behaviour run 7 - last 48h fires vs messages sent | P1 | muse_12 | board MERGED | PR 2664 | disp ACTIVE_RECREATE | reg 8
TASK-P15-17 | Stratex forward-window fill-ledger reconciliation run 9 | P1 | muse_15 | board MERGED | PR 2636 | disp ACTIVE_RECREATE | reg 8
TASK-P15-22 | Stratex trial-counter verification + load-gate evidence | P1 | muse_4 | board MERGED | PR 2644 | disp ACTIVE_RECREATE | reg 8
TASK-P16-02 | Stratex forward-window fill-ledger reconciliation run 10 | P1 | muse_15 | board MERGED | PR 2656 | disp ACTIVE_RECREATE | reg 8
TASK-P16-07 | Forge: next blocked tool slice - ship the tool one agent is blocked on | P1 | muse_9 | board MERGED | PR 2674 | disp ACTIVE_RECREATE | reg 8
TASK-P16-08 | Sentinel approval-path live proof run 4 | P1 | muse_10 | board MERGED | PR 2654 | disp ACTIVE_RECREATE | reg 8
TASK-P16-09 | Cortex: escalation-behaviour ratio run 6 (48h live logs) | P1 | null | board BLOCKED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P17-01 | Cortex: escalation-behaviour ratio run 8 (fresh 48h live logs) | P1 | muse_19 | board MERGED | PR 2691 | disp ACTIVE_RECREATE | reg 8
TASK-P17-06 | Stratex: fill-ledger reconciliation run 11 | P1 | muse_tp10 | board MERGED | PR 2666 | disp ACTIVE_RECREATE | reg 8
TASK-P19-01 | Stratex: forward-window fill-ledger reconciliation run 10 | P1 | muse_18 | board MERGED | PR 2676 | disp ACTIVE_RECREATE | reg 8
TASK-P19-05 | Cortex: escalation-behaviour ratio run 9 (fresh 48h live logs) | P1 | muse_4 | board MERGED | PR 2701 | disp ACTIVE_RECREATE | reg 8
TASK-P19-06 | Integration: united end-to-end run 5 (FRIDAY -> Inference -> Memora/IntelX and back, timed) | P1 | muse_tp8 | board MERGED | PR 3506 | disp ACTIVE_RECREATE | reg 8
TASK-P19-07 | Forge: /v1/task/execute route (MASTER_PLAN TASK-API-001) | P0 | muse_13 | board MERGED | PR 2705 | disp ACTIVE_RECREATE | reg 8
TASK-P19-11 | Sentinel: approval-path live proof run 2 | P1 | muse_11 | board MERGED | PR 2696 | disp ACTIVE_RECREATE | reg 8
TASK-P19-13 | Stratex: trial-counter verification + load-gate evidence run 2 | P1 | muse_1 | board MERGED | PR 2732 | disp ACTIVE_RECREATE | reg 8
TASK-P19-17 | Stratex: forward-window fill-ledger reconciliation run 11 | P1 | muse_18 | board MERGED | PR 2698 | disp ACTIVE_RECREATE | reg 8
TASK-P20-02 | Sentinel: approval-path live proof run 3 | P1 | muse_12 | board MERGED | PR 2764 | disp ACTIVE_RECREATE | reg 8
TASK-P20-05 | Cortex: escalation-behaviour ratio run 10 (fresh 48h live logs) | P1 | muse_4 | board MERGED | PR 2721 | disp ACTIVE_RECREATE | reg 8
TASK-P20-06 | Stratex: forward-window fill-ledger reconciliation run 12 | P1 | muse_18 | board MERGED | PR 2755 | disp ACTIVE_RECREATE | reg 8
TASK-P20-12 | Forge: next blocked-tool slice (follow-up of P9-11) | P1 | muse_tp12 | board MERGED | PR 2730 | disp ACTIVE_RECREATE | reg 8
TASK-P20-14 | Stratex: STR-123 follow-up run 2 | P1 | muse_tp1 | board MERGED | PR 2733 | disp ACTIVE_RECREATE | reg 8
TASK-P20-16 | Stratex: forward-window fill-ledger reconciliation run 13 | P1 | muse_10 | board MERGED | PR 2746 | disp ACTIVE_RECREATE | reg 8
TASK-P20-17 | Sentinel: approval-path live proof run 4 | P1 | muse_4 | board MERGED | PR 2738 | disp ACTIVE_RECREATE | reg 8
TASK-P21-02 | Stratex: forward-window fill-ledger reconciliation run 14 | P1 | null | board MERGED | PR 2983 | disp ACTIVE_RECREATE | reg 8
TASK-P21-08 | Forge: next blocked-tool slice (follow-up of P20-12) | P1 | muse_tp8 | board MERGED | PR 2895 | disp ACTIVE_RECREATE | reg 8
TASK-P21-09 | Sentinel: approval-path live proof run 5 | P1 | muse_4 | board MERGED | PR 2761 | disp ACTIVE_RECREATE | reg 8
TASK-P22-06 | Stratex: forward-window fill-ledger reconciliation run 15 | P1 | muse_7 | board MERGED | PR 2756 | disp ACTIVE_RECREATE | reg 8
TASK-P22-100 | Cortex: post-#1054 escalation behaviour over the last 48h of live logs | P1 | muse_14 | board MERGED | PR 2914 | disp ACTIVE_RECREATE | reg 8
TASK-P22-102 | Stratex: forward-window fill-ledger reconciliation run 29 | P1 | muse_10 | board MERGED | PR 2940 | disp ACTIVE_RECREATE | reg 8
TASK-P22-103 | VyralX: supervised-cycle candidate pool run 33 | P1 | null | board MERGED | PR 2937 | disp ACTIVE_RECREATE | reg 8
TASK-P22-107 | FRIDAY voice: VOI-027 next calm-window cycle | P1 | muse_20 | board MERGED | PR 2970 | disp ACTIVE_RECREATE | reg 8
TASK-P22-109 | Forge: first self-upgrade slice with live proof | P1 | muse_7 | board MERGED | PR 3391 | disp ACTIVE_RECREATE | reg 8
TASK-P22-11 | Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs | P1 | muse_tp1 | board MERGED | PR 2798 | disp ACTIVE_RECREATE | reg 8
TASK-P22-111 | Sentinel: startup self-check + backup manifest verification run 2 | P1 | muse_tp10 | board MERGED | PR 2911 | disp ACTIVE_RECREATE | reg 8
TASK-P22-112 | Stratex: trial-counter judgement support | P1 | muse_003 | board MERGED | PR 2925 | disp ACTIVE_RECREATE | reg 8
TASK-P22-113 | VyralX: renders 821/825 QA re-verification after re-render | P1 | muse_tp10 | board MERGED | PR 2974 | disp ACTIVE_RECREATE | reg 8
TASK-P22-114 | Stratex: forward-window fill-ledger reconciliation run 30 | P1 | muse_4 | board MERGED | PR 2906 | disp ACTIVE_RECREATE | reg 8
TASK-P22-115 | VyralX: supervised-cycle candidate pool run 34 | P1 | muse_tp10 | board MERGED | PR 2946 | disp ACTIVE_RECREATE | reg 8
TASK-P22-116 | Sentinel: approval-path live proof run 2 | P1 | muse_20 | board MERGED | PR 3044 | disp ACTIVE_RECREATE | reg 8
TASK-P22-118 | Forge: second self-upgrade slice | P1 | muse_14 | board MERGED | PR 3016 | disp ACTIVE_RECREATE | reg 8
TASK-P22-119 | Stratex: forward-window fill-ledger reconciliation run 36 (canonical; filed as run 34) | P1 | muse_003 | board MERGED | PR 3118 | disp ACTIVE_RECREATE | reg 8
TASK-P22-12 | FRIDAY voice: VOI-027 calm-window acceptance run 34 | P1 | muse_10 | board MERGED | PR 3123 | disp ACTIVE_RECREATE | reg 8
TASK-P22-120 | VyralX: supervised-cycle candidate pool run 35 | P1 | muse_002 | board MERGED | PR 2928 | disp ACTIVE_RECREATE | reg 8
TASK-P22-126 | VyralX: renders 821/825 re-render execution | P1 | muse_9 | board MERGED | PR 2921 | disp ACTIVE_RECREATE | reg 8
TASK-P22-129 | FRIDAY voice: VOI-027 calm-window acceptance run 42 | P1 | muse_3 | board MERGED | PR 3361 | disp ACTIVE_RECREATE | reg 8
TASK-P22-130 | VyralX: supervised-cycle candidate pool run 39 | P1 | muse_7 | board MERGED | PR 2951 | disp ACTIVE_RECREATE | reg 8
TASK-P22-135 | Stratex: forward-window fill-ledger reconciliation run 31 | P1 | muse_4 | board MERGED | PR 2924 | disp ACTIVE_RECREATE | reg 8
TASK-P22-138 | VyralX: supervised-cycle candidate pool run 37 | P1 | null | board MERGED | PR 2973 | disp ACTIVE_RECREATE | reg 8
TASK-P22-139 | Inference: adaptive routing audit cycle 5 | P1 | muse_tp7 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-140 | FRIDAY voice: VOI-027 calm-window acceptance run 40 | P1 | null | board MERGED | PR 2956 | disp ACTIVE_RECREATE | reg 8
TASK-P22-141 | Sentinel: approval-path live proof run 15 | P1 | null | board MERGED | PR 2969 | disp ACTIVE_RECREATE | reg 8
TASK-P22-142 | Cortex: post-#1054 escalation ratio re-check | P1 | muse_tp7 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-143 | Stratex: forward-window fill-ledger reconciliation run 32 | P1 | muse_4 | board MERGED | PR 2945 | disp ACTIVE_RECREATE | reg 8
TASK-P22-146 | Forge: third self-upgrade slice | P1 | null | board MERGED | PR 3005 | disp ACTIVE_RECREATE | reg 8
TASK-P22-147 | VyralX: supervised-cycle candidate pool run 36 | P1 | null | board MERGED | PR 2939 | disp ACTIVE_RECREATE | reg 8
TASK-P22-148 | Stratex: forward-window fill-ledger reconciliation run 33 | P1 | null | board MERGED | PR 2971 | disp ACTIVE_RECREATE | reg 8
TASK-P22-149 | VyralX: supervised-cycle candidate pool run 38 | P1 | null | board MERGED | PR 2978 | disp ACTIVE_RECREATE | reg 8
TASK-P22-151 | FRIDAY voice: VOI-027 calm-window acceptance run 41 | P1 | muse_6 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-153 | Stratex: fill-ledger reconciliation run 35 | P1 | muse_4 | board MERGED | PR 3037 | disp ACTIVE_RECREATE | reg 8
TASK-P22-154 | VyralX: supervised-cycle candidate pool run 40 | P1 | muse_002 | board MERGED | PR 2963 | disp ACTIVE_RECREATE | reg 8
TASK-P22-155 | FRIDAY voice: VOI-027 calm-window acceptance run 42 | P1 | muse_tp10 | board MERGED | PR 3008 | disp ACTIVE_RECREATE | reg 8
TASK-P22-156 | Sentinel: approval-path live proof run 17 | P1 | muse_10 | board MERGED | PR 3012 | disp ACTIVE_RECREATE | reg 8
TASK-P22-16 | Stratex: forward-window fill-ledger reconciliation run 16 | P1 | muse_10 | board MERGED | PR 2781 | disp ACTIVE_RECREATE | reg 8
TASK-P22-160 | Stratex: fill-ledger reconciliation run 35 | P1 | muse_002 | board MERGED | PR 3025 | disp ACTIVE_RECREATE | reg 8
TASK-P22-162 | VyralX: supervised-cycle candidate pool run 41 | P1 | muse_8 | board MERGED | PR 3038 | disp ACTIVE_RECREATE | reg 8
TASK-P22-164 | Sentinel: approval-path live proof run 18 | P1 | muse_9 | board MERGED | PR 3000 | disp ACTIVE_RECREATE | reg 8
TASK-P22-165 | Stratex: fill-ledger reconciliation run 36 | P1 | muse_9 | board MERGED | PR 3045 | disp ACTIVE_RECREATE | reg 8
TASK-P22-166 | FRIDAY voice: VOI-027 calm-window acceptance run 43 | P1 | muse_7 | board MERGED | PR 2965 | disp ACTIVE_RECREATE | reg 8
TASK-P22-167 | VyralX: supervised-cycle candidate pool run 42 | P1 | muse_7 | board MERGED | PR 2975 | disp ACTIVE_RECREATE | reg 8
TASK-P22-170 | Sentinel: approval-path live proof run 19 | P1 | muse_002 | board MERGED | PR 3252 | disp ACTIVE_RECREATE | reg 8
TASK-P22-171 | VyralX: supervised-cycle candidate pool run 43 | P1 | muse_tp14 | board MERGED | PR 3023 | disp ACTIVE_RECREATE | reg 8
TASK-P22-172 | VyralX: supervised-cycle candidate pool run 44 | P1 | muse_4 | board MERGED | PR 2976 | disp ACTIVE_RECREATE | reg 8
TASK-P22-175 | VyralX: supervised-cycle candidate pool run 45 | P1 | muse_003 | board MERGED | PR 2986 | disp ACTIVE_RECREATE | reg 8
TASK-P22-176 | Stratex: fill-ledger reconciliation run 34 | P1 | muse_2 | board MERGED | PR 2997 | disp ACTIVE_RECREATE | reg 8
TASK-P22-178 | FRIDAY voice: VOI-027 calm-window acceptance run 44 | P1 | muse_003 | board MERGED | PR 3452 | disp ACTIVE_RECREATE | reg 8
TASK-P22-18 | Sentinel: approval-path live proof run 6 | P1 | muse_tp12 | board MERGED | PR 2771 | disp ACTIVE_RECREATE | reg 8
TASK-P22-180 | Forge: /v1/task/execute route (MASTER_PLAN TASK-API-001) | P1 | muse_15 | board MERGED | PR 3072 | disp ACTIVE_RECREATE | reg 8
TASK-P22-181 | Sentinel: approval-path live proof run 17 | P1 | muse_15 | board MERGED | PR 2984 | disp ACTIVE_RECREATE | reg 8
TASK-P22-182 | Cortex: escalation-ratio re-check run 2 | P1 | muse_003 | board MERGED | PR 3164 | disp ACTIVE_RECREATE | reg 8
TASK-P22-187 | Forge: FRG-039 fix leg (dummy-env token / matrix-test handling) | P1 | muse_002 | board MERGED | PR 3365 | disp ACTIVE_RECREATE | reg 8
TASK-P22-19 | Inference: adaptive routing audit cycle 4 | P1 | muse_19 | board CLAIMED | PR 2822 | disp ACTIVE_RECREATE | reg 8
TASK-P22-197 | VyralX: supervised-cycle candidate pool run 46 | P1 | muse_002 | board MERGED | PR 3007 | disp ACTIVE_RECREATE | reg 8
TASK-P22-198 | FRIDAY voice: VOI-027 calm-window acceptance run 45 | P1 | muse_7 | board MERGED | PR 3010 | disp ACTIVE_RECREATE | reg 8
TASK-P22-20 | VyralX: supervised-cycle candidate pool run 18 | P1 | muse_9 | board MERGED | PR 2799 | disp ACTIVE_RECREATE | reg 8
TASK-P22-201 | Stratex: fill-ledger reconciliation run 37 | P1 | muse_7 | board MERGED | PR 3017 | disp ACTIVE_RECREATE | reg 8
TASK-P22-202 | Sentinel: approval-path live proof run 20 | P1 | muse_13 | board MERGED | PR 3029 | disp ACTIVE_RECREATE | reg 8
TASK-P22-204 | VyralX: supervised-cycle candidate pool run 47 | P1 | muse_2 | board MERGED | PR 3054 | disp ACTIVE_RECREATE | reg 8
TASK-P22-205 | FRIDAY voice: VOI-027 calm-window acceptance run 46 | P1 | muse_tp10 | board MERGED | PR 3031 | disp ACTIVE_RECREATE | reg 8
TASK-P22-206 | Sentinel: approval-path live proof run 21 | P1 | muse_8 | board MERGED | PR 3030 | disp ACTIVE_RECREATE | reg 8
TASK-P22-208 | Stratex: fill-ledger reconciliation run 38 | P1 | muse_tp8 | board MERGED | PR 3036 | disp ACTIVE_RECREATE | reg 8
TASK-P22-210 | Forge: fourth self-upgrade slice | P1 | muse_003 | board MERGED | PR 3055 | disp ACTIVE_RECREATE | reg 8
TASK-P22-212 | Cortex: post-#1054 escalation ratio re-check run 3 | P1 | muse_tp1 | board MERGED | PR 3040 | disp ACTIVE_RECREATE | reg 8
TASK-P22-214 | VyralX: supervised-cycle candidate pool run 48 | P1 | muse_1 | board MERGED | PR 3043 | disp ACTIVE_RECREATE | reg 8
TASK-P22-215 | FRIDAY voice: VOI-027 calm-window acceptance run 47 | P1 | muse_7 | board MERGED | PR 3046 | disp ACTIVE_RECREATE | reg 8
TASK-P22-216 | Sentinel: approval-path live proof run 22 | P1 | muse_tp10 | board MERGED | PR 3062 | disp ACTIVE_RECREATE | reg 8
TASK-P22-218 | Stratex: fill-ledger reconciliation run 39 | P1 | muse_14 | board MERGED | PR 3042 | disp ACTIVE_RECREATE | reg 8
TASK-P22-22 | VyralX: supervised-cycle candidate pool run 19 | P1 | muse_15 | board MERGED | PR 2778 | disp ACTIVE_RECREATE | reg 8
TASK-P22-220 | Forge: fifth self-upgrade slice | P1 | muse_3 | board MERGED | PR 3079 | disp ACTIVE_RECREATE | reg 8
TASK-P22-222 | Cortex: post-#1054 escalation ratio re-check run 4 | P1 | muse_1 | board MERGED | PR 3056 | disp ACTIVE_RECREATE | reg 8
TASK-P22-224 | VyralX: supervised-cycle candidate pool run 49 | P1 | muse_14 | board MERGED | PR 3059 | disp ACTIVE_RECREATE | reg 8
TASK-P22-225 | FRIDAY voice: VOI-027 calm-window acceptance run 48 | P1 | muse_10 | board MERGED | PR 3061 | disp ACTIVE_RECREATE | reg 8
TASK-P22-226 | Sentinel: approval-path live proof run 23 | P1 | muse_tp1 | board MERGED | PR 3058 | disp ACTIVE_RECREATE | reg 8
TASK-P22-228 | Sentinel: approval-path live proof run 24 | P1 | muse_10 | board MERGED | PR 3067 | disp ACTIVE_RECREATE | reg 8
TASK-P22-23 | Sentinel: approval-path live proof run 7 | P1 | muse_4 | board MERGED | PR 2787 | disp ACTIVE_RECREATE | reg 8
TASK-P22-230 | Cortex: escalation-ratio re-check run 5 | P1 | muse_1 | board MERGED | PR 3064 | disp ACTIVE_RECREATE | reg 8
TASK-P22-232 | VyralX: supervised-cycle candidate pool run 50 | P1 | muse_2 | board MERGED | PR 3070 | disp ACTIVE_RECREATE | reg 8
TASK-P22-235 | Sentinel: approval-path live proof run 25 | P1 | muse_tp8 | board MERGED | PR 3097 | disp ACTIVE_RECREATE | reg 8
TASK-P22-237 | Cortex: escalation-ratio re-check run 6 | P1 | muse_8 | board MERGED | PR 3071 | disp ACTIVE_RECREATE | reg 8
TASK-P22-24 | Sentinel: startup self-check + backup manifest verification | P1 | muse_tp12 | board MERGED | PR 2788 | disp ACTIVE_RECREATE | reg 8
TASK-P22-242 | Stratex: forward-window fill-ledger reconciliation run 36 | P1 | muse_003 | board MERGED | PR 3102 | disp ACTIVE_RECREATE | reg 8
TASK-P22-244 | VyralX: supervised-cycle candidate pool run 51 | P1 | muse_tp1 | board MERGED | PR 3084 | disp ACTIVE_RECREATE | reg 8
TASK-P22-246 | Cortex: escalation-ratio re-check run 7 | P1 | muse_2 | board MERGED | PR 3083 | disp ACTIVE_RECREATE | reg 8
TASK-P22-247 | Sentinel: approval-path live proof run 26 | P1 | muse_002 | board MERGED | PR 3080 | disp ACTIVE_RECREATE | reg 8
TASK-P22-250 | Forge: sixth self-upgrade slice | P1 | muse_15 | board MERGED | PR 3088 | disp ACTIVE_RECREATE | reg 8
TASK-P22-253 | Stratex: self-experiment judgement support run 2 | P1 | muse_14 | board MERGED | PR 3090 | disp ACTIVE_RECREATE | reg 8
TASK-P22-256 | Sentinel: approval-path live proof run 27 | P1 | muse_002 | board MERGED | PR 3105 | disp ACTIVE_RECREATE | reg 8
TASK-P22-257 | Cortex: escalation-ratio re-check run 8 | P1 | muse_1 | board MERGED | PR 3093 | disp ACTIVE_RECREATE | reg 8
TASK-P22-258 | Stratex: forward-window fill-ledger reconciliation run 37 | P1 | muse_4 | board MERGED | PR 3117 | disp ACTIVE_RECREATE | reg 8
TASK-P22-259 | VyralX: supervised-cycle candidate pool run 51 | P1 | muse_tp4 | board MERGED | PR 3248 | disp ACTIVE_RECREATE | reg 8
TASK-P22-26 | FRG-039 re-gate after collection crash | P1 | muse_19 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-260 | Cortex: escalation-ratio re-check run 9 | P1 | muse_1 | board MERGED | PR 3101 | disp ACTIVE_RECREATE | reg 8
TASK-P22-262 | Sentinel: approval-path live proof run 28 | P1 | muse_17 | board MERGED | PR 3116 | disp ACTIVE_RECREATE | reg 8
TASK-P22-263 | Forge: seventh self-upgrade slice | P1 | muse_3 | board MERGED | PR 3175 | disp ACTIVE_RECREATE | reg 8
TASK-P22-267 | Sentinel: approval-path live proof run 29 | P1 | muse_tp1 | board MERGED | PR 3119 | disp ACTIVE_RECREATE | reg 8
TASK-P22-268 | Cortex: escalation-ratio re-check run 10 | P1 | muse_4 | board MERGED | PR 3109 | disp ACTIVE_RECREATE | reg 8
TASK-P22-269 | Forge: eighth self-upgrade slice | P1 | muse_15 | board MERGED | PR 3115 | disp ACTIVE_RECREATE | reg 8
TASK-P22-271 | VyralX: supervised-cycle candidate pool run 34 | P1 | muse_2 | board MERGED | PR 3110 | disp ACTIVE_RECREATE | reg 8
TASK-P22-273 | Forge: establish the cause of the ~15:21:43 IST restart on 2026-12-02 | P1 | muse_15 | board MERGED | PR 3112 | disp ACTIVE_RECREATE | reg 8
TASK-P22-275 | Sentinel: approval-path live proof run 30 | P1 | muse_tp8 | board MERGED | PR 3126 | disp ACTIVE_RECREATE | reg 8
TASK-P22-276 | VyralX: supervised-cycle candidate pool run 35 | P1 | muse_14 | board MERGED | PR 3130 | disp ACTIVE_RECREATE | reg 8
TASK-P22-280 | Sentinel: approval-path live proof run 31 | P1 | muse_15 | board MERGED | PR 3143 | disp ACTIVE_RECREATE | reg 8
TASK-P22-282 | VyralX: supervised-cycle candidate pool run 36 | P1 | muse_003 | board MERGED | PR 3145 | disp ACTIVE_RECREATE | reg 8
TASK-P22-285 | VOI-027: calm-window acceptance run 42 | P1 | muse_tp2 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-286 | Stratex: fill-ledger reconciliation run 38 | P1 | muse_2 | board MERGED | PR 3137 | disp ACTIVE_RECREATE | reg 8
TASK-P22-287 | Forge: ninth self-upgrade slice | P1 | muse_2 | board MERGED | PR 3156 | disp ACTIVE_RECREATE | reg 8
TASK-P22-290 | Sentinel: approval-path live proof run 32 | P1 | muse_17 | board MERGED | PR 3154 | disp ACTIVE_RECREATE | reg 8
TASK-P22-292 | VyralX: supervised-cycle candidate pool run 37 | P1 | muse_1 | board MERGED | PR 3226 | disp ACTIVE_RECREATE | reg 8
TASK-P22-296 | Stratex: fill-ledger reconciliation run 39 | P1 | muse_tp10 | board MERGED | PR 3210 | disp ACTIVE_RECREATE | reg 8
TASK-P22-297 | Forge: tenth self-upgrade slice | P1 | muse_1 | board MERGED | PR 3153 | disp ACTIVE_RECREATE | reg 8
TASK-P22-299 | Cortex: escalation-behaviour check run 2 | P1 | muse_1 | board MERGED | PR 3173 | disp ACTIVE_RECREATE | reg 8
TASK-P22-30 | Sentinel: approval-path live proof run 8 | P1 | muse_12 | board MERGED | PR 2804 | disp ACTIVE_RECREATE | reg 8
TASK-P22-300 | Sentinel: approval-path live proof run 33 | P1 | muse_15 | board MERGED | PR 3182 | disp ACTIVE_RECREATE | reg 8
TASK-P22-302 | Stratex: fill-ledger reconciliation run 40 | P1 | muse_tp9 | board MERGED | PR 3161 | disp ACTIVE_RECREATE | reg 8
TASK-P22-303 | Sentinel: approval-path live proof run 34 | P1 | muse_14 | board MERGED | PR 3165 | disp ACTIVE_RECREATE | reg 8
TASK-P22-305 | Stratex: fill-ledger reconciliation run 41 | P1 | muse_tp2 | board MERGED | PR 3162 | disp ACTIVE_RECREATE | reg 8
TASK-P22-306 | VyralX: supervised-cycle candidate pool run 38 | P1 | muse_8 | board MERGED | PR 3178 | disp ACTIVE_RECREATE | reg 8
TASK-P22-31 | VyralX: supervised-cycle candidate pool run 20 | P1 | muse_15 | board MERGED | PR 2806 | disp ACTIVE_RECREATE | reg 8
TASK-P22-310 | Stratex: fill-ledger reconciliation run 42 | P1 | muse_tp1 | board MERGED | PR 3189 | disp ACTIVE_RECREATE | reg 8
TASK-P22-312 | Forge: eleventh self-upgrade slice | P1 | muse_4 | board MERGED | PR 3177 | disp ACTIVE_RECREATE | reg 8
TASK-P22-313 | Sentinel: approval-path live proof run 35 | P1 | muse_17 | board MERGED | PR 3238 | disp ACTIVE_RECREATE | reg 8
TASK-P22-315 | Cortex: escalation-behaviour check run 3 | P1 | muse_2 | board MERGED | PR 3193 | disp ACTIVE_RECREATE | reg 8
TASK-P22-316 | VyralX: supervised-cycle candidate pool run 39 | P1 | muse_2 | board MERGED | PR 3206 | disp ACTIVE_RECREATE | reg 8
TASK-P22-318 | Stratex: fill-ledger reconciliation run 43 | P1 | muse_1 | board MERGED | PR 3181 | disp ACTIVE_RECREATE | reg 8
TASK-P22-319 | Sentinel: approval-path live proof run 36 | P1 | muse_tp1 | board MERGED | PR 3212 | disp ACTIVE_RECREATE | reg 8
TASK-P22-32 | Stratex: forward-window fill-ledger reconciliation run 17 | P1 | muse_10 | board MERGED | PR 2807 | disp ACTIVE_RECREATE | reg 8
TASK-P22-321 | Stratex: fill-ledger reconciliation run 44 | P1 | muse_tp9 | board MERGED | PR 3187 | disp ACTIVE_RECREATE | reg 8
TASK-P22-324 | Stratex: fill-ledger reconciliation run 45 | P1 | muse_4 | board MERGED | PR 3200 | disp ACTIVE_RECREATE | reg 8
TASK-P22-327 | Sentinel: approval-path live proof run 37 | P1 | muse_14 | board MERGED | PR 3196 | disp ACTIVE_RECREATE | reg 8
TASK-P22-328 | Stratex: fill-ledger reconciliation run 46 | P1 | muse_9 | board MERGED | PR 3201 | disp ACTIVE_RECREATE | reg 8
TASK-P22-331 | Sentinel: approval-path live proof run 38 | P1 | muse_1 | board MERGED | PR 3217 | disp ACTIVE_RECREATE | reg 8
TASK-P22-333 | VyralX: supervised-cycle candidate pool run 40 | P1 | muse_003 | board MERGED | PR 3270 | disp ACTIVE_RECREATE | reg 8
TASK-P22-338 | VyralX: supervised-cycle candidate pool run 41 | P1 | muse_2 | board MERGED | PR 3278 | disp ACTIVE_RECREATE | reg 8
TASK-P22-341 | Sentinel: approval-path live proof run 39 | P1 | muse_tp9 | board MERGED | PR 3224 | disp ACTIVE_RECREATE | reg 8
TASK-P22-343 | Sentinel: approval-path live proof run 40 | P1 | muse_tp10 | board MERGED | PR 3234 | disp ACTIVE_RECREATE | reg 8
TASK-P22-345 | Stratex: fill-ledger reconciliation run 47 | P1 | muse_9 | board MERGED | PR 3225 | disp ACTIVE_RECREATE | reg 8
TASK-P22-347 | VyralX: supervised-cycle candidate pool run 42 | P1 | muse_tp9 | board MERGED | PR 3275 | disp ACTIVE_RECREATE | reg 8
TASK-P22-349 | Cortex: escalation behaviour verification run 4 | P1 | muse_7 | board MERGED | PR 3231 | disp ACTIVE_RECREATE | reg 8
TASK-P22-35 | FRIDAY voice: VOI-027 calm-window acceptance probes | P1 | muse_tp2 | board MERGED | PR 2858 | disp ACTIVE_RECREATE | reg 8
TASK-P22-350 | FRIDAY: VOI-027 calm-window acceptance run 45 | P1 | muse_003 | board MERGED | PR 3241 | disp ACTIVE_RECREATE | reg 8
TASK-P22-351 | Stratex: fill-ledger reconciliation run 48 | P1 | muse_9 | board MERGED | PR 3235 | disp ACTIVE_RECREATE | reg 8
TASK-P22-353 | VyralX: supervised-cycle candidate pool run 43 | P1 | muse_11 | board MERGED | PR 3296 | disp ACTIVE_RECREATE | reg 8
TASK-P22-355 | Cortex: escalation behaviour verification run 5 | P1 | muse_7 | board MERGED | PR 3245 | disp ACTIVE_RECREATE | reg 8
TASK-P22-356 | FRIDAY: VOI-027 calm-window acceptance run 46 | P1 | muse_tp9 | board MERGED | PR 3247 | disp ACTIVE_RECREATE | reg 8
TASK-P22-357 | IntelX: fast-lane live proof run 14 | P1 | muse_10 | board MERGED | PR 3530 | disp ACTIVE_RECREATE | reg 8
TASK-P22-359 | Sentinel: approval-path live proof run 41 | P1 | muse_4 | board MERGED | PR 3246 | disp ACTIVE_RECREATE | reg 8
TASK-P22-361 | Stratex: forward-window fill-ledger reconciliation run 49 | P1 | muse_7 | board MERGED | PR 3254 | disp ACTIVE_RECREATE | reg 8
TASK-P22-363 | VyralX: supervised-cycle candidate pool run 52 | P1 | muse_1 | board MERGED | PR 3259 | disp ACTIVE_RECREATE | reg 8
TASK-P22-364 | Sentinel: approval-path live proof run 42 | P1 | muse_4 | board MERGED | PR 3263 | disp ACTIVE_RECREATE | reg 8
TASK-P22-365 | Cortex: escalation behaviour verification run 6 | P1 | muse_3 | board MERGED | PR 3261 | disp ACTIVE_RECREATE | reg 8
TASK-P22-367 | FRIDAY: VOI-027 calm-window acceptance run 47 | P1 | muse_15 | board MERGED | PR 3264 | disp ACTIVE_RECREATE | reg 8
TASK-P22-368 | Stratex: forward-window fill-ledger reconciliation run 50 | P1 | muse_7 | board MERGED | PR 3262 | disp ACTIVE_RECREATE | reg 8
TASK-P22-370 | Stratex: forward-window fill-ledger reconciliation run 51 | P1 | muse_17 | board MERGED | PR 3272 | disp ACTIVE_RECREATE | reg 8
TASK-P22-372 | Memora: three-section live proof run 39 | P1 | muse_tp12 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-373 | VyralX: supervised-cycle candidate pool run 41 | P1 | muse_002 | board MERGED | PR 3722 | disp ACTIVE_RECREATE | reg 8
TASK-P22-374 | FRIDAY: VOI-027 calm-window acceptance run 48 | P1 | muse_11 | board MERGED | PR 3279 | disp ACTIVE_RECREATE | reg 8
TASK-P22-375 | Sentinel: approval-path live proof run 20 | P1 | muse_002 | board MERGED | PR 3273 | disp ACTIVE_RECREATE | reg 8
TASK-P22-376 | Cortex: escalation behaviour verification run 7 | P1 | muse_tp1 | board MERGED | PR 3282 | disp ACTIVE_RECREATE | reg 8
TASK-P22-379 | Forge: first self-upgrade slice with live proof | P1 | muse_17 | board MERGED | PR 3363 | disp ACTIVE_RECREATE | reg 8
TASK-P22-381 | VyralX: supervised-cycle candidate pool run 44 | P1 | muse_17 | board MERGED | PR 3283 | disp ACTIVE_RECREATE | reg 8
TASK-P22-382 | Stratex: forward-window fill-ledger reconciliation run 52 | P1 | muse_7 | board MERGED | PR 3274 | disp ACTIVE_RECREATE | reg 8
TASK-P22-384 | Independent live verification of M12 P21-06 cycles 49-51 evidence | P1 | muse_20 | board MERGED | PR 3770 | disp ACTIVE_RECREATE | reg 8
TASK-P22-385 | FRIDAY: VOI-027 calm-window acceptance run 49 | P1 | muse_8 | board MERGED | PR 3327 | disp ACTIVE_RECREATE | reg 8
TASK-P22-388 | Stratex: forward-window fill-ledger reconciliation run 53 | P1 | muse_3 | board MERGED | PR 3286 | disp ACTIVE_RECREATE | reg 8
TASK-P22-389 | VyralX: supervised-cycle candidate pool run 45 | P1 | muse_003 | board MERGED | PR 3290 | disp ACTIVE_RECREATE | reg 8
TASK-P22-39 | VyralX: supervised-cycle candidate pool run 21 | P1 | muse_7 | board MERGED | PR 2812 | disp ACTIVE_RECREATE | reg 8
TASK-P22-392 | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 3 | P1 | muse_17 | board MERGED | PR 3299 | disp ACTIVE_RECREATE | reg 8
TASK-P22-393 | Stratex: forward-window fill-ledger reconciliation run 54 | P1 | muse_tp14 | board MERGED | PR 3305 | disp ACTIVE_RECREATE | reg 8
TASK-P22-394 | VyralX: supervised-cycle candidate pool run 46 | P1 | muse_10 | board MERGED | PR 3310 | disp ACTIVE_RECREATE | reg 8
TASK-P22-396 | IntelX: fast-lane live proof run 16 | P1 | muse_14 | board MERGED | PR 3438 | disp ACTIVE_RECREATE | reg 8
TASK-P22-398 | Cortex: escalation behaviour verification run 8 | P1 | muse_11 | board MERGED | PR 3302 | disp ACTIVE_RECREATE | reg 8
TASK-P22-40 | Stratex: forward-window fill-ledger reconciliation run 18 | P1 | muse_15 | board MERGED | PR 2816 | disp ACTIVE_RECREATE | reg 8
TASK-P22-400 | FRIDAY: VOI-027 calm-window acceptance run 49 | P1 | null | board BLOCKED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-402 | Sentinel: approval-path live proof run 2 | P1 | muse_11 | board MERGED | PR 3323 | disp ACTIVE_RECREATE | reg 8
TASK-P22-404 | Stratex: forward-window fill-ledger reconciliation run 55 | P1 | muse_tp1 | board MERGED | PR 3340 | disp ACTIVE_RECREATE | reg 8
TASK-P22-406 | VyralX: supervised-cycle candidate pool run 44 | P1 | muse_tp13 | board MERGED | PR 3360 | disp ACTIVE_RECREATE | reg 8
TASK-P22-409 | Cortex: escalation behaviour verification run 9 | P1 | muse_4 | board MERGED | PR 3314 | disp ACTIVE_RECREATE | reg 8
TASK-P22-413 | Stratex: forward-window fill-ledger reconciliation run 56 | P1 | muse_1 | board MERGED | PR 3329 | disp ACTIVE_RECREATE | reg 8
TASK-P22-415 | Cortex: escalation behaviour verification run 10 | P1 | muse_11 | board MERGED | PR 3332 | disp ACTIVE_RECREATE | reg 8
TASK-P22-416 | Stratex: forward-window fill-ledger reconciliation run 57 | P1 | muse_15 | board MERGED | PR 3348 | disp ACTIVE_RECREATE | reg 8
TASK-P22-417 | VyralX: supervised-cycle candidate pool run 45 | P1 | muse_11 | board MERGED | PR 3359 | disp ACTIVE_RECREATE | reg 8
TASK-P22-419 | Stratex: forward-window fill-ledger reconciliation run 58 | P1 | muse_13 | board MERGED | PR 3357 | disp ACTIVE_RECREATE | reg 8
TASK-P22-42 | Sentinel: approval-path live proof run 9 | P1 | muse_9 | board MERGED | PR 2819 | disp ACTIVE_RECREATE | reg 8
TASK-P22-420 | VyralX: supervised-cycle candidate pool run 47 | P1 | muse_tp14 | board MERGED | PR 3371 | disp ACTIVE_RECREATE | reg 8
TASK-P22-423 | Stratex: forward-window fill-ledger reconciliation run 59 | P1 | muse_15 | board MERGED | PR 3358 | disp ACTIVE_RECREATE | reg 8
TASK-P22-426 | VyralX: supervised-cycle candidate pool run 49 | P1 | muse_11 | board MERGED | PR 3415 | disp ACTIVE_RECREATE | reg 8
TASK-P22-427 | FRIDAY: VOI-027 calm-window acceptance run 50 | P1 | muse_7 | board MERGED | PR 3366 | disp ACTIVE_RECREATE | reg 8
TASK-P22-428 | Sentinel: approval-path live proof run 3 | P1 | muse_tp10 | board MERGED | PR 3373 | disp ACTIVE_RECREATE | reg 8
TASK-P22-430 | Stratex: fill-ledger reconciliation run 60 | P1 | muse_4 | board MERGED | PR 3368 | disp ACTIVE_RECREATE | reg 8
TASK-P22-431 | FRIDAY: VOI-027 calm-window acceptance run 51 | P1 | muse_7 | board MERGED | PR 3372 | disp ACTIVE_RECREATE | reg 8
TASK-P22-432 | VyralX: supervised-cycle candidate pool run 46 | P1 | muse_8 | board MERGED | PR 3374 | disp ACTIVE_RECREATE | reg 8
TASK-P22-434 | Inference: Gemini completion-time measurement on 9k-token prompts | P1 | muse_tp1 | board MERGED | PR 3381 | disp ACTIVE_RECREATE | reg 8
TASK-P22-435 | Futuris: forecast-quality scoring (last 3 cycles + oldest unscored) | P1 | muse_003 | board MERGED | PR 3404 | disp ACTIVE_RECREATE | reg 8
TASK-P22-437 | Futuris: forecast accuracy scoring cycle 49 | P1 | muse_003 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-438 | Memora: three-section live proof run 46 | P1 | muse_18 | board MERGED | PR 3384 | disp ACTIVE_RECREATE | reg 8
TASK-P22-439 | FRIDAY: VOI-027 calm-window acceptance run 52 | P1 | muse_7 | board MERGED | PR 3387 | disp ACTIVE_RECREATE | reg 8
TASK-P22-44 | VyralX: supervised-cycle candidate pool run 22 | P1 | muse_4 | board MERGED | PR 2826 | disp ACTIVE_RECREATE | reg 8
TASK-P22-440 | VyralX: supervised-cycle candidate pool run 48 | P1 | muse_10 | board MERGED | PR 3385 | disp ACTIVE_RECREATE | reg 8
TASK-P22-441 | Stratex: self-experiment judgement support - trial counter 3980 | P1 | muse_4 | board MERGED | PR 3377 | disp ACTIVE_RECREATE | reg 8
TASK-P22-443 | Sentinel: approval-path live proof run 4 (auto-approve + Telegram prompt) | P1 | muse_2 | board MERGED | PR 3618 | disp ACTIVE_RECREATE | reg 8
TASK-P22-444 | Cortex: post-#1054 escalation behaviour over last 48h of live logs | P1 | muse_3 | board MERGED | PR 3380 | disp ACTIVE_RECREATE | reg 8
TASK-P22-445 | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed | P1 | muse_6 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-448 | Cortex: post-#1054 escalation behaviour run 8 | P1 | muse_3 | board MERGED | PR 3390 | disp ACTIVE_RECREATE | reg 8
TASK-P22-449 | Inference: Gemini 9k-token timing window 4 | P1 | muse_19 | board MERGED | PR 3395 | disp ACTIVE_RECREATE | reg 8
TASK-P22-45 | Stratex: forward-window fill-ledger reconciliation run 19 | P1 | muse_7 | board MERGED | PR 2817 | disp ACTIVE_RECREATE | reg 8
TASK-P22-450 | VyralX: supervised-cycle candidate pool run 50 | P1 | muse_tp9 | board MERGED | PR 3400 | disp ACTIVE_RECREATE | reg 8
TASK-P22-451 | FRIDAY voice: VOI-027 calm-window acceptance run 53 | P1 | muse_15 | board MERGED | PR 3441 | disp ACTIVE_RECREATE | reg 8
TASK-P22-452 | Memora: three-section live proof run 47 | P1 | muse_17 | board MERGED | PR 3392 | disp ACTIVE_RECREATE | reg 8
TASK-P22-453 | Futuris: forecast accuracy scoring cycle 49 | P1 | muse_003 | board MERGED | PR 3393 | disp ACTIVE_RECREATE | reg 8
TASK-P22-454 | Sentinel: approval-path live proof run 5 | P1 | muse_tp4 | board MERGED | PR 3542 | disp ACTIVE_RECREATE | reg 8
TASK-P22-455 | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 7 | P1 | muse_1 | board MERGED | PR 3442 | disp ACTIVE_RECREATE | reg 8
TASK-P22-458 | Stratex: self-experiment judgement support trial 2 | P1 | muse_4 | board MERGED | PR 3407 | disp ACTIVE_RECREATE | reg 8
TASK-P22-460 | EARN: digital-product draft pack 2 (Payhip/Gumroad listing copy) | P1 | muse_16 | board MERGED | PR 3457 | disp ACTIVE_RECREATE | reg 8
TASK-P22-463 | Stratex: decl_0044 fresh-fill watch run 3 | P1 | muse_7 | board MERGED | PR 3401 | disp ACTIVE_RECREATE | reg 8
TASK-P22-464 | Cortex: post-#1054 escalation behaviour run 9 | P1 | muse_3 | board MERGED | PR 3406 | disp ACTIVE_RECREATE | reg 8
TASK-P22-465 | Inference: Gemini 9k-token timing window 5 | P1 | muse_1 | board MERGED | PR 3447 | disp ACTIVE_RECREATE | reg 8
TASK-P22-466 | Memora: three-section live proof run 48 | P1 | muse_17 | board MERGED | PR 3399 | disp ACTIVE_RECREATE | reg 8
TASK-P22-467 | FRIDAY voice: VOI-027 calm-window acceptance run 54 | P1 | muse_8 | board MERGED | PR 3413 | disp ACTIVE_RECREATE | reg 8
TASK-P22-468 | Memora: three-section live proof run 49 | P1 | muse_17 | board MERGED | PR 3409 | disp ACTIVE_RECREATE | reg 8
TASK-P22-469 | Sentinel: approval-path live proof run 28 | P1 | muse_002 | board MERGED | PR 3412 | disp ACTIVE_RECREATE | reg 8
TASK-P22-47 | VyralX: supervised-cycle candidate pool run 23 | P1 | muse_7 | board MERGED | PR 2829 | disp ACTIVE_RECREATE | reg 8
TASK-P22-470 | Stratex: decl_0044 fresh-fill watch run 4 | P1 | muse_7 | board MERGED | PR 3419 | disp ACTIVE_RECREATE | reg 8
TASK-P22-471 | Futuris: forecast-quality scoring cycle 50 | P1 | muse_003 | board MERGED | PR 3425 | disp ACTIVE_RECREATE | reg 8
TASK-P22-472 | VyralX: subtitle-short candidate pool run 51 | P1 | muse_10 | board MERGED | PR 3422 | disp ACTIVE_RECREATE | reg 8
TASK-P22-473 | IntelX: fast-lane live proof run 3 | P1 | muse_18 | board MERGED | PR 3414 | disp ACTIVE_RECREATE | reg 8
TASK-P22-474 | Inference: Gemini 9k-token timing window 6 | P1 | muse_tp5 | board MERGED | PR 3560 | disp ACTIVE_RECREATE | reg 8
TASK-P22-475 | Cortex: post-#1054 escalation behaviour run 10 | P1 | muse_3 | board MERGED | PR 3427 | disp ACTIVE_RECREATE | reg 8
TASK-P22-476 | FRIDAY voice: VOI-027 calm-window acceptance run 55 | P1 | muse_2 | board MERGED | PR 3443 | disp ACTIVE_RECREATE | reg 8
TASK-P22-477 | Forge: live-probe CLI keyed-mode live execution | P1 | muse_4 | board MERGED | PR 3417 | disp ACTIVE_RECREATE | reg 8
TASK-P22-478 | Memora: three-section production-verification cycle 2 | P1 | muse_tp14 | board MERGED | PR 3455 | disp ACTIVE_RECREATE | reg 8
TASK-P22-479 | Stratex: decl_0044 fresh-fill watch run 5 | P1 | muse_15 | board MERGED | PR 3420 | disp ACTIVE_RECREATE | reg 8
TASK-P22-48 | Stratex: forward-window fill-ledger reconciliation run 20 | P1 | muse_14 | board MERGED | PR 2851 | disp ACTIVE_RECREATE | reg 8
TASK-P22-480 | Memora: three-section live proof run 50 | P1 | muse_17 | board MERGED | PR 3416 | disp ACTIVE_RECREATE | reg 8
TASK-P22-481 | VyralX: subtitle-short candidate pool run 52 | P1 | muse_11 | board MERGED | PR 3454 | disp ACTIVE_RECREATE | reg 8
TASK-P22-482 | Futuris: forecast-quality scoring cycle 51 | P1 | muse_15 | board MERGED | PR 3429 | disp ACTIVE_RECREATE | reg 8
TASK-P22-483 | IntelX: fast-lane live proof run 4 | P1 | muse_tp8 | board MERGED | PR 3437 | disp ACTIVE_RECREATE | reg 8
TASK-P22-484 | Cortex: post-#1054 escalation behaviour run 11 | P1 | muse_7 | board MERGED | PR 3426 | disp ACTIVE_RECREATE | reg 8
TASK-P22-485 | Inference: Gemini 9k-token timing window 7 | P1 | muse_1 | board MERGED | PR 3433 | disp ACTIVE_RECREATE | reg 8
TASK-P22-486 | Stratex: decl_0044 fresh-fill watch run 6 | P1 | muse_tp1 | board MERGED | PR 3424 | disp ACTIVE_RECREATE | reg 8
TASK-P22-487 | FRIDAY voice: VOI-027 calm-window acceptance run 56 | P1 | muse_8 | board MERGED | PR 3435 | disp ACTIVE_RECREATE | reg 8
TASK-P22-488 | Sentinel: approval-path live proof run 29 | P1 | muse_002 | board MERGED | PR 3432 | disp ACTIVE_RECREATE | reg 8
TASK-P22-489 | Forge: live-probe CLI slice 3 (per-agent coverage) | P1 | muse_4 | board MERGED | PR 3430 | disp ACTIVE_RECREATE | reg 8
TASK-P22-490 | EARN: digital-product draft pack 3 (Payhip/Gumroad listing copy) | P1 | muse_16 | board MERGED | PR 3510 | disp ACTIVE_RECREATE | reg 8
TASK-P22-491 | Stratex: reconcile diverged per-host ledgers after S1 double-booking | P1 | muse_4 | board MERGED | PR 3449 | disp ACTIVE_RECREATE | reg 8
TASK-P22-492 | VyralX: subtitle-short candidate pool run 53 | P1 | muse_9 | board MERGED | PR 3453 | disp ACTIVE_RECREATE | reg 8
TASK-P22-493 | Futuris: forecast-quality scoring cycle 52 | P1 | muse_8 | board MERGED | PR 3456 | disp ACTIVE_RECREATE | reg 8
TASK-P22-494 | Stratex: decl_0044 fresh-fill watch run 7 | P1 | muse_tp9 | board MERGED | PR 3451 | disp ACTIVE_RECREATE | reg 8
TASK-P22-495 | FRIDAY voice: VOI-027 calm-window acceptance run 57 | P1 | muse_13 | board MERGED | PR 3468 | disp ACTIVE_RECREATE | reg 8
TASK-P22-496 | Cortex: escalation-ratio live check run 12 | P1 | muse_15 | board MERGED | PR 3458 | disp ACTIVE_RECREATE | reg 8
TASK-P22-497 | Inference: Gemini 9k-token timing window 8 | P1 | muse_18 | board MERGED | PR 3463 | disp ACTIVE_RECREATE | reg 8
TASK-P22-498 | P22-446 sequel: fire FRD-017 retry path + VOI-004 recovery ladder + FRD-015 probe | P1 | muse_13 | board MERGED | PR 3520 | disp ACTIVE_RECREATE | reg 8
TASK-P22-499 | Sentinel: approval-path live proof run 2 | P1 | muse_3 | board MERGED | PR 3460 | disp ACTIVE_RECREATE | reg 8
TASK-P22-50 | FRIDAY voice: VOI-027 calm-window acceptance run 35 | P1 | muse_4 | board MERGED | PR 2840 | disp ACTIVE_RECREATE | reg 8
TASK-P22-500 | Forge: live-probe CLI slice 4 | P1 | muse_1 | board MERGED | PR 3461 | disp ACTIVE_RECREATE | reg 8
TASK-P22-501 | CI path filters per agent subtree + per-job duration reporting | P1 | muse_16 | board MERGED | PR 3475 | disp ACTIVE_RECREATE | reg 8
TASK-P22-502 | VOI-027 acceptance-verdict support: independent live re-probe of run 56 (P22-487) | P1 | muse_20 | board MERGED | PR 3697 | disp ACTIVE_RECREATE | reg 8
TASK-P22-503 | Futuris: forecast-quality scoring cycle 53 | P1 | muse_15 | board MERGED | PR 3465 | disp ACTIVE_RECREATE | reg 8
TASK-P22-504 | Stratex: merge S1 4 broker SL/TP closes into the canonical book + re-file forward P&L | P1 | muse_4 | board MERGED | PR 3467 | disp ACTIVE_RECREATE | reg 8
TASK-P22-505 | Futuris: forecast-quality scoring cycle 54 | P1 | muse_18 | board MERGED | PR 3476 | disp ACTIVE_RECREATE | reg 8
TASK-P22-506 | FRIDAY voice: VOI-027 calm-window acceptance run 58 | P1 | muse_8 | board MERGED | PR 3478 | disp ACTIVE_RECREATE | reg 8
TASK-P22-507 | Cortex: escalation-ratio live check run 13 | P1 | muse_003 | board MERGED | PR 3471 | disp ACTIVE_RECREATE | reg 8
TASK-P22-508 | Memora: three-section production-verification cycle 3 | P1 | muse_14 | board MERGED | PR 3474 | disp ACTIVE_RECREATE | reg 8
TASK-P22-509 | Inference: Gemini 9k-token timing window 9 | P1 | muse_7 | board MERGED | PR 3470 | disp ACTIVE_RECREATE | reg 8
TASK-P22-51 | Sentinel: approval-path live proof run 10 | P1 | muse_9 | board MERGED | PR 2831 | disp ACTIVE_RECREATE | reg 8
TASK-P22-510 | VyralX: subtitle-short candidate pool run 54 | P1 | muse_15 | board MERGED | PR 3473 | disp ACTIVE_RECREATE | reg 8
TASK-P22-511 | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 8 | P1 | muse_17 | board MERGED | PR 3483 | disp ACTIVE_RECREATE | reg 8
TASK-P22-512 | Sentinel: approval-path live proof run 3 | P1 | muse_1 | board MERGED | PR 3480 | disp ACTIVE_RECREATE | reg 8
TASK-P22-513 | Futuris: forecast-quality scoring cycle 55 | P1 | muse_15 | board MERGED | PR 3487 | disp ACTIVE_RECREATE | reg 8
TASK-P22-514 | VyralX: subtitle-short candidate pool run 55 | P1 | muse_9 | board MERGED | PR 3538 | disp ACTIVE_RECREATE | reg 8
TASK-P22-515 | Inference: Gemini 9k-token timing window 10 | P1 | muse_15 | board MERGED | PR 3494 | disp ACTIVE_RECREATE | reg 8
TASK-P22-516 | Memora: three-section production-verification cycle 4 | P1 | muse_4 | board MERGED | PR 3486 | disp ACTIVE_RECREATE | reg 8
TASK-P22-517 | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 9 | P1 | muse_10 | board MERGED | PR 3501 | disp ACTIVE_RECREATE | reg 8
TASK-P22-518 | Cortex: escalation-ratio live check run 14 | P1 | muse_tp14 | board MERGED | PR 3484 | disp ACTIVE_RECREATE | reg 8
TASK-P22-519 | Sentinel: approval-path live proof run 4 | P1 | muse_15 | board MERGED | PR 3514 | disp ACTIVE_RECREATE | reg 8
TASK-P22-520 | FRIDAY voice: VOI-027 calm-window acceptance run 59 | P1 | muse_7 | board MERGED | PR 3489 | disp ACTIVE_RECREATE | reg 8
TASK-P22-521 | Stratex: decl_0044 fresh-fill watch run 8 | P1 | muse_tp10 | board MERGED | PR 3481 | disp ACTIVE_RECREATE | reg 8
TASK-P22-522 | Futuris: forecast-quality scoring cycle 56 | P1 | muse_14 | board MERGED | PR 3500 | disp ACTIVE_RECREATE | reg 8
TASK-P22-523 | Memora: three-section production-verification cycle 5 | P1 | muse_3 | board MERGED | PR 3495 | disp ACTIVE_RECREATE | reg 8
TASK-P22-524 | Cortex: escalation-ratio live check run 15 | P1 | muse_tp14 | board MERGED | PR 3509 | disp ACTIVE_RECREATE | reg 8
TASK-P22-525 | Sentinel: approval-path live proof run 6 | P1 | muse_1 | board MERGED | PR 3524 | disp ACTIVE_RECREATE | reg 8
TASK-P22-526 | VyralX: subtitle-short candidate pool run 56 | P1 | muse_tp10 | board MERGED | PR 3504 | disp ACTIVE_RECREATE | reg 8
TASK-P22-527 | FRIDAY voice: VOI-027 calm-window acceptance run 60 | P1 | muse_7 | board MERGED | PR 3523 | disp ACTIVE_RECREATE | reg 8
TASK-P22-528 | Stratex: decl_0044 fresh-fill watch run 9 | P1 | muse_tp12 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-529 | Inference: Gemini 9k-token timing window 11 | P1 | muse_1 | board MERGED | PR 3502 | disp ACTIVE_RECREATE | reg 8
TASK-P22-530 | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 10 | P1 | muse_17 | board MERGED | PR 3513 | disp ACTIVE_RECREATE | reg 8
TASK-P22-531 | IntelX: fast-lane live proof run 3 | P1 | muse_18 | board MERGED | PR 3498 | disp ACTIVE_RECREATE | reg 8
TASK-P22-532 | Stratex: venue-governed ledger reconciliation (Gemini AC-01 to AC-10) | P1 | muse_003 | board MERGED | PR 3511 | disp ACTIVE_RECREATE | reg 8
TASK-P22-533 | EARN: digital-product draft pack 4 (Payhip/Gumroad listing copy) | P1 | muse_tp10 | board MERGED | PR 3535 | disp ACTIVE_RECREATE | reg 8
TASK-P22-534 | Stratex: single-authoritative-daemon 24h soak watch | P1 | muse_002 | board MERGED | PR 3496 | disp ACTIVE_RECREATE | reg 8
TASK-P22-535 | REL: board validator evidence gate - terminal flips rejected without all five evidence keys | P1 | muse_16 | board MERGED | PR 3527 | disp ACTIVE_RECREATE | reg 8
TASK-P22-536 | Stratex: decl_0044 fresh-fill watch run 9 | P1 | muse_tp1 | board MERGED | PR 3526 | disp ACTIVE_RECREATE | reg 8
TASK-P22-537 | VOI-004: recovery-ladder fix (follow-up of P22-498 PARTIAL) | P1 | muse_13 | board MERGED | PR 3536 | disp ACTIVE_RECREATE | reg 8
TASK-P22-538 | Brain: work-request drafting must recall Memora before routing to email (follow-up of MEM-CANON-04 finding 3) | P1 | muse_2 | board MERGED | PR 3566 | disp ACTIVE_RECREATE | reg 8
TASK-P22-539 | Oracle Server 2: disk-growth investigation (16G free/69% to 11G free/79%) | P1 | muse_7 | board MERGED | PR 3531 | disp ACTIVE_RECREATE | reg 8
TASK-P22-54 | Stratex: forward-window fill-ledger reconciliation run 21 | P1 | muse_10 | board MERGED | PR 2836 | disp ACTIVE_RECREATE | reg 8
TASK-P22-540 | Memora: universal-memory adoption sweep after MEM-CANON-04 | P1 | muse_17 | board MERGED | PR 3544 | disp ACTIVE_RECREATE | reg 8
TASK-P22-541 | Cortex: escalation-ratio live check run 16 | P1 | muse_tp14 | board MERGED | PR 3534 | disp ACTIVE_RECREATE | reg 8
TASK-P22-542 | Sentinel: approval-path live proof run 7 | P1 | muse_tp11 | board MERGED | PR 3545 | disp ACTIVE_RECREATE | reg 8
TASK-P22-543 | Memora: three-section live proof run 40 | P1 | muse_1 | board MERGED | PR 3539 | disp ACTIVE_RECREATE | reg 8
TASK-P22-544 | VyralX: supervised-cycle candidate pool run 42 | P1 | null | board BLOCKED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-545 | Oracle Server 2: disk-growth cause + reclaim | P1 | muse_tp10 | board MERGED | PR 3554 | disp ACTIVE_RECREATE | reg 8
TASK-P22-546 | IntelX: fast-lane live proof run 15 | P1 | muse_10 | board MERGED | PR 3547 | disp ACTIVE_RECREATE | reg 8
TASK-P22-547 | VOI-027: calm-window acceptance run 50 | P1 | muse_3 | board MERGED | PR 3543 | disp ACTIVE_RECREATE | reg 8
TASK-P22-548 | CI voice-regressions failure ruling (main be6fb6c8, run 47192505520) | P1 | muse_18 | board MERGED | PR 3571 | disp ACTIVE_RECREATE | reg 8
TASK-P22-549 | Stratex: decl_0044 fresh-fill watch run 10 | P1 | muse_18 | board MERGED | PR 3600 | disp ACTIVE_RECREATE | reg 8
TASK-P22-550 | VOI-027: calm-window acceptance run 51 | P1 | muse_17 | board MERGED | PR 3563 | disp ACTIVE_RECREATE | reg 8
TASK-P22-551 | Inference: Gemini 9k-token completion timing + routing deadline | P1 | muse_tp4 | board MERGED | PR 3559 | disp ACTIVE_RECREATE | reg 8
TASK-P22-552 | Futuris: forecast accuracy scoring | P1 | muse_tp10 | board MERGED | PR 3580 | disp ACTIVE_RECREATE | reg 8
TASK-P22-553 | IntelX: fast-lane live proof run 16 | P1 | muse_tp1 | board MERGED | PR 3558 | disp ACTIVE_RECREATE | reg 8
TASK-P22-554 | Memora: three-section live proof run 41 | P1 | muse_1 | board MERGED | PR 3570 | disp ACTIVE_RECREATE | reg 8
TASK-P22-555 | Forge: ship the one tool another agent is blocked on | P1 | muse_2 | board MERGED | PR 3555 | disp ACTIVE_RECREATE | reg 8
TASK-P22-556 | Sentinel: approval-path live proof run 8 | P1 | muse_003 | board MERGED | PR 3550 | disp ACTIVE_RECREATE | reg 8
TASK-P22-557 | Cortex: escalation-ratio live check run 17 | P1 | muse_tp14 | board MERGED | PR 3551 | disp ACTIVE_RECREATE | reg 8
TASK-P22-558 | VyralX: subtitle Short quality review vs owner reference spec | P1 | muse_9 | board MERGED | PR 3581 | disp ACTIVE_RECREATE | reg 8
TASK-P22-559 | Integration: FRIDAY -> Inference -> Memora/IntelX end-to-end timed request | P1 | muse_11 | board MERGED | PR 3549 | disp ACTIVE_RECREATE | reg 8
TASK-P22-56 | Stratex: forward-window fill-ledger reconciliation run 22 | P1 | muse_tp10 | board MERGED | PR 2842 | disp ACTIVE_RECREATE | reg 8
TASK-P22-560 | EARN: digital-product draft pack 5 (Payhip/Gumroad listing copy) | P1 | muse_2 | board MERGED | PR 3591 | disp ACTIVE_RECREATE | reg 8
TASK-P22-561 | Stratex: decl_0044 fresh-fill watch run 11 | P1 | muse_tp4 | board MERGED | PR 3582 | disp ACTIVE_RECREATE | reg 8
TASK-P22-562 | Forge: first self-upgrade slice with live proof | P1 | muse_2 | board MERGED | PR 3556 | disp ACTIVE_RECREATE | reg 8
TASK-P22-563 | Fleet CD: S2 deploy failure diagnosis (run 47204924780) | P1 | muse_16 | board MERGED | PR 3565 | disp ACTIVE_RECREATE | reg 8
TASK-P22-564 | Memora: three-section live proof run 42 | P1 | muse_15 | board MERGED | PR 3586 | disp ACTIVE_RECREATE | reg 8
TASK-P22-565 | VOI-027: calm-window acceptance run 52 | P1 | muse_17 | board MERGED | PR 3637 | disp ACTIVE_RECREATE | reg 8
TASK-P22-566 | IntelX: fast-lane live proof run 17 | P1 | muse_17 | board MERGED | PR 3584 | disp ACTIVE_RECREATE | reg 8
TASK-P22-567 | Sentinel: approval-path live proof run 9 | P1 | muse_003 | board MERGED | PR 3576 | disp ACTIVE_RECREATE | reg 8
TASK-P22-568 | Cortex: escalation-ratio live check run 18 | P1 | muse_8 | board MERGED | PR 3577 | disp ACTIVE_RECREATE | reg 8
TASK-P22-569 | Futuris: scheduler-cycle forecast verification (cycles 73+) | P1 | muse_tp14 | board MERGED | PR 3589 | disp ACTIVE_RECREATE | reg 8
TASK-P22-57 | VyralX: supervised-cycle candidate pool run 24 | P1 | muse_7 | board MERGED | PR 2839 | disp ACTIVE_RECREATE | reg 8
TASK-P22-570 | VOI-027: calm-window acceptance run 53 | P1 | muse_1 | board MERGED | PR 3650 | disp ACTIVE_RECREATE | reg 8
TASK-P22-571 | Stratex: decl_0044 fresh-fill watch run 12 | P1 | muse_tp13 | board MERGED | PR 3579 | disp ACTIVE_RECREATE | reg 8
TASK-P22-572 | Memora: three-section live proof run 43 | P1 | muse_3 | board MERGED | PR 3569 | disp ACTIVE_RECREATE | reg 8
TASK-P22-573 | Sentinel: approval-path live proof run 10 | P1 | muse_8 | board MERGED | PR 3661 | disp ACTIVE_RECREATE | reg 8
TASK-P22-574 | Cortex: escalation-ratio live check run 19 | P1 | muse_8 | board MERGED | PR 3588 | disp ACTIVE_RECREATE | reg 8
TASK-P22-575 | Futuris: scheduler-cycle forecast verification (cycles 76+) | P1 | muse_003 | board MERGED | PR 3593 | disp ACTIVE_RECREATE | reg 8
TASK-P22-576 | VOI-027: calm-window acceptance run 54 | P1 | muse_tp10 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-577 | Stratex: decl_0044 fresh-fill watch run 13 | P1 | muse_tp4 | board MERGED | PR 3594 | disp ACTIVE_RECREATE | reg 8
TASK-P22-578 | Memora: three-section live proof run 44 | P1 | muse_3 | board MERGED | PR 3578 | disp ACTIVE_RECREATE | reg 8
TASK-P22-579 | Memora: fast-path timeout cause - P22-559 follow-up | P1 | muse_10 | board MERGED | PR 3597 | disp ACTIVE_RECREATE | reg 8
TASK-P22-58 | Sentinel: approval-path live proof run 11 | P1 | muse_15 | board MERGED | PR 2850 | disp ACTIVE_RECREATE | reg 8
TASK-P22-580 | IntelX: synthesis_failed_cited_findings diagnosis - P22-559 follow-up | P1 | muse_15 | board MERGED | PR 3595 | disp ACTIVE_RECREATE | reg 8
TASK-P22-581 | Inference: dispatch-hop question - P22-559 follow-up | P1 | muse_17 | board MERGED | PR 3612 | disp ACTIVE_RECREATE | reg 8
TASK-P22-582 | Stratex: decl_0044 fresh-fill watch run 14 | P1 | muse_tp4 | board MERGED | PR 3611 | disp ACTIVE_RECREATE | reg 8
TASK-P22-583 | VOI-027: calm-window acceptance run 55 | P1 | muse_tp10 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-584 | Futuris: scheduler-cycle forecast verification (cycles 77+) | P1 | muse_tp10 | board MERGED | PR 3596 | disp ACTIVE_RECREATE | reg 8
TASK-P22-585 | Memora: three-section live proof run 43 | P1 | muse_10 | board MERGED | PR 3655 | disp ACTIVE_RECREATE | reg 8
TASK-P22-586 | Cortex: escalation-ratio live check run 20 | P1 | muse_tp8 | board MERGED | PR 3621 | disp ACTIVE_RECREATE | reg 8
TASK-P22-588 | VyralX: supervised-cycle candidate pool run 42 | P1 | muse_9 | board MERGED | PR 3604 | disp ACTIVE_RECREATE | reg 8
TASK-P22-589 | Inference: Gemini completion time on ~9k-token prompts (INF-019 follow-up) - window 12 | P1 | muse_1 | board MERGED | PR 3592 | disp ACTIVE_RECREATE | reg 8
TASK-P22-59 | FRIDAY voice: VOI-027 calm-window acceptance run 36 | P1 | muse_tp1 | board MERGED | PR 2847 | disp ACTIVE_RECREATE | reg 8
TASK-P22-590 | Integration: one real request FRIDAY to Inference to Memora/IntelX and back, timed | P1 | muse_tp14 | board MERGED | PR 3598 | disp ACTIVE_RECREATE | reg 8
TASK-P22-591 | Futuris: score the oldest unscored forecasts against outcomes + verify the last 3 scheduler cycles | P1 | muse_tp13 | board MERGED | PR 3608 | disp ACTIVE_RECREATE | reg 8
TASK-P22-592 | Stratex: decl_0044 ensemble module deploy + allowed-strategy list + live smoke test | P1 | muse_8 | board MERGED | PR 3610 | disp ACTIVE_RECREATE | reg 8
TASK-P22-593 | FRIDAY: 512M MemoryMax fix - name the allocator, raise the cap, prove a kill-free window | P1 | muse_8 | board MERGED | PR 3626 | disp ACTIVE_RECREATE | reg 8
TASK-P22-594 | Futuris: diagnose the cycle-76 batch-of-8 gap (confirmed real) | P1 | muse_003 | board MERGED | PR 3627 | disp ACTIVE_RECREATE | reg 8
TASK-P22-595 | Inference: Gemini 9k-token timing window 13 | P1 | muse_1 | board MERGED | PR 3603 | disp ACTIVE_RECREATE | reg 8
TASK-P22-596 | Memora: three-section live proof run 44 | P1 | muse_10 | board MERGED | PR 3641 | disp ACTIVE_RECREATE | reg 8
TASK-P22-597 | IntelX: synthesis_failed follow-up run (sequel of P22-580) | P1 | muse_15 | board MERGED | PR 3605 | disp ACTIVE_RECREATE | reg 8
TASK-P22-598 | VyralX: subtitle Short #4 (meaning-gated, subtitle-only lane) | P1 | muse_9 | board MERGED | PR 3636 | disp ACTIVE_RECREATE | reg 8
TASK-P22-599 | Cortex: escalation-ratio live check run 21 | P1 | muse_tp8 | board MERGED | PR 3645 | disp ACTIVE_RECREATE | reg 8
TASK-P22-600 | Sentinel: approval-path live proof run 11 | P1 | muse_tp9 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-601 | EARN: Fourthwall checkpoint 2 - first product listed LIVE on the free storefront | P1 | muse_2 | board MERGED | PR 3646 | disp ACTIVE_RECREATE | reg 8
TASK-P22-602 | Futuris: scheduler-cycle forecast verification (cycles 78+) | P1 | muse_tp10 | board MERGED | PR 3616 | disp ACTIVE_RECREATE | reg 8
TASK-P22-603 | Integration: second real request FRIDAY to Inference to Memora/IntelX and back, timed | P1 | muse_tp4 | board MERGED | PR 3871 | disp ACTIVE_RECREATE | reg 8
TASK-P22-605 | Futuris: scoring run 2 - next unscored cohort + cycle verification | P1 | null | board MERGED | PR 3635 | disp ACTIVE_RECREATE | reg 8
TASK-P22-606 | Stratex: decl_0044 fresh-fill watch run 15 | P1 | muse_tp4 | board MERGED | PR 3640 | disp ACTIVE_RECREATE | reg 8
TASK-P22-607 | Futuris: scheduler-cycle forecast verification (cycles 79+) | P1 | muse_tp1 | board MERGED | PR 3625 | disp ACTIVE_RECREATE | reg 8
TASK-P22-608 | VyralX: subtitle Short #5 (meaning-gated, subtitle-only lane) | P1 | muse_tp9 | board MERGED | PR 3676 | disp ACTIVE_RECREATE | reg 8
TASK-P22-609 | Memora: three-section live proof run 45 | P1 | muse_15 | board MERGED | PR 3639 | disp ACTIVE_RECREATE | reg 8
TASK-P22-610 | Cortex: escalation-ratio live check run 22 | P1 | muse_tp4 | board MERGED | PR 3617 | disp ACTIVE_RECREATE | reg 8
TASK-P22-611 | Sentinel: approval-path live proof run 12 | P1 | muse_2 | board MERGED | PR 3748 | disp ACTIVE_RECREATE | reg 8
TASK-P22-612 | Inference: Gemini 9k-token timing window 14 | P1 | muse_1 | board MERGED | PR 3609 | disp ACTIVE_RECREATE | reg 8
TASK-P22-613 | Integration: third real request FRIDAY to Inference to Memora/IntelX and back, timed | P1 | muse_1 | board MERGED | PR 3620 | disp ACTIVE_RECREATE | reg 8
TASK-P22-614 | IntelX: tighten the draft contract - verbatim source wording (fix #4 from P22-597) | P1 | muse_15 | board MERGED | PR 3622 | disp ACTIVE_RECREATE | reg 8
TASK-P22-615 | Reliability: fix fleet-state newest-two retention rule so coordinator-held bundles survive routine runs | P1 | muse_tp4 | board MERGED | PR 3633 | disp ACTIVE_RECREATE | reg 8
TASK-P22-616 | Sentinel: approval-path live proof run 13 | P1 | muse_11 | board MERGED | PR 3630 | disp ACTIVE_RECREATE | reg 8
TASK-P22-617 | Futuris: scoring run 3 - next unscored cohort + cycle verification | P1 | muse_tp1 | board MERGED | PR 3649 | disp ACTIVE_RECREATE | reg 8
TASK-P22-618 | Cortex: escalation-ratio live check run 23 | P1 | muse_tp10 | board MERGED | PR 3654 | disp ACTIVE_RECREATE | reg 8
TASK-P22-619 | Sentinel: approval-path live proof run 14 | P1 | muse_8 | board MERGED | PR 3642 | disp ACTIVE_RECREATE | reg 8
TASK-P22-620 | VyralX: subtitle Short #6 (meaning-gated, subtitle-only lane) | P1 | muse_15 | board MERGED | PR 3741 | disp ACTIVE_RECREATE | reg 8
TASK-P22-621 | Memora: three-section live proof run 46 | P1 | muse_11 | board MERGED | PR 3670 | disp ACTIVE_RECREATE | reg 8
TASK-P22-622 | VOI-027: calm-window acceptance run 56 | P1 | muse_003 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-623 | Stratex: decl_0044 fresh-fill watch run 16 | P1 | muse_003 | board MERGED | PR 3643 | disp ACTIVE_RECREATE | reg 8
TASK-P22-624 | Futuris: scoring run 4 - next unscored cohort + cycle verification | P1 | muse_tp9 | board MERGED | PR 3699 | disp ACTIVE_RECREATE | reg 8
TASK-P22-625 | Cortex: escalation-ratio live check run 24 | P1 | muse_tp11 | board MERGED | PR 3660 | disp ACTIVE_RECREATE | reg 8
TASK-P22-626 | Sentinel: approval-path live proof run 15 | P1 | muse_tp13 | board MERGED | PR 3648 | disp ACTIVE_RECREATE | reg 8
TASK-P22-627 | Memora: three-section live proof run 47 | P1 | muse_tp13 | board MERGED | PR 3664 | disp ACTIVE_RECREATE | reg 8
TASK-P22-628 | VOI-027: calm-window acceptance run 57 | P1 | muse_tp12 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-629 | Stratex: decl_0044 fresh-fill watch run 17 | P1 | muse_tp4 | board MERGED | PR 3658 | disp ACTIVE_RECREATE | reg 8
TASK-P22-630 | VyralX: subtitle Short #7 (meaning-gated, subtitle-only lane) | P1 | muse_002 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-631 | Integration: third real request FRIDAY to Inference to Memora/IntelX and back, timed | P1 | muse_9 | board MERGED | PR 3693 | disp ACTIVE_RECREATE | reg 8
TASK-P22-632 | IntelX: fast-lane live proof run 3 | P1 | muse_tp1 | board MERGED | PR 3690 | disp ACTIVE_RECREATE | reg 8
TASK-P22-633 | Inference: routing-deadline measurement run 2 | P1 | muse_tp1 | board MERGED | PR 3711 | disp ACTIVE_RECREATE | reg 8
TASK-P22-634 | VyralX: subtitle Short #8 (meaning-gated, subtitle-only lane) | P1 | muse_11 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-635 | Futuris: scoring run 5 - next unscored cohort + cycle verification | P1 | muse_9 | board MERGED | PR 3663 | disp ACTIVE_RECREATE | reg 8
TASK-P22-636 | Cortex: escalation-ratio live check run 25 | P1 | muse_9 | board MERGED | PR 3706 | disp ACTIVE_RECREATE | reg 8
TASK-P22-637 | Sentinel: approval-path live proof run 16 | P1 | muse_8 | board MERGED | PR 3671 | disp ACTIVE_RECREATE | reg 8
TASK-P22-638 | Memora: three-section live proof run 48 | P1 | muse_tp13 | board MERGED | PR 3684 | disp ACTIVE_RECREATE | reg 8
TASK-P22-639 | REL-096: restore protected backup bundles on S2 (095329Z + 101035Z) | P0 | muse_tp8 | board MERGED | PR 3675 | disp ACTIVE_RECREATE | reg 8
TASK-P22-64 | VyralX: supervised-cycle candidate pool run 25 | P1 | muse_7 | board MERGED | PR 2843 | disp ACTIVE_RECREATE | reg 8
TASK-P22-640 | VOI-027: calm-window acceptance run 58 | P1 | muse_003 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-641 | Memora: three-section live proof run 49 | P1 | muse_8 | board MERGED | PR 3728 | disp ACTIVE_RECREATE | reg 8
TASK-P22-642 | Sentinel: approval-path live proof run 17 | P1 | muse_tp5 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-643 | Futuris: scoring run 6 - next unscored cohort + cycle verification | P1 | muse_002 | board MERGED | PR 3743 | disp ACTIVE_RECREATE | reg 8
TASK-P22-644 | Cortex: escalation-ratio live check run 26 | P1 | muse_9 | board MERGED | PR 3784 | disp ACTIVE_RECREATE | reg 8
TASK-P22-645 | IntelX: fast-lane live proof run 4 | P1 | muse_002 | board MERGED | PR 3733 | disp ACTIVE_RECREATE | reg 8
TASK-P22-646 | VOI-027: calm-window acceptance run 59 | P1 | muse_tp12 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-647 | Memora: three-section live proof run 50 | P1 | muse_003 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-648 | Sentinel: approval-path live proof run 18 | P1 | muse_15 | board MERGED | PR 3688 | disp ACTIVE_RECREATE | reg 8
TASK-P22-649 | Futuris: scoring run 7 - next unscored cohort + cycle verification | P1 | muse_2 | board MERGED | PR 3665 | disp ACTIVE_RECREATE | reg 8
TASK-P22-650 | Cortex: escalation-ratio live check run 27 | P1 | muse_3 | board MERGED | PR 3805 | disp ACTIVE_RECREATE | reg 8
TASK-P22-651 | IntelX: fast-lane live proof run 5 | P1 | muse_15 | board MERGED | PR 3669 | disp ACTIVE_RECREATE | reg 8
TASK-P22-652 | Stratex: decl_0044 fresh-fill watch run 18 | P1 | muse_1 | board MERGED | PR 3667 | disp ACTIVE_RECREATE | reg 8
TASK-P22-653 | VyralX: supervised-cycle candidate pool run 47 | P1 | muse_15 | board MERGED | PR 3681 | disp ACTIVE_RECREATE | reg 8
TASK-P22-654 | Stratex: decl_0044 fresh-fill watch run 19 | P1 | muse_1 | board MERGED | PR 3679 | disp ACTIVE_RECREATE | reg 8
TASK-P22-655 | VOI-027: calm-window acceptance run 60 | P1 | muse_15 | board MERGED | PR 3725 | disp ACTIVE_RECREATE | reg 8
TASK-P22-656 | Cortex: escalation-ratio live check run 28 | P1 | muse_2 | board MERGED | PR 3752 | disp ACTIVE_RECREATE | reg 8
TASK-P22-657 | Memora: three-section live proof run 51 | P1 | muse_tp1 | board MERGED | PR 3677 | disp ACTIVE_RECREATE | reg 8
TASK-P22-658 | Sentinel: approval-path live proof run 19 | P1 | muse_tp4 | board MERGED | PR 3673 | disp ACTIVE_RECREATE | reg 8
TASK-P22-659 | Futuris: scoring run 8 - next unscored cohort + cycle verification | P1 | muse_tp1 | board MERGED | PR 3765 | disp ACTIVE_RECREATE | reg 8
TASK-P22-66 | Sentinel: approval-path live proof run 12 | P1 | muse_4 | board MERGED | PR 2854 | disp ACTIVE_RECREATE | reg 8
TASK-P22-660 | Integration: fourth real request FRIDAY to Inference to Memora/IntelX and back, timed | P1 | muse_13 | board MERGED | PR 3822 | disp ACTIVE_RECREATE | reg 8
TASK-P22-661 | Forge: next self-upgrade slice with live proof (sequel of FRG-035) | P1 | muse_18 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-662 | IntelX: fast-lane live proof run 6 | P1 | muse_12 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-663 | Cortex: escalation-ratio live check run 29 | P1 | muse_5 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-664 | Memora: three-section live proof run 52 | P1 | muse_tp3 | board MERGED | PR 3861 | disp ACTIVE_RECREATE | reg 8
TASK-P22-665 | VOI-027: calm-window acceptance run 61 | P1 | muse_x1 | board MERGED | PR 3843 | disp ACTIVE_RECREATE | reg 8
TASK-P22-666 | REL: roster-validator 5-minute timeout flake - root-cause and fix | P1 | muse_11 | board MERGED | PR 3695 | disp ACTIVE_RECREATE | reg 8
TASK-P22-667 | FRIDAY: OOM-kill fix - name allocator, land approved 512M MemoryMax, kill-free window | P1 | muse_002 | board MERGED | PR 3859 | disp ACTIVE_RECREATE | reg 8
TASK-P22-668 | VyralX: subtitle Short candidate-pool run - next 10, machine QA gates | P1 | muse_tp13 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-669 | Sentinel: startup self-check + backup manifest verification run 2 | P1 | muse_tp11 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-67 | Stratex: forward-window fill-ledger reconciliation run 23 | P1 | muse_tp10 | board MERGED | PR 2857 | disp ACTIVE_RECREATE | reg 8
TASK-P22-670 | OBS-002 (c): file S2 tracked Forge test mods as a Forge PR (or rule discard) | P1 | muse_2 | board MERGED | PR 3674 | disp ACTIVE_RECREATE | reg 8
TASK-P22-671 | Cortex: escalation-ratio live check run 30 | P1 | muse_8 | board MERGED | PR 3811 | disp ACTIVE_RECREATE | reg 8
TASK-P22-672 | Memora: three-section live proof run 53 | P1 | muse_tp8 | board MERGED | PR 3786 | disp ACTIVE_RECREATE | reg 8
TASK-P22-673 | Sentinel: approval-path live proof run 20 | P1 | muse_2 | board MERGED | PR 3758 | disp ACTIVE_RECREATE | reg 8
TASK-P22-674 | Futuris: scoring run 9 - next unscored cohort + cycle verification | P1 | muse_14 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-675 | Integration: fifth real request FRIDAY to Inference to Memora/IntelX and back, timed | P1 | muse_tp10 | board MERGED | PR 3689 | disp ACTIVE_RECREATE | reg 8
TASK-P22-676 | Forge: next self-upgrade slice with live proof (sequel of P22-661) | P1 | muse_tp13 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-677 | IntelX: fast-lane live proof run 7 | P1 | muse_tp2 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-678 | Cortex: escalation-ratio live check run 31 | P1 | muse_tp10 | board MERGED | PR 3756 | disp ACTIVE_RECREATE | reg 8
TASK-P22-679 | Memora: three-section live proof run 54 | P1 | muse_tp4 | board MERGED | PR 3700 | disp ACTIVE_RECREATE | reg 8
TASK-P22-680 | VOI-027: calm-window acceptance run 62 | P1 | muse_tp5 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-681 | Stratex: decl_0044 fresh-fill watch run 20 | P1 | muse_tp8 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-682 | EARN: gig copy pack 9 (next service, free-only) | P1 | muse_tp8 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-683 | Cortex: escalation-ratio live check run 32 | P1 | muse_3 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-684 | Memora: three-section live proof run 55 | P1 | muse_2 | board MERGED | PR 3742 | disp ACTIVE_RECREATE | reg 8
TASK-P22-685 | Sentinel: approval-path live proof run 21 | P1 | muse_tp4 | board MERGED | PR 3709 | disp ACTIVE_RECREATE | reg 8
TASK-P22-686 | Futuris: scoring run 10 - next unscored cohort + cycle verification | P1 | muse_20 | board CLOSED | PR 3799 | disp ACTIVE_RECREATE | reg 8
TASK-P22-687 | Integration: sixth real request FRIDAY to Inference to Memora/IntelX and back, timed | P1 | muse_20 | board MERGED | PR 3730 | disp ACTIVE_RECREATE | reg 8
TASK-P22-688 | Forge: next self-upgrade slice with live proof (sequel of P22-676) | P1 | muse_2 | board MERGED | PR 3686 | disp ACTIVE_RECREATE | reg 8
TASK-P22-689 | IntelX: fast-lane live proof run 8 | P1 | muse_12 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-69 | VyralX: supervised-cycle candidate pool run 26 | P1 | muse_7 | board MERGED | PR 2853 | disp ACTIVE_RECREATE | reg 8
TASK-P22-690 | VOI-027: calm-window acceptance run 63 | P1 | muse_6 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-691 | Stratex: decl_0044 fresh-fill watch run 21 | P1 | muse_13 | board MERGED | PR 3777 | disp ACTIVE_RECREATE | reg 8
TASK-P22-692 | Memora: three-section live proof run 56 | P1 | muse_2 | board MERGED | PR 3744 | disp ACTIVE_RECREATE | reg 8
TASK-P22-693 | Cortex: escalation-ratio live check run 33 | P1 | muse_tp1 | board MERGED | PR 3776 | disp ACTIVE_RECREATE | reg 8
TASK-P22-694 | Memora: three-section live proof run 57 | P1 | muse_8 | board MERGED | PR 3749 | disp ACTIVE_RECREATE | reg 8
TASK-P22-695 | Sentinel: approval-path live proof run 22 | P1 | muse_3 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-696 | Memora: three-section live proof run 58 | P1 | muse_11 | board MERGED | PR 3683 | disp ACTIVE_RECREATE | reg 8
TASK-P22-697 | Cortex: escalation-ratio live check run 34 | P1 | muse_9 | board MERGED | PR 3793 | disp ACTIVE_RECREATE | reg 8
TASK-P22-698 | Futuris: scoring run 11 - next unscored cohort + cycle verification | P1 | muse_12 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-699 | Cortex: escalation-ratio live check run 35 | P1 | muse_8 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-70 | Stratex: forward-window fill-ledger reconciliation run 24 | P1 | muse_10 | board MERGED | PR 2875 | disp ACTIVE_RECREATE | reg 8
TASK-P22-700 | Memora: three-section live proof run 59 | P1 | muse_11 | board MERGED | PR 3687 | disp ACTIVE_RECREATE | reg 8
TASK-P22-701 | Sentinel: approval-path live proof run 23 | P1 | muse_tp11 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-702 | Stratex: decl_0044 fresh-fill watch run 22 | P1 | muse_x1 | board MERGED | PR 3836 | disp ACTIVE_RECREATE | reg 8
TASK-P22-703 | VOI-027: calm-window acceptance run 64 | P1 | muse_tp8 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-704 | Integration: seventh real request FRIDAY to Inference to Memora/IntelX and back | P1 | muse_tp1 | board MERGED | PR 3729 | disp ACTIVE_RECREATE | reg 8
TASK-P22-705 | Futuris: scoring run 12 - next unscored cohort + cycle verification | P1 | muse_tp8 | board MERGED | PR 3812 | disp ACTIVE_RECREATE | reg 8
TASK-P22-706 | Sentinel: approval-path live proof run 26 | P1 | muse_tp4 | board MERGED | PR 3719 | disp ACTIVE_RECREATE | reg 8
TASK-P22-707 | Memora: three-section live proof run 60 | P1 | muse_8 | board MERGED | PR 3757 | disp ACTIVE_RECREATE | reg 8
TASK-P22-708 | Cortex: escalation-ratio live check run 36 | P1 | muse_9 | board MERGED | PR 3712 | disp ACTIVE_RECREATE | reg 8
TASK-P22-709 | Stratex: decl_0044 fresh-fill watch run 23 | P1 | muse_10 | board MERGED | PR 3780 | disp ACTIVE_RECREATE | reg 8
TASK-P22-710 | VOI-027: calm-window acceptance run 65 | P1 | muse_11 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-711 | Integration: eighth real request FRIDAY to Inference to Memora/IntelX and back | P1 | muse_15 | board MERGED | PR 3704 | disp ACTIVE_RECREATE | reg 8
TASK-P22-712 | Futuris: scoring run 13 - next unscored cohort + cycle verification | P1 | muse_10 | board MERGED | PR 3795 | disp ACTIVE_RECREATE | reg 8
TASK-P22-713 | Sentinel: approval-path live proof - next cohort (Telegram prompt batch) | P1 | muse_15 | board MERGED | PR 3698 | disp ACTIVE_RECREATE | reg 8
TASK-P22-714 | Memora: three-section live proof run 61 | P1 | muse_11 | board MERGED | PR 3718 | disp ACTIVE_RECREATE | reg 8
TASK-P22-715 | Cortex: escalation-ratio live check run 37 | P1 | muse_9 | board MERGED | PR 3731 | disp ACTIVE_RECREATE | reg 8
TASK-P22-716 | VyralX: subtitle Short #9 (meaning-gated, subtitle-only lane) | P1 | muse_tp9 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-717 | Memora: three-section live proof run 62 | P1 | muse_2 | board MERGED | PR 3707 | disp ACTIVE_RECREATE | reg 8
TASK-P22-718 | VyralX: subtitle Short #10 (meaning-gated, subtitle-only lane) | P1 | muse_15 | board MERGED | PR 3716 | disp ACTIVE_RECREATE | reg 8
TASK-P22-719 | Stratex: decl_0044 fresh-fill watch run 24 | P1 | muse_tp12 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-720 | VOI-027: calm-window acceptance run 66 | P1 | muse_2 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-721 | Sentinel: approval-path live proof run 19 | P1 | muse_tp5 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-722 | Memora: three-section live proof run 63 | P1 | muse_tp4 | board MERGED | PR 3746 | disp ACTIVE_RECREATE | reg 8
TASK-P22-723 | Integration: ninth real request FRIDAY to Inference to Memora/IntelX and back, timed | P1 | muse_tp13 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-724 | IntelX: fast-lane live proof run 5 | P1 | muse_002 | board MERGED | PR 3762 | disp ACTIVE_RECREATE | reg 8
TASK-P22-725 | Memora: three-section live proof run 64 | P1 | muse_13 | board MERGED | PR 3792 | disp ACTIVE_RECREATE | reg 8
TASK-P22-726 | Futuris: scoring run 14 - next unscored cohort + cycle verification | P1 | muse_tp9 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-727 | Stratex: decl_0044 fresh-fill watch run 25 | P1 | muse_tp10 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-728 | VyralX: subtitle Short #13 (meaning-gated, subtitle-only lane) | P1 | muse_15 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-729 | Cortex: escalation-ratio live check run 38 | P1 | muse_9 | board MERGED | PR 3721 | disp ACTIVE_RECREATE | reg 8
TASK-P22-73 | Sentinel: approval-path live proof run 13 | P1 | muse_2 | board MERGED | PR 2872 | disp ACTIVE_RECREATE | reg 8
TASK-P22-730 | Memora: three-section live proof run 65 | P1 | muse_tp4 | board MERGED | PR 3767 | disp ACTIVE_RECREATE | reg 8
TASK-P22-731 | Futuris: scoring run 15 - next unscored cohort + cycle verification | P1 | muse_tp1 | board MERGED | PR 3739 | disp ACTIVE_RECREATE | reg 8
TASK-P22-732 | Stratex: decl_0044 fresh-fill watch run 26 | P1 | muse_tp1 | board MERGED | PR 3753 | disp ACTIVE_RECREATE | reg 8
TASK-P22-733 | VyralX: subtitle Short #11 (meaning-gated, subtitle-only lane) | P1 | muse_15 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-734 | Cortex: escalation-ratio live check run 39 | P1 | muse_9 | board MERGED | PR 3772 | disp ACTIVE_RECREATE | reg 8
TASK-P22-735 | VOI-027: calm-window acceptance run 67 | P1 | muse_2 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-736 | Sentinel: approval-path live proof run 27 | P1 | muse_2 | board MERGED | PR 3738 | disp ACTIVE_RECREATE | reg 8
TASK-P22-737 | Inference: routing-deadline measurement run 3 | P1 | muse_11 | board MERGED | PR 3735 | disp ACTIVE_RECREATE | reg 8
TASK-P22-738 | Integration: eighth real request FRIDAY to Inference to Memora/IntelX and back, timed | P1 | muse_20 | board MERGED | PR 3751 | disp ACTIVE_RECREATE | reg 8
TASK-P22-739 | Memora: three-section live proof run 63 | P1 | muse_2 | board MERGED | PR 3723 | disp ACTIVE_RECREATE | reg 8
TASK-P22-74 | Stratex: forward-window fill-ledger reconciliation run 25 | P1 | muse_10 | board MERGED | PR 2865 | disp ACTIVE_RECREATE | reg 8
TASK-P22-740 | VyralX: subtitle Short #12 (meaning-gated, subtitle-only lane) | P1 | muse_002 | board MERGED | PR 3774 | disp ACTIVE_RECREATE | reg 8
TASK-P22-741 | Memora: three-section live proof run 67 | P1 | muse_2 | board MERGED | PR 3750 | disp ACTIVE_RECREATE | reg 8
TASK-P22-742 | VyralX: subtitle Short #14 (meaning-gated, subtitle-only lane) | P1 | muse_11 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-743 | REL: main-CI-red root-cause (7 red suites) | P0 | muse_8 | board MERGED | PR 3769 | disp ACTIVE_RECREATE | reg 8
TASK-P22-744 | Memora: three-section live proof run 66 | P1 | muse_tp4 | board MERGED | PR 3788 | disp ACTIVE_RECREATE | reg 8
TASK-P22-745 | VyralX: subtitle Short candidate-pool discovery round (next 10, machine QA gates) | P1 | muse_15 | board MERGED | PR 3791 | disp ACTIVE_RECREATE | reg 8
TASK-P22-746 | Futuris: restore Futuris.service on S1 + verify scheduler cycles resume | P0 | muse_tp11 | board MERGED | PR 3823 | disp ACTIVE_RECREATE | reg 8
TASK-P22-747 | Memora: three-section live proof run 68 | P1 | muse_2 | board MERGED | PR 3761 | disp ACTIVE_RECREATE | reg 8
TASK-P22-748 | Futuris: scoring run 16 - next unscored cohort + cycle verification | P1 | muse_16 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-749 | Sentinel: approval-path live proof run 43 | P1 | muse_2 | board MERGED | PR 3764 | disp ACTIVE_RECREATE | reg 8
TASK-P22-75 | Stratex: forward-window fill-ledger reconciliation run 26 | P1 | muse_tp7 | board MERGED | PR 2888 | disp ACTIVE_RECREATE | reg 8
TASK-P22-750 | Cortex: escalation-ratio live check run 40 | P1 | muse_tp1 | board CLOSED | PR 3800 | disp ACTIVE_RECREATE | reg 8
TASK-P22-751 | VOI-027: calm-window acceptance run 68 | P1 | muse_1 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-752 | Stratex: decl_0044 fresh-fill watch run 27 | P1 | muse_tp1 | board MERGED | PR 3790 | disp ACTIVE_RECREATE | reg 8
TASK-P22-753 | Cortex: escalation-ratio live check run 41 | P1 | muse_tp3 | board MERGED | PR 3816 | disp ACTIVE_RECREATE | reg 8
TASK-P22-754 | VyralX: subtitle Short #15 (meaning-gated, subtitle-only lane) | P1 | muse_002 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-755 | Futuris: scoring run 17 - next unscored cohort + cycle verification | P1 | muse_8 | board MERGED | PR 3796 | disp ACTIVE_RECREATE | reg 8
TASK-P22-756 | Memora: three-section live proof run 69 | P1 | muse_8 | board MERGED | PR 3782 | disp ACTIVE_RECREATE | reg 8
TASK-P22-757 | Memora: three-section live proof run 70 | P1 | muse_13 | board MERGED | PR 3814 | disp ACTIVE_RECREATE | reg 8
TASK-P22-758 | Cortex: escalation-ratio live check run 42 | P1 | muse_tp1 | board MERGED | PR 3815 | disp ACTIVE_RECREATE | reg 8
TASK-P22-759 | Sentinel: approval-path live proof run 44 | P1 | muse_2 | board MERGED | PR 3773 | disp ACTIVE_RECREATE | reg 8
TASK-P22-76 | VyralX: supervised-cycle candidate pool run 27 | P1 | muse_7 | board MERGED | PR 2863 | disp ACTIVE_RECREATE | reg 8
TASK-P22-760 | Sentinel: approval-path live proof run 45 | P1 | muse_2 | board MERGED | PR 3778 | disp ACTIVE_RECREATE | reg 8
TASK-P22-761 | IntelX: fast-lane live proof run 19 | P1 | muse_2 | board MERGED | PR 3783 | disp ACTIVE_RECREATE | reg 8
TASK-P22-762 | Futuris: scoring run 18 - next unscored cohort + cycle verification | P1 | muse_20 | board MERGED | PR 3827 | disp ACTIVE_RECREATE | reg 8
TASK-P22-763 | Stratex: decl_0044 fresh-fill watch run 28 | P1 | muse_tp1 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-764 | Memora: three-section live proof run 71 | P1 | muse_20 | board MERGED | PR 3866 | disp ACTIVE_RECREATE | reg 8
TASK-P22-765 | IntelX: diagnose + fix fleet-fetch ReadTimeout (28 consecutive cycles) | P1 | muse_002 | board DEPLOYED | PR 3820 | disp ACTIVE_RECREATE | reg 8
TASK-P22-766 | IntelX: diagnose DPY-4011 recurrence (4 occurrences) + fix | P1 | muse_9 | board DEPLOYED | PR 3809 | disp ACTIVE_RECREATE | reg 8
TASK-P22-767 | Cortex run 43 | P1 | muse_tp8 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-768 | Memora run 72 | P1 | muse_2 | board MERGED | PR 3803 | disp ACTIVE_RECREATE | reg 8
TASK-P22-769 | Futuris run 19 | P1 | muse_10 | board MERGED | PR 3807 | disp ACTIVE_RECREATE | reg 8
TASK-P22-770 | Stratex run 28 | P1 | muse_8 | board MERGED | PR 3824 | disp ACTIVE_RECREATE | reg 8
TASK-P22-771 | Sentinel run 30 | P1 | muse_2 | board MERGED | PR 3798 | disp ACTIVE_RECREATE | reg 8
TASK-P22-772 | IntelX run 6 | P1 | muse_tp8 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-773 | VyralX: subtitle Short #16 | P1 | muse_10 | board MERGED | PR 3850 | disp ACTIVE_RECREATE | reg 8
TASK-P22-774 | VOI-027 run 69 | P1 | muse_13 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-775 | Stratex run 29 | P1 | muse_16 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-776 | Futuris run 20 | P1 | muse_tp1 | board MERGED | PR 3830 | disp ACTIVE_RECREATE | reg 8
TASK-P22-777 | Cortex run 44 | P1 | muse_tp13 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-778 | Futuris run 21 | P1 | muse_002 | board MERGED | PR 3802 | disp ACTIVE_RECREATE | reg 8
TASK-P22-779 | Futuris run 22 | P1 | muse_002 | board MERGED | PR 3817 | disp ACTIVE_RECREATE | reg 8
TASK-P22-78 | S1 direct HTTPS :10000 TLS restore | P1 | muse_tp14 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-780 | Cortex run 41 | P1 | muse_9 | board MERGED | PR 3856 | disp ACTIVE_RECREATE | reg 8
TASK-P22-781 | Memora run 65 | P1 | muse_2 | board MERGED | PR 3810 | disp ACTIVE_RECREATE | reg 8
TASK-P22-782 | Sentinel run 31 | P1 | muse_9 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-783 | Stratex run 30 | P1 | muse_x1 | board MERGED | PR 3863 | disp ACTIVE_RECREATE | reg 8
TASK-P22-784 | VyralX: subtitle Short #17 | P1 | muse_14 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-785 | VOI-027 run 70 | P1 | muse_19 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-786 | Futuris run 22 | P1 | muse_x1 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-787 | Memora run 73 | P1 | muse_x1 | board MERGED | PR 3875 | disp ACTIVE_RECREATE | reg 8
TASK-P22-788 | Cortex run 42 | P1 | muse_tp1 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-789 | Sentinel run 32 | P1 | muse_17 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-790 | IntelX: DPY-4011 cycle probe run | P1 | muse_5 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-791 | Stratex run 31 | P1 | muse_3 | board MERGED | PR 3880 | disp ACTIVE_RECREATE | reg 8
TASK-P22-792 | VyralX: subtitle Short #18 | P1 | muse_18 | board MERGED | PR 3881 | disp ACTIVE_RECREATE | reg 8
TASK-P22-793 | Futuris run 23 | P1 | muse_17 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-794 | Inference: routing-deadline live proof sequel | P1 | muse_tp2 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-795 | Forge: self-upgrade slice 1 | P1 | muse_tp4 | board MERGED | PR 3832 | disp ACTIVE_RECREATE | reg 8
TASK-P22-796 | EARN: digital-product draft 2 | P1 | muse_1 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-797 | Cortex run 43 | P1 | muse_tp1 | board MERGED | PR 3849 | disp ACTIVE_RECREATE | reg 8
TASK-P22-798 | Memora run 74 | P1 | muse_7 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-799 | Sentinel run 33 | P1 | muse_2 | board MERGED | PR 3829 | disp ACTIVE_RECREATE | reg 8
TASK-P22-80 | Stratex: forward-window fill-ledger reconciliation run 27 | P1 | muse_tp10 | board MERGED | PR 2871 | disp ACTIVE_RECREATE | reg 8
TASK-P22-800 | VOI-027 run 71 | P1 | muse_10 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-801 | Stratex run 32 | P1 | muse_8 | board MERGED | PR 3874 | disp ACTIVE_RECREATE | reg 8
TASK-P22-802 | Futuris run 24 | P1 | muse_3 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-803 | Cortex run 44 | P1 | muse_8 | board MERGED | PR 3854 | disp ACTIVE_RECREATE | reg 8
TASK-P22-804 | Memora run 75 | P1 | muse_13 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-805 | VyralX: subtitle Short #19 | P1 | muse_10 | board MERGED | PR 3878 | disp ACTIVE_RECREATE | reg 8
TASK-P22-806 | EARN: gig-copy pack 2 | P1 | muse_5 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-807 | Sentinel run 34 | P1 | muse_9 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-808 | Stratex run 33 | P1 | muse_x1 | board MERGED | PR 3837 | disp ACTIVE_RECREATE | reg 8
TASK-P22-809 | Futuris run 25 | P1 | muse_tp3 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-81 | VyralX: supervised-cycle candidate pool run 28 | P1 | muse_7 | board MERGED | PR 2870 | disp ACTIVE_RECREATE | reg 8
TASK-P22-810 | Cortex run 45 | P1 | muse_20 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-811 | Memora run 76 | P1 | muse_tp4 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-812 | VOI-027 run 72 | P1 | muse_tp1 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-813 | Sentinel run 35 | P1 | muse_tp1 | board MERGED | PR 3867 | disp ACTIVE_RECREATE | reg 8
TASK-P22-814 | VyralX: subtitle Short #20 | P1 | null | board AVAILABLE | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-815 | Stratex run 34 | P1 | muse_002 | board MERGED | PR 3833 | disp ACTIVE_RECREATE | reg 8
TASK-P22-816 | Futuris run 26 | P1 | muse_tp8 | board MERGED | PR 3845 | disp ACTIVE_RECREATE | reg 8
TASK-P22-817 | Cortex run 46 | P1 | muse_x3 | board MERGED | PR 3879 | disp ACTIVE_RECREATE | reg 8
TASK-P22-818 | Memora run 77 | P1 | muse_2 | board MERGED | PR 3846 | disp ACTIVE_RECREATE | reg 8
TASK-P22-819 | VOI-027 run 73 | P1 | muse_8 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-820 | Stratex run 35 | P1 | muse_x1 | board MERGED | PR 3839 | disp ACTIVE_RECREATE | reg 8
TASK-P22-821 | Futuris run 27 | P1 | muse_x1 | board MERGED | PR 3840 | disp ACTIVE_RECREATE | reg 8
TASK-P22-822 | Cortex run 47 | P1 | muse_13 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-823 | Memora run 78 | P1 | muse_x1 | board MERGED | PR 3841 | disp ACTIVE_RECREATE | reg 8
TASK-P22-824 | VOI-027 run 74 | P1 | muse_7 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-825 | Stratex run 36 | P1 | muse_x1 | board MERGED | PR 3847 | disp ACTIVE_RECREATE | reg 8
TASK-P22-826 | Memora run 79 | P1 | muse_2 | board MERGED | PR 3857 | disp ACTIVE_RECREATE | reg 8
TASK-P22-827 | VOI-027 run 75 | P1 | muse_7 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-828 | VyralX: subtitle Short #21 | P1 | muse_tp4 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-829 | Stratex run 37 | P1 | muse_x1 | board MERGED | PR 3851 | disp ACTIVE_RECREATE | reg 8
TASK-P22-83 | FRIDAY voice: VOI-027 calm-window acceptance run 37 | P1 | muse_9 | board MERGED | PR 2873 | disp ACTIVE_RECREATE | reg 8
TASK-P22-830 | Futuris run 28 | P1 | muse_8 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-831 | Stratex run 38 | P1 | muse_x1 | board MERGED | PR 3853 | disp ACTIVE_RECREATE | reg 8
TASK-P22-832 | Memora run 80 | P1 | muse_4 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-833 | Futuris run 29 | P1 | muse_tp6 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-834 | VOI-027 run 76 | P1 | muse_x1 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-835 | Stratex run 39 | P1 | muse_4 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-836 | Futuris run 30 | P1 | muse_tp6 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-837 | Sentinel approval-path live proof run 34 | P1 | null | board AVAILABLE | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-838 | Stratex run 39 | P1 | muse_x4 | board MERGED | PR 3869 | disp ACTIVE_RECREATE | reg 8
TASK-P22-839 | Cortex run 48 | P1 | muse_x3 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-840 | Memora: three-section live proof run 81 | P1 | muse_14 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-841 | Futuris run 31 | P1 | muse_17 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-842 | VOI-027 run 77 | P1 | muse_tp6 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-843 | Stratex run 40 | P1 | muse_x3 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-844 | Cortex run 49 | P1 | muse_x4 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-845 | Memora: three-section live proof run 82 | P1 | muse_x4 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-846 | VyralX: subtitle Short #22 | P1 | muse_002 | board MERGED | PR 3872 | disp ACTIVE_RECREATE | reg 8
TASK-P22-847 | Sentinel run 36 | P1 | muse_002 | board MERGED | PR 3876 | disp ACTIVE_RECREATE | reg 8
TASK-P22-848 | VOI-027 run 78 | P1 | muse_10 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-849 | Futuris run 32 | P1 | null | board AVAILABLE | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-85 | Sentinel: approval-path live proof run 14 | P1 | muse_4 | board MERGED | PR 2878 | disp ACTIVE_RECREATE | reg 8
TASK-P22-850 | IntelX: fast-lane live proof run 9 | P1 | null | board AVAILABLE | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-851 | Stratex run 41 | P1 | muse_2 | board MERGED | PR 3883 | disp ACTIVE_RECREATE | reg 8
TASK-P22-852 | Stratex run 42 | P1 | null | board AVAILABLE | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-853 | Cortex run 50 | P1 | null | board AVAILABLE | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-854 | Memora: three-section live proof run 83 | P1 | muse_2 | board MERGED | PR 3877 | disp ACTIVE_RECREATE | reg 8
TASK-P22-855 | VOI-027 run 79 | P1 | null | board AVAILABLE | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-856 | VyralX: subtitle Short #23 | P1 | muse_x1 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-857 | Futuris: scheduler misfire-grace + stagger fix | P1 | muse_tp11 | board CLAIMED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-P22-87 | Stratex: forward-window fill-ledger reconciliation run 28 | P1 | muse_10 | board MERGED | PR 2896 | disp ACTIVE_RECREATE | reg 8
TASK-P22-88 | VyralX: supervised-cycle candidate pool run 29 | P1 | muse_7 | board MERGED | PR 2877 | disp ACTIVE_RECREATE | reg 8
TASK-P22-89 | VyralX: supervised-cycle candidate pool run 30 | P1 | muse_7 | board MERGED | PR 2907 | disp ACTIVE_RECREATE | reg 8
TASK-P22-90 | FRIDAY voice: VOI-027 calm-window acceptance run 38 | P1 | muse_7 | board MERGED | PR 2923 | disp ACTIVE_RECREATE | reg 8
TASK-P22-91 | VyralX: supervised-cycle candidate pool run 31 | P1 | muse_tp1 | board MERGED | PR 2889 | disp ACTIVE_RECREATE | reg 8
TASK-P22-93 | FRIDAY voice: VOI-027 calm-window acceptance run 39 | P1 | muse_tp10 | board MERGED | PR 2892 | disp ACTIVE_RECREATE | reg 8
TASK-P22-96 | VyralX: supervised-cycle candidate pool run 32 | P1 | muse_8 | board MERGED | PR 2910 | disp ACTIVE_RECREATE | reg 8
TASK-P22-99 | Sentinel: live proof of the approval path | P1 | muse_14 | board MERGED | PR 2901 | disp ACTIVE_RECREATE | reg 8
TASK-P9-01 | Stratex: live fill-ledger verification - read the daemon fill/close ledger on S1 end-to-end, reconcile against the venue positions/history, file the forward-window state (fills, closes, net P&L) | P0 | muse_1 | board MERGED | PR 2496 | disp ACTIVE_RECREATE | reg 8
TASK-P9-06 | Sentinel: approval-path live proof - one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence | P1 | muse_9 | board MERGED | PR 2565 | disp ACTIVE_RECREATE | reg 8
TASK-P9-11 | Forge: ship the one tool another agent is currently blocked on (identify the blocker from the board/hub), or the first self-upgrade slice with live proof | P1 | muse_tp12 | board MERGED | PR 2707 | disp ACTIVE_RECREATE | reg 8
TASK-REL-105 | CI test selection - pytest-testmon on the PR path with cached data; full suite on merge-to-main/nightly | P2 | muse_16 | board IN_REVIEW | PR 2138 | disp ACTIVE_RECREATE | reg 8
TASK-REL-128 | Reliability: unblock the Forge battery - fix pytest collection collision (duplicate tests.conftest) + aiosqlite provisioning (FRG-035 cp2) | P1 | muse_tp13 | board MERGED | PR 2378 | disp ACTIVE_RECREATE | reg 8
TASK-REL-173 | Fleet-state backup bundle 20261204T101035Z recovery check | P1 | muse_2 | board MERGED | PR 3794 | disp ACTIVE_RECREATE | reg 8
TASK-RP-IG-INF-01 | BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation) | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-IG-INF-03 | BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation) | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-IG-INF-06 | BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation) | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-INF-001 | Audit both Oracle VMs and service/resource posture | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-INF-002 | BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation) | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-INF-003-W5 | Wave 5: Inference key-pool health monitor — per-key live/dead/exhausted probing, third-party pool separate, fingerprints only | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-INF-005 | Inference model quality benchmark: fixed test set scored across the verified catalogue | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-INF-006 | BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation) | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-INF-008 | BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation) | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-INF-009 | BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation) | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-INF-049 | BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation) | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-P22-03-FIX | BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation) | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-P22-14 | BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation) | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-P22-15 | BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation) | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-P22-27 | BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation) | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-REL-167 | BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation) | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-RP-WF-015-INFERENCE-001 | Preserve explicit inference model and honest completion metadata through cache | P1 | - | board BLOCKED_SOURCE | PR - | disp ACTIVE_RECREATE | reg 0
TASK-SEN-023 | Sentinel: live proof of the approval path - one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once | P1 | muse_1 | board MERGED | PR 2409 | disp ACTIVE_RECREATE | reg 8
TASK-SEN-038 | Sentinel: approval-path live proof run 4 - one low-risk action auto-approved and one high-risk action prompting on Telegram | P2 | muse_tp10 | board MERGED | PR 2074 | disp ACTIVE_RECREATE | reg 8
TASK-SEN-039 | Sentinel: approval-path live proof run 5 - auto-approve low-risk, Telegram prompt high-risk | P2 | muse_19 | board MERGED | PR 2161 | disp ACTIVE_RECREATE | reg 8
TASK-SEN-040 | Sentinel: approval-path live proof run 4 (follow-up SEN-024 run 3) | P1 | null | board MERGED | PR 2176 | disp ACTIVE_RECREATE | reg 8
TASK-SEN-041 | Sentinel: approval-path live proof run 5 (follow-up SEN-040 run 4) | P1 | muse_4 | board MERGED | PR 2211 | disp ACTIVE_RECREATE | reg 8
TASK-SEN-042 | Sentinel: approval-path live proof run 2 - one low-risk auto-approve + one high-risk Telegram prompt | P1 | muse_14 | board MERGED | PR 2247 | disp ACTIVE_RECREATE | reg 8
TASK-SEN-043 | Sentinel: approval-path live proof run 3 - one low-risk auto-approve + one high-risk Telegram prompt | P2 | muse_14 | board MERGED | PR 2283 | disp ACTIVE_RECREATE | reg 8
TASK-SEN-044 | Sentinel: approval-path re-proof run 2 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence. | P2 | muse_13 | board MERGED | PR 2313 | disp ACTIVE_RECREATE | reg 8
TASK-SEN-045 | Sentinel: approval-path live proof run 4 - one low-risk auto-approve + one high-risk Telegram prompt, each exactly once | P2 | muse_tp7 | board MERGED | PR 2345 | disp ACTIVE_RECREATE | reg 8
TASK-SEN-046 | Sentinel: approval-path live proof run 4 (sequel of SEN-023/024/025) | P1 | muse_1 | board MERGED | PR 2414 | disp ACTIVE_RECREATE | reg 8
TASK-SEN-047 | Sentinel: approval-path live proof run 5 (SEN-046 sequel, POOL 7 ix) | P2 | muse_tp7 | board MERGED | PR 2433 | disp ACTIVE_RECREATE | reg 8
TASK-SEN-048 | Sentinel: approval-path live proof run 6 (SEN-047 sequel) | P2 | muse_10 | board MERGED | PR 2442 | disp ACTIVE_RECREATE | reg 8
TASK-SEN-049 | Sentinel: backup manifest verification sequel (SEN-022 follow-up) | P1 | muse_1 | board MERGED | PR 2486 | disp ACTIVE_RECREATE | reg 8
TASK-STR-069 | Stratex: harden the research-to-backtest-to-incubate checklist | P2 | muse_14 | board MERGED | PR 1759 | disp ACTIVE_RECREATE | reg 8
TASK-STR-074 | PRODUCTION-VERIFY: Stratex corpus items IG2-STR-09, IG2-STR-10, IG2-STR-11, IG2-STR-12, IG2-STR-13 - live extreme-condition verification (wave 1) | P1 | muse_3 | board MERGED | PR 2293 | disp ACTIVE_RECREATE | reg 8
TASK-STR-078 | REPO-IMPLEMENT: Stratex repos - FinRL (reference-only), Lumibot (reference-only), Vibe-Trading (adapt), AutoHedg... (wave 1) | P1 | muse_tp12 | board MERGED | PR 2162 | disp ACTIVE_RECREATE | reg 8
TASK-STR-098 | Stratex: forward-window fill/close ledger run 6 - live reconciliation evidence | P1 | muse_tp14 | board MERGED | PR 2032 | disp ACTIVE_RECREATE | reg 8
TASK-STR-099 | Stratex: forward-window fill-ledger audit run 6 (follow-up STR-092 run 3 + STR-097 trial 3980 proven) | P1 | muse_tp4 | board MERGED | PR 2139 | disp ACTIVE_RECREATE | reg 8
TASK-STR-100 | Stratex: forward-window fill-ledger audit run 7 (follow-up STR-099 run 6) | P1 | muse_4 | board MERGED | PR 2083 | disp ACTIVE_RECREATE | reg 8
TASK-STR-101 | Stratex: forward-window fills audit run 8 - ledger reconciliation + net P&L | P1 | muse_tp12 | board MERGED | PR 2192 | disp ACTIVE_RECREATE | reg 8
TASK-STR-102 | Stratex: forward-window fills audit run 9 - ledger reconciliation + net P&L evidence (follow-up STR-101 run 8) | P1 | muse_3 | board MERGED | PR 2188 | disp ACTIVE_RECREATE | reg 8
TASK-STR-103 | Stratex: forward-window fills audit run 10 - ledger reconciliation + net P&L evidence (follow-up STR-102 run 9) | P1 | muse_7 | board MERGED | PR 2203 | disp ACTIVE_RECREATE | reg 8
TASK-STR-104 | Stratex: reconciler run 11 - carry aged-out missing closes in the identity (follow-up STR-103 ruling) | P1 | muse_7 | board MERGED | PR 2210 | disp ACTIVE_RECREATE | reg 8
TASK-STR-105 | Stratex: forward-window fill-ledger state run 9 - fills, closes, net P&L vs venue | P1 | muse_12 | board MERGED | PR 2238 | disp ACTIVE_RECREATE | reg 8
TASK-STR-106 | Stratex: self-experiment judgement support - verify trial counter 3980 if landed, else file load-gate evidence + smallest safe fix | P1 | muse_14 | board MERGED | PR 2240 | disp ACTIVE_RECREATE | reg 8
TASK-STR-108 | Stratex: forward-window fill-ledger state run 10 - fills, closes, net P&L vs venue | P1 | muse_tp13 | board MERGED | PR 2252 | disp ACTIVE_RECREATE | reg 8
TASK-STR-109 | Stratex: forward-window fill-ledger state run 11 - fills, closes, net P&L vs venue | P1 | muse_12 | board MERGED | PR 2258 | disp ACTIVE_RECREATE | reg 8
TASK-STR-110 | Stratex: forward-window fill-ledger state run 12 - fills, closes, net P&L vs venue | P1 | muse_4 | board MERGED | PR 2265 | disp ACTIVE_RECREATE | reg 8
TASK-STR-111 | Stratex: forward-window fill-ledger state run 13 - fills, closes, net P&L vs venue | P1 | muse_7 | board MERGED | PR 2272 | disp ACTIVE_RECREATE | reg 8
TASK-STR-112 | Stratex: forward-window fill-ledger state run 14 - fills, closes, net P&L vs venue | P1 | muse_12 | board MERGED | PR 2277 | disp ACTIVE_RECREATE | reg 8
TASK-STR-113 | Stratex: GDP-filter scoping - classify the 12 non-US GDP rows before any US-only filter | P1 | muse_4 | board MERGED | PR 2275 | disp ACTIVE_RECREATE | reg 8
TASK-STR-114 | Stratex: forward-window fill-ledger state run 15 - fills, closes, net P&L vs venue | P1 | muse_20 | board MERGED | PR 2309 | disp ACTIVE_RECREATE | reg 8
TASK-STR-115 | Stratex: STR-113 follow-up - US-only GDP filter in classify_macro_impact + tests + live re-probe | P1 | muse_13 | board MERGED | PR 2284 | disp ACTIVE_RECREATE | reg 8
TASK-STR-116 | Stratex: forward-window fill-ledger verification run 16 - reconcile daemon ledger vs venue | P2 | muse_tp7 | board MERGED | PR 2321 | disp ACTIVE_RECREATE | reg 8
TASK-STR-117 | Stratex: live fill-ledger verification run 17 (sequel of STR-116 run 16) | P1 | muse_9 | board MERGED | PR 2335 | disp ACTIVE_RECREATE | reg 8
TASK-STR-118 | Stratex: live fill-ledger verification run 18 (sequel of STR-117 run 17) | P1 | muse_tp7 | board MERGED | PR 2336 | disp ACTIVE_RECREATE | reg 8
TASK-STR-119 | Stratex: live fill-ledger verification run 19 (sequel of STR-118 run 18) | P1 | muse_20 | board MERGED | PR 2364 | disp ACTIVE_RECREATE | reg 8
TASK-STR-120 | Stratex: demo forward-window state filing - read the daemon fill/close ledger on S1 end-to-end, reconcile against venue positions/history, file fills/closes/net P and L | P1 | muse_11 | board MERGED | PR 2386 | disp ACTIVE_RECREATE | reg 8
TASK-STR-122 | Stratex: live fill-ledger verification run 18 (sequel of STR-121 run + STR-120 forward-window filing) | P1 | muse_9 | board MERGED | PR 2429 | disp ACTIVE_RECREATE | reg 8
TASK-STR-123 | Stratex: self-experiment judgement support - trial counter 3980 (POOL 7 xii) | P1 | muse_tp1 | board MERGED | PR 2714 | disp ACTIVE_RECREATE | reg 8
TASK-STR-124 | Stratex: live fill-ledger verification run 19 (sequel of STR-122 run 18 RECONCILED) | P1 | muse_1 | board MERGED | PR 2439 | disp ACTIVE_RECREATE | reg 8
TASK-STR-125 | Stratex: live fill-ledger verification run 20 (sequel of STR-124 run 19 RECONCILED) | P1 | muse_1 | board MERGED | PR 2445 | disp ACTIVE_RECREATE | reg 8
TASK-STR-FWD-010 | Forward bookkeeping follow-up (from PR #827's review): BUY/SELL <-> LONG/SHORT side-spelling normalisation in position_closed_in_ledger so the closed-guard fires for OANDA fills | BLOCKED_SOURCE | muse_ai | board IN_REVIEW | PR - | disp ACTIVE_RECREATE | reg 8
TASK-STR-FWD-011 | Sleeve _book_close hardening: a CLOSED OANDA trade record with no closeTime AND no averageClosePrice must never be booked as a fallback $0.00 fill (trade 470) | BLOCKED_SOURCE | muse_ai | board IN_REVIEW | PR - | disp ACTIVE_RECREATE | reg 8
TASK-STR-FWD-014 | untracked_position alert cleared on a FAILED venue read: OandaExchangeAdapter lacks get_positions_or_none, so the sweep's FWD-007 clear guard never engages for the oanda venue | BLOCKED_SOURCE | muse_ai | board IN_REVIEW | PR - | disp ACTIVE_RECREATE | reg 8
TASK-STR-JUDGING-REVISIT | poll the self-experiment loop every 60s so it catches the daemon idle window | P1 | muse_14 | board MERGED | PR 2546 | disp ACTIVE_RECREATE | reg 8
TASK-STRAT-IMPL-DONCHIAN-001 | Donchian Band-Move Strategy — Demo Forward-Test Implementation (Round 13 Rank 2) | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 15
TASK-STRAT-IMPL-ICHIMOKU-001 | Ichimoku Four-Criteria Strategy — Demo Forward-Test Implementation (Round 13 Rank 1) | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 12
TASK-UI-FONTS-001 | Dashboard webfonts were never deployed — .gitignore exception-ordering fix (ZAI Agent 1) | BLOCKED_SOURCE | zai | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-VOICE-DISPATCH-001 | Voice root cause: bare RoomJoin token never dispatched the worker — token-attached agent dispatch (ZAI Agent 1) | BLOCKED_SOURCE | zai | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-VOICE-ROOM-001 | Voice line reliability: per-call LiveKit rooms + concurrent provider resolution + fast audible greeting (ZAI Agent 1) | BLOCKED_SOURCE | zai | board VERIFIED | PR - | disp ACTIVE_RECREATE | reg 8
TASK-WEB-004 | PRODUCTION-VERIFY: website corpus items IG-WEB-01, IG-WEB-02, IG-WEB-03, IG-WEB-05, IG-WEB-06 - live browser verification (wave 2) | P1 | muse_2 | board MERGED | PR 2184 | disp ACTIVE_RECREATE | reg 8
TASK-STRAT-IMPL-ORB-001 | 15-Minute Opening Range Breakout, Plain Core — Demo Forward-Test Implementation (Round 13 Rank 3) | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 12
TASK-FTA-003 | Stop-and-Review Controller | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-DEP-FTA-003A | Test-Token-Gated Entry-Intent and Reduce-Only Exit Injector | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-FTA-001-M100 | 100-Trade Comparison Milestone (Ensemble Forward Test) | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-DEP-FTA-001A | Negative Unreconciled Ledger Fixture | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0
TASK-DEP-FTA-001B | Isolated Canary Round-Trip Helper | P0 | - | board - | PR - | disp ACTIVE_RECREATE | reg 0

## Appendix A — records with one or more fields not extractable ('-' or reg 0 in the brief)

TASK-STR-FWD-002-R1 — missing: assigned_worker, PR, register
TASK-STR-FWD-004-R1 — missing: assigned_worker, PR, register
TASK-REL-007-R1 — missing: assigned_worker, PR, register
TASK-REL-047-R1 — missing: assigned_worker, PR, register
TASK-REL-047-A — missing: assigned_worker, PR, register
TASK-REL-047-B — missing: assigned_worker, PR, register
TASK-REL-047-C — missing: assigned_worker, PR, register
TASK-REL-047-D — missing: assigned_worker, PR, register
TASK-STR-CERT-B1A-01 — missing: assigned_worker, PR, register
TASK-STR-CERT-B1A-A — missing: assigned_worker, PR, register
TASK-STR-CERT-B1A-B — missing: assigned_worker, PR, register
TASK-STR-CERT-B1A-C — missing: assigned_worker, PR, register
TASK-STR-CERT-B1A-D — missing: assigned_worker, PR, register
TASK-STR-CERT-B1A-E — missing: assigned_worker, PR, register
TASK-STR-FWD-002-FU-C — missing: assigned_worker, source_board_state, PR, register
TASK-STR-FWD-002-FU-A — missing: assigned_worker, source_board_state, PR, register
TASK-VOI-004-R1 — missing: assigned_worker, PR, register
TASK-VOI-005-R1 — missing: assigned_worker, PR, register
TASK-FRD-017-R1 — missing: assigned_worker, PR, register
TASK-VOI-009-R1 — missing: assigned_worker, PR, register
TASK-WEB-002-R1 — missing: assigned_worker, PR, register
TASK-LAP-001-R1 — missing: assigned_worker, PR, register
TASK-FRD-CERT-B1B-01 — missing: assigned_worker, PR, register
TASK-FRD-CERT-B1B-01A — missing: assigned_worker, PR, register
TASK-FRD-CERT-B1B-01B — missing: assigned_worker, PR, register
TASK-REL-010-R1 — missing: priority, assigned_worker, PR, register
TASK-REL-012-R1 — missing: priority, assigned_worker, PR, register
TASK-REL-025-R1 — missing: priority, assigned_worker, PR, register
TASK-REL-027-R1 — missing: priority, assigned_worker, PR, register
TASK-REL-029-R1 — missing: priority, assigned_worker, PR, register
TASK-REL-039-R1 — missing: priority, assigned_worker, PR, register
TASK-REL-040-R1 — missing: priority, assigned_worker, PR, register
TASK-REL-041-R1 — missing: priority, assigned_worker, PR, register
TASK-REL-044-R1 — missing: priority, assigned_worker, PR, register
TASK-FRD-006-R1 — missing: priority, assigned_worker, PR, register
TASK-FRD-014-R1 — missing: priority, assigned_worker, PR, register
TASK-FRD-021-R1 — missing: priority, assigned_worker, PR, register
TASK-UI-FONTS-001-R1 — missing: priority, assigned_worker, PR, register
TASK-VOI-CERT-B1B-02 — missing: assigned_worker, PR, register
TASK-VOI-CERT-B1B-02A — missing: assigned_worker, PR, register
TASK-VOI-CERT-B1B-02B — missing: assigned_worker, PR, register
TASK-VOICE-ROOM-001-R1 — missing: priority, assigned_worker, PR, register
TASK-VOICE-DISPATCH-001-R1 — missing: priority, assigned_worker, PR, register
TASK-VOI-006-R1 — missing: priority, assigned_worker, PR, register
TASK-VOI-007-R1 — missing: priority, assigned_worker, PR, register
TASK-VOI-008-R1 — missing: priority, assigned_worker, PR, register
TASK-FRD-015-R1 — missing: priority, assigned_worker, PR, register
TASK-WF-006-R1 — missing: assigned_worker, PR, register
TASK-FRD-CERT-B1B-01C — missing: assigned_worker, PR, register
TASK-FRD-CERT-B1B-01D — missing: assigned_worker, PR, register
TASK-FRD-CERT-B1B-01E — missing: assigned_worker, PR, register
TASK-VOI-CERT-B1B-02C — missing: assigned_worker, PR, register
V1-AC-04 — missing: assigned_worker, source_board_state, PR, register
TASK-REL-020 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-003 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-004 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-034 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-013 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-015 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-014 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-024 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-031 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-MEM-005-R1 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-MEM-005-R2 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-MEM-005-R3 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG2-MEM-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG2-MEM-02 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-MEM-009 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-MEM-010 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-MEM-012 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-026 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-032 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-042 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-043 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-007 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-012 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-052 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-006 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-016 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-015 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-017 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-010 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-008 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-003 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-018 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FUT-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FUT-003 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FUT-033 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-016 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-021 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-017 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-038 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-009 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-007 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-011 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-PRO-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-030 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-COR-010 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-COR-011 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-COR-012 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-COR-013 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P14-10 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-MEM-CANON-01 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-MEM-CANON-02 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-MEM-CANON-03 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-MEM-CANON-04 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-WF-015 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-BRAIN-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-MEM-005 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-F821-SWEEP-AGENT2 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-MEM-005-W5 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-MEM-008 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-WEB-03 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-MEM-017 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P11-20 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P19-22 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-10 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-317 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-WF-011 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-WF-012 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-WF-013 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-WF-014 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-011 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-022 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-019 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-023 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-028 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-011 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-012 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-003 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-010 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-037 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P12-03 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-OPS-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEC-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-CI-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-OBS-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-OBS-004 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-CANON-01 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-SEN-CANON-02 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-API-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-009 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-013 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-009 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-SEN-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-SEN-02 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-SEN-03 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-SEN-04 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-011 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-014 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-018 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-020 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-019 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-028 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEN-033 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-DB-009 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-FAM-A — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-INT-FAM-B — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-INT-FAM-C — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-INT-012 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-013 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-014 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-015 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-023 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-049 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-050 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-052 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-DB-005 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-025 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-877 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-879 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-047-FIX-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INT-026 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P19-23 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P20-20 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P20-21 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-457 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-401 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-FRG-035 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-FRG-039 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-FOR-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-WF-008 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-WF-009 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-WF-010 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-004 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-013 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-014 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-015 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-016 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-021 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-024 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-026 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-027 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-032 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-033 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEC-006 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRG-044 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P11-11 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-03 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-124 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-152 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-456 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FUT-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FUT-006 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FUT-011 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FUT-010 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-FUT-02 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FUT-005 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FUT-008 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FUT-012 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-DB-006 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FUT-058 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P17-02 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-172 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-CANON-01 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-INF-CANON-02 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-INF-CANON-03 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-INF-013 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-014 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-015 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-016 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-WF-015-INFERENCE-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-WF-007 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-003-W5 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-005 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-INF-03 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-INF-04 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-INF-05 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-INF-06 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-009 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-008 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-006 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-INF-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INF-049 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-167 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-14 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-15 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-27 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-03-FIX — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-COR-CANON-01 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-COR-009 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-CTX-009 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-CTX-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P11-14 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-161 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P13-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P13-12 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P14-10 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-030 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-COR-010 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-COR-011 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-COR-012 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-COR-013 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-066 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-081 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-014 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-019 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-020 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-015 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-018 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-005 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-010 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-017 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-021 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-022 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-063 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-056 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P19-09 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-048 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-RATCHET-AGENT2 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-114 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-334 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-113 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-115 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-403 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-059 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-061 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-067 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-070-FIX-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-072-FIX-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-079 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-077 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P10-04 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P10-05 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VYR-107 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P11-13 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P12-06 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-046 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-FRD-010-RETEST-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-INTENT-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-DEPLOY-GAP-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-RUNTIME-AUDIT-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-DISPATCH-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-CORE-003 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-JARVIS-M1 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-ORCH-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-ORCH-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-API-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-UI-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-TZ-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VOI-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-PERSONA-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-BRAIN-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-UI-003 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-ORCH-005 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-ORCH-007 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-ORCH-009 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-BATCH6-AGENT2 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-HERMETIC-AGENT2 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-ZEROFAIL-AGENT2 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-WF-004 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-WF-005 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-CI-F821-MAIN — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-006 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-005 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-WEB-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-WEB-02 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-WEB-04 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-WEB-05 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-WEB-06 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-WEB-07 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-WEB-08 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-FRD-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VOI-015 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-023 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VOI-019 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-WEB-003 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-024 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-027 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-026 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-048 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-049 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-059 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-062 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-WEB-008 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG2-FRD-01-ACTIVATE-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG2-FRD-02-ACTIVATE-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-FRD-001-FIX-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-FRD-003-FIX-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-065 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-067 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-054 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-060 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-069 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-FRD-070 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P12-08 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-RATE-LIMIT-POLL-90S — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P18-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P18-02 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P18-03 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P18-04 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P18-05 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-VOI-SPEAKER-ID — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-04 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-09 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-446 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-461 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-OBS-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-OBS-004 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEC-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-CI-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-OPS-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-105 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-P22-459 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-REL-129 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-REL-133 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-REL-157 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-REL-109 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-REL-132 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-REL-095 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-P22-145 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-P22-234 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-P22-383 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-P22-05 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-OBS-005 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-OPS-005 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-REL-143 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-WEB-009 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-EARN-077 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-P16-10 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-EARN-079 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-EARN-074 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-P22-336 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-EARN-056 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-057 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-058 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-059 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-SEC-004 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-MIRROR-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-OBS-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-004 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-135 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-137 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-158 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-159 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-166 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-38 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-387 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-LAP-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-LAP-004 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-ANNA — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-050 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-OBS-021 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-OBS-022 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-DOC-SYNC-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REGISTRY-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-CI-SECRETSCAN-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-115 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P11-19 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P21-10 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-CANON-01 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-CANON-02 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
STR-F3-RESEARCH-CLOSED — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
STR-F4-OANDA-CLOSE-DEAD — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-CANON-03 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-TRUST-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STRATEX-PORTFOLIO-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-NOTIF-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STRATEX-PROFIT-GOVERNOR — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-RD-017 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-012 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-015 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-RD-019-FIX — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-DISC-004-FIX — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-017 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-016 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-021 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-022 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-EXP-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-EXP-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-024 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-025 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-053 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-026 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-DB-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-DB-004 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG2-WEB-04-FIX-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-107 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-121 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-003 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P10-01 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-171 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-274 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-335 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-P22-337 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-007 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-SAFETY-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-PHASE2-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-RETIRE-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-CLEANUP-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-CLEANUP-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-ANS-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-002 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-004 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-RD-013 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-RD-007 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-RD-011 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-RD-012 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-RD-016 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-RD-014 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG-STR-06 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-REL-047 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-RD-006 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-007 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG2-STR-13 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-IG2-STR-14 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-009 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-RD-018 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-FWD-028 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-094 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-056 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-057 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-058 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-059 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-067 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-072 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-078 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-075 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-074 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-076 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-001 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-003 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-032 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-040 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-041 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-043 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-044 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-046 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-047 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-077 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-015 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-030 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-035 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-037 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-038 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-039 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-042 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-045 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-049 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-073 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-022 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-064 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-070 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-020 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-033 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-051 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-052 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-063 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-068 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-079 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-017 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-021 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-053 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-061 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-069 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-071 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-062 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-026 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-019 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-055 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-050 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-005 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-024 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-065 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-066 — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-EARN-ANNA — missing: title, priority, assigned_worker, record_disposition, PR, register
TASK-STR-126 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-126-A — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-126-B — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-126-C1 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-126-C2 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-126-D1 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-126-D2 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-126-C — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-126-D — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-FUT-006 — missing: assigned_worker, source_board_state, PR, register
TASK-INT-015 — missing: assigned_worker, source_board_state, PR, register
TASK-VYR-114 — missing: assigned_worker, source_board_state, PR, register
TASK-P22-401 — missing: assigned_worker, source_board_state, PR, register
TASK-FRG-035 — missing: assigned_worker, source_board_state, PR, register
TASK-FRG-039 — missing: assigned_worker, source_board_state, PR, register
TASK-VOI-001 — missing: assigned_worker, source_board_state, PR, register
TASK-REL-006 — missing: assigned_worker, source_board_state, PR, register
TASK-MEM-CANON-01 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-MEM-CANON-02 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-MEM-CANON-03 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-MEM-CANON-04 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-SEN-CANON-01 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-SEN-CANON-02 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-INF-CANON-01 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-INF-CANON-02 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-INF-CANON-03 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-COR-CANON-01 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-CANON-01 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-CANON-02 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-CANON-03 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-OBS-001 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-OBS-004 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-B1C17-MEM-01 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-MEM-02 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-MEM-03 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-MEM-03A — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-MEM-03B — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-MEM-04 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-MEM-05 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-INF-01 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-INF-02 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-INF-03 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-SEN-01 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-SEN-02 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-SEN-03 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-INT-01 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-INT-02 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-INT-03 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-FUT-01 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-VYR-01 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-VYR-02 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-COR-01 — missing: assigned_worker, source_board_state, PR, register
TASK-B1C17-COR-02 — missing: assigned_worker, source_board_state, PR, register
TASK-DB-006-R1 — missing: assigned_worker, PR, register
TASK-P17-02-R1 — missing: assigned_worker, PR, register
TASK-REL-172-R1 — missing: assigned_worker, PR, register
TASK-WF-015-MEM-R1 — missing: assigned_worker, PR, register
TASK-BRAIN-002-R1 — missing: assigned_worker, PR, register
TASK-F821-SWEEP-AGENT2-R1 — missing: assigned_worker, PR, register
TASK-MEM-005-W5-R1 — missing: assigned_worker, PR, register
TASK-MEM-008-R1 — missing: assigned_worker, PR, register
TASK-IG-WEB-03-R1 — missing: assigned_worker, PR, register
TASK-MEM-017-R1 — missing: assigned_worker, PR, register
TASK-MEM-005 — missing: title, priority, assigned_worker, PR, register
TASK-P11-20 — missing: title, priority, assigned_worker, PR, register
TASK-P19-22 — missing: title, priority, assigned_worker, PR, register
TASK-P22-10 — missing: title, priority, assigned_worker, PR, register
TASK-P22-01 — missing: title, priority, assigned_worker, PR, register
TASK-P22-317 — missing: title, priority, assigned_worker, PR, register
TASK-INF-013 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-014 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-015 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-016 — missing: assigned_worker, source_board_state, PR, register
TASK-WF-015-INFERENCE-001 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-001 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-002 — missing: assigned_worker, source_board_state, PR, register
TASK-WF-007 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-003-W5 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-005 — missing: assigned_worker, source_board_state, PR, register
TASK-IG-INF-03 — missing: assigned_worker, source_board_state, PR, register
TASK-IG-INF-04 — missing: assigned_worker, source_board_state, PR, register
TASK-IG-INF-05 — missing: assigned_worker, source_board_state, PR, register
TASK-IG-INF-06 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-009 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-008 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-006 — missing: assigned_worker, source_board_state, PR, register
TASK-IG-INF-01 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-049 — missing: assigned_worker, source_board_state, PR, register
TASK-REL-167 — missing: assigned_worker, source_board_state, PR, register
TASK-P22-14 — missing: assigned_worker, source_board_state, PR, register
TASK-P22-15 — missing: assigned_worker, source_board_state, PR, register
TASK-P22-27 — missing: assigned_worker, source_board_state, PR, register
TASK-P22-03-FIX — missing: assigned_worker, source_board_state, PR, register
TASK-REL-011-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-REL-019-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-REL-028-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-FRG-012-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-FRG-011-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-WF-011-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-WF-012-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-WF-013-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-WF-014-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-FRG-003-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-FRG-010-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-REL-013-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-REL-015-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-REL-024-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-MEM-005-R3-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-IG2-MEM-01-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-IG2-MEM-02-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-MEM-009-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-SEN-015-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-SEN-017-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-SEN-010-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-SEN-003-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-REL-052-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-SEC-002-CERTIFY-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-TRUST-001 — missing: assigned_worker, source_board_state, PR, register
TASK-STRATEX-PORTFOLIO-002 — missing: assigned_worker, source_board_state, PR, register
TASK-NOTIF-001 — missing: assigned_worker, source_board_state, PR, register
TASK-STRATEX-PROFIT-GOVERNOR — missing: assigned_worker, source_board_state, PR, register
TASK-STR-RD-017 — missing: assigned_worker, source_board_state, PR, register
TASK-STR-FWD-012 — missing: assigned_worker, source_board_state, PR, register
TASK-STR-FWD-015 — missing: assigned_worker, source_board_state, PR, register
TASK-STR-RD-019-FIX — missing: assigned_worker, source_board_state, PR, register
TASK-STR-DISC-004-FIX — missing: assigned_worker, source_board_state, PR, register
TASK-STR-FWD-017 — missing: assigned_worker, source_board_state, PR, register
TASK-STR-FWD-016 — missing: assigned_worker, source_board_state, PR, register
TASK-STR-FWD-021 — missing: assigned_worker, source_board_state, PR, register
TASK-STR-FWD-022 — missing: assigned_worker, source_board_state, PR, register
TASK-STR-EXP-001 — missing: assigned_worker, source_board_state, PR, register
TASK-STR-EXP-002 — missing: assigned_worker, source_board_state, PR, register
TASK-STR-FWD-024 — missing: assigned_worker, source_board_state, PR, register
TASK-STR-FWD-025 — missing: assigned_worker, source_board_state, PR, register
TASK-REL-053 — missing: assigned_worker, source_board_state, PR, register
TASK-STR-FWD-026 — missing: assigned_worker, source_board_state, PR, register
TASK-DB-001 — missing: assigned_worker, source_board_state, PR, register
TASK-DB-004 — missing: assigned_worker, source_board_state, PR, register
TASK-IG2-WEB-04-FIX-01 — missing: assigned_worker, source_board_state, PR, register
TASK-STR-107 — missing: assigned_worker, source_board_state, PR, register
TASK-STR-121 — missing: assigned_worker, source_board_state, PR, register
TASK-REL-003 — missing: assigned_worker, source_board_state, PR, register
TASK-P10-01 — missing: assigned_worker, source_board_state, PR, register
TASK-REL-171 — missing: assigned_worker, source_board_state, PR, register
TASK-P22-274 — missing: assigned_worker, source_board_state, PR, register
TASK-P22-335 — missing: assigned_worker, source_board_state, PR, register
TASK-P22-337 — missing: assigned_worker, source_board_state, PR, register
TASK-SEN-009 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-COR-009 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-CORE-003 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-VYR-061 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-REL-009 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-SEN-014 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-IG2-STR-19 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-RD-001 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-RD-002 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-RD-003 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-RD-005 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-BT-001 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-UI-MINIMAL-001 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-ORCH-003 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-FRD-002 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-FRD-001 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-SEN-009-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-COR-009-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-CORE-003-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-VYR-061-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-REL-009-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-SEN-014-R1 — missing: assigned_worker, source_board_state, PR, register
TASK-PRB-001 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-VER-TTL-000 — missing: title, assigned_worker, source_board_state, PR
TASK-VER-TTL-001 — missing: title, assigned_worker, source_board_state, record_disposition, PR
TASK-VER-TTL-002 — missing: title, assigned_worker, source_board_state, record_disposition, PR
TASK-VER-TTL-004 — missing: title, assigned_worker, source_board_state, record_disposition, PR
TASK-VER-TTL-003 — missing: title, assigned_worker, source_board_state, record_disposition, PR
TASK-VER-TTL-005 — missing: title, assigned_worker, source_board_state, record_disposition, PR
TASK-VYR-CFG-001 — missing: priority, assigned_worker, source_board_state, record_disposition, PR, register
TASK-TRUST-001 — missing: assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-FWD-012 — missing: assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-FWD-015 — missing: assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-FWD-016 — missing: assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-FWD-024 — missing: assigned_worker, source_board_state, record_disposition, PR, register
TASK-STR-FWD-025 — missing: assigned_worker, source_board_state, record_disposition, PR, register
TASK-DB-004 — missing: assigned_worker, source_board_state, record_disposition, PR, register
TASK-IG2-WEB-04-FIX-01 — missing: assigned_worker, source_board_state, record_disposition, PR, register
TASK-P10-01 — missing: assigned_worker, source_board_state, record_disposition, PR, register
TASK-P22-335 — missing: assigned_worker, source_board_state, record_disposition, PR, register
TASK-STA-002 — missing: assigned_worker, source_board_state, PR, register
TASK-DEP-STA-002A — missing: assigned_worker, source_board_state, PR, register
TASK-DEP-STA-002B — missing: assigned_worker, source_board_state, PR, register
TASK-STA-001A — missing: assigned_worker, source_board_state, PR, register
TASK-DEP-STA-001A — missing: assigned_worker, source_board_state, PR, register
CORTEX-CALL-001 — missing: assigned_worker, source_board_state, PR, register
CRM-004 — missing: assigned_worker, source_board_state, PR, register
FRG-NEXT-001 — missing: assigned_worker, source_board_state, PR, register
FRG-NEXT-002 — missing: assigned_worker, source_board_state, PR, register
INTENT-002 — missing: assigned_worker, source_board_state, PR, register
RESOLVE-003 — missing: assigned_worker, source_board_state, PR, register
STRATEX-VAL-001 — missing: assigned_worker, source_board_state, PR, register
STRATEX-VAL-002 — missing: assigned_worker, source_board_state, PR, register
STRATEX-VAL-003 — missing: assigned_worker, source_board_state, PR, register
TASK-A-CALLER-MIGRATION-001 — missing: assigned_worker, source_board_state, PR, register
TASK-A-STRATEX-CENTRAL-RISK-001 — missing: assigned_worker, source_board_state, PR, register
TASK-B-1D — missing: priority, assigned_worker, source_board_state, PR, register
TASK-B-1D1 — missing: priority, assigned_worker, source_board_state, PR, register
TASK-B-1D2 — missing: priority, assigned_worker, source_board_state, PR, register
TASK-B-CORE — missing: assigned_worker, source_board_state, PR, register
TASK-B-INTEGRATION — missing: assigned_worker, source_board_state, PR, register
TASK-B-STRATEX-TURTLE-DONCHIAN — missing: assigned_worker, source_board_state, PR, register
TASK-B0-STRATEX-DONCHIAN-PIPELINE-SMOKE-001 — missing: assigned_worker, source_board_state, PR, register
TASK-C-STRATEX-DOUBLE-VWAP — missing: assigned_worker, source_board_state, PR, register
TASK-CI-003 — missing: assigned_worker, PR
TASK-COR-CRM-LIVE-01 — missing: assigned_worker, source_board_state, PR
TASK-COR-VOICE-AGENT-LIVE-01 — missing: assigned_worker, source_board_state, PR
TASK-D-STRATEX-BOLLINGER-RSI — missing: assigned_worker, source_board_state, PR, register
TASK-DB-013 — missing: assigned_worker, PR
TASK-FRD-019 — missing: assigned_worker, source_board_state, PR
TASK-FRD-020 — missing: assigned_worker, source_board_state, PR
TASK-FRD-022 — missing: assigned_worker, source_board_state, PR
TASK-FRD-043 — missing: assigned_worker, source_board_state, PR
TASK-FRD-063 — missing: assigned_worker, PR
TASK-FRD-064 — missing: assigned_worker, source_board_state, PR
TASK-FRD-066 — missing: assigned_worker, source_board_state, PR
TASK-FRD-068 — missing: assigned_worker, source_board_state, PR
TASK-FRD-OOM-001 — missing: assigned_worker, source_board_state, PR
TASK-FRI-APPROVAL-004 — missing: assigned_worker, source_board_state, PR, register
TASK-FRI-DELEGATION-003 — missing: assigned_worker, source_board_state, PR, register
TASK-FRI-SPOKEN-RESULT-005 — missing: assigned_worker, source_board_state, PR, register
TASK-FRI-VOICE-RECALL-002 — missing: assigned_worker, source_board_state, PR, register
TASK-FRI-VOICE-SESSION-001 — missing: assigned_worker, source_board_state, PR, register
TASK-FTA-001 — missing: assigned_worker, source_board_state, PR, register
TASK-FTA-002 — missing: priority, assigned_worker, source_board_state, PR, register
TASK-FUT-017 — missing: assigned_worker, PR
TASK-FUT-018 — missing: assigned_worker, PR
TASK-FUT-01A — missing: assigned_worker, PR, register
TASK-FUT-01B — missing: assigned_worker, PR, register
TASK-FUT-028 — missing: assigned_worker, PR
TASK-FUT-038 — missing: assigned_worker, PR
TASK-FUT-039 — missing: assigned_worker, PR
TASK-FUT-040 — missing: assigned_worker, PR
TASK-FUT-041 — missing: assigned_worker, PR
TASK-FUT-042 — missing: assigned_worker, PR
TASK-FUT-043 — missing: assigned_worker, PR
TASK-FUT-044 — missing: assigned_worker, PR
TASK-FUT-045 — missing: assigned_worker, PR
TASK-FUT-046 — missing: assigned_worker, PR
TASK-FUT-047 — missing: assigned_worker, PR
TASK-FUT-048 — missing: assigned_worker, PR
TASK-FUT-049 — missing: assigned_worker, PR
TASK-FUT-050 — missing: assigned_worker, PR
TASK-FUT-051 — missing: assigned_worker, PR
TASK-FUT-052 — missing: assigned_worker, PR
TASK-FUT-053 — missing: assigned_worker, PR
TASK-FUT-054 — missing: assigned_worker, PR
TASK-FUT-055 — missing: assigned_worker, PR
TASK-FUT-056 — missing: assigned_worker, PR
TASK-FUT-057 — missing: assigned_worker, PR
TASK-FUT-059 — missing: assigned_worker, PR
TASK-FUT-060 — missing: assigned_worker, PR
TASK-FUT-061 — missing: assigned_worker, PR, register
TASK-FUT-062 — missing: assigned_worker, PR, register
TASK-FUT-063 — missing: assigned_worker, PR, register
TASK-IG-STR-01 — missing: assigned_worker, PR
TASK-IG-STR-02 — missing: assigned_worker, PR
TASK-IG-STR-03 — missing: assigned_worker, PR
TASK-IG-STR-04 — missing: assigned_worker, PR
TASK-IG-STR-05 — missing: assigned_worker, PR
TASK-IG-STR-07 — missing: assigned_worker, PR
TASK-IG-STR-09 — missing: assigned_worker, PR
TASK-IG-STR-11 — missing: assigned_worker, PR
TASK-IG-STR-12 — missing: assigned_worker, PR
TASK-INF-023 — missing: assigned_worker, PR
TASK-INF-044 — missing: assigned_worker, PR
TASK-INF-047 — missing: assigned_worker, PR
TASK-INF-048 — missing: assigned_worker, PR
TASK-INF-050 — missing: assigned_worker, PR
TASK-INF-CONTRACT-001 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-EVALUATION-002 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-EXPLANATION-004 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-FALLBACK-003 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-LLM-001 — missing: assigned_worker, PR
TASK-INF-LLM-002 — missing: assigned_worker, PR
TASK-INF-NEW-001 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-NEW-002 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-NEW-003 — missing: assigned_worker, source_board_state, PR, register
TASK-INF-NEW-004 — missing: assigned_worker, source_board_state, PR, register
TASK-INT-01A — missing: assigned_worker, PR, register
TASK-INT-01B — missing: assigned_worker, PR, register
TASK-INT-024 — missing: assigned_worker, PR
TASK-INT-039 — missing: assigned_worker, PR
TASK-INT-046-FIX-01 — missing: assigned_worker, PR
TASK-INT-046 — missing: assigned_worker, PR
TASK-INT-051 — missing: assigned_worker, PR
TASK-INT-053 — missing: assigned_worker, PR
TASK-INT-056 — missing: assigned_worker, PR
TASK-INT-058 — missing: assigned_worker, PR
TASK-INT-060 — missing: assigned_worker, PR
TASK-INT-061 — missing: assigned_worker, PR
TASK-INT-062 — missing: assigned_worker, PR
TASK-INT-063 — missing: assigned_worker, PR
TASK-INT-079 — missing: assigned_worker, PR
TASK-INT-878 — missing: assigned_worker, PR
TASK-INT-880 — missing: assigned_worker, PR
TASK-INT-881 — missing: assigned_worker, PR
TASK-INTX-RECOVERY-001 — missing: assigned_worker, source_board_state, PR
TASK-LAP-006 — missing: assigned_worker, source_board_state, PR
TASK-MEM-026 — missing: assigned_worker, PR
TASK-MEM-027 — missing: assigned_worker, PR
TASK-MEM-028 — missing: assigned_worker, PR
TASK-MEM-035 — missing: assigned_worker, PR
TASK-MEM-036 — missing: assigned_worker, PR
TASK-MEM-037 — missing: assigned_worker, PR
TASK-MEM-038 — missing: assigned_worker, PR
TASK-MEM-039 — missing: assigned_worker, PR
TASK-MEM-040 — missing: assigned_worker, PR
TASK-MEM-041 — missing: assigned_worker, PR
TASK-MEM-042 — missing: assigned_worker, PR
TASK-MEM-043 — missing: assigned_worker, PR
TASK-MEM-044 — missing: assigned_worker, PR
TASK-MEM-045 — missing: assigned_worker, PR
TASK-MEM-046 — missing: assigned_worker, PR
TASK-MEM-047 — missing: assigned_worker, PR
TASK-MEM-048 — missing: assigned_worker, PR
TASK-MEM-049 — missing: assigned_worker, PR
TASK-MEM-050 — missing: assigned_worker, PR
TASK-MEM-051 — missing: assigned_worker, PR
TASK-MEM-052 — missing: assigned_worker, PR
TASK-MEM-053 — missing: assigned_worker, PR
TASK-MEM-055 — missing: assigned_worker, PR
TASK-MEM-057 — missing: assigned_worker, PR
TASK-MEM-PROMOTION-003 — missing: assigned_worker, source_board_state, PR, register
TASK-MEM-RETRIEVAL-002 — missing: assigned_worker, source_board_state, PR, register
TASK-MEM-REVOCATION-004 — missing: assigned_worker, source_board_state, PR, register
TASK-MEM-SCHEMA-001 — missing: assigned_worker, source_board_state, PR, register
TASK-OPS-003 — missing: assigned_worker, PR
TASK-P10-02 — missing: assigned_worker, PR
TASK-P10-06 — missing: assigned_worker, PR
TASK-P11-05 — missing: assigned_worker, PR
TASK-P11-06 — missing: assigned_worker, PR
TASK-P11-10 — missing: assigned_worker, PR
TASK-P11-16 — missing: assigned_worker, PR
TASK-P12-01 — missing: assigned_worker, PR
TASK-P12-02 — missing: assigned_worker, PR
TASK-P12-04 — missing: assigned_worker, PR
TASK-P12-05 — missing: assigned_worker, PR
TASK-P12-07 — missing: assigned_worker, PR
TASK-P12-10 — missing: assigned_worker, PR
TASK-P12-11 — missing: assigned_worker, PR
TASK-P13-02 — missing: assigned_worker, PR
TASK-P13-04 — missing: assigned_worker, PR
TASK-P13-05 — missing: assigned_worker, PR
TASK-P13-06 — missing: assigned_worker, PR
TASK-P13-07 — missing: assigned_worker, PR
TASK-P13-08 — missing: assigned_worker, PR
TASK-P13-09 — missing: assigned_worker, PR
TASK-P13-13 — missing: assigned_worker, PR
TASK-P14-02 — missing: assigned_worker, PR
TASK-P14-03 — missing: assigned_worker, PR
TASK-P14-04 — missing: assigned_worker, PR
TASK-P14-05 — missing: assigned_worker, PR
TASK-P14-06 — missing: assigned_worker, PR
TASK-P14-07 — missing: assigned_worker, PR
TASK-P15-01 — missing: assigned_worker, PR
TASK-P15-02 — missing: assigned_worker, PR
TASK-P15-03 — missing: assigned_worker, PR
TASK-P15-04 — missing: assigned_worker, PR
TASK-P15-06 — missing: assigned_worker, PR
TASK-P15-07 — missing: assigned_worker, PR
TASK-P15-08 — missing: assigned_worker, PR
TASK-P15-11 — missing: assigned_worker, PR
TASK-P15-12 — missing: assigned_worker, PR
TASK-P15-13 — missing: assigned_worker, PR
TASK-P15-14 — missing: assigned_worker, PR
TASK-P15-15 — missing: assigned_worker, PR
TASK-P15-18 — missing: assigned_worker, PR
TASK-P15-19 — missing: assigned_worker, PR
TASK-P15-20 — missing: assigned_worker, PR
TASK-P15-21 — missing: assigned_worker, PR
TASK-P16-01 — missing: assigned_worker, PR
TASK-P16-03 — missing: assigned_worker, PR
TASK-P16-04 — missing: assigned_worker, PR
TASK-P16-05 — missing: assigned_worker, PR
TASK-P16-06 — missing: assigned_worker, PR
TASK-P17-03 — missing: assigned_worker, PR
TASK-P17-04 — missing: assigned_worker, PR
TASK-P17-05 — missing: assigned_worker, PR
TASK-P18-06 — missing: assigned_worker, PR
TASK-P19-02 — missing: assigned_worker, PR
TASK-P19-03 — missing: assigned_worker, PR
TASK-P19-04 — missing: assigned_worker, PR
TASK-P19-08 — missing: assigned_worker, PR
TASK-P19-10 — missing: assigned_worker, PR
TASK-P19-12 — missing: assigned_worker, PR
TASK-P19-14 — missing: assigned_worker, PR
TASK-P19-15 — missing: assigned_worker, PR
TASK-P19-16 — missing: assigned_worker, PR
TASK-P19-18 — missing: assigned_worker, PR
TASK-P19-19 — missing: assigned_worker, PR
TASK-P19-20 — missing: assigned_worker, PR
TASK-P19-21 — missing: assigned_worker, PR
TASK-P19-24 — missing: assigned_worker, PR
TASK-P19-25 — missing: assigned_worker, PR
TASK-P19-26 — missing: assigned_worker, PR
TASK-P19-27 — missing: assigned_worker, PR
TASK-P20-01 — missing: assigned_worker, PR
TASK-P20-03 — missing: assigned_worker, PR
TASK-P20-04 — missing: assigned_worker, PR
TASK-P20-07 — missing: assigned_worker, PR
TASK-P20-08 — missing: assigned_worker, PR
TASK-P20-10 — missing: assigned_worker, PR
TASK-P20-11 — missing: assigned_worker, PR
TASK-P20-13 — missing: assigned_worker, PR
TASK-P20-15 — missing: assigned_worker, PR
TASK-P20-18 — missing: assigned_worker, PR
TASK-P20-19 — missing: assigned_worker, PR
TASK-P21-01 — missing: assigned_worker, PR
TASK-P21-03 — missing: assigned_worker, PR
TASK-P21-04 — missing: assigned_worker, PR
TASK-P21-05 — missing: assigned_worker, PR
TASK-P21-06 — missing: assigned_worker, PR
TASK-P21-07 — missing: assigned_worker, PR
TASK-P22-02 — missing: assigned_worker, PR
TASK-P22-07 — missing: assigned_worker, PR
TASK-P22-08 — missing: assigned_worker, PR
TASK-P22-101 — missing: assigned_worker, PR
TASK-P22-104 — missing: assigned_worker, PR
TASK-P22-106 — missing: assigned_worker, PR
TASK-P22-108 — missing: assigned_worker, PR
TASK-P22-110 — missing: assigned_worker, PR
TASK-P22-117 — missing: assigned_worker, PR
TASK-P22-121 — missing: assigned_worker, PR
TASK-P22-122 — missing: assigned_worker, PR
TASK-P22-123 — missing: assigned_worker, PR
TASK-P22-125 — missing: assigned_worker, PR
TASK-P22-127 — missing: assigned_worker, PR
TASK-P22-128 — missing: assigned_worker, PR
TASK-P22-13 — missing: assigned_worker, PR
TASK-P22-131 — missing: assigned_worker, PR
TASK-P22-132 — missing: assigned_worker, PR
TASK-P22-133 — missing: assigned_worker, PR
TASK-P22-134 — missing: assigned_worker, PR
TASK-P22-136 — missing: assigned_worker, PR
TASK-P22-137 — missing: assigned_worker, PR
TASK-P22-144 — missing: assigned_worker, PR
TASK-P22-150 — missing: assigned_worker, PR
TASK-P22-157 — missing: assigned_worker, PR
TASK-P22-159 — missing: assigned_worker, source_board_state, PR
TASK-P22-161 — missing: assigned_worker, PR
TASK-P22-168 — missing: assigned_worker, PR
TASK-P22-17 — missing: assigned_worker, PR
TASK-P22-173 — missing: assigned_worker, PR
TASK-P22-177 — missing: assigned_worker, PR
TASK-P22-179 — missing: assigned_worker, PR
TASK-P22-183 — missing: assigned_worker, PR
TASK-P22-184 — missing: assigned_worker, PR
TASK-P22-188 — missing: assigned_worker, PR
TASK-P22-189 — missing: assigned_worker, source_board_state, PR
TASK-P22-190 — missing: assigned_worker, source_board_state, PR
TASK-P22-192 — missing: assigned_worker, PR
TASK-P22-193 — missing: assigned_worker, PR
TASK-P22-194 — missing: assigned_worker, PR
TASK-P22-196 — missing: assigned_worker, PR
TASK-P22-199 — missing: assigned_worker, PR
TASK-P22-200 — missing: assigned_worker, PR
TASK-P22-203 — missing: assigned_worker, PR
TASK-P22-207 — missing: assigned_worker, PR
TASK-P22-209 — missing: assigned_worker, PR
TASK-P22-21 — missing: assigned_worker, PR
TASK-P22-211 — missing: assigned_worker, PR
TASK-P22-213 — missing: assigned_worker, PR
TASK-P22-217 — missing: assigned_worker, PR
TASK-P22-219 — missing: assigned_worker, PR
TASK-P22-221 — missing: assigned_worker, PR
TASK-P22-223 — missing: assigned_worker, PR
TASK-P22-227 — missing: assigned_worker, PR
TASK-P22-229 — missing: assigned_worker, PR
TASK-P22-231 — missing: assigned_worker, PR
TASK-P22-233 — missing: assigned_worker, PR
TASK-P22-236 — missing: assigned_worker, PR
TASK-P22-238 — missing: assigned_worker, PR
TASK-P22-239 — missing: assigned_worker, PR
TASK-P22-240 — missing: assigned_worker, PR
TASK-P22-241 — missing: assigned_worker, source_board_state, PR
TASK-P22-243 — missing: assigned_worker, PR
TASK-P22-245 — missing: assigned_worker, PR
TASK-P22-248 — missing: assigned_worker, PR
TASK-P22-249 — missing: assigned_worker, PR
TASK-P22-25 — missing: assigned_worker, PR
TASK-P22-251 — missing: assigned_worker, PR
TASK-P22-252 — missing: assigned_worker, PR
TASK-P22-254 — missing: assigned_worker, PR
TASK-P22-255 — missing: assigned_worker, PR
TASK-P22-261 — missing: assigned_worker, PR
TASK-P22-264 — missing: assigned_worker, PR
TASK-P22-265 — missing: assigned_worker, PR
TASK-P22-266 — missing: assigned_worker, PR
TASK-P22-270 — missing: assigned_worker, source_board_state, PR
TASK-P22-272 — missing: assigned_worker, PR
TASK-P22-277 — missing: assigned_worker, source_board_state, PR
TASK-P22-279 — missing: assigned_worker, source_board_state, PR
TASK-P22-28 — missing: assigned_worker, PR
TASK-P22-281 — missing: assigned_worker, PR
TASK-P22-283 — missing: assigned_worker, PR
TASK-P22-284 — missing: assigned_worker, PR
TASK-P22-288 — missing: assigned_worker, PR
TASK-P22-289 — missing: assigned_worker, PR
TASK-P22-29 — missing: assigned_worker, PR
TASK-P22-291 — missing: assigned_worker, PR
TASK-P22-293 — missing: assigned_worker, PR
TASK-P22-294 — missing: assigned_worker, PR
TASK-P22-295 — missing: assigned_worker, PR
TASK-P22-298 — missing: assigned_worker, PR
TASK-P22-301 — missing: assigned_worker, PR
TASK-P22-304 — missing: assigned_worker, PR
TASK-P22-307 — missing: assigned_worker, PR
TASK-P22-308 — missing: assigned_worker, PR
TASK-P22-309 — missing: assigned_worker, PR
TASK-P22-311 — missing: assigned_worker, PR
TASK-P22-314 — missing: assigned_worker, PR
TASK-P22-320 — missing: assigned_worker, PR
TASK-P22-322 — missing: assigned_worker, PR
TASK-P22-323 — missing: assigned_worker, PR
TASK-P22-325 — missing: assigned_worker, PR
TASK-P22-326 — missing: assigned_worker, PR
TASK-P22-329 — missing: assigned_worker, PR
TASK-P22-33 — missing: assigned_worker, PR
TASK-P22-330 — missing: assigned_worker, PR
TASK-P22-332 — missing: assigned_worker, PR
TASK-P22-339 — missing: assigned_worker, PR
TASK-P22-34 — missing: assigned_worker, PR
TASK-P22-340 — missing: assigned_worker, PR
TASK-P22-342 — missing: assigned_worker, PR
TASK-P22-344 — missing: assigned_worker, PR
TASK-P22-346 — missing: assigned_worker, PR
TASK-P22-348 — missing: assigned_worker, PR
TASK-P22-352 — missing: assigned_worker, PR
TASK-P22-354 — missing: assigned_worker, PR
TASK-P22-358 — missing: assigned_worker, PR
TASK-P22-36 — missing: assigned_worker, PR
TASK-P22-360 — missing: assigned_worker, PR
TASK-P22-362 — missing: assigned_worker, PR
TASK-P22-366 — missing: assigned_worker, PR
TASK-P22-369 — missing: assigned_worker, PR
TASK-P22-37 — missing: assigned_worker, PR
TASK-P22-371 — missing: assigned_worker, PR
TASK-P22-377 — missing: assigned_worker, PR
TASK-P22-378 — missing: assigned_worker, PR
TASK-P22-380 — missing: assigned_worker, PR
TASK-P22-386 — missing: assigned_worker, PR
TASK-P22-390 — missing: assigned_worker, PR
TASK-P22-391 — missing: assigned_worker, PR
TASK-P22-395 — missing: assigned_worker, PR
TASK-P22-397 — missing: assigned_worker, PR
TASK-P22-399 — missing: assigned_worker, PR
TASK-P22-405 — missing: assigned_worker, PR
TASK-P22-407 — missing: assigned_worker, PR
TASK-P22-408 — missing: assigned_worker, PR
TASK-P22-41 — missing: assigned_worker, PR
TASK-P22-410 — missing: assigned_worker, PR
TASK-P22-411 — missing: assigned_worker, PR
TASK-P22-412 — missing: assigned_worker, PR
TASK-P22-414 — missing: assigned_worker, PR
TASK-P22-418 — missing: assigned_worker, PR
TASK-P22-421 — missing: assigned_worker, PR
TASK-P22-422 — missing: assigned_worker, PR
TASK-P22-424 — missing: assigned_worker, PR
TASK-P22-425 — missing: assigned_worker, PR
TASK-P22-43 — missing: assigned_worker, source_board_state, PR
TASK-P22-46 — missing: assigned_worker, PR
TASK-P22-49 — missing: assigned_worker, PR
TASK-P22-52 — missing: assigned_worker, PR
TASK-P22-53-CP2 — missing: assigned_worker, PR
TASK-P22-53 — missing: assigned_worker, source_board_state, PR
TASK-P22-55 — missing: assigned_worker, PR
TASK-P22-60 — missing: assigned_worker, PR
TASK-P22-61 — missing: assigned_worker, PR
TASK-P22-62 — missing: assigned_worker, PR
TASK-P22-63 — missing: assigned_worker, PR
TASK-P22-65 — missing: assigned_worker, PR
TASK-P22-68 — missing: assigned_worker, PR
TASK-P22-71 — missing: assigned_worker, PR
TASK-P22-72 — missing: assigned_worker, PR
TASK-P22-77 — missing: assigned_worker, PR
TASK-P22-79 — missing: assigned_worker, PR
TASK-P22-82 — missing: assigned_worker, PR
TASK-P22-84 — missing: assigned_worker, PR
TASK-P22-86 — missing: assigned_worker, PR
TASK-P22-95 — missing: assigned_worker, PR
TASK-P22-97 — missing: assigned_worker, PR
TASK-P22-98 — missing: assigned_worker, PR
TASK-P9-02 — missing: assigned_worker, PR
TASK-P9-03 — missing: assigned_worker, PR
TASK-P9-05 — missing: assigned_worker, PR
TASK-P9-07 — missing: assigned_worker, PR
TASK-P9-09 — missing: assigned_worker, PR
TASK-P9-10 — missing: assigned_worker, PR
TASK-P9-12 — missing: assigned_worker, PR
TASK-P9-13 — missing: assigned_worker, PR
TASK-P9-14 — missing: assigned_worker, PR
TASK-REL-001 — missing: assigned_worker, PR
TASK-REL-002 — missing: assigned_worker, source_board_state, PR
TASK-REL-068 — missing: assigned_worker, PR
TASK-REL-069 — missing: assigned_worker, PR
TASK-REL-070 — missing: assigned_worker, PR
TASK-REL-090 — missing: assigned_worker, source_board_state, PR
TASK-REL-094 — missing: assigned_worker, PR
TASK-REL-104 — missing: assigned_worker, PR
TASK-REL-106 — missing: assigned_worker, PR
TASK-REL-107 — missing: assigned_worker, PR
TASK-REL-108 — missing: assigned_worker, PR
TASK-REL-111 — missing: assigned_worker, source_board_state, PR
TASK-REL-112 — missing: assigned_worker, source_board_state, PR
TASK-REL-113 — missing: assigned_worker, source_board_state, PR
TASK-REL-116 — missing: assigned_worker, PR
TASK-REL-117 — missing: assigned_worker, PR
TASK-REL-118 — missing: assigned_worker, PR
TASK-REL-119 — missing: assigned_worker, PR
TASK-REL-120 — missing: assigned_worker, PR
TASK-REL-121 — missing: assigned_worker, PR
TASK-REL-122 — missing: assigned_worker, PR
TASK-REL-123 — missing: assigned_worker, PR
TASK-REL-125 — missing: assigned_worker, PR
TASK-REL-127 — missing: assigned_worker, PR
TASK-REL-130 — missing: assigned_worker, PR
TASK-REL-131 — missing: assigned_worker, source_board_state, PR
TASK-REL-134 — missing: assigned_worker, PR
TASK-REL-136 — missing: assigned_worker, PR
TASK-REL-138 — missing: assigned_worker, PR
TASK-REL-140 — missing: assigned_worker, PR
TASK-REL-141 — missing: assigned_worker, PR
TASK-REL-142 — missing: assigned_worker, PR
TASK-REL-147 — missing: assigned_worker, PR
TASK-REL-149 — missing: assigned_worker, source_board_state, PR
TASK-REL-152 — missing: assigned_worker, PR
TASK-REL-154 — missing: assigned_worker, PR
TASK-REL-155 — missing: assigned_worker, PR
TASK-REL-159-SPEED — missing: assigned_worker, source_board_state, PR
TASK-SEN-019-A — missing: assigned_worker, source_board_state, PR, register
TASK-SEN-019-B — missing: assigned_worker, source_board_state, PR, register
TASK-SEN-019-C — missing: assigned_worker, source_board_state, PR, register
TASK-SEN-019-D — missing: assigned_worker, source_board_state, PR, register
TASK-SEN-022 — missing: assigned_worker, PR
TASK-VAL-001 — missing: assigned_worker, PR
TASK-VAL-002 — missing: assigned_worker, PR
TASK-VOI-016 — missing: assigned_worker, source_board_state, PR
TASK-VOI-017 — missing: assigned_worker, source_board_state, PR
TASK-VOI-018 — missing: assigned_worker, source_board_state, PR
TASK-VOI-020 — missing: assigned_worker, source_board_state, PR
TASK-VOI-021 — missing: assigned_worker, source_board_state, PR
TASK-VOI-022 — missing: assigned_worker, source_board_state, PR
TASK-VOI-023 — missing: assigned_worker, source_board_state, PR
TASK-VOI-024 — missing: assigned_worker, source_board_state, PR
TASK-VOI-027 — missing: assigned_worker, PR
TASK-VOI-029 — missing: assigned_worker, PR
TASK-VOI-030 — missing: assigned_worker, PR
TASK-VOI-031 — missing: assigned_worker, PR
TASK-VOI-045 — missing: assigned_worker, PR
TASK-VOI-046 — missing: assigned_worker, source_board_state, PR
TASK-VOI-047 — missing: assigned_worker, PR
TASK-VOI-048 — missing: assigned_worker, PR
TASK-VOI-049 — missing: assigned_worker, PR
TASK-VOICE-E2E-003 — missing: assigned_worker, source_board_state, PR
TASK-VYR-01A — missing: assigned_worker, PR, register
TASK-VYR-01B — missing: assigned_worker, PR, register
TASK-VYR-046 — missing: assigned_worker, PR
TASK-VYR-052 — missing: assigned_worker, PR
TASK-VYR-086 — missing: assigned_worker, PR
TASK-VYR-088 — missing: assigned_worker, PR
TASK-VYR-089 — missing: assigned_worker, PR
TASK-VYR-090 — missing: assigned_worker, PR
TASK-VYR-091 — missing: assigned_worker, PR
TASK-VYR-092 — missing: assigned_worker, PR
TASK-VYR-093 — missing: assigned_worker, PR
TASK-VYR-094 — missing: assigned_worker, PR
TASK-VYR-095 — missing: assigned_worker, PR
TASK-VYR-096 — missing: assigned_worker, PR
TASK-VYR-097 — missing: assigned_worker, PR
TASK-VYR-098 — missing: assigned_worker, PR
TASK-VYR-099 — missing: assigned_worker, PR
TASK-VYR-100 — missing: assigned_worker, PR
TASK-VYR-101 — missing: assigned_worker, PR
TASK-VYR-102 — missing: assigned_worker, PR
TASK-VYR-103 — missing: assigned_worker, PR
TASK-VYR-104 — missing: assigned_worker, PR
TASK-VYR-105 — missing: assigned_worker, PR
TASK-VYR-106 — missing: assigned_worker, PR
TASK-VYR-108 — missing: assigned_worker, PR
TASK-VYR-109 — missing: assigned_worker, PR
TASK-VYR-110 — missing: assigned_worker, PR
TASK-VYR-111 — missing: assigned_worker, PR
TASK-VYR-112 — missing: assigned_worker, PR
TASK-WEB-004-FIX-01 — missing: assigned_worker, PR
TASK-WEB-004-FIX-02 — missing: assigned_worker, PR
TASK-WEB-004-FOLLOWUP-01 — missing: assigned_worker, PR
TASK-WEB-007 — missing: assigned_worker, source_board_state, PR
VYR-NEXT-001 — missing: assigned_worker, source_board_state, PR, register
VYR-NEXT-002 — missing: assigned_worker, source_board_state, PR, register
VYR-NEXT-003 — missing: assigned_worker, source_board_state, PR, register
VYR-NEXT-004 — missing: assigned_worker, source_board_state, PR, register
TASK-MEM-054 — missing: PR
TASK-P16-09 — missing: PR
TASK-P22-139 — missing: PR
TASK-P22-142 — missing: PR
TASK-P22-151 — missing: PR
TASK-P22-26 — missing: PR
TASK-P22-285 — missing: PR
TASK-P22-372 — missing: PR
TASK-P22-400 — missing: PR
TASK-P22-437 — missing: PR
TASK-P22-445 — missing: PR
TASK-P22-528 — missing: PR
TASK-P22-544 — missing: PR
TASK-P22-576 — missing: PR
TASK-P22-583 — missing: PR
TASK-P22-600 — missing: PR
TASK-P22-622 — missing: PR
TASK-P22-628 — missing: PR
TASK-P22-630 — missing: PR
TASK-P22-634 — missing: PR
TASK-P22-640 — missing: PR
TASK-P22-642 — missing: PR
TASK-P22-646 — missing: PR
TASK-P22-647 — missing: PR
TASK-P22-661 — missing: PR
TASK-P22-662 — missing: PR
TASK-P22-663 — missing: PR
TASK-P22-668 — missing: PR
TASK-P22-669 — missing: PR
TASK-P22-674 — missing: PR
TASK-P22-676 — missing: PR
TASK-P22-677 — missing: PR
TASK-P22-680 — missing: PR
TASK-P22-681 — missing: PR
TASK-P22-682 — missing: PR
TASK-P22-683 — missing: PR
TASK-P22-689 — missing: PR
TASK-P22-690 — missing: PR
TASK-P22-695 — missing: PR
TASK-P22-698 — missing: PR
TASK-P22-699 — missing: PR
TASK-P22-701 — missing: PR
TASK-P22-703 — missing: PR
TASK-P22-710 — missing: PR
TASK-P22-716 — missing: PR
TASK-P22-719 — missing: PR
TASK-P22-720 — missing: PR
TASK-P22-721 — missing: PR
TASK-P22-723 — missing: PR
TASK-P22-726 — missing: PR
TASK-P22-727 — missing: PR
TASK-P22-728 — missing: PR
TASK-P22-733 — missing: PR
TASK-P22-735 — missing: PR
TASK-P22-742 — missing: PR
TASK-P22-748 — missing: PR
TASK-P22-751 — missing: PR
TASK-P22-754 — missing: PR
TASK-P22-763 — missing: PR
TASK-P22-767 — missing: PR
TASK-P22-772 — missing: PR
TASK-P22-774 — missing: PR
TASK-P22-775 — missing: PR
TASK-P22-777 — missing: PR
TASK-P22-78 — missing: PR
TASK-P22-782 — missing: PR
TASK-P22-784 — missing: PR
TASK-P22-785 — missing: PR
TASK-P22-786 — missing: PR
TASK-P22-788 — missing: PR
TASK-P22-789 — missing: PR
TASK-P22-790 — missing: PR
TASK-P22-793 — missing: PR
TASK-P22-794 — missing: PR
TASK-P22-796 — missing: PR
TASK-P22-798 — missing: PR
TASK-P22-800 — missing: PR
TASK-P22-802 — missing: PR
TASK-P22-804 — missing: PR
TASK-P22-806 — missing: PR
TASK-P22-807 — missing: PR
TASK-P22-809 — missing: PR
TASK-P22-810 — missing: PR
TASK-P22-811 — missing: PR
TASK-P22-812 — missing: PR
TASK-P22-814 — missing: PR
TASK-P22-819 — missing: PR
TASK-P22-822 — missing: PR
TASK-P22-824 — missing: PR
TASK-P22-827 — missing: PR
TASK-P22-828 — missing: PR
TASK-P22-830 — missing: PR
TASK-P22-832 — missing: PR
TASK-P22-833 — missing: PR
TASK-P22-834 — missing: PR
TASK-P22-835 — missing: PR
TASK-P22-836 — missing: PR
TASK-P22-837 — missing: PR
TASK-P22-839 — missing: PR
TASK-P22-840 — missing: PR
TASK-P22-841 — missing: PR
TASK-P22-842 — missing: PR
TASK-P22-843 — missing: PR
TASK-P22-844 — missing: PR
TASK-P22-845 — missing: PR
TASK-P22-848 — missing: PR
TASK-P22-849 — missing: PR
TASK-P22-850 — missing: PR
TASK-P22-852 — missing: PR
TASK-P22-853 — missing: PR
TASK-P22-855 — missing: PR
TASK-P22-856 — missing: PR
TASK-P22-857 — missing: PR
TASK-RP-IG-INF-01 — missing: assigned_worker, PR, register
TASK-RP-IG-INF-03 — missing: assigned_worker, PR, register
TASK-RP-IG-INF-06 — missing: assigned_worker, PR, register
TASK-RP-INF-001 — missing: assigned_worker, PR, register
TASK-RP-INF-002 — missing: assigned_worker, PR, register
TASK-RP-INF-003-W5 — missing: assigned_worker, PR, register
TASK-RP-INF-005 — missing: assigned_worker, PR, register
TASK-RP-INF-006 — missing: assigned_worker, PR, register
TASK-RP-INF-008 — missing: assigned_worker, PR, register
TASK-RP-INF-009 — missing: assigned_worker, PR, register
TASK-RP-INF-049 — missing: assigned_worker, PR, register
TASK-RP-P22-03-FIX — missing: assigned_worker, PR, register
TASK-RP-P22-14 — missing: assigned_worker, PR, register
TASK-RP-P22-15 — missing: assigned_worker, PR, register
TASK-RP-P22-27 — missing: assigned_worker, PR, register
TASK-RP-REL-167 — missing: assigned_worker, PR, register
TASK-RP-WF-015-INFERENCE-001 — missing: assigned_worker, PR, register
TASK-STR-FWD-010 — missing: PR
TASK-STR-FWD-011 — missing: PR
TASK-STR-FWD-014 — missing: PR
TASK-STRAT-IMPL-DONCHIAN-001 — missing: assigned_worker, source_board_state, PR
TASK-STRAT-IMPL-ICHIMOKU-001 — missing: assigned_worker, source_board_state, PR
TASK-UI-FONTS-001 — missing: PR
TASK-VOICE-DISPATCH-001 — missing: PR
TASK-VOICE-ROOM-001 — missing: PR
TASK-STRAT-IMPL-ORB-001 — missing: assigned_worker, source_board_state, PR
TASK-FTA-003 — missing: assigned_worker, source_board_state, PR, register
TASK-DEP-FTA-003A — missing: assigned_worker, source_board_state, PR, register
TASK-FTA-001-M100 — missing: assigned_worker, source_board_state, PR, register
TASK-DEP-FTA-001A — missing: assigned_worker, source_board_state, PR, register
TASK-DEP-FTA-001B — missing: assigned_worker, source_board_state, PR, register

## Appendix B — task_id-bearing entries excluded as cross-references / stubs (not records)

68 pure cross-reference dicts (keys only: duplicate_of / cross_ref / caveats / missing_piece / flag / reason) under members_merge_duplicate, members_close_dead, member_cross_refs, member_flags, direct_prerequisite, required_prerequisites, dependencies, downstream, downstream_consumers, entries, exempt-packs (packs_complete_with_caveats / packs_at_4_of_5); 2 successor references (TASK-P22-436, TASK-P22-447 — full records exist elsewhere in the file); 3 filed_separately stubs (TASK-P22-174, TASK-P22-169, TASK-P22-185); 3 extra_verified_records stubs (TASK-WF-006, TASK-UI-LIVING-001, TASK-UI-LIVING-002).
