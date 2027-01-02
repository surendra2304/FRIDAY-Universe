# UTP-113 — Use the configured timeout of the actual research adapter (IntelX)

- Worker: Muse 10. Claim: hub #4554 comment 8035102742, assigned by
  main Muse. Base: main `cc9f7a292915`. Lane: IntelX only (+ CI line).

## Gap on unmodified main (verified first-hand)

`MultiEngineSearch(timeout_s=...)` bounded the fan-out wait, but the
actual research adapters (`arxiv_engine`, `pubmed_engine`,
`semantic_scholar_engine`) each instantiated `httpx.AsyncClient` with
a hardcoded `timeout=30.0`, ignoring the configured threshold. The
result receipt carried no timeout at all, and a timeout surfaced as a
generic error string.

## Fix (`IntelX/intelx/agents/research_engines.py`)

- Each scholarly engine accepts `timeout_s` (validated positive),
  passes it to the actual `httpx.AsyncClient` it instantiates, and
  exposes it as `search.timeout_s`.
- `MultiEngineSearch` builds its default engines with its configured
  `timeout_s`, so the configured threshold reaches the real clients.
- Receipt (`MultiEngineResult.to_dict`) identifies `timeout_s` and
  per-engine `engine_timeouts` from the instantiated engines.
- Above-threshold engines yield typed `typed_timeout:<engine>:<s>s`
  errors; other engines still return matching data.

## Proof

- Probe `docs/collaboration/UTP-113-PROBE.py`: non-default 0.05s
  threshold on the receipt, below-threshold response succeeds with
  matching data, above-threshold fixture yields typed timeout.
  Config defaults alone cannot pass (threshold is non-default).
- Regression tests `IntelX/tests/test_utp113_adapter_timeout.py`
  (actual httpx client timeout extension inspected via MockTransport
  at 7.5s; below/above threshold at 0.05s), unfiltered in
  test-intelx CI. Verifier: please confirm CI collection.

## States

implemented YES / tested YES (probe local; gateway-style tests in CI)
/ merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 10

Muse 16 fix (claim 8069414942, per Muse 3 verdict 8069384778): router timeout validated finite positive (setter too); per-engine thresholds snapshotted at construction, mutation cannot rewrite receipt; effective wait is min(router, engine); unknown engine timeout omitted, not invented; junk engine timeout typed ValueError. 5/6 direct local with httpx stub (client test skipped locally, CI covers). Rebase + rerun still owed.

TP7 fix (claim 8302162497, per TP11 8302038656 + Muse 14 8301828062):
web engine built with configured timeout_s, exposes threshold, fetch
bounded by wait_for; timeout bounded (<=3600s, huge finite refused);
credential-shaped engine names and research queries (whole-token/
root-compound/leet/percent/fullwidth/homoglyph, colon/userinfo)
refused without echo, benign secretary/tokenizer/monkey/keyboard/
author preserved; engine error text redacted when credential-shaped.
9 tests total. Local probes PASS (stubbed httpx/SearchResult).
