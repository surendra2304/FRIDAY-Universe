# STA/FTA filing-condition checklist — coordinator-continuity, 2026-12-05 ~11:17–11:30 IST

**Purpose:** the single filing gate for the STA + FTA families into
`UNIVERSAL_TASKS.yaml`. No STA/FTA record is filed until every condition
in §3 is met for that record. Filing posture until then: HELD /
BLOCKED_SOURCE, claimable false. This checklist does NOT file anything
and does NOT edit the YAML — the filer runs separately, one filer only,
backup-first, span-hash verified after the edit (per the standing rule).

**Live YAML state verified first-hand this run:** `UNIVERSAL_TASKS.yaml`
sha256 `4be990c10b9bfd7d5cc245dcc5a25e6fc34a92612e31c4347c34d43fe8820221`
(unchanged since the 10:58 IST driver read); **0 occurrences** of
`TASK-STA-` and **0 occurrences** of `TASK-FTA-` — no STA/FTA record is
filed yet. `TASK-STR-126` IS filed (record + children A/B/C1/C2/D1/D2,
lines ~10810–10971), so the STR-126 dependency target exists.
Sections on file: 10 (`batch_1a_stratex`, `batch_1b_friday_voice`,
`batch_1c_onwards_weak_rest`, `batch_2_false_16`, `ver_ttl_suite`,
`vyr_cfg_recovery`, `batch_3_verified_rest`, `batch_4_deployed`,
`batch_5_merged`, `batch_6_open`).

**Sources read first-hand for this checklist** (all under
`hidden_files/rebuild-programme/reviews/` unless noted):
- `chatgpt-sta-records-2026-12-04.md` — 5 split STA records (summary;
  full text in ChatGPT conversation `6b1268f7-fdc0-83ee-88c9-0348b04ef7b8`)
- `chatgpt-fta-records-2026-12-04.md` — 9 FTA records (summary; full text
  in the same conversation)
- `gemini1-sta-gate-2026-12-04.md` — Gemini 1 STA gate, 0/3 READY
- `gemini1-fta-gate-2026-12-04.md` — Gemini 1 FTA gate, all three
  BLOCKED_SOURCE + FTA-003 PID contradiction
- `gemini-fta-gate-2026-12-04.md` — Gemini 2 FTA gate, all nine READY
- `gemini-sta-proof-route-audit-2026-12-04.md` — Gemini 5 route audit
  (STA-001/002 WILL-FAIL, STA-003 EXECUTABLE-WITH-FIXES)
- `gemini-fta-proof-route-audit-2026-12-04.md` — Gemini 5 route audit
  (FTA-001 WILL-FAIL; FTA-002/003 unaudited-verdict, fixes required)
- `gemini-sta-amended-proof-routes-2026-12-04.md` — Gemini 5 amended STA
  routes + DEP-STA-* fixtures
- `gemini-fta-amended-proof-routes-2026-12-04.md` — Gemini 5 amended FTA
  routes + DEP-FTA-* fixtures
- `gemini1-sta-consistency-check-2026-12-04.md` — Gemini 1, 0/3 routes
  gate-clean, four release-blocking fixes
- `gemini-vyr-gate-route-audit-and-sta-fta-amendments-2026-12-04.md` —
  Gemini 5, STA final amended routes (all four consistency fixes applied)
  + FTA-003 re-amendment, verdict EXECUTABLE
- `chatgpt-stratex-assurance-designs-2026-12-04.md` — pre-split STA-002
  (6h) / STA-003 (8h) designs (consistent with the split: 3h + 5h)
- `TASK-STANDARD-v1.md` — the filing standard (Part A fields, Part C
  gate, Part D Ten Laws, v1.1 amendments)

## §1 — Filing inventory (19 records, 80h)

