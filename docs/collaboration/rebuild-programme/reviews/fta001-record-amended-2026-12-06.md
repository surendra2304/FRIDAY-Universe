# TASK-FTA-001 — AMENDED record (ChatGPT amendment lane, 2026-12-06)
Filed: 2026-12-06 (IST, main chat). The sfta1-a..sfta6-a feed applied to the 2026-12-05 surge record: resized 8h L → 5h M; STR-126 is now a HARD dependency (FTA-001 imports STR-126's reconciler — no second reconciler); ratified sequence FTA-003 ∥ STR-126 → FTA-001 → FTA-002 (the pack's printed order superseded); smoke-trade Branch A/B pre-check + Branch B canary round-trip; negative fixture via DEP-FTA-001A; anti-fake evidence = raw timestamped venue JSON with field-level labels; the 100-trade comparison is EXCLUDED (belongs to TASK-FTA-001-M100); priority P0 set as a labelled normalization. Status: DRAFT, claimable false — pending its Gemini gate before any insertion into UNIVERSAL_TASKS.yaml.

# AMENDED 2026-12-06 — sfta1-a..sfta6-a applied to the filed
# TASK-FTA-001 surge record (filed 2026-12-05).
# Resize: 8h band L → 5h band M (sfta5-a; sfta2-a 5.0h).
# STR-126 is now a HARD dependency: FTA-001 IMPORTS STR-126's
# reconciler; there is NO second reconciler.
# Ratified sequence: FTA-003 parallel STR-126 → FTA-001 → FTA-002.
# The pack's printed order FTA-001 → FTA-002 → FTA-003 is SUPERSEDED.
# The 100-trade comparison is EXCLUDED from FTA-001; it belongs to
# TASK-FTA-001-M100. FTA-001 keeps INSUFFICIENT_SAMPLE below 100.
#
# RE-AUTHORED 2026-12-05 — surge normalization of the Dec-4 design summary.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design author: ChatGPT (forward-test operations pack lane)
# Amendment: 2026-12-06, sfta1-a..sfta6-a applied
# Gate status: DRAFT — BLOCKED_SOURCE (remaining FTA-BS blockers, see register)
# READY: NO
# Claimable: false
#
# SOURCE NOTE
# Surge filing 2026-12-05. Source file:
# reviews/chatgpt-ensemble-forward-test-pack-2026-12-04.md
# (programme reviews dir). Design authored by the Dec-4 reviewer
# lanes (ChatGPT, per the source file). Normalized to
# TASK-STANDARD-v1 shape by the surge preparer 2026-12-05.
# Substance not invented — gaps marked BLOCKED_SOURCE.
# The source file is a pack summary; the full verbatim text lives only
# in the ChatGPT conversation named in the source file (canvas
# "Stratex — Ensemble Forward-Test Operations Pack").
#
# AMENDMENT SOURCE FEED APPLIED 2026-12-06
#
# sfta1-a (Gemini 5 route audit, 2026-12-04):
#   Context for the FTA family. Its FTA-003 section is the
#   re-amended A1 → B → A2 route; its STA/VYR sections are context.
#   No FTA-001 route text is taken from sfta1-a.
#
# sfta2-a (ChatGPT 6 FTA standalone records summary, 2026-12-04):
#   Nine records, all live_service / Stratex-Server / P0_SCOREBOARD.
#   FTA-001 Weekly Venue-Reconciled Scorecard — 5.0h (resized).
#   HARD dep STR-126 (imports its reconciler; no second reconciler).
#   UNRECONCILED printing rule throughout; smoke-trade Branch A/B;
#   DEP-FTA-001A prints UNRECONCILED on every field; 100-trade
#   comparison EXCLUDED. FTA-001-M100 2h milestone; DEP-FTA-001A 1h;
#   DEP-FTA-001B 2h conditional. Sequence: FTA-003 parallel STR-126
#   → FTA-001 → FTA-002; ensemble version + config manifest =
#   BLOCKED_SOURCE retrieval. GATE: with Gemini 2 next.
#
# sfta3-a (Gemini 5 amended FTA proof routes, 2026-12-04):
#   FTA-001 closes WITHOUT the 100-trade comparison (moved to
#   milestone FTA-001-M100): smoke-trade pre-check with Branch A
#   (rows intact → RECONCILED) / Branch B (pruned → UNRECONCILED
#   printed, never ledger-substituted, canary round-trip then
#   required); negative fixture must print UNRECONCILED on every
#   field; live report labels every field and prints
#   INSUFFICIENT_SAMPLE below 100. New fixtures: DEP-FTA-001A
#   negative unreconciled ledger fixture + isolated
#   --append-test-fixture flag; DEP-FTA-001B isolated canary
#   round-trip helper (2h, conditional).
#
# sfta4-a (Gemini 5 FTA proof-route audit, 2026-12-04):
#   Pre-amendment audit. FTA-001 verdict explicit: WILL-FAIL.
#   (1) Binance demo prunes allOrders/userTrades/income history
#   (7–30 days / resets) and income funding rows are bucketed per
#   symbol/timestamp, not per orderId — the retroactive smoke-trade
#   reconciliation may already be impossible; (2) ending the route
#   at 'after 100 trades compare to backtest' makes the task
#   uncloseable at deployment; (3) a clean-trade-only reconciliation
#   never proves the UNRECONCILED fallback prints instead of
#   silently using ledger math. Fixes: split the 100-trade
#   comparison into a separate milestone (or prove the comparison
#   logic on a frozen 100-trade fixture while live asserts
#   INSUFFICIENT_SAMPLE); pre-check the smoke trade's venue rows —
#   if pruned, print UNRECONCILED for it and run ONE fresh isolated
#   canary round-trip to prove 1:1 reconciliation; add a negative
#   fixture (ledger row with a mismatched/missing orderId) that must
#   print UNRECONCILED. Anti-fake: raw timestamped venue JSON +
#   the scorecard showing field-level labels incl. at least one
#   deliberately UNRECONCILED field.
#
# sfta5-a (Gemini 1 FTA record gate, 2026-12-04):
#   All three records BLOCKED_SOURCE at that gate. Programme
#   rulings: ensemble spec (decl_0044 version+config) BLOCKS
#   RELEASE for FTA-001/002; alert destination is EXECUTION-ONLY.
#   FTA-001 ↔ STR-126: BOTH sequence and share — STR-126 first,
#   FTA-001 imports its canonical reconciliation module (no second
#   reconciler); FTA-001 resizes 8h → M (4–5h); FTA-001-M100 split
#   approved. Sequence: FTA-003 (parallel with STR-126) → FTA-001
#   (after STR-126) → FTA-002 (after FTA-003). All three records
#   also need: verbatim §3 claims + 4–5 atomic ACs, v1.1 fields
#   (task_class live_service, target_host Stratex-Server,
#   P0_SCOREBOARD, P0, SANDBOX_LIVE + R1 environment), sizing
#   rationales, rollback/cleanup, 5-key contracts.
#
# sfta6-a (Gemini 2 FTA records gate, 2026-12-04):
#   ALL NINE RECORDS READY, no REVISE, no drift, no circular
#   dependency, no inconsistency with STR-126 or TASK A's HALTED
#   semantics: FTA-003 (8h), FTA-001 (5h), FTA-001-M100 (2h),
#   FTA-002 (8h), DEP-FTA-001A (1h), DEP-FTA-001B (2h conditional),
#   DEP-FTA-002A (3h), DEP-FTA-002B (5h), DEP-FTA-003A (4h).
#   With this gate, the entire Stratex programme is designed AND
#   gated end to end; remaining filing batch and retrieval list
#   are noted in that chunk.
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum; FTA
# family value (the Dec-4 FTA standalone records are all
# live_service / Stratex-Server / P0_SCOREBOARD).
# target_host: Stratex-Server — valid strict enum; as stated in the source.
# scoreboard_tier: P0_SCOREBOARD — valid tier; FTA family value.
# priority: P0 — normalization labelled below; the pack rates all
# three tasks CRITICAL risk, and the FTA family records carry P0
# (sfta2-a: all live_service / Stratex-Server / P0_SCOREBOARD;
# sfta5-a v1.1 fields include P0). The filed record carried null
# because priority was not separately stated for FTA-001 in the
# pack summary; P0 is set here as a normalization, not as a
# separately sourced pack statement.
#
# BLOCKED_SOURCE REGISTER — FTA-BS-001…012
# The filed record listed 12 blockers FTA-BS-001…012 in the source
# (deployment identity, epoch, history access, backtest artifact,
# spec, grouping method, violation list, schedule/recipient
# approvals). The feed resolves only the items below; the rest
# remain BLOCKED_SOURCE. No item text is invented beyond the
# categories stated in the filed record and the sfta feed.
#
# FTA-BS — HISTORY ACCESS / SMOKE-TRADE PRE-CHECK — RESOLVED IN
#   HANDLING by sfta4-a and sfta3-a: Binance demo prunes
#   allOrders/userTrades/income history after 7–30 days (and on
#   resets); the route now carries the Branch A / Branch B
#   pre-check before the first report, with a canary round-trip
#   in Branch B. Income funding rows are bucketed per
#   symbol/timestamp, not per orderId, and the reconciliation
#   must handle that (sfta4-a). The exact venue history access
#   path / credential route is not supplied and remains
#   BLOCKED_SOURCE where the filed record marked it so.
#
# FTA-BS — GROUPING METHOD — RESOLVED IN RULE by the filed
#   desired_outcome and sfta2-a/sfta3-a: partials = one trade,
#   win/loss on net-of-costs, max drawdown from a venue equity
#   curve (not closed-trade PnL). No grouping algorithm beyond
#   that rule is invented.
#
# FTA-BS — EPOCH — RESOLVED IN RULE: a version/config change
#   starts a new epoch; a performance verdict requires 100 fully
#   closed venue-reconciled trades of ONE unchanged version, below
#   that INSUFFICIENT_SAMPLE with the report still generated
#   (filed desired_outcome; sfta3-a). The ensemble version +
#   config manifest itself is BLOCKED_SOURCE retrieval (sfta2-a)
#   and remains so.
#
# FTA-BS — 100-TRADE COMPARISON — RESOLVED BY EXCLUSION per
#   sfta2-a, sfta3-a and sfta4-a: the comparison is excluded from
#   FTA-001 and belongs to TASK-FTA-001-M100 (2h milestone).
#   FTA-001 does not perform it.
#
# FTA-BS — DEPLOYMENT IDENTITY / SPEC — REMAIN BLOCKED_SOURCE:
#   ensemble spec (decl_0044 version+config) BLOCKS RELEASE for
#   FTA-001 (sfta5-a); ensemble version + config manifest =
#   BLOCKED_SOURCE retrieval (sfta2-a). No version, config hash
#   or deployment identity is invented.
#
# FTA-BS — BACKTEST ARTIFACT — REMAINS BLOCKED_SOURCE:
#   backtest numbers are labelled BACKTEST_REFERENCE only; the
#   backtest artifact itself is not supplied in the feed for
#   FTA-001 and no backtest figure is used as a scorecard figure.
#
# FTA-BS — VIOLATION LIST — REMAINS BLOCKED_SOURCE for contents:
#   the rule-violation register linked to venue evidence is
#   required, but the specific violation list is not enumerated
#   in the feed; no violation is invented.
#
# FTA-BS — SCHEDULE / RECIPIENT APPROVALS — REMAIN BLOCKED_SOURCE:
#   weekly cadence Mon 00:15 UTC is PROPOSED only (filed
#   desired_outcome); schedule and recipient approvals are not
#   supplied in the feed and are not asserted as approved.
#
# FTA-BS — REMAINING ITEMS (entrypoint, test-fixture execution
#   detail, resource and rollback detail beyond the route in this
#   record) — REMAIN BLOCKED_SOURCE where the filed record marked
#   them so and the feed supplies no substance. The live-proof
#   route in this record states what the feed supplies and marks
#   the rest BLOCKED_SOURCE; nothing is invented to fill it.
#
# PROVENANCE STATEMENT:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."

