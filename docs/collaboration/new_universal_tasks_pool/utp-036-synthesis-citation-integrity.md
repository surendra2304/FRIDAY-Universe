# UTP-036: IntelX synthesis fallback citation integrity

[Review branch implementation and regression](https://github.com/surendra2304/FRIDAY-Universe/commit/bacc80d6d517a19585dc7b793823d019b24d3f00).

Before: with a simulated provider failure, the fallback turned an active claim missing its source into a high-confidence key finding despite citation rejection. After: the rejected claim is omitted from the structured findings and preserved only as explicitly unverified in the report appendix with a reason. The separate extractive fallback also uses the grounding filter.

The new regression failed against `6c661b5`; after the repair, all 23 focused tests passed with outbound socket connections disabled. The published product tree matched the tested tree. This is isolated component evidence, not Oracle, real-provider, owner-server staging, or deployment proof.
