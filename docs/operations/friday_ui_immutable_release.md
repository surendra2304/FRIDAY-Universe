# FRIDAY UI export: review and rollout preflight (no production writes)

This is a dry-run-only verifier, not a deployment or a workaround for fleet CI.
Use only a newly approved exact revision with a green **Voice startup regressions**
manual run containing the export artifact from that same full SHA. The historical
e340df9d archive is NOT a substitute for a later UI revision. Do not use the
dirty Server 2 or Server 3 canonical Git checkout as release source.

## 1. Verify artifact outside production

Using an approved GitHub CLI session in an isolated review workspace, obtain the
artifact ID, run ID and expected sha256 from GitHub's artifact metadata. Verify
the exact target commit has been reviewed, all relevant CI checks are approved
and passing, and concurrent releases are frozen. Retrieve the metadata and ZIP
with documented GitHub API endpoints:

    gh api repos/surendra2304/FRIDAY-Universe/actions/artifacts/ARTIFACT_ID > artifact.json
    gh api repos/surendra2304/FRIDAY-Universe/actions/runs/RUN_ID > run.json
    gh api repos/surendra2304/FRIDAY-Universe/actions/artifacts/ARTIFACT_ID/zip > artifact.zip
    python3 scripts/verification/ui_release/preflight.py \
      --revision FULL_REVIEW_SHA --artifact-id ARTIFACT_ID --run-id RUN_ID \
      --expected-sha256 ARTIFACT_SHA256 --archive artifact.zip \
      --artifact-metadata artifact.json --run-metadata run.json > plan.json

The CLI never extracts or changes the host. It refuses stale/expired artifacts,
failed/wrong workflow runs, corrupt bytes, path traversal, archive symlinks,
duplicates, oversized archives or missing local dashboard assets. Match every
file to the output manifest after extraction in approved dedicated staging.

## 2. Read-only production metadata gate

Server 3 (friday-server) is the existing FRIDAY API host; Caddy proxies the
root and /friday paths there. Take the following metadata and require the same
values immediately before apply, after all relevant collaborators approve:

    hostname
    systemctl show FRIDAY.service -p WorkingDirectory -p MainPID -p ActiveState \
      -p FragmentPath -p DropInPaths -p BindPaths -p BindReadOnlyPaths \
      -p RootDirectory -p RootImage -p PrivateMounts -p CanReload
    systemctl is-active FRIDAY.service FRIDAY-Voice.service
    git -C /opt/friday_universe rev-parse HEAD
    git -C /opt/friday_universe status --short
    stat -c '%U %a %n' /opt/friday_universe/FRIDAY/ui/out
    sha256sum /opt/friday_universe/FRIDAY/ui/out/index.html
    curl -fsS --max-time 5 http://127.0.0.1:10000/health >/dev/null

Do not show environment variables or credentials. Require existing active
FRIDAY service and matching working directory. Unknown existing mount/drop-in
or an unclean preflight result blocks activation, not an excuse to reset or
change branches. Compare canonical metadata before/after without altering
tracked files or untracked state. Separate read-only public shell/asset probe
through Caddy records baseline and proves the actual public URL after apply.

## 3. Approved activation only — this script DOES NOT implement apply

Obtain explicit release approval for the exact SHA, artifact, UI-only scope,
brief FRIDAY API interruption, and rollback. Do not deploy if the UI changes
depend on unimplemented backend routes. Coordinate active voice/call sessions
and a release freeze. Isolated staging should unpack the verified ZIP into an
unprivileged temporary directory, independently verify all extracted SHAs and
the exact manifest set, and publish it **as a new root-owned immutable release
directory** /opt/friday-releases/FULL_REVIEW_SHA/ui-out (files 0444, directories
0555; no symlinks, no overwrite). Recheck parent paths, free disk, and SHA.
Record the exact plan manifest, original unit/drop-ins and baseline health.
Never copy into FRIDAY/ui/out.

Only after approvals add the generated, unique
/etc/systemd/system/FRIDAY.service.d/99-reviewed-ui-export.conf atomically with
the [Service] BindReadOnlyPaths setting from plan.json. Require the filename
absent; do not replace another operator's drop-in. Verify systemd unit
configuration, daemon-reload and restart **only FRIDAY.service**. Voice worker,
Stratex (including its demo trading daemon), Forge, Sentinel, Caddy and all
other services are outside this scope. This briefly interrupts API access;
current voice sessions may be affected indirectly, even though FRIDAY-Voice
is not restarted. Verify FRIDAY.service active; confirm its new PID and
/proc/PID/mountinfo or nsenter read-only proof that the exact release is
mounted. Compare SHA256 of served / and /friday/ HTML and selected
/friday/_next/static assets against the verified archive, and verify 200
health, browser startup, no synthetic claims. Do not report the backend
or overall fleet fixed from UI artifact provenance.

Rollback on any missing content, unexpected 404, failed health, process
failure or owner rejection: remove only this new drop-in (after checking its
contents exactly equal recorded plan), daemon-reload and restart only
FRIDAY.service. Verify old canonical HTML SHA and health; do not delete the
previous release or touch canonical Git files. Keep the authenticated receipt
with revision/artifact IDs, manifest, PID/mount proof, before/after statuses,
rollback if needed, and owner-visible verified results.

## Separate backend release remains blocked pending reconciliation

FRIDAY service is an editable-install Python app using a shared venv and
canonical WorkingDirectory; live FRIDAY/api/server.py and daily_update.py are
locally changed. The reviewed router also changes server.py. A clean Git
archive of reviewed SHA in an independent workspace and exact read-only hashes
of the five changed FRIDAY runtime files are required; obtain reviewed base
and preserve live collaborator deltas via explicit three-way review in this
workspace, never overlay the live checkout wholesale. Verify conflict-free
diff against BOTH bases, regression suites on merged candidate, and immutable
new artifact/manifest. A distinct port, loopback-only, no production env,
synthetic isolated data, no broker/provider credentials, no real trade/voice
session or writes to shared runtime state, and test doubles for specialists
are REQUIRED for candidate tests. A new production candidate process even on
a distinct port is NOT authorized by this preflight; obtain approval before
starting it. Do not point an alternate process at shared live .env, state
directories or external services. Full fleet backend release must follow
reviewed service-specific transactions and restore safe canonical checkout
ownership with collaborators, CI branch guard intact.
