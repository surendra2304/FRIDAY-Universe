# Cortex UTP-275: a populated but invalid score is not evidence

[Review-branch fix](https://github.com/surendra2304/FRIDAY-Universe/commit/71df67e2475c603d3626f8f9f30a857e25216353)

The actual local decision scoring route previously stored malformed scores. Now it refuses unsupported/non-finite values before any mutation, distinguishes missing input from invalid input, and rejects an unknown criterion. Valid prior values and the expected recommendation remain unchanged. The new suite covers actual local HTTP behavior and separately verifies non-finite direct inputs.

**Three new tests and four existing recommendation tests passed.** The subsequent combined isolated pass ran **102** checks across all ten agents and the shared disk guard, including the direct FRIDAY-to-Cortex fixture and the local IntelX handoff. This is an offline regression and component baseline, not 102 finished tasks, live workflow coverage or a deployment. The only affected stores were disposable fixtures.

Run the focused suite from Cortex with `PYTHONPATH=apps/api/src python -m unittest discover -s tests/unit -p test_recommendation_score_integrity.py`.
