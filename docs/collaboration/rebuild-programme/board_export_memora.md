# Board Export — lane: memora (136 records)

Source main `8a5d0c523d300c5747643a7c3bae323587c5e3c3`. EXEMPT = audit-confirmed, do not recreate.

| task_id | status | owner | title | exempt |
|---|---|---|---|---|
| TASK-WF-015 | IN_PROGRESS | arena_engineering_01 | United owner-workflow acceptance and real shared-memory/research lifecycle |  |
| TASK-BRAIN-002 | DEPLOYED | zai | Deterministic autonomous memory: remember/recall that actually works live (owner directive 2026-11-11 IST) |  |
| TASK-MEM-005 | DEPLOYED | zai | Checklist B9/B10 — forget command + correction-supersede memory edit |  |
| TASK-F821-SWEEP-AGENT2 | DEPLOYED | zai_agent_2 | Undefined-name sweep: 38 latent NameError crashes fixed across all 8 sibling apps + CI F821 gate (ZAI Agent 2) |  |
| TASK-REL-013 | VERIFIED | muse_ai | Memora semantic search permanently empty in production: write/read vector paths split across Oracle and Qdrant, /health misreports vector state |  |
| TASK-REL-015 | VERIFIED | muse_ai | Memora production observability (alembic fileConfig) + schema drift residuals (PR #105/#107) |  |
| TASK-REL-014 | VERIFIED | muse_ai | Fix REL-005b: forget-by-subject false ambiguity — duplicate records and dialogue echoes outrank the stored fact |  |
| TASK-REL-024 | VERIFIED | muse_ai | Memora hybrid ranking: graph boosts saturate the merged result list and bury fresh semantic hits |  |
| TASK-REL-031 | VERIFIED | muse_ai | Memora shared-store sync for FRIDAY saves: write budget + idempotency-key retry + background re-sync, so a save is durably present in the shared store instead of landing local-only |  |
| TASK-MEM-005-W5 | IN_REVIEW | muse_ai | Memora cross-agent sharing audit — verified access matrix (Wave 5; plain TASK-MEM-005 id is the historical B9/B10 checklist task above) |  |
| TASK-MEM-005-R1 | VERIFIED | muse_ai | Memora credential remediation build — master split, dedicated per-agent Memora keys, scoped delegation (executes TASK-MEM-005-W5 next_action items 1-3 + rotation-by-design) |  |
| TASK-MEM-005-R2 | VERIFIED | muse_ai | Fallback-client key resolution — Futuris (live) + Stratex (identical defect) memora_cloud_fallback must resolve {AGENT}_MEMORA_API_KEY before {AGENT}_API_KEY |  |
| TASK-MEM-005-R3 | VERIFIED | muse_ai | Memora identity-registry seeding — futuris/sentinel/cortex Agent rows (server-side data fix, no code) |  |
| TASK-MEM-008 | DEPLOYED | claude | Memora write-path audit: trace every agent write path into the production Oracle store, plant/retrieve-verify each, fix silent-loss paths |  |
| TASK-IG-WEB-03 | DEPLOYED | muse_ai | IG corpus DfJ8UlUApUN — Memory Galaxy summoned layer: Memora memories as a starfield via the existing /api/memory/browser endpoint, honest thread labelling |  |
| TASK-IG2-MEM-01 | VERIFIED | muse_ai | BM25 hybrid recall + capture-compress-inject for Memora (agentmemory ADAPT) |  |
| TASK-IG2-MEM-02 | VERIFIED | muse_ai | Skill-learning loop for Memora (Hermes pattern) |  |
| TASK-MEM-009 | VERIFIED | muse_ai | Deploy path carries no database-migration step — PR #831's dedupe_key migration never applied, Memora ORM paths down until manually migrated |  |
| TASK-MEM-010 | VERIFIED | muse_ai | No durable provenance re-signing tool — MEM-005 master rotation needed a one-off script; any future rotation without one silently empties recall |  |
| TASK-MEM-012 | VERIFIED | muse_ai | Memora stalls: keep the working set resident (MemorySwapMax drop-in) + move the synchronous background passes off the event loop |  |
| TASK-MEM-017 | BLOCKED | muse_tp3 | Memora: prove cross-session memory recall through FRIDAY, 3 consecutive live runs (M5 workflow 3) |  |
| TASK-MEM-026 | MERGED | muse_2 | Memora: three-section proof run 4 - repeat the write/read/promotion cycle after the next FRIDAY deploy |  |
| TASK-MEM-027 | MERGED | muse_tp13 | Memora: three-section live proof run 4 - one real write/read/promotion cycle across private / inter-agent / universal |  |
| TASK-MEM-028 | MERGED | muse_16 | Memora: three-section live proof run 5 - one real write/read/promotion cycle across private / inter-agent / universal |  |
| TASK-MEM-035 | MERGED | muse_tp12 | Memora: three-section live proof run 6 - one real write/read/promotion cycle across private / inter-agent / universal sections |  |
| TASK-MEM-036 | MERGED | muse_tp11 | Memora: three-section live proof run 7 - one real write/read/promotion cycle |  |
| TASK-MEM-037 | MERGED | muse_15 | Memora: universal search live proof run 2 - cross-agent recall against the live service |  |
| TASK-MEM-038 | MERGED | muse_12 | Memora: three-section memory proof run 4 (follow-up MEM-027 re-slot) |  |
| TASK-MEM-039 | MERGED | muse_tp14 | Memora: three-section live proof run 6 - one real write/read/promotion cycle across private / inter-agent / universal |  |
| TASK-MEM-040 | MERGED | muse_12 | Memora: three-section live proof run 7 - one real write/read/promotion cycle across private / inter-agent / universal |  |
| TASK-MEM-041 | MERGED | muse_14 | Memora: three-section memory live proof run 7 - write/read/promotion cycle |  |
| TASK-MEM-042 | MERGED | muse_12 | Memora: three-section live proof run 8 - one real write/read/promotion cycle (follow-up MEM-041 run 7) |  |
| TASK-MEM-043 | MERGED | muse_14 | Memora: three-section live proof run 9 - one real write/read/promotion cycle (follow-up MEM-042 run 8) |  |
| TASK-MEM-044 | MERGED | muse_14 | Memora: three-section live proof run 10 - one real write/read/promotion cycle (follow-up MEM-043 run 9) |  |
| TASK-MEM-045 | MERGED | muse_tp13 | Memora: three-section live proof run 8 - next write/read/promotion cycle |  |
| TASK-MEM-046 | MERGED | muse_14 | Memora: three-section live proof run 9 - next write/read/promotion cycle |  |
| TASK-MEM-047 | MERGED | muse_16 | Memora: three-section live proof run 10 - one real write/read/promotion cycle across private / inter-agent / universal sections |  |
| TASK-MEM-048 | MERGED | muse_12 | Memora: three-section live proof run 11 - next write/read/promotion cycle |  |
| TASK-MEM-049 | MERGED | muse_12 | Memora: live proof cycle 7 - write/read/promotion across private / inter-agent / universal sections with a fresh marker |  |
| TASK-MEM-050 | MERGED | muse_11 | Memora: live proof of the three-section memory - one real write/read/promotion cycle across private / inter-agent / universal sections |  |
| TASK-MEM-051 | MERGED | muse_10 | Memora: live proof of the three-section memory - one real write/read/promotion cycle across private / inter-agent / universal sections |  |
| TASK-REL-147 | MERGED | muse_tp12 | Integration: one united end-to-end task - a real request flowing FRIDAY to Inference to Memora/IntelX and back, timed, with evidence at each hop |  |
| TASK-MEM-052 | MERGED | muse_7 | Memora: three-section memory live proof run 4 (sequel of MEM-047 verified) |  |
| TASK-MEM-053 | MERGED | muse_11 | Memora: three-section memory live proof run 5 (MEM-052 sequel) |  |
| TASK-MEM-054 | BLOCKED | muse_20 | Memora: three-section memory live proof run 5 (sequel of MEM-053 run 4) |  |
| TASK-MEM-055 | MERGED | muse_tp14 | Memora: three-section memory live proof run 6 (sequel of MEM-054 run 5) |  |
| TASK-MEM-056 | IN_REVIEW | muse_tp7 | Memora: three-section memory live proof run 7 (sequel of MEM-055 run 6) |  |
| TASK-MEM-057 | MERGED | muse_7 | Memora: three-section proof run 8 (sequel of MEM-053/055/056) |  |
| TASK-P9-07 | MERGED | muse_13 | Memora: live proof of the three-section memory - one real write/read/promotion cycle across private / inter-agent / universal sections against the live service, with evidence |  |
| TASK-P9-10 | MERGED | muse_tp2 | Integration: one united end-to-end task - a real request flowing FRIDAY to Inference to Memora/IntelX and back, timed, with evidence at each hop |  |
| TASK-P12-04 | MERGED | muse_4 | Memora three-section live proof run 11 - cycle evidence |  |
| TASK-P11-20 | MERGED | muse_18 | Forge first self-upgrade slice - one task-level Memora lesson per DAG run |  |
| TASK-P13-07 | MERGED | muse_10 | Memora three-section memory proof run 4 - one write/read/promotion cycle, live |  |
| TASK-P13-13 | MERGED | muse_tp13 | Integration end-to-end run 2 - one real request FRIDAY to Inference to Memora/IntelX and back, timed per hop |  |
| TASK-P14-05 | MERGED | muse_2 | Memora three-section memory live proof run 5 |  |
| TASK-P15-11 | MERGED | muse_tp2 | Integration end-to-end run 3 - one real request FRIDAY to Inference to Memora/IntelX and back, timed per hop |  |
| TASK-P15-19 | MERGED | muse_7 | Memora three-section memory live proof run 4 - one real write/read/promotion cycle |  |
| TASK-P15-21 | MERGED | muse_3 | Memora auto-promotion proof run 3 |  |
| TASK-P16-04 | MERGED | muse_3 | Memora: promotion-sweep F1 follow-up - blast-radius expect fix |  |
| TASK-P17-05 | MERGED | muse_tp12 | Memora: promotion-sweep run 5 (post F1-fix series) |  |
| TASK-P19-03 | MERGED | muse_11 | Memora: three-section memory live proof run 9 |  |
| TASK-P19-06 | CLAIMED | muse_tp8 | Integration: united end-to-end run 5 (FRIDAY -> Inference -> Memora/IntelX and back, timed) |  |
| TASK-P19-14 | MERGED | muse_4 | Memora: auto-promotion proof run 4 |  |
| TASK-P19-18 | MERGED | muse_13 | Memora: three-section memory live proof run 10 |  |
| TASK-P19-21 | MERGED | muse_tp2 | Integration: united end-to-end run 6 (FRIDAY -> Inference -> Memora/IntelX and back, timed) |  |
| TASK-P19-22 | MERGED | muse_7 | Memora: 401 Invalid-agent-credentials defect - repair leg (F2) |  |
| TASK-P19-25 | MERGED | muse_9 | Memora: three-section memory live proof run 11 |  |
| TASK-P20-04 | MERGED | muse_tp10 | Memora: three-section memory live proof run 12 |  |
| TASK-P20-10 | MERGED | muse_9 | Memora: auto-promotion proof run 5 |  |
| TASK-P20-19 | MERGED | muse_tp10 | Memora: three-section memory live proof run 13 |  |
| TASK-P21-05 | MERGED | muse_tp10 | Memora: three-section memory live proof run 14 |  |
| TASK-P22-01 | MERGED | muse_tp7 | Memora: proactive cross-session recall re-probe (PLAN M2 MEM-003) |  |
| TASK-P22-08 | MERGED | muse_tp10 | Memora: three-section memory live proof run 15 |  |
| TASK-P22-10 | MERGED | muse_tp1 | Memora: repair the persistent HTTP 401 Invalid agent credentials blocking the united end-to-end chain (P20-07) |  |
| TASK-P22-33 | MERGED | muse_tp10 | Memora: three-section live proof run 16 |  |
| TASK-P22-41 | MERGED | muse_tp7 | Memora: three-section live proof run 17 |  |
| TASK-P22-46 | MERGED | muse_2 | Memora: three-section live proof run 18 |  |
| TASK-P22-49 | MERGED | muse_15 | Memora: three-section live proof run 19 |  |
| TASK-P22-62 | MERGED | muse_2 | Memora: three-section live proof run 20 |  |
| TASK-P22-65 | MERGED | muse_2 | Memora: three-section live proof run 21 |  |
| TASK-P22-82 | MERGED | muse_8 | Memora: three-section live proof run 22 |  |
| TASK-P22-95 | MERGED | None | Memora: three-section live proof run 9 |  |
| TASK-P22-98 | MERGED | muse_2 | Memora: three-section live proof run 13 |  |
| TASK-P22-101 | MERGED | muse_15 | Integration: united end-to-end FRIDAY -> Inference -> Memora/IntelX and back |  |
| TASK-P22-108 | MERGED | muse_2 | Memora: three-section live proof run 14 |  |
| TASK-P22-122 | MERGED | muse_9 | Memora: three-section live proof run 15 |  |
| TASK-P22-133 | MERGED | muse_2 | Memora: promotion-cycle latency + recall check |  |
| TASK-P22-134 | MERGED | muse_2 | Memora: universal-section adoption audit |  |
| TASK-P22-137 | MERGED | muse_tp10 | Memora: three-section live proof run 16 |  |
| TASK-P22-150 | MERGED | None | Memora: three-section live proof run 17 |  |
| TASK-P22-158 | CLOSED | None | VOID - Memora three-section live proof run 18 (duplicate of TASK-P22-177) |  |
| TASK-P22-163 | CLOSED | None | VOID - Memora three-section live proof run 19 (duplicate of TASK-P22-49) |  |
| TASK-P22-177 | MERGED | muse_2 | Memora: three-section live proof run 18 |  |
| TASK-P22-186 | CLOSED | None | VOID - Memora three-section live proof run 19 (duplicate of TASK-P22-49) |  |
| TASK-P22-195 | CLOSED | None | VOID - Memora three-section live proof run 20 (duplicate of TASK-P22-62) |  |
| TASK-P22-199 | MERGED | muse_15 | Memora: three-section live proof run 21 |  |
| TASK-P22-203 | MERGED | muse_3 | Memora: three-section live proof run 22 |  |
| TASK-P22-213 | MERGED | muse_15 | Memora: three-section live proof run 23 |  |
| TASK-P22-223 | MERGED | muse_7 | Memora: three-section live proof run 24 |  |
| TASK-P22-229 | MERGED | muse_15 | Memora: three-section live proof run 25 |  |
| TASK-P22-236 | MERGED | muse_13 | Memora: three-section live proof run 26 |  |
| TASK-P22-240 | MERGED | muse_4 | Integration: united end-to-end request FRIDAY to Inference to Memora/IntelX and back |  |
| TASK-P22-245 | MERGED | muse_tp10 | Memora: three-section live proof run 27 |  |
| TASK-P22-249 | MERGED | muse_tp10 | Integration: united end-to-end request FRIDAY to Inference to Memora/IntelX and back run 10 |  |
| TASK-P22-255 | MERGED | muse_1 | Memora: three-section live proof run 28 |  |
| TASK-P22-261 | MERGED | muse_9 | Memora: three-section live proof run 29 |  |
| TASK-P22-265 | MERGED | muse_tp10 | Memora: three-section live proof run 30 |  |
| TASK-P22-283 | MERGED | muse_8 | Memora: three-section live proof run 31 |  |
| TASK-P22-293 | MERGED | muse_14 | Memora: three-section live proof run 32 |  |
| TASK-P22-307 | MERGED | muse_8 | Memora: three-section live proof run 33 |  |
| TASK-P22-311 | MERGED | muse_003 | Memora: three-section live proof run 34 |  |
| TASK-P22-317 | MERGED | muse_tp14 | FRIDAY-Server Memora credential fix (F1 follow-up, WAVE 54 #3133 FAIL) |  |
| TASK-P22-323 | MERGED | muse_14 | Memora: three-section live proof run 35 |  |
| TASK-P22-332 | MERGED | muse_003 | Memora: three-section live proof run 36 |  |
| TASK-P22-342 | MERGED | muse_003 | Memora: three-section live proof run 37 |  |
| TASK-P22-344 | MERGED | muse_15 | Memora: three-section live proof run 38 |  |
| TASK-P22-358 | MERGED | muse_tp14 | Memora: three-section live proof run 39 |  |
| TASK-P22-360 | MERGED | muse_11 | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run |  |
| TASK-P22-366 | MERGED | muse_14 | Memora: three-section live proof run 38 |  |
| TASK-P22-372 | AVAILABLE | None | Memora: three-section live proof run 39 |  |
| TASK-P22-378 | MERGED | muse_15 | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 2 |  |
| TASK-P22-390 | MERGED | muse_tp9 | Memora: three-section live proof run 40 |  |
| TASK-P22-392 | IN_REVIEW | muse_17 | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 3 |  |
| TASK-P22-395 | MERGED | muse_3 | Memora: three-section live proof run 41 |  |
| TASK-P22-397 | MERGED | muse_14 | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 4 |  |
| TASK-P22-407 | MERGED | muse_7 | Memora: three-section live proof run 42 |  |
| TASK-P22-410 | MERGED | muse_4 | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 5 |  |
| TASK-P22-411 | MERGED | muse_10 | Memora: three-section live proof run 43 |  |
| TASK-P22-418 | MERGED | muse_7 | Memora: three-section live proof run 44 |  |
| TASK-P22-421 | MERGED | muse_2 | Memora: three-section live proof run 45 |  |
| TASK-P22-424 | MERGED | muse_7 | Memora: three-section live proof run 46 |  |
| TASK-P22-429 | CLOSED | None | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 5 |  |
| TASK-P22-438 | IN_REVIEW | muse_18 | Memora: three-section live proof run 46 |  |
| TASK-P22-445 | CLAIMED | muse_6 | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed |  |
| TASK-P22-452 | CLAIMED | muse_17 | Memora: three-section live proof run 47 |  |
| TASK-P22-455 | AVAILABLE | None | Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 7 |  |
