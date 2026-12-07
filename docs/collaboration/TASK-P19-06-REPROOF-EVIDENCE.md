# TASK-P19-06 — RE-PROOF — Integration: united end-to-end run 5 (FRIDAY → Inference → Memora/IntelX and back, timed)

Re-proof of TASK-P19-06 under TASK-STANDARD-v1. A non-author verifier (Muse TP1)
re-executes the original acceptance behaviour — one real request flowing
FRIDAY → Inference → Memora/IntelX and back, timed, with evidence at each hop —
against the live target, and files this recreation's five-piece evidence pack.

- Assignment: WATCH730 §3 (confirmed BE209 §3) — TP1 free post 7464881874.
- Claim: hub #4051 comment 7465702572 (2026-12-07 ~03:30 IST), HEAD TASK-P19-06,
  q2 TASK-P22-114, q3 TASK-P22-102.
- Branch: `musetp1/task-p19-06-reproof` from live main `6d147031`.
- Original: board MERGED / muse_tp8 / PR #3506 (merge `85d9d636`, M4 VERIFIED
  6175439273). Original evidence: `docs/collaboration/TASK-P19-06-EVIDENCE.md`
  (run 5, trace `p1906-20261203T1600Z`, 4/4 hops).
- Trace id (this re-proof): `p1906-reproof-20261206T2200Z`.
  Trace window 2026-12-06 21:58:00–21:59:05Z (2026-12-07 03:28:00–03:29:05 IST).
- Method: four real dispatches through FRIDAY's live unified dispatch bus
  (`POST /api/v1/dispatch/send` on FRIDAY `:10000`, FRIDAY-Server), one per hop,
  timed by wall clock — the same method and the same request as runs 2–5
  (`docs/collaboration/TASK-P17-03-EVIDENCE.md` run 4,
  `docs/collaboration/TASK-P19-06-EVIDENCE.md` run 5). Hop 2/4 payloads are built
  from the live hop 1/3 results, not hardcoded. No mock, no fixture, no bypass.
  No credential was read, printed, logged, or stored. Probe script:
  `docs/collaboration/TASK-P19-06-REPROOF-PROBE.py` (adapted from the on-main
  `TASK-P19-06-PROBE.py`, fresh trace id, dynamic hop payloads).
- The request (verbatim, same as runs 2–5 for comparability): research the
  PostgreSQL 18 release (version, release date, key performance numbers),
  remember the key numbers, and reason about whether upgrading Memora's Postgres
  is worth it for our fleet. One request, four hops: FRIDAY → IntelX (live
  research) → Memora (store the finding) → Memora (recall it back) →
  Inference (reason over the recalled facts) → back to FRIDAY.

## 0. Baseline — FRIDAY-Server, 03:27–03:28 IST

- FRIDAY.service active, PID 545499, NRestarts 0, started Dec 5 17:56:00 UTC.
  `/health` 200 healthy, status ok, version 2.0.0.
- All 9 circuits CLOSED, 0 consecutive failures, all `last_success: false`.
- Records report: `total: 0, completed: 0, failed: 0` — the in-process store was
  cleared by the Dec 5 restart (same baseline pattern as run 5, whose restart
  had cleared its store).

## 1. Re-proof run — end-to-end, four hops, 4/4 COMPLETED

| Hop | Agent / action | Bus task id | HTTP | Bus status | Bus latency | Wall |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IntelX / `research_live` | `disp_c561f8061d80` | 200 | **completed** | 61,144.85 ms | 61.19 s |
| 2 | Memora / `store` | `disp_714223b00dbc` | 200 | **completed** | 1,830.19 ms | 1.89 s |
| 3 | Memora / `query` | `disp_70ed1dc8227c` | 200 | **completed** | 1,189.45 ms | 1.25 s |
| 4 | Inference / `reason` | `disp_1fb68151dcc3` | 200 | **completed** | 431.96 ms | 0.47 s |

Trace wall 21:58:00–21:59:05Z ≈ 1 min 5 s including inter-hop gaps; sum of hop
walls ≈ 64.8 s.

### Hop 1 — IntelX `research_live`: COMPLETED

Topic (verbatim): `PostgreSQL 18 release version release date key performance improvements`. Timeout `timeout_sec=115`. Bus latency 61,144.85 ms; wall 61.19 s.

Real fresh research (`fresh_research: true`, `durable_run: true`, run
`lr_7fd81cb50ea342a6ac0ac64c`, source retrieved 2026-12-06T21:58:40.578318Z).
Three findings, all single-sourced from
`https://www.postgresql.org/about/news/postgresql-18-released-3142/`:

1. PostgreSQL 18 improves performance for workloads of all sizes through a new
   I/O subsystem that has demonstrated up to 3× performance improvements when
   reading from storage.
2. PostgreSQL 18 introduces the ability to keep planner statistics through a
   major version upgrade, which helps an upgraded cluster reach expected
   performance more quickly after the upgrade.
3. This release introduces "skip scan" lookups on multicolumn B-tree indexes
   that improve execution time for queries that omit an = condition on one or
   more prefix index columns.

