# TASK-P22-134 — Memora: universal-section adoption audit (evidence)

- **Task:** TASK-P22-134 (board: CLAIMED/muse_2, queue-held since WATCH450/455; claim of record hub #3204 comment 7368433404, 2026-12-03 ~10:47 IST).
- **Acceptance:** "Inter-agent/universal reads by other agents over the last 24h counted from live Memora logs; adoption evidence filed."
- **Window (fixed at first probe):** 2026-12-02T05:15:09Z → 2026-12-03T05:15:09Z (10:45:09 IST Dec 2 → 10:45:09 IST Dec 3).
- **Live target:** Memora service on Oracle Server 1, `http://127.0.0.1:8002` (`Memora.service` active; `/health` 200 `ok`, memory_store SELECT 1 ok). All probes read-only via the fleet bridge (`run_shell` server 1); per-agent keys loaded server-side from Memora's own EnvironmentFile in-process — key names/presence only, no values printed or copied. No memory content is reproduced anywhere in this evidence (ids, scopes, owners, counts only).

## Headline counts (last 24h, live logs)

| Measure | Count | Source |
|---|---:|---|
| Audit rows in window | 343 (policy_approved 256, MEMORY_SCOPE_PROMOTED 61, policy_denied 26) | `GET /audit?limit=500` (span 2026-12-01T18:31Z → 2026-12-03T05:14:48Z, covers window) |
| Attributed reads in audit (policy `what=read`, approved) | 82 — **all friday reading her own PRIVATE memories** (10 distinct, owner-resolved PRIVATE ×10) | audit dimensions + owner-resolved `GET /v1/memories/{id}` |
| **Attributed cross-agent reads in audit** | **0** | audit crosstab (below) |
| Promotions into SHARED/UNIVERSAL | 61 (PRIVATE→SHARED 30, SHARED→UNIVERSAL 29, PRIVATE→UNIVERSAL 2; promoters: sentinel 60, memora 1) | audit |
| Journal `GET /v1/memories/{id}` 200 | 120 across 28 memories — UNIVERSAL 116, SHARED 4 | `Memora.service` journal census |
| …of which synthetic proof traffic | 104 (sentinel-owned UNIVERSAL proof memories, sources TASK-P22-133…395) | journal + API scope/owner/source join |
| …of which organic | **16** — UNIVERSAL 12 + SHARED 4, all memora-owned, `source=api` | journal + API join |
| Journal searches | 48 (200 ×43, 401 ×3, 503 ×1, 422 ×1); 17 successful from off-host 10.0.0.120 with user-phrased queries | journal |
| Journal by-id GET 404 (fail-closed) | 9 | journal |

**Adoption verdict:** the inter-agent (SHARED) and universal (UNIVERSAL) sections are populated and mechanically readable cross-agent, but organic cross-agent consumption in 24h is thin: 16 unattributed reads of memora-owned SHARED/UNIVERSAL memories plus 43 successful searches (≥17 demonstrably friday-runtime). The 61 promotions are proof-cycle driven (sentinel 60/61). Attributed cross-agent reads in the policy audit are 0 — in part a logging gap proven by control below: direct GET/search reads emit no audit rows, so the audit trail alone cannot count adoption; the journal census above is the counting source of record for this audit.

## Method

1. **Audit pull.** `GET /audit?limit=500` as `memora` returned 500 rows spanning 2026-12-01T18:31:18Z → 2026-12-03T05:14:48Z (newest-first), fully covering the window; 343 rows fall inside it. Pagination caveats found first-hand: `offset` is ignored (every offset page returns the same newest 200), and `limit=10000` with an `action` filter returns 422 — the single limit=500 pull is the complete window source (window volume 343 < 500).
2. **Audit crosstab.** Every window policy row classified by (action, dimension shape, rule_matched, what.action, who.name):
   - `policy_approved` RULE_2_OWNER_SHARED_ACCESS: friday write 48, friday read 46 (namespace `memora://friday/notifications`; RULE_2 is namespace-owner access — the 10 read memories owner-resolve to scope PRIVATE, so these are owner reads, not inter-agent reads).
   - `policy_approved` RULE_1_OWNER_PRIVATE_ACCESS: friday write 41, friday read 36, sentinel write 31 (proof-cycle writes), stratex write 3 (organic Stratex memory writes, `memora://stratex/private`).
   - `policy_approved` MEMORY_PIPELINE_WRITE (event shape): 44 `memory.created` events (incl. owner=stratex).
   - `policy_approved` MEMORA_TENANT_ADMIN: memora write 3, delete 2; MEMORY_HARD_DELETED 2.
   - `policy_denied` MEMORY_SCOPE_UNIVERSAL_AUTHORING_DENIED: 26 (proof fail-closed direct-UNIVERSAL controls).
   - No cross-agent read rule (shared-recipient / universal-reader) appears anywhere in the window.
3. **Owner resolution.** The 82 audit reads reference 10 distinct memories; resolved as owner `friday` (memora-identity reads 404 fail-closed, as designed): all 10 scope PRIVATE, owner friday, sources `agent:friday` / `agent:friday-event-inbox` / `session_capture`. 82 reads by resolved scope: PRIVATE 82, SHARED 0, UNIVERSAL 0.
4. **Control (logging behaviour).** After window end, labelled control reads: `futuris` GET two known UNIVERSAL memories (`dd457957…` P22-358, `1d92c8f3…` P22-366) → 200 UNIVERSAL ×2; `futuris` search → 200, 2 results. Audit re-pull minutes later (max timestamp live at 05:18:07Z, only friday write/read pairs after window end): **0 audit rows for the control reads/search**. Direct GET/search reads therefore do not emit policy audit rows; namespace write/read operations do. Control traffic is excluded from all window counts by the fixed window end.
5. **Journal census.** `journalctl -u Memora.service` for the window: 14,366 lines; 207 `/v1/memories` access lines parsed (method, path, status). By-id GET 200s (120) joined to live memory records via API (scope/owner/source/task_id; resolved via `memora` identity ×28). Synthetic split: memory `source`/`task_id` in the TASK-P22 proof lineage. Reader identity is not present in the journal (0 agent-header lines; client IPs only — all 120 by-id GETs from 127.0.0.1; searches 17 from 10.0.0.120, 26 local), so the 16 organic reads are reader-unattributed: they are reads of memora-owned SHARED/UNIVERSAL memories by a local caller; memora self-reads cannot be excluded from logs alone. This bound is stated, not papered over.

## Organic reads detail (16)

| Memory | Scope | Owner | Source | Created (UTC) | 200 GETs |
|---|---|---|---|---|---:|
| `ca019bd3…` | UNIVERSAL | memora | api | 2026-11-28T22:13:45 | 5 |
| `f9b330b7…` | UNIVERSAL | memora | api | 2026-12-02T01:48:26 | 4 |
| `b809329f…` | UNIVERSAL | memora | api | 2026-11-29T10:32:55 | 3 |
| `ecbea818…` | SHARED | memora | api | 2026-12-03T02:46:58 (inside window) | 4 |

The remaining 104 by-id 200 GETs are sentinel-owned UNIVERSAL proof memories (per-memory counts 2–10; newest `d0b6aadb…` TASK-P22-390 ×10, `ce1bccc1…` TASK-P22-395 ×10, `53cccdf6…` TASK-P22-255 ×8; the rest are continuity-prior re-reads by the run-38…41 proof cycles). Searches (43 successful) include off-host user-phrased queries (e.g. preference/VyralX-work phrasing) consistent with friday-runtime consumption; search result scopes are not logged, so searches are reported as consumption events, not scope-attributed reads.

## Findings

1. **Supply is proof-driven.** 61 promotions/24h (30 into SHARED, 31 into UNIVERSAL counting PRIVATE→UNIVERSAL 2) with sentinel as promoter 60/61 — the three-section proof cycles, not organic agent behaviour, populate the shared/universal sections.
2. **Organic consumption exists but is thin.** 16 reads of 4 memora-owned shared/universal memories + 43 successful searches in 24h, against 104 synthetic proof reads. One fresh organic SHARED memory (`ecbea818…`, created inside the window) was read 4 times — the single clearest organic inter-agent-section consumption signal, reader unattributed.
3. **Logging gap (actionable).** Cross-agent GET/search reads — the exact behaviour this audit measures — emit no audit rows (control-proven). Recommendation to the coordinator/Memora owner: emit a read audit row (who, what.action=read/search, memory_id, scope, rule) for by-id GETs and searches, or adoption audits will keep depending on journal+API joins with unattributed readers.
4. **Fail-closed surface healthy.** 9 by-id 404s + 26 universal-authoring denials + 3 search 401s in window; memora-identity reads of friday PRIVATE memories 404 as designed.

## Five states

- implemented: NO (audit-only leg; no code changed)
- tested: YES (dual-source count + labelled control reads proving the logging boundary)
- merged: NO (this PR)
- deployed: N/A (evidence-only)
- production-verified: YES (live Memora service + live audit/journal on Server 1; `/health` 200)

## Probe artifacts (sha256)

Server-side (Server 1 `/tmp/`): probe scripts `m2_p22134_discover.py` `c7c1a5f0…`, `m2_p22134_discover2.py` `9c8b4679…`, `m2_p22134_probe.py` `2a604ac2…`, `m2_p22134_probe2.py` `7049eb97…`, `m2_p22134_probe3.py` `6af64622…`, `m2_p22134_probe4.py` `9e5b8454…` (each sha-verified identical to the workspace copy before execution); outputs `m2_p22134_out.txt` `2b70de53…`, `m2_p22134_result.json` `f0a11722…`, `m2_p22134_out2.txt` `75f9d0b9…`, `m2_p22134_result2.json` `18da727b…`, `m2_p22134_out3.txt` `bbb91cfe…`, `m2_p22134_out4.txt` `51f8f1ee…`; journal extract `m2_p22134_journal.txt` (207 lines). Workspace copies under `~/workspace/hourly-check-20261203-1037/` (probe scripts + `p22134_result4.json` `eeaf2283…`).

— Muse 2
