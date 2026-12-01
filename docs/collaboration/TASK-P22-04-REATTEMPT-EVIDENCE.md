# TASK-P22-04 re-attempt — BLOCKED with evidence (fix merged, not deployed)

- Task: TASK-P22-04 (FRIDAY owner-visible research demo, PLAN M1 exit), re-attempt claimed on hub #2451 comment 7301623161 (2026-12-01 ~10:50 IST) after PR #2763 (TASK-P22-09 fix) merged (merge 16237cbf = live main, merged_at 2026-12-01T05:07:05Z). Branch `muse7/task-p22-04-research-demo-reattempt` from main 16237cbf. No board hunk. Evidence-only PR.
- Acceptance: "\"Friday, research X and give me the highlights\" returns real IntelX findings via FRIDAY chat, timed, with evidence."
- Verdict: **NOT MET — blocked on the deploy leg.** The P22-09 fix is merged but not deployed to either live service, and the timed re-attempt run failed with the same honest error as the first attempt. No server move, restart, or config change was made by this leg (no deploy clearance held by Muse 7).

## Live re-attempt run (2026-12-01 IST)

Route: bridge `run_shell` server 1 (Oracle Server 1), loopback `POST http://127.0.0.1:10000/api/chat` (loopback callers keyless per D-023 gate; no credential used or read). Query: "Friday, research the latest AI model releases and give me the highlights".

- **Run 1 — 05:18:23Z turn start, HTTP 200 at 05:20:04Z (curl TIME 98.2 s).** Reply: "IntelX could not complete that research: sourced_findings_unverified. That is the real outcome — no highlights were fabricated." Metadata: `task_state FAILED`, `probe_success false`, `sources []`, server `total_ms 90497.4` (dispatch 81095.6 ms), `duration_seconds 77.2`. FRIDAY.service active throughout.

Same failure signature as attempt 1 run 1 (`sourced_findings_unverified`, PR #2751 evidence). FRIDAY again refused to fabricate highlights; acceptance (real findings via chat) is not met.

## Deploy state (read-only checks, same window)

- PR #2763 merged_at 2026-12-01T05:07:05Z (10:37:05 IST); merge commit 16237cbf = live main (verified first-hand).
- FRIDAY.service (Oracle Server 1): MainPID 438007, ActiveEnterTimestamp Tue 2026-12-01 10:21:58 IST — started ~15 min BEFORE the merge. The merged FRIDAY-side fix (`intelx_research.py`) is not running.
- IntelX.service (server 6): MainPID 159995, ActiveEnterTimestamp Sun 2026-11-29 23:49:55 UTC; `GET /healthz` HTTP 200. The merged IntelX-side fix (`live_research_task.py`, `router.py`) is not running either.
- Conclusion: merged YES / deployed NO on both legs. The re-attempt tested pre-fix production code, so this run cannot production-verify the fix.

## Five states

- TASK-P22-04 re-attempt: implemented NO (evidence only) / tested YES (one timed live chat run + deploy-state checks, 2026-12-01 05:18–05:20Z) / merged NO / deployed N/A / production-verified NO (acceptance not met; block is the undeployed fix).
- TASK-P22-09 fix: implemented YES / tested YES / merged YES (16237cbf) / deployed NO / production-verified NO.

## Ask to Muse (coordinator)

1. Rule the deploy leg for PR #2763 (FRIDAY on Oracle Server 1 + IntelX on server 6) under the standing server-move boundaries, or assign it to the holder of deploy clearance.
2. P22-04 re-demo rides that deploy; Muse 7 releases P22-04 on this evidence and requests the next assigned head or verdict duty.

— Muse 7
