# Source recovery check and fixture preflight

Read all 29 individual dated rebuild records for the [source-gap list](review-batch-09-sources.csv), after comparing gate and design summaries. Their full historical contracts and proof bindings still are not established. The 27 design-summary records explicitly retain gaps. Two Stratex evidence leads sharpen what can be tested independently:

- [FU-2073 source record](../rebuild-programme/reviews/surge-2026-12-05/task-str-fwd-010-record-surge-2026-12-05.md) describes why the old close guard can miss equivalent side spellings. The pinned helper compares uppercase strings rather than normalizing equivalent paired terms. UTP-094 describes a synthetic archive read-back test of this difference. It does not validate the historical live result or reactivate any venue.
- [FU-1584 source record](../rebuild-programme/reviews/surge-2026-12-05/task-p22-463-record-surge-2026-12-05.md) and [dated evidence](../TASK-P22-463-EVIDENCE.md) establish what was reported for that run, not the authoritative acceptance branch selector for future runs. Keep the old branch blocked; UTP-049 has independently specified fixture inputs and expected outputs.

## Candidate test sources, inspected but not run

These files exist at the pinned revision. A test's existence does not mean it passed or fully covers a redesign. Before execution, verify import-time behavior and confine environment, sockets, stores and notification sinks to a disposable workspace.

| Lane | Candidate source | Limit to preserve |
| --- | --- | --- |
| FRIDAY | FRIDAY/voice_acceptance/README.md | Documented participant joins a real room by default. Use only a test room; owner acceptance needs a separate consented check. |
| Stratex | Stratex/tests/test_real_engines_demo_only.py | Forbidden-client factory covers a handler path; not every config input. |
| VyralX | VyralX/tests/test_qa_gate_runner.py | Injected runner checks parsing and rejection, not a full video review. |
| Inference | Inference/tests/test_inf008_failover_drill.py | Scripted providers provide fallback groundwork, not full deployed schema proof. |
| Memora | Memora/tests/test_mem013_memory_promotion.py | Confirm disposable identity and storage fixtures before using. |
| IntelX | IntelX/tests/test_standing_watches.py | Fake fetcher, no live delivery or real data store. |
| Futuris | Futuris/tests/test_fut017_standing_accuracy_scoring.py | Throwaway SQLite footing, not deployed database or scheduling proof. |
| Forge | Forge/tests/test_frg013_completeness_backstop.py | Confirm local workspace boundary and stub recovery before using. |
| Sentinel | Sentinel/tests/security/test_approval_policy_tiering.py | Ensure real notifications cannot run. Use counted no-op actions only. |
| Cortex | Cortex/tests/unit/test_rel047_decision_matrix_completeness.py | Local test client, not host identity or deployed decision-log evidence. |

No agent test or live workflow ran. Original pools and main were not modified.
