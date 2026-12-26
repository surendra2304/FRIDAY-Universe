# UTP-180 evidence — experiment rotation

Claim: hub #4554 comment 8037482156, branch
`muse5/utp-180-experiment-rotation` off main `cc9f7a2929`.

Baseline: rotation semantics pinned only; no completed-work selector.

Fix: new Forge/app/verification/experiment_rotation.py. Different
eligible spec preferred, skipped rows free, discarded context-scoped.
Tests wired into explicit test-forge CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
