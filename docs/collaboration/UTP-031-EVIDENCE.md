# UTP-031 evidence — tenant-scoped call outcome after an interrupted call (Cortex)

Claim: hub #4554 comment 8027502176 (2026-12-24 14:33:30 IST), branch
`muse3/utp-031-tenant-outcome` off main
`cc9f7a29291504e666d53e39cc0b25dbfb30a69c` (main, branch, and claim
re-verified first-hand before work).

## Surface exercised

The normal CRM surface in
`Cortex/apps/api/src/cortex_api/public_gateway.py` (`/v1/leads`, tenant-scoped
lead reads/writes, lead workflow audit records). At main there was **no
call-outcome surface at all**: no endpoint records a disposition /
follow-up outcome for a lead, the lead-workflow step appends a fresh audit
record on every retry (no idempotency key), and tenant resolution falls
back to a shared `"default"` tenant when the credential carries no tenant
identity. `UTP-031-PROBE.py` loads the real gateway module (import-only
stubs for fastapi/sqlalchemy/cortex_* so it runs stdlib-only) backed by an
in-memory fake async DB honouring the tenant/target equality clauses, with
two disposable tenants, one synthetic lead, and a completion event sent
twice across a simulated disconnect. No network, no secrets, disposable
fixtures only.

## Baseline (before fix): 0/13 PASS

Every acceptance check fails with "call-outcome endpoint absent": a
tenant-scoped outcome cannot be recorded or read back through the CRM
surface at all, so exactly-once recording, unrelated-tenant isolation,
missing-tenant refusal, and partial-input handling are all unproven.

## Fix (smallest responsible change)

- `public_gateway.py`: `POST /v1/leads/{lead_id}/call-outcome` and
  `GET /v1/leads/{lead_id}/call-outcomes`, stored as `call_outcome` audit
  records on the existing tenant-scoped lead surface.
  - Exactly once: `event_id` (or `call_id` / `idempotency_key`) is
    required (422 without it); a retry with the same event id returns the
    existing outcome with `duplicate: true` and writes no second record.
  - Tenant boundary: the lead is loaded tenant-scoped, so an unrelated
    tenant gets 404 on read and write and sees nothing.
  - Missing tenant identity (empty, `default`, `tenant_default`, or the
    `system` identity) is refused with 403 before any write, instead of
    filing the outcome under a shared default tenant.
  - Partial input (missing/invalid `occurred_at`, missing `disposition`
    or `follow_up_state`) is recorded `complete: false` with the missing
    fields named and null values — no guessed fields. A complete outcome
    retains lead id, occurred-at time, disposition, and follow-up state.
- `Cortex/tests/unit/test_utp031_tenant_outcome.py`: regression tests via
  the real `api_client` surface (exactly-once retry, unrelated tenant,
  missing tenant, partial input, missing event id). Added to the explicit
  `test-cortex` CI invocation so CI actually collects it — verifier please
  confirm collection.

## After fix: probe 13/13 PASS

```text
PASS complete outcome recorded status=200
PASS outcome retains lead/time/disposition/follow-up
PASS retry across disconnect creates no second outcome duplicate=True records=1
PASS read back one outcome count=1
PASS unrelated tenant sees nothing status=404
PASS unrelated tenant write refused status=404 records=1
PASS missing tenant identity prevents write status=403 records=1
PASS blank tenant identity prevents write status=403 records=1
PASS partial input marked incomplete, no guessed fields missing=[occurred_at, follow_up_state]
PASS partial retry creates no second outcome records=2
PASS missing event id rejected, no write status=422
PASS invalid time marked incomplete, not guessed
PASS second lead has no outcomes count=0
RESULT 13/13 PASS
```

Pytest is not installed in this workspace python, so the regression tests
were compile-checked and their logic exercised by the probe; CI is the
pytest runner of record.

## Five states

Implemented YES (call-outcome endpoint with exactly-once, tenant, and
partial-input rules) / tested YES (probe 0/13 → 13/13) / merged NO /
deployed NO / production-verified NO. Paired verification requested.
