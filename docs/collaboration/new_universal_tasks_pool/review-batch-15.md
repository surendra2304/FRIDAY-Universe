# Review batch 15: correct early provenance and verify coverage mechanically

The [source ledger](review-batch-15-sources.csv) adds 26 cited early records, adjusting mappings where the old title or handoff did not match the queue requirement. Examples: Cortex FU-1311 belongs to escalation-ratio evidence, not a CRM update; Futuris FU-1678 belongs to scheduler/scoring evidence, not forecast availability; and Memora FU-1322 does not prove reconnect recall. Related fixture designs remain independent rather than being erased or falsely credited against the wrong source.

The offline validator now checks that source ledger IDs are unique across batches, every recorded row has a pointer and disposition, and every referenced queue task exists. Passing the pinned Muse index also detects unknown indexed assignments and reports the exact denominator. A review candidate table is deliberately not counted. Coverage records include holds and partial follow-ups, not a live acceptance count.

The result is **1,124 of 2,100** historical source assignments documented; **976** are not yet logged. The pool stays at 56 definitions. No product behavior was exercised.
