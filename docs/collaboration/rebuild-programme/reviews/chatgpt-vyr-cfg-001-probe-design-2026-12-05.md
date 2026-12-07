# Filing note (coordinator-driver, 2026-12-05 ~02:27 IST)
- Source: ChatGPT lane "Design validation tasks" (chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8), Thinking ON, 6m 30s; delivered as a finished document in TASK-STANDARD-v1.1 format.
- Source file: ~/workspace/agents/d3d1b97d-a7e3-44b3-b33c-9541b63e0e3c/subagent-output/34eadea9-7c08-4d1c-b9dc-b0d3e12f9bfb-result-ad3ffd97a2a7.txt (report wrapper + FULL TEXT).
- This file is the FULL TEXT document extracted verbatim, starting at its "# TASK-VYR-CFG-001" title. Nothing added, reworded, or reconstructed.
- Source-document SHA256: 6f6a6fa47ce3fdb3e2009c6a04459780beafbafccdc1fa02bf68d35f5798f5bf
- Sweep status at filing: EXECUTED ONCE 2026-12-05 ~02:25 IST via bridge run_shell server 5 — result BLOCKED at P1 (4 service units match); no values recovered; no NONE_FOUND valid. Transcript + disambiguation in hidden_files/coordinator-driver-20261205-0218/ (VYR_CFG_001_SWEEP_RESULT.md).

---

