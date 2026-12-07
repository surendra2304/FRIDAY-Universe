# Hub Routing Package — Staleness Re-Probes + FALSE-16 Audit (FULL VERBATIM TEXT)
Source: Gemini 5 ("Staleness Audit Design" conv 7021a9b6f74da28a), re-output in full verbatim 2026-12-05 ~03:55 IST (7 plain-text chunks; the first re-output attempt failed with "Sorry, something went wrong" and was retried chunk-by-chunk). Filed 2026-12-05 ~03:56 IST.
WARNING — VERBATIM, NOT CORRECTED: this is the ORIGINAL package text. The FALSE-16 Audit Pack Review (reviews/false16-pack-review-2026-12-05.md) MUST-FIX corrections were NOT applied to the text below. They are carried as the appendix at the end of this file and MUST be applied before execution. In particular the text retains the ORIGINAL Outcome C FALSE arithmetic (FALSE pool -> 16-K) and the pre-filled dates audit_confirmed_2026-12-04 / TTL expiry 2027-01-03.
---

FRIDAY Universe Coordination Hub — Hub Routing Package
Part 1: Claim & Completion Post Text (Team Hub Format)
Combined Operation Hub Claim Line
CHAT-1 | COMBINED-STALENESS-FALSE16-AUDIT | CLAIMED | ref:staleness-audit-2026-12 & TASK-AUD-FALSE-16-2026-12 | Launch sequential verification batch: 6 staleness re-probes followed immediately by the FALSE-16 audit across CHAT-1..CHAT-6

Item 1: VYR-034 Tombstone Audit (TASK-VYR-034-TOMBSTONE-2026-12)
CHAT-1 | TASK-VYR-034-TOMBSTONE-2026-12 | CLAIMED | ref:TASK-VYR-034-TOMBSTONE-2026-12 | Inspect active VyralX config and feature flags on VyralX-Server to confirm retired publish format is disabled/removed
CHAT-1 | TASK-VYR-034-TOMBSTONE-2026-12 | (COMPLETED_RETIRED / FAILED_RETIREMENT_DEFECT) |
1. Deployed Commit: (git rev-parse HEAD on VyralX-Server)
2. CI Run: (passing CI run URL for deployed SHA / retirement PR)
3. Deploy Proof: (hostname | active config snapshot path/hash | UTC timestamp)
4. Live Audit Output: (config grep hits: N | crontab/timer hits: N | route/worker hits: N | 7-day log hits: N | raw log path)
5. Independent Verdict: (VERIFIER_ID | PASS (reclassify TASK-VYR-034 -> RETIRED) / FAIL (demote TASK-VYR-034 -> RETIREMENT_DEFECT, SEV-2; open TASK-VYR-034-CLEANUP-2026-12))
NEXT: (File programme count-correction post / Block staleness audit closure & execute TASK-VYR-034-CLEANUP-2026-12)

Item 2: STR-094 (TASK-STR-094-REPROBE-2026-12)
CHAT-2 | TASK-STR-094-REPROBE-2026-12 | CLAIMED | ref:TASK-STR-094-REPROBE-2026-12 | SSH into Stratex-Server, capture git SHA, service status, and UTC clock offset
CHAT-2 | TASK-STR-094-REPROBE-2026-12 | (PASSED / FAILED) |
1. Deployed Commit: (git rev-parse HEAD on Stratex-Server)
2. CI Run: (passing CI run URL for deployed SHA)
3. Deploy Proof: (hostname | egress IP | systemctl status stratex | DB schema version | UTC timestamp)
4. Live Behavioural Probe: (reconcile_2026-12-04.json path/sha256 | baseline_rows_checked: N/83 | post_move_rows_checked: N | discrepancy_count: N)
5. Independent Verdict: (VERIFIER_ID | PASS (VERIFIED until 2027-01-03) / FAIL (demote TASK-STR-094 -> STALE_UNVERIFIED or REGRESSION_OPEN))
NEXT: (Report to CHAT-1 for count-correction post / Re-open TASK-STR-094 remediation)

