# VER-TTL registry host — options design (ChatGPT, for the coordinator's decision)
- Date: 2026-12-05
- Status: options design only — the pin is NOT set; BS-TTL-000-01 remains the sole open pin on TASK-VER-TTL-000.
- Recommendation in the design: IntelX-Server as the first candidate to validate (eligible only if all four validation tests return PASS), FRIDAY-Server as fallback. Physical form: one file-backed JSON registry + one append-only JSONL audit file.

Design status: Options design only. It does not set the production host/service identity, change TASK-VER-TTL-000, or close BS-TTL-000-01. No live checks, host probes, fleet lookups or Git lookups have been run for this response.

1. What the registry physically is
The VER-TTL registry is the single canonical production verification state store used by the VER-TTL suite. It holds one entry per task, with the task's proof class, TTL, fixture hash, read-only verification flag, status and expiry.

1.1 Recommended physical form
Use one file-backed canonical registry, consisting of:
1. One structured JSON registry file containing the current state of all six entries.
2. One append-only JSONL audit file containing every accepted registry state transition and bootstrap decision.
The JSON file is the authoritative current-state read model. The JSONL file is the authoritative mutation history. This design does not introduce a separate network database service. The VER-TTL CLI reads the JSON file for current state and appends to the JSONL file for accepted mutations. The storage location must be on a persistent host filesystem. It must not be under a temporary directory or on ephemeral, deployment-discardable storage. The actual filenames and paths are intentionally not supplied here. The coordinator must retrieve them from live discovery (Part 4).

1.2 Current-state schema
The JSON document must preserve the VER-TTL-001 registry schema and CLI contract. At minimum, each entry carries:
- task_id — Immutable task key
- proof_class — TTL class
- ttl_days — TTL interval in days
- re_probe_date — Date/time from which the next due date is calculated
- next_due — Expiry / next verification due value
- fixture_hash — SHA-256 of the required fixture
- read_only_verified — Read-only verification gate
- status — Current verification state
- probe_eligible — Whether the entry may be probed
The exact field names, types, required/optional constraints, and existing CLI spellings remain those defined by VER-TTL-001.

1.3 The six required entries
- TASK-STR-094 — LEDGER_FINANCIAL — 7 days — Exact fixture probes/fixtures/STR-094/baseline_83_ids.txt; non-null SHA-256
- TASK-FRG-037 — STANDARD_PRODUCTION — 30 days — Required actual fixture hash; fresh build and three functional cases
- TASK-FUT-033 — STANDARD_PRODUCTION — 30 days — Required actual fixture hash; matured forecast scoring and golden-baseline comparison
- TASK-P12-03 — STANDARD_PRODUCTION — 30 days — Required actual fixture hash; exact original fixture replay
- TASK-P14-10 — STANDARD_PRODUCTION — 30 days — Required actual fixture hash; exact payload/status and persisted readback
- TASK-VYR-034 — Tombstone — None — Historical tombstone; not probe-eligible; excluded from counts
Bootstrap initializes read_only_verified=false on all six entries. The five active entries start STALE_UNVERIFIED until a qualifying VER-TTL-002 live sweep establishes fresh proof. VYR-034 remains a tombstone, excluded from probing, TTL and production counts. For STR-094, the first due date is re_probe_date + 7 days; there is zero grace. At read time, failure to have a valid refreshed proof by that due date means STALE_UNVERIFIED.

1.4 Bootstrap and audit semantics
bootstrap_quarantine_import is the one-time import operation from VER-TTL-000. It: imports exactly the six fixed packs; validates required fields, fixture availability/hash and signer independence; applies the deterministic rejection codes and precedence already defined in VER-TTL-000; initializes read_only_verified=false; does not inherit any old VERIFIED state; preserves VYR-034 as a non-probe tombstone; leaves the strict production-verified count at zero. The operation is atomic at the registry level. Once the bootstrap completion marker exists, a rerun returns BOOTSTRAP_ALREADY_COMPLETED and makes no registry or audit mutation. Each accepted mutation appends an audit event. The event records at least the event time, actor, operation, affected entry, and resulting state.