# TASK-VYR-CFG-001 — VyralX-Server Subtitle Configuration Recovery: READ-ONLY One-Sweep Probe Set
    
    Execution mode: READ-ONLY — one sweep, one pass, no reruns
    Target: VyralX-Server
    Confirmed sizing: 2.0h — S
    Maximum host-side sweep time: 29 minutes
    Filing status: NOT COMPLETE — command design only; no host command has been executed by this record.
    
    ## 1. Identity and lineage
    
    | Field | Value |
    |---|---|
    | task_id | TASK-VYR-CFG-001 |
    | task_name / title | VyralX-Server Subtitle Configuration Recovery — READ-ONLY Probe Sweep |
    | standard | TASK-STANDARD-v1.1 |
    | schema_version | TASK-STANDARD-v1.1 |
    | task_class | ops_only |
    | target_host | VyralX-Server |
    | scoreboard_tier | P0_SCOREBOARD |
    | lane | VYRALX |
    | priority | P0 |
    | estimated_worker_hours | 2.0h |
    | size_band | S |
    | status_at_filing | NOT COMPLETE |
    | record_disposition | ACTIVE_RECREATE |
    | author | ChatGPT — design |
    | worker_queue | VYRALX |
    | assigned_worker | Unassigned until claimed |
    | affected_agents | VyralX |
    | component | Deployed subtitle-rendering configuration and its governing source chain |
    | task_type | Read-only production configuration discovery |
    | legacy_source_ids | Existing task TASK-VYR-CFG-001 |
    | legacy_id | TASK-VYR-CFG-001 |
    | original_status | BLOCKED_SOURCE — current board status not supplied or independently verified |
    | original_evidence_summary | Prior task context requires recovery of subtitle dwell minimum/maximum, CPS ceiling, spoken-word highlight tolerance, and font identity/hash. This sweep extends the requested recovery to ASS styling, chunking, BGM ducking, and the governing source for each value. No recovered values are asserted here. |
    | source_record_url | BLOCKED_SOURCE — no source-board URL supplied |
    | source_board_state | BLOCKED_SOURCE — current board state not independently checked |
    | recreation_batch | Not supplied |
    | duplicate_of | None identified |
    | supersedes | None — this is the read-only recovery specification for the existing task |
    | created_at | 2026-12-05; exact creation timestamp not supplied |
    | dependency_status | Requires access to the actual running VyralX-Server service and its readable deployed configuration sources |
    
    Task-class rationale: ops_only is used because this task is a one-time operational inspection. It does not modify application code, host configuration, service state, or deployment state. The TASK-STANDARD-v1.1 ops-only diff/CI-link exemption does not exempt the task from its live behavioural evidence or independent review.
    
    Target-host rule: VyralX-Server is the standard target-host enum value. The actual machine hostname, service-unit identity, application root, and configuration paths must be discovered on that host. None is inferred from this record.
    
    Expected deliverables:
    1. One operator-executable, read-only probe sweep in the exact order P0–P10.
    2. Discovery of the actual VyralX systemd service unit, its fragment/drop-ins, WorkingDirectory, ExecStart references, and EnvironmentFile sources.
    3. Discovery of the application tree and candidate governing configuration/source files without assuming their paths.
    4. SHA-256 hashes for every discovered source file read.
    5. A result row for each requested configuration parameter, with exact value/source/hash, NONE_FOUND, or BLOCKED.
    6. A source-to-value mapping identifying which file or environment source governs each recovered value.
    7. A final sweep transcript and an independent read-only review.
    
    Implementation approach: The operator opens one persistent Bash session on VyralX-Server through the approved bridge. The operator pastes P0 through P10 exactly once, in order. Variables are populated from discovery output and reused by later probes. No command writes to the host. The only allowed output is the bridge/terminal response, captured outside the host through the bridge's normal read channel.
    
    Affected files or services: The actual VyralX service unit, its drop-ins and environment files, the discovered VyralX application tree, and configuration/source files discovered during the sweep. Every literal path is obtained from live discovery and carried in variables such as $VYRALX_APP, $VYR_FRAGMENT, $VYR_ENV_PATHS, $CFG_FILE, and $VYR_SRC_FILES.
    
    Risk level: Medium — all commands are read-only, but an incomplete or incorrectly attributed source search could produce a false NONE_FOUND or misstate which value is active.
    
    Rollback plan: No host rollback is required because the sweep is prohibited from making changes. If a command attempts an unapproved action, stop the sweep immediately and report BLOCKED/ERROR. Do not attempt to repair the host, change permissions, alter service state, or rerun a failed probe within this task.
    
    ## 2. Canonical claim
    
    When the bridge operator runs the ordered P0–P10 probe sequence on the actual VyralX-Server host, using only the read-only command allowlist and the service/application paths discovered during the sweep, the sweep must return for every requested subtitle configuration value either its exact deployed value with the governing source path and SHA-256, or an honestly classified NONE_FOUND or BLOCKED result, satisfying the specified timeboxes and provenance rules, without writing files, changing permissions, restarting or reloading services, or changing any host or application state.
    
    A NONE_FOUND result is valid only after all discovered governing sources for that parameter have been searched successfully. A missing service unit, unreadable source, permission error, timeout, incomplete discovery, unresolved external source, or ambiguous precedence must never be represented as NONE_FOUND.
    
    ## 3. Problem statement
    
    VYR-GATE-002 requires the actual deployed subtitle configuration values and their governing sources. It must not treat a guessed value, an example config, a dormant code default, or an unreferenced ASS style as deployed truth.
    
    A reliable recovery therefore needs to establish three things for every requested value:
    1. Value: The exact deployed value or rule as represented by the governing source.
    2. Source: The actual file or environment source that governs the running service's value, not merely a file containing a similar key.
    3. Integrity: The SHA-256 of the exact source file read.
    
    The sweep must distinguish absence from failure. A search that finds no matching line in an incomplete or unreadable source set cannot establish NONE_FOUND.
    
    This task retrieves the deployed values for:
    1. Subtitle dwell bounds — minimum and maximum per chunk.
    2. Reading-speed ceiling — characters per second.
    3. Spoken-word highlight tolerance.
    4. Actual ASS style block — Fontname, Fontsize, Spacing, Outline, Alignment, MarginL, MarginR, MarginV.
    5. Subtitle chunking rule — words per chunk.
    6. Background-music ducking level.
    7. Governing config file or environment source for each value.
    
    The result feeds the conditional fallback designed for TASK-VYR-GATE-002. It does not itself apply a fallback, change deployed configuration, render a new video, or authorize publication.
    
    ## 4. Scope
    
    ### 4.1 In scope
    
    A. Read-only service and application discovery
    
    Discover the actual VyralX service unit and inspect only read-only systemd metadata. Recover:
    - Exact service-unit name.
    - Fragment path.
    - Drop-in paths.
    - WorkingDirectory.
    - ExecStart executable/script references, without dumping potentially sensitive command arguments.
    - EnvironmentFile source paths.
    - Active state, substate, and main PID for pre/post comparison.
    - The actual running process working directory and executable path, where accessible.
    
    Use the discovered runtime working directory as $VYRALX_APP. Do not substitute a guessed application directory.
    
    B. Read-only application-tree discovery
    
    Search the discovered application tree using bounded find commands. Search likely configuration and source formats, including:
    - YAML and TOML.
    - JSON and INI.
    - CFG, CONF, and properties files.
    - Environment files.
    - ASS subtitle files.
    - Python, JavaScript, TypeScript, shell, and related source files.
    
    Exclude secret/token directories and known credential files. Do not follow symlinked candidate configuration files automatically. An unresolved symlink that could govern one of the requested values makes the affected result BLOCKED.
    
    C. Exact value recovery
    
    Recover only the deployed values, preserving their original representation and units.
    
    | Probe | Required recovery |
    |---|---|
    | P4 — Dwell | Exact minimum and maximum dwell per subtitle chunk |
    | P5 — Reading speed | Exact reading-speed ceiling in characters per second |
    | P6 — Highlight | Exact spoken-word highlight tolerance and its configured unit/direction |
    | P7 — ASS | The actual ASS style block used, including the named fields |
    | P8 — Chunking | Exact words-per-chunk rule or expression |
    | P9 — BGM | Exact background-music ducking level and its configured unit/representation |
    | P10 — Source map | Governing file/environment source and loading/override chain for every recovered value |
    
    D. Per-file integrity
    
    Hash every discovered source file before the search probes read its contents. Each matching result must reference the SHA-256 of its source file. P10 performs a second hash inventory and compares it with the first to detect a source changing during the sweep.
    
    E. Result semantics
    
    Use only the following final statuses:
    - FOUND
    - NONE_FOUND
    - BLOCKED
    
    A timebox expiry is separately recorded as TIMEBOX_EXCEEDED, with the table's final status set to BLOCKED.
    
    ### 4.2 Explicitly out of scope
    
    - Any write to VyralX-Server.
    - Any application code change, config change, permission change, or file creation.
    - Any service start, stop, restart, reload, or process termination.
    - Any installation or update of system packages or tools.
    - Any deployment, render invocation, video publication, or publish authorization.
    - Any guessed configuration path or assumed service-unit name.
    - Any use of a sample/template file as proof of the active deployed value.
    - Any reading, hashing, copying, or printing of YouTube tokens, API credentials, private keys, or unrelated secrets.
    - Any provisional value substitution inside the recovery commands.
    - Any conversion of recovered values into different units unless the deployed source itself explicitly defines that conversion.
    - Any attempt to repair a missing or unreadable source during the sweep.
    
    ## 5. Acceptance criteria
    
    All criteria are atomic. Each requires a captured result and has an explicit failure condition.
    
    ### AC-001 — Read-only pre-flight and command safety
    
    Claim: When the operator begins P0 on the actual VyralX-Server host, the probe must establish the host identity, execution identity, required read-only command availability, and the no-write operating boundary before proceeding, without executing a modifying command.
    
    Given: The bridge operator has an approved shell session on the host.
    When: P0 is run once.
    Then: The pre-flight prints host identity, UTC time, operator identity, current directory, and the availability of the required read-only commands. The operator confirms the host matches the authoritative VyralX-Server inventory before continuing.
    
    Measurable assertion:
    - Hostname and execution identity are captured.
    - Required command availability is recorded.
    - The operator confirms the host is VyralX-Server.
    - No command outside the read-only allowlist is executed.
    - Any missing required command or unconfirmed host produces BLOCKED/ERROR.
    
    Evidence to capture: P0 transcript, host identity, time, operator identity, and command availability results.
    Failure condition: Wrong/unconfirmed host, missing required command, inability to establish the operator identity, or any attempted modification.
    
    ### AC-002 — Actual service unit and application-tree discovery
    
    Claim: When P1 and P2 inspect the running VyralX service, the sweep must identify the exact service unit and derive the application search root and environment sources from live systemd/runtime discovery, without assuming any application or configuration path.
    
    Given: The host is confirmed and the P0 pre-flight passes.
    When: P1 and P2 execute once.
    Then: The sweep discovers one unambiguous VyralX service unit, its fragment/drop-ins, working directory, runtime process directory, executable references, environment files, and bounded application source-file candidates.
    
    Measurable assertion:
    - Exactly one service unit is selected and its identity is recorded.
    - $VYRALX_APP is set only from discovered runtime/service information.
    - Every environment-file path added to the search is from systemd discovery output.
    - Candidate paths are discovered by find, not manually invented.
    - An ambiguous unit, missing service, absent runtime process, unreadable path, or unresolved symlink is classified as BLOCKED/ERROR.
    - No incomplete source discovery can authorize NONE_FOUND.
    
    Evidence to capture: P1 systemd properties, runtime path discovery, P2 candidate source list, symlink report, and source-discovery completeness status.
    Failure condition: A guessed path or unit is used, more than one possible unit remains unresolved, application root cannot be established, or the discovered source set is incomplete but later represented as complete.
    
    ### AC-003 — Source hashing and exact value extraction
    
    Claim: When P3–P9 search the discovered source set, the sweep must report every candidate configuration match with its exact value line, source path, and SHA-256, while distinguishing candidate matches from confirmed active deployed values.
    
    Given: P1/P2 have produced the discovered source list.
    When: P3 hashes the source list and P4–P9 execute once in order.
    Then: Each matching candidate is displayed with its source path and the SHA-256 from P3. A value becomes final FOUND only after P10 confirms that the file/environment source is part of the active configuration chain and that precedence is established.
    
    Measurable assertion:
    - Every regular source file read is included in the P3 hash manifest.
    - Every matching path has a corresponding SHA-256.
    - Dwell, CPS, highlight, ASS, chunking, and BGM use their specified search terms.
    - Values are preserved exactly as configured, including units, field order, key name, and style identifier.
    - A candidate found only in an example, test, archived, or inactive file is not declared a deployed FOUND.
    - An unresolved active-source path or override makes the affected result BLOCKED.
    
    Evidence to capture: P3 hash manifest; P4–P9 search outputs; source path; exact matched value; P10 source-chain proof; final hash inventory.
    Failure condition: A value is inferred from an example or inactive file, a source hash is missing, a file read was not hashed, or a candidate match is called the active deployed value without source-chain proof.
    
    ### AC-004 — Correct FOUND, NONE_FOUND, BLOCKED, and TIMEBOX_EXCEEDED handling
    
    Claim: When a recovery probe completes or encounters an error, the sweep must classify the result according to the complete-source and timebox rules, without converting a failed search into NONE_FOUND.
    
    Given: A parameter-specific search is being executed.
    When: The probe returns matches, no matches, a read/access error, an incomplete-source condition, or a timeout.
    Then: The final status is FOUND, NONE_FOUND, or BLOCKED, with TIMEBOX_EXCEEDED recorded as the probe result when its timebox expires.
    
    Measurable assertion:
    - FOUND requires exact value, governing source path, and SHA-256.
    - NONE_FOUND requires a complete and successful search of all discovered governing sources with no matching key/value.
    - BLOCKED is mandatory for unreadable sources, permission errors, missing/ambiguous service units, unresolved external configuration, hash failure, or unknown precedence.
    - A timebox expiry records TIMEBOX_EXCEEDED and final status BLOCKED.
    - A no-match result from a partial search is never promoted to NONE_FOUND.
    
    Evidence to capture: Probe ID, command exit result, timebox used, final status, exact match/no-match output, and corresponding hash evidence.
    Failure condition: Any BLOCKED, incomplete, permission-denied, errored, or timed-out probe is reported as NONE_FOUND; or a final FOUND lacks a source path/hash.
    
    ### AC-005 — Governing-source mapping and integrity stability
    
    Claim: When P10 traces configuration loading and repeats the source-file hash inventory, the sweep must establish which file or environment source governs each recovered value and confirm that the source files remained unchanged during the sweep.
    
    Given: The candidate matches and P3 hash inventory exist.
    When: P10 traces the service's configuration-loading and override path and repeats the source hashes.
    Then: Each FOUND value is linked to its actual governing source. The final hashes match the P3 inventory. Any unresolved external source, ambiguous override, or changed source makes the affected result BLOCKED.
    
    Measurable assertion:
    - Each FOUND result maps to a specific file/environment source and key/field.
    - The service's loading/override chain supports the source attribution.
    - Every referenced external source is either included and hashed or explicitly blocked.
    - P10 final SHA-256 values match the P3 values.
    - Pre/post service state comparison is unchanged; a change is recorded as BLOCKED/ERROR and not attributed to this sweep without evidence.
    - No candidate file is mistaken for the effective source solely because it contains a matching key.
    
    Evidence to capture: P10 configuration-loader trace, source-to-value map, initial/final hash comparison, and pre/post service state.
    Failure condition: A governing source cannot be established, hashes differ, a config path is referenced but not searched, or a result is marked FOUND despite unresolved precedence.
    
    ### AC-006 — One-sweep limit, time budget, and GATE-002 feed-in
    
    Claim: When P0–P10 execute in the defined order, the operator must finish within the 29-minute maximum, run each probe at most once, and produce results that map only the three permitted NONE_FOUND cases into the GATE-002 fallback.
    
    Given: The operator has started P0.
    When: The ordered sweep proceeds through P10.
    Then: Each probe runs once, the timebox for each is enforced, and any expired probe moves on as TIMEBOX_EXCEEDED/BLOCKED without a rerun. Final results are mapped to TASK-VYR-GATE-002 under the rules in section 8.
    
    Measurable assertion:
    - Total allocated probe time is 29 minutes or less.
    - No probe is rerun within the sweep.
    - Every timeout is explicitly identified.
    - Only dwell, CPS, and highlight NONE_FOUND can activate the specified provisional fallbacks.
    - ASS style, chunking, and BGM NONE_FOUND remain BLOCKED_SOURCE.
    - No other fallback value is invented.
    
    Evidence to capture: Ordered sweep transcript, per-probe start/end or elapsed time, result table, and GATE-002 feed-in mapping.
    Failure condition: The sweep exceeds its 30-minute maximum, any probe is rerun, a timeout is called NONE_FOUND, or an unsupported provisional value is introduced.
    
    ## 6. Live proof route
    
    Proof route ID: VYR-CFG-001-PRODUCTION-READONLY-SWEEP
    Proof mode: PRODUCTION_LIVE
    Target server: VyralX-Server
    Target service: The actual running VyralX service unit discovered by P1.
    Target environment: The live VyralX-Server production host and its deployed subtitle-configuration sources.
    Entrypoint: The approved bridge operator's Bash shell on the target host. The service unit, application directory, and file paths are discovered during P1/P2; no entrypoint path is pre-supplied.
    Trigger: Operator starts P0 after confirming the host against the authoritative VyralX-Server inventory. P0–P10 are then pasted once in order.
    
    ### 6.1 READ-ONLY allowlist
    
    Only the following commands and operations are permitted:
    
    | Command / operation | Permitted use |
    |---|---|
    | hostname, date -u, id, pwd | Identify host, time, operator, and current shell directory |
    | command -v | Check that read-only tools exist |
    | Bash built-ins: printf, read, test, [[ ]], variables, arrays, functions, loops | Store discovery results in shell memory and print the result |
    | systemctl list-unit-files | Discover service-unit names |
    | systemctl show | Read service properties, paths, and state |
    | find | Bounded discovery of candidate files and symlinks |
    | grep | Read-only search of discovered files |
    | awk, sed, sort | Read-only parsing and output filtering |
    | readlink -f | Resolve discovered runtime paths and process symlinks |
    | sha256sum | Hash discovered source files |
    | xargs | Pass discovered file paths to sha256sum |
    | timeout | Enforce probe timeboxes on read-only commands |
    
    timeout may stop its own read-only inspection child when its timebox expires. It must never be applied to the VyralX service process.
    
    ### 6.2 Forbidden command list
    
    The following commands and operations are prohibited throughout the sweep:
    - sed -i.
    - Shell output redirection to files, including >, >>, or output redirection through another command.
    - tee.
    - Any systemctl start, stop, restart, reload, enable, disable, or daemon-reload.
    - chmod, chown, rm, mv, cp, touch, mkdir, rmdir.
    - kill, pkill, killall.
    - Any editor, including vi, vim, nano, or other interactive editing tool.
    - Any package installation, update, or removal command.
    - Any command that writes a configuration value or environment variable to a host file.
    - Any command that invokes a deployment, application mutation, render, upload, or publish action.
    - Reading, hashing, copying, or printing YouTube tokens, API credentials, private keys, or unrelated secret files.
    - Any guessed path, guessed config filename, or guessed service name.
    
    Do not use a command outside the allowlist because it appears convenient.
    
    ### 6.3 Operator execution rule
    
    Use one persistent Bash session so that discovered variables remain available between probes.
    
    Paste P0, then P1, P2, P3, P4, P5, P6, P7, P8, P9, and P10 exactly once, in that order.
    
    Do not paste a block again because output was unclear. A timeout, permission failure, or ambiguous result is recorded and the sweep moves on. Do not run a second sweep inside the same 30-minute window.
    
    ### 6.4 P0 — Pre-flight read-only safety check
    
    Hard timebox: 1 minute.
    Purpose: Confirm the execution context and define the read-only helper functions used by later probes.
    Pass output shape: PREFLIGHT=PASS | HOST=<discovered hostname> | UTC=<timestamp> | OPERATOR=<id result> | REQUIRED_TOOLS=AVAILABLE
    If the actual host cannot be confirmed against the VyralX-Server inventory, the operator must stop and record BLOCKED.
    
    Exact command:
    ```
    printf '%s\n' '=== P0 PREFLIGHT: READ-ONLY SAFETY ==='
    printf 'BASH_VERSION=%s\n' "$BASH_VERSION"
    printf 'HOST='
    hostname
    printf 'UTC='
    date -u '+%Y-%m-%dT%H:%M:%SZ'
    printf 'OPERATOR='
    id
    printf 'SHELL_CWD='
    pwd
    
    VYR_PREFLIGHT_FAIL=0
    for CMD in systemctl timeout find grep awk sed sha256sum xargs readlink; do
      if command -v "$CMD"; then
        printf 'TOOL_AVAILABLE=%s\n' "$CMD"
      else
        printf 'TOOL_MISSING=%s\n' "$CMD"
        VYR_PREFLIGHT_FAIL=1
      fi
    done
    
    VYR_SRC_FILES=()
    declare -A VYR_SOURCE_SEEN=()
    VYR_SOURCE_SET_COMPLETE=1
    VYR_HASH_OK=0
    VYR_HASH_MANIFEST=''
    
    vyr_add_source() {
      local CANDIDATE="$1"
    
      [[ -n "$CANDIDATE" ]] || return 0
    
      case "$CANDIDATE" in
        */secrets/*|*/tokens/*|*/.ssh/*|*/.gnupg/*|*youtube-token.json)
          printf 'BLOCKED_SECRET_OR_TOKEN_PATH=%s\n' "$CANDIDATE"
          VYR_SOURCE_SET_COMPLETE=0
          return 0
          ;;
      esac
    
      if [[ "$CANDIDATE" == *:* || "$CANDIDATE" == *$'\n'* ]]; then
        printf 'BLOCKED_UNSUPPORTED_PATH_FORMAT=%s\n' "$CANDIDATE"
        VYR_SOURCE_SET_COMPLETE=0
        return 0
      fi
    
      if [[ -L "$CANDIDATE" ]]; then
        printf 'BLOCKED_SYMLINK_SOURCE=%s\n' "$CANDIDATE"
        VYR_SOURCE_SET_COMPLETE=0
        return 0
      fi
    
      if [[ -f "$CANDIDATE" && -r "$CANDIDATE" ]]; then
        if [[ -z "${VYR_SOURCE_SEEN[$CANDIDATE]+x}" ]]; then
          VYR_SRC_FILES+=("$CANDIDATE")
          VYR_SOURCE_SEEN["$CANDIDATE"]=1
        fi
      else
        printf 'BLOCKED_UNREADABLE_OR_MISSING_SOURCE=%s\n' "$CANDIDATE"
        VYR_SOURCE_SET_COMPLETE=0
      fi
    }
    
    vyr_probe() {
      local PROBE_ID="$1"
      local REGEX="$2"
      local SECONDS_LIMIT="$3"
      local MATCHES RC MATCH_FILES CFG_FILE HASH
    
      if [[ "${#VYR_SRC_FILES[@]}" -eq 0 ]]; then
        printf 'PROBE=%s STATUS=BLOCKED REASON=NO_DISCOVERED_SOURCE_FILES\n' "$PROBE_ID"
        return 2
      fi
    
      MATCHES="$(timeout "${SECONDS_LIMIT}s" grep -nEiH -- "$REGEX" "${VYR_SRC_FILES[@]}")"
      RC=$?
    
      if [[ "$RC" -eq 0 ]]; then
        printf 'PROBE=%s RESULT=CANDIDATE_MATCHES\n' "$PROBE_ID"
        printf '%s\n' "$MATCHES"
    
        MATCH_FILES="$(printf '%s\n' "$MATCHES" | awk -F: '!seen[$1]++ {print $1}')"
    
        while IFS= read -r CFG_FILE; do
          [[ -n "$CFG_FILE" ]] || continue
    
          HASH="$(printf '%s\n' "$VYR_HASH_MANIFEST" | awk -v p="$CFG_FILE" '{
            h=$1
            s=$0
            sub(/^[^[:space:]]+[[:space:]]+/, "", s)
            if (s==p) {print h; exit}
          }')"
    
          if [[ -n "$HASH" ]]; then
            printf 'SOURCE_PATH=%s SHA256=%s\n' "$CFG_FILE" "$HASH"
          else
            printf 'SOURCE_PATH=%s SHA256=BLOCKED_HASH_NOT_IN_P3\n' "$CFG_FILE"
            VYR_SOURCE_SET_COMPLETE=0
          fi
        done <<< "$MATCH_FILES"
    
      elif [[ "$RC" -eq 1 ]]; then
        if [[ "$VYR_SOURCE_SET_COMPLETE" == "1" && "$VYR_HASH_OK" == "1" ]]; then
          printf 'PROBE=%s RESULT=NO_MATCH_IN_DISCOVERED_SET; FINAL_NONE_FOUND_PENDING_P10\n' "$PROBE_ID"
        else
          printf 'PROBE=%s STATUS=BLOCKED REASON=INCOMPLETE_SOURCE_SET_OR_HASHES\n' "$PROBE_ID"
        fi
    
      elif [[ "$RC" -eq 124 || "$RC" -eq 137 ]]; then
        printf 'PROBE=%s RESULT=TIMEBOX_EXCEEDED STATUS=BLOCKED\n' "$PROBE_ID"
    
      else
        printf 'PROBE=%s STATUS=BLOCKED REASON=GREP_ERROR EXIT_CODE=%s\n' "$PROBE_ID" "$RC"
        if [[ -n "$MATCHES" ]]; then
          printf '%s\n' "$MATCHES"
        fi
      fi
    }
    
    if [[ "$VYR_PREFLIGHT_FAIL" -eq 0 ]]; then
      printf '%s\n' 'PREFLIGHT=PASS'
    else
      printf '%s\n' 'PREFLIGHT=BLOCKED'
      VYR_SOURCE_SET_COMPLETE=0
    fi
    ```
    
    P0 does not inspect or change the application. If PREFLIGHT=BLOCKED, continue only to record the blocker; do not claim any parameter NONE_FOUND.
    
    ### 6.5 P1 — Discover the actual service unit and runtime paths
    
    Hard timebox: 3 minutes.
    Purpose: Find the unique VyralX service unit and discover the paths from systemd/runtime metadata.
    Pass output shape: SERVICE_UNIT=<exact discovered unit>, FRAGMENT_PATH=<discovered path>, DROP_IN_PATHS=<discovered paths>, WORKING_DIRECTORY=<discovered value>, ENVIRONMENT_FILES=<discovered paths>, RUNTIME_CWD=<resolved path>, EXECSTART_FILE_REFERENCES=<discovered references>.
    No path is pre-filled.
    
    Exact command:
    ```
    printf '%s\n' '=== P1 SERVICE UNIT DISCOVERY ==='
    
    VYR_UNIT_CANDIDATES="$(timeout 90s systemctl list-unit-files --type=service --no-legend --no-pager | awk 'tolower($1) ~ /vyralx/ {print $1}')"
    VYR_UNIT_RC=$?
    
    if [[ "$VYR_UNIT_RC" -ne 0 ]]; then
      printf 'P1 STATUS=BLOCKED SYSTEMCTL_DISCOVERY_EXIT=%s\n' "$VYR_UNIT_RC"
      VYR_SOURCE_SET_COMPLETE=0
    else
      VYR_UNIT_COUNT="$(printf '%s\n' "$VYR_UNIT_CANDIDATES" | awk 'NF {n++} END {print n+0}')"
    
      if [[ "$VYR_UNIT_COUNT" -ne 1 ]]; then
        printf 'P1 STATUS=BLOCKED SERVICE_UNIT_MATCH_COUNT=%s\n' "$VYR_UNIT_COUNT"
        printf 'CANDIDATES_BEGIN\n%s\nCANDIDATES_END\n' "$VYR_UNIT_CANDIDATES"
        VYR_SOURCE_SET_COMPLETE=0
      else
        VYR_SVC="$(printf '%s\n' "$VYR_UNIT_CANDIDATES" | awk 'NF {print; exit}')"
        printf 'VYR_SVC=%s\n' "$VYR_SVC"
    
        VYR_UNIT_PROPS="$(timeout 45s systemctl show "$VYR_SVC" -p FragmentPath -p DropInPaths -p WorkingDirectory -p EnvironmentFiles -p ExecStart -p ActiveState -p SubState -p MainPID --no-pager)"
        VYR_SHOW_RC=$?
    
        if [[ "$VYR_SHOW_RC" -ne 0 ]]; then
          printf 'P1 STATUS=BLOCKED SYSTEMCTL_SHOW_EXIT=%s\n' "$VYR_SHOW_RC"
          VYR_SOURCE_SET_COMPLETE=0
        else
          VYR_FRAGMENT="$(printf '%s\n' "$VYR_UNIT_PROPS" | awk -F= '$1=="FragmentPath" {print substr($0,index($0,"=")+1); exit}')"
          VYR_DROPINS="$(printf '%s\n' "$VYR_UNIT_PROPS" | awk -F= '$1=="DropInPaths" {print substr($0,index($0,"=")+1); exit}')"
          VYR_WORKDIR="$(printf '%s\n' "$VYR_UNIT_PROPS" | awk -F= '$1=="WorkingDirectory" {print substr($0,index($0,"=")+1); exit}')"
          VYR_ENV_RAW="$(printf '%s\n' "$VYR_UNIT_PROPS" | awk -F= '$1=="EnvironmentFiles" {print substr($0,index($0,"=")+1); exit}')"
          VYR_EXECSTART_RAW="$(printf '%s\n' "$VYR_UNIT_PROPS" | awk -F= '$1=="ExecStart" {print substr($0,index($0,"=")+1); exit}')"
          VYR_MAINPID="$(printf '%s\n' "$VYR_UNIT_PROPS" | awk -F= '$1=="MainPID" {print $2; exit}')"
    
          VYR_STATE_BEFORE="$(printf '%s\n' "$VYR_UNIT_PROPS" | awk -F= '$1=="ActiveState" || $1=="SubState" || $1=="MainPID" {print}' | sort)"
    
          VYR_EXEC_FILES="$(printf '%s\n' "$VYR_EXECSTART_RAW" | grep -oE '/[^ ;,}]+\.(py|js|mjs|cjs|sh)' | sort -u)"
    
          printf 'FRAGMENT_PATH=%s\n' "$VYR_FRAGMENT"
          printf 'DROP_IN_PATHS=%s\n' "$VYR_DROPINS"
          printf 'WORKING_DIRECTORY=%s\n' "$VYR_WORKDIR"
          printf 'ENVIRONMENT_FILES_RAW=%s\n' "$VYR_ENV_RAW"
          printf 'EXECSTART_SCRIPT_REFERENCES=%s\n' "$VYR_EXEC_FILES"
          printf 'SERVICE_STATE_BEFORE=%s\n' "$VYR_STATE_BEFORE"
    
          if [[ -z "$VYR_MAINPID" || "$VYR_MAINPID" == "0" ]]; then
            printf '%s\n' 'P1 STATUS=BLOCKED REASON=NO_RUNNING_MAINPID'
            VYR_SOURCE_SET_COMPLETE=0
          else
            VYR_RUNTIME_CWD="$(timeout 10s readlink -f -- "/proc/$VYR_MAINPID/cwd")"
            VYR_RUNTIME_EXE="$(timeout 10s readlink -f -- "/proc/$VYR_MAINPID/exe")"
    
            printf 'RUNTIME_CWD=%s\n' "$VYR_RUNTIME_CWD"
            printf 'RUNTIME_EXE=%s\n' "$VYR_RUNTIME_EXE"
    
            if [[ -n "$VYR_RUNTIME_CWD" && -d "$VYR_RUNTIME_CWD" ]]; then
              VYRALX_APP="$VYR_RUNTIME_CWD"
            else
              printf '%s\n' 'P1 STATUS=BLOCKED REASON=RUNTIME_CWD_NOT_RESOLVED'
              VYR_SOURCE_SET_COMPLETE=0
            fi
    
            if [[ -n "$VYR_WORKDIR" && -d "$VYR_WORKDIR" ]]; then
              VYR_WORKDIR_CANON="$(timeout 10s readlink -f -- "$VYR_WORKDIR")"
              if [[ "$VYR_WORKDIR_CANON" != "$VYR_RUNTIME_CWD" ]]; then
                printf 'P1 STATUS=BLOCKED WORKDIR_RUNTIME_CWD_MISMATCH WORKDIR=%s RUNTIME_CWD=%s\n' "$VYR_WORKDIR_CANON" "$VYR_RUNTIME_CWD"
                VYR_SOURCE_SET_COMPLETE=0
              fi
            fi
          fi
        fi
      fi
    fi
    ```
    
    If no unique service unit is found, do not select one based on guesswork. If the service has no running MainPID, record BLOCKED. Do not treat a missing service unit as NONE_FOUND for any parameter.
    
    ### 6.6 P2 — Discover application files, environment sources, and symlinks
    
    Hard timebox: 4 minutes.
    Purpose: Populate $VYR_SRC_FILES from the live runtime directory, service unit, drop-ins, environment files, and discovered ExecStart script references.
    Pass output shape: VYRALX_APP=<runtime-discovered directory>, followed by the exact candidate file list and a count. Symlink candidates are separately reported and not followed automatically.
    
    Exact command:
    ```
    printf '%s\n' '=== P2 APPLICATION AND CONFIG SOURCE DISCOVERY ==='
    
    if [[ -z "$VYRALX_APP" || ! -d "$VYRALX_APP" ]]; then
      printf '%s\n' 'P2 STATUS=BLOCKED REASON=VYRALX_APP_NOT_DISCOVERED'
      VYR_SOURCE_SET_COMPLETE=0
    else
      printf 'VYRALX_APP=%s\n' "$VYRALX_APP"
    
      VYR_APP_FILES_RAW="$(timeout 180s find "$VYRALX_APP" -maxdepth 7 -type f \
        \( -iname '*.yaml' -o -iname '*.yml' -o -iname '*.toml' \
           -o -iname '*.json' -o -iname '*.json5' -o -iname '*.jsonc' \
           -o -iname '*.ini' -o -iname '*.cfg' -o -iname '*.conf' \
           -o -iname '*.properties' -o -name '.env' -o -name '.env.*' \
           -o -iname '*.ass' -o -iname '*.py' -o -iname '*.js' \
           -o -iname '*.ts' -o -iname '*.mjs' -o -iname '*.cjs' \
           -o -iname '*.sh' \) \
        ! -path '*/.git/*' \
        ! -path '*/node_modules/*' \
        ! -path '*/.venv/*' \
        ! -path '*/venv/*' \
        ! -path '*/__pycache__/*' \
        ! -path '*/secrets/*' \
        ! -path '*/tokens/*' \
        ! -path '*/.ssh/*' \
        ! -path '*/.gnupg/*' \
        ! -path '*/data/secrets/*' \
        -print)"
      VYR_FIND_RC=$?
    
      if [[ "$VYR_FIND_RC" -ne 0 ]]; then
        printf 'APP_FIND_STATUS=BLOCKED EXIT_CODE=%s\n' "$VYR_FIND_RC"
        VYR_SOURCE_SET_COMPLETE=0
      fi
    
      VYR_SYMLINKS_RAW="$(timeout 30s find "$VYRALX_APP" -maxdepth 7 -type l \
        \( -iname '*.yaml' -o -iname '*.yml' -o -iname '*.toml' \
           -o -iname '*.json' -o -iname '*.ini' -o -iname '*.cfg' \
           -o -iname '*.conf' -o -iname '*.properties' -o -iname '*.ass' \
           -o -name '.env' -o -name '.env.*' \) \
        ! -path '*/.git/*' \
        ! -path '*/node_modules/*' \
        ! -path '*/secrets/*' \
        ! -path '*/tokens/*' \
        ! -path '*/data/secrets/*' \
        -print)"
      VYR_LINK_RC=$?
    
      if [[ "$VYR_LINK_RC" -ne 0 ]]; then
        printf 'SYMLINK_DISCOVERY=BLOCKED EXIT_CODE=%s\n' "$VYR_LINK_RC"
        VYR_SOURCE_SET_COMPLETE=0
      fi
    
      if [[ -n "$VYR_SYMLINKS_RAW" ]]; then
        printf 'SYMLINK_CANDIDATES_BEGIN\n%s\nSYMLINK_CANDIDATES_END\n' "$VYR_SYMLINKS_RAW"
        printf '%s\n' 'SYMLINK_STATUS=BLOCKED — no symlink target followed in this sweep'
        VYR_SOURCE_SET_COMPLETE=0
      else
        printf '%s\n' 'SYMLINK_CANDIDATES=NONE'
      fi
    
      while IFS= read -r CFG_FILE; do
        [[ -n "$CFG_FILE" ]] && vyr_add_source "$CFG_FILE"
      done <<< "$VYR_APP_FILES_RAW"
    
      vyr_add_source "$VYR_FRAGMENT"
    
      for CFG_FILE in $VYR_DROPINS; do
        vyr_add_source "$CFG_FILE"
      done
    
      VYR_ENV_PATHS="$(printf '%s\n' "$VYR_ENV_RAW" | grep -oE 'path=[^ ;}]+' | sed 's/^path=//')"
    
      if [[ -n "$VYR_ENV_RAW" && -z "$VYR_ENV_PATHS" ]]; then
        printf '%s\n' 'ENVIRONMENT_FILE_DISCOVERY=BLOCKED — systemd listed EnvironmentFiles but their paths could not be parsed'
        VYR_SOURCE_SET_COMPLETE=0
      fi
    
      for CFG_FILE in $VYR_ENV_PATHS; do
        vyr_add_source "$CFG_FILE"
      done
    
      while IFS= read -r CFG_FILE; do
        [[ -n "$CFG_FILE" ]] && vyr_add_source "$CFG_FILE"
      done <<< "$VYR_EXEC_FILES"
    
      printf 'SOURCE_FILE_COUNT=%s\n' "${#VYR_SRC_FILES[@]}"
      printf '%s\n' 'DISCOVERED_SOURCE_FILES_BEGIN'
      for CFG_FILE in "${VYR_SRC_FILES[@]}"; do
        printf 'CFG_FILE=%s\n' "$CFG_FILE"
      done
      printf '%s\n' 'DISCOVERED_SOURCE_FILES_END'
    
      if [[ "${#VYR_SRC_FILES[@]}" -eq 0 ]]; then
        printf '%s\n' 'P2 STATUS=BLOCKED REASON=NO_READABLE_SOURCE_FILES'
        VYR_SOURCE_SET_COMPLETE=0
      fi
    fi
    ```
    
    $CFG_FILE is a loop variable set to each exact discovered file path. It is not a preselected path. The search extension list is a discovery filter, not a claim that all VyralX settings must live in those formats. If the deployed source chain references another file type or a file outside this search root, the affected parameter remains BLOCKED until that source can be discovered and hashed.
    
    ### 6.7 P3 — Hash every discovered source file
    
    Hard timebox: 3 minutes.
    Purpose: Build the SHA-256 inventory before any configuration search reads source contents.
    Pass output shape: One SHA256  PATH line for each discovered source file and HASH_INVENTORY=COMPLETE.
    
    Exact command:
    ```
    printf '%s\n' '=== P3 SOURCE HASH INVENTORY ==='
    
    if [[ "${#VYR_SRC_FILES[@]}" -eq 0 ]]; then
      printf '%s\n' 'P3 STATUS=BLOCKED REASON=NO_SOURCE_FILES'
      VYR_HASH_OK=0
      VYR_SOURCE_SET_COMPLETE=0
    else
      VYR_HASH_MANIFEST="$(printf '%s\0' "${VYR_SRC_FILES[@]}" | timeout 150s xargs -0 -r sha256sum --)"
      VYR_HASH_RC=$?
    
      printf '%s\n' "$VYR_HASH_MANIFEST"
    
      VYR_HASH_COUNT="$(printf '%s\n' "$VYR_HASH_MANIFEST" | awk 'NF {n++} END {print n+0}')"
    
      if [[ "$VYR_HASH_RC" -eq 0 && "$VYR_HASH_COUNT" -eq "${#VYR_SRC_FILES[@]}" ]]; then
        VYR_HASH_OK=1
        printf 'HASH_INVENTORY=COMPLETE FILE_COUNT=%s\n' "$VYR_HASH_COUNT"
      elif [[ "$VYR_HASH_RC" -eq 124 || "$VYR_HASH_RC" -eq 137 ]]; then
        printf 'P3 RESULT=TIMEBOX_EXCEEDED STATUS=BLOCKED HASHED_COUNT=%s EXPECTED_COUNT=%s\n' "$VYR_HASH_COUNT" "${#VYR_SRC_FILES[@]}"
        VYR_HASH_OK=0
        VYR_SOURCE_SET_COMPLETE=0
      else
        printf 'P3 STATUS=BLOCKED HASH_EXIT=%s HASHED_COUNT=%s EXPECTED_COUNT=%s\n' "$VYR_HASH_RC" "$VYR_HASH_COUNT" "${#VYR_SRC_FILES[@]}"
        VYR_HASH_OK=0
        VYR_SOURCE_SET_COMPLETE=0
      fi
    fi
    ```
    
    A source file that cannot be read or hashed is a blocker. Do not omit it and then report a complete search.
    
    ### 6.8 P4 — Recover subtitle dwell bounds
    
    Hard timebox: 2 minutes.
    Purpose: Search for the exact minimum and maximum dwell-per-chunk settings, including alternate key names and source-code references.
    Search terms: dwell, min_dwell, max_dwell, subtitle duration/hold variants.
    Pass output shape:
    - Candidate match: exact matching line(s), SOURCE_PATH=<discovered path>, SHA256=<P3 hash>.
    - No match: NO_MATCH_IN_DISCOVERED_SET, pending P10 completeness.
    - Timeout: TIMEBOX_EXCEEDED, final status BLOCKED.
    
    Exact command:
    ```
    printf '%s\n' '=== P4 DWELL BOUNDS ==='
    vyr_probe P4_DWELL 'dwell|min_dwell|max_dwell|subtitle.{0,24}(duration|hold)|(duration|hold).{0,24}subtitle' 90
    ```
    
    Record minimum and maximum separately in the result table. Do not infer units or fill a missing bound from a different source.
    
    ### 6.9 P5 — Recover reading-speed ceiling
    
    Hard timebox: 2 minutes.
    Purpose: Search for the exact reading-speed ceiling, with alternate CPS key spellings.
    Search terms: cps, chars_per_second, characters_per_second, reading_speed, and camel-case variants.
    Pass output shape:
    - Candidate match: exact value line(s), source path, SHA-256.
    - No match: NO_MATCH_IN_DISCOVERED_SET, pending P10 completeness.
    - Timeout: TIMEBOX_EXCEEDED, final status BLOCKED.
    
    Exact command:
    ```
    printf '%s\n' '=== P5 READING SPEED ==='
    vyr_probe P5_CPS '(^|[^[:alnum:]_])(cps|chars_per_second|characters_per_second|reading_speed|readingSpeed)([^[:alnum:]_]|$)' 90
    ```
    
    Do not convert a different unit into CPS unless the deployed source explicitly specifies the conversion. Preserve the exact deployed representation.
    
    ### 6.10 P6 — Recover spoken-word highlight tolerance
    
    Hard timebox: 2 minutes.
    Purpose: Search for the exact spoken-word highlighting timing tolerance and its configured unit/direction.
    Search terms: highlight, karaoke, tolerance, sync, word_offset, and timing-related variants.
    Pass output shape:
    - Candidate match: exact value line(s), source path, SHA-256.
    - No match: NO_MATCH_IN_DISCOVERED_SET, pending P10 completeness.
    - Timeout: TIMEBOX_EXCEEDED, final status BLOCKED.
    
    Exact command:
    ```
    printf '%s\n' '=== P6 SPOKEN-WORD HIGHLIGHT TOLERANCE ==='
    vyr_probe P6_HIGHLIGHT 'highlight|karaoke|tolerance|sync|word.{0,24}(offset|onset|time)|(?:offset|onset|time).{0,24}word' 90
    ```
    
    Do not assume the value is symmetric, measured in milliseconds, or relative to the word onset unless the deployed source states that.
    
    ### 6.11 P7 — Recover the ASS style block actually used
    
    Hard timebox: 4 minutes.
    Purpose: Identify the actual ASS style block used by the deployed rendering pipeline and recover its style fields.
    Required fields: Fontname, Fontsize, Spacing, Outline, Alignment, MarginL, MarginR, MarginV.
    The Format: line defines the field order. The corresponding Style: line must be interpreted using that order. A matching Style: row in an unreferenced or inactive ASS file is only a candidate, not proof of the active style.
    Pass output shape: [V4+ Styles] or equivalent section, its Format: line, the active Style: row, candidate source path, and SHA-256.
    
    Exact command:
    ```
    printf '%s\n' '=== P7 ASS STYLE BLOCK ==='
    vyr_probe P7_ASS_STYLE '^\[V4\+ Styles\]|^\[V4 Styles\]|^Format:|^Style:|Fontname|Fontsize|Spacing|Outline|Alignment|MarginL|MarginR|MarginV|ass_style|subtitle.{0,24}style|style.{0,24}subtitle' 180
    ```
    
    The active style must be linked to the actual renderer configuration or generated subtitle output. If several style blocks exist and active selection cannot be proven, record BLOCKED, not FOUND.
    
    ### 6.12 P8 — Recover chunking rule
    
    Hard timebox: 2 minutes.
    Purpose: Recover the exact deployed chunking rule, including alternate names and expressions.
    Search terms: chunk, words_per_chunk, wordsPerChunk, chunk_size, words per chunk, and subtitle chunk variants.
    Pass output shape:
    - Candidate match: exact rule/value/expression, source path, SHA-256.
    - No match: NO_MATCH_IN_DISCOVERED_SET, pending P10 completeness.
    - Timeout: TIMEBOX_EXCEEDED, final status BLOCKED.
    
    Exact command:
    ```
    printf '%s\n' '=== P8 CHUNKING RULE ==='
    vyr_probe P8_CHUNKING 'chunk|words_per_chunk|wordsPerChunk|chunk_size|words.{0,12}per.{0,12}chunk|subtitle.{0,24}chunk' 90
    ```
    
    Do not infer the deployed chunking rule from the VYR-GATE-002 J4 acceptance criterion. The 2–4-word review requirement is a gate criterion, not proof of the active configuration.
    
    ### 6.13 P9 — Recover background-music ducking level
    
    Hard timebox: 2 minutes.
    Purpose: Recover the exact deployed BGM ducking level and its unit/representation.
    Search terms: ducking, duck, bgm, background_music, music_volume, and volume/music variants.
    Pass output shape:
    - Candidate match: exact value and unit/representation, source path, SHA-256.
    - No match: NO_MATCH_IN_DISCOVERED_SET, pending P10 completeness.
    - Timeout: TIMEBOX_EXCEEDED, final status BLOCKED.
    
    Exact command:
    ```
    printf '%s\n' '=== P9 BGM DUCKING ==='
    vyr_probe P9_BGM 'ducking|duck|bgm|background[_ -]?music|music[_ -]?volume|music.{0,24}volume|volume.{0,24}music' 90
    ```
    
    Do not infer whether the configured level is a percentage, ratio, decibel value, multiplier, or absolute volume. Preserve the exact configured form.
    
    ### 6.14 P10 — Trace governing sources and verify source stability
    
    Hard timebox: 4 minutes.
    Purpose: Establish the service's configuration-loading and override chain for each recovered value, then confirm that the source files have not changed since P3.
    Pass output shape:
    - Configuration-loader and source-reference matches with file paths and line numbers.
    - A complete value-to-governing-source map.
    - FINAL_HASH_INVENTORY=MATCH_P3.
    - SERVICE_STATE_AFTER equal to SERVICE_STATE_BEFORE.
    
    Exact command:
    ```
    printf '%s\n' '=== P10 GOVERNING SOURCE TRACE ==='
    
    VYR_GOVERNING_TRACE="$(timeout 150s grep -nEiH -- 'load_dotenv|dotenv_values|os\.getenv|os\.environ|getenv\(|process\.env|EnvironmentFile|WorkingDirectory|config_file|config_path|yaml\.safe_load|toml\.load|json\.load|read_text|open\(|ass_file|style_file|subtitle.{0,24}(config|style)|(?:config|style).{0,24}subtitle|ffmpeg.{0,24}ass' "${VYR_SRC_FILES[@]}")"
    VYR_TRACE_RC=$?
    
    if [[ "$VYR_TRACE_RC" -eq 0 ]]; then
      printf '%s\n' 'GOVERNING_SOURCE_CANDIDATES_BEGIN'
      printf '%s\n' "$VYR_GOVERNING_TRACE"
      printf '%s\n' 'GOVERNING_SOURCE_CANDIDATES_END'
    elif [[ "$VYR_TRACE_RC" -eq 1 ]]; then
      printf '%s\n' 'GOVERNING_SOURCE_TRACE=NO_MATCH — ACTIVE SOURCE CHAIN NOT ESTABLISHED'
      VYR_SOURCE_SET_COMPLETE=0
    elif [[ "$VYR_TRACE_RC" -eq 124 || "$VYR_TRACE_RC" -eq 137 ]]; then
      printf '%s\n' 'P10 TRACE_RESULT=TIMEBOX_EXCEEDED STATUS=BLOCKED'
      VYR_SOURCE_SET_COMPLETE=0
    else
      printf 'P10 TRACE_STATUS=BLOCKED EXIT_CODE=%s\n' "$VYR_TRACE_RC"
      VYR_SOURCE_SET_COMPLETE=0
    fi
    
    printf '%s\n' '=== P10 FINAL HASH CHECK ==='
    
    VYR_HASH_MANIFEST_FINAL="$(printf '%s\0' "${VYR_SRC_FILES[@]}" | timeout 60s xargs -0 -r sha256sum --)"
    VYR_FINAL_HASH_RC=$?
    
    if [[ "$VYR_FINAL_HASH_RC" -eq 0 && "$VYR_HASH_MANIFEST_FINAL" == "$VYR_HASH_MANIFEST" ]]; then
      printf '%s\n' 'FINAL_HASH_INVENTORY=MATCH_P3'
    else
      printf 'FINAL_HASH_INVENTORY=BLOCKED EXIT_CODE=%s\n' "$VYR_FINAL_HASH_RC"
      VYR_SOURCE_SET_COMPLETE=0
    fi
    
    printf '%s\n' '=== P10 SERVICE STATE CHECK ==='
    
    VYR_STATE_AFTER="$(timeout 15s systemctl show "$VYR_SVC" -p ActiveState -p SubState -p MainPID --no-pager | sort)"
    VYR_STATE_RC=$?
    
    printf 'SERVICE_STATE_BEFORE=%s\n' "$VYR_STATE_BEFORE"
    printf 'SERVICE_STATE_AFTER=%s\n' "$VYR_STATE_AFTER"
    
    if [[ "$VYR_STATE_RC" -ne 0 || "$VYR_STATE_AFTER" != "$VYR_STATE_BEFORE" ]]; then
      printf '%s\n' 'SERVICE_STATE_CHECK=BLOCKED — state differs or could not be read'
      VYR_SOURCE_SET_COMPLETE=0
    else
      printf '%s\n' 'SERVICE_STATE_CHECK=UNCHANGED'
    fi
    
    if [[ "$VYR_SOURCE_SET_COMPLETE" == "1" && "$VYR_HASH_OK" == "1" && "$VYR_TRACE_RC" -eq 0 && "$VYR_FINAL_HASH_RC" -eq 0 && "$VYR_STATE_RC" -eq 0 ]]; then
      printf '%s\n' 'SWEEP_SOURCE_INTEGRITY=COMPLETE — final NONE_FOUND decisions may be considered only after manual source-chain review'
    else
      printf '%s\n' 'SWEEP_SOURCE_INTEGRITY=BLOCKED — no parameter may be finalized as NONE_FOUND without resolving the listed blockers'
    fi
    ```
    
    P10 is not allowed to treat a generic config-loading reference as sufficient source proof. The operator must connect the actual active service unit, its environment sources, the application code's config-loading path, and the candidate key/value. If a loader references a file outside the P2/P3 inventory, that file has not been searched or hashed; the affected parameter is BLOCKED.
    
    ### 6.15 Final result semantics
    
    Apply these rules after P10:
    
    FOUND — Use FOUND only when:
    - The exact effective deployed value is present.
    - Its governing source is proven to be used by the running service.
    - The file path is exact and discovered.
    - Its SHA-256 is present.
    - Configuration/environment precedence is understood.
    - The source remained unchanged between P3 and P10.
    Output shape: FOUND | VALUE=<exact deployed value> | SOURCE_PATH=<discovered path> | SHA256=<64-character digest> | GOVERNING_KEY=<key/field>
    
    NONE_FOUND — Use NONE_FOUND only when:
    - Service discovery succeeded.
    - The full discovered application/configuration source set was searched.
    - All discovered EnvironmentFiles and service-unit sources were included.
    - All candidate sources were readable and hashed.
    - P4–P9 completed within their timeboxes.
    - P10 confirms the governing-source chain is complete.
    - No matching key/value exists in the governing sources.
    - No external, dynamic, or unresolved override source remains.
    Output shape: NONE_FOUND | PARAMETER=<parameter> | SEARCH_SCOPE=COMPLETE | GOVERNING_SOURCE_CHAIN=REVIEWED
    
    BLOCKED — Use BLOCKED for any unreadable file, permission error, missing/ambiguous service unit, unresolved application root, missing hash, symlink not reviewed, external source not searched, configuration precedence uncertainty, or failed source-chain trace.
    
    TIMEBOX_EXCEEDED — A timebox expiry is a probe result, not a synonym for NONE_FOUND.
    Output shape: TIMEBOX_EXCEEDED | PROBE=<P-number> | STATUS=BLOCKED | RERUN=PROHIBITED_IN_THIS_SWEEP
    When this occurs, record the table status as BLOCKED, put TIMEBOX_EXCEEDED in the probe-result field, and move to the next probe.
    
    ### 6.16 Sweep time budget
    
    The allocated maximum is 29 minutes, leaving one minute below the hard 30-minute limit.
    
    | Probe | Activity | Hard timebox |
    |---|---|---|
    | P0 | Pre-flight and read-only safety setup | 1 min |
    | P1 | Service-unit and runtime path discovery | 3 min |
    | P2 | App-tree, environment-source, and symlink discovery | 4 min |
    | P3 | SHA-256 inventory of discovered files | 3 min |
    | P4 | Dwell bounds search | 2 min |
    | P5 | CPS search | 2 min |
    | P6 | Highlight tolerance search | 2 min |
    | P7 | ASS style block search | 4 min |
    | P8 | Chunking rule search | 2 min |
    | P9 | BGM ducking search | 2 min |
    | P10 | Governing-source trace and final integrity check | 4 min |
    | TOTAL | One sweep, no reruns | 29 min |
    
    Stop rule: When any probe's hard timebox expires, record TIMEBOX_EXCEEDED, set the final status to BLOCKED, do not rerun that probe, and move to the next probe. If the remaining sweep cannot finish within the total 30-minute ceiling, stop at the ceiling and mark all unexecuted probes BLOCKED — NOT RUN. Do not infer their values or report NONE_FOUND.
    
    ### 6.17 Result-recording table template
    
    Complete one row per parameter. The source path is the exact path emitted by discovery/search, not a path supplied in advance. For a FOUND result, the SHA256 must be the digest of that exact source file.
    
    | Parameter | Value | Source path / governing environment source | SHA256 | Status (FOUND / NONE_FOUND / BLOCKED) | Probe ID | Probe result | Timebox used |
    |---|---|---|---|---|---|---|---|
    | Subtitle dwell bounds — min/max per chunk |  |  |  |  | P4 |  |  |
    | Reading-speed ceiling — characters per second |  |  |  |  | P5 |  |  |
    | Spoken-word highlight tolerance |  |  |  |  | P6 |  |  |
    | ASS style block — Fontname, Fontsize, Spacing, Outline, Alignment, MarginL/R/V |  |  |  |  | P7 |  |  |
    | Chunking rule — words per chunk |  |  |  |  | P8 |  |  |
    | BGM ducking level |  |  |  |  | P9 |  |  |
    
    The governing source for each row must be recorded as the file path and, where applicable, the environment variable/key that supplies the effective value. If precedence cannot be established, use BLOCKED.
    
    ### 6.18 TASK-VYR-GATE-002 feed-in mapping
    
    This recovery sweep feeds the fallback design for TASK-VYR-GATE-002. Apply the mapping exactly as follows:
    
    | Recovery result | GATE-002 action |
    |---|---|
    | Dwell bounds = FOUND | Use the exact recovered deployed minimum/maximum and source provenance. |
    | Dwell bounds = NONE_FOUND | Activate HOUSE_PARAMETER_PROVISIONAL: minimum 0.80 seconds, maximum 2.50 seconds. |
    | CPS ceiling = FOUND | Use the exact recovered deployed CPS ceiling and source provenance. |
    | CPS ceiling = NONE_FOUND | Activate HOUSE_PARAMETER_PROVISIONAL: 17 characters per second. |
    | Highlight tolerance = FOUND | Use the exact recovered deployed tolerance and source provenance. |
    | Highlight tolerance = NONE_FOUND | Activate HOUSE_PARAMETER_PROVISIONAL: ±80 milliseconds from the spoken-word onset. |
    | ASS style block = FOUND | Supply the actual active style block and its source/hash to GATE-002. |
    | ASS style block = NONE_FOUND | Remains BLOCKED_SOURCE in GATE-002. No provisional style or font values. |
    | Chunking rule = FOUND | Supply the exact deployed rule and source/hash to GATE-002 for comparison with J4. |
    | Chunking rule = NONE_FOUND | Remains BLOCKED_SOURCE. No inferred or provisional chunking config. |
    | BGM ducking level = FOUND | Supply the exact deployed level and source/hash to the relevant VyralX audio/config record. |
    | BGM ducking level = NONE_FOUND | Remains BLOCKED_SOURCE. No provisional BGM or ducking value. |
    | Any parameter = BLOCKED or TIMEBOX_EXCEEDED | Keep that parameter BLOCKED_SOURCE; do not activate a fallback. |
    
    Parameter-specific supersession rule: If a dwell, CPS, or highlight value is later recovered from deployed VyralX-Server configuration, the recovered value replaces the provisional value for that parameter only. The other parameters remain in their existing recovered or HOUSE_PARAMETER_PROVISIONAL state until independently recovered.
    
    Critical distinction: The GATE-002 fallback applies only when the corresponding recovery result is exactly NONE_FOUND. BLOCKED, ERROR, and TIMEBOX_EXCEEDED do not authorize provisional fallback activation.
    
    Evidence destination: The bridge's normal command-result transcript, the six-row recovery table, P3/P10 source hash inventories, discovered service/source map, and a separate task evidence record. Do not save the transcript to a file on VyralX-Server. Retain it through the approved bridge/operator evidence channel outside the target host.
    
    Safety constraints:
    - Run only the allowlisted read commands.
    - Do not write any file or environment value.
    - Do not restart, reload, stop, or start the service.
    - Do not change permissions, ownership, or process state.
    - Do not read or print unrelated secrets.
    - Do not follow an unresolved symlink.
    - Do not treat search hits in examples, tests, archives, or inactive files as deployed values.
    - Do not call a no-match result NONE_FOUND until P10 source-chain completeness is established.
    - Do not run the actual subtitle-rendering or publication pipeline as part of this recovery sweep.
    
    Cleanup procedure: No host cleanup is required because the sweep creates no files and changes no state. End the bridge shell session after recording the transcript externally. Preserve the source hashes, probe results, errors, timeouts, and incomplete-source notices. Do not delete temporary or production files.
    
    ### 6.19 Evidence contract
    
    This is an ops_only task under TASK-STANDARD-v1.1. The ops-only diff/CI-link exemption applies; the task must not fabricate a merged code change or CI run.
    
    | Evidence piece | Requirement at completion |
    |---|---|
    | merged_commit_sha | N/A — ops_only exemption; this sweep makes no code change. Record this explicit exemption in the completion evidence rather than inventing a commit. |
    | ci_run_url | N/A — ops_only exemption; no CI/code change is part of this read-only host sweep. Do not invent a CI URL. |
    | deploy_proof | Exact evidence identifying the actual VyralX-Server service unit and the deployed source/configuration paths discovered by P1/P2, with references and timestamps. |
    | live_behavioral_probe | Complete P0–P10 bridge transcript, source hash inventory, parameter result table, and P10 source-chain/integrity results. |
    | independent_verdict | A reviewer who did not operate the sweep independently checks the commands, transcript, source paths, hashes, result classifications, and GATE-002 mapping. |
    
    The three applicable operational evidence pieces must each have a reference, timestamp, and result. The two N/A entries must carry the standard ops-only exemption rationale. No production verification of subtitle rendering or publishing is claimed by this source-recovery task.
    
    ## 7. Dependencies
    
    ### 7.1 Execution prerequisites
    
    | Dependency | Required state |
    |---|---|
    | VyralX-Server access | Approved bridge shell access to the actual target host. |
    | Service identity | The deployed VyralX systemd service unit is uniquely discoverable. |
    | Runtime process | The service has a readable running MainPID and resolvable runtime working directory. |
    | Read-only tools | P0 confirms all required allowlisted commands are available. |
    | Source readability | Discovered unit, drop-in, environment, and application source files can be read and hashed. |
    
    Any unmet prerequisite produces BLOCKED. It must not be worked around through a write, privilege change, service restart, package install, or guessed path.
    
    ### 7.2 Downstream dependency
    
    TASK-VYR-GATE-002 — Subtitle Quality Gate
    
    This recovery task supplies the deployed-value evidence and source provenance required by GATE-002.
    - GATE-002 consumes exact recovered dwell, CPS, highlight, ASS, and chunking results where available.
    - Only NONE_FOUND for dwell, CPS, or highlight activates the corresponding HOUSE_PARAMETER_PROVISIONAL fallback.
    - ASS style, chunking, and BGM NONE_FOUND remain BLOCKED_SOURCE.
    - A blocked or timed-out probe does not activate a fallback.
    
    ### 7.3 Publishing family boundary
    
    The existing publishing-assurance architecture remains unchanged: VYR-GATE-001 and VYR-GATE-002 run in parallel → VYR-GATE-003 → TASK-VYR-114 and NEXT4 VyralX consumers.
    
    This recovery task does not depend on VYR-GATE-001. It does not implement or authorize any part of VYR-GATE-003.
    
    ## 8. BLOCKED_SOURCE register
    
    The probe set must report unresolved source facts explicitly. These entries are not permission to guess.
    
    VYR-CFG-BS-001 — Service-unit identity
    Unknown: Exact VyralX systemd service-unit name. Recovery: P1 service-unit discovery. Required evidence: Exactly one discovered unit whose runtime properties identify the VyralX application. Effect if unresolved: The complete sweep is BLOCKED; no parameter may be recorded NONE_FOUND.
    
    VYR-CFG-BS-002 — Application root
    Unknown: Actual application root/runtime working directory. Recovery: P1 WorkingDirectory, runtime process CWD, and discovered ExecStart references. Required evidence: Runtime-resolved directory and consistency with the service unit. Effect if unresolved: Application-tree search is incomplete. All no-match results remain BLOCKED.
    
    VYR-CFG-BS-003 — Environment-file source paths
    Unknown: Actual EnvironmentFile sources and their path/override relationships. Recovery: P1 systemd properties; P2 adds the discovered environment files to the source inventory. Required evidence: Exact discovered paths, file hashes, and source-key matches. Effect if unresolved: Values supplied by an unsearched environment source remain BLOCKED.
    
    VYR-CFG-BS-004 — External or dynamically loaded configuration
    Unknown: Any file, mounted config, external settings source, or runtime override referenced by the app but outside the P2 candidate inventory. Recovery: P10 configuration-loader trace. Required evidence: Exact source path and successful hash/search result, or a documented reason that the source cannot be inspected. Effect if unresolved: Affected parameters remain BLOCKED; they cannot be NONE_FOUND.
    
    VYR-CFG-BS-005 — Actual ASS style selection
    Unknown: Which ASS style block is actually selected by the deployed renderer, including whether it is read from a static ASS file or generated from runtime configuration. Recovery: P7 ASS candidate extraction and P10 source-selection trace. Required evidence: Active style-selection source, ASS Format: line, corresponding Style: row, source path, and SHA-256. Effect if unresolved: ASS style remains BLOCKED_SOURCE, even if candidate ASS style rows are found.
    
    VYR-CFG-BS-006 — Governing-source precedence
    Unknown: Effective priority between service-unit settings, drop-ins, environment files, application configuration, and source-code defaults. Recovery: P10 loading and override trace. Required evidence: Actual deployed loading order and exact winning source for each recovered parameter. Effect if unresolved: Conflicting or ambiguous candidate values remain BLOCKED; do not choose the most plausible value.
    
    VYR-CFG-BS-007 — Configuration paths outside the discovered tree
    Unknown: Any source path referenced by configuration or code but outside $VYRALX_APP, the discovered unit/drop-ins, or the discovered EnvironmentFiles. Recovery: P10 path-reference trace. Required evidence: Exact source path, readability, SHA-256, and search result. Effect if unresolved: The affected parameter cannot be declared NONE_FOUND.
    
    VYR-CFG-BS-008 — Source hash coverage
    Unknown: Any discovered source file that could not be hashed, or any file whose hash changes between P3 and P10. Recovery: P3 initial hash and P10 final hash comparison. Required evidence: Matching SHA-256 for every source file read. Effect if unresolved: Affected value results remain BLOCKED.
    
    VYR-CFG-BS-009 — Read-only command availability
    Unknown: Any missing required command or insufficient read permission. Recovery: P0 and subsequent command results. Required evidence: Command availability and successful read-only operation. Effect if unresolved: Do not install a package, elevate permissions, or alter the host. Mark the affected sweep BLOCKED.
    
    VYR-CFG-BS-010 — Runtime environment sources not represented by a file
    Unknown: Any effective runtime environment value whose governing source is not an identifiable service unit, drop-in, or readable EnvironmentFile. Recovery: P1 service metadata and P10 source-chain review. Required evidence: File-backed provenance and hash for the source governing the value. Effect if unresolved: The value cannot be called FOUND under this task's required file-path/hash contract.
    
    Register rule: No path, unit name, config value, key name, environment variable, or hash in this register may be replaced with a guess. The commands discover paths; they do not assume them.
    
    ## 9. Sizing breakdown — 2.0h
    
    Confirmed estimate: 2.0h — size band S.
    
    | Work package | Estimate | Included outcome |
    |---|---|---|
    | Read-only sweep preparation and P0–P2 discovery | 0.50h | Pre-flight, unique service discovery, runtime/app root, environment sources, and candidate file list. |
    | P3–P9 hash and parameter probes | 0.75h | Hash inventory and all six configuration searches with exact candidate output. |
    | P10 source mapping and final integrity | 0.50h | Governing-source attribution, final hash comparison, and service-state comparison. |
    | Result table and independent evidence handoff | 0.25h | Six result rows, status classification, GATE-002 mapping, and transcript handoff. |
    | Total | 2.00h | Confirmed S-sized read-only task |
    
    Execution time budget: The host-side sweep has its own hard maximum of 29 minutes, as detailed in section 6.16. The 2.0h worker estimate includes preparing, running, interpreting, and recording the sweep; it is not permission to extend the host-side timebox.
    
    Sizing exclusions:
    - No configuration changes.
    - No application code changes.
    - No package installation.
    - No service reload/restart.
    - No font recovery beyond this requested source discovery.
    - No subtitle rendering or publishing.
    - No repair of missing, unreadable, or conflicting config sources.
    - No second sweep or probe rerun.
    
    ## 10. Completion decision
    
    Filing decision: NOT COMPLETE — READ-ONLY PROBE DESIGN READY; LIVE SWEEP AND EVIDENCE OUTSTANDING.
    
    This document defines the operator command set. It does not claim that any command has been executed or that any deployed VyralX value has been recovered.
    
    Completion conditions — TASK-VYR-CFG-001 may be marked complete only when:
    1. P0 confirms the actual VyralX-Server host and the read-only environment.
    2. P1 identifies exactly one governing service unit and discovers the actual runtime paths.
    3. P2 discovers the application source tree and every applicable EnvironmentFile, without relying on guessed paths.
    4. P3 successfully hashes every source file that will be read.
    5. P4–P9 each complete within their timeboxes, or record the exact TIMEBOX_EXCEEDED/BLOCKED result.
    6. P10 traces the governing source and configuration precedence for each recovered value.
    7. Each of the six parameter rows has a final FOUND, NONE_FOUND, or BLOCKED status.
    8. Every FOUND result includes the exact value, source file path, governing key/field, and SHA-256.
    9. Every NONE_FOUND result is supported by complete source discovery, complete search coverage, and successful P10 source-chain review.
    10. Every failure, unreadable source, ambiguous path, unresolved override, or timeout remains BLOCKED.
    11. The pre/post service-state comparison and P3/P10 hash comparison are captured.
    12. The complete bridge transcript and result table are retained outside the target host.
    13. A non-author reviewer checks the command sequence, read-only compliance, hashes, result classification, and GATE-002 feed-in mapping.
    
    Lifecycle separation — Track the following independently: implemented, tested, merged, deployed, production_verified. This is an ops_only read-only recovery task, not a code deployment. Do not invent a merged commit or CI run to fill an evidence field covered by the ops-only exemption. The production live proof demonstrates only that the deployed configuration sources were inspected through the specified read-only sweep. It does not prove subtitle-render quality, publishing readiness, or end-to-end production verification.
    
    Non-negotiable enforcement:
    - One sweep only: P0 through P10 in order.
    - No re-runs inside the 30-minute window.
    - No host writes, redirection to files, tee, edits, package installs, permission changes, or service lifecycle operations.
    - No guessed config path or unit name.
    - Every file read is hashed.
    - Exact values must be tied to the active governing source, not merely a candidate match.
    - NONE_FOUND requires complete source coverage.
    - BLOCKED, ERROR, and TIMEBOX_EXCEEDED must never become NONE_FOUND.
    - Only dwell, CPS, and highlight NONE_FOUND activate the exact HOUSE_PARAMETER_PROVISIONAL fallbacks in TASK-VYR-GATE-002.
    - ASS style, chunking, and BGM ducking NONE_FOUND remain BLOCKED_SOURCE.
    - No provisional value is written to VyralX-Server by this task.
    - This task cannot publish a video or bypass VYR-GATE-003.
    
    Final decision at filing: NOT COMPLETE — the read-only sweep is specified; live recovery, exact source/hash results, the result table, and independent review remain outstanding.
    
    Note: the document in ChatGPT repeats itself once at the end (a canvas duplication artifact in the page view); the text above is the single complete copy. The conversation tab is retained for review.