task_id: TASK-FTA-001
legacy_id: FTA-001
title: Weekly Venue-Reconciled Scorecard (Ensemble Forward Test)
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - FTA-001
source_record_url: "https://chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8"

source_board_state: null
original_status: null
original_evidence_summary: null

recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: "2026-12-06"
schema_version: "1.0"

# Ownership
lane: STRATEX
affected_agents:
  - STRATEX
component: Ensemble forward-test scorecard (decl_0044)
task_type: scorecard
priority: P0
author: ChatGPT
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  The deployed decl_0044 ensemble trades on Binance demo, but no
  venue-reconciled scorecard exists: ledger figures are not proof.
  Every scorecard figure must be Binance venue-reconciled
  (orders/fills/realized PnL/commission/funding/position snapshots).

user_impact: >-
  If scorecard figures are not venue-reconciled, ledger figures
  stand as unproven claims: wins, losses, drawdown and funding
  cannot be independently verified, a performance verdict cannot
  be trusted, and rule violations cannot be linked to venue
  evidence. The ensemble version and config manifest are
  BLOCKED_SOURCE retrieval (sfta2-a), so the deployed version
  must not be asserted from this record.

desired_outcome: >-
  A weekly scorecard (Mon 00:15 UTC proposed) with trade lifecycles
  grouped (partials = one trade), win/loss on net-of-costs, max
  drawdown from a venue equity curve (not closed-trade PnL), and a
  rule-violation register linked to venue evidence. Unreconciled
  values print UNRECONCILED — never zero, never ledger-filled;
  backtest numbers labelled BACKTEST_REFERENCE only; a performance
  verdict requires 100 fully closed venue-reconciled trades of ONE
  unchanged version (below that: INSUFFICIENT_SAMPLE, report still
  generated); a version/config change starts a new epoch. The
  100-trade comparison itself is excluded from FTA-001 and belongs
  to TASK-FTA-001-M100. Before the first report, a smoke-trade
  pre-check on venue-history availability decides Branch A
  (rows intact, RECONCILED) or Branch B (rows pruned, UNRECONCILED
  printed, never ledger-substituted, with one fresh isolated canary
  round-trip to prove 1:1 reconciliation).

