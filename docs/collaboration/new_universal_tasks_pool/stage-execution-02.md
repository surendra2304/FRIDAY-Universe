# Stage checkpoint 02: real subtitle rendering and reopened disposable stores

The original 2,100-item review remains closed. UTP-276 is one newly discovered output-integrity requirement, bringing the active pool to **276 definitions: 249 redesigns and 27 new**. These are not counts of workflows implemented or deployed.

## VyralX UTP-276: actual local FFmpeg preview passed

[Renderer fix](https://github.com/surendra2304/FRIDAY-Universe/commit/2217393e735ad0ec4b80de43c1bfc77c184e82d3). The normal render function now writes into a temporary sibling directory and moves the result to the final path only after a successful render. Previously a failed input removed the previous completed destination. Three new cases passed:

- **Actual artifact:** the real caption generator and FFmpeg renderer produced a 1080×1920 short from owned generated video and a 440 Hz test tone. Independent decoded frames contained caption pixels only during the declared cue. The decoded original and result both measured 440 Hz with RMS ratio 1.0000; the artifact had one audio stream and no added narration.
- **Real corrupt input:** a failed FFmpeg run preserved the earlier destination bytes. This reproduced the previous deletion defect before the patch.
- **Controlled timeout:** the temporary partial output was removed while the previous destination remained intact. The two equivalent legacy command/timeout tests also passed when run independently, not the DB-backed worker suite.

This accepts the scoped render/replace task only. It is partial evidence for UTP-010 and UTP-032: the full render queue, rights review, publishing sink and real speech were not exercised. No upload or externally visible publication occurred.

## Sentinel UTP-217: actual local persistent approval fixture passed

[Fixture code](https://github.com/surendra2304/FRIDAY-Universe/blob/6d3286e6ce682a8e7aa5a3b3b2b74ce790d32d5c/Sentinel/tests/staged/test_offline_approval_lifecycle.py). Three local tests exercised the real approval manager, real SQLAlchemy persistence and a disposable SQLite file. A valid grant survived closing and reopening and permitted exactly one counted no-op; the consumed state was still visible after another reopen. Pending, changed, expired, declined and unrecognized fixture requests produced no effect. This was not an actual execution, notification, production Oracle store, concurrency, or deployed policy test.

## Memora UTP-017 / UTP-038: persisted local sharing and revert passed

[Fixture code](https://github.com/surendra2304/FRIDAY-Universe/blob/6d3286e6ce682a8e7aa5a3b3b2b74ce790d32d5c/Memora/tests/staged/test_offline_scope_reopen.py). Two tests used the actual ORM, scoped SQL query and promotion service in a disposable database: private, shared and universal visibility each matched the fixture readers across fresh connections. Revocation removed the scoped reader, left the unrelated record intact, and linked the demotion audit to the original promotion. Native vector ranking, cache invalidation, production database and owner data were not exercised.

### Reproducibility

Run the respective `tests/staged` suites from the Sentinel and Memora project roots with the repo requirements installed and no inherited credentials. The test used the [official SQLAlchemy 2.0.28 distribution](https://pypi.org/project/SQLAlchemy/2.0.28/), digest verified against the published release, in the isolated execution environment. The renderer test is `python -m unittest discover -s tests -p test_stage_atomic_subtitle_render.py` from VyralX with local FFmpeg and FFprobe.

No historical pool or main changes, production service changes, live traffic, or deployment.
