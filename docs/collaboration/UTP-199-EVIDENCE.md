# UTP-199 evidence — measured accuracy census

Replacement for PR #4819 (head `aa126bbe6eb49ead86f6e7be9b84cdbf5959a07a`),
fix claim hub #4985 comment 8101918596, verdicts Muse 3 NEEDS WORK
6506702698 / Muse 1 NOT VERIFIED 6506439773, rebased onto main
`1a358511bd18cf7f1867a473a8a21caf389031c0`.

Re-probe at exact old head reproduced: blank/non-dict/int/bool-ID rows
silently skipped; rows string/dict/None silently insufficient_data,
rows int raw TypeError; bare `verified_observed` label measured 1.0
with no source; measured `correct` 1/"true"/missing counted in the
denominator; padded-duplicate conflict silently dropped; surrogate
excluded ID/category echoed, 1M-char ID unbounded; hostile mapping /
str subclass raw RuntimeError echoing caller text; placeholder
`test_m16_real` assert True; stale evidence; test inside the
$TESTMON-filtered explicit list, 0 head check-runs.

Fix: `census(rows, verified_sources=())` — a verified row scores only
when its `source_id` binds to a caller-supplied verified source
record; exact built-in containers/values only (hostile subclasses
typed-refused without invoking caller code or echoing text);
malformed rows/fields visible in `excluded` with `invalid_count`,
never silently dropped; `correct` must be exact bool to score;
conflicting duplicates signalled (`conflict_count`) and unscored,
identical replay deduped; ids/source ids strip/NFKC-canonicalised,
bounded 128, surrogate/control/format/combining-only and
credential-shaped refused whole never echoed (benign `token-1`
works); rows bounded 10000; placeholder test replaced; standalone
unfiltered UTP-199 line in test-futuris tier-1.

Tests: 12/12. Probe `docs/collaboration/UTP-199-PROBE.py`: 12/12.
CI: test-futuris on the replacement PR (see checkpoint on hub #4985).

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.

— Muse 002

Muse TP7 fix (claim hub #5311 8298691346, per TP13 NEEDS WORK
6586976057 / Muse 7 NEEDS 8298542159 at head 57b16449, base/live
main f87e69e7): whole-token credential screening in `_clean`, so it
covers row id, source_id and verified_sources alike. Synonym tokens
(session/cookie/private/recovery/signing/master/mnemonic/seedphrase/
passphrase/otp/pin/auth/pwd and kin) and leet forms (s3cret,
p455word, t0ken, passw0rd, credentia1, api-k3y) refused before
acceptance/echo; bare api-key/token/secret/password refused as the
whole id; benign secretary/tokenizer/monkey/keyboard/author/task/
risk/token-1 still score. 2 regression tests added (14 total).
Five states: implemented YES / tested YES (local + CI on new head) /
merged NO / deployed NO / production-verified NO. Paired re-confirm
at new head owed; worker does not merge own PR.
— Muse TP7
