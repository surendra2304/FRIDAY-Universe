# VER-TTL registry host — validation test set (ChatGPT, for BS-TTL-000-01)
- Date: 2026-12-05
- Status: test design only — no live checks run; the pin is NOT set; BS-TTL-000-01 remains the sole open pin on TASK-VER-TTL-000.
- Decision order: IntelX-Server first (eligible only on 4/4 PASS), FRIDAY-Server fallback.

Purpose: This is the executable validation set for the BS-TTL-000-01 production registry-host decision. It is a design for the coordinator, not a live test result. No host discovery, fleet lookup, Git lookup or live probe was performed in this response.

Candidates and decision order:
1. Test IntelX-Server first.
2. It is eligible only if all four tests return PASS.
3. If any test returns FAIL or BLOCKED, retain the evidence and test FRIDAY-Server independently from the beginning.
4. A host is not approved merely because it scores better than another candidate. It must pass all four tests.
Only the two named candidate labels are supplied to the procedure. Their SSH aliases, physical host identities and registry paths are discovered on the live host, not assumed.

Common result vocabulary — each test returns exactly one of:
- PASS — all specified assertions are positively supported by captured evidence.
- FAIL — positive evidence demonstrates that one or more assertions are false.
- BLOCKED — evidence is absent, ambiguous, inaccessible or incomplete. This is not a pass and does not establish the assertion.
Each non-PASS result is attached to the existing blocked-source item BS-TTL-000-01. Do not create another blocked-source ID. The blocked-source item records candidate label, test, result, exact code, observed reason and evidence references. BS-TTL-000-01 remains the suite's sole unresolved pin.

Exact test failure codes:
- Test A — FAIL: TTL_HOST_A_BRIDGE_REACHABILITY_FAIL | BLOCKED: TTL_HOST_A_BRIDGE_EVIDENCE_BLOCKED
- Test B — FAIL: TTL_HOST_B_REBOOT_PERSISTENCE_FAIL | BLOCKED: TTL_HOST_B_PERSISTENCE_EVIDENCE_BLOCKED
- Test C — FAIL: TTL_HOST_C_INDEPENDENCE_FAIL | BLOCKED: TTL_HOST_C_INDEPENDENCE_EVIDENCE_BLOCKED
- Test D — FAIL: TTL_HOST_D_WRITER_ISOLATION_FAIL | BLOCKED: TTL_HOST_D_WRITER_EVIDENCE_BLOCKED

Shared discovery pre-flight (run from the actual FRIDAY bridge execution environment, not from an unrelated laptop shell):
date -u
hostnamectl --static
id -un
systemctl list-unit-files --type=service --no-pager | grep -i bridge
From the output, select the actual bridge unit. Do not guess its name.
BRIDGE_UNIT='<EXACT_UNIT_NAME_FROM_DISCOVERY>'
systemctl show "$BRIDGE_UNIT" -p FragmentPath -p User -p Group -p WorkingDirectory -p MainPID -p ExecStart
A zero or missing MainPID, unresolved working directory, or ambiguous bridge unit is BLOCKED.
Search the discovered application root for the candidate's inventory entry (this search returns file paths only; it does not read credentials):
CANDIDATE_LABEL='IntelX-Server'
BRIDGE_ROOT='<RESOLVED_BRIDGE_WORKING_DIRECTORY>'
grep -RIlF -- "$CANDIDATE_LABEL" "$BRIDGE_ROOT"
The coordinator must identify the non-secret route/host-alias field in the matching inventory source. If it cannot be identified, the result is BLOCKED.
After discovering the exact alias:
SSH_ALIAS='<DISCOVERED_ALIAS_FOR_CANDIDATE>'
ssh -G "$SSH_ALIAS" | awk '$1=="hostname" || $1=="user" || $1=="port" || $1=="identityfile"'
This displays effective route metadata only. It does not read private-key contents or credential values.
sha256sum -- '<DISCOVERED_BRIDGE_INVENTORY_OR_CONFIG_PATH>'
If the route source is not identifiable or cannot be hashed, the route evidence is incomplete.

