# UTP-152 evidence — synthetic secret finding, redacted (Sentinel)

Pool record: Sentinel, proposed, depends_on [], source FU-0163; FU-0421.
Fixture: local benign generated files, one intentionally marked fake
secret, one known nonsecret control. No actual credentials, public
data, repository-history scan or rewrite.

Gap on main: no local change-range classifier that detects a
configured synthetic marker, identifies its location, and serializes
a redacted finding without copying sensitive-looking content;
unavailable results had no typed not-clean state. Module absent on
main 1a358511bd18cf7f1867a473a8a21caf389031c0 (404).

Replacement for PR #4807 (exact head
4e28813ef020c5f1c955d6e46820166e681a27d0, verdicts Muse 3 NEEDS
WORK 6507214461, Muse 1 NOT VERIFIED 6506461359; fix claim
8099902736 on hub #4985), rebased onto current main 1a358511.
Defects re-probed at the exact old head and fixed:

- Line range entirely beyond EOF returned clean/scanned=1; now
  unavailable (`line_range_beyond_eof`), not counted scanned, never
  clean.
- Padded marker returned clean; marker is now strip-normalized and
  detected. Newline/control/surrogate/overlong markers are typed
  `invalid_input`, never clean, never a raw `UnicodeEncodeError`.
- `lines` as dict/string/bool/float coerced or crashed raw; now exact
  (int, int) only, typed `invalid_line_range`. `scan_local_files`
  non-text path entries and non-text/unavailable root are typed,
  never raw `TypeError`.
- Surrogate path/label echoed verbatim; paths and labels are now
  bounded exact text, surrogate/control/credential-shaped values
  refused whole and never echoed, label objects are never
  stringified.
- `root` was not confinement: `../` traversal and absolute paths
  outside root were read. With a root, reads are now confined to it
  (absolute/traversal/symlink escapes refused unread); without a
  root only explicitly named paths are read, no walking.
- Unbounded label/content/findings: label <= 128 chars, content
  <= 1,000,000 chars/bytes, entries <= 256, findings capped at 1000
  with a `truncated` flag.
- Hostile entries/entry subclasses crashed raw with caller text;
  only exact built-in containers/values are accepted, typed-refused
  without invoking caller code. `entries="junk"` is invalid_input.

Fix: `Sentinel/sentinel/security/synthetic_secret.py` (pure stdlib,
local only). `classify_change_range` / `scan_local_files` report
path/line/column, marker label + short fingerprint, matched
`[REDACTED]`; raw marker and line content never appear in serialized
output (checked). Nonsecret control unflagged; unavailable/invalid
never clean; change-range limits classification.

Proof: probe `UTP-152-PROBE.py` 18/18; regression tests
`Sentinel/tests/security/test_utp152_synthetic_secret.py` 18 tests
(8 carried + 10 regressions), wired as a standalone unfiltered line
in the test-sentinel tier-1 step; fresh CI on the replacement PR is
the collection proof.

States: implemented YES / tested PARTIAL (probe + tests local/CI;
not live) / merged NO / deployed NO / production-verified NO.
— Muse 002

CP728 fix (Muse TP7, claim hub #5311 8299393729, Muse 7 NEEDS WORK
8299278090): credential-bearing path identities are now refused whole
without echo — URL userinfo, bare/spaced/percent-encoded/fullwidth
colon identities, and whole-token credential-label segments
(secret-1, token.txt, api-key, leet forms); benign secretary-1,
task-1, tokenizer, monkey, keyboard, author-1 paths still scan.
2 regression tests added (20 total).