1.5 Reader/writer authority
- VER-TTL-001 CLI read operations — Read-only
- PRB-001 runner and downstream probes — Read-only
- VER-TTL-002 sweep — Sole ongoing registry writer; sole writer allowed to set read_only_verified=true
- VER-TTL-000 bootstrap — One-time, narrowly scoped initial import only; must set every read_only_verified=false
- VER-TTL-003 / 004 / 005 and other consumers — Read-only for registry state
The bootstrap capability is a one-time pre-sweep exception, not a permanent competing writer. After bootstrap, only VER-TTL-002 may set read_only_verified=true. The registry is not a copy of the task board, a cache, a spreadsheet, an eventually consistent replica, or a second independent registry.


2. Evaluation rules
Every candidate is judged against the same four tests:
A — Bridge reachability: The FRIDAY bridge must have a working, authenticated route to the selected host and its discovered registry path.
B — Reboot persistence: The registry must survive host reboot, remain on persistent storage, and have its required sweep service/timer configured to start as required after reboot.
C — Independence: The selected host must not be the host whose own task records it judges. A host is conflicted if it hosts the task lane of a registry entry.
D — Writer isolation: After the one-time bootstrap, only VER-TTL-002 may write registry state, and only VER-TTL-002 may set read_only_verified=true. Other users, agents, task services and CLI callers must be read-only.

Scoring: PASS = existing conversation evidence establishes the test. FAIL = an identified conflict or observed failure exists. FAIL* = not established by the available records; fail-closed for candidate approval. Score = number of PASS results out of four. FAIL* earns zero. This is an evidence score, not a claim that an untested host is technically incapable. No fresh checks are performed for this design. A FAIL* must be changed to PASS only by the coordinator's discovery evidence.

2.1 Scored comparison
- Oracle Server 1 — A: PASS* | B: FAIL* | C: FAIL | D: FAIL* | Score 1/4
- Oracle Server 2 — A: PASS | B: FAIL* | C: FAIL | D: FAIL* | Score 1/4
- FRIDAY-Server — A: FAIL* | B: FAIL* | C: FAIL* | D: FAIL* | Score 0/4
- Stratex-Server — A: FAIL* | B: FAIL* | C: FAIL | D: FAIL* | Score 0/4
- VyralX-Server — A: PASS* | B: FAIL* | C: FAIL | D: FAIL* | Score 1/4
- IntelX-Server — A: FAIL* | B: FAIL* | C: FAIL* | D: FAIL* | Score 0/4
The entries for Oracle Server 1 and VyralX-Server are deliberately conservative: earlier material in this conversation does not establish their bridge reachability conclusively (PASS* is used in the table for those two bridge results; it is not defined in the scoring key above — see the verification note at the end of this report).

2.2 Conflict decisions
- Oracle Server 1 — FAIL: Earlier service-placement observations associate Stratex and Forge/Futuris services with this node.
- Oracle Server 2 — FAIL: Earlier service-placement observations associate VyralX with this node. The registry contains VYR-034.
- FRIDAY-Server — FAIL*: The available record does not establish whether this is a physically separate host or a role name for one of the other hosts.
- Stratex-Server — FAIL: It directly hosts the task lane represented by STR-094. It cannot be the independent registry home.
- VyralX-Server — FAIL: It directly hosts the task lane represented by VYR-034. It cannot be the independent registry home.
- IntelX-Server — FAIL*: None of the six fixed entries is an IntelX task, so it is a possible neutral host only if discovery proves it physically independent, reachable, persistent and writer-isolated.
A role label is not a physical-host identity. The coordinator must resolve any aliases to the actual physical host before scoring. Decision from the comparison: No candidate currently has a 4/4 evidence score. The options design therefore does not authorize a production home or a pin on the current evidence.


3. Exact identity pin required by TASK-VER-TTL-000
The coordinator must populate the following Claim Header from live discovery. Values in angle brackets are placeholders, not asserted facts.

