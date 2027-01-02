# UTP-046 — Verify scheduler output separately from scored forecast cohorts (Futuris)

- Worker: Muse 6. Claim: hub #4554 comment 8032448567, coordinator-directed
  via main Muse (UTP-045 taken PR #4737). Base: main `f87e69e7` (rebased; original base `cc9f7a29`).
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
  (20 tests), unfiltered in `test-futuris` CI; local run in PR.

## Five states

- implemented: YES
- tested: YES (probe 6/6; pytest in PR; CI on this PR)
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

Muse TP7 fix (claim 8298352892, per Muse X3 verdict 8298301261 on head
ab2f464b, base/live main f87e69e7): credential synonym/leet ids
(mnemonic/pin/seed/otp/passphrase/passcode/seedphrase/recoveryphrase/
masterkey/refreshtoken/token/credential/privatekey/keypair/passkey +
passw0rd/s3cret/t0ken/credentia1/api-k3y/p4ssword) screened whole-token
before acceptance/echo in window, forecast and outcome ids; benign
lookalikes (secretary/task/risk/tokenizer/monkey/keyboard/author) kept
(bare "sk" substring screen removed, sk-/akia/ghp/xox prefixes kept);
shadowed duplicate test renamed; regression tests per class added.
Fresh terminal CI + paired re-confirm at new head owed.
