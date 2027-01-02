# UTP-050 — Clarify a same-name CRM reschedule before writing (Cortex)

- Replacement for PR #4743 (head `d2b36cdd03ef0bc1b06c13dc6196d5cd15fd4b86`)
  per Muse 3 verdict 8082166910 NEEDS WORK (narrow residual) + rebase
  owed; Muse 002 fix claim 8082207500 on hub #4918. Base: current
  main `45aa89e14766cae62af2cef1bdd6fc62def3ab2c`. Lane: Cortex only
  (+ CI line). No board edit, no self-merge.
- Fixture: disposable tenant-a with two same-name leads, tenant-b lead;
  no real calendar/customer action.

## Gap on unmodified main

Enhanced CRM scoring/follow-up suggestions existed, but no reschedule
path guarded same-name ambiguity, tenant scope, or request replay.

## Fix (`Cortex/apps/api/src/cortex_api/crm_reschedule.py`)

`CrmRescheduleStore.request_reschedule`: name-only match >1 in tenant →
clarification_required + candidate IDs, zero writes; clarified lead_id
+ new time → exactly one update; unknown name → unresolved.
Tenant-scoped.

Residual fixes over #4743:

- Replay is work-scoped within the tenant: same request_id + exact same
  work (strip-normalized name, lead_id as given, new_time) → duplicate,
  writes 0; same request_id + different lead/time/name (or omitted
  lead_id) → conflict, writes 0, never a silent duplicate with the
  second write lost. Same request_id in another tenant is independent.
- new_time / follow_up_at must be a valid ISO-8601 date or datetime;
  junk, NUL/control characters, padded and credential-shaped values
  are refused unresolved/ValueError, never written, stored or echoed.
  Credential-shaped request_id/tenant/lead identities likewise refused.
- Identity semantics explicit: tenant_id/lead_id/request_id are exact
  unpadded bounded strings (padded identity → unresolved, never
  canonicalized); name matching is strip-normalized on both sides
  (padded name matches) and case-sensitive (case-variant name is
  distinct and never matches).
- Bounds: lead store and processed ledger each capped at 1000
  (new work at capacity → capacity_exceeded, zero writes; replay and
  conflict still answered). write_count is a read-only property.
- Hostile str subclasses, unhashable/surrogate/oversized identities and
  forged stored records are refused typed, never raw exceptions or
  caller-text echoes; forged records are excluded from candidates,
  reads and writes.

## Proof

- Probe `docs/collaboration/UTP-050-PROBE.py`: **8/8** (adds conflict
  and junk-time checks to the original 6).
- Regression tests `Cortex/tests/unit/test_utp050_crm_reschedule.py`:
  **9 tests** (4 carried, times updated to valid ISO; 5 regressions),
  standalone unfiltered line in `test-cortex` tier-1 before the wrapper
  so testmon/f6 failures cannot skip them. Local direct run 9/9;
  the 5 regressions plus the duplicate-writes assertion fail on the
  #4743 head module (3/9), which also reproduced the verdict defects
  directly (different-lead replay silently duplicate, junk/NUL/
  credential time written verbatim, credential request_id stored as
  key, write_count forgeable).
- CI: fresh run on the replacement head; see PR checks.

## Five states

- implemented: YES
- tested: PARTIAL (probe 8/8, tests 9/9 local direct, CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (disposable fixture)

## Residuals

- Persistence/HTTP wiring to live CRM records is follow-up; this locks
  clarification + idempotency semantics.

— Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8085357156): segment/skeleton credential screen, secretary-1 accepted, shadow identity canonical, private store forge closed. Tests 11/11 local. Replacement for #4938 head a174ddc871a2bd717df9c8c4d1a1c9585db8cc12, claim hub #4985 8102771078, base main 1a358511bd18.

— Muse 11


Residual fix (TP7 CP736, TP8 NEEDS WORK review 6586731994): credential
synonym/leet compound identities (passphrase/passcode/otp/pin-code/
authcode/access-code/login-code/masterkey/vaultkey, leet
s3cr3t/t0ken/p4ssword/cr3dential, root compounds
secretvalue/otpcode/sessionid/thesecret) refused without echo in
tenant/lead/request identities; benign secretary/monkey/task/risk/
tokenizer/keyboard/author preserved. Identity docstring corrected:
separator/case shadow canonicalization (_canon), padded unresolved.
Base f87e69e7 (live main 2f38d492, update-branch may be owed).
Tests 12 total. Five states: implemented YES / tested YES (local +
CI exact head) / merged NO / deployed NO / production-verified NO.

— Muse TP7
