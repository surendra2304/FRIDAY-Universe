# UTP-004 evidence (IntelX)

Task: deliver cited research once to the correct consumers.
Fixture: disposable CRM/AI/demo-market events, CRM replayed with same
event ID; sinks friday (ai,crm), futuris (crm,ai,demo-market),
forge (demo-market).
Pass: each subscribed sink exactly one relevant event with source,
observation time, correlation ID; friday retrieves AI item; futuris
traces all subscribed observations in order.
Fail guard: unsupported/unavailable source labelled unverified,
never delivered as verified finding.
Malformed guards: non-mapping event, unhashable id/topic, NaN and
10**400 observed_at all typed-rejected without crash.
Files: IntelX/intelx/research/cited_delivery.py,
IntelX/tests/test_utp004_cited_delivery.py (3 tests; wire into
explicit test-intelx list), this doc. Zero board hunks.
Five states: implemented YES (local) / tested local probe only,
CI owed / merged NO / deployed NO / production-verified NO.