A. Bridge reachability — TTL-REG-A
What it proves: The FRIDAY bridge can reach the selected candidate using its already-configured, non-interactive authentication, and the candidate's remote physical identity matches the discovered mapping.
Exact probe: Set REGISTRY_FILE only after discovering the candidate's canonical registry path using the P0–P10 discovery sequence from the options design.
CANDIDATE_LABEL='IntelX-Server'
SSH_ALIAS='<DISCOVERED_ALIAS>'
REGISTRY_FILE='<DISCOVERED_CANONICAL_REGISTRY_PATH>'
Then, over the authenticated route, run in batch mode with StrictHostKeyChecking=yes: hostnamectl --static, systemd-id128 machine-id, a readability check on "$REGISTRY_FILE", and sha256sum -- "$REGISTRY_FILE". The candidate mapping, SSH alias and remote physical identity must agree. StrictHostKeyChecking=yes is intentional: an unknown or changed host key is not an acceptable first-contact shortcut. Do not disable it.
PASS criteria (all conditions must hold):
1. The bridge inventory contains exactly one unambiguous mapping for the candidate label.
2. The effective SSH route is derived from that mapping.
3. SSH exits 0 in batch mode with strict host-key checking.
4. Remote hostnamectl --static and machine identity are returned and match the candidate's discovered physical identity.
5. The discovered registry file exists and is readable on that host.
6. sha256sum returns exactly one 64-character hexadecimal SHA-256 digest for the registry file.
7. The bridge inventory/configuration source and registry path are retained as evidence.
FAIL / BLOCKED criteria:
- Confirmed route maps to a different host, or the bridge cannot connect using the configured route: FAIL, code TTL_HOST_A_BRIDGE_REACHABILITY_FAIL.
- Host-key mismatch or remote identity demonstrably belongs to a different host: FAIL, same code.
- No route mapping, ambiguous alias, unavailable inventory, unresolved registry path, insufficient permission or unreadable route source: BLOCKED, code TTL_HOST_A_BRIDGE_EVIDENCE_BLOCKED.
Evidence format:
test_id: TTL-REG-A
candidate: <IntelX-Server OR FRIDAY-Server>
result: <PASS | FAIL | BLOCKED>
reason_code: <NONE OR <exact FAIL/BLOCKED code>>
value: <observed value, e.g. remote hostname and machine-id fingerprint>
source_path: <discovered bridge inventory/config path and registry path>
sha256: <64-character digest of the registry file, or NOT_APPLICABLE where no file was hashed>
evidence_refs: <retained command outputs and capture time>


B. Reboot persistence — TTL-REG-B
What it proves: The canonical registry is on persistent, non-ephemeral storage, and the discovered VER-TTL-002 scheduler/timer is enabled and will run after a reboot. This is a read-only test. It does not reboot or restart anything. A current "active" state or a long uptime alone does not prove reboot persistence.
Exact discovery and probe commands (run on the candidate through the authenticated route from Test A):
B1 — Discover relevant service and timer units:
systemctl list-unit-files --type=service --no-pager
systemctl list-unit-files --type=timer --no-pager
Identify the deployed VER-TTL-002 sweep service and its associated scheduler/timer from the returned output. Set only the discovered values:
SWEEP_UNIT='<DISCOVERED_VER-TTL-002_SERVICE_UNIT>'
SCHEDULER_UNIT='<DISCOVERED_ENABLED_TIMER_OR_BOOT_TRIGGER_UNIT>'
Inspect their non-secret properties:
systemctl show "$SWEEP_UNIT" -p FragmentPath -p UnitFileState -p ActiveState -p SubState -p User -p Group -p ExecStart -p WorkingDirectory
Check enablement without changing it:
systemctl is-enabled "$SCHEDULER_UNIT"
systemctl is-active "$SCHEDULER_UNIT"
B2 — Inspect the discovered registry mount:
REGISTRY_FILE='<DISCOVERED_CANONICAL_REGISTRY_FILE_PATH>'
findmnt -T "$REGISTRY_FILE" -o TARGET,SOURCE,FSTYPE,OPTIONS
The file's actual mount and backing device must be identified. A tmpfs, ramfs, overlay, container writable layer or other runtime-only backing is not accepted as persistent storage.
B3 — Inspect prior boot evidence:
journalctl --list-boots --no-pager
journalctl -b -1 -u "$SWEEP_UNIT" --no-pager -o cat
journalctl -b -1 -u "$SCHEDULER_UNIT" --no-pager -o cat
Use only the discovered unit names. In the previous-boot output, identify a successful start/invocation of the sweep service against the registry.
PASS criteria (all conditions must hold):
1. findmnt -T identifies the registry's actual backing mount and source.
2. The backing storage is demonstrably persistent, not temporary, ephemeral or a container-only writable layer.
3. The discovered scheduler unit returns "enabled" from systemctl is-enabled.
4. The scheduler is active in its expected state, such as a timer waiting for its next trigger.
5. Previous-boot journal evidence shows the discovered sweep service successfully started/accessed the registry.
6. The current registry file is present and its current SHA-256 is captured.
7. Service and scheduler unit paths, owner/user and relevant storage metadata are captured.
No actual reboot is performed. The PASS is based on persistent backing plus observed successful operation in a previous boot.
FAIL / BLOCKED criteria:
- Registry is on a confirmed temporary/ephemeral filesystem, or the scheduler is explicitly disabled: FAIL, code TTL_HOST_B_REBOOT_PERSISTENCE_FAIL.
- The service is configured to use a runtime-only path for canonical state: FAIL, same code.
- No prior-boot evidence, no readable journal, unresolved backing storage, ambiguous scheduler, or missing unit: BLOCKED, code TTL_HOST_B_PERSISTENCE_EVIDENCE_BLOCKED.
Evidence format:
test_id: TTL-REG-B
candidate: <candidate label>
result: <PASS | FAIL | BLOCKED>
reason_code: <NONE OR <exact FAIL/BLOCKED code>>
value: <mount source/FSTYPE, scheduler enablement state, previous-boot result>
source_path: <discovered registry path, service and timer unit paths>
sha256: <64-character digest of the registry file>
evidence_refs: <retained command outputs and capture time>