original_claim: null

canonical_claim: >-
  The first report must fully reconcile the existing smoke trade
  (order ID, fills, prices, commission, funding, venue PnL, ledger
  IDs) before it counts for anything, subject to the Branch A /
  Branch B pre-check: if the smoke trade's venue rows have been
  pruned, the smoke trade prints UNRECONCILED and one fresh
  isolated canary round-trip proves 1:1 reconciliation instead.

scope_in:
  - Weekly venue-reconciled scorecard generation for the deployed decl_0044 ensemble on Binance demo.
  - Trade lifecycle grouping, net-of-costs win/loss, venue-equity-curve drawdown.
  - Rule-violation register linked to venue evidence.
  - UNRECONCILED printing rule and epoch discipline (version/config change = new epoch).
  - Smoke-trade pre-check on venue-history availability before the first report, Branch A / Branch B.
  - Isolated canary round-trip in Branch B to prove 1:1 reconciliation.
  - Negative fixture proving the UNRECONCILED fallback on a deliberately unreconcilable case.
  - Raw timestamped venue JSON evidence with field-level source labels.
  - Verdict discipline: INSUFFICIENT_SAMPLE below 100 fully closed venue-reconciled trades of one unchanged version, report still generated.
scope_out:
  - Any figure sourced from the ledger alone as proof.
  - Performance verdicts below 100 fully closed venue-reconciled trades of one unchanged version.
  - The 100-trade comparison to backtest; that comparison belongs to TASK-FTA-001-M100.
  - A second reconciler; FTA-001 imports STR-126's reconciler only.
  - Ledger-substituted values in place of UNRECONCILED.
  - Backtest figures presented as scorecard figures; backtest numbers are BACKTEST_REFERENCE only.