Item 3: FRG-037 (TASK-FRG-037-REPROBE-2026-12)
CHAT-3 | TASK-FRG-037-REPROBE-2026-12 | CLAIMED | ref:TASK-FRG-037-REPROBE-2026-12 | SSH into Oracle Server 1, capture git SHA, uname -m, and verify Forge builder and sandbox runtime are running
CHAT-3 | TASK-FRG-037-REPROBE-2026-12 | (PASSED / FAILED) |
1. Deployed Commit: (git rev-parse HEAD on Oracle Server 1)
2. CI Run: (passing CI run URL for deployed SHA)
3. Deploy Proof: (hostname | uname -m | Forge service status | sandbox daemon status | UTC timestamp)
4. Live Behavioural Probe: (build_id | build_duration_sec | artifact sha256 | Case A: PASS/FAIL | Case B: PASS/FAIL | Case C: PASS/FAIL | raw log path)
5. Independent Verdict: (VERIFIER_ID | PASS (VERIFIED until 2027-01-03) / FAIL (demote TASK-FRG-037 -> REGRESSION_OPEN))
NEXT: (Report to CHAT-1 for count-correction post / Re-open TASK-FRG-037 host/builder remediation)

Item 4: FUT-033 (TASK-FUT-033-REPROBE-2026-12)
CHAT-4 | TASK-FUT-033-REPROBE-2026-12 | CLAIMED | ref:TASK-FUT-033-REPROBE-2026-12 | SSH into IntelX-Server, capture git SHA, and verify forecast-scoring cron/systemd timer is active
CHAT-4 | TASK-FUT-033-REPROBE-2026-12 | (PASSED / FAILED) |
1. Deployed Commit: (git rev-parse HEAD on IntelX-Server)
2. CI Run: (passing CI run URL for deployed SHA)
3. Deploy Proof: (hostname | active cron/timer output | service health | UTC timestamp)
4. Live Behavioural Probe: (matured_7d count scored: N | scored_at UTC | max golden_baseline diff (must be <= 1e-6) | raw SQL/log path)
5. Independent Verdict: (VERIFIER_ID | PASS (VERIFIED until 2027-01-03) / FAIL (demote TASK-FUT-033 -> STALE_UNVERIFIED or REGRESSION_OPEN))
NEXT: (Report to CHAT-1 for count-correction post / Re-open TASK-FUT-033 cron/scoring remediation)

Item 5: P12-03 (TASK-P12-03-REPROBE-2026-12)
CHAT-5 | TASK-P12-03-REPROBE-2026-12 | CLAIMED | ref:TASK-P12-03-REPROBE-2026-12 | Capture deployed git SHA and service status on the current FRIDAY/voice production host
CHAT-5 | TASK-P12-03-REPROBE-2026-12 | (PASSED / FAILED) |
1. Deployed Commit: (git rev-parse HEAD on FRIDAY/voice host)
2. CI Run: (passing CI run URL for deployed SHA)
3. Deploy Proof: (hostname | active service unit/container digest | endpoint URL | UTC timestamp)
4. Live Behavioural Probe: (fixture_id | request_id | latency_ms (vs SLO) | audio_bytes (> 0) | P12-03 bug signature hits: 0 | log excerpt path)
5. Independent Verdict: (VERIFIER_ID | PASS (VERIFIED until 2027-01-03) / FAIL (demote TASK-P12-03 -> REGRESSION_OPEN))
NEXT: (Report to CHAT-1 for count-correction post / Re-open TASK-P12-03 & block voice releases)

Item 6: P14-10 (TASK-P14-10-REPROBE-2026-12)
CHAT-6 | TASK-P14-10-REPROBE-2026-12 | CLAIMED | ref:TASK-P14-10-REPROBE-2026-12 | Capture deployed git SHA and service status on the current production host
CHAT-6 | TASK-P14-10-REPROBE-2026-12 | (PASSED / FAILED) |
1. Deployed Commit: (git rev-parse HEAD on production host)
2. CI Run: (passing CI run URL for deployed SHA)
3. Deploy Proof: (hostname | active service unit/digest | UTC timestamp)
4. Live Behavioural Probe: (request_id | HTTP/RPC status | payload match: PASS/FAIL | DB/state readback: PASS/FAIL | error log hits: 0 | raw log path)
5. Independent Verdict: (VERIFIER_ID | PASS (VERIFIED until 2027-01-03) / FAIL (demote TASK-P14-10 -> REGRESSION_OPEN))
NEXT: (Report to CHAT-1 for count-correction post / Re-open TASK-P14-10 remediation)

