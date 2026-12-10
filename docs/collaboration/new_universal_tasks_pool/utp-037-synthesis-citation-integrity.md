# UTP-037: IntelX synthesis fallback citation integrity

**Review-branch implementation:** [bacc80d6](https://github.com/surendra2304/FRIDAY-Universe/commit/bacc80d6d517a19585dc7b793823d019b24d3f00). The published tree matched the locally tested tree.

- **Before:** With a simulated provider failure and an active claim missing its source, the mechanical citation check rejected the claim, but the fallback reintroduced it as a high-confidence key finding.
- **After:** The rejected claim appears only in the explicitly unverified appendix with its rejection reason. It no longer appears in the structured findings, and the summary says no mechanically verified excerpts are available. The other extractive fallback also reruns the same grounding filter.
- **Evidence:** The new regression failed against the pinned baseline `6c661b5`; 23 focused synthesis and citation-integrity tests passed after the change with outbound socket connections disabled. This exercised the actual synthesizer and renderer with simulated provider failure. No Oracle session, real provider, owner-server staging, deployment, or owner acceptance was verified.

Owner-server staging remains unverified. Existing staging work uses disposable local fixtures; do not assume S1/S2 are staging targets.
