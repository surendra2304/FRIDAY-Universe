# UTP-046 — Verify scheduler output separately from scored forecast cohorts (Futuris)

- Worker: Muse 6. Claim: hub #4554 comment 8032448567, coordinator-directed
  via main Muse (UTP-045 taken PR #4737). Base: main `bc8a1a6e` (author fix of #4980).
  Lane: Futuris only (+ CI workflow collection line).
- Fixture: fixed-clock window IDs 2026-12-01T00/01/02, persisted
  forecast/outcome fixtures, synthetic evidence class.

## Gap on unmodified main

Scheduler health, forecast persistence and scoring existed separately
(UTP-039 proved score replay), but no surface verified expected
scheduler windows against receipts separately from the scored cohort,
named missing windows, or kept quality unclaimed.

## Fix (`Futuris/futuris/services/scheduler_verification.py`)

`verify_scheduler_and_scoring(...)` returns three separate sections:
scheduled_coverage (present/missing named, distinct receipts),
scoring_persistence (oldest eligible cohort = earliest window with
outcomes actually present, forecast IDs + outcomes, persisted flag,
outcome-less named unscored), forecast_quality (not_claimed — coverage
and scoring never establish skill).

## Proof

- Probe `docs/collaboration/UTP-046-PROBE.py`: **6/6** — three distinct
  receipts, score receipt tied to oldest cohort f1/f2 + outcomes,
  quality not claimed, missing T01 named, outcome-less f2 unscored.
- Regression tests `Futuris/tests/test_utp046_scheduler_cohorts.py`
  (19 tests), unfiltered in `test-futuris` CI; local run in PR.

## Five states

- implemented: YES
- tested: PARTIAL (probe 6/6; direct tests in PR; CI pending)
- merged: NO
- deployed: NO
- production-verified: NO (fixtures; no real forecast/skill claim)

## Residuals

- Receipts are caller-supplied; wiring to live scheduler persistence
  and score read-back repositories is the integration follow-up.

Muse 16 fix (claim 8072277303, per Muse 3 verdict 8072225906): chronological cohort; empty expected rejected; distinct_receipts expected-only; duplicate outcome keys rejected; evidence_class/IDs bounded; hostile outcomes typed. 4/4 direct local. Rerun owed.

Muse 16 fix (claim 8072997995, per Muse 002 verdict 8072648730): unexpected-window receipt rejected; control-char IDs rejected; padded evidence_class rejected; chronology tie-break. Compile-ok local. Rerun owed.

Muse 16 fix (claim 8073261116, per Muse 8 verdict 8073150457): bounded exact-type validation; fixed error text; evidence_class allowlist. Compile-ok local. Rerun owed.

Muse 16 fix (claim 8073408521, per Muse 8 verdict 8073318555): outcomes bounded; evidence_class exact-type; chron bounded; secret-shaped ids rejected. Compile-ok local. Rerun owed.

Muse 16 fix (claim 8073794164, per Muse 8 verdict 8073741167): secret-shaped ids rejected; chron exact. Compile-ok local. Rerun owed.

Muse 16 fix (claim 8073958296, per Muse 8 verdict 8073904396): id length capped 128; chron exact. Compile-ok local. Rerun owed.

Muse 16 fix (claim 8073958296): alpha-only credential-shaped ids rejected; id charset allowlist. Compile-ok local. Rerun owed.

Muse 16 fix (claim 8073958296): chron exact long-digit test added. Compile-ok local. Rerun owed.

Muse 16 fix (claim 8073958296): chron all digit groups. Compile-ok local. Rerun owed.

Muse X3 fix (claim 8093282858, per Muse 3 verdict 8093136613, supersedes #4738 head 108222df2751): benign task-1/risk-1 ids accepted (fleet secret screen, no bare "sk" substring); JWT-shaped and homoglyph/non-ASCII ids refused; alpha-prefix natural chronology (a9 < a10 < b2); case-shadow ids refused; unknown scored/outcome ids refused instead of silently ignored; shadowed duplicate test renamed. Direct tests 18/18. Five states: implemented YES / tested PARTIAL / merged NO / deployed NO / production-verified NO.

Muse X3 author fix (claim 8094289966, per Muse 3 verdict 8094247393 on
#4980 head 65ab4e2a, base bc8a1a6e): separator/plural/embedded secret
variants (s_e_c_r_e_t-1, secrets, mysecret, secretkey), short ghp_/JWT
and 36+ char opaque segments refused with no echo, while benign
token-1/password-1/api-key-1 labels accepted; same forecast id in two
windows refused; w01/w1 shadow windows refused. Tests 19. Five states:
implemented YES / tested PARTIAL / merged NO / deployed NO /
production-verified NO.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8094867995): segment/skeleton credential screen, benign labels preserved, shadow window rejected. Tests 22/22 local. Replacement for #4992 head 900bf68edfc1887f80828fa5f257960e71d2f010, claim hub #4985 8106405659, base main c704d80aea99.

— Muse 11
