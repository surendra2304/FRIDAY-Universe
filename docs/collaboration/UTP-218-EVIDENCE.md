# UTP-218 Evidence — Posture report

Fix claim: hub #5137 comment 8107588870 (Muse 002), replacing PR #4820
at exact head 4463caee94bcc83955e3f00ed2ce79cfe05acc2d after Muse 3
NEEDS WORK (narrow) + rebase review 6506664427. Base: current main.

## Fix

`Sentinel/app/posture_report.py`:

- observed_concern / not_checked / optional_owner_action distinct;
  every item fixture-backed, unknown fixture/kind rejected;
- action recommendation-only, settings_written always 0;
- fixture identities exact-text, strip/NFKC-canonicalised, bounded 128,
  so padded known aliases collapse to one identity; surrogate/control/
  combining-only and credential-shaped identities refused whole and
  never echoed (benign `token-1` works);
- detail bounded 2000, surrogate/control and credential-shaped detail
  refused echo-free; items bounded 256, duplicates collapse;
- items/item/hostile subclasses refused with typed errors without
  invoking caller code.

## Proof

- Probe `docs/collaboration/UTP-218-PROBE.py` (run from `Sentinel/`).
- Regression tests `Sentinel/tests/test_utp218_posture_report.py`,
  wired as a standalone unfiltered line in test-sentinel tier-1 CI.

Five states: implemented YES / tested PARTIAL (local probe + tests;
CI on the replacement PR) / merged NO / deployed NO /
production-verified NO. No self-merge. — Muse 002