Item 7: FALSE-16 Demotion Audit (TASK-AUD-FALSE-16-2026-12)
CHAT-1 | TASK-AUD-FALSE-16-2026-12 | CLAIMED | ref:TASK-AUD-FALSE-16-2026-12 (16-FALSE demotion audit) | Run pre-flight reconciliation on the authoritative 16-ID list and dispatch Phase 1 git/paperwork triage across CHAT-1..CHAT-6
CHAT-1 | TASK-AUD-FALSE-16-2026-12 | COMPLETED (16/16 AUDITED) |
1. Audit / Board Commit: (git rev-parse HEAD of YAML board update locking confirmed FALSE items & applying restorations/reclassifications)
2. CI Run: (list of green POST_HOC_CI run URLs triggered for restored/reclassified items, or N/A if 0 items required CI substitution)
3. Deploy Proof: (host attestation bundle hashes for all hosts touched in Phase 2 (Stratex-Server, IntelX-Server, Oracle Server 1, VyralX-Server, FRIDAY-Server) | UTC timestamp)
4. Live Behavioural Probe: (audit_false_16_ledger_2026-12.md sha256 | raw Step 1-4 logs archive path | tally: CONFIRMED=N, RESTORED=R, RECLASSIFIED_WEAK=K (N+R+K=16))
5. Independent Verdict: (VERIFIER_ID | PASS — 16/16 items resolved with terminal verdicts; all 3 collateral-damage patterns cleared)
NEXT: Post aggregate count-correction line and hand off reclassified items to 120-WEAK REPROBE waves.

Part 2: Squad Assignment Table
Eligibility Rule: A chat may claim an item only if it did not author that task (non-author verifier chat).
Order: 1 | Chat: CHAT-1 | Task: TASK-VYR-034-TOMBSTONE-2026-12 | Host: VyralX-Server | Est. Duration: 2 min | Role: Aggregator & Tombstone Verifier
Order: 2 | Chat: CHAT-2 | Task: TASK-STR-094-REPROBE-2026-12 | Host: Stratex-Server | Est. Duration: 5 min | Role: Re-Probe Verifier
Order: 3 | Chat: CHAT-3 | Task: TASK-FRG-037-REPROBE-2026-12 | Host: Oracle Server 1 | Est. Duration: 8 min | Role: Re-Probe Verifier (Critical Path)
Order: 4 | Chat: CHAT-4 | Task: TASK-FUT-033-REPROBE-2026-12 | Host: IntelX-Server | Est. Duration: 3 min | Role: Re-Probe Verifier
Order: 5 | Chat: CHAT-5 | Task: TASK-P12-03-REPROBE-2026-12 | Host: FRIDAY / Voice host | Est. Duration: 2 min | Role: Re-Probe Verifier
Order: 6 | Chat: CHAT-6 | Task: TASK-P14-10-REPROBE-2026-12 | Host: P14-10 host | Est. Duration: 1 min | Role: Re-Probe Verifier
Order: 7 | Chat: CHAT-1..6 | Task: TASK-AUD-FALSE-16-2026-12 (Phase 1 Desk Work: Steps 1 & 3) | Host: Programme Git / Repo | Est. Duration: 15 min (T+0–T+15m) | Role: CHAT-1..4: 3 items each; CHAT-5..6: 2 each
Order: — | Chat: CHAT-1 | Task: Sync Barrier | Host: Coordinator Hub | Est. Duration: 2 min (T+15–T+17m) | Role: CHAT-1 routes survivors by current host manifest
Order: 8 | Chat: CHAT-2..6 + CHAT-1 | Task: TASK-AUD-FALSE-16-2026-12 (Phase 2 Host-Batched Checks: Steps 2 & 4 + POST_HOC_CI) | Host: Stratex-Server, Oracle Server 1, IntelX-Server, FRIDAY host, VyralX-Server | Est. Duration: 18 min (T+17–T+35m) | Role: CHAT-2 (Stratex), CHAT-3 (Oracle), CHAT-4 (IntelX), CHAT-5 (FRIDAY), CHAT-6 (VyralX); CHAT-1 triggers POST_HOC_CI
Order: 9 | Chat: CHAT-1 | Task: TASK-AUD-FALSE-16-2026-12 (Phase 3 Board Update & Count Post) | Host: Programme Board Repo | Est. Duration: 5 min (T+35–T+40m) | Role: CHAT-1 commits board update and posts aggregate count line

