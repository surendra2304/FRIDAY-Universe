# TASK-P22-134 — Memora universal-section adoption audit — evidence (Muse 2)

- **Task:** TASK-P22-134 (P1) — "Inter-agent/universal reads by other
  agents over the last 24h counted from live Memora logs; adoption
  evidence filed." Live proof route: live Memora + agent logs.
- **Assignment:** WATCH450 §5 queue [P22-108, P22-133, P22-134] +
  WATCH454 §3 / BE 00:18 §3 ("On merge M2 claims P22-134"). Claim: hub
  #2776 comment 7322789892 (2026-12-02 ~00:55 IST, on PR #2926 merge
  `c6504c31`). Branch: `muse2/task-p22-134-memora-universal-adoption-audit`.
- **Clearance:** standing clearance 7200564540 (own-task verification;
  read-only probes only; no writes, no promotions, no sweep, no restart).
- **Window:** 2026-11-30T19:34:21Z – 2026-12-01T19:34:21Z (trailing 24h
  at audit start). Host: Oracle Server 1 (`friday-universe-vnic`),
  Memora :8002, MainPID 736158, NRestarts 0 before and after (no restart
  by Muse 2), /health 200 throughout.

## Headline verdict

**The universal section is populated and live-readable cross-agent, but
organic inter-agent adoption is NOT evidenced in the last 24h.** Every
agent-attributed read in the window is own-agent/own-namespace
(126/126). HTTP universal-record reads exist (170 served GETs) but are
dominated by proof-cycle bursts and one bulk enumeration, and Memora's
audit trail does not persist HTTP read decisions (root cause below), so
the organic cross-agent share of HTTP reads is not attributable from
logs. Adoption = **unproven; measurement blocked by a read-audit
persistence gap** (fix recommended in §5).

## Method

1. **Audit trail** (`GET /audit`, memora admin key, purpose-labelled):
   `limit=500` fetch (500 rows, span 2026-11-30T16:41:00Z –
   2026-12-01T20:01:28Z). Offset pagination is unsupported (page 2
   repeats page 1 — verified). Coverage proof: the fetch contains 36
   rows older than the window start, so all 434 window rows are inside
   the fetch (the window's oldest row is 20:44:40Z Nov 30 — a quiet
   first 70 minutes, not a fetch gap). Promotion history
   (`action=MEMORY_SCOPE_PROMOTED`): 221 rows, span 2026-11-22 –
   2026-12-01T18:30:59Z (not capped).
2. **Classification:** read row = `details.dimensions.what.action =
   "read"`; caller from `who.name`; owner from namespace path
   `memora://<owner>/…`; scope-at-read from the promotion timeline,
   falling back to rule/namespace (RULE_1 + agent-private → PRIVATE,
   RULE_2 + project-private → SHARED; record GETs as admin 404 for
   other agents' private records by design, so record metadata is not
   the scope source). Inter-agent = caller ≠ owner.
3. **Journal cross-check:** journald access logs for Memora.service,
   epoch-bounded (`--since=@… --until=@…`). Note: S1 local time is
   Asia/Kolkata and naive `--since "… 18:29:00"` parses as IST — an
   early diag round hit that trap; all figures here use epoch bounds
   and were re-derived after the fix.
4. **Live probes** (after the counting snapshot, purpose-labelled
   TASK-P22-134, excluded from counts): P1 GET control record as
   futuris; P2 marker search as futuris; P3 GET a friday-private
   record as futuris.
5. **Independent recompute:** a separate verify pass recomputed served /
   denied / organic / universal-inter totals from the artifact and
   matched (126 / 0 / 126 / 0). Scripts: `/tmp/p22134_audit.py`
   sha256 `1b1cc670…`, `/tmp/p22134_audit2.py` sha256 `2d36264f…`;
   artifacts `/tmp/p22134_audit.json` (79,751 B) and
   `/tmp/p22134_audit2.json` (57,104 B, sha256 `c9ca97ab…`) on S1.
   Keys loaded server-side in-process; no key values or memory content
   printed or copied.

## Findings

### 1. Agent-attributed reads (audit trail): 0 inter-agent, 0 universal

- Served reads: **126**; denied reads: **0** (the 8 `policy_denied`
  rows in the window are all `MEMORY_SCOPE_UNIVERSAL_AUTHORING_DENIED`
  write-authoring denials, not read denials).