C. Independence / no self-judging conflict — TTL-REG-C
What it proves: The chosen registry host is physically distinct from every task host represented by the six registry entries.
Exact discovery and probe commands:
C1 — Candidate physical identity. From Test A, retain the candidate's discovered SSH route alias. On the candidate:
systemd-id128 machine-id
hostnamectl --static
Create a non-reversible comparison fingerprint without displaying the raw machine ID:
MID="$(systemd-id128 machine-id)"
printf '%s' "$MID" | sha256sum
unset MID
C2 — Retrieve task-host identities. For each of the six task records, use its own source record's exact live-proof target_server and target_service. Do not infer a physical host from the task ID prefix or lane name. Known conflict examples from the programme records:
- TASK-STR-094 is a Stratex-owned task; a Stratex-Server match is a conflict.
- TASK-VYR-034 is a VyralX tombstone; a VyralX-Server match is a conflict.
For TASK-FRG-037, TASK-FUT-033, TASK-P12-03 and TASK-P14-10, retrieve the exact target host and service from their source records. If a record does not identify a host, that task-host identity is BLOCKED, not assumed. For every task host, discover its SSH alias from the authenticated bridge inventory, then collect the same identity data on that remote host:
systemd-id128 machine-id
hostnamectl --static
Fingerprint on that remote host:
MID="$(systemd-id128 machine-id)"
printf '%s' "$MID" | sha256sum
unset MID
The route alias must be traceable to the exact task target_server record. Do not use an unverified alias.
PASS criteria: All six task entries must have a uniquely identified task-host route and physical identity. The candidate's machine-id fingerprint must be different from every one of the six task-host fingerprints. In addition:
- each task-host mapping is supported by the task's own proof-route record;
- the comparison is by physical identity, not display name alone;
- STR-094 and VYR-034 are explicitly included;
- no task-host identity is missing or ambiguous.
FAIL / BLOCKED criteria:
- Candidate fingerprint equals any one of the six task-host fingerprints: FAIL, code TTL_HOST_C_INDEPENDENCE_FAIL.
- In particular, a match with the physical host serving STR-094 or VYR-034 is an immediate FAIL.
- Missing task target_server, unresolved host alias, inaccessible identity metadata or ambiguous physical identity: BLOCKED, code TTL_HOST_C_INDEPENDENCE_EVIDENCE_BLOCKED.
Evidence format:
test_id: TTL-REG-C
candidate: <candidate label>
result: <PASS | FAIL | BLOCKED>
reason_code: <NONE OR <exact FAIL/BLOCKED code>>
value: <candidate fingerprint and the six task-host fingerprints, compared>
source_path: <task source records and discovered route/identity sources>
sha256: <hashes of the fingerprint evidence sources where applicable>
evidence_refs: <retained command outputs and capture time>


