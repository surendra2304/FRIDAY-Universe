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

## 2a. Machine-readable canonical preimage gate

Capture the allowlisted file hashes and unit metadata with
`canonical_snapshot.py --capture` using approved read-only execution on Server
3; run it via stdin (no script installation, no production metadata file,
no credentials or .env read, Git optional locks disabled). Transfer its stdout
only to an isolated workspace. Validate against an independently reviewed
expected manifest, never one generated from the just-captured file:

    python3 scripts/verification/ui_release/canonical_snapshot.py \
      --snapshot live_snapshot.json --expected expected_preimages.json

`expected_preimages.example.json` is the historical read-only baseline from
Dec 22; it is NOT an authorization to deploy and MUST be refreshed from the
reviewed preimages for the exact latest candidate. Validation rejects any
unknown/missing paths, changed source/HTML hash, HEAD/dirty-count drift,
inactive API/voice, wrong host/working directory, invalid PID or unexpected
existing namespace. New review revisions with different runtime file delta
require an explicit reviewed update to the allowlist. Recheck at apply.

## Separate FRIDAY API immutable package rollout remains gated

Server3 live source reconciliation on Dec 22: canonical HEAD
6f2a652671ec43dab4876d1a0b17e0c0e702bb60 (24 behind review base
cb3c987c2d3e51f6c6b109ef003818998eefe582). GitHub path comparison found
only two FRIDAY runtime file changes between those revisions, both already
present locally as collaborator modifications; their exact live blob digests
equal reviewed base (server.py and daily_update.py). The other three existing
review-changed runtime files also match the base, and new read_only_snapshots.py
is absent. All six are pinned by the example metadata manifest. No need to
read credentials, copy collaborator data, reset or switch branch. Latest
candidate must repeat the comparison and separately inspect any new changes.

The editable-install .pth and unit PYTHONPATH point to canonical FRIDAY/src.
The package path is existing /opt/friday_universe/FRIDAY/src/friday. It contains
Python, HTML/JS/CSS assets and audio, not the external state directories.
Review of observed normal runtime defaults places persisted autonomous task
state, reports, proactive watches and phone screenshots in FRIDAY/.data,
FRIDAY/state and FRIDAY/reports, outside this source mount; do not assume this
proves every dynamic workflow. Python bytecode caches may be unwritable;
set `Environment=PYTHONDONTWRITEBYTECODE=1` on the candidate. Intentional
self-improvement/tool-installation/file-write-to-source code in
cognition/installation.py and workflows/self_improve_workflow.py must no
longer mutate running packages. Such actions belong in isolated worktree,
review and approved release only. This is the explicit immutable deployment
design, not a normal runtime persistence change.

Build the source package in a separate clean review workspace from exact
reviewed commit `git archive` for FRIDAY/src/friday, verify each path hash
against the pinned Git tree (reject extra files/symlinks), pin its dependencies
and package provenance; never archive live checkout or copy ignored backups.
Before applying, test startup and ordinary read-only API routes at a distinct
loopback-only port in an isolated candidate environment; no production .env,
provider credentials, shared state, real broker/voice activity or external
writes. Stub external integrations and use scratch state. Candidate process
launch on a production host still needs explicit approval.

At approved activation, install **new** verified root-owned immutable source
directory `/opt/friday-releases/FULL_REVIEW_SHA/friday-src` containing only
the contents of FRIDAY/src/friday (files 0444, directories 0555). Do not
write canonical. To support newly added source files without systemd
creating a destination file in canonical, bind the entire existing package
directory (not a file-level bind of the new path). The service-only new drop-in
would contain exactly:

    [Service]
    Environment=PYTHONDONTWRITEBYTECODE=1
    BindReadOnlyPaths=/opt/friday-releases/FULL_REVIEW_SHA/friday-src:/opt/friday_universe/FRIDAY/src/friday
    BindReadOnlyPaths=/opt/friday-releases/FULL_REVIEW_SHA/ui-out:/opt/friday_universe/FRIDAY/ui/out

Scope only FRIDAY.service. Existing FRIDAY-Voice and other agent units remain
unchanged. Package mount requires distinct backend-specific approval and
full candidate evidence. Rollback removes only this exact new drop-in and
restarts that same unit; the unchanged canonical package and UI resume.
Proof requires new PID, both mount namespace source paths, hashes of imported
runtime source files read through the new PID namespace, expected UI assets,
health and safe normal API route results. No service restart or deployment
performed by either preflight script.