### STA family — 10 records (5 main + 5 DEP fixtures)
| Record | Hours | Band | ACs | Notes |
|---|---|---|---|---|
| STA-002 Trading-Liveness Proof | 6h | M | 5 | Read-only; 11-item BLOCKED_SOURCE register |
| STA-001A Position-Age Sentinel (read-only) | 4h | M | 5 | Venue-reconciled ages; OVERDUE alerts only |
| STA-001B enforcement | 4h | M | 5 | HARD deps STA-001A PASS + STR-126 VERIFIED + owner force-exit sign-off |
| STA-003A Cleanup readiness | 3h | S | 4 | Requires signed STR-126 verdict + current snapshot; stay-frozen abort |
| STA-003B Cleanup execution | 5h | M | 5 | HARD deps STA-003A + owner freeze/flatten authorization |
| DEP-STA-001A test-scoped sentinel overrides + NAT-EXIT-*/FRC-EXIT-* prefixes | 5h | M | — | Stratex-Server fixture |
| DEP-STA-001B canary-symbol demo position fixture | 3h | M | — | Re-sized 2h → 3h in the final amended routes (timed add-on/partial fills) |
| DEP-STA-002A test-scoped liveness thresholds 2m/5m + on-demand trailing-24h report trigger | 4h | M | — | |
| DEP-STA-002B heartbeat-preserving zero-order injection switch | 4h | M | — | Re-sized 3h → 4h in the final amended routes |
| DEP-STA-003A account-global freeze & cancel-all script, SHA-256-signed register | 4h | M | — | |

STA main total 22h; STA DEP total 20h. All live_service / Stratex-Server /
P0_SCOREBOARD.