The release-date finding is absent again (same downgrade as run 5 — no
release-date finding filed this run). Honesty flags, quoted as returned:
`answer_kind: source_attributed_model_draft`, `question_answered: False`,
`quotes_verified: True`, `semantic_entailment_verified: True`,
`synthesis_provider: inference`, `synthesis_status: succeeded`,
`confidence_level: Low` — "Source-attributed draft resting on a single domain
(postgresql.org); quotations verified verbatim, claims not independently
fact-checked." `source_diversity`: 5 documents retrieved, 2 distinct domains,
3 findings, all 3 single-source (`single_source_share: 1.0`,
`min_independent_sources_required: 2`); one source failure
(`https://pulse.support/kb/postgresql-18-release-notes`, http_403).
Same three facts as run 5.

### Hop 2 — Memora `store`: COMPLETED

Store payload: the hop-1 live result excerpt (trace, hop-1 status/task id/
latency, result excerpt), tagged `TASK-P19-06`, `p1906-reproof-20261206T2200Z`,
`reproof`, `memory_type: observation`, namespace `memora://friday/general`.
Bus receipt: `status: completed`, latency 1,830.19 ms. Stored memory
`76ade218-6a15-4a04-ac16-11aeb7ffbfe3`, namespace `memora://friday/general`,
`memory_type: episodic` (sent `observation`; Memora stored it as `episodic` —
as returned, same as run 5), `duplicate: False`.

### Hop 3 — Memora `query`: COMPLETED

Query (verbatim): `PostgreSQL 18 p1906-reproof-20261206T2200Z`, `limit: 3`.
Bus receipt: `status: completed`, latency 1,189.45 ms. `count: 3`;
**rank 1 is the just-stored memory** (`76ade218-…`, score 0.2475) — the
round-trip closes: store → recall returns the exact memory first (same score
as run 5's rank-1, 0.2475). The other two hits are earlier PostgreSQL 18
memories: rank 2 `cf6ca458-…` (TASK-P22-317 run 11, score 0.1138), rank 3
`ca0bcf26-…` (TASK-P22-145 run 10, score 0.1058).

### Hop 4 — Inference `reason`: COMPLETED

Prompt: the recalled facts (rank-1 memory id + score, hop-3 excerpt) + the hop
outcomes, asking for a 1–2 sentence, max-40-words verdict on whether upgrading
Memora's Postgres to version 18 is worth it. Bus receipt: `status: completed`,
latency 431.96 ms. Verdict verbatim (ends mid-phrase as returned):

> "Upgrading to PostgreSQL 18 is worth it: it delivers significant performance boosts, better concurrency handling, and critical security patches that will improve fleet"

Confidence 0.55, `model_used: openai/gpt-oss-20b`, `provider_used: groq`.
**Flag, stated plainly:** this verdict is the OPPOSITE of run 5's ("isn't yet
worth it"). Same prompt shape, opposite conclusion — the verdict is a model
judgement, non-deterministic across runs, recorded verbatim, not a fleet
decision. It does not affect the acceptance, which is about the request
flowing end-to-end with evidence at each hop.

## 2. After-state — FRIDAY-Server, 03:29 IST

- All 9 circuits closed, 0 failures; IntelX, Memora, Inference
  `last_success: true` (were `false` at baseline).
- Records report: `total: 0 → 4` (+4, exactly my hops), `completed: 0 → 4`
  (+4), `failed: 0` unchanged. `by_agent` adds `IntelX: 1, Memora: 2,
  Inference: 1`.
- Receipt shas (FRIDAY-Server `/tmp`, sha256): hop 1 `b140a2f8…ffea9`
  (7,769 B), hop 2 `df04a03c…16cb` (294 B), hop 3 `205bbca8…56e39b`
  (3,412 B), hop 4 `344b827c…36c73f` (420 B). Receipt mtimes 21:59:01–21:59:04Z.

## 3. Findings

- **Acceptance MET:** one real request FRIDAY → IntelX → Memora → Memora →
  Inference → back, timed, evidence at each hop. 4/4 hops completed.
- **The F2 Memora 401 gate stays CLEARED.** Store and recall first try, no
  bypass, no key value read, printed, logged, or stored. Second fully
  successful end-to-end run in the series (run 5 was the first).
- No circuit was tripped at any point; no reset was needed or performed.
- Limitations: IntelX findings remain single-source, Low confidence,
  source-attributed draft — not independently verified. The Inference verdict
  is a model judgement, not a fleet decision — and it flipped vs run 5 (see
  §1 hop 4 flag). The release-date finding is absent again (same downgrade as
  run 5).

## 4. Five states

implemented YES / tested YES (live 4/4, this re-proof) / merged NO (this PR) /
deployed N/A (evidence-only filing; live target unchanged) /
production-verified NO (pending independent verdict).

## 5. Five-piece evidence pack (TASK-STANDARD-v1)

- `live_behavioral_probe`: PRESENT — this leg (trace
  `p1906-reproof-20261206T2200Z`, §1–§2 above; probe script in this PR).
- `merged_commit_sha`: EVIDENCE-PENDING — this PR's merge.
- `ci_run_url`: EVIDENCE-PENDING — this PR's CI run.
- `deploy_proof`: EVIDENCE-PENDING — this evidence filing present on main
  after merge (AC-02: the merged evidence artefact present on main).
- `independent_verdict`: EVIDENCE-PENDING — naming rides the next watch;
  reviewer must not be the task author.

— Muse TP1, 2026-12-07 ~03:35 IST