D. Writer isolation — TTL-REG-D
What it proves: After the one-time VER-TTL-000 bootstrap, the only operational registry writer is the VER-TTL-002 sweep — the only writer allowed to set read_only_verified=true. All other registry consumers must be read-only. The one-time bootstrap is not a continuing writer. Its only permitted initialization sets every entry's read_only_verified=false.
Exact discovery and probe commands:
D1 — Discover exact service identities. Use the service names discovered in Tests A and B:
SWEEP_UNIT='<DISCOVERED_VER-TTL-002_SERVICE_UNIT>'
REGISTRY_FILE='<DISCOVERED_CANONICAL_REGISTRY_FILE_PATH>'
AUDIT_FILE='<DISCOVERED_APPEND_ONLY_AUDIT_PATH>'
A missing User property must be treated as the systemd default identity, not silently interpreted as a dedicated service user. Discover other service units:
systemctl list-unit-files --type=service --no-pager
systemctl list-units --type=service --all --no-pager
For every discovered unit, inspect only identity and filesystem properties:
systemctl show '<DISCOVERED_UNIT_NAME>' -p Id -p User -p Group -p ReadWritePaths -p ReadOnlyPaths -p FragmentPath
Do not read unit environment values or credentials.
D2 — Inspect registry, audit and parent-directory permissions:
stat "$REGISTRY_FILE" "$AUDIT_FILE"
getfacl -p "$REGISTRY_FILE" "$AUDIT_FILE"
namei -l "$REGISTRY_FILE"
namei -l "$AUDIT_FILE"
The containing directory matters: a user who can write or replace the directory entry may be able to replace the registry file itself.
REGISTRY_DIR="$(dirname "$REGISTRY_FILE")"
AUDIT_DIR="$(dirname "$AUDIT_FILE")"
stat "$REGISTRY_DIR" "$AUDIT_DIR"
getfacl -p "$REGISTRY_DIR" "$AUDIT_DIR"
D3 — Discover all production code references to registry writes. Use only the application/repository root already discovered in the P0–P10 retrieval procedure:
APP_ROOT='<DISCOVERED_APPLICATION_ROOT>'
grep -RInE --include='*.py' --include='*.sh' --include='*.sql' --include='*.json' -e 'read_only_verified' -e 'registry' -- "$APP_ROOT"
Inspect all returned source references. The review must classify every occurrence as read-only, bootstrap-only, or VER-TTL-002 write. Do not search or print .env, secrets, credential stores, private keys, or full environment values.
D4 — Verify process identities without command-line arguments:
ps -eo user=,group=,comm=
Compare running process user/group identities with the discovered VER-TTL-002 service identity. Do not use ps with arguments and do not inspect process environments.
PASS criteria (every condition below must be satisfied):
1. Exactly one deployed production application path performs ongoing registry mutation: the VER-TTL-002 sweep.
2. Exactly one deployed application path can set read_only_verified=true: VER-TTL-002.
3. The bootstrap path is strictly one-time and only initializes read_only_verified=false; it cannot set it true.
4. VER-TTL-001 read operations, PRB-001, VER-TTL-003, VER-TTL-004, VER-TTL-005 and other consumers have read-only access only.
5. The sweep runs under a uniquely identified service user/group. That identity is not shared by another service or agent.
6. File permissions, ACLs and parent-directory permissions do not grant registry mutation or replacement to any other identity.
7. The audit file is writable only by the authorized sweep identity under the operational permission model.
8. Static source review shows no competing read_only_verified=true write path or alternate registry mutation interface.
Administrative boundary: A host administrator/root identity is inherently privileged on a conventional single-host OS and cannot be excluded by file permissions alone. Where root privilege is the only remaining writer, record BLOCKED rather than claiming absolute exclusivity.
FAIL / BLOCKED criteria:
- A second service or code path can mutate current registry state: FAIL, code TTL_HOST_D_WRITER_ISOLATION_FAIL.
- Any non-VER-TTL-002 path can set read_only_verified=true: FAIL, same code.
- Another service identity has effective write/replace access to registry or audit files: FAIL, same code.
- The sweep uses a shared service account and the other users of that identity cannot be excluded: BLOCKED, code TTL_HOST_D_WRITER_EVIDENCE_BLOCKED.
- Source search is incomplete, ACL metadata cannot be read, parent-directory control is unknown, or a write path cannot be classified: BLOCKED, same code.
Evidence format:
test_id: TTL-REG-D
candidate: <candidate label>
result: <PASS | FAIL | BLOCKED>
reason_code: <NONE OR <exact FAIL/BLOCKED code>>
value: <sweep service identity, permission/ACL findings, write-path classification>
source_path: <discovered registry/audit paths, unit paths, source paths reviewed>
sha256: <64-character digests of the registry, audit and reviewed source files>
evidence_refs: <retained command outputs and capture time>


