# FRIDAY release maintenance evidence review (no deployment authority)

This is a review-only runbook. Do not run remote mutations, send live probes,
touch a database, inspect audio or credentials, change admission, or restart
a service merely because the package passed CI. A complete offline review is
not approval, and liveness is not functional acceptance.

## Known current blocker

On 2026-12-24, authorized read-only Server3 metadata showed checkout HEAD
`6f2a652671ec43dab4876d1a0b17e0c0e702bb60`. Worker tracked and working blob
`6df6ce9b6a3fcdeea59ca275ac31afec2eaac32b` matches GitHub, but live API
working blob `cd86ad5ce0a3ad3c4b18da2b9d97c50d2c7076d0` differs from tracked
`7ead31cd54b28467be3abd7ab8ad08cca0436134`. The latter was not found in the
reviewed Git history as the actual live API working blob. Both currently
packaged rollback paths differ from the live worker/API bytes. The old worker
does not expose the reviewed local SDK drain marker. Neither service uptime,
zero direct child PIDs nor an empty log proves admission is closed or rooms are
empty. This remains **blocked**.

## What a separately authorized operator must establish

1. Agree a limited maintenance window and identify the service owner. The
   approval must bind the exact release-plan digest and scope. Do not stop the
   service to create an appearance of zero rooms.
2. Independently establish actual process entrypoint/import roots, start
   times and PIDs, including the active API and worker, not simply a Git HEAD.
   Record metadata only. Inventory every service-owned file from the reviewed
   code/static-asset allowlist, split API versus worker-owned paths, Git blob,
   SHA256, byte count and regular-file mode. Verify complete inventory and
   repeat hashes after admission closure. No symlinks, unreviewed paths,
   credential files, runtime config/secrets, cache, logs, recordings, user
   data, dumps or databases. Existing immutable reviewed static assets are
   hash-only metadata in the receipts. Unexpected files must be classified in
   a separate review; a source extension alone does not mean content is safe.
3. For the modified live API, capture **only independently reviewed source**
   as a restricted code-only rollback artifact during the approved window;
   inspect for accidental secrets before any transfer. Do not copy a whole
   live directory or any database backup. The observed live preimage must
   match the sealed rollback inventory exactly, including uncommitted source.
   Rebuild/seal a new rollback manifest if it does not. Keep the known exact
   live worker revision separately. Do not overwrite the existing reviewed
   quarantine archive or call it the live rollback.
4. Establish actual admission closure and pending/active job zero using a
   trustworthy mechanism. On the reviewed drain-capable worker, use its
   current process-instance / nonce / PID-bound fresh SDK receipt and keep
   the marker latched through maintenance. The **old** worker cannot supply
   that receipt; require independently authorized external admission
   maintenance and authoritative room metadata instead. A distinct observer
   must confirm all rooms in scope are zero, no audio access, after admission
   closure, bound to the same process generation. If either source is
   unavailable, do not proceed.
5. Keep UI unchanged for this plan. If changing the UI, independently pin
   its actual current state and review a separate exact rollback plan.

## Offline executable structural gate

Use only already-collected, secret-free JSON metadata and independently
authenticated digest pins. No network or service access is performed:

```text
python FRIDAY/scripts/review_live_release_evidence.py   VERIFIED_LOCAL_ARTIFACT_DIRECTORY REVIEWED_METADATA_JSON   --plan-sha256 INDEPENDENTLY_PINNED_PLAN_DIGEST   --evidence-sha256 INDEPENDENTLY_PINNED_METADATA_DIGEST
```

The schema is deliberately strict and demonstrated by
`LiveReleaseEvidence.fixture` in `test_release_worker_separation.py`.
Receipts contain only metadata; the checker independently validates all
four archive bytes, exact mode and family separation, then requires the
live preimage to equal the rollback files. The snapshot includes a repeat
canonical inventory hash; approval binds the sealed manifest; distinct
maintenance and room receipts must be fresh, same worker generation,
zero jobs/rooms, admission closed, no uncertainty and no audio accessed.
Caller-supplied JSON and digest pins are not proof of their own authenticity;
the owner/operator must independently authenticate these receipts. A
structurally passing result always has `operation_authorized: false` and
`functional_acceptance: false`.

