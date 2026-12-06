<!-- FILED 2026-12-05 by coordinator from the Gemini gate lane's final output (conversation app/be327f79f8dee273), transcribed verbatim from the browser report between VERDICT-BEGIN / VERDICT-END.
Material gated: hub-routing package (reviews/hub-routing-reprobes-false16-2026-12-05.md, sha d6f5f2bc) against the gated pin-recovery specification (sha cdac8381), fed as chunks hr-a/hr-b + sp-a/sp-b/sp-c.
Lane behaviour note: the lane issued a PREMATURE verdict after sp-b (before sp-c and before GATE NOW); it was corrected in-conversation, Gemini confirmed "Premature verdict disregarded", sp-c was then delivered, and THIS verdict is the post-GATE NOW verdict on the complete specification. The premature text was not filed and does not count.
COORDINATOR DISPOSITION: the routing package is REVISE — it must NOT be posted to hub #3631 in its current form (the package's own status line said posting rides a follow-up watch run; this gate blocks that). Corrections owed before any posting or use: (1) squad order to the specification §11 order (FRG-037 second, STR-094 third); (2) every "git rev-parse HEAD" evidence line replaced by pin recovery from the task's own original verification record under the specification's failure tokens; (3) FUT-033 commit from the record only, no git route; (4) the VYR-034 short-form completion line completed or removed (the blank CI# field). No probe runs under this package. production_verified false for all six. -->

# Independent Gate Evaluation: False-16 Hub-Routing Package

**Overall Verdict: REVISE**

### Section-by-Section Verdicts

- **Part 1 (Claim & Completion Post Text): REVISE** — Fails to enforce pin recovery from original verification records by substituting live `git rev-parse HEAD` execution commands across all items, carries an incomplete/blank completion field for VYR-034 (`CI#`), and leaves pin sources unspecified.
- **Part 2 (Squad Assignment Table): REVISE** — Violates the mandatory execution order specified in §11 of the pin-recovery specification (VYR-034 → FRG-037 → STR-094 → FUT-033 → P12-03 → P14-10) by sequencing STR-094 ahead of FRG-037.
- **Part 3 (Evidence Contract Per Item): APPROVE** — Correctly enforces the five mandatory evidence pieces, prohibits `/health` or `/openapi.json` pings as behavioural substitutes, and sets up proper constraints including the `POST_HOC_CI` label rule.
- **Part 4 (Count Rule & State Transitions): APPROVE** — Properly maintains the `V_BASE` invariant until execution/checks complete, enforces non-author verifier rules, and defines valid state transitions.

### Numbered REVISE Register

**1. Execution Order Mismatch (§11 Violation):** The squad assignment table incorrectly sequences STR-094 ahead of FRG-037, violating the specification's required order (VYR-034 → FRG-037 → STR-094 → FUT-033 → P12-03 → P14-10).

Evidence Quote (Part 2):
```
| 2 | CHAT-2 | TASK-STR-094-REPROBE-2026-12 | Stratex-Server | 5 min | Re-Probe Verifier |
| 3 | CHAT-3 | TASK-FRG-037-REPROBE-2026-12 | Oracle Server 1 | 8 min | Re-Probe Verifier (Critical Path) |
```

**2. Live Commit Substitution vs. Verbatim Record Pins (§1.2 & §4.1 Violation):** The package prescribes live `git rev-parse HEAD` execution against production servers rather than mandating that `merged_commit_sha` pins be retrieved verbatim from each task's original verification record.

Evidence Quote (Part 1, Item 1):
```
1. Deployed Commit: <git rev-parse HEAD on VyralX-Server>
```
(Similarly prescribed across Items 2 through 6 for Stratex-Server, Oracle Server 1, IntelX-Server, FRIDAY/voice host, and production host).

**3. FUT-033 Git Fallback Violation (§2.4 & §8.3 Violation):** Item 4 prescribes a live `git rev-parse HEAD` on IntelX-Server, directly violating the governing rule that IntelX-Server has no git repository and its commit SHA must come solely from the record without any git repository fallback.

Evidence Quote (Part 1, Item 4):
```
1. Deployed Commit: <git rev-parse HEAD on IntelX-Server>
```

**4. Unspecified / Incomplete Field Gap (Unknowns Never Approve):** The package leaves the CI completion field uncompleted/blank for VYR-034, representing an unspecified gap that violates record completeness standards.

Evidence Quote (Part 1):
```
Completion: CHAT-1 | TASK-VYR-034-TOMBSTONE-2026-12 | COMPLETED_RETIRED | ref:TASK-VYR-034-TOMBSTONE-2026-12 | Deployed SHA:  | CI#
```

### Gate Notice

This gate approves a routing package only. It runs no probe, recovers no pin, inserts nothing into any YAML, and `production_verified` stays false for all six tasks.