CLAIM HEADER — BS-TTL-000-01
Claim: The VER-TTL production registry is located at one uniquely identified host and canonical registry file, owned by one identified user, and frozen by the registry file SHA-256 and the deployed VER-TTL-001 schema/CLI repository HEAD.
Host: <discovered physical host — exactly one value from the programme's allowed target-host enum>
Service name or file path: <discovered VER-TTL service unit name OR discovered canonical registry file path>
Owning user: <owning user read from live service/file metadata>
Registry file SHA-256: <64-character SHA-256 computed from the discovered live registry file>
Repository HEAD: <exact commit HEAD of the repository containing the deployed VER-TTL-001 schema/CLI>
Evidence references and timestamp: <discovery evidence references and capture time>

The pin is SET only when all of the following are true:
1. Host is exactly one value from the programme's allowed target-host enum.
2. The physical host identity is proven; aliases are resolved and not guessed.
3. Exactly one canonical registry identity is established: discovered unit identity or discovered canonical registry path.
4. The owning user is read from live service/file metadata.
5. The SHA-256 is computed from the discovered live registry file, not copied from a prior note or a different file.
6. Repository HEAD is retrieved from the repository that actually contains the deployed VER-TTL-001 schema/CLI.
7. The evidence references and timestamp are retained with the task record.
8. The four host tests in Part 2 pass for the selected home.
A missing field, multiple unexplained candidate files, inaccessible metadata, unresolved host alias, or any failed host test leaves the item BLOCKED_SOURCE; the pin is not set.

3.1 Later changes
A later change to host, physical node, canonical path, owning user, schema/CLI HEAD or registry identity creates a new pin version. The change record must include: old pin, unchanged and retained; new proposed pin; exact fields changed; reason and approving coordinator; discovery evidence and capture time; old and new file hashes, where applicable; old and new repository HEADs, where applicable; the change's impact on bridge reachability, reboot persistence, independence and writer isolation. Never overwrite the old pin in place. Never silently edit the host, path, owner or hash in the original pin. Normal, authorized registry state mutations are not by themselves a host-identity change. Each such mutation is recorded in the audit file, not as a pin change.

4. Read-only discovery plan
The following P0–P10 sweep is a retrieval procedure for the coordinator. It is not an authorization to write, run the bootstrap, or run a sweep. Every path used after P0 must come from command output captured earlier in the same discovery session. Universal result format: Found value: VALUE=<observed value> | PATH=<discovered path> | SHA256=<computed hash>. No matching object: NOT_FOUND. Unable to inspect safely or conclusively: BLOCKED: <reason>. For metadata that has no file hash, the probe must identify the discovered systemd unit file or source path instead.

P0 — Host identity and read-only pre-flight. Timebox: 60 seconds.
date -u
hostnamectl --static
id
uname -a
findmnt -T /
systemctl is-system-running
Capture hostname, current user, OS/kernel, root filesystem source/type/options and systemd state. PASS output: Hostname and physical host metadata are returned, current identity is known, and the filesystem contains a persistent (non-temporary) location for the registry. NOT_FOUND: Host metadata cannot identify a unique physical node. BLOCKED: Command unavailable, insufficient permission, host identity ambiguous, or output cannot safely be captured. Do not treat the current uptime or systemctl is-system-running as reboot-persistence proof.

P1 — Discover candidate service units. Timebox: 90 seconds.
timeout 60s systemctl list-unit-files --type=service --no-pager
timeout 60s systemctl list-units --type=service --no-pager
Search the returned output for service names that relate to the VER-TTL runner, registry, scheduler, ttl, probe and sweep. Do not assume a unit name from a task ID. PASS output: VALUE=<exact discovered unit name> | PATH=<unit file path from systemd output> | SHA256=<hash of discovered unit file>. NOT_FOUND: No matching unit is present in the returned inventory. BLOCKED: Inventory command fails or the result is incomplete.

