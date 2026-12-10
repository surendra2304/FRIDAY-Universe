# UTP-169: eliminate two unsafe behaviors from a cleanup preview

[Review-branch fix](https://github.com/surendra2304/FRIDAY-Universe/commit/2a950ebe0b4bb8730b923a59764fc4b60691cbd4)

A critical synthetic volume exposed two defects in the normal disk guard CLI. A dry run could call the configured alert path and consume its cooldown. Also, accepting both preview and apply flags could allow the apply path. Both regression cases were first observed to fail with mocked delivery and apply boundaries. Neither an actual alert nor a deletion was attempted.

Both cases now pass. A preview reports the disk condition, with no delivery and no cooldown consumed, and rejecting conflicting flags happens before any cleanup workflow runs. An owned fixture file was left byte-identical. The tests run using `python -m unittest discover -s tests -p 'test_disk_guard_dry_run.py'` at the code review revision.

**This fixes the preview safety boundary only.** The complete UTP-169 headroom estimator still needs per-volume checks, inode deduplication, and sufficient/insufficient-capacity evidence. Nothing was deployed. No actual storage or configuration was changed.