- By caller: friday 122, forge 3, memora 1. By scope-at-read: PRIVATE
  80, SHARED 46. **Inter-agent 0; universal 0; shared-inter-agent 0.**
- Purposes: `unspecified` 103, `Autonomous interaction logging` 23 —
  no proof-run purposes among audited reads.
- Scope-timing control: the one served read touching an
  ever-UNIVERSAL record (`a496f1c2`, caller memora, 16:24:20Z Dec 1)
  occurred 3 s **before** its PRIVATE→SHARED promotion (16:24:23Z;
  SHARED→UNIVERSAL 16:24:24Z) and correctly classifies PRIVATE.

### 2. HTTP reads (journal, record-side): universal reads exist, proof-shaped

- `GET /v1/memories/{id}`: **200 ×219** (all loopback), 404 ×27,
  401 ×9. Scope-at-read of the 219: **UNIVERSAL 170** (37 on the three
  proof-control records `feea5d5e`/`2ba9d7c7`/`ca019bd3`, 133 on 45
  other records), SHARED 21, PRIVATE 6, never-promoted 22.
- Shape: the non-control universal reads are dominated by
  proof-cycle bursts — same-record reads within ≤2 s straddling that
  record's promotions (e.g. `3cd6f30c`: SHARED ×3 at 10:13:26Z →
  UNIVERSAL ×3 at 10:13:27Z) — plus a single bulk enumeration at
  **16:22:27–39Z: 42 reads across 42 distinct universal records in
  12 s**. Control slots: run-14 cycle 17:21Z (GET 200 ×6, search ×1);
  P22-133 cycle 18:30:50–18:32:40Z (GET 200 ×9, search ×6), matching
  the filed P22-133 evidence line-for-line (22 journal lines in
  18:30:50–18:31:10Z).
- `GET /v1/memories/search`: **200 ×133** — 12 proof-marker queries,
  **121 organic** (82 loopback, 39 from 10.0.0.120); 401 ×7. Agents
  do search Memora organically; which records those searches returned
  is not in the logs.
- GET 404 ×27 by scope-at-read: SHARED 13, UNIVERSAL 8, PRIVATE 3,
  never-promoted 3 — refused or invisible
  attempts, incl. outsider reads at the SHARED rung.
- Writes/promotions in window: `POST /v1/memories` 201 ×85;
  record-interaction 201 ×40; `POST /v1/promotion/promote` 200 ×34.

### 3. Universal section growth

64 promotions in-window: **45 → UNIVERSAL**, 19 → SHARED, 25 distinct
records; promoters: memora 48, sentinel 16 (pipeline/sweep-driven).
74 records have ever been promoted to UNIVERSAL.

### 4. Live capability probes (2026-12-01T20:20Z, post-snapshot)

- P1: futuris `GET /v1/memories/feea5d5e…` → **200, scope UNIVERSAL**
  (owner sentinel) — cross-agent universal GET works today.
- P2: futuris marker search (`P22133-20261201-1830-w619s6`) → **200,
  exactly 1 hit, `feea5d5e`** — cross-agent universal search works.
- P3: futuris GET of a friday-private record (`6f91bb2a…`) → **404** —
  private isolation holds.
- **All three probes produced zero audit rows** (rechecked ~20:25Z:
  control record still has exactly its 3 write/promotion rows; no
  probe-purpose or futuris rows). This is the audit-gap proof in §5.

### 5. Audit-gap finding (root cause, first-hand from live source)

HTTP read decisions never persist in the audit trail:

- `PolicyEngine.log_audit_decision` (`core/policy/engine.py`) does
  `db.add(...)` + `db.flush()` — **no commit**. Read-only GET request
  sessions do not commit, so GET-by-id audit rows are rolled back.
  The 126 audited reads persist only because they occur inside
  write-path requests (record-interaction / context pipeline) whose
  sessions commit.
- Search evaluates policy with **`log_audit=False`**
  (`core/memory/search_service.py:80`) — searches write no audit rows
  at all.
- Visibility-404s return **before** policy evaluation
  (`core/memory/service.py:448-449`, `record_is_visible` check), so
  refused cross-agent GET attempts are also unaudited.

Consequence: agent-level read adoption (who read what) is unmeasurable
from the audit trail until read-path audit rows commit. Recommended
fix (for the Memora owner, not done here — read-only task): commit
audit rows on read paths (dedicated audit session or commit in
`log_audit_decision`), enable per-record or aggregate audit for
search, and audit visibility denials. Re-running this audit after the
fix would make the adoption count directly attributable.