expected_deliverables:
  - Weekly scorecard report (venue-reconciled).
  - First-report full reconciliation of the existing smoke trade, subject to the Branch A / Branch B pre-check.
  - Smoke-trade pre-check evidence, Branch A or Branch B as determined by venue-history availability.
  - One fresh isolated canary round-trip proving 1:1 reconciliation, when Branch B applies.
  - Negative fixture evidence printing UNRECONCILED on every field.
  - Raw timestamped venue JSON with field-level source labels, including at least one deliberately UNRECONCILED field.
  - Live report labelling every field and printing INSUFFICIENT_SAMPLE below 100 fully closed venue-reconciled trades.

# Sizing and execution
estimated_worker_hours: 5
size_band: M

sizing_rationale: >-
  Resized 8h band L → 5h band M. sfta5-a resized FTA-001 8h → M
  (4–5h); sfta2-a states 5.0h. The filed 8h sizing is superseded
  by that resize. The work covers the weekly venue-reconciled
  scorecard, the smoke-trade pre-check, the canary round-trip in
  Branch B, the negative fixture, and the UNRECONCILED / epoch /
  verdict discipline, importing STR-126's reconciler rather than
  building a second reconciler.

implementation_approach: >-
  Implement the weekly venue-reconciled scorecard by importing
  STR-126's canonical reconciliation module; do not build a second
  reconciler. STR-126 is a HARD dependency and runs first in the
  ratified sequence FTA-003 parallel STR-126 → FTA-001 → FTA-002.

  Before the first report, run the smoke-trade pre-check on
  venue-history availability. Binance demo prunes allOrders /
  userTrades / income history after 7–30 days (and on resets).
  Branch A: the smoke trade's venue rows are intact, so the first
  report fully reconciles the smoke trade (order ID, fills, prices,
  commission, funding, venue PnL, ledger IDs) and the smoke trade
  counts as RECONCILED. Branch B: the smoke trade's venue rows
  have been pruned, so print UNRECONCILED for the smoke trade,
  never ledger-substitute it, and run ONE fresh isolated canary
  round-trip to prove 1:1 reconciliation. Income funding rows are
  bucketed per symbol/timestamp, not per orderId; the
  reconciliation must handle that bucketing and must not attribute
  funding to an orderId it does not carry.

  Prove the UNRECONCILED fallback on a deliberately unreconcilable
  case: the negative fixture (a ledger row with a mismatched or
  missing orderId, supplied through DEP-FTA-001A) must print
  UNRECONCILED on every field. Clean-trade-only reconciliation
  never proves the fallback.

  Generate the weekly scorecard with trade lifecycles grouped
  (partials = one trade), win/loss on net-of-costs, max drawdown
  from a venue equity curve (not closed-trade PnL), and a
  rule-violation register linked to venue evidence. Label every
  field with its source. Unreconciled values print UNRECONCILED —
  never zero, never ledger-filled. Backtest numbers are labelled
  BACKTEST_REFERENCE only. Below 100 fully closed venue-reconciled
  trades of ONE unchanged version, print INSUFFICIENT_SAMPLE and
  still generate the report; a version/config change starts a new
  epoch. Do not perform the 100-trade comparison in FTA-001; it
  belongs to TASK-FTA-001-M100.

  Evidence is raw timestamped venue JSON with field-level source
  labels, including at least one deliberately UNRECONCILED field.
  The exact venue history access path, backtest artifact, specific
  violation list, and schedule / recipient approvals remain
  BLOCKED_SOURCE as registered above; no value for them is invented.

