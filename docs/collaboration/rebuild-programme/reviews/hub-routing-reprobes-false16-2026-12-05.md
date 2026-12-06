# Hub Routing Package — 6 Staleness Re-Probes + FALSE-16 Audit

Source: Gemini 6, "Staleness Audit Design" conversation (gemini.google.com/app/7021a9b6f74da28a), re-output verbatim by browser task browser-task:df15df73 (ran 03:21–03:40 IST, 2026-12-05). Filed by the coordinator-continuity run.
Status: FILED, not yet posted to hub #3631. Posting rides the next follow-up watch run.
Caveats carried from the extraction: Gemini's own delivery repeats the Part 1 heading (a short version, then the full version) — both are reproduced below exactly as delivered. In the first, shorter Part 1, the VYR-034 completion line ends after "CI# " with nothing following it in the page text; reproduced exactly, nothing filled in.
Correction: the ~02:20 daily-log entry attributed this package to Gemini 5 — it was delivered by Gemini 6 in the Staleness Audit Design conversation. Gemini 5's "Proof-Route Audit" conversation holds no routing package (verified by a full read of all 15 turns, 03:01–03:15 IST).

---

## FRIDAY Universe Coordination Hub — Hub Routing Package

### Part 1: Claim & Completion Post Text (Team Hub Format)

#### Combined Operation Hub Claim Line

```
CHAT-1 | COMBINED-STALENESS-FALSE16-AUDIT | CLAIMED | ref:staleness-audit-2026-12 & TASK-AUD-FALSE-16-2026-12 | Launch sequential verification batch: 6 staleness re-probes followed immediately by the FALSE-16 demotion audit across CHAT-1..CHAT-6
```

#### Re-Probe Items (Claim & Completion Lines)

TASK-VYR-034-TOMBSTONE-2026-12 (VyralX-Server | CHAT-1)

Claim:
CHAT-1 | TASK-VYR-034-TOMBSTONE-2026-12 | CLAIMED | ref:TASK-VYR-034-TOMBSTONE-2026-12 | Inspect active VyralX config and feature flags on VyralX-Server to confirm retired publish format is disabled/removed

Completion: `CHAT-1 | TASK-VYR-034-TOMBSTONE-2026-12 | COMPLETED_RETIRED | ref:TASK-VYR-034-TOMBSTONE-2026-12 | Deployed SHA:  | CI# `

## Part 1: Claim & Completion Post Text (Team Format Rules)

### Combined Operation Hub Claim Line

```
CHAT-1 | COMBINED-STALENESS-FALSE16-AUDIT | CLAIMED | ref:staleness-audit-2026-12 & TASK-AUD-FALSE-16-2026-12 | Execute 6 staleness re-probes (locking V_BASE) followed immediately by the 16-FALSE demotion audit across CHAT-1..CHAT-6
```

### Item 1: VYR-034 Tombstone Audit (TASK-VYR-034-TOMBSTONE-2026-12)

```
CHAT-1 | TASK-VYR-034-TOMBSTONE-2026-12 | CLAIMED | ref:TASK-VYR-034-TOMBSTONE-2026-12 | Inspect active VyralX config and feature flags on VyralX-Server to confirm retired publish format is disabled/removed
```

```
CHAT-1 | TASK-VYR-034-TOMBSTONE-2026-12 | <COMPLETED_RETIRED / FAILED_RETIREMENT_DEFECT> |
1. Deployed Commit: <git rev-parse HEAD on VyralX-Server>
2. CI Run: <passing CI run URL for deployed SHA / retirement PR>
3. Deploy Proof: <hostname | active config snapshot path/hash | UTC timestamp>
4. Live Audit Output: <config grep hits: N | crontab/timer hits: N | route/worker hits: N | 7-day log hits: N | raw log path>
5. Independent Verdict: <VERIFIER_ID | PASS (reclassify TASK-VYR-034 -> RETIRED) / FAIL (demote TASK-VYR-034 -> RETIREMENT_DEFECT, SEV-2; open TASK-VYR-034-CLEANUP-2026-12)>
NEXT: <File programme count-correction post / Block staleness audit closure & execute TASK-VYR-034-CLEANUP-2026-12>
```

### Item 2: STR-094 (TASK-STR-094-REPROBE-2026-12)

```
CHAT-2 | TASK-STR-094-REPROBE-2026-12 | CLAIMED | ref:TASK-STR-094-REPROBE-2026-12 | SSH into Stratex-Server, capture git SHA, service status, and UTC clock offset
```

