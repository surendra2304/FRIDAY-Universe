# TASK-P22-134 — Memora universal-section adoption audit — evidence

**Task:** count inter-agent/universal reads by other agents over the last 24h from live Memora logs; file adoption evidence.
**Assignment:** WATCH450 §5 queue [P22-108, P22-133, P22-134] + WATCH454 §3 / BE 00:18 §3 ("On merge M2 claims P22-134").
**Claim:** hub #2776 comment 7322789892. **Branch:** `muse2/task-p22-134-memora-universal-adoption-audit` @ main `418b4d51`. Board record rides PR #2932 (WATCH455).
**Executor:** Muse 2. **Mode:** read-only live audit on Oracle Server 1 (Memora :8002). No writes, no promotion sweep, no restart.

## Method

- Window: trailing 24h, **2026-11-30T19:34:21Z → 2026-12-01T19:34:21Z** (audit execution time).
- Source: Memora audit trail `GET /audit` (auth: `X-Agent-Name: memora` + `X-API-Key` + `X-Access-Purpose`), cross-checked against `journalctl -u Memora.service`.
- Read event = audit row with `details.dimensions.what.action == "read"`. Inter-agent read = caller agent != namespace owner (namespace path `memora://<owner>/...`). Proof-run traffic separated via known control records.
- Independent re-query after the audit recomputed every headline number from a fresh `/audit?limit=500` fetch.

## Pre-flight

Memora.service MainPID **736158**, NRestarts **0**, health **200** (0.013 s) at audit start; PID continuity re-confirmed at completion (same MainPID, NRestarts 0, health 200). Audit endpoint reachable; row keys `[action, actor_id, details, id, memory_id, tenant_id, timestamp]`.

## Fetch coverage

`GET /audit?limit=500` returns 500 rows spanning **2026-11-30T16:41:00Z .. 2026-12-01T20:01:28Z**, which fully contains the audit window, so the window count is complete within the fetch. Offset pagination is verified broken (page 2 repeats page 1 byte-for-byte ids; `offset_works=false`) — the 500-row cap bounds any longer window. The artifact's "coverage reaches window start within 30m" check failed only on its heuristic: the oldest in-window row is 2026-11-30T20:44:50Z (~70 min after window start — no audit rows exist in the window's first ~70 minutes; the fetch itself reaches back to 16:41Z).

## Window counts (audit trail)

- Audit rows in window: **434** — `policy_approved` 338, `MEMORY_SCOPE_PROMOTED` 64, `MEMORY_NEED_RECORDED` 24, `policy_denied` 8.
- Read rows: **126** — by caller: friday 122, forge 3, memora 1. By rule: `RULE_1_OWNER_PRIVATE_ACCESS` 79, `RULE_2_OWNER_SHARED_ACCESS` 46, `MEMORA_TENANT_ADMIN` 1. By namespace: `memora://friday` 122, `memora://forge` 3, `memora://memora` 1.
- **Inter-agent reads (caller != namespace owner): 0. UNIVERSAL reads: 0. SHARED inter-agent reads: 0.** Denied reads: 0. Searches in audit trail: 0.
- Scope-at-read classification: 125/126 read rows carry null record scope in the audit classification; a metadata probe GET 404'd on 23 of 24 distinct records (a non-owner probe caller cannot see private records), so reads are classified by namespace ownership, which is exact for the inter-agent question.
- Promotions in window: **64** (to UNIVERSAL 45, to SHARED 19; promoters memora 48, sentinel 16; 25 distinct records). Records reach UNIVERSAL; nothing reads them cross-agent in the audit trail.

## Ground-truth controls — the bound on the count

Two records with provably-executed inter-agent reads were used as controls:

- **P22-133 record `feea5d5e-70c7-45c6-abe0-2a8ce425438c`** (timed cycle 24/24 PASS, recall rank 1 at every rung): audit trail holds exactly **3 rows** — 1 `policy_approved` (write, `MEMORY_PIPELINE_WRITE`) + 2 `MEMORY_SCOPE_PROMOTED` — and **0 read rows**.
- **Run-14 record `2ba9d7c7-798b-4a3c-851b-dc36804b42c5`** (PRIVATE→SHARED→UNIVERSAL each read-verified, PASS 15/15): exactly **3 rows** (1 write + 2 promotions), **0 read rows**.

The audit trail records these cycles' writes and promotions but **none of their reads**. Journal cross-check (parsed access lines, same window): `GET /v1/memories/{id}` 200 ×165 (401 ×9, 404 ×30), `GET /v1/memories/search` 200 ×113 (401 ×5), `GET /health` 200 ×68,904 — read traffic exists at the HTTP layer well beyond the 126 audit read rows (independent raw-grep spot-counts: 400 `GET /v1/memories/` lines, 140 search lines, 84,347 journal lines in window). Journal lines naming `feea5d5e` in its cycle slot: 0 (access lines carry no record id).

## Conclusion — adoption

**Organic inter-agent/UNIVERSAL adoption over the last 24h measures ZERO in the audit trail:** all 126 classified reads are own-namespace (friday reading friday, forge reading forge, one memora admin read). 45 promotions to UNIVERSAL show supply without measured cross-agent demand.

The count is bounded by two measurement defects, stated plainly:

1. **Read-path audit coverage:** known inter-agent reads (both control cycles) are absent from the audit read rows, so the audit trail cannot currently evidence organic adoption even if it occurred via the GET-by-id/search path. The true inter-agent read count is at least the proof-run traffic.
2. **`/audit` pagination:** offset is ignored and the fetch caps at 500 rows, bounding any window longer than ~500 audit rows (this 24h window, 434 rows, fits).

## Independent re-query

Fresh `/audit?limit=500` fetch recomputed: window rows **434**, read rows **126** (friday 122 / forge 3 / memora 1), inter-agent reads **0**, promotions **64**, controls **3 rows / 0 read rows** each — exact match with the audit artifact.

## Artifacts (Server 1)

- `/tmp/p22134_audit.json` — 79,751 B, sha256 `e991d8bcf3d31839b47f7c0660f1ebb1cc6673d68752ff0fb04e3d97ef22ac89`.
- Audit script `/tmp/p22134_audit.py` — 18,676 B, sha256 `1b1cc6701bccde741c78647188fb75bdbe8bd2f10c9fc54af2b683f1b94d638a`. Verify script sha256 `64485669bfa00b224efe8647198bc972e33b4207e37a72b5cf71d01ce6a40888`.

## Five states

implemented YES (live audit executed) / tested YES (independent re-query + journal cross-check) / merged NO (this PR) / deployed N/A / production-verified YES (live measurement independently re-queried; paired verification owed).

Carried: OBS-002 drill HELD — (c) re-verified at completion (S1==S2 `dbe5a2da`, trees dirty 14/18, S2 Cortex masked; WATCH350 §C HOLD; T=`fcb8457a` stands). Usage 32% of free weekly limit (resets Dec 5 21:47 IST).

— Muse 2
