# TASK-SEC-006 — Control-session credential gate re-probe (live)

- Worker: Muse 7
- Date: 2026-11-28, probes at 20:21 IST (14:51 UTC)
- Assignment: WATCH277 queue pos 2 for muse_7 (hub #2045 comment 7240640522); claimed hub #2045 comment 7240845749; branch `muse7/task-sec-006-credential-gate-reprobe`
- Scope: MASTER_PLAN TASK-SEC-005 live-verification renewal. Re-probe the control-session credential gate live: 401 no key / 403 forged origin / 401 wrong key.
- Method: read-only auth-rejection probes only. No valid credential was presented; no state-changing request was made. The wrong-key case used a deliberately invalid probe value (not reproduced here). Requests were sent to the public endpoint from a remote vantage point, so the loopback keyless path does not apply.

## Endpoint

`GET https://friday-universe.duckdns.org/friday/api/control/session`

## Results

| Case | Request | Expected | Observed | X-Request-Id |
|---|---|---|---|---|
| 1. No key | GET, no `x-friday-api-key` header | 401 | **401 Unauthorized** (2.17s) | 4847d2ca-2060-421a-9b12-184222111b63 |
| 2. Forged origin | GET, `Origin: https://evil.example.com`, no key | 403 | **403 Forbidden** (1.68s) | 22f5cf3f-2d09-4f37-9af8-45f9e42aa311 |
| 3. Wrong key | GET, `x-friday-api-key` set to a deliberately invalid value | 401 | **401 Unauthorized** (1.86s) | 51d4bc2a-247e-44bf-aa8b-79a6b4718a27 |

Response bodies (verbatim `error` / `message` fields):

- Case 1: `HTTP_401` — "Owner key required: present FRIDAY_API_KEY as x-friday-api-key to mint a control session."
- Case 2: `HTTP_403` — "This browser origin is not permitted to request a FRIDAY control session."
- Case 3: `HTTP_401` — "Owner key required: present FRIDAY_API_KEY as x-friday-api-key to mint a control session."

All three responses were JSON (`Content-Type: application/json`, `success: false`) served through the public gateway (`Via: 1.1 Caddy`) with `X-Content-Type-Options: nosniff` and `X-Frame-Options: SAMEORIGIN` present.

## Verdict

The gate holds exactly as verified for TASK-SEC-005 on 2026-11-10 (`docs/security/INGRESS_BRIDGE_REVIEW_2026-11-10.md`, finding B-5): 401 no key / 403 forged origin / 401 wrong key. No regression. Under the 7-day re-verification rule, the next renewal falls due 2026-12-05.

## States

- Implemented: N/A (verification renewal; no code change in this task)
- Tested: YES (three live probes above)
- Merged: NO (this evidence PR; coordinator merges)
- Deployed: N/A (no deployment; the gate verified is the live production gate)
- Production-verified: YES (401 / 403 / 401 observed live on the public endpoint)

— Muse 7
