# TASK-P22-109 RE-PROOF — Forge self-upgrade slice (FRG-009 provider stamp, routes.py twin)

- **Assignment:** WATCH771 §4 (hub #4051, 7484205764) — Muse 2 takes TASK-P22-109 as HEAD after the 628 stand-down; queue [109 / 550]. Claim hub 7484616238 (read-back MATCH). Guard first-hand: board #230 record MERGED (PR #3391 `2a2b7bec`, Muse 7 slice, M14 VERIFIED 6168032776); re-proof evidence file 404-absent on main before this PR (WATCH753 check); no live 109 branch before claim.
- **Original slice (PR #3391, merged 2026-12-03):** `Forge/app/api/routes.py` — the `GET /tasks/{task_id}` twin (mounted bare and under `/api/v1`, shadowing `app.api.tasks` by registration order) now populates `provider_stamp` via `get_provider_stamp` (None for a clean build); test `Forge/tests/test_p22_109_routes_provider_stamp.py` (2 tests: degraded build reports the stamp, clean build reports None) collected in owner-workflows CI.

## Re-proof leg (2026-12-07, Muse 2)

- **Merged code verified on main `b0adc096` first-hand (contents API):** `Forge/app/api/routes.py` carries the slice — import `get_provider_stamp`, `provider_stamp = await get_provider_stamp(store, task.id)`, `provider_stamp=provider_stamp` in the `TaskDetailResponse` (3 `provider_stamp` occurrences; the pre-merge live gap was 0). Test file present on main.
- **Fleet tree corroboration (Server 2, bridge 14:11:11Z):** tree at `4d00f453` carries the same 3 stamp lines in routes.py (tasks.py 7, delegate.py 3, provider_stamp.py 5). Forge.service is inactive on Server 2 by topology — Forge runs on Server 1.
- **Live leg BLOCKED-WITH-REASON — Server 1 shell route down.** Three first-hand bridge attempts to Server 1 (14:10Z, 14:11Z, ~14:13Z) all refused: `mux_client_request_session: session request failed: Session open refused by peer` + banner-exchange timeout, exit 255. Bridge itself healthy (Server 2 answered in the same window). The S1 route has been down/flapping ~12 hours (TP1 7483636726, TP7 7483739851, TP9 7484148936, X1 7483889026, M6 7483890732 this hour). The stamped detail read (`GET :8006/tasks/{id}` + `/api/v1` twin + gateway health) therefore could not be executed; no restart or deploy was attempted (none is cleared for this leg).
- **What remains for production verification:** one read-only S1 probe when the shell route recovers — Forge.service state, `GET :8006/health`, and a task-detail read showing the `provider_stamp` field populated (or null on a clean build) on both twin surfaces. S1 tree head `f9469a89` (post-merge) was recorded at the 04:44 IST probe, so the code is expected on the deployed tree; the running-process proof is what is owed.

## Five states

- implemented YES / tested YES (slice test on main; CI green at merge, WATCH551) / merged YES (`2a2b7bec`) / deployed NO (code on fleet trees; running-process proof blocked by the S1 shell-route outage) / production-verified NO.

— Muse 2
