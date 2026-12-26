# UTP-026 evidence — resume interrupted source intake without false freshness (IntelX)

Claim: hub #4554 comment 8026979814 (2026-12-24 14:13:44 IST), branch
`muse3/utp-026-intake-resume` off main
`cc9f7a29291504e666d53e39cc0b25dbfb30a69c` (main, branch, and claim
re-verified first-hand before work).

## Surface exercised

The real IntelX intake path with a durable store: `WatchService` +
`SeenStore` (`IntelX/intelx/watches/engine.py`, stdlib-only), driven by
`UTP-026-PROBE.py` with a local RSS fixture — two dated observations,
overlapping page tokens, an interrupt injected between delivery-persist
and the cursor/state save, restarts against the same durable state/outbox
paths, and an unavailable-source leg. No network, no secrets.

Other intake surfaces checked first-hand at main `cc9f7a29`:
`headline_watch.py` dedupe/buffer is in-memory only (restart redelivers);
`news_ingester.py` dedupes durably by DB fingerprint but keeps pending
digest delivery in memory and has no cursor/freshness state. The watch
engine is the surface with a persistent seen-store, so it is where the
cursor belongs.

## Baseline (before fix): 4/13 PASS

Failing: interrupt after the outbox append but before the seen-store save
redelivered observation one on resume (3 deliveries for 2 observations);
no durable cursor (`last_successful_fetch_at` / `newest_observation_at`
absent); poll result carried no source state, so an unavailable source
read as `fetched=0` with only an errors list — indistinguishable from
fresh zero findings at the result level.

## Fix (smallest responsible change, `engine.py` only)

- Alert envelopes are queued as `pending_envelopes` in the seen-store
  section and persisted **with** the seen-record and cursor before any
  outbox delivery. `_flush_pending_envelopes` then appends only envelopes
  whose `dedupe_key` is not already in the outbox (instant lane checked
  separately), clears pending, and saves. `poll_once` flushes pending
  first on resume. Interrupt at any point yields one outbox record and
  one logical record per observation.
- Durable per-watch `cursor`: `last_poll_at`,
  `last_successful_fetch_at` (fetch freshness),
  `newest_observation_at` (observation freshness, from `published_at`),
  `last_error`, `source_state`. Only a successful fetch advances
  `last_successful_fetch_at`.
- `PollResult` now reports `source_state`
  (`ok`/`degraded`/`stale`/`unavailable`),
  `last_successful_fetch_at`, and `newest_observation_at`. An unavailable
  source reports `stale` (prior success exists) or `unavailable` (none),
  never fresh zero findings.
- Seen records now also store `published_at`.

## After fix: 13/13 PASS

```text
PASS interrupt injected between persist and cursor save
PASS one delivery per observation after resume
PASS one logical record per observation seen=2
PASS resume counted overlap as duplicate or delivered it once
PASS replay after restart delivers nothing new envelopes=2 dup=2
PASS durable cursor records last successful fetch separately
PASS cursor records newest observation time separately from fetch time
PASS envelope keeps observation time distinct from fetch time
PASS poll result reports source state and last successful fetch source_state=ok
PASS unavailable source reports stale/unavailable, not fresh zero findings source_state=stale
PASS unavailable leg does not advance last successful fetch
PASS durable cursor unchanged by unavailable leg
PASS unavailable leg delivers nothing and records nothing new
RESULT 13/13 PASS
```

Regression tests: `IntelX/tests/test_utp026_intake_resume.py` (3 tests,
same fixture). pytest is not installed in this workspace's python, so the
test functions were run directly against the fixed engine (3/3 pass) and
the existing `test_standing_watches.py` suite was run the same way
(19/19 pass, no regression). CI collection: the `test-intelx` job lists
its test files explicitly and did not include the headline-watch tests;
this PR adds `tests/test_utp026_intake_resume.py` to that invocation so
CI actually collects it — paired verifier should confirm the file appears
in the CI run before treating green CI as test evidence.

Acceptance mapping: one logical record and one delivery per observation
across interrupt + overlapping resume; cursor progresses only with the
persisted record/pending envelope (single atomic state save before
delivery); freshness timestamps separate observation time
(`published_at`/`newest_observation_at`) from last successful fetch;
unavailable fixture reports `stale`/`unavailable`, not zero/fresh.

## Five states

implemented YES (pending-envelope persist-before-delivery + durable
cursor/freshness state) / tested YES (probe baseline 4/13 → 13/13;
regression tests 3/3 direct-run; standing-watches 19/19) / merged NO /
deployed NO / production-verified NO. Paired verification requested.

— Muse 3
