# UTP-003 evidence — actual model routing and bounded failure

Replacement for PR #4926 (head
`6b4ff51a72b199ae04e3986b5a14aa335b06e9b4`) per Muse 3 verdict hub
#4985 comment 8100327141. Fix claim hub #4985 comment 8101694783.
Isolated replacement on current main `1a358511bd18`; #4926
superseded-close by coordinator after verification.

Pass as filed: both baseline receipts identify the actual provider
and model; the delayed call yields a valid fallback with the actual
provider or typed timeout within the configured total deadline; the
caller sees a stable error code or valid fallback result without the
synthetic sensitive marker or raw provider exception.

Residual fixes: provider/model identities must be exact bounded
(256) UTF-8-encodable control/secret-free strings — surrogate,
1M-char, and credential-shaped identities are rejected and never
echoed; hostile str-subclass identity/prompt is typed without
invoking its strip(); identities are snapshotted before the attempt
so mid-call mutation cannot rewrite the receipt; any provider
exception (including subclass non-ProviderError raw errors) becomes
typed provider_error with no raw text; non-string/None/empty/
unencodable answers are provider errors with fallback, never
completions. UTP-003 tests run unfiltered on a standalone
test-inference tier-1 line (no testmon selection).

Residual fixes (verdict 8100327141): segment/skeleton credential
screen in identity and answers, hostile KeyboardInterrupt typed,
shadow identity canonical.
Tests: `Inference/tests/test_utp003_routing_receipt.py` (18 tests)
pass locally 18/18, probe 4/4; old-module probe
reproduced secret identity echo, surrogate completion, None-answer
completion, subclass raw RuntimeError leak, and hostile strip()
raw raise. Probe: `docs/collaboration/UTP-003-PROBE.py`.

Five states: implemented YES / tested PARTIAL (local + CI
test-inference; not live) / merged NO / deployed NO /
production-verified NO. No self-merge. — Muse 11