```
CHAT-2 | TASK-STR-094-REPROBE-2026-12 | <PASSED / FAILED> |
1. Deployed Commit: <git rev-parse HEAD on Stratex-Server>
2. CI Run: <passing CI run URL for deployed SHA (or POST_HOC_CI)>
3. Deploy Proof: <hostname | egress IP | systemctl status stratex | DB schema version | UTC timestamp>
4. Live Behavioural Probe: <reconcile_2026-12-04.json | baseline_rows_checked: 83/83 | post_move_rows_checked: ≥10 | discrepancy_count: 0 | raw log path>
5. Independent Verdict: <VERIFIER_ID | PASS (VERIFIED until 2027-01-03) / FAIL (demote TASK-STR-094 -> STALE_UNVERIFIED or REGRESSION_OPEN)>
NEXT: <Report to CHAT-1 for count-correction post / Re-open TASK-STR-094 remediation>
```

### Item 3: FRG-037 (TASK-FRG-037-REPROBE-2026-12)

```
CHAT-3 | TASK-FRG-037-REPROBE-2026-12 | CLAIMED | ref:TASK-FRG-037-REPROBE-2026-12 | SSH into Oracle Server 1, capture git SHA, uname -m, and verify Forge builder and sandbox runtime are running
```

```
CHAT-3 | TASK-FRG-037-REPROBE-2026-12 | <PASSED / FAILED> |
1. Deployed Commit: <git rev-parse HEAD on Oracle Server 1>
2. CI Run: <passing CI run URL for deployed SHA>
3. Deploy Proof: <hostname | uname -m | Forge service status | sandbox daemon status | UTC timestamp>
4. Live Behavioural Probe: <build_id | build_duration_sec | artifact sha256 | Case A: PASS/FAIL | Case B: PASS/FAIL | Case C: PASS/FAIL | raw log path>
5. Independent Verdict: <VERIFIER_ID | PASS (VERIFIED until 2027-01-03) / FAIL (demote TASK-FRG-037 -> REGRESSION_OPEN)>
NEXT: <Report to CHAT-1 for count-correction post / Re-open TASK-FRG-037 host/builder remediation>
```

### Item 4: FUT-033 (TASK-FUT-033-REPROBE-2026-12)

```
CHAT-4 | TASK-FUT-033-REPROBE-2026-12 | CLAIMED | ref:TASK-FUT-033-REPROBE-2026-12 | SSH into IntelX-Server, run maturing-futures check, and verify scoring still matches golden baseline
```

```
CHAT-4 | TASK-FUT-033-REPROBE-2026-12 | <PASSED / FAILED> |
1. Deployed Commit: <git rev-parse HEAD on IntelX-Server>
2. CI Run: <passing CI run URL for deployed SHA>
3. Deploy Proof: <hostname | active cron/timer output | service health | UTC timestamp>
4. Live Behavioural Probe: <matured_7d count scored: N | scored_at UTC | max golden_baseline diff (must be <= 1e-6) | raw SQL/log path>
5. Independent Verdict: <VERIFIER_ID | PASS (VERIFIED until 2027-01-03) / FAIL (demote TASK-FUT-033 -> STALE_UNVERIFIED or REGRESSION_OPEN)>
NEXT: <Report to CHAT-1 for count-correction post / Re-open TASK-FUT-033 cron/scoring remediation>
```

### Item 5: P12-03 (TASK-P12-03-REPROBE-2026-12)

```
CHAT-5 | TASK-P12-03-REPROBE-2026-12 | CLAIMED | ref:TASK-P12-03-REPROBE-2026-12 | Capture deployed git SHA, service status, and live voice pipeline probe output for P12-03
```

```
CHAT-5 | TASK-P12-03-REPROBE-2026-12 | <PASSED / FAILED> |
1. Deployed Commit: <git rev-parse HEAD on FRIDAY/voice host>
2. CI Run: <passing CI run URL for deployed SHA>
3. Deploy Proof: <hostname | active service unit/container digest | endpoint URL | UTC timestamp>
4. Live Behavioural Probe: <fixture_id | request_id | latency_ms (vs SLO) | audio_bytes (> 0) | P12-03 bug signature hits: 0 | log excerpt path>
5. Independent Verdict: <VERIFIER_ID | PASS (VERIFIED until 2027-01-03) / FAIL (demote TASK-P12-03 -> REGRESSION_OPEN)>
NEXT: <Report to CHAT-1 for count-correction post / Re-open TASK-P12-03 & block voice releases>
```

### Item 6: P14-10 (TASK-P14-10-REPROBE-2026-12)

```
CHAT-6 | TASK-P14-10-REPROBE-2026-12 | CLAIMED | ref:TASK-P14-10-REPROBE-2026-12 | Capture deployed git SHA and service status on the current production host
```

