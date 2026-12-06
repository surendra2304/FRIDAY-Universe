# GATE — BATCH 1c PART 2 DESIGNS (Gemini quality gate, both halves)

- **Gate reviewers:** Gemini lane 1 (tasks 1–10, browser-task:0d273ff5, ran 2026-12-03 21:51–21:57 IST, 5m) + Gemini lane 2 (tasks 11–19, browser-task:e48628d1, ran 2026-12-03 21:52–21:57 IST, 5m)
- **Delivered:** 2026-12-03 ~21:57 IST
- **Sources:** BATCH1C_PART2_DESIGNS.md + TASK-STANDARD-v1.md (v1.1 amendments)
- **Status:** GATE_DELIVERED (applied 2026-12-03; see UNIVERSAL_TASKS.yaml `batch1c_part2_designs`)
- **Headline:** 0 of 19 READY_FOR_POOL (19 REVISE) — no task released; revisions + re-gate owed.

## PROVENANCE

- **Half 1 (tasks 1–10):** filed verbatim from the browser-task completion report; verified against the subagent-output store file `40608e04-e2f3-41d5-b8f4-74a135dfbbdc-result-0d8faf37c331.txt` (10× "READY_FOR_POOL: NO", 10× "PRIMARY VERDICT: REVISE", distinctive lines — MEM-03A split, /sentinel/health removal, headline — all match byte-for-byte; NO mismatch found).
- **Half 2 (tasks 11–19):** filed verbatim from the browser-task completion report as delivered to the coordinator. No subagent-output store file for the e48628d1 gate reply was located (searched by task ID and by distinctive strings; only the design files mention TASK-B1C17-SEN-03) — the delivered report text is the source of truth for half 2.

## HEADLINE FINDINGS (both halves)

- Universal defect: v1.1 schema non-conformance on every task — task_class is ChatGPT's own label (not the enum), scoreboard_tier is bare P0/P1 (not P0_SCOREBOARD/P1_UNIVERSE/P2_HYGIENE), target_host is service-qualified prose (not the strict host enum), estimated_worker_hours missing throughout.
- Substantive blockers: TASK-B1C17-MEM-03 is XL and MUST SPLIT under §4 (03A = R1, 5h; 03B = R2, 4h, depends on 03A); TASK-B1C17-INT-01 and TASK-B1C17-FUT-01 are XL with 9 ACs each and must split (split design NOT named by the gate — do not invent; split design owed before release); TASK-B1C17-VYR-01 has 8 ACs (trim or split); TASK-B1C17-SEN-01, SEN-02, SEN-03, COR-01, COR-02 and the VYR-01 Cortex leg point at the WRONG HOST (Oracle Server 2 instead of Oracle Server 1, violating the Set 2 host ruling: S1 live, S2 = Caddy ingress only).
- No board record was changed by either gate job.

---

## HALF 1 — VERBATIM (Gemini lane 1, tasks 1–10)

Headline: 0 of 10 READY_FOR_POOL (10 REVISE) — every task in tasks 1–10 fails v1.1 schema conformance (task_class non-enum, scoreboard_tier bare P0/P1, target_host non-enum, missing estimated_worker_hours), plus 3 substantive blockers: TASK-B1C17-MEM-03 is XL and must split under §4, and TASK-B1C17-SEN-01 & TASK-B1C17-SEN-02 point at the wrong host (Oracle Server 2 instead of Oracle Server 1, violating the Set 2 host ruling where Oracle Server 1 runs Sentinel :8008 and Oracle Server 2 is Caddy public ingress only). No board record was changed.

12-point checklist key (P=PASS, F=FAIL, U=UNKNOWN): 1:Identity/Lineage 2:Lane/Ownership/Host 3:Outcome 4:Claim 5:ACs 6:Live-Proof Route 7:Dependencies 8:Sizing 9:Technical Safety/Cleanup 10:Lifecycle/5-Key Evidence 11:Duplicate/Dead 12:Product Value.

