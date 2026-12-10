# IntelX UTP-274: staged watch handoff survives a lost acknowledgment

[Local handoff fix](https://github.com/surendra2304/FRIDAY-Universe/commit/8919d39f05ed96c6fcf05b2d325477c492997a0c) and [complete-receipt follow-up](https://github.com/surendra2304/FRIDAY-Universe/commit/3730923b5756ae2d2536a33d55e68a6ed928078a).

The actual WatchService parsed one owned RSS story, wrote one real envelope and passed the same evidence through the actual local OutboxShipper. The lost acknowledgment occurred after a successful local file append. Before the fix, the retry duplicated the local note; it now acknowledges already-written identical evidence without creating a second note. Conflicting contents with the same receipt ID are rejected before append. An incomplete destination is not changed or counted as complete by the audit.

Four new offline regressions and 14 existing local outbox tests passed. The new integrated fixture checks the source reference, exact observed envelope and independent destination count on reopen. No remote transport was constructed. Host-level crash durability, concurrent writers, remote shipping and real recipient delivery are not covered.

Re-run the new cases from IntelX with `python -m unittest discover -s tests -p test_local_watch_outbox_handoff.py`. Use local fixtures only; no external sources, credentials, senders, or accounts.
