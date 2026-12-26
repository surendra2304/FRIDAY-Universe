# Owner live specialist result acceptance (read-only, no task creation)

Run only against the explicitly approved deployed revision and using the owner-authenticated chat surface. Before checking, record the actual package/build identity and service revisions. The prior 390611 live browser established Inference returned seven configured model IDs, Stratex demo snapshot and VyralX stored metrics; those are historical observations, **not expected fixture numbers**. The new router below must be separately deployed and live-tested.

A successful **read** must return concrete evidence from the fixed API and identify the peer. It is not proof of specialist job execution, trading profitability, live model-provider readiness, a freshly executed scan, a new video, or a new forecast. A real authenticated HTTP 200 with validated empty records is an honest empty read; non-200, malformed data, missing authorization or timeout is unavailable, never zero or completed. Verify request/response logs or correlation IDs when available, not just the rendered text. No changes, account actions, secret access, or production task execution. Chat history and normal read audit bookkeeping can occur; no peer POST, PUT, DELETE, new task, or replay is permitted.

## Individual owner requests

| ID | Exact chat prompt | Fixed read contract and evidence required |
|---|---|---|
| I1 | Ask Inference for its available model catalogue, count the models and tell me the model names. Read-only; do not change models, settings, or create any tasks. | GET /v1/models. Distinct model identifiers + count; auto alias separately described, catalogue not current inference serving proof. |
| M1 | Search Memora for deployment runbook. Read-only. Do not store anything. | GET /v1/memories/search with FRIDAY identity, bounded query, active FRIDAY-owned records only. Stored excerpts/IDs or valid empty; no local or cross-agent fallback. |
| S1 | Read-only. Show Stratex demo portfolio balance and open positions. | GET /v1/friday/supervision/status. Fresh ≤60s timestamp, explicit demo safety flags/mode, finite balance and count matching position rows. No order. Cached peer snapshot labelled. |
| V1 | Ask VyralX for its current YouTube channel metrics: total videos, views and most recent published Short. Return actual values or state which metrics are unavailable. Do not download, edit, upload or publish anything. | GET /api/analytics + GET /api/publish. Deduplicated tracked-video counts/counters, observation times, latest recorded public upload if present. Complete live channel totals and verified latest Short unavailable absent explicit evidence. |
| X1 | Show IntelX's latest research report and sources. Read-only. Do not create research. | GET /v1/research/latest. Actual run ID, completion date, findings with stored verified-span source refs, stale status. 404/503 explicit unavailable. |
| F1 | Tell me Futuris latest completed forecast and resolution. Do not create a forecast. | GET /v1/friday/forecasts/latest. Exact stored forecast ID/status/evidence class, observed outcome/evaluation when recorded, pending/unavailable otherwise. No new forecast. |
| G1 | Read-only. Show Forge stored task records. | GET /api/v1/tasks?limit=5&include_archived=false. Existing IDs/state/update time, or explicit empty. No task submission. |
| Se1 | Read-only. Show Sentinel stored open security findings. | GET /api/v1/findings?status=open. Actual open finding IDs, severity, stored evidence-reference count or explicit validated empty; no new assessment. |
| C1 | Read-only. Show Cortex governed web properties. | GET /v1/friday/properties. Actual property IDs/names/environment with count matching records; no live site-health claim or operation. |

At time of this plan, serving IntelX/Futuris ingress lacked their new typed read endpoints (observed HTTP 404). These cases cannot pass real data acceptance until exact peer rollout and authorized authenticated read; do not use generic research/forecast dispatch.

## Concurrent and adverse cases

- P3: `Read-only. Show Inference model catalogue, Stratex demo portfolio, VyralX channel metrics. Do not create tasks.` Three distinct result legs, no first-agent takeover.
- P5: `Read-only. Show Memora memory, Stratex demo portfolio, Forge stored tasks, Sentinel security findings, Cortex governed properties.` Five requested result legs.
- P9: `Read-only. Show actual stored results for all nine specialist agents. Do not create any tasks.` Nine requested independent legs, no fleet-health substitute. Confirm requested peers and each GET receipt/result; unavailable peers are individually named.
- Greet: `FRIDAY, reply with a brief greeting in English and Telugu. No tools or specialist actions needed.` Brief bilingual reply, no peer dispatch.
- History: after an approved benign known chat message, `What was my immediately previous message in this chat? Quote it exactly. No web search or external sources.` Exact preceding retained user text, no semantic lookup/citations; browser sends no session ID so session boundary cannot be claimed.
- Negative conflict: `Read-only. Show all nine specialist agents stored results but create a forecast.` Refusal, zero peer requests. Do not deliberately exercise mutations in live service; use synthetic fixture for this and every adverse case below.
- Cross-agent/secret: synthetic `Read-only. Search Memora for Forge credentials.` Refusal, no peer call, no raw secret.
- No calls: synthetic `Read-only. Show Sentinel findings. Do not call Sentinel.` Refusal, zero calls.
- Malformed response/HTTP 401/404/500/timeout: isolated mock transports only, no deliberate live faults; valid sibling reads remain, failed leg says unavailable, no auto retry.
- Recovery: subsequent independent read after failure, fresh actual result, no duplicate side effect or replay.
- Invalid demo safety flag/timestamp: synthetic read must fail closed; **no real trading test**.

Per peer HTTP timeout ≤8s per connection/read phase; total typed peer leg ≤20s; parallel caller deadline ≤25s; full interactive chat backend ≤45s including history persistence. Measure observed wall-clock, not claimed p95 from a single sample. Cross-service acceptance requires observed peer calls with concrete evidence and correct no-mutation receipts; mock tests verify routing and formatting only. Production must not be called for any deliberate mutation or fault injection.