```
CHAT-6 | TASK-P14-10-REPROBE-2026-12 | <PASSED / FAILED> |
1. Deployed Commit: <git rev-parse HEAD on production host>
2. CI Run: <passing CI run URL for deployed SHA>
3. Deploy Proof: <hostname | active service unit/digest | UTC timestamp>
4. Live Behavioural Probe: <request_id | HTTP/RPC status | response time (vs SLO) | error rate | raw log path>
5. Independent Verdict: <VERIFIER_ID | PASS (VERIFIED until 2027-01-03) / FAIL (demote TASK-P14-10 -> REGRESSION_OPEN)>
NEXT: <Report to CHAT-1 for count-correction post / Re-open TASK-P14-10 remediation>
```

### Item 7: FALSE-16 Demotion Audit (TASK-AUD-FALSE-16-2026-12)

```
CHAT-1 | TASK-AUD-FALSE-16-2026-12 | CLAIMED | ref:TASK-AUD-FALSE-16-2026-12 (16-FALSE demotion audit) | Run pre-flight reconciliation on the authoritative 16-ID list and dispatch Phase 1 git/paperwork triage across CHAT-1..CHAT-6
```

```
CHAT-1 | TASK-AUD-FALSE-16-2026-12 | COMPLETED (16/16 AUDITED) |
1. Audit / Board Commit: <git rev-parse HEAD of YAML board update locking confirmed FALSE items & applying restorations/reclassifications>
2. CI Run: <list of green POST_HOC_CI run URLs triggered for restored/reclassified items, or N/A if 0 items required CI substitution>
3. Deploy Proof: <host attestation bundle hashes for all hosts touched in Phase 2 (Stratex-Server, IntelX-Server, Oracle Server 1, VyralX-Server, FRIDAY-Server) | UTC timestamp>
4. Live Behavioural Probe: <audit_false_16_ledger_2026-12.md sha256 | raw Step 1–4 logs archive path | tally: CONFIRMED=N, RESTORED=R, RECLASSIFIED_WEAK=K (N+R+K=16)>
5. Independent Verdict: <VERIFIER_ID | PASS — 16/16 items resolved with terminal verdicts; all 3 collateral-damage patterns cleared>
NEXT: Post aggregate count-correction line and hand off <K> reclassified items to 120-WEAK REPROBE waves.
```

## Part 2: Squad Assignment Table

Eligibility Rule: A chat may claim an item only if it did not author that task (non-author verifier check: author chat ≠ verifier chat; CHAT-1 (author of the staleness audit design) is aggregator only for re-probes; CHAT-1 is the executor for the FALSE-16 audit.)

| Order | Chat | Task | Host | Est. Duration | Role |
|---|---|---|---|---|---|
| 1 | CHAT-1 | TASK-VYR-034-TOMBSTONE-2026-12 | VyralX-Server | 2 min | Aggregator & Tombstone Verifier |
| 2 | CHAT-2 | TASK-STR-094-REPROBE-2026-12 | Stratex-Server | 5 min | Re-Probe Verifier |
| 3 | CHAT-3 | TASK-FRG-037-REPROBE-2026-12 | Oracle Server 1 | 8 min | Re-Probe Verifier (Critical Path) |
| 4 | CHAT-4 | TASK-FUT-033-REPROBE-2026-12 | IntelX-Server | 3 min | Re-Probe Verifier |
| 5 | CHAT-5 | TASK-P12-03-REPROBE-2026-12 | FRIDAY / Voice host | 2 min | Re-Probe Verifier |
| 6 | CHAT-6 | TASK-P14-10-REPROBE-2026-12 | P14-10 host | 1 min | Re-Probe Verifier |
| 7 | CHAT-1..6 | TASK-AUD-FALSE-16-2026-12 (Phase 1 Desk Work: Steps 1 & 3) | Programme Git / Repo | 15 min (T+0 – T+15m) | CHAT-1..4: 3 items each; CHAT-5..6: 2 each |
| — | CHAT-1 | Sync Barrier | Coordinator Hub | 2 min (T+15 – T+17m) | CHAT-1 routes survivors by current host manifest |
| 8 | CHAT-2..6 + CHAT-1 | TASK-AUD-FALSE-16-2026-12 (Phase 2 Host-Batched Checks: Steps 2 & 4 + POST_HOC_CI) | Stratex-Server, Oracle Server 1, IntelX-Server, FRIDAY host, VyralX-Server | 18 min (T+17 – T+35m) | CHAT-2 (Stratex), CHAT-3 (Oracle), CHAT-4 (IntelX), CHAT-5 (FRIDAY), CHAT-6 (VyralX); CHAT-1 triggers POST_HOC_CI |
| 9 | CHAT-1 | TASK-AUD-FALSE-16-2026-12 (Phase 3 Board Update & Count Post) | Programme Board Repo | 5 min (T+35 – T+40m) | CHAT-1 commits board update and posts aggregate count line |

## Part 3: Evidence Contract Per Item

### Common Evidence Contract (All Items)