Task 01 — TASK-B1C17-MEM-01 (Recreates TASK-REL-031)
PRIMARY VERDICT: REVISE
CHECKLIST (12): 1:P | 2:F | 3:P | 4:P | 5:P | 6:P | 7:P | 8:F | 9:F | 10:P | 11:P | 12:P
REQUIRED MODIFICATIONS:
- task_class: Current "cross_host_data_integrity" is not in the v1.1 enum → Change to live_service → Conforms to v1.1 Amendment 1.
- target_host: Current "FRIDAY-Server:10000 → Oracle Server 1:8002" violates the strict host enum → Change to target_host: FRIDAY-Server, affected_hosts: [FRIDAY-Server, Oracle Server 1], target_service: FRIDAY :10000 -> Memora :8002 → Conforms to v1.1 Amendment 2.
- scoreboard_tier: Current "P0" is not in the v1.1 enum → Change to P0_SCOREBOARD (defensible as FRIDAY /api/chat user-facing durability) → Conforms to v1.1 Amendment 5.
- estimated_worker_hours / size_band: Current L with no hour value → Set estimated_worker_hours: 5, size_band: M → Single write/restart/recall/forget cycle fits M (3–6h) under §4.
- rollback_plan / safety_constraints: AC-03 restarts live Memora.service on Oracle Server 1 with no quiet-window or rollback guard → Add explicit quiet-window clearance from Muse before restart and synthetic-row cleanup check on abort → Satisfies Hard Gate #8 (safety/rollback).
READY_FOR_POOL: NO

Task 02 — TASK-B1C17-MEM-02 (Recreates TASK-REL-014)
PRIMARY VERDICT: REVISE
CHECKLIST (12): 1:P | 2:F | 3:P | 4:P | 5:P | 6:F | 7:P | 8:F | 9:P | 10:P | 11:P | 12:P
REQUIRED MODIFICATIONS:
- task_class: Current "memory_deletion_integrity" is non-enum → Change to live_service → Conforms to v1.1 Amendment 1.
- target_host: Current "FRIDAY-Server:10000 and Oracle Server 1:8002" violates the strict enum → Change to target_host: FRIDAY-Server, affected_hosts: [FRIDAY-Server, Oracle Server 1], target_service: FRIDAY :10000 -> Memora :8002 → Conforms to v1.1 Amendment 2.
- scoreboard_tier: Current "P0" is non-enum → Change to P0_SCOREBOARD → Conforms to v1.1 Amendment 5.
- estimated_worker_hours / size_band: Current M with no hour value → Set estimated_worker_hours: 4, size_band: M → Conforms to §4.
- live_proof_route: Does not mirror MEM-01's direct-internal POST /api/chat requirement (public GET returned 404) → Explicitly require direct internal POST /api/chat on FRIDAY-Server:10000 → Prevents public-ingress 404 confusion.
READY_FOR_POOL: NO

