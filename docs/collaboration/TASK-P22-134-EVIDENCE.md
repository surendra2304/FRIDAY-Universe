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
