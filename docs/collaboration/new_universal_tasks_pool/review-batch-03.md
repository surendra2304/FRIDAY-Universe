# Review batch 03: ten parallel agent lanes

Voice input and output are independently measured before routing a voice request to a specialist. None of the other agents waits on that voice gate for its own baseline. These are executable scenarios, not test results or production work already performed.

| Lane | Independent scenario | Record |
| --- | --- | --- |
| FRIDAY | Hear, understand and produce audible speech | UTP-023 |
| Memora | Revocation survives warmed caches and restart | UTP-024 |
| Inference | Provider fallback never crosses tenant boundaries | UTP-025 |
| IntelX | Source intake resumes without double delivery | UTP-026 |
| Futuris | Incomplete coverage is not a measured zero | UTP-027 |
| Stratex | Late demo fill is reconciled once | UTP-028 |
| Forge | Consumer returns to a working revision after rollback | UTP-029 |
| Sentinel | Approval recovery never repeats execution | UTP-030 |
| Cortex | One scoped outcome survives event replay | UTP-031 |
| VyralX | Failed render resumes without duplicate or unlicensed output | UTP-032 |
| Integration | One blocked lane does not stall independent work | UTP-033 |

Historical source IDs are trace references, not evidence that behavior currently passes. Five assignments redesign an existing concept; six document a distinct gap. FU-0801/0802 remain historically source-incomplete; UTP-031 has its own scoped criteria instead of inferring missing historical requirements. Severe conditions use disposable fixtures; normal read-only or reversible checks can later confirm behavior on the real user paths when safe.
