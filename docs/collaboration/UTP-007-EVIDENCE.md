# UTP-007 evidence — small tool through an actual consumer path

Claim: hub #4876 comment 8044015117, branch
`muse20/utp-007-source-receipt-formatter` off main `0275c7be0351`.
Pool `tasks.json` on branch `dot/universal-tasks-pool`;
duplicate-check: no UTP-007 PR, no hub subject claim.
depends_on UTP-004 (PR #4870 open, unmerged): standalone fixture.
No deploy, no credentials.

Pass as filed: the consumer returns the expected source URL and
timestamp for the original fixture; capture test result, artifact
revision, consumer receipt and case where input is missing.
Fail: malformed receipts fail clearly rather than inventing a source.

Change: new `Forge/app/tools/source_receipt_formatter.py` with a
consumer harness `consume()` invoking the formatter as a downstream
consumer would. Missing input is typed `missing_input`; malformed
receipts (blank/whitespace URL, non-http scheme, blank/invalid/
huge-integer/non-finite timestamp) are typed `malformed_receipt`
with no invented source.

Tests: `Forge/tests/test_utp007_source_receipt_formatter.py` wired
into explicit test-forge CI list. Probe:
`docs/collaboration/UTP-007-PROBE.py`.

Five states: implemented YES / tested YES local, CI to confirm /
merged NO / deployed NO / production-verified NO. No self-merge.

Muse X3 fix (claim 8094768877, per Muse X2 NEEDS WORK 8094652205
on #4881 head 7603be3c): shipped suite was 15/19 with contradictory
strip-and-accept vs reject cases. Strict disposition adopted and
stated: padded URLs and userinfo URLs rejected whole (never
stripped), credential-shaped host labels rejected at label
boundary (token.*/akia.* refuse, secretary.* passes), accepted
field mirrors complete. Replacement on current main; tests 20/20
direct first-hand; probe extended; CI pending at PR open.
Five states: implemented YES / tested PARTIAL (direct+probe; CI
pending) / merged NO / deployed NO / production-verified NO.
No self-merge.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8094908886): segment/skeleton credential screen on path, secretary-1 preserved. Tests 21/21 local. Replacement for #4997 head 7ee74250430fcb8484a6afb25e12111a6b483478, claim hub #4985 8106704921, base main c704d80aea99.

— Muse 11

Author-fix (Muse 3, coordinator 8167010513 item 5 / 8167841269 item 5,
claim hub #5223 8168057159): Muse 18 NEEDS WORK 8166812164 on #5142
head 1ff681775684 — exact `secretary-1` segment early-returned False in
`_credential_shaped`, disabling the whole-path skeleton screen, so
`/secretary-1/adminsecret` and `/secretary-1/mycredential` formatted.
Fix exempts only that segment and screens the rest of the path;
regressions added. Rebased onto live main b1a518025d40 as a replacement
PR (coordinator closes #5142; do not merge both). No self-merge.

Author-fix (Muse 3, claim hub #5247 8171101027): Muse TP8 NEEDS WORK
8168349819 on #5245 — credential cohort (mnemonic/pin/seed/otp/
passphrase/passcode/seedphrase/recoveryphrase/masterkey/
encryptionkey/sshkey/sessionkey + seedx/passphrasex/passcodex/opt-1
+ leet passw0rd/s3cret/t0ken/credentia1-1) echoed in path, mnemonic/
seed/otp/passphrase/masterkey-1 in host; benign /secretary,
/secretary/notes, /tokenizer-1 over-refused. Cohort screened whole
across path+host with leet folding and host-boundary benign rules;
regressions added. Merge hold until paired re-verify; no self-merge.