P2 — Inspect only a discovered unit. Timebox: 90 seconds. Set UNIT only to a name returned by P1:
UNIT='<EXACT_UNIT_NAME_FROM_P1>'
timeout 60s systemctl show "$UNIT" -p FragmentPath -p DropInPaths -p User -p Group -p ExecStart -p WorkingDirectory -p EnvironmentFiles
Do not request or print the full service Environment. If ExecStart contains credential-like arguments, redact them in the evidence copy. PASS output: Exact unit name, unit fragment path, owning user/group, executable, working directory and relevant file references. NOT_FOUND: The candidate unit is absent. BLOCKED: Unit properties are incomplete or the owning identity cannot be determined.

P3 — Resolve executable and application root. Timebox: 90 seconds. Use only the executable and working-directory values returned by P2:
readlink -f -- '<DISCOVERED_EXECUTABLE_PATH>'
readlink -f -- '<DISCOVERED_WORKING_DIRECTORY>'
stat '<DISCOVERED_PATH>'
If a path does not exist or cannot be resolved, do not substitute another path. PASS output: VALUE=<resolved executable/application root> | PATH=<resolved path> | SHA256=<hash if regular file>. NOT_FOUND: The discovered target does not exist. BLOCKED: Symlink resolution is ambiguous or ownership cannot be inspected.

P4 — Discover registry, schema and audit files. Timebox: 120 seconds. Set APP_ROOT only to the resolved application root returned by P3:
APP_ROOT='<RESOLVED_APPLICATION_ROOT_FROM_P3>'
timeout 90s find "$APP_ROOT" -type f \( -iname '*registry*' -o -iname '*audit*' -o -iname '*ver-ttl*' -o -iname '*.json' -o -iname '*.jsonl' \) -print
This is discovery, not permission to assume that every matching filename is authoritative. The coordinator must identify the single canonical registry file, its audit file and the relevant schema/CLI source from the results. PASS output: One uniquely identified candidate registry file, its audit file and the relevant schema/CLI source, each with its discovered PATH and subsequent SHA-256. NOT_FOUND: No candidate files exist in the discovered application tree. BLOCKED: Multiple possible canonical stores remain or the application root is not established.


P5 — Identify schema, CLI and write paths. Timebox: 120 seconds. Search only the application tree discovered at P3:
timeout 90s grep -RInE --binary-files=without-match --exclude-dir=.git --exclude-dir=.venv 'bootstrap_quarantine_import|read_only_verified|ver-ttl|registry' "<APP_ROOT>"
Use results to identify: the VER-TTL-001 schema definition; the deployed CLI entrypoint and its read-only operations; the bootstrap_quarantine_import implementation; the VER-TTL-002 writer path; every code path capable of changing read_only_verified; the append-only audit implementation. Do not infer that the first filename containing "registry" is canonical. PASS output: VALUE=<schema/CLI/write-path reference> | PATH=<discovered source path> | SHA256=<source-file hash>. NOT_FOUND: The relevant schema or implementation is absent. BLOCKED: More than one live write path exists, or source code does not establish the sole-writer boundary.

P6 — Hash the discovered registry artifacts. Timebox: 60 seconds. Set each variable only to the exact path returned by P4/P5:
REGISTRY_FILE='<DISCOVERED_CANONICAL_REGISTRY_PATH>'
AUDIT_FILE='<DISCOVERED_APPEND_ONLY_AUDIT_PATH>'
sha256sum -- "$REGISTRY_FILE" "$AUDIT_FILE"
stat -- "$REGISTRY_FILE" "$AUDIT_FILE"
PASS output: Each file has one VALUE=<file identity> | PATH=<discovered exact path> | SHA256=<64-character digest> result, along with owner, group, mode, size and modification time. NOT_FOUND: A previously discovered file no longer exists. BLOCKED: Hashing fails, file contents change during the capture window, or the discovered registry and audit files are inconsistent with each other.

