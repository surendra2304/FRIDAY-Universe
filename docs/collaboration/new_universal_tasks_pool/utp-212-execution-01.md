# Futuris UTP-212: conflicting measured data no longer resolves by row order

[Review-branch fix](https://github.com/surendra2304/FRIDAY-Universe/commit/1dffb4ced80387e2556eab8e197f0ec8679d67ed)

Against the actual OutcomeResolver and Forecast schema, conflicting rows with the exact same latest timestamp previously returned either value depending on their order. Invalid latest values also failed to defer consistently. The measured-value rule now defers conflicts and invalid values while still resolving agreeing repeats. No target was registered outside the disposable fixture.

Four offline cases now pass, including both input orders, duplicate agreeing values, invalid latest data and refusal of an unregistered target. Run from Futuris using `python -m unittest discover -s tests/evaluation -p test_measured_resolution_conflicts.py`.

This closes the named **offline measured-resolver checks only**. The historical separate synthetic median/range requirement in UTP-168 is still open. No score persistence, production input fix, production readiness, or deployment was claimed.
