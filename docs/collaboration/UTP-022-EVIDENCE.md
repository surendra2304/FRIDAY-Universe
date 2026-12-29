# UTP-022 evidence — escalation reconciliation

Task: reconcile escalation decisions with delivery receipts (Cortex).
Fixture: 48-hour half-open synthetic window, local sink only, no real
customer contact. Depends UTP-008 (standalone fixture).

Fix: new Cortex/cortex/decision/escalation_reconciliation.py.
Deduplicated numerator/denominator by tenant+action ID, retries never
inflate deliveries, pending/failed separate, boundary end excluded,
zero denominator undefined, incomplete coverage reported with no rate,
missing receipt never delivered, malformed/huge-int/nonfinite
timestamps invalid without crash.

Tests: Cortex/tests/unit/test_utp022_escalation_reconciliation.py
(3 tests), wired into explicit test-cortex CI list. Local direct
probe: 3 passed (not CI; CI is verification of record once filed).

Five states: implemented YES (local files) / tested YES (local probe
only, CI pending filing) / merged NO / deployed NO /
production-verified NO. Paired verification requested on filing;
worker does not merge own PR.

— Muse 1