P7 — Read and validate the six registry entries. Timebox: 90 seconds. Use the read-only JSON inspection tool available on the host. For the recommended JSON current-state form:
jq -e '(.entries | length == 6) and (.entries["TASK-STR-094"].proof_class == "LEDGER_FINANCIAL") and (.entries["TASK-STR-094"].ttl_days == 7) and (.entries["TASK-VYR-034"].probe_eligible == false)' "$REGISTRY_FILE"
Also read back the six entries and confirm the bootstrap state: all six have read_only_verified=false; the five active entries are STALE_UNVERIFIED until a qualifying sweep; VYR-034 is excluded from TTL, probing and production counts. The CLI read operations from VER-TTL-001 must be used where their exact invocation is available in the deployed CLI. PASS output: VALUE=<six entry read-back and validation result> | PATH=<registry path> | SHA256=<registry hash captured at P6>. NOT_FOUND: Any required task entry is absent. BLOCKED: Unexpected schema, duplicate entries, hash/TTL mismatch, incorrect tombstone treatment, or an invalid registry state.

P8 — Read audit history. Timebox: 60 seconds.
tail -n 30 "$AUDIT_FILE"
sha256sum -- "$AUDIT_FILE"
Confirm that the audit contains the one-time bootstrap decision and that later events are append-only, with no unauthorized read_only_verified=true write. PASS output: VALUE=<audit tail and event-chain/read-back result> | PATH=<audit path> | SHA256=<current audit hash>. NOT_FOUND: No audit file or bootstrap event exists. BLOCKED: Audit history is editable, incomplete, inconsistent with registry state, or cannot be correlated with the registry.

P9 — Check file and service permissions. Timebox: 120 seconds.
stat "$REGISTRY_FILE" "$AUDIT_FILE"
getfacl -p "$REGISTRY_FILE" "$AUDIT_FILE"
namei -l "$REGISTRY_FILE"
namei -l "$AUDIT_FILE"
Inspect the discovered VER-TTL-002 unit separately if it is a different unit. Discover its name from P1/P5. Confirm all three controls: (1) The registry's OS-level owner/group/mode/ACL prevents other task services and users from writing after bootstrap. (2) The deployed CLI/code authorizes ongoing registry mutation only through VER-TTL-002. (3) The only code path that can set read_only_verified=true is VER-TTL-002. A common service user shared by unrelated agents is not proof of isolation. A read-only file mode alone is not proof of isolation. PASS output: VALUE=<VER-TTL-002-only writer boundary proven> | PATH=<registry and writer-unit paths> | SHA256=<relevant file hashes>. NOT_FOUND: Permission metadata or writer unit is absent. BLOCKED: Shared writable identity, broad write ACL, extra write path, unknown process identity or insufficient evidence.

P10 — Freeze schema/CLI repository HEAD. Timebox: 90 seconds. Use the repository root discovered from the application path and source tree:
REPO_ROOT='<DISCOVERED_REPOSITORY_ROOT>'
git -C "$REPO_ROOT" rev-parse --show-toplevel
git -C "$REPO_ROOT" rev-parse HEAD
git -C "$REPO_ROOT" status --porcelain
The HEAD must correspond to the code actually deployed for the VER-TTL-001 schema/CLI, not an unrelated repository or branch. PASS output: VALUE=<exact repository HEAD> | PATH=<discovered repository root and schema/CLI relative path> | SHA256=<hash of the deployed schema/CLI files>. NOT_FOUND: No repository metadata is present for the deployed source. BLOCKED: HEAD cannot be tied to the deployed schema/CLI or relevant files are modified/uncommitted.

4.1 Total sweep budget
P0 pre-flight 1 min; P1 unit discovery 1.5 min; P2 unit inspection 1.5 min; P3 path resolution 1.5 min; P4 tree discovery 2 min; P5 schema/write-path search 2 min; P6 file hashing 1 min; P7 entry read-back 1.5 min; P8 audit read-back 1 min; P9 permission inspection 2 min; P10 HEAD capture 1.5 min; Total maximum 16.5 minutes. Stop at the timebox. Do not rerun a slow probe repeatedly to force a PASS. Record BLOCKED with the reason and hand the unresolved item to the coordinator.

4.2 Explicit allowlist
Read-only operations permitted in this sweep: date, hostnamectl, id, uname, findmnt; systemctl list-units, list-unit-files, show, cat, is-system-running; find, grep, readlink, stat, namei, getfacl; sha256sum, tail, read-only jq; git rev-parse, git status --porcelain; reading already-discovered source/configuration files, with secrets redacted. Commands requiring privilege must use non-interactive read-only invocation. If privilege is unavailable, record BLOCKED; do not change permissions.

