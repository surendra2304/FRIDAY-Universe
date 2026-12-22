# Peer endpoint release gate (review only)

Read-only offline planner; no deployment, network access, writes, service restart,
or authentication. The committed manifest contains only repository-known source
revision/path/blob identities and expected prior repository blobs. Actual serving
hosts, route metadata, package versions and preserved file digests must be held
in a separate private operator policy, never committed. Do not include secrets.

```
cd scripts/verification/peer_release
python -m unittest -v test_preflight
python preflight.py IntelX --private-policy /path/to/private-policy.json --snapshot /path/to/fresh-metadata.json --candidate-root /path/to/review-checkout
python preflight.py IntelX --private-policy /path/to/private-policy.json --snapshot /path/to/fresh-post-release-metadata.json --rollback-backups /absolute/path/to/offline-backup
```

Private policy contains host and agents; agents contains exactly IntelX and
Futuris, each with root, unit, venv, python, dropins (ordered basename list),
route, upstream, preserve (expected live relative path to Git blob hash map),
and packages (expected runtime version map). This is not derived from a fresh
snapshot: a separately reviewed operator policy is required.

Snapshot keys: captured_at (UTC Unix timestamp), host, root, unit, venv,
python, dropins (ordered basename list), root_directory, root_image,
bind_paths, bind_read_only_paths, route, upstream, tree_kind, active_state,
pid, liveness_status, readiness_status, path_types_checked, writers_quiesced,
files (exact reviewed relative paths mapped to Git blob digest or null for
verified absence), preserve and packages (exact private policy maps). A trusted
operator must independently capture these from the actual serving host. Do not
include credentials, provider keys, database data or private report contents.

A plain source tree has no Git metadata; global cleanliness is not certified.
An exclusive coordinated release window and independently attested absence of
concurrent writers are mandatory. All source/backup/live path components must
be verified regular/non-symlink with safe ownership and permissions. Revalidate
immediately before any separate authorized apply, while holding exclusive
release coordination. This program never provides executable shell commands.

Candidate check reads Git commit bytes with optional locks disabled, refuses
dirty/unreviewed sources, and verifies exactly two regular mode-100644 blobs.
Backup directory is an isolated, absolute offline directory mirroring the two
relative paths; newly added file must be absent. Existing backup bytes are
hashed read-only and checked against the original preimage. Rollback plan
requires every current file to equal its reviewed postimage even if service
health subsequently failed. On partial apply, drift or mismatch, stop for
manual re-review; do not blindly restore or remove files.

This planner verifies metadata and digests, not report authenticity, race
freedom, a healthy live runtime, deployment authorization or successful release.
Roll out one peer at a time only after a verified healthy baseline; verify the
new exact hashes, serving identity, health and read-only owner-scoped endpoint
before considering another. No live data, unit configuration, venv or
dependency changes are in scope. Never change an unrelated checkout or standby.

IntelX now pins the dedicated creator-scope review revision only. Older V2
integration must not be accepted for IntelX. Futuris retains its independent
review pin; this does not authorize a Futuris deployment.
