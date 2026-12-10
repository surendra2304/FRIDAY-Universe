# Review batch 14: compare repeated source IDs without losing scope

The [source ledger](review-batch-14-sources.csv) compares 88 previously unlogged records in 44 groups with the same source ID, lane, assignment and exact acceptance text. It also compares their evidence, inspection, dependencies, instructions and verification fields. Sharing acceptance text is not sufficient to dismiss differences in proof or affected environment; unresolved groups remain follow-ups, not final decisions.

Three distinct requirements become UTP-054–056: graceful local inference shutdown, stale-scan awareness despite a fresh demo heartbeat, and decoded preview quality rather than a render file hash. Earning-side rows that do not align with the ten-agent execution queue are held for separate scope review; this does not delete those rows or authorize platform actions. Other mapped checks are related and do not substitute for the original source.

Total documented source decisions, holds or follow-ups: **1098 of 2,100**. No live product tests or changes to either historical pool.