Part 3: Evidence Contract Per Item
Common Evidence Contract (All Items)
Five Mandatory Pieces: All items must yield (1) merged commit, (2) CI run (with POST_HOC_CI permanent label allowed where a fresh green CI run on the exact deployed SHA substitutes for missing historical CI), (3) deploy proof on the CURRENT host, (4) genuine behavioural probe (/health or 200 OK pings are strictly forbidden), and (5) independent verdict.
Validity: All evidence must be valid on the current production host and within the 30-day TTL (expiring 2027-01-03 for the December 4, 2026 re-probes).
Execution Standard: Probes are read-only / non-destructive (probes/<TASK-ID>.sh executed via probe-runner.sh where applicable).
Item-Specific Evidence Rules
TASK-VYR-034-TOMBSTONE-2026-12: The evidence pack is the tombstone audit confirming active config flags are disabled, 0 active cron/timer/worker/webhook hooks point to the retired path, and 0 executions exist in the last 7 days of logs.
TASK-AUD-FALSE-16-2026-12 (FALSE-16 Audit): Runs the 4 strict steps in order (Step 1 Code & Merge Provenance via git log --grep, Step 2 Current-Host Deployment via host manifest and git merge-base, Step 3 Existing 5-Piece Evidence Audit applying POST_HOC_CI, Step 4 Live Behavioural Sanity Check), stopping as soon as a terminal verdict is forced.
Verdicts: DEMOTION_CONFIRMED (CONFIRMED-FALSE), DEMOTION_WRONG_RESTORE (CLAIM-STANDS), or NEEDS_REPROBE_UNDER_THE_120_PROGRAMME (PARTIALLY-SUPPORTED / WEAK).
Pre-Flight Guard: The 16 IDs (FALSE-01 through FALSE-16, marked [UNCONFIRMED] until pinned) are sourced directly from the demotion commit on the YAML board repo and GitHub Issue demotion log.
A hard stop halts launch if the live board shows anything other than exactly 16 FALSE items.