affected_files_or_services:
  - Stratex ensemble (decl_0044) on Stratex-Server
  - Binance demo venue records
  - STR-126 canonical reconciliation module (imported, not rebuilt)
  - Weekly scorecard report
  - Rule-violation register

test_fixtures:
  - >-
    TASK-DEP-FTA-001A: negative unreconciled ledger fixture with
    isolated --append-test-fixture flag; prints UNRECONCILED on
    every field.
  - >-
    TASK-DEP-FTA-001B: isolated canary round-trip helper, used in
    Branch B when the smoke trade's venue rows have been pruned.
  - >-
    Existing smoke trade and its venue rows, subject to the
    Branch A / Branch B pre-check.
  - >-
    Raw timestamped venue JSON for every scorecard field.

resource_requirements:
  - Stratex-Server access.
  - Access to the deployed decl_0044 ensemble and its version and config manifest (manifest retrieval is BLOCKED_SOURCE, sfta2-a).
  - Access to STR-126's canonical reconciliation module.
  - Access to Binance demo venue records (allOrders, userTrades, income).
  - Access to the DEP-FTA-001A and DEP-FTA-001B fixtures.
  - Weekly scorecard generation and evidence capture.
  - Schedule and recipient approvals remain BLOCKED_SOURCE.

risk_level: CRITICAL

rollback_plan: >-
  If the smoke-trade pre-check cannot determine Branch A or
  Branch B, if a Branch B canary round-trip does not prove 1:1
  reconciliation, if the negative fixture does not print
  UNRECONCILED on every field, or if any scorecard figure cannot
  be venue-reconciled, stop and preserve the evidence: print
  UNRECONCILED for the affected field, never zero and never
  ledger-filled. Do not issue a performance verdict below 100
  fully closed venue-reconciled trades of one unchanged version;
  print INSUFFICIENT_SAMPLE and still generate the report. Do not
  perform the 100-trade comparison in FTA-001. Do not build a
  second reconciler. A version/config change starts a new epoch;
  do not carry a verdict across an epoch change.

