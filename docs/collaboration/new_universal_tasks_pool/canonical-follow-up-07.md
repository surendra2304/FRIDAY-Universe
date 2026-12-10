# Second pass: 54 Forge and IntelX scope comparisons

Rechecked the original requirements for partial and distinct rows in the [Forge/IntelX source ledger](review-batch-19-sources.csv). Preserve measurable clock, outbox, task-route and worker receipt behavior. Unnamed self-upgrade requests remain on hold pending a concrete problem and safe evidence path; this is not a license to perform an arbitrary modification or deploy. Do not infer current live writer identity or revive an older source claim with missing prerequisites.

Four new designs focus on instantiated timeout, durable outbox acknowledgment, bounded local task entry and asynchronous worker admission. Existing equivalent fixtures cover the remaining mapped requirements. No live actions, tests or source-pool changes.