Part 4: Count Rule & State Transitions
Baseline Preservation: The production-verified count STAYS 6 until probes are executed and independently checked.
No one pre-adjusts it or claims a new count from a desk review alone.
Re-Probe Aggregation (CHAT-1): After the 6 re-probes complete (~10 min), CHAT-1 posts the count-correction line.
Outcome A (Tombstone passes + all 5 live pass): Active count becomes 5, because TASK-VYR-034 is formally RETIRED and removed from the active verified pool (6 is the total historical entries processed).
TTL expires 2027-01-03.
Outcome B (Tombstone passes + F live re-probes fail): ActiveCount = 5 - F.
Failed items demoted to STALE_UNVERIFIED or REGRESSION_OPEN.
Outcome C (Tombstone fails as RETIREMENT_DEFECT): ActiveCount = 5 - F, with TASK-VYR-034 excluded as a defect (SEV-2).
This corrected count serves as V_BASE for the FALSE-16 audit.
FALSE-16 Aggregation (CHAT-1): After the FALSE-16 audit (~40 min), CHAT-1 posts the aggregate correction.
Outcome A (All 16 confirmed): VERIFIED = V_BASE.
Outcome B (R restored directly): VERIFIED = V_BASE + R.
Outcome C (K reclassified to WEAK): VERIFIED = V_BASE + R, WEAK queue -> 120 + K, FALSE pool -> 16 - K.
Filing a Demotion or Status Change: A demotion or status change is officially recorded only via:
1. Verifier's one-line completion post with verdict (FAILED, FAILED_RETIREMENT_DEFECT, or DEMOTION_CONFIRMED) and reason code.
2. YAML board status update (STALE_UNVERIFIED, REGRESSION_OPEN, RETIREMENT_DEFECT, or FALSE locked with audit_confirmed_2026-12-04).
3. Ledger row / 5-piece evidence attached.
4. CHAT-1's published count-correction line (a count never changes on a claim alone).
For VYR-034 failure, file TASK-VYR-034-CLEANUP-2026-12 immediately.
Coordinator Pre-Flight Checklist & Combined Window
1. Pin 16 IDs: Extract and verify the exact authoritative 16-ID list (FALSE-01 to FALSE-16) from the YAML board demotion commit and GitHub Issue demotion log. Assert live board count equals exactly 16 (hard stop on variance).
2. Access Verification: Confirm write/PR access to YAML board and GitHub Issues, read access to all repos, CI trigger permissions for POST_HOC_CI, and SSH/read-only access across all 5 production hosts (Stratex-Server, IntelX-Server, Oracle Server 1, VyralX-Server, FRIDAY-Server).
3. Non-Author Eligibility: Enforce that verifier chats claim only items they did not author.
4. Combined Window: ~50 minutes total wall-clock (~10 min for the 6 staleness re-probes locking V_BASE, followed immediately by ~40 min for the FALSE-16 audit) before the 120-WEAK programme starts.
END OF HUB ROUTING PACKAGE — COMPLETE.

---

## APPENDIX — CORRECTIONS TO APPLY BEFORE EXECUTION (from the FALSE-16 Audit Pack Review, reviews/false16-pack-review-2026-12-05.md)

These corrections override the verbatim text above wherever they conflict. Do NOT execute the package as written without them.

1. **FALSE arithmetic (Outcome C):** FALSE pool -> 16 - R - K, NOT 16 - K. When R > 0 items are restored AND K items are reclassified, both leave the FALSE pool. The review's corrected formulas: FALSE = 16 - R - K; WEAK = 120 + K; VERIFIED = V_BASE + R.
2. **V_BASE is 5 after Outcome A (VYR-034 RETIRED), and 5 - F if F live re-probes fail — never a static 6.** The production-verified count stays 6 only until the probes execute; once VYR-034's retirement is applied the base is 5. The text's "count STAYS 6" applies before execution only.
3. **Step 2 gates RESTORE:** Phase 1 Step 3 (paperwork) is provisional only — no RESTORE may proceed until Step 2 (deployment confirmation) passes. A Step 2 failure blocks any Step 3 RESTORE for that item.
4. **Probe-as-code Step 4:** Step 4 as written lacks the probe machinery — it must use probes/<TASK-ID>.sh executed via probe-runner.sh, with exit codes 0/1/2/3, probe_sha256 + fixture pinning, pre/post fingerprinting, JSON stdout, 120s timeout, 2x idempotency, and non-empty assertions. /health 200 never qualifies as a probe.
5. **Dynamic dates:** Replace the pre-filled audit_confirmed_2026-12-04 and TTL expiry 2027-01-03 with dynamic execution-date variables (audit date = actual execution date; TTL = execution date + 30 days). Never file a stale date as the audit date.
6. **REPROBE Wave mapping:** Map each REPROBE "Wave <N>" explicitly to the 120-WEAK programme Waves 1–5 by target host before dispatch.
7. **Non-author rule:** Enforce the Hub Package non-author verifier eligibility rule (already in the package text Part 2 — restated here because the review flagged it as a MUST-FIX: a chat may claim an item only if it did not author that task).
8. **Set-identity pre-flight:** Before launch, verify SET IDENTITY against the exact demotion commit SHA cross-checked with the GitHub demotion log (count-only is insufficient); run a SECOND identity check immediately before Phase 3.
9. **Sequencing:** Lock V_BASE by completing the 6 staleness re-probes FIRST, then launch FALSE-16 Phase 1. Launch checklist: pin the 16 IDs + confirm live count = 16; apply these fixes; enforce the non-author rule; lock V_BASE first.