# Acceptance criteria
acceptance_criteria:
  - ac_id: TASK-FTA-001-AC-01
    description: >-
      Every scorecard figure is Binance venue-reconciled
      (orders/fills/realized PnL/commission/funding/position
      snapshots); unreconciled values print UNRECONCILED — never
      zero, never ledger-filled.
    given: >-
      The weekly scorecard is generated for the deployed decl_0044
      ensemble on Binance demo, importing STR-126's canonical
      reconciliation module.
    when: >-
      Each scorecard figure is checked against its venue record.
    then: >-
      Every figure is venue-reconciled, and any figure that cannot
      be reconciled prints UNRECONCILED, never zero and never
      ledger-filled.
    measurable_assertion: >-
      Every scorecard field carries a field-level source label.
      No field is sourced from the ledger alone. Every
      unreconciled field prints UNRECONCILED. The evidence is raw
      timestamped venue JSON.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Any figure is sourced from the ledger alone, any
      unreconciled value is printed as zero or ledger-filled, or
      any field lacks a source label. Record the failed field
      and do not mark the record READY.
  - ac_id: TASK-FTA-001-AC-02
    description: >-
      First report fully reconciles the existing smoke trade
      (order ID, fills, prices, commission, funding, venue PnL,
      ledger IDs) before it counts for anything, subject to the
      Branch A / Branch B pre-check.
    given: >-
      The smoke-trade pre-check has been run on venue-history
      availability before the first report.
    when: >-
      The first report reconciles the smoke trade, or, in
      Branch B, prints UNRECONCILED for it and runs one fresh
      isolated canary round-trip.
    then: >-
      In Branch A the smoke trade is fully reconciled and counts
      as RECONCILED. In Branch B the smoke trade prints
      UNRECONCILED, is never ledger-substituted, and the canary
      round-trip proves 1:1 reconciliation.
    measurable_assertion: >-
      Branch A: the smoke trade's order ID, fills, prices,
      commission, funding, venue PnL and ledger IDs are all
      reconciled to venue records. Branch B: the smoke trade
      prints UNRECONCILED, no ledger value is substituted, and
      one fresh isolated canary round-trip reconciles 1:1.
      Income funding is handled as bucketed per symbol/timestamp,
      not per orderId.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      In Branch A any smoke-trade element is unreconciled yet
      counted; in Branch B the smoke trade is ledger-substituted
      or no canary round-trip proves 1:1 reconciliation; or
      funding is attributed to an orderId it does not carry.
      Record the failure and do not mark the record READY.
  - ac_id: TASK-FTA-001-AC-03
    description: >-
      Trade lifecycles grouped (partials = one trade); win/loss
      on net-of-costs; max drawdown from a venue equity curve,
      not closed-trade PnL.
    given: >-
      Venue-reconciled trades for the deployed decl_0044 ensemble
      are available through STR-126's reconciler.
    when: >-
      The scorecard groups lifecycles, computes win/loss and
      computes max drawdown.
    then: >-
      Partials count as one trade, win/loss is net-of-costs, and
      max drawdown is taken from a venue equity curve, not from
      closed-trade PnL.
    measurable_assertion: >-
      Every partial fill is grouped into one trade lifecycle.
      Win/loss is computed net of costs. Max drawdown is
      computed from the venue equity curve.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Partials are counted as separate trades, win/loss is
      computed gross of costs, or drawdown is computed from
      closed-trade PnL. Record the failure and do not mark
      the record READY.
  - ac_id: TASK-FTA-001-AC-04
    description: >-
      Verdict discipline — performance verdict only at 100 fully
      closed venue-reconciled trades of ONE unchanged version;
      below that INSUFFICIENT_SAMPLE with the report still
      generated; version/config change starts a new epoch;
      backtest numbers labelled BACKTEST_REFERENCE only.
    given: >-
      The live report labels every field and counts fully closed
      venue-reconciled trades for the current version and config.
    when: >-
      The report is generated below 100 trades, at or above 100
      trades, or after a version/config change.
    then: >-
      Below 100, the report prints INSUFFICIENT_SAMPLE and is
      still generated, with no performance verdict. A
      version/config change starts a new epoch. Backtest numbers
      are labelled BACKTEST_REFERENCE only.
    measurable_assertion: >-
      The live report labels every field. Below 100 fully closed
      venue-reconciled trades it prints INSUFFICIENT_SAMPLE.
      No performance verdict is issued below 100. A
      version/config change starts a new epoch. No backtest
      number appears as a scorecard figure.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      A verdict is issued below 100 trades, INSUFFICIENT_SAMPLE
      is not printed below 100, a verdict is carried across an
      epoch change, or a backtest number is presented as a
      scorecard figure. Record the failure and do not mark
      the record READY.
  - ac_id: TASK-FTA-001-AC-05
    description: >-
      Smoke-trade pre-check on venue-history availability before
      the first report, Branch A / Branch B, with Binance demo
      pruning after 7–30 days.
    given: >-
      Binance demo prunes allOrders/userTrades/income history
      after 7–30 days (and on resets), so the smoke trade's venue
      rows may already be pruned.
    when: >-
      The pre-check inspects the smoke trade's venue rows before
      the first report.
    then: >-
      Branch A is taken when the rows are intact and Branch B
      when they are pruned; the branch taken is recorded before
      the first report is counted.
    measurable_assertion: >-
      The pre-check result is recorded as Branch A (rows intact)
      or Branch B (rows pruned). The first report follows the
      recorded branch. No first report is counted without a
      recorded pre-check.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The first report is counted without a pre-check, or the
      branch taken contradicts the recorded venue-row
      availability. Record the failure and do not mark
      the record READY.
  - ac_id: TASK-FTA-001-AC-06
    description: >-
      Negative fixture proves the UNRECONCILED fallback on a
      deliberately unreconcilable case; clean-trade-only
      reconciliation never proves the fallback.
    given: >-
      DEP-FTA-001A supplies a negative unreconciled ledger
      fixture (a ledger row with a mismatched or missing orderId)
      through the isolated --append-test-fixture flag.
    when: >-
      The fixture is reconciled through the scorecard route.
    then: >-
      The fixture prints UNRECONCILED on every field, and the
      scorecard shows field-level labels including at least one
      deliberately UNRECONCILED field.
    measurable_assertion: >-
      DEP-FTA-001A prints UNRECONCILED on every field. The
      scorecard evidence is raw timestamped venue JSON with
      field-level labels, including at least one deliberately
      UNRECONCILED field. No ledger math is silently substituted
      for the fixture.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Any fixture field prints a ledger-derived value instead of
      UNRECONCILED, or the scorecard evidence lacks raw
      timestamped venue JSON or field-level labels. Record the
      failure and do not mark the record READY.

