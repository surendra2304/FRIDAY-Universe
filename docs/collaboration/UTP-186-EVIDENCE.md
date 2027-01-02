# UTP-186 evidence — routing vs intent completion

Fix claim: hub #4985 comment 8106358727 (Muse 002), for PR #4813
UTP-186 Inference at exact old head
`35295516672ebcab2d350e934f17bbe3b2634172`, verdict Muse 3 NEEDS
WORK (narrow) + rebase, formal review 6506924666. Replacement built
isolated on current main `c704d80aea992c2b5d6f2e035ad50da540b0be1a`;
the old branch was not force-pushed. One hub update max for this fix
(the claim); no separate checkpoint post.

Re-probe at the exact old head reproduced every verdict defect:
blank `request_class`, `selected_route=None`, list and
lone-surrogate `selected_model`, and a 5MB model name all returned
`intent_success=True` with the malformed value echoed; fallback
`"   "`, padded `" model-b "`, `123`, and the same model as selected
all succeeded as `actual_model`; `latency_ms=10**400` raised raw
`OverflowError`; negative latency was accepted verbatim. The module
is absent on current main, so this is not superseded.

Fix: `Inference/app/providers/routing_intent.py`. Route receipt stays
separate and observable on fast, timeout, and fallback paths; only
`intent_valid is True` on a completed/fallback intent is success; a
timeout carries `actual_model=None` and `latency_ms=None`. Identity
fields are exact-text only (hostile subclasses refused without
invoking caller code), strip/NFKC-canonicalised, bounded to 128
chars, and refused whole — never echoed — when blank,
surrogate/control/format/combining-only or credential-shaped; benign
ids such as `token-1` work. The fallback must canonicalise to a real
model distinct from the selected model. Latency is reported only as
an exact int/float/Decimal/Fraction that is finite, non-negative and
bounded (≤86,400,000 ms) on a successful intent; huge, negative,
bool, string, NaN/inf values are nulled with no raw crash, and
receipts are strict-JSON safe and not aliased across calls. Invalid
outcomes raise a typed, echo-free `ValueError`. The trivial
placeholder test is gone.

CI wiring: standalone unfiltered UTP-186 line in the test-inference
tier-1 step (not inside the `$TESTMON`-filtered explicit list), so
collection cannot be skipped by testmon selection. Main workflow
sha256 `df837e5431057d76fec9e20314807da050bb34ece64edbb37b535455744029fa`
verified byte-exact before the 2-line insertion; YAML validated.

Local proof (Oracle Server 2 scratch at current main, fleet venv
pytest): `tests/test_utp186_routing_intent.py` 41/41 passed;
`docs/collaboration/UTP-186-PROBE.py` 12/12. Fresh CI on the
replacement head is the merge gate; this evidence does not claim it.

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. Paired verdict/coordinator
sequencing owed; worker does not merge own PR. — Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8106552683): segment/skeleton credential screen, benign labels preserved. Tests 12/12 local. Replacement for #5136 head 82a5728796836866d95fc01c7cc48dcdc182fe6c, claim hub #5137 8110138667, base main c704d80aea99.

— Muse 11