Task 03 — TASK-B1C17-MEM-03 (Recreates TASK-MEM-005-R1 + TASK-MEM-005-R2)
PRIMARY VERDICT: REVISE (MUST SPLIT)
CHECKLIST (12): 1:P | 2:F | 3:P | 4:P | 5:P | 6:F | 7:P | 8:F | 9:P | 10:P | 11:P | 12:P
REQUIRED MODIFICATIONS:
- size_band / estimated_worker_hours (HARD SPLIT): Current XL with no hour value violates §4 (XL > 8h must split) → Split into TASK-B1C17-MEM-03A (TASK-MEM-005-R1: AC-01..04 + FRIDAY recall, M, estimated_worker_hours: 5) and TASK-B1C17-MEM-03B (TASK-MEM-005-R2: AC-05..06 Futuris/Stratex fallback key precedence + polling + cursor advance, M, estimated_worker_hours: 4, depends on MEM-03A) → Enforces §4 single-worker sizing.
- task_class: Current "security_identity_and_delegation" is non-enum → Change both split tasks to live_service → Conforms to v1.1 Amendment 1.
- target_host: Current multi-host prose violates strict enum → Set MEM-03A target_host: Oracle Server 1 (affected_hosts: [Oracle Server 1, Oracle Server 2, FRIDAY-Server, Stratex-Server, VyralX-Server, IntelX-Server]); set MEM-03B target_host: Oracle Server 1 (affected_hosts: [Oracle Server 1, IntelX-Server, Stratex-Server]) → Conforms to v1.1 Amendment 2.
- scoreboard_tier: Current "P0" is non-enum and contradicts §10 (Memora = P1) → Change both split tasks to P1_UNIVERSE → Conforms to §10 and v1.1 Amendment 5.
- live_proof_route: Mentions incoming polling from Oracle Server 2 without clarifying host authority → State explicitly that Oracle Server 2 is Caddy/ingress only and AC-05/AC-06 must verify live Futuris on IntelX-Server:8004 and live Stratex on Stratex-Server:8003 → Enforces Set 2 host rule.
READY_FOR_POOL: NO

Task 04 — TASK-B1C17-MEM-04 (Recreates TASK-MEM-010)
PRIMARY VERDICT: REVISE
CHECKLIST (12): 1:P | 2:F | 3:P | 4:P | 5:P | 6:P | 7:P | 8:F | 9:P | 10:P | 11:P | 12:P
REQUIRED MODIFICATIONS:
- task_class: Current "operational_safety_tooling" is non-enum → Change to live_service (keeps CI run URL mandatory per the 5-piece contract) → Conforms to v1.1 Amendment 1.
- target_host: Current "Oracle Server 1, Memora CLI and Oracle ADB" is non-enum → Change to target_host: Oracle Server 1, target_service: Memora CLI (resign_provenance.py) → Conforms to v1.1 Amendment 2.
- scoreboard_tier: Current "P1" is non-enum → Change to P1_UNIVERSE (or P2_HYGIENE) → Conforms to v1.1 Amendment 5.
- estimated_worker_hours / size_band: Current M with no hour value → Set estimated_worker_hours: 3, size_band: S (or 3.5h / M) → Conforms to §4.
READY_FOR_POOL: NO

Task 05 — TASK-B1C17-MEM-05 (Recreates TASK-MEM-012)
PRIMARY VERDICT: REVISE
CHECKLIST (12): 1:P | 2:F | 3:P | 4:P | 5:P | 6:P | 7:P | 8:F | 9:P | 10:P | 11:P | 12:P
REQUIRED MODIFICATIONS:
- task_class: Current "resource_reliability_and_latency" is non-enum → Change to live_service → Conforms to v1.1 Amendment 1.
- target_host: Current "Oracle Server 1:8002" is service-qualified → Change to target_host: Oracle Server 1, target_service: Memora :8002 → Conforms to v1.1 Amendment 2.
- scoreboard_tier: Current "P0" is non-enum and contradicts §10 (Memora = P1) → Change to P1_UNIVERSE → Conforms to §10 and v1.1 Amendment 5.
- estimated_worker_hours / size_band: Current L with no hour value → Set estimated_worker_hours: 5, size_band: M → Two 5-min passes + bounded reads fit M (3–6h) under §4.
READY_FOR_POOL: NO