After separately authorized release, while maintenance and admission closure
are still in force, collect **new** independently pinned post metadata.
The same checker requires actual candidate inventory (not just Git HEAD),
worker/API process identities, preserved UI, and fresh local metadata
liveness. Signed voice issuance remains off. Do not run provider/DB or
actual audio checks under this contract. If evidence or liveness fails,
stop; follow the previously independently verified rollback plan. Keep the
successful pre-review receipt linked to the later post-review. Functional
owner acceptance remains separate and requires its own authorized testing.
Never reopen admission on a green package/test or structurally valid receipt
alone.

## Next decision

Approve a brief scoped FRIDAY maintenance window **only when** an
independent admission/room observer and actual secret-free code rollback
capture can be arranged. Until then preserve the existing installation.


## Review-only source metadata collector and room receipt adapter

`collect_release_source_metadata.py` may be run only on a separately
authorized local source root, after an independently reviewed, digest-pinned
allowlist is supplied. It emits hashes, byte lengths and Git modes only; it
does not create a rollback archive. It rejects unknown files without opening
them, symlinks at every path component, hardlinks, special files, hidden paths,
credential/runtime extensions, changed mode, oversized data, missing paths,
and source changed during or between two observations. Generated
`__pycache__` directories are not traversed. Existing immutable JSON/static
WAV assets require an exact reviewed SHA256, never decoded or played.

Allowlist format (synthetic metadata example only):

```json
{"schema":"friday-reviewed-code-paths/v1","paths":{
 "api/server.py":{"kind":"source","git_mode":"100644","immutable_sha256":null},
 "voice/livekit_worker.py":{"kind":"source","git_mode":"100644","immutable_sha256":null}
}}
```

The actual allowlist must be a complete independently reviewed current source
inventory from the exact authorized repo/path scope, not this two-file
example or guessed from the candidate. Every path is relative to the
authorized code root. The selected root must be an absolute path without
symlink ancestors. Unknown extra code may justify revising the allowlist
after human review, not silently omitting it. Run the collector by:

```text
python FRIDAY/scripts/collect_release_source_metadata.py   AUTHORIZED_LOCAL_CODE_ROOT REVIEWED_ALLOWLIST_JSON   --allowlist-sha256 INDEPENDENTLY_PINNED_ALLOWLIST_DIGEST
```

The result intentionally sets `secret_exclusion_reviewed:false`,
`running_process_import_identity_verified:false`,
`rollback_artifact_created:false` and `operation_authorized:false`.
A code file can contain sensitive text even if its extension is .py; hashes
do not certify the contents. Human-reviewed source-only rollback capture,
secret exclusion and actual imported-path verification must be independently
documented before passing the earlier evidence checker.

The existing FRIDAY `GET /api/voice/diagnostics` returns last-session
counters, speech-worker heartbeat and configuration, **not** authoritative
current room count or complete admission state. Do not convert these,
process child counts, health, empty logs, or missing receipts to zero.
The LiveKit token/owner issuance path can actually create a room dispatch and
is not a read-only probe. The active old worker lacks the reviewed local
SDK drain status helper.

An independently authorized operator must obtain a genuine aggregate count
for all FRIDAY voice rooms from an authoritative room-service metadata
source, with no room names, identities, audio, or transcripts in the receipt.
Do not call room issuance or use this adapter to fetch provider data. If
an authorized aggregate source is not available, the release remains
blocked. `normalize_room_metadata` accepts only the exact
`operator-room-count/v1` aggregate plus separate current verified
maintenance evidence (see `IndependentRoomMetadata.fixture` in
`test_collect_release_source_metadata.py`). It verifies distinct observer,
same worker generation, complete scope, fresh times after established
admission closure, no active/pending jobs and no audio access. It faithfully
preserves nonzero counts; the final review gate blocks nonzero rooms.
An adapter result is structural data, not provider attestation or authority.