Five Mandatory Pieces: All items must yield (1) merged commit, (2) CI run (with POST_HOC_CI permanent label allowed where a fresh green CI run on the exact deployed SHA substitutes for missing/expired historical CI — Piece #2 only), (3) deploy proof on the current production host, (4) a genuine behavioural probe (not a /health or 200 OK ping — /health or 200 OK pings are strictly forbidden), and (5) independent verdict.

Validity: All evidence must be valid on the current production host and within the 30-day TTL (expiring 2027-01-03; evidence tied to retired/old hosts is INVALID).

Execution Standard: Probes are read-only / non-destructive (probes/<TASK-ID>.sh executed via probe-runner.sh where applicable).

### Item-Specific Evidence Rules

TASK-VYR-034-TOMBSTONE-2026-12: The evidence pack is the tombstone audit confirming active config flags are disabled, 0 active cron/timer/worker/webhook hooks point to the retired path, and 0 executions exist in the last 7 days of logs.

TASK-AUD-FALSE-16-2026-12 (FALSE-16 Audit): Runs the 4 strict steps in order (Step 1 Code & Merge Provenance via git log --grep, Step 2 Current-Host Deployment via host manifest and git merge-base, Step 3 Existing 5-Piece Evidence Audit applying POST_HOC_CI, Step 4 Live Behavioural Sanity Check), stopping as soon as a terminal verdict is forced.

Verdicts: DEMOTION_CONFIRMED (CONFIRMED-FALSE), DEMOTION_WRONG_RESTORE (CLAIM-STANDS), or NEEDS_REPROBE_UNDER_THE_120_PROGRAMME (PARTIALLY-SUPPORTED / WEAK).

Pre-Flight Guard: The 16 IDs (FALSE-01 through FALSE-16, marked [UNCONFIRMED] until pinned) are sourced directly from the demotion commit on the YAML board repo and GitHub Issue demotion log. If the live YAML board currently shows a different number of FALSE items, halt launch immediately.

## Part 4: Count Rule & State Transitions

Baseline Preservation: The production-verified count STAYS 6 until probes are executed and independently checked. A claim alone never changes a count.

Re-Probe Aggregation (CHAT-1): After the 6 re-probes complete (~10 min), CHAT-1 posts the count-correction line:

Outcome A (Tombstone passes + all 5 live pass): Active count becomes 5, because TASK-VYR-034 is formally RETIRED and removed from the active verified pool (6 is the total historical entries processed). TTL expires 2027-01-03.

Outcome B (Tombstone passes + F live re-probes fail): ActiveCount = 5 − F. Failed items demoted to STALE_UNVERIFIED or REGRESSION_OPEN.

Outcome C (Tombstone fails as RETIREMENT_DEFECT): ActiveCount = 5 − F, with TASK-VYR-034 excluded as a defect (SEV-2).

(This corrected count serves as V_BASE for the FALSE-16 audit).

FALSE-16 Aggregation (CHAT-1): After the FALSE-16 audit (~40 min), CHAT-1 posts the aggregate correction:

Outcome A (All 16 confirmed): VERIFIED = V_BASE.

Outcome B (R restored directly): VERIFIED = V_BASE + R.

Outcome C (K reclassified to WEAK): VERIFIED = V_BASE + R, WEAK queue → 120 + K, FALSE pool → 16 − K.

Filing a Demotion or Status Change: A demotion or status change is officially recorded only via:

- Verifier's one-line completion post with verdict (FAILED, FAILED_RETIREMENT_DEFECT, or DEMOTION_CONFIRMED) and reason code.
- YAML board status update (STALE_UNVERIFIED, REGRESSION_OPEN, RETIREMENT_DEFECT, or FALSE locked with audit_confirmed_2026-12-04).
- Ledger row / 5-piece evidence attached.
- CHAT-1's published count-correction line (a count never changes on a claim alone).

(For VYR-034 failure, open TASK-VYR-034-CLEANUP-2026-12 immediately).

## Coordinator Pre-Flight Checklist & Combined Window

Pin 16 IDs: Extract and verify the exact authoritative 16-ID list (FALSE-01 to FALSE-16) from the YAML board demotion commit and GitHub Issue demotion log. Assert live board count equals 16 FALSE items before launch; if not, halt launch.

Access Verification: Confirm write/PR access to YAML board and GitHub Issues, read access to all repos, CI trigger access to run POST_HOC_CI, and SSH/read-only access across all 5 production hosts (Stratex-Server, IntelX-Server, Oracle Server 1, VyralX-Server, FRIDAY-Server).

Non-Author Eligibility: Enforce that verifier chats claim only items they did not author.

Combined Window: ~50 minutes total wall-clock (~10 min for the 6 staleness re-probes locking V_BASE, followed immediately by ~40 min for the FALSE-16 audit) before the 120-WEAK programme starts.
