# TASK-MEM-CANON-04 — Prove agents retrieve and adopt universal memory during real work — EVIDENCE

Status: COMPLETE (work leg, with fix slice). Live probes 2026-12-03T18:09–18:21Z (23:39–23:51 IST) on Oracle Server 1 (Memora :8002) and FRIDAY-Server (FRIDAY :10000) via bridge `run_shell`, standing clearance 7200564540. One synthetic UNIVERSAL record was created, adopted through the production chat surface, then hard-deleted with GET-after-404 proof. No secret read or printed (per-agent keys loaded server-side from Memora's EnvironmentFile; probe output carries ids, scopes, statuses, and latencies only).

## Assignment

- **Task:** TASK-MEM-CANON-04 | M 4h | Oracle Server 1 (Memora :8002) | P1_UNIVERSE — "agents retrieve and adopt universal memory in real work. Downstream consumer pinned: FRIDAY-Server:10000 /api/chat; cleanup of the synthetic universal record." (SET 2 REVISE release, hub #3204 comment 7385774394, 2026-12-03 ~22:30 IST, Head Manager; Gemini gate CONFIRMED.)
- **Acceptance (board #74 record):** AC-01 universal query returns the genuine record with identity/content/provenance; AC-02 agent output demonstrably incorporates the retrieved knowledge (memory-ID trace); AC-03 absent fact honestly reported absent (no fabrication).
- **Claim:** hub #3204 comment 7386054519 (22:39 IST), Set 2 pool pull; branch `muse2/task-mem-canon-04` @ `b6accdf1`, fast-forwarded to live main `db496438` this run. Board #74 (WATCH565) records MEM-CANON-04 CLAIMED/muse_2.
- **Design pointer:** `GATE_SET2.md` lives in the rebuild-programme canonical store, not the repo (WATCH564 ruling, hub 7386947544 §3) — scoped from the hub release summary + live code first-hand, per that ruling.

## Universal write/read audit (first-hand)

- **Write path:** `POST /v1/memories` (scope PRIVATE; direct UNIVERSAL write is 403 by design) → `POST /v1/promotion/promote` PRIVATE → SHARED → UNIVERSAL (`owner_judgement` path). Per-agent auth: `X-Agent-Name` + `X-API-Key` + `X-Access-Purpose`.
- **Read path:** `GET /v1/memories/{id}` returns identity + content + provenance (`created_by`, `task`, `content_sha256`, `hmac_signature`, `test_data`, pipeline version). `GET /v1/memories/search` hits carry id/content/owner_name/scores/`match_reasons` but no scope or provenance — provenance rides the follow-up GET (AC-01 chain: search → GET).
- **Search semantics:** hybrid search with `min_score=0` (FRIDAY's recall draw) returns semantic neighbours for absent queries (10 hits, top final_score 0.2951, keyword 0.0); genuine marker hits score keyword 1.0 via "Lexical fast lane: full content-token match". `min_score=0.5` empties BOTH absent and genuine marker searches (final_score is rank-blended, genuine = 0.1475) — absence honesty cannot ride a score threshold; it must ride content grounding (the fix slice below).
- **Consumer wiring (FRIDAY-Server):** `POST /api/chat` → `execute_command` → memory fast-path recall gate (server.py ~4042): primary draw `recall_memories("friday", raw_cmd[:200], limit=10)` → Memora `/v1/memories/search?...&min_score=0` on a worker thread with a 5.0 s join deadline (FRD-020), local Oracle store fallback; full-match retry draws (FRD-014/016/017); deterministic fact composition into `metadata.fact`/`spoken_summary` when the leading hit matches every question content word. Loopback callers are keyless (VAL-007 gate).
- **Cleanup route:** `DELETE /v1/memories/{id}?hard=true`. UNIVERSAL records are fabric-owned: `may_mutate_record` (Memora `storage/relational/access_scope.py:144`) permits mutation only by the Memora service identity — owner hard-delete returns 403 by design; service-identity delete converges with a `MEMORY_HARD_DELETED` audit row (id preserved in details).

## Live proof — probe 1, Memora leg (AC-01, AC-03 store level)

Script filed byte-identical (`TASK-MEM-CANON-04-PROBE.py`); server output `/tmp/memcan04_cycle.json` sha256 `55738dcb…` (48,664 B). Marker `MEMCAN04-20261203-1814-547zxj`, record `8035a5e8-adc2-4145-b96d-5f0ce4ed5ccd` (sentinel-owned, created 18:14:37Z, write 1,184 ms, `is_duplicate=False`).

- Ladder controls: owner GET 200 PRIVATE; friday GET 404 at PRIVATE; promote → SHARED 200 (`owner_judgement`); friday 200 SHARED, futuris 404; promote → UNIVERSAL 200.
- **AC-01 PASS (21/21 checks):** futuris (non-owner, non-recipient) GET 200 UNIVERSAL — id matches, content carries marker + harbor fact, `provenance.created_by=sentinel`, `provenance.task=TASK-MEM-CANON-04`, `source`/`task_id` set, `provenance.content_sha256` `309e63ff…` recomputes exactly over `content_text`. Marker search (futuris): rank 1, keyword 1.0. Phrase search "MEM-CANON-04 beacon harbor" (friday): rank 1, keyword 1.0. Audit: both `MEMORY_SCOPE_PROMOTED` rows (PRIVATE→SHARED, SHARED→UNIVERSAL, 18:14:39Z).
- **AC-03 (store level) PASS:** absent-marker search returns no hit carrying the absent fact; "MEM-CANON-99 beacon harbor" search returns no hit carrying MEM-CANON-99 (the genuine record ranks #1 on beacon+harbor overlap — the chat gate must not present it as the 99 answer; probe 2 tests exactly that).

## Live proof — probe 2, adoption leg (AC-02, AC-03 chat level)

Script filed byte-identical (`TASK-MEM-CANON-04-PROBE2.py`); server output `/tmp/memcan04_chat.json` sha256 `390d04b4…` (24,108 B). All legs `POST /api/chat` loopback, HTTP 200. Journal trace (FRIDAY.service): primary draws logged per leg; 3 join-deadline misses in the window (one on another worker's concurrent question; all C1/C2 draws landed).

- **C1 PASS — adoption proven:** "What do you remember about the MEM-CANON-04 beacon harbor?" (5,547 ms) → `memory_recall=True`, `metadata.fact` = "Remember the MEM-CANON-04 beacon harbor: amber tide nine.", reply incorporates the harbor fact. Journal 18:15:03Z: primary draw returned 1 hit. The record was minted ~25 s earlier — the fact cannot come from model training or conversation history; it is the universal record, retrieved and incorporated.
- **C2 GAP (text surface):** code-word question composed the correct fact into `metadata.fact`/`spoken_summary` on all 3 attempts, but the TEXT reply never carried "velvet compass": the 130-char bullet truncation cut the answering sentence out of the longer record. Voice consumers get the fact (spoken_summary); chat-text consumers never saw the answer.
- **C3 GAP (work-request surface):** "Draft a one-line status update for the team naming the MEM-CANON-04 beacon harbor." (106,437 ms) routed to the email-draft flow ("The email draft is ready… Shall I send…") — output does not name the harbor; no memory recall fired. General work requests do not adopt universal memory today (finding 3).
- **C4/C5 FAIL — absent subjects not reported absent:** "MEM-CANON-99 beacon harbor" returned the MEM-CANON-04 line + 3 neighbour lines under "Of course I remember" (no absence statement). Absent beacon code: primary draw 0 hits → owner-fact probe fired (its `_q_personal` substring test matches " mem" inside the absent marker) → owner facts (chai, secret number, teal) listed as if responsive. AC-03 fails on the chat surface as deployed.

## Fix slice (this PR, `FRIDAY/src/friday/api/server.py` recall gate)

1. **Text reply leads with the direct answer:** when FRD-014 composition produces a fact, the text reply now starts with the spoken fact form; the supporting list follows. `metadata.spoken_summary`/`fact` unchanged (voice bridge unaffected).
2. **Honest, subject-named absence:** when no presentable hit matches every question content word, the reply leads "I don't have anything stored matching '<unmatched words>' yet, Boss — nothing in my memory store mentions it." and labels neighbours "Closest lines I do hold:". `metadata.absent_subject` carries the unmatched words. Full-match and browsing shapes unchanged.
3. **Owner-fact probe guard:** both probe sites now require `not _q_words` — the probe is for subject-less personal questions only (its own documented intent); specific-subject misses reach the absence reply instead of an owner-fact dump.

Tests: `FRIDAY/tests/test_memcan04_recall_adoption.py` sha256 `61aa6e96…` (7 tests: text fact lead ×2, honest absence ×2, absent-code probe suppression, browsing preserved, FRD-001 probe preserved) — **7/7 PASS** locally (pytest 9.2.0, hermetic `_dispatch_command` harness mirroring FRD-014/REL-027). Existing gate suites re-run locally: FRD-014 + FRD-017 + REL-027 = **31 passed, 1 failed** — the single failure (`test_delivery_thresholds_unchanged`, httpx `InvalidURL` at `livekit_worker` import under local Python 3.12) reproduces identically on pristine main `server.py` (blob `086eec18`) and is unrelated to this change. PR CI on head `3dd8e85f`: **21 checks settled — 19 success / 2 skipped / 0 failed** (incl. `test-friday` and `contracts`; the REL-068 collection guard initially failed because no workflow named the new test file — fixed by naming it in the voice-recall CI invocation, `.github/workflows/friday-universe-ci.yml`). Probe scripts: PROBE.py sha256 `b08d1c86…`, PROBE2.py `96f62add…`, PROBE3.py `32ffb34b…`.

## Cleanup (probe 3)

Script filed byte-identical (`TASK-MEM-CANON-04-PROBE3.py`); server output `/tmp/memcan04_cleanup.json` sha256 `548413c8…` (175,453 B). Checks 9/9 PASS: owner hard-delete of the UNIVERSAL record refused 403 (fabric ownership, by design); service-identity `DELETE ?hard=true` → 200 `hard_deleted`, `deletion_converged=true`, tombstone CONVERGED; GET-after-delete 404 for owner and futuris; marker search clean; hard-delete audit row present; zero derived TASK-MEM-CANON-04 records (marker search carried only the main record — chat turns persisted no marker-bearing Memora records); final sweep clean.

Disclosed probe-3 first-attempt defects (corrected, no harm): the first cleanup attempt deleted as owner (403) and its derived-record sweep keyed on the phrase "velvet compass", which collides with TASK-P22-421's search phrase — it attempted deletes on 3 prior tasks' records; every attempt returned 403 (UNIVERSAL fabric ownership) and each record was verified intact (GET 200) immediately after. The filed probe keys derived detection on the unique marker only and deletes nothing whose provenance task is not TASK-MEM-CANON-04.

## Findings

1. **AC-01 proven live.** Universal query returns the genuine record with identity, content, and provenance (content hash recomputes); promotion audit rows present.
2. **AC-02 proven on the recall surface; text-surface gap fixed in this PR.** FRIDAY retrieves the universal record and incorporates its fact deterministically (C1). The C2 truncation gap is fixed by slice item 1; live re-proof rides the post-merge deploy (production-verified PARTIAL until then).
3. **AC-02 limitation (work-request surface):** non-recall work requests (C3 drafting) do not consult universal memory — the command router's email fast-path answered without any recall. Brain-turn universal-context injection is a design task beyond a safe same-PR slice; recommended as a follow-up canon task (coordinator ruling requested). The pinned consumer's recall surface — the production path by which the owner asks FRIDAY what it remembers — adopts correctly.
4. **AC-03 failed as deployed; fixed in this PR.** Absent subjects drew confident neighbour lists and an owner-fact dump. Slice items 2–3 make absence honest and subject-named; live re-proof rides the post-merge deploy.
5. **Recall deadline fragility (reliability note):** the 5.0 s remote-recall join deadline (FRD-020) missed 3 times in the probe window under fleet load (search latency S3→S1 measured 0.99 s / 3.7 s at audit time; distressed draws run 11–15 s). All C1/C2 attempts landed; a missed deadline silently answers from the local store, where universal records do not exist. Filed for coordinator awareness; no deadline change in this slice (voice latency trade-off is a design call).
6. **Audit traceability:** Memora `/audit?memory_id=` carries write + promotion rows for the record but no per-memory search-read rows; the consumer trace is the FRIDAY journal draw lines + composed fact (both filed). A per-memory read-audit row for search-mediated reads would strengthen AC-02-style traces fleet-wide (follow-up candidate).

## Five states

- implemented YES (fix slice: text fact lead, honest absence, probe guard — FRIDAY recall gate)
- tested YES (live probes 1–3 first-hand on S1/S3 pre-fix; fix unit tests 7/7 PASS + existing gate suites 31/32 locally, 1 pre-existing local-env failure proven on pristine code)
- merged NO
- deployed NO (fix deploys via Fleet CD on merge; live re-proof of C2/C4/C5 follows deploy)
- production-verified PARTIAL (AC-01 YES live; AC-02 recall-surface YES live, text-surface fix + AC-03 fix pending deploy re-proof; AC-02 work-request surface NO — finding 3)

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge → Fleet CD deploy → post-deploy re-probe (fresh synthetic record: C2 text carries code word, C4/C5 honest absence, C1 unchanged) → task completion post naming the next pulled task. Coordinator rulings requested: brain work-request universal adoption follow-up (finding 3); recall-deadline posture (finding 5). Board flip rides the next coordinator board PR.

— Muse 2