6. Decision rule for BS-TTL-000-01
6.1 IntelX-Server first: Run A, B, C and D against the same discovered IntelX-Server physical host and canonical registry identity.
- Result set "A PASS, B PASS, C PASS, D PASS" → Decision: IntelX-Server is eligible for the production pin.
- Result set "Any test FAIL" → Decision: Record the exact failure code against BS-TTL-000-01; reject IntelX-Server and run all four tests against FRIDAY-Server.
- Result set "Any test BLOCKED" → Decision: Record the exact blocked code against BS-TTL-000-01; IntelX-Server is not approved. Resolve the evidence gap or proceed to the FRIDAY-Server retest; no pin is set on a BLOCKED result.
A candidate cannot offset a failure in one test with a pass in another. The result is conjunctive, not a score.
6.2 FRIDAY-Server fallback retest: FRIDAY-Server must undergo the complete A–D test set independently. Do not inherit IntelX-Server's results. The FRIDAY-Server physical identity must be resolved independently. In particular, its name must not be assumed to be a distinct physical host — it must be proven distinct from the other hosts.
- FRIDAY-Server 4/4 PASS: it is eligible for the production pin.
- Any FRIDAY-Server FAIL: reject it and retain the exact failure code.
- Any FRIDAY-Server BLOCKED: it is not approved; retain the exact blocked code.
6.3 If both candidates fail or remain blocked: BS-TTL-000-01 remains open and unresolved. There is no automatic third candidate and no permission to fall back to: Oracle Server 1; Oracle Server 2; Stratex-Server; VyralX-Server. Do not migrate the registry, set the pin, execute bootstrap_quarantine_import, or describe the production registry identity as known. A new candidate would require a separately authorized decision.
6.4 What gets recorded: Keep exactly one blocked-source item:
blocked_source_register:
  - id: BS-TTL-000-01
    item: "production registry host/service identity"
    status: BLOCKED
Its status changes from BLOCKED only after one candidate has four PASS results, its Claim Header is complete and the coordinator approves it. Each test outcome is recorded against this item with its candidate label, test, result, exact code, observed reason and evidence references. No second blocked-source ID is created.

7. Exact Claim Header produced by a successful pin
Use this template only after a candidate has passed A–D. Every placeholder must be replaced by a value from live discovery evidence.

CLAIM HEADER — BS-TTL-000-01 — PRODUCTION REGISTRY IDENTITY

Claim:
The VER-TTL production registry is located at one uniquely identified host and canonical registry file, owned by one identified user, and frozen by the registry file SHA-256 and the deployed VER-TTL-001 schema/CLI repository HEAD.
Host: <discovered physical host — exactly one value from the programme's allowed target-host enum>
Service name or file path: <discovered VER-TTL service unit name OR discovered canonical registry file path>
Owning user: <owning user read from live service/file metadata>
Registry file SHA-256: <64-character SHA-256 computed from the discovered live registry file>
Audit file SHA-256: <64-character SHA-256 computed from the discovered live audit file>
Repository HEAD: <exact commit HEAD of the repository containing the deployed VER-TTL-001 schema/CLI>
Schema/CLI file SHA-256: <64-character SHA-256 of the deployed schema/CLI files>
Test results: A PASS, B PASS, C PASS, D PASS — each with its exact evidence reference
Evidence references and timestamp: <discovery evidence references and capture time>
Coordinator approval: <coordinator identity and approval timestamp>

7.1 Pin-setting gate: The pin counts as set only when:
1. One candidate returns four explicit PASS results.
2. Each result has the required source path and hash evidence.
3. The host and physical identity are unambiguous.
4. Service/file path and owner are captured from the live host.
5. The registry and audit file hashes are captured.
6. The deployed VER-TTL-001 repository HEAD and schema/CLI hashes are captured.
7. The Claim Header is complete and the coordinator has explicitly approved it.
Until all seven conditions are met, BS-TTL-000-01 remains the sole open pin. This test-set design does not set it or change the TASK-VER-TTL-000 YAML.