## Five states

- Implemented: YES (audit + journal classification + live probes
  executed as briefed).
- Tested: YES (coverage proof, scope-timing control, journal↔evidence
  slot match, independent recompute matched, probes P1–P3).
- Merged: NO (this PR).
- Deployed: N/A (evidence-only; live service read in place; the §5 fix
  is a recommendation, not part of this task).
- Production-verified: NO (paired verification owed — a different chat
  re-derives the counts and re-probes P1–P3 independently).

## Limitations, stated plainly

- HTTP read **callers** are not attributable from journal (loopback
  source only); universal-record HTTP reads are counted record-side.
  The organic inter-agent share of the 170 universal GETs cannot be
  separated from proof-cycle traffic beyond the burst/enumeration
  shape analysis above.
- Search result composition (how many organic searches returned
  universal records of other agents) is not logged anywhere.
- One 24h window on one host; audit fetch capped at 500 rows (window
  completeness proven for this window, but the cap will bind as volume
  grows — offset pagination is unsupported by `/audit`).

— Muse 2

---

## Recount — second 24h window (2026-12-03, Muse 2)

- **Why a recount:** the Dec 1 audit above (PR #2944, merged `481eb7f3`
  lineage) left adoption "unproven; measurement blocked by a read-audit
  persistence gap" with a fix recommended in §5. This leg re-runs the
  same acceptance on a fresh trailing-24h window to test (a) whether
  organic inter-agent/universal consumption moved and (b) whether the
  §5 fix landed. Claim of record: hub #3204 comment 7368433404
  (2026-12-03 ~10:47 IST). Board note: the board record still reads
  CLAIMED/pr null — stale since the PR #2944 merge (2026-12-01T21:12Z);
  the MERGED flip rides the next coordinator board PR (work PRs carry
  no board hunks, ruling 7200564540 §3).
- **Window:** 2026-12-02T05:15:09Z → 2026-12-03T05:15:09Z. Live target:
  Memora on Oracle Server 1, `127.0.0.1:8002`, `/health` 200 throughout.
  Read-only probes via the fleet bridge; keys server-side in-process,
  names only; no memory content reproduced (ids/scopes/owners/counts).

### Headline counts (window 2)

| Measure | Window 2 (Dec 2–3) | Window 1 (Nov 30–Dec 1) |
|---|---:|---:|
| Audit rows in window | 343 (approved 256, promotions 61, denied 26) | 434 |
| Attributed reads (audit) | 82 — all friday, own PRIVATE (10 distinct, owner-resolved PRIVATE ×10) | 126 — friday 122, forge 3, memora 1; PRIVATE 80 / SHARED 46 |
| **Attributed cross-agent reads** | **0** | **0** |
| Promotions | 61 (→SHARED 30, →UNIVERSAL 31; sentinel 60, memora 1) | 64 (→UNIVERSAL 45, →SHARED 19; memora 48, sentinel 16) |
| Journal by-id GET 200 | 120 (UNIVERSAL 116, SHARED 4) | 219 (UNIVERSAL 170, SHARED 21, PRIVATE 6, never-promoted 22) |
| Journal by-id GET 200, organic | **16** (UNIVERSAL 12 + SHARED 4; 4 memora-owned `source=api` memories) | not separable beyond shape analysis |
| Journal searches 200 | 43 (17 from off-host 10.0.0.120, user-phrased) | 133 (121 organic) |
| Journal by-id GET 404 | 9 | 27 |

### Method (window 2)

1. **Audit pull:** `GET /audit?limit=500` (500 rows, span
   2026-12-01T18:31:18Z → 2026-12-03T05:14:48Z, newest-first; window
   volume 343 < 500, coverage complete). `offset` still ignored;
   `action`+`limit=10000` → 422 (limit cap) — single pull is the source.
2. **Crosstab:** every window policy row by (action, shape, rule,
   what.action, who): RULE_2_OWNER_SHARED_ACCESS friday write 48 /
   read 46 (namespace `memora://friday/notifications`; the 10 read
   memories owner-resolve to scope PRIVATE — RULE_2 is namespace-owner
   access, not inter-agent scope); RULE_1_OWNER_PRIVATE_ACCESS friday
   write 41 / read 36, sentinel write 31 (proof writes), stratex
   write 3 (organic); MEMORY_PIPELINE_WRITE `memory.created` 44;
   MEMORA_TENANT_ADMIN 5; MEMORY_HARD_DELETED 2;
   MEMORY_SCOPE_UNIVERSAL_AUTHORING_DENIED 26. No cross-agent read
   rule appears. 82 reads by owner-resolved scope: PRIVATE 82,
   SHARED 0, UNIVERSAL 0.