# Dependencies
dependencies:
  - id: TASK-STR-126
    owning_lane: STRATEX
    service_resource: >-
      STR-126 canonical venue-reconciliation module, imported by
      FTA-001; no second reconciler is built.
    required_state: HARD_DEPENDENCY
    exact_prerequisite: >-
      STR-126 must be filed and available before FTA-001
      execution. FTA-001 imports STR-126's canonical
      reconciliation module; there is no second reconciler.
      STR-126 runs first in the ratified sequence.
    independence: >-
      Shared machinery, separate deliverables. FTA-001 does not
      implement STR-126 and does not change its reconciliation
      design.
  - id: TASK-DEP-FTA-001A
    owning_lane: STRATEX
    service_resource: >-
      Negative unreconciled ledger fixture with isolated
      --append-test-fixture flag; prints UNRECONCILED on every
      field (1h).
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: >-
      The companion negative fixture must be available to prove
      the UNRECONCILED fallback on a deliberately unreconcilable
      case.
    independence: >-
      The fixture is a DEP companion and does not independently
      implement the scorecard or the reconciler.
  - id: TASK-DEP-FTA-001B
    owning_lane: STRATEX
    service_resource: >-
      Isolated canary round-trip helper, used in Branch B when
      the smoke trade's venue rows have been pruned (2h,
      conditional).
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: >-
      The companion canary helper must be available in Branch B
      to run one fresh isolated canary round-trip proving 1:1
      reconciliation.
    independence: >-
      The helper is a DEP companion and does not independently
      implement the scorecard or the reconciler.

dependency_status: >-
  The pack's printed execution order FTA-001 → FTA-002 → FTA-003
  is SUPERSEDED. The ratified sequence is FTA-003 parallel
  STR-126 → FTA-001 → FTA-002 (sfta5-a, sfta2-a). STR-126 is a
  HARD dependency of FTA-001: FTA-001 imports STR-126's
  reconciler and there is no second reconciler. FTA-001 runs
  after STR-126. FTA-002 runs after FTA-003. TASK-DEP-FTA-001A
  and TASK-DEP-FTA-001B file with FTA-001 as DEP companions.

