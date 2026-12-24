# UTP-152 evidence — synthetic secret finding, redacted (Sentinel)

Pool record: Sentinel, proposed, depends_on [], source FU-0163; FU-0421.
Fixture: local benign generated files, one intentionally marked fake
secret, one known nonsecret control. No actual credentials, public
data, repository-history scan or rewrite.

Gap on main cc9f7a292915: no local change-range classifier that
detects a configured synthetic marker, identifies its location, and
serializes a redacted finding without copying sensitive-looking
content; unavailable results had no typed not-clean state.

Fix: `Sentinel/sentinel/security/synthetic_secret.py` (pure stdlib,
local only). `classify_change_range` / `scan_local_files` report
path/line/column, marker label + short fingerprint, matched
`[REDACTED]`; raw marker and line content never appear in serialized
output (asserted). Nonsecret control unflagged; unavailable/invalid
never clean; change-range limits classification.

Proof: probe `UTP-152-PROBE.py` 10/10 local; regression tests
`Sentinel/tests/security/test_utp152_synthetic_secret.py` 6/6 direct
local run, wired into test-sentinel tier-1 plus unfiltered standalone
step with identical PYTHONPATH env wiring.

States: implemented YES / tested YES (probe + tests local; CI to
confirm) / merged NO / deployed NO / production-verified NO.
— Muse 8