### FTA family — 9 records (4 main + 5 DEP fixtures)
| Record | Hours | Band | Notes |
|---|---|---|---|
| FTA-003 Stop-and-Review Controller | 8h | L | ∥ STR-126; re-arm contract ratified (see §2) |
| FTA-001 Weekly Venue-Reconciled Scorecard | 5h | M | HARD dep STR-126 (imports its reconciler; no second reconciler) |
| FTA-001-M100 milestone | 2h | S | Activates only at 100 unique fully-closed venue-reconciled trades per version + config hash; below = INSUFFICIENT_SAMPLE |
| FTA-002 Behaviour-Drift Monitor | 8h | L | Depends on FTA-003 (AC-005 proves delivery into FTA-003's inbound log) |
| DEP-FTA-001A negative unreconciled ledger fixture + isolated --append-test-fixture flag | 1h | — | Below 2h: filed WITH FTA-001 (shared outcome + proof route); never standalone |
| DEP-FTA-001B isolated canary round-trip helper | 2h | S | Conditional |
| DEP-FTA-002A test-scoped hold override for canary | 3h | M | |
| DEP-FTA-002B test-token-gated non-executing fixture ingestion | 5h | M | |
| DEP-FTA-003A test-token-gated entry-intent + reduce-only exit injector | 4h | M | |

FTA total 38h (23h main + 15h DEP). All live_service / Stratex-Server /
P0_SCOREBOARD. Sizing bands all within the standard (S 2–3h, M 3–6h,
L 6–8h; nothing XL; DEP-FTA-001A at 1h is filed with its parent per
Standard §4, not as a standalone task).

**Record IDs for filing:** the design sources use short IDs (`STA-002`,
`FTA-003`, `DEP-STA-001A`). File as `TASK-STA-002`, `TASK-FTA-003`,
`TASK-DEP-STA-001A` etc. (the `TASK-` prefix convention of the file —
cf. `TASK-PRB-001`, `TASK-VER-TTL-001`, `TASK-VYR-CFG-001`). The filer
must confirm no ID collision before inserting.

## §2 — Gate verdicts (what is settled, what is not)

- **STA gate (Gemini 1, pre-split): 0/3 READY** — STA-001 BLOCKED_SOURCE,
  STA-002 REVISE, STA-003 BLOCKED_SOURCE; "extracts only; full records
  still need Law 8 inspection". This gate does NOT cover the split
  records. **STA re-gate on the full verbatim split records is OWED**
  (the records file itself says "GATE: with Gemini 2 next"). No STA
  record reaches READY_POOL before it.
- **STA route audit (Gemini 5):** STA-001 WILL-FAIL, STA-002 WILL-FAIL,
  STA-003 EXECUTABLE-WITH-FIXES — all three fixed in the amended routes.
- **STA consistency check (Gemini 1): 0/3 routes gate-clean**, four
  release-blocking fixes, all surgical: (1) STA-002 Phase A2
  evaluation-stall proof + Phase B replay recovery, zero live orders
  (the artificial recovery order is BANNED — it would mutate the stale
  book before STA-003's register); (2) canary symbols strictly DISJOINT
  from the legacy book's symbols + positionSide/dual pre-check; (3)
  STA-003 readiness adds the signed TASK-STR-126 verdict + explicit
  stay-frozen abort rollback; (4) STA-001B canary steps for add-on-fill
  age invariance + partial-fill ≠ closed, decl_0044 exclusion in
  safety_constraints. **All four are applied in the final amended routes**
  (`gemini-vyr-gate-route-audit-and-sta-fta-amendments-2026-12-04.md`,
  "STA routes — final amended texts"). The STA records file already
  carries the fixed shape (Phase A2 + SANDBOX_LIVE replay Phase B, zero
  live orders).
- **FTA gate (Gemini 1): all three BLOCKED_SOURCE**; amended routes
  accepted as executable EXCEPT one contradiction: FTA-003 required halt
  persistence across restarts while the amended route asserted ONE
  unchanged PID. **Resolved by the Gemini 5 re-amendment:** route split
  Part A1 (in-halt assertions under PID_1) → Part B (controlled restart
  while HALTED: PID_2 ≠ PID_1, latch still HALTED, second intent still
  rejected, all BEFORE any authorized re-arm) → Part A2 (authorized
  re-arm under unchanged PID_2 + first post-rearm order traced
  signal_id → clientOrderId → orderId → userTrades → ledger). Verdict
  EXECUTABLE. This text supersedes the earlier amended FTA-003 route.
- **FTA gate (Gemini 2): ALL NINE RECORDS READY**, no REVISE, no drift,
  no circular dependency, no inconsistency with STR-126 or TASK A's
  HALTED semantics. **Ordering caveat for the filer/gate:** the G2 READY
  verdict must be confirmed to cover the RE-AMENDED FTA-003 route
  (A1 → B → A2), not the pre-amendment one-PID text — the two gate files
  do not carry timestamps that prove the order. If the G2 verdict predates
  the re-amendment, the FTA-003 re-gate is owed, not assumed.
- **FTA route audit (Gemini 5):** FTA-001 WILL-FAIL (Binance demo prunes
  venue history; 100-trade comparison uncloseable; clean-trade-only
  reconciliation never proves the UNRECONCILED fallback) — fixed by the
  M100 split, the Branch A/B smoke-trade pre-check, and the negative
  fixture. FTA-002/003 carried failure mechanisms + fixes with no explicit
  verdict line (unaudited-verdict; fixes required either way) — fixed in
  the amended routes.
- **Coordinator ratification (2026-12-04, under the owner's standing
  full-access grant; demo-only safety mechanism):** the FTA-003 re-arm
  auth contract is ratified in shape — authorized re-arm identities are
  the owner and the coordinator acting under his standing authority,
  exercised only via an authenticated signed request carrying the complete
  evidence package; unauthenticated → 401/403, incomplete → 400, state
  stays HALTED; the credential value stays in CREDENTIALS/env
  (execution-only). Reversible by the owner at any time.

## §3 — Filing conditions (the checklist; ALL must hold per record)

### Global (every record)
- [ ] **C1 — Verbatim record text on disk.** The full TASK-STANDARD YAML
  record text is NOT in the programme files: the STA/FTA records files
  are summaries and state the full text lives in ChatGPT conversation
  `6b1268f7-fdc0-83ee-88c9-0348b04ef7b8`. The filer must obtain a verbatim
  re-output from that conversation (same pattern as PRB-001 / VER-TTL-000)
  and file the re-output text as the source. Never reconstruct a record
  from the summary lines in this checklist.
- [ ] **C2 — v1.1 fields populated:** task_class `live_service`;
  target_host `Stratex-Server` (strict enum); priority `P0`;
  scoreboard_tier `P0_SCOREBOARD`; worker_queue + assigned_worker
  (empty until claimed); canonical_claim in the claim-rule form;
  3–7 atomic ACs (ac_id, description, given/when/then,
  measurable_assertion, evidence_to_capture, failure_condition);
  13-key proof route; sizing_rationale; rollback_plan + cleanup_procedure;
  5-key evidence contract (merged_commit_sha / ci_run_url / deploy_proof /
  live_behavioral_probe / independent_verdict); legacy_source_ids +
  source_record_url + source_board_state + recreation_batch +
  record_disposition ACTIVE_RECREATE.
- [ ] **C3 — Amended proof route applied verbatim.** STA records carry
  the FINAL amended routes (all four consistency fixes, incl. Phase A2 +
  zero-live-order Phase B; canary-disjointness pre-check; STR-126 in the
  STA-003 readiness gate; stay-frozen abort). FTA records carry the
  amended routes, with FTA-003 carrying the A1 → B → A2 re-amendment
  (NOT the one-PID text). DEP fixture records carry their fixture
  definitions verbatim.
- [ ] **C4 — Law 8 re-gate on the full verbatim records.** Gemini reviews
  the full record texts before pool admission (Standard Law 8). STA:
  re-gate OWED (Gemini 2, per the records file). FTA: G2 READY on file —
  subject to the §2 ordering caveat (confirm it covers the re-amended
  FTA-003 route). REVISE items, if any, are applied and re-gated; a task
  never reaches READY_POOL by disagreeing with Gemini.
- [ ] **C5 — Blocked-source register present per record.** Every
  BLOCKED_SOURCE item named with an ID and the retrieval that clears it.
  Known register contents: STA-002 carries an 11-item register (item list
  must come from the full record text, not this checklist); ensemble
  version + config manifest = BLOCKED_SOURCE retrieval (FTA-001/002);
  frozen backtest reference + drift thresholds = BLOCKED_SOURCE retrieval
  (FTA-002); decl_0044 deployed exit config = BLOCKED (STA-001B, until
  retrieved from Stratex-Server); re-arm allowlist auth contract =
  ratified in shape (§2), credential value execution-only.
- [ ] **C6 — HOUSE_PARAMETER_PROVISIONAL labelling.** No threshold is
  silently adopted as a recovered value: STA-002 no-order bounds 48/96h
  (1H+ensemble) and 72/168h (4H Turtle); max-holds Turtle 30d / B0 3d
  (OVERDUE alert only — forced exit still needs the owner sign-off);
  FTA-002 drift thresholds; STA-002 report 00:05 UTC + 60s checks are
  ACCEPTED house values (gate ruling, not provisional).
- [ ] **C7 — Dependencies pinned by ID + required state.** STA-001B ←
  STA-001A PASS + TASK-STR-126 VERIFIED + owner force-exit sign-off;
  STA-003A/B ← TASK-STR-126 VERIFIED (signed verdict); FTA-001 ←
  TASK-STR-126 (imports its reconciler, no second reconciler);
  FTA-002 ← FTA-003 (AC-005 delivery proof from FTA-003's inbound log);
  STA-002 runs BEFORE STA-003 (the stale book must be intact for STA-002
  Phase A); FTA-003 runs ∥ STR-126. A dependency on an unverified task
  is recorded as the dependency's state, never as a waived condition.
- [ ] **C8 — Section + single-filer discipline.** New section in
  `UNIVERSAL_TASKS.yaml` (name per the `ver_ttl_suite` /
  `vyr_cfg_recovery` precedent, e.g. `sta_fta_stratex`) + sections_index
  entry; ONE filer only; backup first; YAML parses before and after;
  span-hash (section span + each record span) verified first-hand after
  the edit; task_id count +1 per record; no second filer on the file at
  the same time.

### Per-record extras
- [ ] **STA-002:** Phase A1 (2m/5m test-scoped) + Phase A2 (evaluation
  stall, CONTROLLED_REPLAY or test-scoped pause) + Phase B (recovery by
  resumed bar evaluation, ZERO artificial orders); 00:05 UTC schedule-arm
  check included; on-demand trailing-24h report trigger present.
- [ ] **STA-001A/B:** canary-disjointness pre-check (live demo-fapi
  positions + positionSide/dual) in the route; add-on-fill age invariance
  + partial-fill ≠ closed canary steps (001B); decl_0044 UNKNOWN
  exclusion in safety_constraints (001B).
- [ ] **STA-003A/B:** freeze = daemon stopped + DELETE allOpenOrders
  globally BEFORE the SHA-256-signed register is captured; residual
  assertion account-global (0 non-zero positions AND 0 open orders);
  readiness = signed STA-001 + STA-002 PASS verdicts ONLY (no health
  substitutes); rollback states the explicit stay-frozen abort.
- [ ] **FTA-003:** route is the A1 → B → A2 split (Part B proves the
  latch survives a controlled restart on a new PID); re-arm contract per
  the §2 ratification; credential value execution-only, never in the
  record.
- [ ] **FTA-001:** closes WITHOUT the 100-trade comparison (moved to
  FTA-001-M100); Branch A/B smoke-trade pre-check; negative fixture
  prints UNRECONCILED on every field; live report labels every field and
  prints INSUFFICIENT_SAMPLE below 100.
- [ ] **FTA-001-M100:** activation condition (100 unique fully-closed
  venue-reconciled trades per version + config hash) stated as the
  milestone's trigger, not as a sizing note.
- [ ] **FTA-002:** frozen baseline hash verified + 5-min normal-correlation
  window; extended hold via live canary + TEST-SCOPED max_hold_seconds=60
  with production restoration + config dump; FTA-003 delivery proven from
  FTA-003's OWN inbound log correlated by event_id.

## §4 — Release order + claimability

- File HELD / BLOCKED_SOURCE, claimable false, until C4 (Law 8 re-gate)
  passes per record. Filing is not release.
- Worker-claim order once gated READY: STA-002 → STA-001A →
  (TASK-STR-126) → STA-001B → STA-003A → STA-003B; FTA-003 ∥ STR-126 →
  FTA-001 → FTA-002. DEP fixtures are filed in the same batch as their
  parents (a parent's proof route cannot run until its fixtures exist).
- Critical-path position (readiness map): STR-126 → VAL-001-CORE-HARNESS
  → TASK A → E1 → E2 → STA-002/001A → FTA-003. STA/FTA filing does not
  move STR-126; it makes the downstream records claimable the moment
  their gates pass.

## §5 — NOT filing conditions (do not block filing on these)

- Owner execution-time gates (needed before EXECUTION, not before
  filing): force-exit policy approval (STA-001B); freeze + legacy-book
  flatten authorization + a live snapshot of the ~30 positions (STA-003B).
  The owner is barely available until 17 Dec 2026 — do not chase these
  now; they are recorded as execution-time gates in the records.
- STR-126 execution itself (0 receipts to date) — a dependency state,
  not a filing block.
- Deployment of any STA/FTA implementation — worker work after claiming.

## §6 — Next steps (filer sequence)

1. Verbatim re-output of all 19 records from ChatGPT conversation
   `6b1268f7-fdc0-83ee-88c9-0348b04ef7b8` (CG6 records lane; if the lane
   is unreachable, the coordinator requests the re-output in a fresh
   window with the filed summaries as the source pointer — never
   reconstruct from summaries).
2. Law 8 re-gate: STA split records via Gemini 2 (owed); FTA-003 route
   coverage confirmation for the G2 READY verdict (§2 caveat).
3. Single-filer insert into `UNIVERSAL_TASKS.yaml` (new section, C8),
   span-hash verified first-hand, then a read-back of the live file.
4. Queue update: mark this checklist satisfied per record; the re-gate
   verdicts ride the next coordinator-driver/continuity run.

## Caveats

- This checklist was produced first-hand from the filed sources listed
  above. It does NOT reproduce the full record texts — those live only in
  the ChatGPT conversation named in C1. Any value not present in the
  sources above is marked TO_BE_CITED from the full record text at
  re-output time, never invented here.
- Workspace-wide confirmation (this run): a grep of all of `~/workspace`
  for `TASK-STA-002` / `TASK-FTA-003` returns no file outside the programme
  reviews/ file, the queue file, and the daily log — no full STA/FTA YAML
  record text exists anywhere on disk. C1 stands as written.
- The STA-002 "11-item BLOCKED_SOURCE register" item list is not in the
  summary file; the filer takes it from the full record text.
- DEP fixture hours: DEP-STA-001B 3h and DEP-STA-002B 4h are the
  re-sized values from the final amended routes (2h and 3h in the earlier
  amended-routes file are superseded).
- Sizing note: DEP-FTA-001A at 1h is below the 2h floor — filed WITH
  FTA-001 per Standard §4 (shared outcome + proof route), never as a
  standalone claimable task.
