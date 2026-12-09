# Review batch 04: preserve concrete reliability checks, not stale reruns

Sources: pinned [Muse redesign directory](../muse_execution/redesign), read at the pool's source snapshot. These are task decisions, not test outcomes.

| Muse assignment | Decision and owner impact |
| --- | --- |
| Inference FU-0081 | Redesign as UTP-034. Test quota boundaries with small synthetic limits instead of spending the owner's quota or using provider throttling as a success signal. |
| Forge FU-0142 | Redesign as UTP-035. Recovery must retain the persisted graph, not treat a missing dependency graph as completed work. This is distinct from rolling back a delivered tool. |
| IntelX FU-0096, FU-0100 | Combine in UTP-036. Preserve raw evidence and prevent unsupported output from becoming an owner-facing finding. The pinned source cites a historical entailment cutoff and specific re-audit script; verify those separately against the current revision before claiming compatibility. |
| Cortex FU-0013 | Redesign as UTP-037. Keep the precise rejection contract; separate service identity and live deployment proof from the disposable test. |
| Inference FU-0234 | Keep as duplicate timing evidence, not a new execution claim. The ~9k-token timing capability already has UTP-018; do not guess additional scope from the title. |
| VyralX FU-0001, FU-0061–0063, FU-0278 | Leave retired formats as history. The VYR-034 excerpts serve different evidence-reconciliation purposes but do not justify rebuilding the retired voiceover pipeline. |
| Integration FU-0009 | Keep as a lineage-only container. Five claims point to four child records; never count the parent as independent execution or a blanket pass. |
| Integration FU-0079, FU-0083 | Keep the successor relationship in history. Treat REL-052 as CI-only evidence follow-up, not a production verification or a reopened REL-042 task. |
| Forge FU-0138–0141 | Defer final disposition for this set until the referenced successor scopes are compared. A shared evidence gap or batch label alone does not establish duplicate behavior. |

This batch makes no claim about behavior on live systems. New checks are independent and do not wait for FRIDAY voice.
