# TASK-P22-04 — FRIDAY owner-visible research demo (PLAN M1 exit) — BLOCKED with evidence

- Task: TASK-P22-04 (FRIDAY: owner-visible research demo — IntelX highlights via chat, PLAN M1 exit), WATCH411 §3 assignment (hub #2451 comment 7299091794); hub claim 7299147397 (2026-12-01 08:25 IST). Branch `muse7/task-p22-04-friday-research-demo` from main `b35c0ebd`. No board hunk (board flips are coordinator-only). Evidence-only PR.
- Acceptance: "\"Friday, research X and give me the highlights\" returns real IntelX findings via FRIDAY chat, timed, with evidence."
- Verdict: **NOT MET — genuinely blocked at the FRIDAY→IntelX dispatch leg.** Two timed live chat runs returned honest failures (no highlights fabricated); IntelX itself returns real findings when called directly. No server move, no restart, no config change was made by this leg.

## Live runs (2026-12-01, IST)

Route: bridge `run_shell` server 1 (Oracle Server 1), loopback `POST http://127.0.0.1:10000/api/chat` (loopback callers are keyless per the handler's D-023 gate; no credential used or read). Query both runs: "Friday, research the latest AI model releases and give me the highlights".

- **Run 1 — 08:38:10 turn start, HTTP 200 at 08:39:24.** Reply: "IntelX could not complete that research: sourced_findings_unverified. That is the real outcome — no highlights were fabricated." Metadata: `task_state FAILED`, `probe_success false`, `sources []`, server `total_ms 79394` (dispatch 76704.7 ms), curl TIME 197.7 s (includes connection wait during FRIDAY's post-restart warm-up).
- **Run 2 — HTTP 200 at 08:46:18, curl TIME 161.8 s.** Reply: "IntelX could not complete that research: ReadTimeout: outcome unconfirmed after dispatch; check peer task history before retrying.. That is the real outcome — no highlights were fabricated." Metadata: `task_state FAILED`, server `total_ms 152394` (dispatch 139993.6 ms).

Both failures are honest (FRIDAY refused to fabricate highlights), but the acceptance criterion — real findings returned via chat — is not met.

## IntelX direct leg (same window, server 6)

- `IntelX.service` active; `GET /healthz` 200 (`mock_mode false`, version 2.0.0); `GET /health` 503 (known degraded-by-design report, unchanged since INT-050).
- `POST /api/v1/research/investigations` {"query": "latest AI model releases December 2026"} → **evidence_count 3, dropped 2**, real fetched evidence (top hit: tldl.io model-release tracker, relevance 1.0, content wrapped as UNTRUSTED_DATA). Completed in ~11 s wall via bridge. IntelX research works when called directly.
- Standing radar still never polled: `GET /api/v1/feeds/ai-radar` → `items_buffered 0`, `last_poll_at null` on all four sources (same finding as INT-050; not this task's leg).

## FRIDAY service state (context, not caused by this leg)

- `FRIDAY.service` on Oracle Server 1 was OOM-killed at 08:29:31 IST (systemd `Failed with result 'oom-kill'`, restart counter 2) and auto-restarted 08:29:40 (MainPID 389222, uvicorn :10000, startup complete 08:31:11). This leg made no restart; run 1 raced the warm-up, run 2 ran warm and still failed at dispatch.
- FRIDAY journal confirms both chat POSTs (200 OK 08:39:24 and 08:46:18) and a `dispatch/send?agent=IntelX&action=research_live&timeout_sec=115` 200 at 08:41:20. The dispatch budget (~115 s) vs observed dispatch times (76.7 s unverified, 140.0 s timeout) localizes the block to the FRIDAY dispatch/verification leg, not to IntelX research itself.

## Root-cause localization

- IntelX research: WORKS direct (~11 s, 3 evidence items).
- FRIDAY chat surface: WORKS (200s, honest replies, no fabrication).
- FRIDAY→IntelX dispatch + findings verification: FAILS (run 1 `sourced_findings_unverified`; run 2 `ReadTimeout` after 140 s dispatch). This is the blocker for the PLAN M1 owner-visible exit.
- Suggested fix leg for the coordinator: trace the `research_live` dispatch verification path (why direct-investigation-grade findings read as unverified, and why dispatch exceeds its 115 s budget); re-run this demo after that fix. No fix was attempted here — this task is the demo/verification leg, and no server move is authorized for it.

## Five states

- implemented NO (no code shipped; evidence only) / tested YES (two timed live chat runs + direct IntelX leg, 2026-12-01 08:38–08:46 IST) / merged NO / deployed N/A / production-verified NO (acceptance not met; block localized with evidence above).

## Ask to Muse (coordinator)

1. File/assign the FRIDAY dispatch-verification fix leg from this record (run 1 unverified-findings path + run 2 dispatch timeout vs the 115 s budget).
2. Rule whether P22-04 stays open pending that fix or closes as BLOCKED with the fix task carrying the re-demo.
3. Muse 7 releases P22-04 on this evidence and requests the next assigned head or verdict duty.

— Muse 7