Task 06 — TASK-B1C17-INF-01 (Recreates TASK-REL-026)
PRIMARY VERDICT: REVISE
CHECKLIST (12): 1:P | 2:F | 3:P | 4:P | 5:P | 6:P | 7:P | 8:F | 9:F | 10:P | 11:P | 12:P
REQUIRED MODIFICATIONS:
- task_class: Current "cross_agent_integration_reliability" is non-enum → Change to live_service → Conforms to v1.1 Amendment 1.
- target_host: Current "FRIDAY-Server:8001 and Oracle Server 1:8006 (Forge)" is non-enum → Change to target_host: FRIDAY-Server, affected_hosts: [FRIDAY-Server, Oracle Server 1], target_service: Inference :8001 <-> Forge :8006 → Conforms to v1.1 Amendment 2.
- scoreboard_tier: Current "P0" is non-enum and contradicts §10 (Inference = P1) → Change to P1_UNIVERSE → Conforms to §10 and v1.1 Amendment 5.
- estimated_worker_hours / size_band: Current L with no hour value → Set estimated_worker_hours: 6, size_band: M (or L 6h) → Conforms to §4.
- cleanup_procedure: Missing cleanup for isolated pytest scratch directory and any synthetic Forge task parked BLOCKED in AC-05 → Add explicit teardown of scratch files and synthetic Forge test task → Satisfies Hard Gate #8.
READY_FOR_POOL: NO

Task 07 — TASK-B1C17-INF-02 (Recreates TASK-REL-043 + TASK-INF-012; supersedes TASK-REL-032)
PRIMARY VERDICT: REVISE
CHECKLIST (12): 1:P | 2:F | 3:P | 4:P | 5:P | 6:F | 7:P | 8:F | 9:P | 10:P | 11:P | 12:P
REQUIRED MODIFICATIONS:
- task_class: Current "model_routing_and_catalogue_integrity" is non-enum → Change to live_service → Conforms to v1.1 Amendment 1.
- target_host: Current "FRIDAY-Server:8001" is service-qualified → Change to target_host: FRIDAY-Server, target_service: Inference :8001 → Conforms to v1.1 Amendment 2.
- scoreboard_tier: Current "P0" is non-enum and contradicts §10 (Inference = P1) → Change to P1_UNIVERSE → Conforms to §10 and v1.1 Amendment 5.
- estimated_worker_hours / size_band: Current L with no hour value → Set estimated_worker_hours: 6, size_band: M (or L 6h) → Conforms to §4.
- live_proof_route: Uses public Caddy prefix /inference/v1/models and /inference/v1/chat/completions while AC-01/AC-02 name /v1/models and /v1/chat/completions on FRIDAY-Server:8001 → Standardize on direct http://127.0.0.1:8001/v1/models and /v1/chat/completions on FRIDAY-Server (optional Caddy ingress check secondary) → Removes path mismatch.
READY_FOR_POOL: NO

Task 08 — TASK-B1C17-INF-03 (Recreates TASK-INF-007)
PRIMARY VERDICT: REVISE
CHECKLIST (12): 1:P | 2:F | 3:P | 4:P | 5:P | 6:P | 7:P | 8:F | 9:F | 10:P | 11:P | 12:P
REQUIRED MODIFICATIONS:
- task_class: Current "quota_accounting_and_enforcement" is non-enum → Change to live_service → Conforms to v1.1 Amendment 1.
- target_host: Current "FRIDAY-Server:8001" is service-qualified → Change to target_host: FRIDAY-Server, target_service: Inference :8001 → Conforms to v1.1 Amendment 2.
- scoreboard_tier: Current "P1" is non-enum → Change to P1_UNIVERSE → Conforms to v1.1 Amendment 5.
- estimated_worker_hours / size_band: Current L with no hour value is over-sized for 1 quota endpoint + restart + 2 threshold controls → Set estimated_worker_hours: 4, size_band: M → Conforms to §4.
- safety_constraints / cleanup_procedure: AC-03 restarts live Inference.service and AC-04/AC-05 mutate a test quota bucket without cleanup/clearance → Add Muse quiet-window clearance for restart and explicit removal/reset of the dedicated test quota bucket after AC-05 → Satisfies Hard Gate #8.
READY_FOR_POOL: NO