# Live-proof route: all 13 TASK-STANDARD-v1 keys.
live_proof_route:
  proof_route_id: TASK-FTA-001
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    Stratex ensemble (decl_0044) weekly venue-reconciled
    scorecard on Stratex-Server, importing STR-126's canonical
    reconciliation module.
  target_environment: >-
    Stratex-Server live-service runtime with the Binance demo
    environment. The route must not use real-money execution.
    Alert destination, where used, is EXECUTION-ONLY.
  entrypoint: >-
    Stratex-Server scorecard entrypoint for the weekly
    venue-reconciled scorecard route. The exact executable
    command or API path is BLOCKED_SOURCE; it is not enumerated
    in the supplied source summary or in sfta1-a..sfta6-a.
    It must be supplied from verified design material before
    the route is considered READY.
  trigger: >-
    Weekly scorecard generation (Mon 00:15 UTC proposed; schedule
    approval remains BLOCKED_SOURCE). Before the first report,
    run the smoke-trade pre-check on venue-history availability
    (Branch A / Branch B). Then generate the weekly scorecard
    through STR-126's reconciler.
  input_fixture: >-
    Existing smoke trade and its venue rows; DEP-FTA-001A
    negative unreconciled ledger fixture; DEP-FTA-001B isolated
    canary round-trip helper in Branch B; STR-126 canonical
    reconciliation module; raw timestamped venue JSON.
  expected_observable_result: >-
    Branch A: the smoke trade fully reconciles (order ID, fills,
    prices, commission, funding, venue PnL, ledger IDs). Branch B:
    the smoke trade prints UNRECONCILED, never ledger-substituted,
    and one fresh isolated canary round-trip proves 1:1
    reconciliation. The negative fixture prints UNRECONCILED on
    every field. The weekly scorecard labels every field, groups
    lifecycles (partials = one trade), computes win/loss
    net-of-costs and max drawdown from a venue equity curve, and
    prints INSUFFICIENT_SAMPLE below 100 fully closed
    venue-reconciled trades of one unchanged version. No
    100-trade comparison is performed in FTA-001.
  verification_method: >-
    Pre-check the smoke trade's venue rows and record Branch A or
    Branch B; in Branch B run one fresh isolated canary round-trip
    and verify 1:1 reconciliation. Reconcile every scorecard
    figure against raw timestamped venue JSON with field-level
    source labels. Run the DEP-FTA-001A negative fixture and verify
    UNRECONCILED on every field, including at least one
    deliberately UNRECONCILED field on the scorecard. Verify
    lifecycle grouping, net-of-costs win/loss, venue-equity-curve
    drawdown, epoch discipline and INSUFFICIENT_SAMPLE below 100.
    Verify no 100-trade comparison is performed in FTA-001.
  evidence_destination: >-
    TASK-FTA-001 execution evidence bundle containing the
    smoke-trade pre-check, Branch A or Branch B evidence, canary
    round-trip evidence where applicable, negative-fixture
    evidence, raw timestamped venue JSON with field-level labels,
    and the weekly scorecard report.
  safety_constraints: >-
    Stratex-Server and Binance demo only. No figure sourced from
    the ledger alone as proof. Unreconciled values print
    UNRECONCILED — never zero, never ledger-filled. Backtest
    numbers are BACKTEST_REFERENCE only. No performance verdict
    below 100 fully closed venue-reconciled trades of one
    unchanged version. No second reconciler. No 100-trade
    comparison in FTA-001.
  cleanup_procedure: >-
    The post-report teardown and final-state procedure are
    BLOCKED_SOURCE where the filed record marked them so; no
    teardown mechanism is invented. If any figure cannot be
    venue-reconciled, preserve the evidence and print
    UNRECONCILED for the affected field. A version/config change
    starts a new epoch; do not carry a verdict across an epoch
    change.

# Filing conditions — references to the filed checklist.
filing_conditions:
  C1: >-
    The original FTA-001 YAML is SOURCE_NOT_RECOVERABLE.
    This record is new work re-authored from the Dec-4 design
    sources, not a recovered original.
  C2: >-
    TASK-STANDARD-v1 fields, lineage, ownership, sizing,
    acceptance criteria, 13-key live-proof route, rollback
    and five-key evidence contract are represented. Historical
    source state and evidence remain null under coordinator
    dispositions.
  C3: >-
    Uses the resized 5h band M sizing and the HARD STR-126
    dependency (imports STR-126's reconciler; no second
    reconciler). The ratified sequence FTA-003 parallel STR-126
    → FTA-001 → FTA-002 supersedes the pack's printed order.
  C4: >-
    Independent Law 8/gate review is required before pool
    admission. Gemini 2 gate (sfta6-a) found all nine FTA
    records READY with no REVISE, but remaining FTA-BS
    blockers and the ensemble version + config manifest
    (BLOCKED_SOURCE retrieval) still require resolution
    before filing.
  C5: >-
    Source gaps are explicitly registered. The smoke-trade
    pre-check, Branch A/B handling, negative fixture and
    INSUFFICIENT_SAMPLE discipline are resolved by sfta3-a
    and sfta4-a. Deployment identity, spec, backtest artifact,
    violation list contents, schedule/recipient approvals and
    executable entrypoint remain BLOCKED_SOURCE.
  C6: >-
    No unsupported numeric thresholds, time intervals or
    credential values have been invented. The 7–30 day pruning
    window, the 100-trade verdict threshold and the Mon 00:15
    UTC proposed cadence are retained as supplied.
  C7: >-
    TASK-DEP-FTA-001A (1h) and TASK-DEP-FTA-001B (2h,
    conditional) are required DEP companions. The 100-trade
    comparison belongs to TASK-FTA-001-M100 and is excluded
    from FTA-001.
  C8: >-
    Filing requires the named single filer, backup-first
    procedure, YAML validation, sections_index update and
    span-hash verification under the approved filing procedure.

# Lifecycle and evidence
status: DRAFT
claimable: false
implemented: false
tested: false
merged: false
deployed: false
production_verified: false

evidence:
  merged_commit_sha: EVIDENCE-PENDING
  ci_run_url: EVIDENCE-PENDING
  deploy_proof: EVIDENCE-PENDING
  live_behavioral_probe: EVIDENCE-PENDING
  independent_verdict: EVIDENCE-PENDING

End of TASK-FTA-001 record.
