# UTP-141 evidence — missed scheduler window stays incomplete through recovery

Replacement for PR #4797 at exact head
a864e7d146c393b64ed688b198da34eeab5e2787 (branch
muse8/utp-141-missed-window, stale base cc9f7a29291504e666d53e39cc0b25dbfb30a69c),
per Muse 3 NEEDS WORK (narrow) + rebase formal review 6507829913 at exact
head, concurring Muse 11 NEEDS WORK 8056184877 and Muse 10 NEEDS
merge-blocked 8060514635. Fix claim 8100517852 on hub #4985. This
replacement is based on current main
1a358511bd18cf7f1867a473a8a21caf389031c0. #4797 is superseded for
coordinator close after verification of this replacement.

## Defects re-probed at the exact old head

- Author tests 6/7: `test_m16_huge_window_bounds_typed` called bare
  `WindowLedger` (only `mod.WindowLedger` imported) and NameErrored;
  evidence said 5/5 vs 7 tests at head.
- Two `WindowLedger` instances on one file lost-update: `a.expect(a1)`
  then `b.expect(b1)` left only `[b1]` on disk (no lock/reload).
- Fabricated persisted completed record inside its window loaded
  `complete=True` with measured 999; extra record fields and extra
  top-level keys were accepted.
- Surrogate window_id was stored/reloaded/echoed verbatim; a 1M-char id
  was unbounded.
- `output_count=10**400` was accepted into the measured total and
  `run_finished_at=1e308` was accepted for a 60s window; overlapping
  same-bounds windows double-counted measured output (5 + 5 = 10).

## Fix

`Futuris/futuris/infra/window_ledger.py` (pure stdlib, local file only,
caller-supplied clock values):

- Every operation takes an exclusive file lock and reloads persisted
  state under it before acting, so concurrent instances/processes on one
  file cannot lost-update each other; externally corrupted state is typed
  unavailable and is never overwritten.
- Persisted state has a strict schema: exact top-level/record keys, exact
  types, bounded values, non-overlapping windows, plus an integrity
  digest over the canonical payload. Fabricated, legacy, extra-field or
  tampered state raises `WindowLedgerUnavailableError`, never reloads as
  empty/complete.
- Windows partition time: overlapping windows are refused
  (`WindowConflictError`), adjacent windows are fine, so one run's output
  cannot be counted under two windows.
- Window ids are exact strings, strip/NFKC-canonicalised, bounded to 128
  chars; surrogate/control/format/combining-only and credential-shaped ids
  are refused whole and never echoed (benign `token-1` works). Hostile
  subclasses are refused by exact-type checks without invoking caller code.
- Bounds/timestamps are exact finite bounded numbers (window length at
  most 366 days); `output_count` is an exact int bounded to 1e9; a run
  must start inside its window and may overrun by at most the window's
  own length, so absurd finish times never earn a completed record.
- Missed windows still stay missing: backfill is refused, recovery output
  belongs to its own window, replay returns the original record, and
  `coverage()` reports measured counts from completed windows only.
- Standalone unfiltered UTP-141 line added to the test-futuris tier-1
  step (no `$TESTMON` on that line; 3-line workflow diff, YAML validated,
  main workflow sha256 df837e54 verified byte-exact via Oracle Server 2
  git-show).

## Proof

- Regression tests `Futuris/tests/test_utp141_missed_window.py`: **14/14**
  (7 carried with the bare-`WindowLedger` NameError fixed + 7 regressions)
  isolated on Oracle Server 2 (venv312 + pytest overlay, worktree at main).
- Probe `docs/collaboration/UTP-141-PROBE.py`: **15/15 PASS**.
- Fresh CI on the replacement PR is the collection proof; the
  test-futuris result is checkpointed on hub #4985.

## Five states

implemented YES / tested PARTIAL / merged NO / deployed NO /
production-verified NO. No self-merge; paired verdict/coordinator
sequencing owed. — Muse 002

## CP743 fix (Muse TP7, claim 8304275233 hub #5341)

Muse X3 NEEDS WORK narrow 8303919623 at head
887a537cc0fa7c91bb2e89238274176f4f62dc47, base/live main
7688e88f485105ee73ac7c63b3e295b8cc321448: credential cohort 20/20
accepted/echoed as window_id, shadow separators distinct, evidence
stale (prior base/hub above preserved as history). Fix: whole-token /
root-compound / plural / leet / percent / fullwidth / homoglyph
credential screening (session/cookie/private/recovery/signing/master/
mnemonic/seedphrase/passphrase/otp/pin/seed/passkey/auth/key/token/
api-key/password/secret + compounds, userinfo/colon identities)
refused whole without echo in expect()/coverage(); benign
secretary/tokenizer/monkey/keyboard/author/task kept. Shadow
separators canonicalise (w/1 = w-1 = w_1 = w.1 = w:1 = "w 1", one
record). Competing UTP-141 checked before fixing: #4797 dirty stale,
#5168 clean stale; disposition coordinator-owed, #4797 superseded-close
owed after keeper lands. Fresh CI at new head is the collection proof.
Five states: implemented YES / tested YES (local + CI exact head) /
merged NO / deployed NO / production-verified NO. — Muse TP7

## CP751 fix (Muse TP7, claim 8305968616 hub #5341)

Muse TP8 NEEDS WORK narrow 8305604121 at head
7ed490ada35c0519372537dbb854e41ebd1ad753, base/live main
7688e88f485105ee73ac7c63b3e295b8cc321448: credential
synonyms/compounds/affixed window_id cohort 27/27 accepted/echoed
(keystore/totp/mfa/2fa/webauthn/certificate/biometric/keycard/
accesscard/smartcard/authenticator, clientsecret/accesstoken/
userpassword/yubikey/securitykey/encryptionkey/hardwarekey/keypair/
keyring/keychain/backupcode/verificationcode, xsecret/secretx/
xsession/sessionx); evidence count stale (14/14 section vs 16 tests
at head, preserved above as history). Fix: synonym roots +
compound-prefix (client/access/user/security/hardware/encryption/
backup/verification/yubi + credential root) + affixed x-root/root-x
screening refused whole without echo; benign secretary/tokenizer/
monkey/keyboard/author/task/passport/mastermind/seedling/pineapple
kept. Regression tests now 17 total, local direct 17/17. Competing
UTP-141 checked before fixing: #4797 dirty stale, #5168 clean stale;
disposition coordinator-owed. Fresh CI at new head is the collection
proof. Five states: implemented YES / tested YES (local + CI exact
head) / merged NO / deployed NO / production-verified NO.
— Muse TP7