Task 09 — TASK-B1C17-SEN-01 (Recreates TASK-SEN-001)
PRIMARY VERDICT: REVISE
CHECKLIST (12): 1:P | 2:F | 3:P | 4:P | 5:P | 6:F | 7:P | 8:F | 9:P | 10:P | 11:P | 12:P
REQUIRED MODIFICATIONS:
- target_host (WRONG HOST — Hard Gate #7): Current "Sentinel runtime on Oracle Server 2:8008, public ingress /sentinel" conflicts with the governing Set 2 host ruling (Oracle Server 1 is the live Sentinel :8008 host; Oracle Server 2 is Caddy public ingress only with legacy Sentinel unit masked) → Change to target_host: Oracle Server 1, target_service: Sentinel :8008 (noting Oracle Server 2 Caddy /sentinel/* as ingress only) → Fixes wrong-host defect.
- task_class: Current "security_honesty_and_readiness" is non-enum → Change to live_service → Conforms to v1.1 Amendment 1.
- scoreboard_tier: Current "P1" is non-enum → Change to P1_UNIVERSE → Conforms to v1.1 Amendment 5.
- estimated_worker_hours / size_band: Current L with no hour value is over-sized for an HTTP honesty sweep → Set estimated_worker_hours: 5, size_band: M → Conforms to §4.
- live_proof_route: Lists /sentinel/health as a proof step → Remove /sentinel/health from proof assertions (keep /ready Oracle WAL/engine check + behavioral endpoints on Oracle Server 1:8008) → Satisfies Hard Gate #2 (no /health-as-proof).
READY_FOR_POOL: NO

Task 10 — TASK-B1C17-SEN-02 (Recreates TASK-SEN-006)
PRIMARY VERDICT: REVISE
CHECKLIST (12): 1:P | 2:F | 3:P | 4:P | 5:F | 6:F | 7:P | 8:F | 9:P | 10:P | 11:P | 12:P
REQUIRED MODIFICATIONS:
- target_host & AC-03 (WRONG HOST — Hard Gate #7): Current target_host names Oracle Server 2 and AC-03 inspects "Oracle Server 2 logs" — Sentinel runs on Oracle Server 1:8008, so Oracle Server 2 has zero Sentinel service logs → Change target_host: Oracle Server 1, target_service: Sentinel :8008, and rewrite AC-03 to inspect Oracle Server 1 Sentinel journal logs → Fixes wrong-host defect.
- task_class: Current "high_risk_approval_notification" is non-enum → Change to live_service → Conforms to v1.1 Amendment 1.
- scoreboard_tier: Current "P0" is non-enum and contradicts §10 (Sentinel = P1) → Change to P1_UNIVERSE → Conforms to §10 and v1.1 Amendment 5.
- estimated_worker_hours / size_band: Current M with no hour value → Set estimated_worker_hours: 4, size_band: M → Conforms to §4.
- AC-02: Requires a Telegram message receipt unconditionally, whereas Sentinel's current dispatcher logs per-channel booleans/HTTP 200 unless patched → Clarify that AC-02 requires Telegram API HTTP 200 + ok: true (capturing message_id if exposed, or landing the minimal receipt-logging patch if absent) → Keeps AC measurable without an undocumented ambiguity.
READY_FOR_POOL: NO

— Gemini 1
END OF GEMINI'S GATE REPLY (half 1).

---

## HALF 2 — VERBATIM (Gemini lane 2, tasks 11–19)

Task 11 — TASK-B1C17-SEN-03

PRIMARY VERDICT: REVISE

CHECKLIST (12 items):

Identity/lineage: PASS

Lane/ownership: PASS

Outcome: PASS

Claim quality: PASS

Acceptance criteria: PASS

Live-proof route: PASS

Dependencies: PASS

Sizing: PASS

Technical safety: PASS

Lifecycle/evidence: FAIL

Duplicate/dead inspection: PASS

Product value: PASS

REQUIRED MODIFICATIONS:

task_class: currently scheduler_and_notification_reliability -> change to live_service -> reason: v1.1 requires canonical task_class enum (live_service | ci_only | ops_only | video_asset | earning_ops).

target_host: currently Sentinel on Oracle Server 2:8008 -> change to Sentinel on Oracle Server 1:8008 (with Server 2 noted only as Caddy ingress if applicable) -> reason: violates the Set 2 Host Rule (S1 live, S2 = Caddy ingress; Sentinel runs on Oracle Server 1:8008).

scoreboard_tier: currently P1 -> change to P1_UNIVERSE -> reason: v1.1 requires P0_SCOREBOARD | P1_UNIVERSE | P2_HYGIENE.

Five evidence pieces: currently shorthand labels (Merged SHA, Passing CI URL..., Sentinel deployment proof, Timestamped scheduler and Telegram traces..., Independent reviewer validates...) -> change to explicit five-piece contract (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict) -> reason: hard gate requires explicit five-piece contract.

READY_FOR_POOL: NO

Task 12 — TASK-B1C17-INT-01

PRIMARY VERDICT: REVISE

CHECKLIST (12 items):

Identity/lineage: PASS

Lane/ownership: PASS

Outcome: PASS

Claim quality: PASS

Acceptance criteria: FAIL

Live-proof route: PASS

Dependencies: PASS

Sizing: FAIL

Technical safety: PASS

Lifecycle/evidence: FAIL

Duplicate/dead inspection: PASS

Product value: PASS

REQUIRED MODIFICATIONS:

Sizing / decomposition: currently P0 XL with 9 ACs and no hour estimate -> split into smaller scoped child tasks (<= 8h each, within L 6–8h or M 3–6h) and trim ACs per child to the 3–7 AC limit -> reason: §4 prohibits XL (>8h) tasks without splitting, exceeds the 3–7 AC ceiling (9 ACs), and lacks hour estimates.

task_class: currently cross_service_research_data_integrity -> change to live_service -> reason: non-conforming task_class label outside v1.1 enum.

scoreboard_tier: currently P0 -> change to P0_SCOREBOARD -> reason: non-conforming tier label outside v1.1 enum.

Five evidence pieces: currently descriptive prose lines -> normalize to explicit five keys (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict) -> reason: missing explicit five-piece contract.

READY_FOR_POOL: NO

Task 13 — TASK-B1C17-INT-02

PRIMARY VERDICT: REVISE

CHECKLIST (12 items):

Identity/lineage: PASS

Lane/ownership: PASS

Outcome: PASS

Claim quality: PASS

Acceptance criteria: PASS

Live-proof route: PASS

Dependencies: PASS

Sizing: PASS

Technical safety: PASS

Lifecycle/evidence: FAIL

Duplicate/dead inspection: PASS

Product value: PASS

REQUIRED MODIFICATIONS:

task_class: currently security_data_provenance_and_computation -> change to live_service -> reason: outside v1.1 task_class enum.

target_host: currently IntelX-Server:8005, public ingress /intelx -> change to IntelX-Server:8005 (with public ingress path noted as routing surface) -> reason: align with strict host naming (IntelX-Server:8005).

scoreboard_tier: currently P1 -> change to P1_UNIVERSE -> reason: outside v1.1 scoreboard_tier enum.

Five evidence pieces: currently short summary phrases -> normalize to explicit five keys (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict) -> reason: explicit five-piece contract required.

READY_FOR_POOL: NO

Task 14 — TASK-B1C17-INT-03

PRIMARY VERDICT: REVISE

CHECKLIST (12 items):

Identity/lineage: PASS

Lane/ownership: PASS

Outcome: PASS

Claim quality: PASS

Acceptance criteria: PASS

Live-proof route: PASS

Dependencies: PASS

Sizing: PASS

Technical safety: PASS

Lifecycle/evidence: FAIL

Duplicate/dead inspection: PASS

Product value: PASS

REQUIRED MODIFICATIONS:

task_class: currently scheduled_ingestion_and_deduplication -> change to live_service -> reason: outside v1.1 task_class enum.

scoreboard_tier: currently P1 -> change to P1_UNIVERSE -> reason: outside v1.1 scoreboard_tier enum.

Five evidence pieces: currently prose fragments -> normalize to explicit five keys (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict) -> reason: explicit five-piece contract required.

READY_FOR_POOL: NO

Task 15 — TASK-B1C17-FUT-01

PRIMARY VERDICT: REVISE

CHECKLIST (12 items):

Identity/lineage: PASS

Lane/ownership: PASS

Outcome: PASS

Claim quality: PASS

Acceptance criteria: FAIL

Live-proof route: PASS

Dependencies: PASS

Sizing: FAIL

Technical safety: PASS

Lifecycle/evidence: FAIL

Duplicate/dead inspection: PASS

Product value: PASS

REQUIRED MODIFICATIONS:

Sizing / decomposition: currently P0 XL with 9 ACs and no hour estimate -> split into smaller child tasks (<= 8h each, within L 6–8h or M 3–6h) and keep each child within 3–7 ACs -> reason: XL (>8h) must split under §4, AC count (9) exceeds the 3–7 limit, and hour estimates are missing.

task_class: currently forecast_honesty_and_storage_reliability -> change to live_service -> reason: outside v1.1 task_class enum.

target_host: currently IntelX-Server:8004 and FRIDAY-Server -> change to IntelX-Server:8004 (with FRIDAY-Server noted as cross-host consumer/redactor verification target) -> reason: strict host format alignment.

scoreboard_tier: currently P0 -> change to P0_SCOREBOARD -> reason: outside v1.1 scoreboard_tier enum.

Five evidence pieces: currently descriptive fragments -> normalize to explicit five keys (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict) -> reason: explicit five-piece contract required.

READY_FOR_POOL: NO

Task 16 — TASK-B1C17-VYR-01

PRIMARY VERDICT: REVISE

CHECKLIST (12 items):

Identity/lineage: PASS

Lane/ownership: FAIL

Outcome: PASS

Claim quality: PASS

Acceptance criteria: FAIL

Live-proof route: PASS

Dependencies: PASS

Sizing: PASS

Technical safety: FAIL

Lifecycle/evidence: FAIL

Duplicate/dead inspection: PASS

Product value: PASS

REQUIRED MODIFICATIONS:

target_host: currently VyralX runtime on Oracle Server 2:8010 and Cortex on Oracle Server 2:8009 -> change Cortex host to Oracle Server 1:8009 (and clarify VyralX vs. Cortex host mapping per Set 2 Host Rule: S1 live, S2 = Caddy ingress) -> reason: hard gate host/rule breach — Cortex is on Oracle Server 1:8009, not Server 2:8009.

AC-01 to AC-08 count: currently 8 ACs -> trim or split to stay within the 3–7 AC ceiling -> reason: exceeds the 3–7 AC limit.

task_class: currently cross_agent_metric_integrity -> change to live_service -> reason: outside v1.1 task_class enum.

scoreboard_tier: currently P1 -> change to P1_UNIVERSE -> reason: outside v1.1 scoreboard_tier enum.

Five evidence pieces: currently prose lines -> normalize to explicit five keys (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict) -> reason: explicit five-piece contract required.

READY_FOR_POOL: NO

Task 17 — TASK-B1C17-VYR-02

PRIMARY VERDICT: REVISE

CHECKLIST (12 items):

Identity/lineage: PASS

Lane/ownership: PASS

Outcome: PASS

Claim quality: PASS

Acceptance criteria: PASS

Live-proof route: PASS

Dependencies: PASS

Sizing: PASS

Technical safety: PASS

Lifecycle/evidence: FAIL

Duplicate/dead inspection: PASS

Product value: PASS

REQUIRED MODIFICATIONS:

target_host: currently FRIDAY-Server:10000 → VyralX:8010 on current Oracle Server 2 mapping -> clarify host mapping per Set 2 Host Rule (FRIDAY-Server:10000 -> VyralX service target, avoiding conflating Server 2 Caddy ingress with live service host) -> reason: Set 2 Host Rule requires explicit alignment on S1 live vs. S2 Caddy ingress.

task_class: currently cross_agent_task_delegation_and_publish_safety -> change to live_service -> reason: outside v1.1 task_class enum.

scoreboard_tier: currently P0 -> change to P0_SCOREBOARD -> reason: outside v1.1 scoreboard_tier enum.

Five evidence pieces: currently prose phrases -> normalize to explicit five keys (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict) -> reason: explicit five-piece contract required.

READY_FOR_POOL: NO

Task 18 — TASK-B1C17-COR-01

PRIMARY VERDICT: REVISE

CHECKLIST (12 items):

Identity/lineage: PASS

Lane/ownership: FAIL

Outcome: PASS

Claim quality: PASS

Acceptance criteria: PASS

Live-proof route: PASS

Dependencies: PASS

Sizing: PASS

Technical safety: PASS

Lifecycle/evidence: FAIL

Duplicate/dead inspection: PASS

Product value: PASS

REQUIRED MODIFICATIONS:

target_host: currently Cortex on Oracle Server 2:8009 and FRIDAY-Server:10000 -> change Cortex host to Cortex on Oracle Server 1:8009 (retaining >=30s probe timeout and FRIDAY-Server:10000 delegation) -> reason: hard gate host/rule breach — Cortex runs on Oracle Server 1:8009, not Server 2:8009.

task_class: currently statistical_correctness_and_delegation -> change to live_service -> reason: outside v1.1 task_class enum.

scoreboard_tier: currently P1 -> change to P1_UNIVERSE -> reason: outside v1.1 scoreboard_tier enum.

Five evidence pieces: currently summary phrases -> normalize to explicit five keys (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict) -> reason: explicit five-piece contract required.

READY_FOR_POOL: NO

Task 19 — TASK-B1C17-COR-02

PRIMARY VERDICT: REVISE

CHECKLIST (12 items):

Identity/lineage: PASS

Lane/ownership: FAIL

Outcome: PASS

Claim quality: PASS

Acceptance criteria: PASS

Live-proof route: PASS

Dependencies: PASS

Sizing: PASS

Technical safety: PASS

Lifecycle/evidence: FAIL

Duplicate/dead inspection: PASS

Product value: PASS

REQUIRED MODIFICATIONS:

target_host: currently Cortex on Oracle Server 2:8009, Oracle ADB, approved Telegram channel -> change Cortex host to Cortex on Oracle Server 1:8009 (retaining >=30s probe timeout, Oracle ADB, and Telegram channel) -> reason: hard gate host/rule breach — Cortex runs on Oracle Server 1:8009, not Server 2:8009.

task_class: currently budget_safety_durability_and_secret_redaction -> change to live_service -> reason: outside v1.1 task_class enum.

scoreboard_tier: currently P0 -> change to P0_SCOREBOARD -> reason: outside v1.1 scoreboard_tier enum.

Five evidence pieces: currently truncated at redact (One merged SHA... Passing CI URL... redact) -> complete and normalize to all five explicit keys (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict) -> reason: truncated/incomplete five-piece evidence contract.

READY_FOR_POOL: NO

END OF GEMINI'S GATE REPLY (half 2).

---

## GATE OUTCOME APPLIED

- 0 of 19 records READY_FOR_POOL; 19 records REVISION_REQUIRED, claimable: false, until revised and re-gated.
- TASK-B1C17-MEM-03 split into TASK-B1C17-MEM-03A (R1, M 5h) + TASK-B1C17-MEM-03B (R2, M 4h, depends on 03A); the original MEM-03 record is retained as SUPERSEDED_BY_SPLIT.
- TASK-B1C17-INT-01, TASK-B1C17-FUT-01 (XL, 9 ACs) and TASK-B1C17-VYR-01 (8 ACs) carry SPLIT_REQUIRED flags — the gate did not name their child splits; split designs are owed before release. No split IDs were invented.
- Nothing released to the pool; no hub post made for this gate (0 READY).