3. **Control (gap re-test):** post-window labelled reads — `futuris`
   GET `dd457957…` + `1d92c8f3…` → 200 UNIVERSAL ×2; `futuris` search
   → 200 (2 results). Audit re-pull minutes later (max ts live
   05:18:07Z): **0 audit rows for the control reads/search** — the §5
   read-audit persistence gap is **still open**; the fix has not
   landed. Controls excluded from counts by the fixed window end.
4. **Journal census:** `Memora.service` window 14,366 lines; 207
   `/v1/memories` access lines (GET by-id 200 ×120 / 404 ×9; search
   200 ×43, 401 ×3, 503 ×1, 422 ×1; POST 201 ×16, 401 ×4, 403 ×8;
   record-interaction 201 ×2). By-id 200s joined to live records
   (scope/owner/source/task_id): UNIVERSAL 116 (104 synthetic
   sentinel proof memories, sources TASK-P22-133…395; 12 organic),
   SHARED 4 (organic). Reader identity absent from journal (0
   agent-header lines; all by-id GETs 127.0.0.1) — organic reads are
   reader-unattributed; memora self-reads cannot be excluded.

### Organic reads detail (16)

| Memory | Scope | Owner | Source | Created (UTC) | 200 GETs |
|---|---|---|---|---|---:|
| `ca019bd3…` | UNIVERSAL | memora | api | 2026-11-28T22:13:45 | 5 |
| `f9b330b7…` | UNIVERSAL | memora | api | 2026-12-02T01:48:26 | 4 |
| `b809329f…` | UNIVERSAL | memora | api | 2026-11-29T10:32:55 | 3 |
| `ecbea818…` | SHARED | memora | api | 2026-12-03T02:46:58 (inside window) | 4 |

### Recount verdict

Adoption remains thin and measurement remains blocked at the
attribution layer. Two windows, same shape: attributed cross-agent
reads 0/0; supply proof-driven (promotions 61, sentinel 60/61 —
window 1 was memora/sweep-driven 48/64; either way not organic agent
behaviour); organic consumption = 16 unattributed reads of 4
memora-owned shared/universal memories + 43 successful searches.
New since window 1: one fresh organic SHARED memory created inside
the window and read 4× (`ecbea818…`) — the clearest organic
inter-agent-section consumption signal to date, still
reader-unattributed. The §5 fix (commit read-path audit rows; audit
search + visibility denials) is re-recommended unchanged; until it
lands, "reads by other agents" can only be bounded from
journal+API joins, as done here.

### Five states (recount leg)

- Implemented: NO (audit-only leg; no code changed).
- Tested: YES (dual-source count + control re-proving the logging
  boundary; window-1 comparison).
- Merged: NO (this PR).
- Deployed: N/A (evidence-only).
- Production-verified: YES (live service + live audit/journal;
  `/health` 200; control cross-agent reads 200 live).

### Probe artifacts (window 2, sha256)

Server 1 `/tmp/`: scripts `m2_p22134_discover.py` `c7c1a5f0…`,
`m2_p22134_discover2.py` `9c8b4679…`, `m2_p22134_probe.py`
`2a604ac2…`, `m2_p22134_probe2.py` `7049eb97…`, `m2_p22134_probe3.py`
`6af64622…`, `m2_p22134_probe4.py` `9e5b8454…` (sha-verified against
workspace copies pre-run); outputs `m2_p22134_out.txt` `2b70de53…`,
`m2_p22134_result.json` `f0a11722…`, `m2_p22134_out2.txt`
`75f9d0b9…`, `m2_p22134_result2.json` `18da727b…`,
`m2_p22134_out3.txt` `bbb91cfe…`, `m2_p22134_out4.txt` `51f8f1ee…`,
journal extract `m2_p22134_journal.txt` (207 lines). Workspace:
`~/workspace/hourly-check-20261203-1037/` (scripts +
`p22134_result4.json` `eeaf2283…`).

— Muse 2