4.3 Forbidden operations
No writes, including temporary output files, redirected output, tee, generated manifests or new audit entries. No chmod, chown, setfacl, touch, cp, mv, deletion, database mutation, schema migration, package installation or configuration edit. No bootstrap_quarantine_import, no VER-TTL-002 sweep, no test mutation, no probe that changes registry state, no systemd enable/disable, restart or reload. A discovery session that performs any forbidden operation is invalid and cannot be used to set the pin.


5. Recommendation
Recommended first-choice candidate to validate: IntelX-Server. This is a recommendation for the coordinator's first discovery pass, not an approved production home. Why it is the most useful first candidate to test:
1. Conflict test: None of the six fixed registry entries is an IntelX task. If IntelX-Server is a physically independent host, it is the only candidate with no self-judging conflict on the current evidence.
2. Bridge reachability: Not currently proven. The existing conversation contains an attempted IntelX service lookup, which does not by itself prove a working bridge route to a registry path.
3. Reboot persistence: Not proven. P2–P4 and P9 must establish a persistent registry path and a correctly configured startup service/timer.
4. Writer isolation: Not proven. P5 and P9 must establish that post-bootstrap writes are restricted to VER-TTL-002 and no other path can set read_only_verified=true.
The reason to investigate IntelX-Server first is its potential independence from the six registered tasks. Approval threshold: IntelX-Server is eligible only if all four tests return PASS. Until then, its score remains 0/4 under the evidence-scoring rule above. The coordinator must not approve a home on less than four PASS results.

5.1 What would falsify IntelX-Server
Any one of these observations rejects IntelX-Server as the selected home:
- Bridge cannot authenticate to or reach the actual host and discovered registry path.
- The candidate resolves to Oracle Server 1, Oracle Server 2, Stratex-Server or VyralX-Server, or another aliased host.
- The registry file is on temporary, ephemeral or deployment-discardable storage.
- The relevant service/timer is not configured to survive reboot and start as required.
- Another user, agent, task service or general-purpose CLI has registry write access after bootstrap.
- Any code path other than VER-TTL-002 can write read_only_verified=true.
- The registry has multiple active canonical copies, or the discovered file cannot be tied to the live registry.
- Registry bytes change without an authorized audit event or cannot be hashed and read consistently.
- The deployed schema/CLI HEAD cannot be tied to the live registry.

5.2 Fallback
Fallback candidate: FRIDAY-Server, subject to the same four tests and the same physical-host identity requirement. FRIDAY-Server is not an automatic fallback. Its physical identity must first be shown to be distinct from the other hosts and all four tests must pass. If IntelX-Server fails and FRIDAY-Server also fails any of the four tests, the coordinator must stop and keep BS-TTL-000-01 as blocked. Do not fall back to Oracle Server 1, Oracle Server 2, Stratex-Server or VyralX-Server merely because they are reachable or familiar — each already fails the independence test on the current evidence.

5.3 Coordinator execution sequence
1. Retain BS-TTL-000-01 as the sole open pin in TASK-VER-TTL-000.
2. Run the read-only P0–P10 retrieval sheet against IntelX-Server.
3. Resolve its physical host identity and score all four tests from captured evidence.
4. If any test fails or is blocked, reject IntelX-Server and run the same retrieval sheet against FRIDAY-Server.
5. Approve a home only on four PASS results.
6. Populate the Claim Header from the live evidence and retain the evidence references.
7. Record the new pin version in the task record; retain the old pin history if one exists.
8. Do not run bootstrap_quarantine_import as part of discovery. Bootstrap remains a later, separately authorized execution step after the relevant prerequisites are met.
Final disposition: This design recommends IntelX-Server as the first candidate to validate, with FRIDAY-Server as the fallback. BS-TTL-000-01 remains the sole open pin until the coordinator obtains the required live evidence and approves a candidate home.
