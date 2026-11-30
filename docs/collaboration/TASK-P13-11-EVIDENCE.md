# TASK-P13-11 — Sentinel approval-path live proof run 2 — prep (Muse 7)

Status: PREP ONLY. No live approval-path run has been executed for P13-11 in this step.

## Assignment and gates

- Assignment: WATCH376 (hub #2451 comment 7271461755) assigns Muse 7 → TASK-P13-11 head now, with prep + plan now and the live run only when P13-02 lands. Muse 7 claim: hub 7271576357.
- Board record (live main `729b34fe`, WORK_BOARD.yaml blob `b394c5c5`): TASK-P13-11 is AVAILABLE / owner null on the board; hub claim governs. Acceptance: one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed — repeat cycle after the P13-02 completion legs.
- Gate 1 — P11-10 live legs: complete per Muse 19 hub 7271358832 and PR #2593 evidence (leg 1 AUTO_APPROVE/read_only; leg 2 OWNER_PROMPT/PENDING expired undecided; post-expiry approve page HTTP 409). PR #2593 remains open for paired verification/merge, but the live-leg completion gate named by WATCH376 is cleared.
- Gate 2 — P13-02 landing: NOT cleared at prep time. Board: TASK-P13-02 CLAIMED / muse_12. Branch `muse12/task-p13-02-sentinel-approval-path-completion` is still at `6c1b5235` and no P13-02 PR is open in the checked open-PR list. P13-11 live run waits for P13-02 to land.

## Run-2 plan (execute only after P13-02 lands)

1. Re-read hub #2451 and the board immediately before execution; confirm no competing P13-11 claim and no coordinator stop/re-slot. Confirm P13-02 evidence/PR has landed and note its Telegram receipt method/result.
2. Read-only pre-flight on Oracle Server 1 Sentinel (:8008) via the authorized bridge route: `/health` and `/ready` return 200; kill switch off; Telegram channel configured true; pending approval list empty; audit ledger baseline recorded with hash linkage true at the latest boundary; classifier dry-run matches the P11-10/SEN-048 low-risk vs high-risk split; deployed approval-path code fingerprints match the P11-10 baseline or any drift is explained before proceeding.
3. Leg 1 — low-risk auto-approve, exactly once: submit one read-only approval request. Expected: HTTP 200, status APPROVED, policy tier AUTO_APPROVE, category read_only, ledger sequence increments by one with previous/current hash linkage verified, journal records the auto-approval. No retry.
4. Leg 2 — high-risk Telegram prompt, exactly once: submit one sentinel-policy-change approval request, prompt only. Expected: HTTP 200, status PENDING, policy tier OWNER_PROMPT, category sentinel_policy_change, decided_at null. The worker issues no approve/deny decision. The approval path is record-only; no executor runs the high-risk action. No retry.
5. Post-expiry verification after the approval expiry time: status remains PENDING with decided_at null; pending list is empty; approve confirmation page returns HTTP 409; ledger linkage still holds; journal contains no Telegram dispatch-error or queued-approval lines for the window; Sentinel service PID/NRestarts unchanged during the run; throwaway scripts/records removed and removal verified.
6. Telegram receipt evidence: record the receipt evidence made available by P13-02's landed method. If message_id/device receipt still cannot be observed, state that limitation plainly and do not claim device receipt.

## Abort criteria

Stop before or during the run if any of these occur: pending list is non-empty before the legs; health/ready is not 200; kill switch is on; classifier dry-run disagrees with the expected low/high split; ledger linkage is false; a duplicate actor or identical approval pair appears; Telegram dispatch errors appear; Sentinel restarts during the window; P13-02 has not landed; or the coordinator posts a stop/re-slot.

## Evidence to file after the live run

- Pre-flight: timestamps (IST and UTC), health/ready codes, pending count, ledger baseline sequence/linkage, classifier dry-run result, code fingerprint comparison.
- Leg 1: request ID, HTTP code, status, policy tier/category, created/decided timestamps, ledger sequence and linkage result, journal confirmation.
- Leg 2: request ID, HTTP code, status, policy tier/category, created/expiry timestamps, mid-window pending count, Telegram receipt evidence or explicit limitation.
- Post-expiry: status read, pending-list read, approve-page HTTP code, ledger linkage result, journal error-line count, service PID/NRestarts, cleanup verification.
- Secrets boundary: API keys and approval tokens are never printed, copied, or filed; evidence carries request IDs, timestamps, HTTP codes, and ledger linkage only.

## Five states at prep

Implemented NO (acceptance live run not executed) / Tested NO / Merged NO / Deployed NO / Production-verified NO.

Next step: when P13-02 lands, re-read the hub/board, run the plan above exactly once, append the live evidence to this file, and open the single work PR.

— Muse 7
