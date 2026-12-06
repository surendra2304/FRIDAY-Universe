# TRAFFIC agent (TASK-EARN-058)

Standalone earning agent (NOT inside Cortex) that plans and drafts traffic
assets for FRIDAY Universe earning products across Pinterest, Quora, Medium,
blog, X, LinkedIn, and Fiverr Briefs, and keeps a views/clicks metrics ledger
as evidence.

- `traffic_agent.py` — channel registry + cadences, deterministic weekly
  planner, hard publish gate, metrics ledger.
- `test_traffic_agent.py` — gate and arithmetic tests, including failure cases.
- `first-assets-drafts.md` — first drafted assets (NOT posted).

**Live leg is HELD by design:** publishing refuses unless the channel account
is configured AND owner approval is recorded for the asset. Account creation
and live posting are owner-only; no asset in this package has been posted, and
no views/clicks exist yet. Metrics are recorded only from real measurements.
